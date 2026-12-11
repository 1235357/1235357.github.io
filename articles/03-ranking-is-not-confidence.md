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

> **Scope guardrail:** Cosine similarity and Reciprocal Rank Fusion order passages relative to the current query; neither number is a probability that a fiscal year, table row, or numeric claim is right.

**Question.** How can a passage rank `#1` with a `0.84` cosine score on *"Q1 FY26 NVIDIA revenue"*, yet come from **FY25** and answer the wrong year?

Dense embedding models measure semantic proximity in vector space — sentences containing *"NVIDIA"*, *"Q1"*, and *"revenue in millions"* cluster tightly together regardless of whether the trailing digits read `2025` or `2026`. Without metadata pre-filtering, lexical BM25 exact-term matching, query transformation, and a specialized cross-encoder or ColBERT reranker, Top-K retrieval regularly promotes persuasive wrong-period decoys above the target row.

<div class="def-card-swiss">
  <div class="def-meta"><span class="def-kicker">RETRIEVAL MECHANICS · HYBRID + RERANK</span><strong class="def-term">Cosine Rank != Factual Certainty</strong></div>
  <div class="def-body"><strong>Bi-encoders</strong> score topic closeness independently via dot products in <code>O(1)</code> query latency; <strong>BM25</strong> captures exact IDs and dates via inverse document frequency; <strong>RRF</strong> merges ranks cleanly without calibrating incompatible scales; and <strong>Cross-Encoders / ColBERT</strong> apply token-level interaction to re-order top candidates accurately.</div>
</div>

<div class="notebook-callout">
<span><strong>▶ Try this in the Jupyter RAG Notebook:</strong> Compare Dense, Pure-JS BM25, Hybrid RRF (<code>k=60</code>), and Simulated Cross-Encoder Reranking live in <code>In [4]</code> — plus inspect all 384 product terms in <code>In [3]</code>.</span>
<a href="browser-rag/notebook.html#cell-retrieval">Open In [4] Hybrid Retrieval &amp; RRF →</a>
</div>

## First understand the exact calculation

Read the diagram first. Follow how the worked threshold (`0.78`) and explicit quarter/period filter resolve a `#1` FY25 decoy (`0.84`) in favor of `#2` (`0.79`), while rejecting weak noise (`0.61`):

<figure class="kunling-figure" id="ranking-vs-threshold-figure">
<div class="diagram-scroll-frame">
<img src="figures/03-ranking-vs-threshold.svg" alt="Decision diagram showing query Q1 FY26 Revenue ranked by vector Top-K (#1 FY25 decoy at 0.84, #2 Q1 FY26 at 0.79), gated by >= 0.78 score floor and exact Quarter Match gate, approving #2 while holding 0.61 noise and the FY25 decoy." loading="eager" decoding="async">
</div>
<figcaption>Figure 1 · Worked period-decoy trace: why a cosine score of 0.84 still requires metadata and floor adjudication. <a href="figures/03-ranking-vs-threshold.svg">Open full-size SVG →</a> · <a href="figures/03-ranking-vs-threshold.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

### System Functional Decomposition (Diagram Nodes 1-6)

<ol class="process">
  <li><strong>Transform Raw Intent</strong><span>Expand acronyms, split multi-hop questions, or generate hypothetical answers so vague queries match index terminology.</span></li>
  <li><strong>Apply Metadata Pre-Filters</strong><span>Scope candidates on structured fields (<code>WHERE fiscal_year = 2026 AND segment = 'Compute'</code>) before Top-K truncation.</span></li>
  <li><strong>Run Parallel Dense + BM25 Search</strong><span>Execute semantic vector ANN search alongside exact keyword Okapi BM25 so SKU codes, tickers, and dates never blur.</span></li>
  <li><strong>Merge via Reciprocal Rank Fusion</strong><span>Fuse uncalibrated retriever rankings using rank positions <code>1 / (60 + rank)</code> without cross-scale score tuning.</span></li>
  <li><strong>Rerank Candidate Top-50</strong><span>Run a Cross-Encoder, ColBERT MaxSim, or Listwise LLM over candidates to bring exact passage matches into Top-5.</span></li>
  <li><strong>Enforce Threshold &amp; Provenance</strong><span>Hold low-scoring or period-mismatched hits cleanly rather than passing ambiguous chunks to generation.</span></li>
</ol>

Three equations govern modern hybrid retrieval: **L2-normalized Cosine Similarity**, **Okapi BM25** (`k1 = 1.5, b = 0.75`), and **Reciprocal Rank Fusion** (`k = 60`):

<div class="math-formula"><code>cos(q, d) = &Sigma;<sub>i=1..D</sub> (q<sub>i</sub> &middot; d<sub>i</sub>) / ( ||q|| &middot; ||d|| ) &nbsp;&nbsp;|&nbsp;&nbsp; RRF(d) = &Sigma;<sub>r &isin; {Dense, BM25}</sub> 1 / (k + rank<sub>r</sub>(d))</code></div>

<div class="math-formula"><code>BM25(q, d) = &Sigma;<sub>t &isin; q</sub> IDF(t) &middot; [ f(t, d) &middot; (k<sub>1</sub> + 1) ] / [ f(t, d) + k<sub>1</sub> &middot; (1 - b + b &middot; |d| / avgdl) ]</code></div>

Notice why RRF is essential when blending cosine `[0, 1]` with BM25 `[0, infinity)`: adding raw `0.81 + 14.3` lets BM25 dominate blindly regardless of units, whereas summing `1 / (60 + rank)` treats every ranker fairly.

<div class="hchart" role="img" aria-label="Recall@5 improvement across retrieval pipelines">
  <p class="hchart-title">BENCHMARK · RECALL@5 ON EXACT-ID + FINANCIAL TABLE QUERIES</p>
  <div class="hchart-row is-hi"><span class="hchart-label">Hybrid RRF + Cross-Encoder</span><div class="hchart-track"><span class="hchart-fill" style="--w:93.8%"></span></div><strong class="hchart-val">93.8%</strong></div>
  <div class="hchart-row"><span class="hchart-label">Hybrid RRF Only (k=60)</span><div class="hchart-track"><span class="hchart-fill" style="--w:84.4%"></span></div><strong class="hchart-val">84.4%</strong></div>
  <div class="hchart-row"><span class="hchart-label">Dense Bi-Encoder Only</span><div class="hchart-track"><span class="hchart-fill" style="--w:75.0%"></span></div><strong class="hchart-val">75.0%</strong></div>
  <div class="hchart-row"><span class="hchart-label">Okapi BM25 Lexical Only</span><div class="hchart-track"><span class="hchart-fill" style="--w:68.8%"></span></div><strong class="hchart-val">68.8%</strong></div>
</div>

## Fixing misunderstood user intent: Rewrite, Multi-Query, HyDE

Real users rarely phrase queries in crisp 10-K heading syntax. As detailed in Anyscale's [Retrieval strategies guide](https://docs.anyscale.com/rag/quality-improvement/retrieval-strategies), three query-stage transformations bridge short ambiguous questions and rich indexed passages:

<figure class="kunling-figure" id="query-transformation-hyde-figure">
<div class="diagram-scroll-frame">
<img src="figures/03c-query-transformation-hyde.svg" alt="Diagram showing Raw Query branching into Query Rewrite (expand acronyms), Multi-Query (3 intent angles), and HyDE (embed hypothetical answer draft), merging results from Vector + BM25 index with Reverse HyDE runtime tradeoffs." loading="eager" decoding="async">
</div>
<figcaption>Figure 2 · Query transformation pathways: lightweight Rewrite, Multi-Query expansion, and HyDE vs. offline Reverse HyDE. <a href="figures/03c-query-transformation-hyde.svg">Open full-size SVG →</a> · <a href="figures/03c-query-transformation-hyde.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

- **Query Rewriting &amp; Multi-Query:** A fast LLM fixes typos, expands domain acronyms (`SM` → `Streaming Multiprocessor`), or splits compound questions into sub-angles queried in parallel.
- **HyDE (Hypothetical Document Embeddings):** Generates a synthetic answer paragraph at query time and embeds *that draft* rather than the short user question. While closing vocabulary mismatch, query-time generation adds latency and risks factual drift if the draft invents wrong numbers.
- **Reverse HyDE:** Shifts the LLM call offline at **index time** by generating synthetic candidate questions for every chunk and storing them in the index. Runtime queries enjoy sub-50ms question-to-question vector matching — trading off higher indexing compute and larger index storage (`index bloat`).

## Hybrid search + worked Python RRF implementation

<figure class="kunling-figure" id="query-intent-hybrid-rerank-figure">
<div class="diagram-scroll-frame">
<img src="figures/03b-query-intent-hybrid-rerank.svg" alt="Hybrid retrieval diagram routing rewritten query to parallel Dense Vector DB (semantic vectors) and BM25 Lexical Index (exact terms/IDs) merged via Reciprocal Rank Fusion k=60 into top-k context." loading="eager" decoding="async">
</div>
<figcaption>Figure 3 · Parallel Dense + Okapi BM25 retrieval fused cleanly via parameter-free Reciprocal Rank Fusion (k = 60). <a href="figures/03b-query-intent-hybrid-rerank.svg">Open full-size SVG →</a> · <a href="figures/03b-query-intent-hybrid-rerank.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

Notice how cleanly Okapi BM25 and Reciprocal Rank Fusion compose in pure Python without needing score normalization heuristics:

```python
import math
from collections import Counter

def okapi_bm25_scores(query_tokens: list[str], docs: list[list[str]], k1: float = 1.5, b: float = 0.75) -> list[float]:
    n_docs = len(docs)
    avgdl = sum(len(d) for d in docs) / max(1, n_docs)
    df = Counter(term for doc in docs for term in set(doc))
    tfs = [Counter(doc) for doc in docs]
    scores = []
    for doc, tf in zip(docs, tfs):
        score = 0.0
        for term in query_tokens:
            if tf[term] == 0:
                continue
            idf = math.log((n_docs - df[term] + 0.5) / (df[term] + 0.5) + 1.0)
            num = tf[term] * (k1 + 1.0)
            den = tf[term] + k1 * (1.0 - b + b * len(doc) / avgdl)
            score += idf * (num / den)
        scores.append(round(score, 4))
    return scores

def rrf_fuse(dense_ranked: list[str], bm25_ranked: list[str], k: int = 60) -> list[tuple[str, float]]:
    fused: dict[str, float] = {}
    for ranked in (dense_ranked, bm25_ranked):
        for rank, doc_id in enumerate(ranked, start=1):
            fused[doc_id] = fused.get(doc_id, 0.0) + 1.0 / (k + rank)
    return sorted(fused.items(), key=lambda x: x[1], reverse=True)
```

## Top-k is a ranking budget, not a quality guarantee

Suppose first-pass retrieval retrieves the top `50` candidates (`high num_chunks`) so true matches survive coarse bi-encoder bottlenecks. Sending all `50` chunks into an LLM bloats prefill cost and induces middle-context neglect. Adding a **Stage-2 Reranker** compresses `50` candidates down into the cleanest `top_k = 5`:

<figure class="kunling-figure" id="biencoder-to-crossencoder-figure">
<div class="diagram-scroll-frame">
<img src="figures/03d-biencoder-to-crossencoder-rerank.svg" alt="Anyscale two-stage retrieval and reranking architecture: Query flows to Embedding Model and Vector DB producing high num_chunks=50 retrieved contexts, while Reranker predicts relevance tags to reorder them into amber top_k=5 Reranked contexts for the LLM." loading="eager" decoding="async">
</div>
<figcaption>Figure 4 · Two-stage recall to reranking: retrieve broadly (num_chunks = 50), rerank via deep token interaction, and feed top_k = 5 to the LLM. <a href="figures/03d-biencoder-to-crossencoder-rerank.svg">Open full-size SVG →</a> · <a href="figures/03d-biencoder-to-crossencoder-rerank.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

### Choosing among three reranking paradigms

Teams frequently ask whether to deploy a **Cross-Encoder**, **ColBERT late interaction**, or a **Listwise LLM-as-a-Reranker**. Their architectural tradeoffs depend strictly on token-interaction cost and latency budget:

<figure class="kunling-figure" id="reranking-paradigms-colbert-figure">
<div class="diagram-scroll-frame">
<img src="figures/03f-reranking-paradigms-colbert.svg" alt="Three-column comparison diagram contrasting Listwise LLM-as-a-Reranker (zero-shot JSON ranking), Deep Cross-Encoder BGE ([CLS] Query [SEP] Doc full cross-attention), and ColBERT Late Interaction (precomputed document token matrices + MaxSim scoring)." loading="eager" decoding="async">
</div>
<figcaption>Figure 5 · Three reranking architectures: Listwise LLM zero-shot flexibility, BGE Cross-Encoder accuracy, and ColBERT precomputable MaxSim speed. <a href="figures/03f-reranking-paradigms-colbert.svg">Open full-size SVG →</a> · <a href="figures/03f-reranking-paradigms-colbert.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

## Domain adaptation: fine-tuning embeddings with MNRL

If domain terminology causes semantic mismatch — for instance, internal filings say *"Project Titan"* while users ask about *"the Q4 initiative"* — a generic public embedding checkpoint often stalls even under hybrid search. Anyscale recommends selecting a strong MTEB baseline and **fine-tuning on domain pairs** using **MultipleNegativesRankingLoss (MNRL)**:

<figure class="kunling-figure" id="embedding-finetuning-mnrl-figure">
<div class="diagram-scroll-frame">
<img src="figures/03e-embedding-finetuning-mnrl.svg" alt="Domain embedding adaptation pipeline: an open-source LLM synthesizes (query, positive_doc) pairs from domain chunks, fine-tunes a base MTEB encoder with MultipleNegativesRankingLoss using in-batch negatives, and aligns domain terms in production Vector DB." loading="eager" decoding="async">
</div>
<figcaption>Figure 6 · Domain embedding fine-tuning using LLM-synthesized (query, positive_document) pairs and contrastive MultipleNegativesRankingLoss. <a href="figures/03e-embedding-finetuning-mnrl.svg">Open full-size SVG →</a> · <a href="figures/03e-embedding-finetuning-mnrl.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

<div class="math-formula"><code>L<sub>MNRL</sub> = -(1 / B) &Sigma;<sub>i=1..B</sub> log [ exp(cos(q<sub>i</sub>, d<sub>i</sub><sup>+</sup>) / &tau;) / &Sigma;<sub>j=1..B</sub> exp(cos(q<sub>i</sub>, d<sub>j</sub>) / &tau;) ]</code></div>

```python
from sentence_transformers import SentenceTransformer, InputExample, losses
from torch.utils.data import DataLoader

model = SentenceTransformer("BAAI/bge-base-en-v1.5")
train_examples = [
    InputExample(texts=["What drove Q4 Initiative capex?", "Project Titan capital expenditures reached $1.4B in Q4."]),
    InputExample(texts=["Which quarter triggered margin compression?", "Q2 FY25 gross margin dipped due to Hopper transition costs."]),
]
loader = DataLoader(train_examples, shuffle=True, batch_size=16)
train_loss = losses.MultipleNegativesRankingLoss(model)
model.fit(train_objectives=[(loader, train_loss)], epochs=2, warmup_steps=100)
```

<div class="compare-pair">
  <div class="compare-card is-positive">
    <p class="compare-badge">VERIFIED PATTERN · FILTER + HYBRID RRF + RERANK</p>
    <p class="compare-title">Filter metadata first, fuse Dense + BM25 via RRF, then rerank Top-50</p>
    <p>Metadata predicates strip out wrong-year decoys before ranking; BM25 captures exact IDs/dates; and Cross-Encoder/ColBERT promotes the precise evidence passage cleanly.</p>
  </div>
  <div class="compare-card is-negative">
    <p class="compare-badge">COMMON ANTI-PATTERN · SCORE THRESHOLD ALONE</p>
    <p class="compare-title">Treating raw cosine >= 0.80 as probabilistic confidence on unfiltered indexes</p>
    <p>Cosine magnitudes shift across models, chunk sizes, and fiscal decoys — so an unfiltered 0.84 FY25 match still beats a valid 0.79 FY26 passage.</p>
  </div>
</div>

## Inspect exact 384-d similarity in the Browser Lab

Remember our architectural boundary inside the embedded lab below: **WebGPU embeddings** and **Pure-JS BM25 preview** remain separate explicit actions (`bm25-retrieval.mjs` never runs as a silent fallback for dense WebGPU), letting you inspect exact query-to-passage dot products coordinate by coordinate.

<figure class="architecture-figure" id="browser-ranking-lab" aria-label="Browser lab for the similarity walkthrough">
<div class="figure-heading"><span class="figure-status">TRY IT / COMPUTATION NOTEBOOK</span><h2>Inspect one passage, coordinate by coordinate.</h2></div>
<iframe src="browser-rag/inspector.html" title="Browser RAG lab — inspect actual query and passage similarity" loading="lazy"></iframe>
<details class="chapter-note"><summary>How to use this lab and interpret its result</summary><p>Choose your own PDF and explicitly build, embed and query its passages. Then open Notebook → Inspect how similarity selects passages to compare the complete ranking and one passage's component products.</p></details><figcaption>The lab uses the reader's device and the host's build profile. Model preparation starts through your actions; no worked-example vectors are inserted into an empty session. <a href="browser-rag/inspector.html">Open the lab full-size →</a> · <a href="07-operational-receipts.html">Follow the execution walkthrough →</a>. A retrieved passage or generated draft still needs checking against the original source.</figcaption>
</figure>

<aside class="summary-card" aria-label="Key engineering takeaways">
  <p class="summary-kicker">KEY ENGINEERING TAKEAWAYS</p>
  <div class="summary-grid">
    <div class="summary-item"><strong>1. Filter Before Top-K</strong><p>Use exact fiscal period, category, and doc predicates prior to ANN vector search.</p></div>
    <div class="summary-item"><strong>2. RRF Bridges Scale Mismatch</strong><p>Combine dense semantic vectors with Okapi BM25 without fragile score normalization.</p></div>
    <div class="summary-item"><strong>3. Fine-Tune &amp; Rerank Intentionally</strong><p>Use ColBERT/Cross-Encoders for ordering precision and MNRL pairs for domain vocabulary gaps.</p></div>
  </div>
</aside>

<div class="gz-callout is-verify">
<p class="gz-callout-title">Unseen-Case Self-Check (Predict Before Inspecting)</p>
<p>Passage <code>P_a</code> ranks <code>#1</code> in Dense Cosine search and <code>#10</code> in BM25 lexical search; Passage <code>P_b</code> ranks <code>#4</code> in Dense and <code>#2</code> in BM25. Under Reciprocal Rank Fusion with smoothing constant <code>k = 60</code>, which passage wins — and what are both exact RRF totals?</p>
</div>

<details class="chapter-note">
<summary>Check your prediction: RRF arithmetic step-by-step</summary>
<p>For <code>P_a</code>: <code>1 / (60 + 1) + 1 / (60 + 10) = 0.01639 + 0.01429 = 0.03068</code>. For <code>P_b</code>: <code>1 / (60 + 4) + 1 / (60 + 2) = 0.01563 + 0.01613 = 0.03176</code>. Passage <code>P_b</code> wins (<code>0.03176 &gt; 0.03068</code>) because balanced strength across semantic + exact lexical matching beats a single-signal <code>#1</code> spike.</p>
</details>

## Pre-Scoring Authorization: Why RBAC Must Run Before RRF

Just as cosine rank order cannot prove factual confidence, **post-filtering after top-k retrieval cannot enforce access control safely**. In our production `bge-m3` + SQLite FTS5 hybrid index (`5,562` multi-domain chunks), injecting `WHERE domain IN (...)` *before* BM25 and dense RRF (`k = 60`) prevents unauthorized internal documents from occupying top-k slots, starving low-privilege callers, or leaking document existence. Try toggling pre-filter vs. post-filter live in the [Multi-System Glass-Box Lab](browser-rag/systems-lab.html) and read the full derivation in [WeFlow-Harness Ch. 02](blog-weflow-02-rbac-ledger.html).
