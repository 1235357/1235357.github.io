---
title: "Which passage answers the question?"
aliases: [Similarity ranking, hybrid RRF, reranking, and embedding fine-tuning]
category: technical-article
domain: financial-rag
status: published
created: 2026-10-04
updated: 2026-12-26
source_type: implementation-and-course-review
metadata_version: 2
tags: [nu-mscs, type/article, domain/financial-rag, retrieval, reranking, learning]
---

# Which passage answers the question?

<a id="ranking-is-not-confidence"></a>

A colleague preparing a sales review asks for two figures. How much revenue did Horizon Photonics earn in the first quarter of fiscal 2026? How much came from its Data Center Compute division? One passage mentions the division and the right quarter. It gives a figure of **14%**.

The rest of the sentence matters. One product accounted for 14% of the division’s revenue. The colleague needs two dollar amounts. A passage can name the right company, division and quarter and still leave both cells in a spreadsheet empty.

<div class="notebook-callout">
<span><strong>Follow the two amounts.</strong> Preset 2 also asks for the same quarter a year earlier. In cell 4, look for the product note on page 3 and the revenue table on page 1. Cell 6 shows the columns used in the calculation.</span>
<a href="browser-rag/notebook.html?preset=preset-period-drift-q1#cell-retrieval">Open the quarterly revenue example →</a>
</div>

<a id="first-understand-the-exact-calculation"></a>

## Follow the report from page 3 to page 1 {#why-top-1-cosine-still-misses-the-target-period}

Horizon Photonics is fictional. In its sample quarterly report, page 3 describes the product launch. Page 1 gives company revenue in a sentence and shows the divisions in a table. The table has one column for each quarter. Read across the Compute row first, then add all three divisions within each column.

| Revenue in millions of US dollars | Q1 FY2026 | Q1 FY2025 |
| --- | ---: | ---: |
| Data Center Compute | 3,560 | 2,410 |
| Edge and Campus Networking | 560 | 490 |
| Sovereign Cloud Systems | 360 | 280 |
| **Company total** | **4,480** | **3,180** |

The totals agree with the sentence on page 1. The original table contains only the three divisions. The last line above shows each sum. Quoting 3,560 as company revenue would lose the other 920 million dollars.

Now change only the question. What share of Compute revenue came from the new product? Page 3 supplies the 14% directly. Page 1 cannot identify that product’s contribution. What counts as supporting evidence changed while the report stayed still.

<figure class="kunling-figure" id="ranking-vs-threshold-figure">
<div class="diagram-scroll-frame">
<img src="figures/03-ranking-vs-threshold.svg" alt="Three historical search examples lead to an annual customer note, a quarterly product note and the quarterly segment table." loading="eager" decoding="async">
</div>
<figcaption>Figure 1 · An earlier illustration of the same question. The annual note covers a different period. The product passage gives a share. The Compute row supplies the division’s sales. The scores and passage counts belong to that illustration. <a href="figures/03-ranking-vs-threshold.svg">Open full-size SVG →</a> · <a href="figures/03-ranking-vs-threshold.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

<a id="system-functional-decomposition-diagram-nodes-1-6"></a>

### What the search filter changes {#what-each-retrieval-lever-controls}

A **passage** is a piece of a source page that the search can rank. Cell 4 first limits the eligible passages by collection and report period. Selecting Q1 FY2026 excludes the annual FY2025 report. The quarterly report still contains a Q1 FY2025 comparison column. That distinction explains how the reader can compare quarters even with only one report selected.

A separate lookup in [cell 6](browser-rag/notebook.html#cell-structured) reads the collection’s tables. It uses the periods in the question to choose columns. Changing the passage filter alone leaves that question untouched. To trace a number, check the period on the selected column as well as the report title.

## How the question changes before search {#query-transformation-rewrite-multi-query-and-hyde}

“Q1” and “three months” can refer to the same period. In preset 2 the notebook’s rewrite rule adds `quarterly`, `three` and `months`. The original question stays visible so a reader can check whether those additions preserve the request.

The **Multi-Query** option builds two extra phrases and joins them to the rewritten question for one search. **Hypothetical document embeddings** (HyDE) use a possible answer to suggest vocabulary found in a source. Here JavaScript fills a template and blends its vector with the question vector. No language model writes that passage. Only the retrieved report can support the sales figures.

<figure class="kunling-figure" id="query-transformation-hyde-figure">
<div class="diagram-scroll-frame">
<img src="figures/03c-query-transformation-hyde.svg" alt="The diagram compares rewriting, multiple phrasings and a hypothetical passage. A separate route prepares possible questions at indexing time." loading="eager" decoding="async">
</div>
<figcaption>Figure 2 · The general design allows separate searches and generated text. This notebook combines the phrases and uses a fixed template. The invented text guides retrieval. <a href="figures/03c-query-transformation-hyde.svg">Open full-size SVG →</a> · <a href="figures/03c-query-transformation-hyde.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

## Combining a word match with a vector match {#hybrid-search-and-exact-reciprocal-rank-fusion-rrf}

Suppose one passage repeats the exact product code `SKU-OPT-1600`. A second passage describes the same shipment using broader terms. **BM25** rewards matching words, with weights that depend on their frequency and the passage length. The notebook’s **Dense** mode represents each passage and question with 64 numbers derived from words, word fragments and concept groups. It compares their directions using cosine similarity.

A cosine can range from −1 to 1. A score of 0.8 gives no probability that the passage contains the correct amount. BM25 has a different scale. **Reciprocal rank fusion** (RRF) lets each list contribute according to the passage’s position on that list.

<figure class="kunling-figure" id="query-intent-hybrid-rerank-figure">
<div class="diagram-scroll-frame">
<img src="figures/03b-query-intent-hybrid-rerank.svg" alt="Two lists rank the same passages by vector similarity and by word matches. The fusion step combines their positions." loading="eager" decoding="async">
</div>
<figcaption>Figure 3 · A passage earns a contribution from each list that includes it. Its original scores can be read separately. <a href="figures/03b-query-intent-hybrid-rerank.svg">Open full-size SVG →</a> · <a href="figures/03b-query-intent-hybrid-rerank.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

For a small worked example, give a passage at position `r` a contribution of `1 / (60 + r)`. The first position is 1. The constant 60 limits the advantage of a first-place finish. A passage absent from a list earns zero from that list.

| Illustrative passage | Vector rank | Word rank | Fused score |
| --- | ---: | ---: | ---: |
| Product description | 1 | 62 | 1/61 + 1/122 = 0.024590 |
| Quarterly results | 2 | 4 | 1/62 + 1/64 = 0.031754 |

The quarterly results win because both searches place them near the front. The ranks in this calculation are teaching inputs. Cell 4 shows the positions used for the current collection. The [retrieval guide](https://docs.anyscale.com/rag/quality-improvement/retrieval-strategies) describes other ways to combine search methods.

## What a second ranking can change {#top-k-is-a-ranking-budget-not-a-quality-guarantee}

In a two-stage search, the first stage might send 50 passages to a second model and keep five for the answer. The second model can promote the fiftieth passage. It never sees the fifty-first. The number kept at each step is often called **top K**, where K is the number of places available.

<figure class="kunling-figure" id="biencoder-to-crossencoder-figure">
<div class="diagram-scroll-frame">
<img src="figures/03d-biencoder-to-crossencoder-rerank.svg" alt="An example system sends 50 retrieved passages to a second model, then retains five for the answer." loading="eager" decoding="async">
</div>
<figcaption>Figure 4 · A shortlist limits what a second model can recover. The example sizes illustrate a possible deployment. <a href="figures/03d-biencoder-to-crossencoder-rerank.svg">Open full-size SVG →</a> · <a href="figures/03d-biencoder-to-crossencoder-rerank.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

The notebook uses a simpler method. **Hybrid + Rerank** scores the eligible passages with rules for dates, identifiers, adjacent words and table boundaries. It also considers how strong a passage’s word match was relative to the best one. Only then does it keep the requested number of passages. Moving a slider here does not run a trained reranking model.

A **cross-encoder** reads a question and a passage together. **ColBERT** keeps token vectors for the passage and sums the strongest match for each question token. A **listwise** model sees several candidates at once. To compare these designs fairly, give them the same candidates and record which relevant passages survive and how long each request takes.

<figure class="kunling-figure" id="reranking-paradigms-colbert-figure">
<div class="diagram-scroll-frame">
<img src="figures/03f-reranking-paradigms-colbert.svg" alt="Three alternatives compare a question with one passage, individual tokens or a list of candidates." loading="eager" decoding="async">
</div>
<figcaption>Figure 5 · These designs differ in what they can compute before a question arrives. The diagram gives design choices. It contains no accuracy or latency measurements for this notebook. <a href="figures/03f-reranking-paradigms-colbert.svg">Open full-size SVG →</a> · <a href="figures/03f-reranking-paradigms-colbert.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

### When training might help {#when-to-fine-tune-the-embedding-model-mnrl}

If the correct table rarely reaches the shortlist, check whether the index includes its headings and whether a filter excluded its report. Training an encoder cannot recover text that never entered the index.

When vocabulary is the problem, a training example can pair a question with a passage that answers it. Multiple negatives ranking loss (MNRL) encourages that pair to score above other pairings in the same batch. Here the revenue sentence and the table can both support company revenue. Treating either as an incorrect match could penalize a useful result. Review the pairs and reserve different questions for evaluation.

<figure class="kunling-figure" id="embedding-finetuning-mnrl-figure">
<div class="diagram-scroll-frame">
<img src="figures/03e-embedding-finetuning-mnrl.svg" alt="A training batch pairs each question with a relevant passage and compares it with other passages in the batch." loading="eager" decoding="async">
</div>
<figcaption>Figure 6 · Before using another passage as a negative example, check that it cannot also answer the question. Evaluate on questions held outside training. <a href="figures/03e-embedding-finetuning-mnrl.svg">Open full-size SVG →</a> · <a href="figures/03e-embedding-finetuning-mnrl.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

## Reading the current result beside the earlier version {#applied-in-my-project}

At [revision 8c65b74](https://github.com/1235357/1235357.github.io/blob/8c65b74ee1849a00cf496c39638653c40522e2e0/browser-rag/notebook-engine.mjs#L1083-L1102), the reranker added rule-based adjustments to the fused score. The current [JavaScript implementation](https://github.com/1235357/1235357.github.io/blob/main/browser-rag/notebook-engine.mjs) also adds a bounded contribution from the BM25 score. The index can change too. Figure 1 preserves an earlier example and should not be used as a list of expected ranks.

For a reproducible comparison, keep preset 2, the index, the report filter and the passage budget fixed. Switch from Hybrid to Hybrid + Rerank. Follow the same passage by document, page and text. A move up the list changes when a reader sees it. The amount it supports still depends on its row and column.

The separate PDF inspector below accepts a local document. Its optional WebGPU path uses a 384-dimensional model. Those coordinates belong to a different search from the notebook’s local projection.

<figure class="architecture-figure" id="browser-ranking-lab" aria-label="Browser lab for the similarity walkthrough">
<div class="figure-heading"><span class="figure-status">TRY IT / COMPUTATION NOTEBOOK</span><h2>Inspect one passage, coordinate by coordinate.</h2></div>
<iframe src="browser-rag/inspector.html" title="Browser RAG lab — inspect actual query and passage similarity" loading="lazy"></iframe>
<figcaption>Select a PDF, build chunks, run BM25 or explicit 384-d WebGPU embeddings, and inspect component products against the raw source text. <a href="browser-rag/inspector.html">Open full-size →</a> · <a href="07-operational-receipts.html">Execution contracts →</a>.</figcaption>
</figure>

In [WeFlow’s two search paths](blog-weflow-02-rbac-ledger.html), a client can have permission to read a guide and still miss it in the search results. [Financial RAG](projects/financial-rag.html) raises an earlier question. Which reports did the service actually open?

<div class="gz-callout is-verify">
<p class="gz-callout-title">Where the evidence ends</p>
<p>Preset 8 asks for audited FY2027 guidance in Japanese yen. The sample library contains older reports. A search can still return familiar passages. Cell 7 declines this request and supplies no citations.</p>
</div>

<details class="chapter-note">
<summary>Why an empty answer can be useful</summary>
<p>The rule recognizes the unsupported request. It gives the reader a chance to find the missing report. A successful refusal on this example leaves other unsupported questions to be checked separately.</p>
</details>
