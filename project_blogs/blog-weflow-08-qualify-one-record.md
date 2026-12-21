---
title: "What to do when a lead-screening batch comes back empty"
category: "Agents & MCP"
domain: "grounded-lead-screening"
status: "published"
created: "2026-12-11"
updated: "2026-12-11"
source_type: "multi-chapter-tutorial"
metadata_version: "2"
tags:
  - WeFlow-Harness
  - Evidence provenance
  - Structured output
  - Retry isolation
---

# What to Do When a Lead-Screening Batch Comes Back Empty

You ask a language model to score ten prospective companies inside one big JSON array. Halfway through company seven, the model hits its output limit and cuts off mid-brace. Now JSON parsing fails for the whole response—discarding the six valid scores you already received and hiding which record actually broke.

Packing ten independent records into one prompt couples their failure radius and blurs two completely different states: a **genuine `0.0`** ("checked and confirmed not a fit") versus **`null`** ("no answer yet—retry"). Isolating one record per call and saving three explicit states fixes both problems.

## Per-Record Isolation & Three-State Schema

- **One record per call**: Score each normalized company in its own call so a timeout or truncation on one record never erases accepted results for the others.
- **Strict output contract**: Require `{ "fit_score": 0.0..1.0, "buyer_type": ..., "rationale": ... }`; reject empty strings or out-of-range numbers before saving.
- **Three distinct states**: Store `> 0` (send to review), `0.0` (verified non-fit—do not retry), and `null` plus an error code (retryable) separately. Never turn a missing reply into `0.0`.

## Worked Replay Across Three Records

Using three synthetic companies (`C01–C03`), compare what survives a truncation in a shared batch versus isolated per-record calls:

| Record | Shared Batch | Isolated Call | Persisted Action |
| --- | --- | --- | --- |
| **C01** (matching valves) | Truncated (lost) | `fit_score: 0.8` | Save + source link → human review |
| **C02** (restaurant gear only) | Truncated (lost) | `fit_score: 0.0` | Save genuine `0.0` → skip retry |
| **C03** (short excerpt) | Truncated (lost) | Empty reply | Save error, `fit_score: null` → retry |

You can check this contract on paper with any small JSON validator: confirm that a parser error leaves `C01` and `C02` untouched and writes `fit_score: null` (never `0.0`) for `C03`. Remember too that valid JSON proves only format compliance—not that the rationale actually matches the saved catalog page.

## Why a search can return no leads {#applied-in-my-project-weflow-harness}

Yingda Yu and the Spartina contributors built the WeFlow-Harness foundation; in our internal Forge lead-screening pipeline built alongside [WeFlow-Harness](projects/weflow-harness.html), I analyzed why whole-batch screening returned empty tables and documented moving to per-company concurrent calls so valid `0.8` and `0.0` assessments stayed intact while empty replies queued cleanly for retry.

The `C01–C03` table above uses synthetic company records to model those state transitions rather than reporting live precision benchmarks. For how scored records hand off into chat rooms, see [Chapter 7](blog-weflow-07-context-in-a-real-workflow.html); for why output length budgets truncate structured generations, see [Strata Chapter 5](blog-strata-05-context-to-generation.html).

## Which record should you reopen? {#quick-unseen-self-check}

Suppose that on retry, `C03` returns valid JSON with `fit_score: 0.9`, citing a product that never appears in its catalog excerpt, while `C02` holds a grounded `0.0`. Which record should you reopen?

<details>
<summary>Check yourself</summary>
<p>Keep <code>C02</code>'s <code>0.0</code> and reopen <code>C03</code>. Valid JSON does not prove factual grounding—verify the cited product against <code>C03</code>'s source page or mark grounding unresolved.</p>
</details>
