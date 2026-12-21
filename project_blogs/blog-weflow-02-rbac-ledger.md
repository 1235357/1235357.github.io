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

A customer and a sales rep both search "retention policy." Because identical keywords match the public FAQ and internal notes alike, relevance alone cannot decide access.

Push role predicates *below* ranking and decouple immutable turn storage from prompt compaction—otherwise private rows crowd out authorized hits and lossy summaries erase audit history.

<a id="1-pre-filter-sql-rbac-before-bm25-dense-bge-m3-rrf-k-60"></a>

## Pre-Scoring Role Filters & RRF Fusion

Tag every chunk with a **domain** (`public_client`, `welcoming_showcase`, `private_company`, `internal_dev`). Lexical SQLite FTS5 applies `domain IN (...)` before `LIMIT k`; hybrid search scores vectors on eligible rows only and intersects a bounded 40-hit text scan before **Reciprocal Rank Fusion (RRF)**.

<figure class="kunling-figure" id="weflow-rbac-prefilter-figure">
<div class="diagram-scroll-frame"><img src="figures/weflow-rbac-prefilter-vs-postfilter.svg" alt="Two WeFlow retrieval paths. The lexical query applies the domain filter before its result limit. The hybrid store ranks scoped vectors and intersects shared text matches with eligible rows before fusion." loading="eager" decoding="async"></div>
<figcaption><strong>Visual walkthrough — Lexical vs. hybrid filtering.</strong> Left: FTS5 filters domains pre-<code>LIMIT</code>. Right: vectors score eligible rows only; bounded text hits intersect eligible IDs before RRF. <a href="figures/weflow-rbac-prefilter-vs-postfilter.svg">SVG →</a> · <a href="figures/weflow-rbac-prefilter-vs-postfilter.drawio">Draw.io →</a></figcaption>
</figure>

<a id="exact-role-to-domain-matrix-worked-rrf-score"></a>

## Role Matrix, RRF Math & Provenance Tier

| Role | Permitted Domains | Unknown Role |
| --- | --- | --- |
| `client` | `public_client` | Lexical: fallback to `public_client` |
| `welcoming` | `public_client`, `welcoming_showcase` | Hybrid: fail-closed reject |
| `sales` | `welcoming` + `private_company` | — |
| `dev` | `sales` + `internal_dev` | — |

**Worked RRF (`k = 60`):** An eligible chunk ranked `#1` lexically and `#3` densely scores `1/61 + 1/63 ≈ 0.0323` before provenance tie-breaking. On writes, strict rank order (`user_fact > verified_system > ai_candidate`) blocks unreviewed summaries from overwriting confirmed facts on the same key.

<a id="2-four-scope-lossless-context-ledger-stopping-multi-session-context-rot"></a>

## Append-Only Ledger vs. Read-Time Compaction

Never overwrite chat history when prompts fill up. Store raw turns immutably with privacy flags and compute compacted views (summary + recent tail) purely at read time over eligible rows.

<figure class="kunling-figure" id="weflow-lossless-ledger-figure">
<div class="diagram-scroll-frame"><img src="figures/weflow-lossless-context-ledger.svg" alt="The context ledger classifies incoming turns, saves full text and eligibility, then reads eligible rows when it needs to build a compacted prompt view or review recurring issues." loading="eager" decoding="async"></div>
<figcaption><strong>Visual walkthrough — Raw log vs. compacted prompt.</strong> Privacy flags classify turns at intake; raw rows persist intact while compaction and issue sweeps read eligible rows only. <a href="figures/weflow-lossless-context-ledger.svg">SVG →</a> · <a href="figures/weflow-lossless-context-ledger.drawio">Draw.io →</a></figcaption>
</figure>

## How WeFlow filters search results {#applied-in-my-project-weflow-harness}

In [WeFlow-Harness](projects/weflow-harness.html), [`rbac_hybrid_rag.py`](https://github.com/1235357/weflow-harness/blob/6a967e38926d50c0fdbeb7c9e00087419d0f7f5c/weflow/rag/rbac_hybrid_rag.py#L94-L140), [`engine.py`](https://github.com/1235357/weflow-harness/blob/6a967e38926d50c0fdbeb7c9e00087419d0f7f5c/weflow/rag/engine.py#L410-L574), and [`context_ledger.py`](https://github.com/1235357/weflow-harness/blob/6a967e38926d50c0fdbeb7c9e00087419d0f7f5c/weflow/memory/context_ledger.py#L136-L295) implement 4-tier filtering, abstention bypass, provenance locks, and 16-to-4 turn compaction. Test filter swaps live in the [Systems Lab RBAC cell](browser-rag/systems-lab.html#sl-cell-rbac).

Core retrieval/ledger design by Yingda Yu and contributors; my fixtures validate SQLite/hybrid rules locally without claiming IDF statistical isolation across shared text indexes.

<a id="3-honest-boundary-unseen-diagnostic-self-check"></a>

## Check yourself {#quick-unseen-self-check}

**Scenario:** A public FAQ appears in lexical search but vanishes in hybrid search, while an AI summary attempts to overwrite a confirmed fact. What do you inspect first?

<details>
<summary>Check yourself</summary>
<p>Check domain/project labels and whether the 40-row shared text scan dropped the FAQ before intersection. For the write, verify both records share the fact key and that the stored row holds <code>user_fact</code> above <code>ai_candidate</code>.</p>
</details>
