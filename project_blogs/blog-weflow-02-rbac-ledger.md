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

A customer searches for "retention policy" and finds the public help page. They switch on hybrid search, which adds matches based on meaning, and the page disappears. How can adding a second way to search lose an answer?

Imagine the help page is the 41st text match SQLite returns. The first 40 are internal notes. Keep that number in mind as you trace the two paths below.

<a id="1-pre-filter-sql-rbac-before-bm25-dense-bge-m3-rrf-k-60"></a>

## Where does the search stop looking?

**Keyword search.** Each passage carries a domain label, such as `public_client`. SQLite Full-Text Search (FTS5) checks `domain IN (...)` before applying `LIMIT k`. For a customer, the 40 internal notes take up no slots.

**Hybrid search.** The vector search compares meaning across eligible passages. The text search reads up to 40 matches from a shared index, then keeps only eligible IDs. Its SQL has no `ORDER BY`, so those 40 matches can arrive in any order. In our example the FAQ misses the text list. Can the vector search still rescue it?

<figure class="kunling-figure" id="weflow-rbac-prefilter-figure">
<div class="diagram-scroll-frame"><img src="figures/weflow-rbac-prefilter-vs-postfilter.svg" alt="Two WeFlow retrieval paths. The lexical query applies the domain filter before its result limit. The hybrid store ranks scoped vectors and intersects shared text matches with eligible rows before fusion." loading="eager" decoding="async"></div>
<figcaption>The FAQ can still appear through the vector path if it has a strong enough match. Check each list before looking at the combined score. <a href="figures/weflow-rbac-prefilter-vs-postfilter.svg">SVG →</a> · <a href="figures/weflow-rbac-prefilter-vs-postfilter.drawio">Draw.io →</a></figcaption>
</figure>

<a id="exact-role-to-domain-matrix-worked-rrf-score"></a>

## Who can read the page, and where does it rank?

| Role | Permitted domains |
| --- | --- |
| `client` | `public_client` |
| `welcoming` | `public_client`, `welcoming_showcase` |
| `sales` | All of the above plus `private_company` |
| `dev` | All of the above plus `internal_dev` |

An unknown role gets public results in the keyword path. The hybrid path raises `PermissionError`. If the request fails outright, check the role first.

**Try scoring the FAQ.** Suppose it now ranks first for keywords and third for meaning. Reciprocal Rank Fusion (RRF) adds a contribution from each list. WeFlow uses positive scores within the first 30 places on each list.

| Where the FAQ appears | Calculation | Base score |
| --- | --- | ---: |
| Both lists | `1 / (60 + 1) + 1 / (60 + 3)` | 0.0323 |
| Vector list alone | `1 / (60 + 3)` | 0.0159 |

Losing the keyword match roughly halves the base score here. WeFlow then multiplies it by `1 + 0.04 × provenance_rank`, a weight based on the source. A separate confidence check can still withhold results.

Source priority also matters when saving facts. For a shared fact key, `user_fact > verified_system > ai_candidate`. A generated summary cannot replace a fact the user confirmed.

<a id="2-four-scope-lossless-context-ledger-stopping-multi-session-context-rot"></a>

## What if a summary gets the policy wrong?

Suppose a customer says “30 days” and the summary says “30 months.” Where would you look to settle the disagreement? WeFlow appends each admitted message to a conversation log with its privacy flag. You can return to the original wording even after the conversation outgrows the model’s context window.

When the model needs a shorter prompt, WeFlow selects eligible turns and combines a summary with recent messages. The stored conversation stays intact.

<figure class="kunling-figure" id="weflow-lossless-ledger-figure">
<div class="diagram-scroll-frame"><img src="figures/weflow-lossless-context-ledger.svg" alt="The context ledger classifies incoming turns, saves full text and eligibility, then reads eligible rows when it needs to build a compacted prompt view or review recurring issues." loading="eager" decoding="async"></div>
<figcaption>Follow the privacy flag to both places that reuse old messages, the prompt and the recurring-issue review. <a href="figures/weflow-lossless-context-ledger.svg">SVG →</a> · <a href="figures/weflow-lossless-context-ledger.drawio">Draw.io →</a></figcaption>
</figure>

## How WeFlow filters search results {#applied-in-my-project-weflow-harness}

Yingda Yu and the Spartina contributors built WeFlow's retrieval engine and context ledger. I built the verification harness and local test fixtures covering four-tier filtering, abstention handling, provenance locks, and 16-to-4 turn compaction. You can toggle roles and watch pre- versus post-filtering live in the [Systems Lab RBAC cell](browser-rag/systems-lab.html#sl-cell-rbac).

One subtlety remains even when every returned passage is public. The keyword score depends on how rare a word is across the shared index, a statistic called inverse document frequency (IDF). Adding internal notes can change that score. Separate indexes per tenant would isolate those statistics.

- Overview and implementation: [WeFlow-Harness brief](projects/weflow-harness.html), FTS5 filtering in [`rbac_hybrid_rag.py`](https://github.com/1235357/weflow-harness/blob/6a967e38926d50c0fdbeb7c9e00087419d0f7f5c/weflow/rag/rbac_hybrid_rag.py#L94-L140), hybrid scoring in [`engine.py`](https://github.com/1235357/weflow-harness/blob/6a967e38926d50c0fdbeb7c9e00087419d0f7f5c/weflow/rag/engine.py#L410-L574), and read-time compaction in [`context_ledger.py`](https://github.com/1235357/weflow-harness/blob/6a967e38926d50c0fdbeb7c9e00087419d0f7f5c/weflow/memory/context_ledger.py#L136-L295).

<a id="3-honest-boundary-unseen-diagnostic-self-check"></a>

## What if a public FAQ disappears only in hybrid search? {#quick-unseen-self-check}

Suppose a public FAQ shows up in lexical search, vanishes in hybrid search, and an AI summary tries to overwrite a confirmed user fact. What should you inspect first for each failure?

<details>
<summary>Check yourself</summary>
<p>Check the document's domain and project labels, and check whether the 40-row shared text scan dropped the FAQ before intersection. For the write, verify that both records share the same fact key and that the stored row holds <code>user_fact</code> above <code>ai_candidate</code>.</p>
</details>
