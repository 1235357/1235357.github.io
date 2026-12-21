---
title: "Ranking is not confidence"
aliases: [Similarity ranking, hybrid RRF, reranking, and embedding fine-tuning]
category: technical-article
domain: financial-rag
status: published
created: 2026-10-04
updated: 2026-12-10
source_type: implementation-and-course-review
metadata_version: 2
tags: [nu-mscs, type/article, domain/financial-rag, retrieval, reranking, learning]
---

# Ranking is not confidence

Ask for **Horizon Photonics** Q1 FY2026 vs. Q1 FY2025 revenue using unfiltered dense search. The #1 passage scores **0.631381** — yet it discusses a full-year FY2025 customer-concentration cap and contains neither quarterly figure. Cosine similarity only ranks which stored chunk sits closest in vector space; it never guarantees that the chunk answers your fiscal period or metric.

Fixing retrieval therefore requires four distinct levers: **metadata pre-filtering**, **query transformation**, **hybrid lexical + dense fusion (RRF)**, and **two-stage reranking**.

<div class="notebook-callout">
<span><strong>Reproduce live:</strong> Load Preset 2 (<em>Period Isolation: Q1 FY2026 vs Q1 FY2025</em>) in <code>In [4]</code> and toggle Dense, Period Filter, Hybrid RRF, and Hybrid + Rerank one setting at a time.</span>
<a href="browser-rag/notebook.html?preset=preset-period-drift-q1#cell-retrieval">Load the period-decoy example in In [4] →</a>
</div>

<a id="first-understand-the-exact-calculation"></a>

## Why top-1 cosine still misses the target period

Start from one fixed question across 1,204 chunks (`64` synthetic docs, `section-table` chunking 360/64, Top-K `5`, Query Rewrite ON). Changing one retrieval lever at a time exposes what each stage can — and cannot — establish:

| In [4] Setting | #1 Returned Chunk &amp; Score | What It Actually Supports |
| :--- | :--- | :--- |
| **Dense, all periods** | `fin-fy2025-ops::p2::u16-651-772` · cos **0.631381** | Full-year FY2025 6% customer cap — wrong period &amp; metric. |
| **Dense, Q1 FY2026 filter** | `fin-q1-fy2026::p3::u16-0-211` · cos **0.603122** | Q1 FY2026 14% product-ramp share — right period, wrong metric. |
| **Hybrid RRF, all periods** | Same Q1 FY2026 ramp chunk · RRF **0.031754** | Outranks the FY2025 decoy, still missing revenue totals. |
| **Hybrid + Rerank, all periods** | `fin-q1-fy2026::p1::u16-696-978` · final **0.042363** | Data Center Compute row: **3,560** vs. **2,410** ($M). |

Pre-filtering by `Q1 FY2026` shrinks the pool from **1,204** to **18** chunks without altering any chunk’s cosine score (`0.603122` simply rises from rank 2 to rank 1). Even after reranking promotes the segment table (`3,560` vs. `2,410`), consolidated revenue (`4,480` vs. `3,180` $M) still lives in a separate span (`fin-q1-fy2026::p1::u16-161-305`).

<figure class="kunling-figure" id="ranking-vs-threshold-figure">
<div class="diagram-scroll-frame">
<img src="figures/03-ranking-vs-threshold.svg" alt="Three Notebook runs show why the top annual note and quarterly product note cannot answer the question. The reranked table supplies the Data Center Compute comparison only." loading="eager" decoding="async">
</div>
<figcaption>Figure 1 · Four retrieval runs on the same query: read left-to-right from retrieval settings to #1 hit and verdict. Only Hybrid + Rerank surfaces the Data Center Compute table, and even that row covers only the segment portion. <a href="figures/03-ranking-vs-threshold.svg">Open full-size SVG →</a> · <a href="figures/03-ranking-vs-threshold.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

<a id="system-functional-decomposition-diagram-nodes-1-6"></a>

### What each retrieval lever controls

- **Query transformation** rewrites acronyms or vocabulary mismatch before search.
- **Metadata pre-filtering** removes ineligible issuers, fiscal periods, or unauthorized scopes *before* Top-K scoring.
- **Hybrid fusion + reranking** combines exact-term precision (BM25) with semantic recall (dense vectors) and reorders candidates.
- **Source verification** still checks issuer, period, row, and unit before any number enters an answer.

## Query transformation: Rewrite, Multi-Query, and HyDE

When users write shorthand (`Q1`) while filings write `three months ended`, rewriting bridges the lexical gap before scoring ([Anyscale retrieval strategies](https://docs.anyscale.com/rag/quality-improvement/retrieval-strategies)).

<figure class="kunling-figure" id="query-transformation-hyde-figure">
<div class="diagram-scroll-frame">
<img src="figures/03c-query-transformation-hyde.svg" alt="Three ways to formulate a query before looking up passages, with a separate path for precomputed hypothetical questions." loading="eager" decoding="async">
</div>
<figcaption>Figure 2 · Query-side transformations: rewrite normalizes terms, Multi-Query fans out paraphrases, and HyDE embeds a synthetic answer passage to match document phrasing — never treat HyDE text itself as evidence. <a href="figures/03c-query-transformation-hyde.svg">Open full-size SVG →</a> · <a href="figures/03c-query-transformation-hyde.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

## Hybrid search and exact Reciprocal Rank Fusion (RRF)

Dense cosine captures semantic paraphrases; BM25 rewards exact rare terms like `Q1` and `Data Center Compute` with length normalization. Because cosine (`[0, 1]`) and BM25 (unbounded) live on incompatible scales, **RRF** fuses rank positions instead of raw scores: `score(d) = Σ 1 / (k + rank_i)` with `k = 60`.

<figure class="kunling-figure" id="query-intent-hybrid-rerank-figure">
<div class="diagram-scroll-frame">
<img src="figures/03b-query-intent-hybrid-rerank.svg" alt="Dense and lexical searches produce separate ranked lists. Rank fusion combines the lists before candidates are handed to later stages." loading="eager" decoding="async">
</div>
<figcaption>Figure 3 · Dual-branch hybrid retrieval: dense and BM25 rank candidates independently, then RRF merges both rank lists without brittle score-scale normalization before handing top candidates to reranking. <a href="figures/03b-query-intent-hybrid-rerank.svg">Open full-size SVG →</a> · <a href="figures/03b-query-intent-hybrid-rerank.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

Plug the actual Notebook ranks into `rrf_score` (`k = 60`) to see why the FY2025 decoy (Dense #1, BM25 #62) loses to the Q1 passage (Dense #2, BM25 #4) and why the segment table (Dense #5, BM25 #7 → RRF `0.030310`) needs rerank boost `+0.012053` to take #1 (`0.042363`):

```python
def rrf_score(*ranks: int, k: int = 60) -> float:
    return sum(1.0 / (k + r) for r in ranks)

print(f"{rrf_score(1, 62):.6f}")  # 0.024590 -> FY2025 customer-cap decoy
print(f"{rrf_score(2, 4):.6f}")   # 0.031754 -> Q1 FY2026 product-ramp passage
print(f"{rrf_score(5, 7):.6f}")   # 0.030310 -> Q1 segment table (+0.012053 rerank = 0.042363)
```

## Top-k is a ranking budget, not a quality guarantee

A bi-encoder embeds query and document separately — fast over millions of chunks, but blind to fine token-to-token alignment. Two-stage retrieval casts a wide first-stage net (e.g., Top-50) and spends heavier reranker compute only on that shortlist (Top-5). If the true passage misses Top-50, no reranker can rescue it.

<figure class="kunling-figure" id="biencoder-to-crossencoder-figure">
<div class="diagram-scroll-frame">
<img src="figures/03d-biencoder-to-crossencoder-rerank.svg" alt="Two-stage architecture with a larger retrieved set and a smaller reranked set." loading="eager" decoding="async">
</div>
<figcaption>Figure 4 · Two-stage funnel: fast bi-encoder + BM25 recall pulls a wide pool (e.g., Top-50), and a second-stage reranker prunes to the tight context budget (e.g., Top-5) sent downstream. <a href="figures/03d-biencoder-to-crossencoder-rerank.svg">Open full-size SVG →</a> · <a href="figures/03d-biencoder-to-crossencoder-rerank.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

<figure class="kunling-figure" id="reranking-paradigms-colbert-figure">
<div class="diagram-scroll-frame">
<img src="figures/03f-reranking-paradigms-colbert.svg" alt="Three ways of scoring a retrieved candidate set, with different treatment of query and document tokens." loading="eager" decoding="async">
</div>
<figcaption>Figure 5 · Three reranker trade-offs: cross-encoders jointly attend query-document pairs (highest accuracy, highest latency), ColBERT computes MaxSim over pre-encoded token vectors, and listwise models compare candidates jointly. <a href="figures/03f-reranking-paradigms-colbert.svg">Open full-size SVG →</a> · <a href="figures/03f-reranking-paradigms-colbert.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

### When to fine-tune the embedding model (MNRL)

If eligible passages keep failing recall because domain terms diverge from general pretraining, fine-tune the bi-encoder on `(query, positive_passage)` pairs with **MultipleNegativesRankingLoss (MNRL)**, treating other in-batch passages as negatives (deduplicated so no batch hides a false negative).

<figure class="kunling-figure" id="embedding-finetuning-mnrl-figure">
<div class="diagram-scroll-frame">
<img src="figures/03e-embedding-finetuning-mnrl.svg" alt="An example of pairing domain questions with supporting passages for contrastive encoder training." loading="eager" decoding="async">
</div>
<figcaption>Figure 6 · Contrastive encoder adaptation: pull matched query-passage vectors together while pushing in-batch negatives apart, evaluating strictly on held-out queries. <a href="figures/03e-embedding-finetuning-mnrl.svg">Open full-size SVG →</a> · <a href="figures/03e-embedding-finetuning-mnrl.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

## Which passage moved up when the rankings were combined? {#applied-in-my-project}

In the [Jupyter RAG Notebook](browser-rag/notebook.html?preset=preset-period-drift-q1#cell-retrieval), `In [4]` ranks 64 synthetic documents twice, first by vector similarity (64 dimensions) and separately by keyword match (BM25). Reciprocal rank fusion (RRF) combines the lists before a final heuristic reranking step ([notebook-engine.mjs](https://github.com/1235357/1235357.github.io/blob/a6b103a3019502afef67a35efba066e093f3308d/browser-rag/notebook-engine.mjs#L936-L1145)); the embedded [Browser Inspector](browser-rag/inspector.html) exposes coordinate-by-coordinate **384-d** MiniLM dot products on any local PDF alongside [NVIDIA Financial RAG](projects/financial-rag.html). The same pre-filter-before-RRF rule protects role-scoped access in [WeFlow-Harness Ch. 02](blog-weflow-02-rbac-ledger.html) and the [Systems Lab](browser-rag/systems-lab.html).

<figure class="architecture-figure" id="browser-ranking-lab" aria-label="Browser lab for the similarity walkthrough">
<div class="figure-heading"><span class="figure-status">TRY IT / COMPUTATION NOTEBOOK</span><h2>Inspect one passage, coordinate by coordinate.</h2></div>
<iframe src="browser-rag/inspector.html" title="Browser RAG lab — inspect actual query and passage similarity" loading="lazy"></iframe>
<figcaption>Select a PDF, build chunks, run BM25 or explicit 384-d WebGPU embeddings, and inspect component products against the raw source text. <a href="browser-rag/inspector.html">Open full-size →</a> · <a href="07-operational-receipts.html">Execution contracts →</a>.</figcaption>
</figure>

The notebook uses a fictional company, Horizon Photonics, and a fixed scoring rule with 64-dimensional vectors. Click the WebGPU option to run the 384-dimensional model. For the search methods, see [Anyscale Retrieval Strategies](https://docs.anyscale.com/rag/quality-improvement/retrieval-strategies).

<div class="gz-callout is-verify">
<p class="gz-callout-title">Unseen-Case Self-Check</p>
<p>Load Notebook Preset 8 (<em>Audited FY2027 Net Income Outlook in Japanese Yen</em>) with <strong>Hybrid + Rerank</strong> and <strong>all periods</strong>. Even if <code>In [4]</code> returns a familiar issuer chunk with a high RRF score (~<code>0.0315</code>), what should <code>In [7]</code> output and why?</p>
</div>

<details class="chapter-note">
<summary>Check yourself</summary>
<p><code>In [4]</code> ranks <code>fin-fy2025-10k::p3::u16-0-285</code> first (RRF <code>0.031498</code>), which only describes older FY2025 cash and liquidity. Because no eligible source supplies audited FY2027 yen guidance, <code>In [7]</code> returns <strong>REFUSE</strong> with <code>0</code> citations — high rank never overrides missing issuer, period, audit status, and currency (<a href="https://github.com/1235357/1235357.github.io/blob/a6b103a3019502afef67a35efba066e093f3308d/browser-rag/notebook-engine.mjs#L1979-L2027">verification rules</a>).</p>
</details>
