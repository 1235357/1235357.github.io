---
title: "WeFlow-Harness: What Can the Search Return?"
category: "Agents & MCP"
domain: "rbac-rag-and-context-ledger"
status: "published"
created: "2026-12-11"
updated: "2026-12-11"
source_type: "multi-chapter-tutorial"
metadata_version: "2"
tags:
  - WeFlow-Harness
  - SQL RBAC
  - Hybrid RRF
  - Lossless Context Ledger
  - Provenance Rank
---

<a id="weflow-harness-ch-02-pre-scoring-4-tier-sql-rbac-4-scope-lossless-context-ledger"></a>

# WeFlow-Harness: What can the search return?

A customer and a sales teammate both search for a retention policy. The customer needs the public FAQ. The teammate may also need internal planning notes. Both searches can use the same words, so relevance alone cannot tell the system what either person may read. In WeFlow, the caller's role determines which document domains the search may return. A **domain** is a label on a document chunk such as public, onboarding, commercial, or engineering.

<a id="1-pre-filter-sql-rbac-before-bm25-dense-bge-m3-rrf-k-60"></a>

## Follow the role through the search

The pinned implementation has two retrieval paths. The lexical reference uses SQLite FTS5, a text search index, and requires an allowed domain in its SQL query before the ordered result limit. The separate hybrid store first selects scoped rows and uses just those rows for vector similarity. It reads up to 40 matches from the shared text index, intersects them with the allowed rows, then combines the remaining lexical and vector rankings. In both paths, an optional project filter narrows the eligible rows further. The lexical reference falls back to public scope for an unknown role. The hybrid store rejects an unknown role. [Lexical retrieval](https://github.com/1235357/weflow-harness/blob/6a967e38926d50c0fdbeb7c9e00087419d0f7f5c/weflow/rag/rbac_hybrid_rag.py#L111-L140) · [Hybrid retrieval](https://github.com/1235357/weflow-harness/blob/6a967e38926d50c0fdbeb7c9e00087419d0f7f5c/weflow/rag/engine.py#L410-L516)

<figure class="kunling-figure" id="weflow-rbac-prefilter-figure">
<div class="diagram-scroll-frame"><img src="figures/weflow-rbac-prefilter-vs-postfilter.svg" alt="Two WeFlow retrieval paths. The lexical query applies the domain filter before its result limit. The hybrid store ranks scoped vectors and intersects shared text matches with eligible rows before fusion." loading="eager" decoding="async"></div>
<figcaption><strong>Where each path applies the role filter.</strong> Both restrict returned rows. The hybrid text scan has its own candidate limit, so it can miss eligible text matches. Ranked results from a shared text index also do not establish statistical isolation. <a href="figures/weflow-rbac-prefilter-vs-postfilter.svg">Full-size SVG</a> · <a href="figures/weflow-rbac-prefilter-vs-postfilter.drawio">Editable Draw.io source</a></figcaption>
</figure>

<a id="exact-role-to-domain-matrix-worked-rrf-score"></a>

### Check the four roles

| Caller role | Domain labels in scope |
| --- | --- |
| `client` | `public_client` |
| `welcoming` | `public_client`, `welcoming_showcase` |
| `sales` | The welcoming domains and `private_company` |
| `dev` | The sales domains and `internal_dev` |

In a local check using two invented records, the customer search returned the public FAQ. The same search under the sales role returned both the FAQ and the internal note. That check exercised the lexical implementation with a temporary SQLite database. The [Systems Lab](browser-rag/systems-lab.html#sl-cell-rbac) shows a separate browser exercise where you can change the filter order and inspect the candidate counts on sample data.

Once rows are eligible, **reciprocal rank fusion**, or RRF, combines the two ranked lists. For example, an eligible passage in position 1 in the lexical list and position 3 in the vector list starts at `1/61 + 1/63 ≈ 0.0323`. The hybrid implementation then applies a small weight for provenance, the source category recorded on the chunk. A score measures a candidate's place in the search results. It does not verify the underlying claim. If the hybrid retrieval abstains, the answer function returns without calling its answer-model callback. A configured embedding service may already have encoded the query. [Fusion and abstention](https://github.com/1235357/weflow-harness/blob/6a967e38926d50c0fdbeb7c9e00087419d0f7f5c/weflow/rag/engine.py#L469-L574)

<a id="2-four-scope-lossless-context-ledger-stopping-multi-session-context-rot"></a>

## Keep the conversation and the prompt separate

A prompt has limited room. The context ledger keeps full conversation turns in SQLite and appends copies to daily JSONL files. When another component requests a shorter view, the ledger reads eligible turns and prepares a summary plus a recent tail, leaving the stored turns intact. The public fixture records 16 ordinary turns, creates a compacted view with four recent turns, and checks that the separately marked private turn is excluded from both search and the automated recurring-issue review. At intake, the enterprise chat channel rejects turns marked private. Other channels can retain them with an eligibility flag that excludes them from these readers. [Ledger implementation](https://github.com/1235357/weflow-harness/blob/6a967e38926d50c0fdbeb7c9e00087419d0f7f5c/weflow/memory/context_ledger.py#L136-L295) · [Ledger fixture](https://github.com/1235357/weflow-harness/blob/6a967e38926d50c0fdbeb7c9e00087419d0f7f5c/tests/test_v630_context_ledger_and_growth_engine.py#L48-L81)

<figure class="kunling-figure" id="weflow-lossless-ledger-figure">
<div class="diagram-scroll-frame"><img src="figures/weflow-lossless-context-ledger.svg" alt="The context ledger classifies incoming turns, saves full text and eligibility, then reads eligible rows when it needs to build a compacted prompt view or review recurring issues." loading="lazy" decoding="async"></div>
<figcaption><strong>Durable storage and a compacted view.</strong> “Lossless” describes the retention of raw turns while a compacted view is being built. Readers with access to the underlying database or archive still need appropriate permissions. <a href="figures/weflow-lossless-context-ledger.svg">Full-size SVG</a> · <a href="figures/weflow-lossless-context-ledger.drawio">Editable Draw.io source</a></figcaption>
</figure>

The retrieval store also checks the provenance of updates to an existing fact. It orders `user_fact` above `verified_system`, and `verified_system` above `ai_candidate`. An unreviewed rewrite of the same fact was rejected in the local lexical check after the fact was stored as `user_fact`. This is a write rule for the matching fact key. Choosing the key and assigning the source label remain upstream responsibilities. [Lexical ingestion](https://github.com/1235357/weflow-harness/blob/6a967e38926d50c0fdbeb7c9e00087419d0f7f5c/weflow/rag/rbac_hybrid_rag.py#L94-L109)

<a id="3-honest-boundary-unseen-diagnostic-self-check"></a>

## Check a missed result and an overwritten fact

A public FAQ appears in lexical search but is missing from a hybrid result. Separately, an automated summary proposes changing a verified fact. Which inputs or records would you inspect first?

<details>
<summary>Check yourself</summary>
<p>For the missing FAQ, inspect its domain and project labels first, then check whether the bounded text scan and the vector list both missed it. An empty result describes that request and candidate set. For the summary, check that the two records use the same fact key and that the proposed write has a lower provenance rank. The provenance check protects that fact key while the domain check controls its retrieval scope.</p>
</details>
