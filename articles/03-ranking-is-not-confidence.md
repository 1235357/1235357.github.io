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

The Notebook asks how much consolidated revenue and Data Center Compute revenue **Horizon Photonics** reported in Q1 FY2026 compared with Q1 FY2025. With **Dense** retrieval and **all periods**, its first result scores **0.631381**. The passage gives a customer concentration limit for the full FY2025 year. It supplies neither quarterly total. The score explains why the passage comes first in this run. Reading the passage tells you whether it can answer the question. Horizon Photonics and its filings are synthetic teaching material. [Question and source corpus](https://github.com/1235357/1235357.github.io/blob/a6b103a3019502afef67a35efba066e093f3308d/browser-rag/notebook-corpus.mjs)

<div class="notebook-callout">
<span><strong>Reproduce the trace in the Notebook.</strong> Choose <em>All Collections (64 Docs)</em>. Select preset 2, <em>Period Isolation: Q1 FY2026 Revenue vs Q1 FY2025</em>, then follow the three settings below in In [4].</span>
<a href="browser-rag/notebook.html?preset=preset-period-drift-q1#cell-retrieval">Load the period-decoy example in In [4] →</a>
</div>

<a id="first-understand-the-exact-calculation"></a>

## Change one setting at a time

1. Reset the Notebook if you have edited the corpus or settings. Choose **All Collections (64 Docs)**, select preset 2 and leave the default `section-table` chunking at size 360 with overlap 64. Leave **Query Rewrite** on and **HyDE Expansion** and **Multi-Query** off. Keep **Top-K** at 5.
2. In In [4], choose **Dense** and change **Period Filter** to **all periods**. Find the first result in the dense column. Change only the period filter to **Q1 FY2026** and read the new first result.
3. Return to **all periods**. Compare **Hybrid RRF** with **Hybrid + Rerank**. Open **Inspect Raw Intermediate JSON · Cell [4]** and compare the first `selectedCandidates` record. Save its `chunkId`, `fiscalPeriod`, and relevant score. For the full passage, use the Notebook's **[2] Chunking** link. Under **Inline Span & Overlap Highlighter**, select the document in **Inspect doc** and look for the exact `chunkId`. The card in [4] shows a preview and opens the ranking math.

| In [4] settings | First selected passage | What it supports |
| :--- | :--- | :--- |
| Dense, all periods | `fin-fy2025-ops::p2::u16-651-772`, cosine **0.631381** | A 6% limit for an FY2025 category of customer deployments. The requested quarterly revenue amounts are absent. |
| Dense, Q1 FY2026 | `fin-q1-fy2026::p3::u16-0-211`, cosine **0.603122** | A product shipment contribution of 14% in Q1 FY2026. The requested quarterly revenue amounts are absent. |
| Hybrid RRF, all periods | The same Q1 FY2026 product-ramp passage, RRF **0.031754** | The product fact is unchanged. Fusion moved it ahead of other candidates. |
| Hybrid + Rerank, all periods | `fin-q1-fy2026::p1::u16-696-978`, RRF **0.030310**, final score **0.042363** | The **Data Center Compute** row supplies **3,560** and **2,410** in the Q1 FY2026 and Q1 FY2025 columns. The header specifies millions of dollars. |

The period filter narrows **1,204** candidate chunks to **18** in this run. The product-ramp passage keeps the same cosine score (**0.603122**) and moves from dense rank 2 to dense rank 1. It still supplies a product share. Eligibility and answer support are two checks. The Q1 FY2026 document can also contain a Q1 FY2025 comparison value, so read the column headers after filtering by the document's period label. [Filtering, scoring and ranking](https://github.com/1235357/1235357.github.io/blob/a6b103a3019502afef67a35efba066e093f3308d/browser-rag/notebook-engine.mjs#L936-L1145)

To answer the consolidated part, read the separate narrative span `fin-q1-fy2026::p1::u16-161-305`. It gives **4,480** versus **3,180** million dollars in the same two quarters. The row and the narrative span answer different parts of the original question. The suffixes in each ID identify an exact page and UTF-16 span in the fixture. They let you compare the retrieval trace with the source.

<figure class="kunling-figure" id="ranking-vs-threshold-figure">
<div class="diagram-scroll-frame">
<img src="figures/03-ranking-vs-threshold.svg" alt="Three Notebook runs show why the top annual note and quarterly product note cannot answer the question. The reranked table supplies the Data Center Compute comparison only." loading="eager" decoding="async">
</div>
<figcaption>Figure 1. Follow each row from the Notebook settings to the first hit, then check what the hit actually says. The first two rows use cosine scores. The last uses a reranking score and supports only the segment comparison. <a href="figures/03-ranking-vs-threshold.svg">Open full-size SVG →</a> · <a href="figures/03-ranking-vs-threshold.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

<a id="system-functional-decomposition-diagram-nodes-1-6"></a>

### What each stage can establish

- **Query transformation** determines what text the retrievers search for. Read the resolved query before comparing scores.
- **Candidate filtering** selects eligible chunks. Preserve the company's identity, exact period, and document access rules where those fields are available.
- **Retrieval and reranking** decide which passages to inspect first. A high score provides a reason to inspect that passage.
- **Source verification** checks issuer, period, metric, unit, and the exact value or wording for each part of the final answer.

## Fixing misunderstood user intent: Rewrite, Multi-Query, HyDE

In the worked trace, query rewriting appends <em>quarterly three months</em>. Compare the original and rewritten query in **Query Transformation & Expansion Pipeline**. Try a second run with **Query Rewrite** off while leaving the period filter and retrieval mode fixed. If the first result changes, check which words changed and whether the new passage supplies the requested amounts. An acronym expansion can help retrieval while the fiscal period still needs its own check. [Notebook query transformation](https://github.com/1235357/1235357.github.io/blob/a6b103a3019502afef67a35efba066e093f3308d/browser-rag/notebook-engine.mjs#L838-L932)

<figure class="kunling-figure" id="query-transformation-hyde-figure">
<div class="diagram-scroll-frame">
<img src="figures/03c-query-transformation-hyde.svg" alt="Three ways to formulate a query before looking up passages, with a separate path for precomputed hypothetical questions." loading="eager" decoding="async">
</div>
<figcaption>Figure 2. Trace what each transformation actually changes in the query. Compare the output of the rewrite in In [4] with the passages found after the change. <a href="figures/03c-query-transformation-hyde.svg">Open full-size SVG →</a> · <a href="figures/03c-query-transformation-hyde.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

Production systems can search several rewritten questions or embed a generated hypothetical answer to surface documents that use different terms. The Notebook's **Multi-Query** mode combines its constructed variants into a search string, and its **HyDE Expansion** blends a deterministic hypothetical passage into the query vector. Use the transformed strings to understand why a candidate moved. The generated search text gives no source for the financial answer. [Retrieval strategies and trade-offs](https://docs.anyscale.com/rag/quality-improvement/retrieval-strategies)

## Hybrid search + worked Python RRF implementation

Dense cosine ranks chunks by closeness in vector space. The baseline Notebook uses its deterministic **64-dimensional** encoder for this trace. BM25 ranks by indexed terms, their rarity, and how often they occur in a chunk, with document-length normalization. RRF combines positions in the ranked lists so the raw cosine and BM25 values keep their separate meanings. A chunk absent from a contributing list receives no term for that list.

<figure class="kunling-figure" id="query-intent-hybrid-rerank-figure">
<div class="diagram-scroll-frame">
<img src="figures/03b-query-intent-hybrid-rerank.svg" alt="Dense and lexical searches produce separate ranked lists. Rank fusion combines the lists before candidates are handed to later stages." loading="eager" decoding="async">
</div>
<figcaption>Figure 3. Follow the separate rankings to the fusion step. Read the ranks for one candidate before looking at the combined score. <a href="figures/03b-query-intent-hybrid-rerank.svg">Open full-size SVG →</a> · <a href="figures/03b-query-intent-hybrid-rerank.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

For the **all periods** run, the annual distraction ranks first in Dense and 62nd in BM25. The product-ramp passage ranks second and fourth. These two sums from the participating lists explain why their ordering changes under fusion:

```python
def rrf_score(*ranks, k=60):
    return sum(1 / (k + rank) for rank in ranks)

print(f"{rrf_score(1, 62):.6f}")  # 0.024590: annual customer-concentration passage
print(f"{rrf_score(2, 4):.6f}")   # 0.031754: quarterly product-ramp passage
```

The two-quarter segment table has Dense rank 5 and BM25 rank 7 under those settings. Its RRF score is **0.030310**. Switching to **Hybrid + Rerank** adds **0.012053** to the table's score and promotes it to first place. The Notebook implements this boost as a scoring heuristic. Its result can be compared with the two earlier rankings using the **Candidate Score Breakdown** chart and `rrfScore` versus `finalScore` in the JSON. The next step is still to read the two quarter labels and the cell values.


## Top-k is a ranking budget, not a quality guarantee

Top-K is the number of candidates handed to the next stage. A larger budget gives a buried passage another chance to reach the prompt, and it can add more distracting text. With a fixed budget, improving the ordering helps only if the relevant span makes it into the candidate pool. For a wrong answer, first check whether the target passage is missing, retrieved but ranked too low, or present with a value that was read from the wrong column.

<figure class="kunling-figure" id="biencoder-to-crossencoder-figure">
<div class="diagram-scroll-frame">
<img src="figures/03d-biencoder-to-crossencoder-rerank.svg" alt="Two-stage architecture with a larger retrieved set and a smaller reranked set." loading="eager" decoding="async">
</div>
<figcaption>Figure 4. Locate the two budgets in the pipeline. Its top 50 and top 5 are illustrative. The Notebook trace uses its own Top-K control. <a href="figures/03d-biencoder-to-crossencoder-rerank.svg">Open full-size SVG →</a> · <a href="figures/03d-biencoder-to-crossencoder-rerank.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

### Choosing among three reranking paradigms

A **cross-encoder** reads the query and each candidate together to score the pair. A **late-interaction** model such as ColBERT can precompute document token representations and compare those tokens at query time. A **listwise reranker** considers multiple candidate passages together. These are ways of changing order. The Notebook's heuristic is the comparison you can reproduce here. [Anyscale's reranking approaches](https://docs.anyscale.com/rag/quality-improvement/retrieval-strategies)

<figure class="kunling-figure" id="reranking-paradigms-colbert-figure">
<div class="diagram-scroll-frame">
<img src="figures/03f-reranking-paradigms-colbert.svg" alt="Three ways of scoring a retrieved candidate set, with different treatment of query and document tokens." loading="eager" decoding="async">
</div>
<figcaption>Figure 5. Compare what each reranker scores and what information it needs at query time. <a href="figures/03f-reranking-paradigms-colbert.svg">Open full-size SVG →</a> · <a href="figures/03f-reranking-paradigms-colbert.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

## Domain adaptation: fine-tuning embeddings with MNRL

Consider adapting the encoder if eligible passages consistently rank low because the corpus and users use different terms. Build a reviewable set of paired questions and relevant passages, then measure retrieval on separate queries before and after training. With **MultipleNegativesRankingLoss**, each paired passage is a positive and other passages in its batch serve as negatives. Review for duplicate positives or questions that share a correct passage before using those batches. A model that learns domain terms still needs the original quarter, row and unit at answer time.

<figure class="kunling-figure" id="embedding-finetuning-mnrl-figure">
<div class="diagram-scroll-frame">
<img src="figures/03e-embedding-finetuning-mnrl.svg" alt="An example of pairing domain questions with supporting passages for contrastive encoder training." loading="eager" decoding="async">
</div>
<figcaption>Figure 6. Follow the training pairs into the embedding model. Separate the pairs used to train from the queries used to evaluate retrieval. <a href="figures/03e-embedding-finetuning-mnrl.svg">Open full-size SVG →</a> · <a href="figures/03e-embedding-finetuning-mnrl.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

## Inspect exact 384-d similarity in the Browser Lab

The Notebook trace above uses the built-in 64-dimensional demonstration. The embedded inspector below works with a PDF you choose. It exposes the actual query and passage vectors for the local **384-dimensional** encoder path when you explicitly prepare assets, build chunks, embed and query. **Pure-JS BM25** is a separate mode. Open **Inspect how similarity selects passages** and compare the component products with the text of one ranked result.

<figure class="architecture-figure" id="browser-ranking-lab" aria-label="Browser lab for the similarity walkthrough">
<div class="figure-heading"><span class="figure-status">TRY IT / COMPUTATION NOTEBOOK</span><h2>Inspect one passage, coordinate by coordinate.</h2></div>
<iframe src="browser-rag/inspector.html" title="Browser RAG lab — inspect actual query and passage similarity" loading="lazy"></iframe>
<details class="chapter-note"><summary>How to use this lab and interpret its result</summary><p>Choose your own PDF and explicitly build, embed and query its passages. Then open Notebook → Inspect how similarity selects passages to compare the complete ranking and one passage's component products.</p></details><figcaption>The lab uses the reader's device and the host's build profile. Model preparation starts through your actions; no worked-example vectors are inserted into an empty session. <a href="browser-rag/inspector.html">Open the lab full-size →</a> · <a href="07-operational-receipts.html">Follow the execution walkthrough →</a>. A retrieved passage or generated draft still needs checking against the original source.</figcaption>
</figure>

## Decide whether a high-ranked passage supports a new question

The Notebook has a separate preset, **8. Unanswerable Guardrail: Audited FY2027 Yen Outlook**. It asks for audited FY2027 net income guidance in Japanese yen. Before opening In [7], predict what you would do if In [4] returned a familiar issuer and an attractive score on FY2025 balance-sheet text. What source would change your decision? Select **Hybrid + Rerank**, leave **all periods** and the worked-example defaults in place, and compare **Inspect Raw Intermediate JSON** for Cells [4] and [7].

<details class="chapter-note">
<summary>Check yourself</summary>

Cell [4] ranks `fin-fy2025-10k::p3::u16-0-285` first with RRF **0.031498**. That chunk gives older cash and liquidity information. An eligible disclosure for the requested issuer, audit status, reporting period, metric and currency would be needed to answer. In the built-in fixture, Cell [7] reports **REFUSE** with **0 citations**. Its rule-based verifier recognizes the explicit `FY2027` and `Japanese Yen` markers. The result shows how this predefined case is handled. A different unanswerable query still needs source review. [Notebook verification rules](https://github.com/1235357/1235357.github.io/blob/a6b103a3019502afef67a35efba066e093f3308d/browser-rag/notebook-engine.mjs#L1979-L2027)

</details>

## Pre-Scoring Authorization: Why RBAC Must Run Before RRF

Filtering a shared top-k list can leave too few eligible results because excluded documents already occupied candidate slots. WeFlow's SQLite reference filters by domain in its lexical query. Its hybrid route restricts dense rows by domain, retrieves a shared FTS list, and filters that text list before fusion. The browser exercise isolates the top-k effect with a small example. [Glass-Box Lab](browser-rag/systems-lab.html) · [WeFlow-Harness Ch. 02](blog-weflow-02-rbac-ledger.html).
