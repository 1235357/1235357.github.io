---
title: "Labels before scores"
aliases: [Retrieval metrics, RAG triad, LLM-as-a-judge calibration, and Ray batch evaluation]
category: technical-article
domain: financial-rag
status: published
created: 2026-10-04
updated: 2026-12-11
source_type: implementation-and-course-review
metadata_version: 2
tags: [nu-mscs, type/article, domain/financial-rag, evaluation, ray, learning]
---

# Labels before scores

The Notebook can report **48 passing cases out of 48** while a draft still uses a FY2025 table to answer a FY2023 question. In `eval-07`, hybrid retrieval puts the labeled FY2023 document first. The separate table lookup nevertheless returns `tbl-income-fy2025`, and the draft's period check marks the calculation `CAUTION`. Why does the benchmark row still pass? Its labels require the FY2023 document but do not specify a table target or require a fully supported draft. A passing row tells you which checks passed. The labels tell you what those checks mean.

<div class="notebook-callout">
<span><strong>Replay the 48-question benchmark.</strong> Compare two runs that differ only in retrieval mode. Open the case list and follow <code>eval-07</code> from the benchmark to the draft's period check.</span>
<a href="browser-rag/notebook.html#cell-eval">Open Cell [8] Evaluation Benchmark →</a>
</div>

1. In the Notebook toolbar, choose **Reset** and confirm **All Collections (64 Docs)**. The fixture includes 48 labeled questions, of which 44 are answerable and 28 have an expected structured table. The 64-document teaching corpus is synthetic.
2. In [Cell [4] Retrieval Race](browser-rag/notebook.html#cell-retrieval), choose **Dense** and **all periods**. Leave Top-K at 5 and keep the default chunking and 1,200-token context budget. Return to Cell [8], click **Run Cell**, then **Pin Current Run as Baseline**.
3. In Cell [4], switch to **Hybrid + Rerank** and run Cell [8] again. Expand **Inspect All 48 Benchmark Questions**. Find `eval-07` and use its **Load →** action to replay the question. The benchmark evaluates all periods. The replay honors Cell [4]'s filter, so leave **all periods** selected.
4. In [Cell [7] Draft and Claim Checks](browser-rag/notebook.html#cell-generation), find the `PARTIAL` status and the calculation marked **FAIL** in the **Period OK** column. The case table in Cell [8] still shows **PASS** for that row.

<figure class="architecture-figure" id="quarterly-source-selection" aria-label="Source-only quarterly income-statement index and literal query selection">
<div class="figure-heading"><span class="figure-status">PYTHON SOURCE SELECTION</span><h3>A value travels with its row and column.</h3><p>Follow the original question through request parsing and exact field selection. The final node either identifies a source cell or records a reason for withholding.</p></div>
<iframe src="figures/structured-income-selection.archify.html?theme=light" title="Quarterly source index and literal selection architecture" loading="lazy"></iframe>
<figcaption>Figure 8 · The opt-in Python selector binds durations, dates and values to a source cell. The lower lane keeps the dense baseline's inspection trace separate. The interactive nodes link to the pinned implementation. <a href="figures/structured-income-selection.archify.html?theme=light">Open full size →</a> · <a href="figures/structured-income-selection.archify.json">Editable JSON</a>.</figcaption>
</figure>

By the end of this chapter, you can check three things before changing a retrieval setting. Find out what the benchmark counts, compute one row from its evidence, and decide whether the case needs a stronger label or a change to the system.

## Separate the failure buckets before tuning

Read the diagram first by following a question down both lanes. Use the retrieval lane to ask whether the expected source reached the prompt. Use the generation lane to ask whether the answer used that source correctly. Before counting either outcome, record the expected source, period, requested fields and whether the question has an answer in the frozen corpus. [Anyscale's guide to component-level RAG evaluation](https://docs.anyscale.com/rag/evaluation)

<figure class="kunling-figure" id="evaluation-taxonomy-figure">
<div class="diagram-scroll-frame">
<img src="figures/06-evaluation-taxonomy.svg" alt="A labeled question set feeds separate lanes for ranking metrics and answer checks. Retrieval labels lead to source miss and period drift. Answer checks lead to numeric and refusal checks." loading="eager" decoding="async">
</div>
<figcaption>Figure 1 · The left lane explains ranking coverage and period drift. The right lane explains answer checks. Cell [8] assigns the first applicable bucket, so a row can hide additional defects. <a href="figures/06-evaluation-taxonomy.svg">Open full-size SVG →</a> · <a href="figures/06-evaluation-taxonomy.drawio">Editable Draw.io XML →</a>.</figcaption>
</figure>

### System Functional Decomposition (Diagram Nodes 1-6)

<ol class="process">
  <li><strong>Freeze the reference labels</strong><span>Record answerability, expected document IDs and the expected period. Add a required table and expected cells when a numeric claim depends on their exact identity.</span></li>
  <li><strong>Count evidence that reaches the model</strong><span>Keep candidate ranking and packed prompt order distinct. The Notebook scores packed chunks and deduplicates document IDs when computing recall.</span></li>
  <li><strong>Inspect each material claim</strong><span>Check whether it addresses the question and whether its source supports the row, period, unit and amount.</span></li>
  <li><strong>Read the bucket as a starting point</strong><span>On an answerable row the Notebook checks D for a refusal, A for an expected document missing from the prompt, B for a mismatched first period, then C for a structured target failure or a split table. An unsupported answer on an unanswerable case also goes to D.</span></li>
  <li><strong>Preserve human review cases</strong><span>Freeze some examples for calibrating graders before sweeping pipeline settings. Include similar rows, repeated dates and correct outcomes expressed in different ways.</span></li>
  <li><strong>Compare offline runs</strong><span>Keep the labels fixed and record the setting that changed. Save enough output per question to explain each changed result.</span></li>
</ol>

The same 48 questions give these results with Section / Table-Aware chunking, a 360-unit chunk size and 64-unit overlap, the Edges-First context order, and the default refusal threshold. Only **Retrieval mode** changes. The table keeps the raw percentage precision, while the Notebook cards round to one decimal.

| Cell [8] measure | Dense | Hybrid + Rerank |
| --- | ---: | ---: |
| Recall@K | 81.82% | 100.00% |
| Precision@K | 33.64% | 60.45% |
| MRR | 0.685 | 0.962 |
| A — Expected document missed | 8 | 0 |
| B — Top period drifted | 3 | 0 |
| C — Structured target or table split | 0 | 0 |
| D — Refusal mismatch | 0 | 0 |
| Cases that pass the implemented checks | 37/48 | 48/48 |

The detector has two useful blind spots to remember. The A bucket sees the packed context, so a miss can come from ingestion, selection or the prompt budget. Check Cell [4] and [Cell [5] Context Assembly](browser-rag/notebook.html#cell-context) before blaming the index. The C bucket runs for rows with a required table. In `eval-07`, the empty `structuredQueryId` leaves the mistaken calculation uncounted. The right FY2023 document reached the prompt, so raising Top-K would leave the unchecked FY2025 table selection in place.

## Work a retrieval metric by hand

Start with the Dense run's [`eval-03`](browser-rag/notebook.html#cell-eval), which asks about FY2025 cash and long-term debt. Its reference label names one applicable document, `fin-fy2025-10k`. The packed document order is FY2024 Annual, the labeled FY2025 10-K, FY2025 CapEx, the same labeled 10-K again, then FY2025 Working Capital.

- **Precision@5 is 2/5 = 0.40.** Positions 2 and 4 carry the labeled document.
- **Recall@5 is 1/1 = 1.00.** Both hits come from one document, and the reference set asks for that one document.
- **Reciprocal rank is 1/2 = 0.50.** The first labeled chunk appears in position 2. MRR averages this value across questions.
- Cell [8] marks **B — Period drift**. The first packed chunk is FY2024, even though the expected FY2025 document was retained and the structured lookup matched `tbl-balance-fy2025`. With Hybrid + Rerank, a FY2025 10-K chunk becomes first and the row passes.

At five retained chunks, the Notebook's precision denominator is five. On shorter prompts it uses the number actually retained. Its displayed MAP also normalizes each row by the number of labeled hits present in that packed context. Conventional average precision instead normalizes by the total number of relevant items in the fixed ground truth. For a hand check using three relevant documents and relevant hits at ranks 2 and 4, classical AP is `(1/2 + 2/4) / 3 = 0.333`. State the metric definition whenever you compare runs. [Reference definitions for Precision, Recall, MRR and MAP](https://docs.anyscale.com/rag/evaluation#retrieval-metrics)

## A financial rubric that a reviewer can actually use

Give a reviewer the question, the retained evidence, the answer and a versioned reference. Score **context relevance** by whether the evidence can answer the question, **faithfulness** by whether each material claim follows from the evidence, and **answer relevance** by whether the output answers what was asked. Check **correctness** against the source of truth. For a financial claim, verify the metric, unit, period duration, period-end date and the row's cell under the applicable column. [Anyscale's generation metrics and evaluation guidance](https://docs.anyscale.com/rag/evaluation#generation-metrics)

<figure class="kunling-figure" id="rag-triad-metrics-figure">
<div class="diagram-scroll-frame">
<img src="figures/06c-rag-triad-metrics.svg" alt="Three edges connect a query, retrieved context and generated answer. They represent context relevance, faithfulness and answer relevance." loading="lazy" decoding="async">
</div>
<figcaption>Figure 2 · Check the query against the source for context relevance, the claim against the source for faithfulness, and the claim against the query for answer relevance. Each edge needs its own evidence. <a href="figures/06c-rag-triad-metrics.svg">Open full-size SVG →</a> · <a href="figures/06c-rag-triad-metrics.drawio">Editable Draw.io XML →</a>.</figcaption>
</figure>

Cell [8]'s triangle uses quick aggregate proxies. Its **Groundedness proxy** label averages table-match and refusal accuracy. Dense and Hybrid + Rerank both show 100% on that proxy in this run even though the `eval-07` draft calls the wrong period. To estimate claim faithfulness, inspect the claims themselves. For example, count the clearly supported material claims and divide by the number of material claims made, keeping absent answers in the separately tracked refusal and completeness checks.

### Avoiding LLM-as-a-Judge biases & choosing an evaluation framework

Prepare pairs that differ only in details worth testing. Keep one answer's numbers and evidence fixed while adding harmless prose to check a grader's sensitivity to length. Swap the display order of the same pair to check sensitivity to position. Ask human reviewers to record the source cell and reason for their decision. Measure how often automatic judgments disagree before turning a grade into a release gate. A framework can run these cases repeatedly, track intermediate decisions and flag changed outcomes. The saved labels and audit trail determine how useful those flags are. [Anyscale's guidance on judge calibration and evaluation frameworks](https://docs.anyscale.com/rag/evaluation#human-evaluation-and-llm-as-a-judge)

## Offline batch evaluation with Ray Data

For a larger evaluation, run a versioned question set through the same stages as serving, with evidence IDs and answers captured before judging. Write one output row per question with the input version, pipeline configuration, selected evidence, draft and evaluation result. That record lets you rerun a failed stage or audit disputed rows after an aggregate changes. Ray Data can distribute retrieval and batch model calls. The browser benchmark runs locally, and its scaling panel estimates values from the selected assumptions. [Anyscale's batch evaluation tutorial](https://docs.anyscale.com/rag/quickstart#use-the-anyscale-template)

<figure class="kunling-figure" id="eval-online-vs-batch-ray-figure">
<div class="diagram-scroll-frame">
<img src="figures/06b-eval-online-vs-batch-ray.svg" alt="An illustrative batch job reads evaluation requests, embeds queries, fetches passages, builds prompts, calls a batched model judge and writes results." loading="lazy" decoding="async">
</div>
<figcaption>Figure 3 · An illustrative offline evaluation. Trace each CSV input through retrieval and prompt assembly to its saved output. The 64 request rows drawn here are an example batch size. Cell [8] uses 48 synthetic questions. <a href="figures/06b-eval-online-vs-batch-ray.svg">Open full-size SVG →</a> · <a href="figures/06b-eval-online-vs-batch-ray.drawio">Editable Draw.io XML →</a>.</figcaption>
</figure>

## Keep the row and its column together

The [preceding chapter's saved native trace](05-generation-is-not-verification.html) gives a real document example. In NVIDIA's July 28, 2024 filing, both the three-month and six-month columns end on that date. Net income for three months is **16,599 million USD**. For six months it is **31,480 million USD**. Suppose a system answers a six-month query with 16,599 from that same row. A label that only checks document or row identity would pass this hypothetical answer even though it came from the three-month column. Require the matching duration and amount together. [Original NVIDIA Form 10-Q](https://www.sec.gov/Archives/edgar/data/1045810/000104581024000264/nvda-20240728.htm)

<details class="audit-drawer">
  <summary>Earlier quarterly structural verification audit across pinned filings</summary>
  <div class="audit-drawer-body">
    <p>The earlier Python development audit recorded <strong>8,531 checks</strong> over source-cell payloads from four pinned quarterly filings, including decimals, period duration, row paths, rectangles and source spans. It processed 35 frozen query and scope inputs before comparing them with expected targets. It recorded <code>ANNUAL_LAYOUT_NOT_IMPLEMENTED</code> for six annual layouts. These counts describe the Python development audit. The browser experiment above uses its separate synthetic corpus and JavaScript evaluator.</p>
  </div>
</details>

<div class="gz-callout is-verify">
<p class="gz-callout-title">Predict what a smaller context will do</p>
<p>Keep Hybrid + Rerank and all other replay settings fixed. Suppose you change Top-K from 5 to 2 to send the model fewer passages. Predict whether the tighter run will find fewer labeled documents even if its top two results are usually relevant. Which row would you inspect before accepting the change?</p>
</div>

<details class="chapter-note">
<summary>Check your prediction with the actual two-slot run</summary>
<p>The raw Cell [8] metrics show Precision@K rising from <strong>60.45% to 85.23%</strong> and Recall@K falling from <strong>100.00% to 96.59%</strong>. Two rows move to A and the total is 46/48. In <code>eval-14</code>, the two retained chunks both match a labeled document, but they come from the same one of two required documents. Its precision is 1.00, recall is 0.50 and the draft verifier still says <code>SUPPORTED</code>. Inspect the missing document and the requested facts before removing those three context slots.</p>
</details>

## Cross-System Verification: From Financial Rubrics to Blind & Multimodal Audits

For paired judgments, freeze the evaluation question and keep the original column-order record so presentation effects can be measured. For documentation, distinguish a confirmed source mismatch from engineering behavior that still needs a live check. For video benchmarks, define which examples are eligible for ranking before scoring. OSEF's published walkthrough shows how train–validation overlap affected the decision to withhold one source from ranking. [ReviewReceipt](blog-reviewreceipt-blind.html) · [Forge × Zebra](blog-zebra-techdocs.html) · [OSEF paper walkthrough](blog-osef-video-evidence.html)
