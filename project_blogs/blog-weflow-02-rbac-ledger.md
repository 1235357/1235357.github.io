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

# WeFlow-Harness: What Can the Search Return?

A customer and a sales rep type the exact same two words into search: "retention policy." Both a public help page and an internal pricing memo match those words strongly. Relevance alone cannot decide who gets to see which document—and if you hide private pages only after taking the top matches, internal notes can push the customer's public answer right out of the results.

To prevent both leaks and missing answers, role-based access control (**RBAC**) has to run *below* ranking, and raw conversation history has to stay separate from compacted prompts so summaries never erase audit records.

<a id="1-pre-filter-sql-rbac-before-bm25-dense-bge-m3-rrf-k-60"></a>

## Pre-Scoring Role Filters & RRF Fusion

Every stored passage carries a **domain** tag (`public_client`, `welcoming_showcase`, `private_company`, or `internal_dev`). In keyword search over SQLite Full-Text Search (**FTS5**), the query enforces `domain IN (...)` before `LIMIT k`. In hybrid search, vector similarity runs only over eligible rows, and a bounded 40-hit keyword scan is intersected with eligible document IDs before **Reciprocal Rank Fusion (RRF)** combines the two ranked lists.

The diagram below compares both paths side by side: keyword search filters domains inside SQL before applying `LIMIT`, while the hybrid store scores vectors only on eligible rows and intersects shared text hits before rank fusion.

<figure class="kunling-figure" id="weflow-rbac-prefilter-figure">
<div class="diagram-scroll-frame"><img src="figures/weflow-rbac-prefilter-vs-postfilter.svg" alt="Two WeFlow retrieval paths. The lexical query applies the domain filter before its result limit. The hybrid store ranks scoped vectors and intersects shared text matches with eligible rows before fusion." loading="eager" decoding="async"></div>
<figcaption>Lexical versus hybrid access filtering: FTS5 enforces permitted domains before <code>LIMIT</code> on the left, while the hybrid path scores vectors on eligible rows and intersects bounded text matches before RRF fusion on the right. <a href="figures/weflow-rbac-prefilter-vs-postfilter.svg">SVG →</a> · <a href="figures/weflow-rbac-prefilter-vs-postfilter.drawio">Draw.io →</a></figcaption>
</figure>

<a id="exact-role-to-domain-matrix-worked-rrf-score"></a>

## Role Matrix, RRF Math & Provenance Tier

| Role | Permitted Domains | Unknown Role |
| --- | --- | --- |
| `client` | `public_client` | Lexical: fallback to `public_client` |
| `welcoming` | `public_client`, `welcoming_showcase` | Hybrid: fail-closed reject |
| `sales` | `welcoming` + `private_company` | — |
| `dev` | `sales` + `internal_dev` | — |

**Check the RRF score by hand (`k = 60`):** Suppose an eligible chunk ranks `#1` in keyword search and `#3` in vector search. Its fused score is `1 / (60 + 1) + 1 / (60 + 3) = 1/61 + 1/63 ≈ 0.0323`, before provenance tie-breaking runs. On writes, strict rank order (`user_fact > verified_system > ai_candidate`) stops an unreviewed AI summary from overwriting a confirmed user fact on the same key.

<a id="2-four-scope-lossless-context-ledger-stopping-multi-session-context-rot"></a>

## Append-Only Ledger vs. Read-Time Compaction

When a conversation grows longer than a model's context window, overwriting old chat turns destroys your only record of what was actually said. Instead, append every raw turn with its privacy flag and build the compacted view (a summary plus a recent tail of turns) only when reading eligible rows.

As the diagram below shows, intake flags classify each turn once; the full history stays intact on disk while both prompt compaction and recurring-issue reviews draw exclusively from eligible rows.

<figure class="kunling-figure" id="weflow-lossless-ledger-figure">
<div class="diagram-scroll-frame"><img src="figures/weflow-lossless-context-ledger.svg" alt="The context ledger classifies incoming turns, saves full text and eligibility, then reads eligible rows when it needs to build a compacted prompt view or review recurring issues." loading="eager" decoding="async"></div>
<figcaption>Append-only history versus read-time compaction: intake flags classify turns as they arrive, preserving raw rows intact while compaction and issue reviews read eligible rows only. <a href="figures/weflow-lossless-context-ledger.svg">SVG →</a> · <a href="figures/weflow-lossless-context-ledger.drawio">Draw.io →</a></figcaption>
</figure>

## How WeFlow filters search results {#applied-in-my-project-weflow-harness}

Yingda Yu and the Spartina contributors built WeFlow's retrieval engine and context ledger. I built the verification harness and local test fixtures covering four-tier filtering, abstention handling, provenance locks, and 16-to-4 turn compaction. You can toggle roles and watch pre- versus post-filtering live in the [Systems Lab RBAC cell](browser-rag/systems-lab.html#sl-cell-rbac).

These local fixtures verify SQLite and hybrid access rules on sample rows; because a shared text index still computes inverse document frequency (**IDF**) statistics across the shared table, strict statistical isolation would require separate per-tenant indexes.

- Overview and implementation: [WeFlow-Harness brief](projects/weflow-harness.html), FTS5 filtering in [`rbac_hybrid_rag.py`](https://github.com/1235357/weflow-harness/blob/6a967e38926d50c0fdbeb7c9e00087419d0f7f5c/weflow/rag/rbac_hybrid_rag.py#L94-L140), hybrid scoring in [`engine.py`](https://github.com/1235357/weflow-harness/blob/6a967e38926d50c0fdbeb7c9e00087419d0f7f5c/weflow/rag/engine.py#L410-L574), and read-time compaction in [`context_ledger.py`](https://github.com/1235357/weflow-harness/blob/6a967e38926d50c0fdbeb7c9e00087419d0f7f5c/weflow/memory/context_ledger.py#L136-L295).

<a id="3-honest-boundary-unseen-diagnostic-self-check"></a>

## What if a public FAQ disappears only in hybrid search? {#quick-unseen-self-check}

Suppose a public FAQ shows up in lexical search, vanishes in hybrid search, and an AI summary tries to overwrite a confirmed user fact. What should you inspect first for each failure?

<details>
<summary>Check yourself</summary>
<p>Check the document's domain and project labels, and check whether the 40-row shared text scan dropped the FAQ before intersection. For the write, verify that both records share the same fact key and that the stored row holds <code>user_fact</code> above <code>ai_candidate</code>.</p>
</details>
