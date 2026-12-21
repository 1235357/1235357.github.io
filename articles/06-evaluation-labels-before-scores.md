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

A benchmark reports **48 / 48 passing cases**, yet `eval-07` answers a **FY2023** question with a **FY2025** table (`tbl-income-fy2025`). Why did it pass? Its ground-truth label checked only whether the FY2023 document reached context — it left `structuredQueryId` blank and ignored the draft’s `Period OK: FAIL` flag.

An aggregate score only measures what your labels encode. Before tuning chunk sizes or prompts, freeze exact reference labels (answerability, required documents, target period, and table cell) and separate retrieval failures from generation failures.

<div class="notebook-callout">
<span><strong>Replay the 48-case benchmark:</strong> Pin a <strong>Dense</strong> baseline in <code>Cell [8]</code>, switch <code>Cell [4]</code> to <strong>Hybrid + Rerank</strong>, then load <code>eval-07</code> to see how a passing benchmark row hides a <code>Period OK: FAIL</code> draft.</span>
<a href="browser-rag/notebook.html#cell-eval">Open Cell [8] Evaluation Benchmark →</a>
</div>

<figure class="architecture-figure" id="quarterly-source-selection" aria-label="Source-only quarterly income-statement index and literal query selection">
<div class="figure-heading"><span class="figure-status">PYTHON SOURCE SELECTION</span><h3>A value travels with its row and column.</h3><p>Parse request qualifiers, match an explicit source cell, or record the exact reason for withholding.</p></div>
<iframe src="figures/structured-income-selection.archify.html?theme=light" title="Quarterly source index and literal selection architecture" loading="lazy"></iframe>
<figcaption>Figure 1 · Source-cell binding: follow request parsing to exact row/column cell selection (top) while keeping dense retrieval traces isolated (bottom). <a href="figures/structured-income-selection.archify.html?theme=light">Open full size →</a> · <a href="figures/structured-income-selection.archify.json">Editable JSON</a>.</figcaption>
</figure>

By the end of this chapter, you can read any RAG score through three checks: isolate failure buckets `[A..D]`, compute retrieval metrics by hand, and verify whether the ground-truth label actually tests the row and column you care about.

## Separate the failure buckets before tuning

Follow a labeled query down both lanes below: the left lane checks whether required evidence reached the prompt; the right lane checks whether the draft respected that evidence ([Anyscale RAG Evaluation](https://docs.anyscale.com/rag/evaluation)).

<figure class="kunling-figure" id="evaluation-taxonomy-figure">
<div class="diagram-scroll-frame">
<img src="figures/06-evaluation-taxonomy.svg" alt="A labeled question set feeds separate lanes for ranking metrics and answer checks. Retrieval labels lead to source miss and period drift. Answer checks lead to numeric and refusal checks." loading="eager" decoding="async">
</div>
<figcaption>Figure 2 · Component-level evaluation split: left lane isolates retrieval misses (bucket A) and period drift (bucket B); right lane isolates table/numeric errors (bucket C) and refusal mismatches (bucket D). <a href="figures/06-evaluation-taxonomy.svg">Open full-size SVG →</a> · <a href="figures/06-evaluation-taxonomy.drawio">Editable Draw.io XML →</a>.</figcaption>
</figure>

<a id="system-functional-decomposition-diagram-nodes-1-6"></a>

### Failure taxonomy & 48-case comparison

Holding chunking (`360/64` table-aware), Top-K (`5`), and context budget (`1,200`) constant across the 48 Notebook questions (44 answerable, 28 with table targets) isolates the exact impact of switching retrieval mode:

| Cell [8] Metric / Bucket | Dense | Hybrid + Rerank | What It Diagnoses |
| --- | ---: | ---: | --- |
| **Recall@K** | 81.82% | 100.00% | Fraction of expected documents reaching packed context |
| **Precision@K** | 33.64% | 60.45% | Fraction of packed slots matching expected documents |
| **MRR** | 0.685 | 0.962 | Mean `1 / rank` of the first relevant packed chunk |
| **A — Document missed** | 8 | 0 | Missing from index, Top-K, *or* dropped by prompt budget |
| **B — Top period drifted** | 3 | 0 | Rank-1 packed chunk carries the wrong fiscal period |
| **C — Table target / split** | 0 | 0 | Wrong table or broken rows (blind if `structuredQueryId` empty) |
| **D — Refusal mismatch** | 0 | 0 | False refusal on answerable case or hallucinated unanswerable |
| **Passed implemented checks** | 37/48 | 48/48 | Passing count — still bounded by label completeness |

## Work a retrieval metric by hand

Take `eval-03` (FY2025 cash & long-term debt, 1 expected doc `fin-fy2025-10k`) under **Dense**. Packed slots `1..5` are `[FY2024 Annual, FY2025 10-K, FY2025 CapEx, FY2025 10-K, FY2025 Working Capital]`:

- **Precision@5** = `2 / 5 = 0.40` (slots 2 and 4 match `fin-fy2025-10k`).
- **Recall@5** = `1 / 1 = 1.00` (deduplicated: the 1 required doc is present).
- **Reciprocal Rank** = `1 / 2 = 0.50` (first hit sits at slot 2; MRR averages across queries).
- **Bucket** = **B (Period drift)** because slot 1 is FY2024; Hybrid + Rerank moves FY2025 to slot 1.

Always check the denominator when comparing **MAP**: classical Average Precision divides by *total relevant docs in ground truth* — e.g., 3 relevant docs with hits at ranks 2 and 4 give `(1/2 + 2/4) / 3 = 0.333` — whereas per-context implementations sometimes divide by hits retained in Top-K ([Anyscale retrieval metrics](https://docs.anyscale.com/rag/evaluation#retrieval-metrics)).

## A financial rubric that a reviewer can actually use

Evaluate the three **RAG Triad** edges separately: **context relevance** (can retrieved chunks answer the query?), **faithfulness** (does every material claim follow from those chunks?), and **answer relevance** (did it answer what was asked?) — plus **ground-truth correctness** against the primary filing ([Anyscale generation metrics](https://docs.anyscale.com/rag/evaluation#generation-metrics)).

<figure class="kunling-figure" id="rag-triad-metrics-figure">
<div class="diagram-scroll-frame">
<img src="figures/06c-rag-triad-metrics.svg" alt="Three edges connect a query, retrieved context and generated answer. They represent context relevance, faithfulness and answer relevance." loading="eager" decoding="async">
</div>
<figcaption>Figure 3 · RAG Triad: verify Query-to-Context relevance, Context-to-Answer faithfulness, and Query-to-Answer relevance on separate edges so a fluent answer from irrelevant context never scores high. <a href="figures/06c-rag-triad-metrics.svg">Open full-size SVG →</a> · <a href="figures/06c-rag-triad-metrics.drawio">Editable Draw.io XML →</a>.</figcaption>
</figure>

If you automate grading with **LLM-as-a-Judge**, calibrate against human gold pairs first: add harmless filler text to test **length bias**, swap A/B display order to test **position bias**, and require human-judge agreement before gating releases.

## Offline batch evaluation with Ray Data

Scale evaluation offline by streaming a frozen question CSV through the exact serving pipeline via Ray Data, saving `(query_id, config_hash, evidence_ids, draft, judge_score)` per row so every aggregate shift traces back to specific rows ([Anyscale batch evaluation](https://docs.anyscale.com/rag/quickstart#use-the-anyscale-template)).

<figure class="kunling-figure" id="eval-online-vs-batch-ray-figure">
<div class="diagram-scroll-frame">
<img src="figures/06b-eval-online-vs-batch-ray.svg" alt="An illustrative batch job reads evaluation requests, embeds queries, fetches passages, builds prompts, calls a batched model judge and writes results." loading="eager" decoding="async">
</div>
<figcaption>Figure 4 · Offline Ray Data batch pipeline: read frozen evaluation CSV rows, run retrieval + generation + batched LLM judging asynchronously off the online path, and persist row-level audit logs. <a href="figures/06b-eval-online-vs-batch-ray.svg">Open full-size SVG →</a> · <a href="figures/06b-eval-online-vs-batch-ray.drawio">Editable Draw.io XML →</a>.</figcaption>
</figure>

## Keep the row and its column together

In [NVIDIA’s July 28, 2024 Form 10-Q](https://www.sec.gov/Archives/edgar/data/1045810/000104581024000264/nvda-20240728.htm) ([Chapter 05](05-generation-is-not-verification.html)), both three-month and six-month columns end on the same date: Net income is **16,599** million USD (3M) vs. **31,480** million USD (6M). A document-only label would falsely pass `16,599` for a six-month question; financial labels must pin `(metric, duration, end_date, unit, value)` together.

## What did the 8,531 checks actually measure? {#applied-in-my-project}

In [NVIDIA Financial RAG](projects/financial-rag.html), **8,531 checks** covered 35 fixed queries across four quarterly filings. The Python audit checked decimal values, time periods, table rows and the exact location of each excerpt. Six annual layouts remained unsupported (`ANNUAL_LAYOUT_NOT_IMPLEMENTED`). In [Notebook Cell [8]](browser-rag/notebook.html#cell-eval), you can inspect all 48 synthetic cases and bucket deltas live; the same label-before-score rule drives blind counterbalancing in [ReviewReceipt](blog-reviewreceipt-blind.html), ranking audits in [Forge × Zebra](blog-zebra-techdocs.html), and benchmark eligibility in [OSEF](blog-osef-video-evidence.html).

Cell [8] scores 48 fictional Horizon Photonics cases. Its Groundedness score averages two checks: matching the table and declining to answer when evidence is missing. The `8,531` structural checks came from a separate Python audit of quarterly reports. See [Anyscale RAG Evaluation](https://docs.anyscale.com/rag/evaluation).

<div class="gz-callout is-verify">
<p class="gz-callout-title">Unseen-Case Self-Check</p>
<p>Holding Hybrid + Rerank constant in Cell [8], you cut <code>Top-K</code> from <code>5</code> to <code>2</code> to save prompt tokens. Precision@K jumps from <code>60.45%</code> to <code>85.23%</code>, yet overall passes drop from <code>48/48</code> to <code>46/48</code>. What happened to multi-document queries like <code>eval-14</code>?</p>
</div>

<details class="chapter-note">
<summary>Check yourself</summary>
<p>Recall@K fell from <code>100.00%</code> to <code>96.59%</code> as two rows moved into bucket <strong>A</strong>. On <code>eval-14</code>, both retained slots came from the same one of two required documents — giving Precision <code>1.00</code>, Recall <code>0.50</code>, and a misleading <code>SUPPORTED</code> flag while silently omitting the second source.</p>
</details>
