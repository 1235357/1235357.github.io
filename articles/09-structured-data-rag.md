---
title: "What belongs in the denominator?"
aliases: [Structured data, SQL routing, and numeric tools]
category: technical-article
domain: financial-rag
status: published
created: 2026-12-10
updated: 2026-12-26
source_type: implementation-and-primary-documentation
metadata_version: 2
tags: [nu-mscs, type/article, domain/financial-rag, structured-data, tool-use]
---

# What belongs in the denominator?

<a id="integrating-rag-with-structured-data"></a>

A sales director asks two questions about Horizon Photonics. How much did Data Center Compute earn in fiscal 2025? What share of annual revenue did that represent? The division earned **$11,240 million**. To answer the second question, the director also needs the revenue of the whole company.

Horizon Photonics is a fictional company in the browser notebook. Its annual report puts the company total on page 1 and the breakdown by division on page 2. Those two pages offer a way to check the calculation before trusting the percentage.

<div class="notebook-callout">
<span><strong>Follow the money across two columns.</strong> Preset 1 asks about FY2025. In cell 6, read the heading above the three amounts, then follow the sum and the share.</span>
<a href="browser-rag/notebook.html?preset=preset-segment-fy2025#cell-structured">Open the annual revenue example →</a>
</div>

## Where the numerator and denominator come from {#routing-between-unstructured-text-and-structured-tables}

The numerator is the amount earned by the division. The denominator is the total for the same company, period and unit. Here each division contributes once to the company total.

| Source in the sample annual report | FY2025 in USD millions | FY2024 in USD millions |
| --- | ---: | ---: |
| Data Center Compute, page 2 | 11,240 | 6,530 |
| Edge and Campus Networking, page 2 | 2,190 | 1,810 |
| Sovereign Cloud Systems, page 2 | 1,390 | 1,070 |
| **Consolidated revenue, page 1** | **14,820** | **9,410** |

The three amounts in the first column sum to 14,820. The last row gives an independent place to check that total. Adding it to the other rows would count the same sales twice.

For FY2025, divide 11,240 by 14,820 and multiply by 100. Rounded to two decimal places, Compute earned **75.84%** of company revenue. Change only the requested year to FY2024. The report stays the same, but both amounts move one column to the right. The new share is **6,530 / 9,410 = 69.39%**.

<figure class="kunling-figure" id="structured-data-rag-figure">
<div class="diagram-scroll-frame">
<img src="figures/09-structured-data-rag.svg" alt="A question can require a passage, a particular table cell or a calculation over several rows." loading="eager" decoding="async">
</div>
<figcaption>Figure 1. The Compute question needs both a named row and a calculation. An explanation of why sales changed would also need evidence from the report’s prose. <a href="figures/09-structured-data-rag.svg">Open full-size SVG →</a> · <a href="figures/09-structured-data-rag.drawio">Editable Draw.io XML →</a>.</figcaption>
</figure>

The [browser lookup](browser-rag/notebook.html#cell-structured) uses the question to select a table and columns. It reads those rows separately from the passages ranked in [chapter 3](03-ranking-is-not-confidence.html). A short list of passages can miss a division even when the table lookup has all three. Changing the passage limit cannot supply a missing source row to the calculator.

## How a missing division changes the result {#the-limits-of-unstructured-chunk-similarity}

Consider two runs of the [earlier lookup at revision 8c65b74](https://github.com/1235357/1235357.github.io/blob/8c65b74ee1849a00cf496c39638653c40522e2e0/browser-rag/notebook-engine.mjs#L1732-L1772). The first uses the original table. In the second, a copy of the table loses the Sovereign Cloud Systems row **before** the lookup runs. The question and the search settings stay fixed.

<div class="compare-pair">
<div class="compare-card is-positive">
<p class="compare-badge">Original input</p>
<p class="compare-title">All three divisions</p>
<p>11,240 + 2,190 + 1,390 = 14,820. Compute accounts for <strong>75.84%</strong>. The sum agrees with page 1.</p>
</div>
<div class="compare-card is-negative">
<p class="compare-badge">One row removed from a copy</p>
<p class="compare-title">Two divisions left</p>
<p>11,240 + 2,190 = 13,430. The earlier code returned <strong>83.69%</strong>. The sum falls short of page 1 by 1,390 million dollars.</p>
</div>
</div>

Both runs reported `matched: true`. The earlier code had selected the correct table and divided correctly by the sum of the rows it received. It never established that those rows covered the company.

The [current lookup](https://github.com/1235357/1235357.github.io/blob/main/browser-rag/notebook-engine.mjs) knows which row labels belong to this sample table. With the same row missing, it identifies Sovereign Cloud Systems, sets `evidenceIncomplete` and withholds the calculation. Reversing the original three rows preserves 75.84% in both versions. The program needs the right members of the set. Their order is incidental.

This check depends on a known sample. If the reference table itself omitted a division, comparison against its own row list would miss the problem. The total printed on page 1 gives the reader a second way to detect it.

## How a lookup chooses a year {#deterministic-table-and-sql-tool-paths}

The name `tbl-segment-fy2025` identifies the source. It remains the same for FY2024 because the FY2025 report includes last year’s figures. Read `selectedColumns` to find the year the program actually used.

Both versions accept FY25 and FY24 as short forms in this question. Both decline the same table lookup for FY2023. Page 2 has no such column. That result establishes a limit of this table, even if another passage mentions FY2023.

A second example makes the difference between a growth rate and a share visible. [Preset 2](browser-rag/notebook.html?preset=preset-period-drift-q1#cell-structured) asks for quarterly revenue. Compute earned 3,560 million dollars in Q1 FY2026 and 2,410 million a year earlier. Its current share divides 3,560 by **company revenue of 4,480** and gives 79.46%. Its growth divides the increase of 1,150 by **last year’s Compute revenue of 2,410** and gives 47.72%. The director asked for amounts. Neither percentage by itself answers that question.

<figure class="kunling-figure" id="text-to-sql-tool-loop-figure">
<div class="diagram-scroll-frame">
<img src="figures/09b-text-to-sql-tool-loop.svg" alt="A proposed database workflow limits available tables, checks a query and verifies the returned period and units." loading="eager" decoding="async">
</div>
<figcaption>Figure 2. This design applies to a database-backed tool. The notebook calculates in JavaScript and displays a SQL preview for inspection. <a href="figures/09b-text-to-sql-tool-loop.svg">Open full-size SVG →</a> · <a href="figures/09b-text-to-sql-tool-loop.drawio">Editable Draw.io XML →</a>.</figcaption>
</figure>

The browser works on rows held in memory. Its Structured Query Language (SQL) preview describes a selection that a database could make. For a [database implementation](https://docs.anyscale.com/rag/structured-data#direct-integration-with-agents-and-tool-use), the service would need to restrict which tables and rows a reader may see, bind query parameters and limit the work each request can do. A successful database call would still leave the denominator to check.

<details class="chapter-note">
<summary>Reproduce the missing row comparison with Node.js</summary>
<p>Run this as an .mjs file at the repository root. It calls the table function directly and works on new arrays so the original table stays intact.</p>

```js
import { PRESET_QUESTIONS, STRUCTURED_TABLES } from './browser-rag/notebook-corpus.mjs';
import { runStructuredTableLookup } from './browser-rag/notebook-engine.mjs';

const preset = PRESET_QUESTIONS.find(p => p.id === 'preset-segment-fy2025');
function compare(year, edit = rows => rows) {
  const tables = STRUCTURED_TABLES.map(table => table.id === 'tbl-segment-fy2025'
    ? { ...table, rows: edit([...table.rows]) } : table);
  const question = preset.query.replace('FY2025', year);
  const result = runStructuredTableLookup(tables, question);
  console.log(year, result.matched, result.selectedColumns,
    result.computedMetrics.map(metric => metric.value), result.refusalReason);
}
compare('FY2025');
compare('FY2024');
compare('FY2023');
compare('FY2025', rows => rows.reverse());
compare('FY2025', rows => rows.filter(row =>
  row['Operating Segment'] !== 'Sovereign Cloud Systems'));
```

<p>The first four runs give the same amounts or refusal in both versions. The final line reproduces the difference between returning a partial sum and stopping for missing evidence.</p>
</details>

## A correct cell can still have the wrong unit {#applied-in-my-project}

“How much FY2025 principal does Senior Notes Series B have, in USD billions?” The sample debt schedule gives the Series B principal as **580** in a column marked **$M**. The amount in the requested unit is **0.580 billion dollars**. The conversion divides the source amount by 1,000. It is a separate calculation by the reader.

The notebook also computes total debt and the Series A share. Neither belongs in the answer about Series B. A response that merely repeats the tools’ outputs would leave the reader to find the amount and convert it.

<div class="gz-callout is-verify">
<p class="gz-callout-title">What the software actually returned</p>
<p>The browser returned a source amount in millions. A different tool, the Python income statement reader, can explicitly decline an unsupported change of scale. A caller must distinguish a source value, a converted value and a request that the tool declined.</p>
</div>

The [Python selector](https://github.com/1235357/nvidia-financial-rag/blob/fd9bf42ceaf0aff36963f470b96518e4f85b32e7/src/nvidia_rag/structured_income.py#L595-L612) belongs to [NVIDIA Financial RAG](projects/financial-rag.html). [Chapter 8](08-source-bound-startup.html) explains which reports the service opens. The [PDF inspector](browser-rag/inspector.html) offers a separate path for examining a local source. [Chapter 6](06-evaluation-labels-before-scores.html) shows why a successful cell check leaves the final reply to review.
