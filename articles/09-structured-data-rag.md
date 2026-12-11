---
title: "Integrating RAG with structured data"
aliases: [Structured data, SQL routing, and numeric tools]
category: technical-article
domain: financial-rag
status: published
created: 2026-12-10
updated: 2026-12-11
source_type: implementation-and-primary-documentation
metadata_version: 2
tags: [nu-mscs, type/article, domain/financial-rag, structured-data, tool-use]
---

# Integrating RAG with structured data

The Notebook displays **two** segment rows and divides by a total from **three**. Which total belongs in the answer? The question asks for Data Center Compute's share of all FY2025 revenue for Horizon Photonics, the synthetic company in this lab. The displayed rows are the ones selected for inspection. The denominator comes from the full FY2025 segment table.

<div class="notebook-callout">
<span><strong>Replay the calculation.</strong> Choose <strong>All Collections (64 Docs)</strong> and preset <strong>1. Segment Revenue &amp; Exact Share (FY2025)</strong>. Compare the two displayed rows with the formula printed above them.</span>
<a href="browser-rag/notebook.html#cell-structured">Open Cell [6] Structured Table Lookup →</a>
</div>

1. In the Notebook toolbar, click **Reset** and confirm **All Collections (64 Docs)**. The selected preset asks, “What was Horizon Photonics Data Center Compute revenue and share percentage in FY2025?” You can also open the [exact preset](browser-rag/notebook.html?preset=preset-segment-fy2025#cell-structured).
2. In **Cell [6]**, read the source chips and open **Inspect Raw Intermediate JSON**. Expect `tableId: "tbl-segment-fy2025"`, `docId: "fin-fy2025-10k"`, `pageNumber: 2`, `fiscalPeriod: "FY2025"` and `unit: "USD millions"`.
3. Compare `matchedRows` with `computedMetrics`. **Data Center Compute** and **Edge and Campus Networking** are displayed. The full table also contains **Sovereign Cloud Systems**. The sum formula accounts for all three values, **11,240 + 2,190 + 1,390 = 14,820 million USD**. The resulting share is **11,240 ÷ 14,820 × 100 = 75.84%**. Summing only the two visible values would give a denominator of 13,430 and a different share.

The SQL shown in Cell [6] describes the selected columns and displayed rows. The browser actually computes over an in-memory JavaScript table. Read the printed formula to see which population contributes to an aggregate.

<figure class="kunling-figure" id="structured-data-rag-figure">
<div class="diagram-scroll-frame">
<img src="figures/09-structured-data-rag.svg" alt="Conceptual routing diagram for semantic passage search, a filtered lookup, and structured calculation with a unit check." loading="eager" decoding="async">
</div>
<figcaption>Figure 1 · Read the diagram from the question to its route. The Notebook exercise tests the table calculation and exposes the selected unit. The database route is a separate integration design. <a href="https://docs.anyscale.com/rag/structured-data">Anyscale's structured data guide</a> · <a href="figures/09-structured-data-rag.svg">Open full-size SVG →</a> · <a href="figures/09-structured-data-rag.drawio">Editable Draw.io XML →</a>.</figcaption>
</figure>

### System Functional Decomposition

<ol class="process">
  <li><strong>Identify the required result</strong><span>A request for a share has a numerator, a denominator and a population. A request for an explanation can also need relevant prose.</span></li>
  <li><strong>Keep labels attached to their values</strong><span>Preserve the row key, column header, period and unit as fields. Use serialized text to help people and retrievers recognize a row.</span></li>
  <li><strong>Match the requested scope</strong><span>Check the table and column against the requested fiscal period and duration. Keep retrieval filters and tool inputs visible so you can audit them independently.</span></li>
  <li><strong>Compute over eligible rows</strong><span>Keep the calculation's population explicit. In this exercise the structured function sums the full first numeric column and uses the selected focus row as the numerator.</span></li>
  <li><strong>Check the result before quoting it</strong><span>Read the source, scope, units and formula together. Where a required field is missing or unresolved, withhold the amount and ask for the missing evidence.</span></li>
</ol>

## The limits of unstructured chunk similarity

A ranked list can help you find the right table. To divide, sum or compare rows, you still need to know how those rows are related. For example, a series of quarterly values can be added only after you have located each required quarter and established the same measure and unit. A high-ranked passage may include a prior period for comparison or split values from their headers. [How the PDF lab keeps source spans](04-preserve-evidence-before-embedding.html) · [Anyscale on lookup and metadata strategies](https://docs.anyscale.com/rag/structured-data#enhancing-retrieval-for-simple-lookups)

Cell [4]'s **Top-K** and **Period Filter** affect passage retrieval. Cell [6] receives the active query and the loaded table list independently. A period picked in Cell [4] therefore has to agree with the request and the selected Cell [6] table before you combine the two outputs.

Try changing only the year or unit wording in **Cell [4] Active Query**, keeping the initial preset text otherwise fixed. Cell [6] updates as you edit. The following results are from the synthetic table function.

| Edit to the first preset | Cell [6] result | What to check |
| --- | --- | --- |
| Use `FY 2025` | Matches the FY2025 segment table in USD millions. | The period recognizer accepts the spaced full year. |
| Use `FY25` | Matches the same table in this example. | The current fiscal-year recognizer does not parse this shorthand. Check the result's period rather than relying on the alias. |
| Change to `FY2023` | Still returns `tbl-segment-fy2025` with `matched: true`. | Reject the amount for the FY2023 request. Period adds or subtracts selection points in this demo. It does not act as an exact predicate on the table candidates. |
| Ask for revenue in `USD billions` | The values and source unit remain USD millions. | Convert with an explicit factor if the output needs billions. Keep the source value and unit with the calculation. |
| Change to `FY2027` or add `Japanese yen` | Returns `matched: false` with no rows or computed metrics. | These examples match known out-of-scope phrases. The check covers a finite list, so every successful lookup still needs a scope review. |

## Deterministic table and SQL tool paths

<figure class="kunling-figure" id="text-to-sql-tool-loop-figure">
<div class="diagram-scroll-frame">
<img src="figures/09b-text-to-sql-tool-loop.svg" alt="Conceptual structured tool loop in which a schema guides a proposed query, a read-only sandbox executes it, and a check validates returned units." loading="lazy" decoding="async">
</div>
<figcaption>Figure 2 · For a live database, trace a proposed tool call through the schema, execution boundary and result check. The browser fixture replays its JavaScript table function without connecting to a database. <a href="figures/09b-text-to-sql-tool-loop.svg">Open full-size SVG →</a> · <a href="figures/09b-text-to-sql-tool-loop.drawio">Editable Draw.io XML →</a>.</figcaption>
</figure>

For a database-backed implementation, give the tool typed parameters and an allowlisted set of queries or a checked query language. Enforce scope through the database identity, apply resource limits and return the source fields used. A policy for amounts should still validate fiscal period, units and aggregation population. The database answers the query it receives, and the caller must establish that this query represents the user's request. [Anyscale on SQL, DataFrame agents and execution boundaries](https://docs.anyscale.com/rag/structured-data#direct-integration-with-agents-and-tool-use)

You can replay the same fixture checks without a browser. Save this as `structured-demo.mjs` at the root of a checkout of the portfolio repository, then run `node structured-demo.mjs`. It exercises the Notebook's own deterministic function against its published fixture.

```js
import assert from 'node:assert/strict';
import { PRESET_QUESTIONS, STRUCTURED_TABLES } from './browser-rag/notebook-corpus.mjs';
import { runStructuredTableLookup } from './browser-rag/notebook-engine.mjs';

const query = PRESET_QUESTIONS.find(({ id }) => id === 'preset-segment-fy2025').query;
const lookup = question => runStructuredTableLookup(STRUCTURED_TABLES, question);
const annual = lookup(query);

assert.equal(annual.tableId, 'tbl-segment-fy2025');
assert.equal(annual.matchedRows.length, 2);
assert.equal(annual.unit, 'USD millions');
assert.deepEqual(
  annual.computedMetrics.slice(0, 2).map(({ value }) => value),
  ['$14,820M', '75.84%'],
);

const wrongPeriod = lookup(query.replace('FY2025', 'FY2023'));
assert.equal(wrongPeriod.matched, true);
assert.equal(wrongPeriod.fiscalPeriod, 'FY2025');
assert.equal(lookup(query.replace('FY2025', 'FY2027')).matched, false);
console.log(annual.computedMetrics.slice(0, 2));
```

<div class="compare-pair">
<div class="compare-card is-positive">
<p class="compare-badge">READ THE AMOUNT WITH ITS SCOPE</p>
<p class="compare-title">Full-year FY2025, all three segments</p>
<p>The complete segment table defines the denominator. The numerator and denominator are both in USD millions.</p>
</div>
<div class="compare-card is-negative">
<p class="compare-badge">CHECK THE ROW POPULATION</p>
<p class="compare-title">Two displayed rows answer a different calculation</p>
<p>The viewer displays an extra row that shares terms with the query. The third segment contributes to the total even though it does not appear in the row preview.</p>
</div>
</div>

For original financial documents, the [PDF Inspector](browser-rag/inspector.html) exposes source-cell selection separately from its generation surface. [Source-bound startup](08-source-bound-startup.html) explains how a separately configured Python route declares fiscal scope at load time. A synthetic JavaScript match is evidence about this exercise's fixture and has a different provenance from an amount bound to a source PDF cell.

## Concrete Worked Trace: Why Vector-Only Retrieval Fails Multi-Row Financial Aggregation

Switch to preset **2. Period Isolation: Q1 FY2026 Revenue vs Q1 FY2025**. In Cell [4], set **Dense**, **all periods** and **Top-K 3**, leaving the default Section / Table-Aware chunking and query rewrite enabled. The returned periods are FY2025, Q1 FY2026 and FY2025. The Q1 FY2026 passage is a product-ramp disclosure. It mentions a **14% contribution** from an SKU, without supplying either quarter's consolidated revenue. This is an observed retrieval trace. It explains why the three passages alone leave the requested aggregation underdetermined.

Now read Cell [6]. It selects **`tbl-q1-fy2026`** (`fin-q1-fy2026`, page 1), with Q1 FY2026 and Q1 FY2025 columns. The first column has three segment values in millions, **3,560 + 560 + 360 = 4,480**. The tool reports the FY2026 first-quarter share of **79.46%** and Data Center Compute year-over-year growth of **47.72%** from **2,410** to **3,560**. This is a quarter-to-quarter comparison. The earlier annual figure of 75.84% uses a twelve-month denominator.

<div class="gz-callout is-verify">
<p class="gz-callout-title">Find the amount in a different table</p>
<p>In Cell [4], enter <em>How much FY2025 principal does Senior Notes Series B have, in USD billions?</em> Which row and column answer the request? Cell [6] also prints a total and a Series A percentage. Decide which number you would quote and how you would check the scale.</p>
</div>

<details class="chapter-note">
<summary>Check the row and unit</summary>
<p><code>tbl-debt-schedule</code> matches in FY2025 and displays Series A and Series B. The Series B row's <strong>Principal ($M)</strong> value is <strong>580</strong>. Dividing by 1,000 gives <strong>0.580 billion USD</strong>. Preserve the original 580 million in the calculation record. The 1,620 million sum covers the full three-tranche table, and the 39.51% metric names Series A. Both metrics answer a different question from the requested Series B principal.</p>
</details>
