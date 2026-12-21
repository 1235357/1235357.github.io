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

Ask for Data Center Compute’s share of FY2025 revenue, and a top-2 chunk search returns two segments (`$11,240M` and `$2,190M`) while omitting the third (`$1,390M`). Summing only the retrieved rows gives a bogus denominator of `$13,430M` (`83.69%`) instead of the full table’s `$14,820M` (`75.84%`).

Vector similarity finds relevant prose, but multi-row sums, shares, and year-over-year ratios require **deterministic structured table/SQL execution** over the complete row population — with strict period and unit checks.

<div class="notebook-callout">
<span><strong>Replay the share calculation:</strong> Open Preset 1 (<em>Segment Revenue &amp; Exact Share FY2025</em>) in <code>Cell [6]</code> and compare the two displayed preview rows against the three-row denominator formula.</span>
<a href="browser-rag/notebook.html#cell-structured">Open Cell [6] Structured Table Lookup →</a>
</div>

## Routing between unstructured text and structured tables

Route narrative questions ("Why did margin change?") to passage retrieval and exact arithmetic ("What share / YoY growth?") to a typed table or SQL tool, keeping issuer, fiscal period, and unit attached at every step ([Anyscale Structured Data](https://docs.anyscale.com/rag/structured-data)).

<figure class="kunling-figure" id="structured-data-rag-figure">
<div class="diagram-scroll-frame">
<img src="figures/09-structured-data-rag.svg" alt="Conceptual routing diagram for semantic passage search, a filtered lookup, and structured calculation with a unit check." loading="eager" decoding="async">
</div>
<figcaption>Figure 1 · Hybrid routing architecture: classify each query into unstructured text retrieval, filtered lookup, or deterministic table aggregation, checking fiscal period and currency units before merging results. <a href="figures/09-structured-data-rag.svg">Open full-size SVG →</a> · <a href="figures/09-structured-data-rag.drawio">Editable Draw.io XML →</a>.</figcaption>
</figure>

## The limits of unstructured chunk similarity

Under **Dense / all periods / Top-K 3** on Preset 2 (*Q1 FY2026 vs. Q1 FY2025 Revenue*), retrieval pulls two FY2025 passages and one Q1 product-ramp note (`14%` SKU share) — zero consolidated totals. Structured `Cell [6]` instead resolves `tbl-q1-fy2026` (page 1) and computes exact arithmetic over all three segment rows:

- **FY2025 annual share** (`tbl-segment-fy2025`): `11,240 / (11,240 + 2,190 + 1,390) = 11,240 / 14,820 = 75.84%` (USD millions).
- **Q1 FY2026 share &amp; YoY growth** (`tbl-q1-fy2026`): `3,560 / (3,560 + 560 + 360) = 3,560 / 4,480 = 79.46%`; YoY `(3,560 − 2,410) / 2,410 = +47.72%`.

Because structured tools can still mis-route when period matching is soft rather than an exact predicate, always audit the returned `fiscalPeriod` and `unit` fields:

| Query Edit on Preset 1 | Cell [6] Output | Required Verification |
| --- | --- | --- |
| `FY 2025` (spaced) | Matches `tbl-segment-fy2025` (`USD millions`) | Spaced full-year recognizer succeeds. |
| `FY25` (shorthand) | Matches `tbl-segment-fy2025` by topic overlap | Shorthand not parsed; verify `fiscalPeriod` explicitly. |
| `FY2023` (wrong year) | Returns `tbl-segment-fy2025` with `matched: true` | **Reject** — soft scoring returned the wrong fiscal year! |
| `USD billions` | Values stay in `USD millions` | Divide by `1,000` explicitly; keep raw unit in trace. |
| `FY2027` or `Japanese yen` | `matched: false`, empty rows/metrics | Guardrail caught known out-of-scope token; still check scope. |

<div class="compare-pair">
<div class="compare-card is-positive">
<p class="compare-badge">COMPLETE ROW POPULATION</p>
<p class="compare-title">Full-year FY2025, all three segments</p>
<p><code>11,240 + 2,190 + 1,390 = 14,820</code> USD millions → exact share <code>75.84%</code> with matching numerator and denominator scope.</p>
</div>
<div class="compare-card is-negative">
<p class="compare-badge">TRUNCATED TOP-K SUM</p>
<p class="compare-title">Summing only the two previewed rows</p>
<p><code>11,240 + 2,190 = 13,430</code> silently drops Sovereign Cloud Systems (<code>1,390</code>) and inflates the share to <code>83.69%</code>.</p>
</div>
</div>

## Deterministic table and SQL tool paths

In production SQL integrations, expose typed parameters or allowlisted queries inside a **read-only sandbox**, enforce tenant/period predicates at the database layer, and assert returned units before passing numbers to prose synthesis ([Anyscale SQL tool use](https://docs.anyscale.com/rag/structured-data#direct-integration-with-agents-and-tool-use)).

<figure class="kunling-figure" id="text-to-sql-tool-loop-figure">
<div class="diagram-scroll-frame">
<img src="figures/09b-text-to-sql-tool-loop.svg" alt="Conceptual structured tool loop in which a schema guides a proposed query, a read-only sandbox executes it, and a check validates returned units." loading="eager" decoding="async">
</div>
<figcaption>Figure 2 · Guarded SQL tool loop: inject exact table schemas into query generation, execute inside a read-only sandbox with row/timeout caps, and validate returned period and units before answer assembly. <a href="figures/09b-text-to-sql-tool-loop.svg">Open full-size SVG →</a> · <a href="figures/09b-text-to-sql-tool-loop.drawio">Editable Draw.io XML →</a>.</figcaption>
</figure>

Verify both the 3-row share (`$14,820M`, `75.84%`) and the `FY2023` soft-match trap directly in Node.js against `browser-rag/notebook-engine.mjs`:

```js
import assert from 'node:assert/strict';
import { PRESET_QUESTIONS, STRUCTURED_TABLES } from './browser-rag/notebook-corpus.mjs';
import { runStructuredTableLookup } from './browser-rag/notebook-engine.mjs';

const q = PRESET_QUESTIONS.find(p => p.id === 'preset-segment-fy2025').query;
const run = text => runStructuredTableLookup(STRUCTURED_TABLES, text);

const annual = run(q);
assert.deepEqual([annual.tableId, annual.matchedRows.length, annual.unit], ['tbl-segment-fy2025', 2, 'USD millions']);
assert.deepEqual(annual.computedMetrics.slice(0, 2).map(m => m.value), ['$14,820M', '75.84%']);
assert.equal(run(q.replace('FY2025', 'FY2023')).fiscalPeriod, 'FY2025'); // soft match trap!
assert.equal(run(q.replace('FY2025', 'FY2027')).matched, false);
```

## Applied in my project

In the [Jupyter RAG Notebook (`Cell [6]`)](browser-rag/notebook.html#cell-structured), `runStructuredTableLookup` computes deterministic totals, shares, and YoY deltas over the synthetic table catalog while exposing `tableId`, `fiscalPeriod`, and `unit` in raw JSON. For real SEC PDFs, [NVIDIA Financial RAG](projects/financial-rag.html) binds declared fiscal periods at startup ([Chapter 08](08-source-bound-startup.html)) and the [Browser Inspector](browser-rag/inspector.html) isolates explicit source-cell lookup from LLM drafts.

*Scope & Attribution:* Routing and SQL sandbox design follow [Anyscale Structured Data](https://docs.anyscale.com/rag/structured-data); Notebook `Cell [6]` runs deterministic in-memory JavaScript tables over synthetic Horizon Photonics data (no live SQL engine), and its displayed SQL string describes the query logically.

<div class="gz-callout is-verify">
<p class="gz-callout-title">Unseen-Case Self-Check</p>
<p>In Cell [4], ask: <em>“How much FY2025 principal does Senior Notes Series B have, in USD billions?”</em> Cell [6] matches <code>tbl-debt-schedule</code>, shows Series B Principal (<code>$M</code>) = <code>580</code>, and also prints a 3-tranche sum (<code>1,620</code>) and Series A share (<code>39.51%</code>). What exact value do you report and what must stay in the audit trail?</p>
</div>

<details class="chapter-note">
<summary>Check yourself</summary>
<p>Report <strong>0.580 billion USD</strong> (<code>580 / 1,000</code>) and retain the raw source cell (<code>580 USD millions</code>, FY2025, Series B row) in the calculation trace. Ignore the <code>1,620M</code> total and <code>39.51%</code> Series A share — both answer different questions.</p>
</details>
