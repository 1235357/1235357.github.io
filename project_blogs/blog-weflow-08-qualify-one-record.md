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

Ask an LLM to score ten companies in one JSON array and the reply truncates at record seven. Now parsing fails for the whole batch, losing every valid score and hiding which record broke.

Shared batches couple blast radius and blur two distinct states: a **genuine `0.0`** ("non-fit") versus **`null`** ("no answer"). Per-record isolation with explicit three-state persistence fixes both.

## Per-Record Isolation & Three-State Schema

- **One record per call**: Score each normalized company independently and retry failures concurrently without losing accepted rows.
- **Strict contract**: Require `{ "fit_score": 0.0..1.0, "buyer_type": ..., "rationale": ... }`; reject empty or out-of-range JSON.
- **Three states**: Persist `> 0` (review), `0.0` (verified non-fit), and `null + error` (retryable) distinctly—never coerce missing replies to `0.0`.

## Worked Replay Across Three Records

| Record | Shared Batch | Isolated Call | Persisted Action |
| --- | --- | --- | --- |
| **C01** (matching valves) | Truncated (lost) | `fit_score: 0.8` | Save + source link → human review |
| **C02** (restaurant gear only) | Truncated (lost) | `fit_score: 0.0` | Save genuine `0.0` → skip retry |
| **C03** (short excerpt) | Truncated (lost) | Empty reply | Save error, `fit_score: null` → retry |

Valid JSON proves only schema compliance—not that the rationale matches the saved catalog page.

## Why a search can return no leads {#applied-in-my-project-weflow-harness}

In Forge's lead-screening pipeline tied to [WeFlow-Harness](projects/weflow-harness.html), moving from shared batches to per-company concurrent calls preserved valid `0.8`/`0.0` assessments while isolating retryable `null` rows; compare [Ch 07](blog-weflow-07-context-in-a-real-workflow.html) and [Strata Ch 05](blog-strata-05-context-to-generation.html).

Operational analysis from our internal Forge run illustrated on synthetic records `C01–C03`; the table models state transitions, not live precision benchmarks.

## Check yourself {#quick-unseen-self-check}

**Scenario:** On retry, C03 returns valid JSON with `fit_score: 0.9` citing a product absent from its catalog excerpt, while C02 holds a grounded `0.0`. Which record do you reopen?

<details>
<summary>Check yourself</summary>
<p>Keep C02's <code>0.0</code> and reopen C03. Valid JSON does not prove factual grounding—verify the product against C03's source page or mark grounding unresolved.</p>
</details>
