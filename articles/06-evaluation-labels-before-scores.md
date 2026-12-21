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

A test dashboard reports **48 out of 48 passing answers**, yet one test answered a 2023 question using a 2025 table. Why did it pass? The answer key — the **ground-truth label** used to grade each run — checked only whether the 2023 filing reached the prompt, never whether the answer came from the right table and fiscal year.

An aggregate score only measures what your labels encode. Before tuning chunk sizes or rewriting prompts, freeze exact reference labels (answerability, required documents, target fiscal period, and table cell) and evaluate retrieval failures separately from generation failures.

<div class="notebook-callout">
<span><strong>Replay the 48-case fictional benchmark:</strong> Pin a <strong>Dense</strong> baseline in <code>Cell [8]</code>, switch <code>Cell [4]</code> to <strong>Hybrid + Rerank</strong>, then load case <code>eval-07</code> — its blank <code>structuredQueryId</code> lets a FY2025 table (<code>tbl-income-fy2025</code>) pass even while the draft flags <code>Period OK: FAIL</code>.</span>
<a href="browser-rag/notebook.html#cell-eval">Open Cell [8] Evaluation Benchmark →</a>
</div>

Figure 1 shows the split we want every evaluation harness to preserve: the top lane parses a financial query’s exact row, period, and unit qualifiers into a literal table cell (or records why it withheld an answer), while the bottom lane keeps dense vector traces isolated so evaluators can spot where similarity diverges from cell accuracy.

<figure class="architecture-figure" id="quarterly-source-selection" aria-label="Source-only quarterly income-statement index and literal query selection">
<div class="figure-heading"><span class="figure-status">PYTHON SOURCE SELECTION</span><h3>A value travels with its row and column.</h3><p>Parse request qualifiers, match an explicit source cell, or record the exact reason for withholding.</p></div>
<iframe src="figures/structured-income-selection.archify.html?theme=light" title="Quarterly source index and literal selection architecture" loading="lazy"></iframe>
<figcaption>Figure 1 · Source-cell binding: follow request parsing to exact row and column cell selection (top) while keeping dense retrieval traces isolated (bottom). <a href="figures/structured-income-selection.archify.html?theme=light">Open full size →</a> · <a href="figures/structured-income-selection.archify.json">Editable JSON</a>.</figcaption>
</figure>

By the end of this chapter, you can audit any RAG benchmark through three checks: separate failure buckets `[A..D]`, compute retrieval metrics by hand, and verify whether the ground-truth label actually constrains the row and column you care about.

## Separate the failure buckets before tuning

When an end-to-end RAG answer is wrong, teams often jump straight to prompt tweaking — even when the right passage never entered the prompt. Follow a labeled query down both lanes of Figure 2: the left lane measures whether required evidence reached the prompt (catching **bucket A** missed documents and **bucket B** top-period drift), while the right lane measures whether the output respected that evidence (catching **bucket C** broken tables or wrong numbers and **bucket D** refusal mismatches) ([Anyscale RAG Evaluation](https://docs.anyscale.com/rag/evaluation)).

<figure class="kunling-figure" id="evaluation-taxonomy-figure">
<div class="diagram-scroll-frame">
<img src="figures/06-evaluation-taxonomy.svg" alt="A labeled question set feeds separate lanes for ranking metrics and answer checks. Retrieval labels lead to source miss and period drift. Answer checks lead to numeric and refusal checks." loading="eager" decoding="async">
</div>
<figcaption>Figure 2 · Component-level evaluation split: the left lane isolates retrieval misses (bucket A) and period drift (bucket B); the right lane isolates table and numeric errors (bucket C) and refusal mismatches (bucket D). <a href="figures/06-evaluation-taxonomy.svg">Open full-size SVG →</a> · <a href="figures/06-evaluation-taxonomy.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

<a id="system-functional-decomposition-diagram-nodes-1-6"></a>

### Failure taxonomy & 48-case comparison

Holding chunking (`360/64` table-aware), Top-K (`5`), and context budget (`1,200`) constant across the 48 synthetic Notebook questions (44 answerable, 28 with table targets) isolates the exact effect of switching retrieval from **Dense** to **Hybrid + Rerank**. Notice how each metric diagnoses a different property: **Recall@K** asks whether the needed sources arrived at all, **Precision@K** asks how many packed slots were relevant, and **MRR** (Mean Reciprocal Rank) asks how close to rank #1 the first relevant chunk landed:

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

Summary percentages make more sense once you compute one query on paper. Take `eval-03` (FY2025 cash & long-term debt, 1 expected doc `fin-fy2025-10k`) under **Dense**. Packed slots `1..5` are `[FY2024 Annual, FY2025 10-K, FY2025 CapEx, FY2025 10-K, FY2025 Working Capital]`:

- **Precision@5** = `2 / 5 = 0.40` (slots 2 and 4 match `fin-fy2025-10k`).
- **Recall@5** = `1 / 1 = 1.00` (deduplicated: the single required doc is present).
- **Reciprocal Rank** = `1 / 2 = 0.50` (the first hit sits at slot 2; MRR averages `1 / rank` across all queries).
- **Bucket** = **B (Period drift)** because slot 1 is FY2024; Hybrid + Rerank moves FY2025 into slot 1.

Always check the denominator before comparing **MAP** (Mean Average Precision) across tools: classical Average Precision divides by *total relevant docs in ground truth* — for example, 3 relevant docs with hits at ranks 2 and 4 give `(1/2 + 2/4) / 3 = 0.333` — whereas some libraries divide only by hits retained inside Top-K ([Anyscale retrieval metrics](https://docs.anyscale.com/rag/evaluation#retrieval-metrics)).

## A financial rubric that a reviewer can actually use

Once retrieval puts the right chunks in the prompt, score generation across the three separate edges of the **RAG Triad** (Figure 3) plus **ground-truth correctness** against the primary filing ([Anyscale generation metrics](https://docs.anyscale.com/rag/evaluation#generation-metrics)):

- **Context relevance** (Query → Context): do the retrieved chunks actually contain the facts needed to answer?
- **Faithfulness** (Context → Answer): does every material number and claim in the draft follow strictly from those chunks?
- **Answer relevance** (Query → Answer): did the draft directly answer the question asked, rather than summarizing a nearby topic?

Checking all three edges stops a fluent answer built from off-topic chunks (high answer relevance, low context relevance) or a memorized fact missing from the prompt (high correctness, low faithfulness) from slipping through unnoticed.

<figure class="kunling-figure" id="rag-triad-metrics-figure">
<div class="diagram-scroll-frame">
<img src="figures/06c-rag-triad-metrics.svg" alt="Three edges connect a query, retrieved context and generated answer. They represent context relevance, faithfulness and answer relevance." loading="eager" decoding="async">
</div>
<figcaption>Figure 3 · RAG Triad: verify Query-to-Context relevance, Context-to-Answer faithfulness, and Query-to-Answer relevance on separate edges so a fluent answer from irrelevant context never scores high. <a href="figures/06c-rag-triad-metrics.svg">Open full-size SVG →</a> · <a href="figures/06c-rag-triad-metrics.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

If you automate scoring with **LLM-as-a-Judge** (using a strong language model to grade outputs against a rubric), calibrate it against human-labeled gold pairs first: insert harmless filler prose to check for **length bias** (preferring wordier answers), swap A/B candidate order to check for **position bias**, and require solid agreement with human reviewers before using the judge as a release gate.

## Offline batch evaluation with Ray Data

Running a judge model synchronously on live user traffic adds latency and hides regressions inside averages. Figure 4 moves evaluation into an offline batch job using **Ray Data** (a distributed data-processing framework): stream a frozen question CSV through the exact retrieval and generation configuration under test, run batched judging asynchronously, and save `(query_id, config_hash, evidence_ids, draft, judge_score)` per row so every score change traces back to the exact queries that moved ([Anyscale batch evaluation](https://docs.anyscale.com/rag/quickstart#use-the-anyscale-template)).

<figure class="kunling-figure" id="eval-online-vs-batch-ray-figure">
<div class="diagram-scroll-frame">
<img src="figures/06b-eval-online-vs-batch-ray.svg" alt="An illustrative batch job reads evaluation requests, embeds queries, fetches passages, builds prompts, calls a batched model judge and writes results." loading="eager" decoding="async">
</div>
<figcaption>Figure 4 · Offline Ray Data batch pipeline: read frozen evaluation CSV rows, run retrieval, generation, and batched LLM judging asynchronously off the online path, and persist row-level audit logs. <a href="figures/06b-eval-online-vs-batch-ray.svg">Open full-size SVG →</a> · <a href="figures/06b-eval-online-vs-batch-ray.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

## Keep the row and its column together

In [NVIDIA’s July 28, 2024 Form 10-Q](https://www.sec.gov/Archives/edgar/data/1045810/000104581024000264/nvda-20240728.htm) ([Chapter 05](05-generation-is-not-verification.html)), both three-month and six-month columns end on the same date: Net income is **16,599** million USD (3M) versus **31,480** million USD (6M). A document-level label passes `16,599` for a six-month question because it came from the right page; financial evaluation labels must pin `(metric, duration, end_date, unit, value)` together.

## What did the 8,531 checks actually measure? {#applied-in-my-project}

In [NVIDIA Financial RAG](projects/financial-rag.html), my Python audit ran **8,531 checks** across 35 fixed queries on four quarterly SEC filings — verifying decimal values, reporting periods, table rows, and exact excerpt spans rather than computing an accuracy percentage. Right alongside that quarterly result, six annual filing layouts remained unsupported (`ANNUAL_LAYOUT_NOT_IMPLEMENTED`).

To explore the trade-offs interactively in the browser, open [Notebook Cell [8]](browser-rag/notebook.html#cell-eval): it scores 48 fictional Horizon Photonics cases where Groundedness averages table matching and missing-evidence refusal checks. That same labels-before-scores discipline shapes blind counterbalancing in [ReviewReceipt](blog-reviewreceipt-blind.html) and ranking regression audits in [Forge × Zebra](blog-zebra-techdocs.html). Background metrics follow [Anyscale RAG Evaluation](https://docs.anyscale.com/rag/evaluation).

<div class="gz-callout is-verify">
<p class="gz-callout-title">What happens when you cut Top-K from 5 to 2?</p>
<p>Holding Hybrid + Rerank constant in Cell [8], you cut <code>Top-K</code> from <code>5</code> to <code>2</code> to save prompt tokens. Precision@K jumps from <code>60.45%</code> to <code>85.23%</code>, yet overall passes drop from <code>48/48</code> to <code>46/48</code>. What happened to multi-document queries like <code>eval-14</code>?</p>
</div>

<details class="chapter-note">
<summary>Check yourself</summary>
<p>Recall@K fell from <code>100.00%</code> to <code>96.59%</code> as two rows moved into bucket <strong>A</strong>. On <code>eval-14</code>, both retained slots came from the same one of two required documents — giving Precision <code>1.00</code>, Recall <code>0.50</code>, and a misleading <code>SUPPORTED</code> flag while silently omitting the second source.</p>
</details>
