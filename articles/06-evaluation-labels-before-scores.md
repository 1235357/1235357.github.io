---
title: "Labels before scores"
aliases: [Retrieval metrics, RAG triad, LLM-as-a-judge calibration, and Ray batch evaluation]
category: technical-article
domain: financial-rag
status: published
created: 2026-10-04
updated: 2026-12-26
source_type: implementation-and-course-review
metadata_version: 2
tags: [nu-mscs, type/article, domain/financial-rag, evaluation, ray, learning]
---

# Labels before scores

A customer wants to know whether they can read an internal memo. The search finds the right WeFlow policy. The reply names the right role and gives the right count of accessible areas. One word could still turn a refusal into permission.

The [Python reader’s role map](https://github.com/1235357/weflow-harness/blob/bcfd82f5d3bc3f9ac56795f203ea0fdb7eb97845/weflow/rag/engine.py#L35-L41) assigns clients one area, `public_client`. The memo belongs to `private_company`. The expected entry at the intersection of the client row and the private access column is **No**. That specific expectation is a **label**.

<div class="notebook-callout">
<span><strong>Change one word in a copy.</strong> The notebook changes the client’s access entry to Yes. The table still matches and one value fails. Reversing the original rows keeps every value intact.</span>
<a href="browser-rag/notebook.html?check=access#value-check">Compare the two checks →</a>
</div>

The comparison starts from a fresh copy for each change. It edits a lookup result in the browser. It grants no access and sends no memo. To establish what a customer actually received, a reviewer would need the response delivered to that customer.

A statement about earnings presents the same problem. Two amounts can belong to the same report, page and row. The column heading decides which one answers the question.

<figure class="architecture-figure" id="quarterly-source-selection" aria-label="Source-only quarterly income-statement index and literal query selection">
<div class="figure-heading"><span class="figure-status">PYTHON SOURCE SELECTION</span><h3>A value travels with its row and column.</h3><p>Parse request qualifiers, match an explicit source cell, or record the exact reason for withholding.</p></div>
<iframe src="figures/structured-income-selection.archify.html?theme=light" title="Quarterly source index and literal selection architecture" loading="lazy"></iframe>
<figcaption>Figure 1. In the Python statement reader, follow a request from its reporting period to a single source cell. The lower path records which passages a search found. <a href="figures/structured-income-selection.archify.html?theme=light">Open full size →</a> · <a href="figures/structured-income-selection.archify.json">Editable JSON</a>.</figcaption>
</figure>

By the end of this chapter, you will be able to tell what a passing check established by reading the label it used. The examples move from one word in a permissions table to a reply that depends on two policies.

## How a wrong value passed the table check {#separate-the-failure-buckets-before-tuning}

[Revision 8c65b74](https://github.com/1235357/1235357.github.io/blob/8c65b74ee1849a00cf496c39638653c40522e2e0/browser-rag/notebook-engine.mjs#L2277-L2282) compared the selected table’s identifier with the expected identifier. Both copies of the WeFlow table have the same name. That comparison gives the same result for **Yes** and **No**. The older evaluation had other checks, including whether the system declined the request. None of those checks compared the client’s access entry with the policy.

The current [reference key](https://github.com/1235357/1235357.github.io/blob/main/browser-rag/notebook-expectations.mjs) specifies the document, page, row name, column name and expected value. The WeFlow question asks about four roles and two properties per role. It therefore needs eight comparisons.

| Role in the SQLite reader | Number of areas | Can read the company area |
| --- | ---: | --- |
| client | 1 | No |
| welcoming | 2 | No |
| sales | 3 | Yes |
| dev | 4 | Yes |

A lookup by row name finds the client even when its row moves to the end. A lookup by position could silently read the developer’s permissions instead. Changing one value and reversing the rows test two different promises. The first change should be detected. The second should leave the verdict alone.

<figure class="kunling-figure" id="evaluation-taxonomy-figure">
<div class="diagram-scroll-frame">
<img src="figures/06-evaluation-taxonomy.svg" alt="Separate checks for retrieved evidence, returned values and a decision to decline a question." loading="eager" decoding="async">
</div>
<figcaption>Figure 2. Several things can go wrong on the same request. The notebook records one main reason for failure. Its separate value check can reveal a second problem. <a href="figures/06-evaluation-taxonomy.svg">Open full-size SVG →</a> · <a href="figures/06-evaluation-taxonomy.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

<a id="system-functional-decomposition-diagram-nodes-1-6"></a>

### Reading the 48 results {#failure-taxonomy-48-case-comparison}

The [browser evaluation](browser-rag/notebook.html#cell-eval) uses a mixed collection of 64 documents and 256 pages. Of its 48 questions, 28 name a table. Seven of those use public project material and 21 use synthetic examples. The other 20 questions have no cell key. The notebook reports the number of comparisons against the current key, including checks of calculated results. A single question can account for several comparisons. The count says nothing about how many finished replies answered every part.

For a question that should receive an answer, the [evaluation code](https://github.com/1235357/1235357.github.io/blob/main/browser-rag/notebook-engine.mjs) records the first applicable failure in this order.

| Code | What the program observed | What to inspect next |
| --- | --- | --- |
| D | The system declined the question. | The decision in cell 7 and the evidence it used. |
| A | A required document was missing from the passages kept for the draft. | Whether search found the document and whether it survived the length limit. |
| B | The leading passage had a different reporting period from the one specified by the label. | The report title and the dates printed above its columns. |
| C | A table question had the wrong table, failed a value check or retrieved a split table. | The source page, returned rows and any break in the table. |

For a question that should be declined, D records the opposite mistake. The system answered when a refusal was expected. A zero next to C alone cannot establish that every number was correct. An earlier failure may already have determined the code.

## Work a retrieval metric by hand

Question `eval-14` asks for three things in a fictional policy. How long may a cache purge take? What share of personal information should the masking system catch? How should the year affect reuse of a saved reply?

The first policy, **A**, gives a ceiling of **60 seconds** and a masking target of **99.8%** on page 2. The nearby figure of 30 seconds is the purge target. The second policy, **B**, explains on page 1 that a saved reply has to match the requested reporting period. Page 2 discusses purges.

Suppose the draft can use two passages. The following pairs are worked examples with those same two policies. They illustrate the denominators used in cell 8.

| Passages kept for the draft | Precision | Document recall | What a reviewer still needs |
| --- | ---: | ---: | --- |
| Two passages from A | 2/2 | 1/2 | The rule from B |
| A page 2 and B page 2 | 2/2 | 2/2 | The rule on B page 1 |
| A page 2 and B page 1 | 2/2 | 2/2 | A reply that states all three parts |

**Precision** counts passages from a required document and divides by the number kept. **Recall** counts distinct required documents present and divides by the number required. Swapping one page in the last two rows leaves both scores unchanged. The table key also checks just the ceiling and the masking target. A reply can still omit the year rule.

All three pairs have a relevant first passage, so their reciprocal rank is 1. Its average over questions is the mean reciprocal rank (MRR). The notebook also computes average precision using the hits it retained and normalizes discounted gain against those hits in ideal order. Another evaluator may use every known relevant document in the denominator. Check that choice before comparing [retrieval metrics](https://docs.anyscale.com/rag/evaluation#retrieval-metrics) across tools.

## Reviewing the actual reply {#a-financial-rubric-that-a-reviewer-can-actually-use}

Consider the draft “The purge target is 30 seconds.” The policy supports the sentence. A reader asking for the ceiling still needs 60 seconds, and the other two parts are missing. A reviewer can mark the sentence as supported and the answer as incomplete.

<figure class="kunling-figure" id="rag-triad-metrics-figure">
<div class="diagram-scroll-frame">
<img src="figures/06c-rag-triad-metrics.svg" alt="Three comparisons connect the question, the selected passages and the draft." loading="eager" decoding="async">
</div>
<figcaption>Figure 3. Compare the passages with the question, the draft with the passages, and the draft with the question. The purge example fails the last comparison even though the sentence is true. <a href="figures/06c-rag-triad-metrics.svg">Open full-size SVG →</a> · <a href="figures/06c-rag-triad-metrics.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

These three comparisons are often called the [RAG triad](https://docs.anyscale.com/rag/evaluation#generation-metrics). For a numerical claim, also check the original page. If a model helps with review, first compare its judgments with those of people who read the same examples. Include answers that cite the correct page yet use the wrong column. Keep their disagreements visible.

## Offline batch evaluation with Ray Data

A team comparing two search settings could save each question, both sets of selected passages and both drafts. It could then review the pairs offline. [Ray Data](https://docs.anyscale.com/rag/quickstart#use-the-anyscale-template) can distribute such a job across workers. The browser runs its own checks in JavaScript.

<figure class="kunling-figure" id="eval-online-vs-batch-ray-figure">
<div class="diagram-scroll-frame">
<img src="figures/06b-eval-online-vs-batch-ray.svg" alt="An illustrative offline job sends saved questions to separate batches and keeps a result for each question." loading="eager" decoding="async">
</div>
<figcaption>Figure 4. The batch size and example workload belong to this design sketch. Cell 8 evaluates its own 48 questions locally. <a href="figures/06b-eval-online-vs-batch-ray.svg">Open full-size SVG →</a> · <a href="figures/06b-eval-online-vs-batch-ray.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

If two runs have the same average score, look for individual questions that changed in opposite directions. Keep the source revision and label version beside each run. Otherwise a corrected policy may look like a better search algorithm.

## Keep the row and its column together

In [NVIDIA’s July 28, 2024 filing](https://www.sec.gov/Archives/edgar/data/1045810/000104581024000264/nvda-20240728.htm), the net income row gives **$16,599 million** for three months and **$31,480 million** for six months. Both periods end on July 28. The same citation can accompany either answer.

Changing only the requested duration changes the expected value. Keep the measure, duration, end date, unit and amount together. [Chapter 5](05-generation-is-not-verification.html) follows that distinction from a source sentence into a draft.

## What did the 8,531 checks actually measure? {#applied-in-my-project}

The [quarterly audit in NVIDIA Financial RAG](https://github.com/1235357/nvidia-financial-rag/blob/fd9bf42ceaf0aff36963f470b96518e4f85b32e7/docs/structured-income-selection.md#L70-L84) reopened four PDFs. It ran **8,531 checks** on 204 extracted cells. These checks compared values, columns, periods and locations on the original pages. A single cell accounted for many checks.

A separate exercise covered 35 requests across two search scopes. It yielded 24 source candidates, five refusals, four requests for clarification and two unsupported requests. Finding a candidate leaves the quality of the finished answer open.

The first quarterly version recorded six unsupported annual layouts. A [later version](https://github.com/1235357/nvidia-financial-rag/blob/fd9bf42ceaf0aff36963f470b96518e4f85b32e7/docs/annual-income-selection.md#L1-L9) reads those six statements and preserves the label “Year Ended.” A fiscal year may include 53 weeks. Calling every annual column twelve calendar months would silently change the question.

<div class="gz-callout is-verify">
<p class="gz-callout-title">What the result lets a reviewer say</p>
<p>The PDF audit checked the location and value of source cells. The notebook checked selected fields against a key. To decide whether the customer got a correct answer, read the delivered reply against every part of the request.</p>
</div>

<details class="chapter-note">
<summary>Where else does the choice of label matter?</summary>
<p><a href="blog-reviewreceipt-blind.html">ReviewReceipt</a> examines what a reviewer can see during a comparison. <a href="blog-zebra-techdocs.html">Forge and Zebra</a> follows changes in search results. The <a href="projects/financial-rag.html">financial project</a> records which source statements the reader can open.</p>
</details>
