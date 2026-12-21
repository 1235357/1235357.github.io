---
title: "When does one NewsPulse run end?"
category: "Evaluation & Systems"
domain: "serverless-request-consistency"
status: "published"
created: "2026-12-11"
updated: "2026-12-11"
source_type: "multi-chapter-tutorial"
metadata_version: "2.0"
tags:
  - NewsPulse
  - Serverless
  - Request identity
  - Response validation
---

# When does one NewsPulse run end?

You click **Analyze** for `AAPL` over a 90-day window, adjust the window input to 30 days, and click **Correlation**. Both result cards still display `AAPL` at the top, silently stitching a 90-day sentiment pass to a 30-day price correlation as if they belonged to the same run.

Multi-step clients must pin the full normalized request tuple at step 1, block mid-run parameter drift until reset, and mark pasted JSON bundles unverified whenever no shared backend run ID links them.

## Pin normalized inputs across stages

Checking only the ticker symbol misses silent window and endpoint drift between clicks:

<div class="compare-pair">
<div class="compare-card is-negative">
<p class="compare-badge">UNPINNED UI</p>
<p class="compare-title">Ticker match hides drift</p>
<p>Pairs 90-day Analyze with 30-day Correlation under one <code>AAPL</code> label.</p>
</div>
<div class="compare-card is-positive">
<p class="compare-badge">PINNED RUN STATE</p>
<p class="compare-title">Locks full request tuple</p>
<p>Saves ticker, window, mode, and endpoint at Step 1; blocks drift until reset.</p>
</div>
</div>

You can enforce that step-1 pin in six lines of JavaScript before issuing stage 2 or 3:

```js
const normalize = (r) => `${r.ticker.trim().toUpperCase()}|${r.days}|${r.mode}|${r.endpoint}`;
function guardStep(pinnedKey, currentInput) {
  if (pinnedKey && normalize(currentInput) !== pinnedKey) throw new Error('Inputs changed. Reset first.');
  return pinnedKey || normalize(currentInput);
}
```

## Replay & import provenance

Starting from a 90-day `AAPL` Analyze pass in synthetic mode, three edits exercise the guard cleanly:

| Edit after 90-day Analyze | Observed behavior |
| --- | --- |
| Set `30` → **Run correlation** | Blocked: **Inputs changed. Reset first.** |
| Keep `90`, enter ` aapl ` | Normalizes to `AAPL`; runs cleanly. |
| Reset at `30`, run pipeline | `?days=30` pinned; guard covers `GET /signal/AAPL`. |

Pasting a mismatched bundle (`"days": 30` Analyze paired with `"days": 90` Correlation) passes field-level schema checks yet still flags **Imported response — not independently verified**:

```json
{"analyze":{"ticker":"AAPL","articles":90,"days":30},"correlation":{"ticker":"AAPL","pairs":72,"days":90},"signal":{"ticker":"AAPL","backtest_days":20,"backtest_accuracy":0.45,"baseline_accuracy":0.55}}
```

## How the NewsPulse console pins run state {#applied-in-newspulse-cs-310}

These client-side run guards live in the [pinned NewsPulse console](https://github.com/1235357/newspulse-cs310-demo/blob/d518d179664774395e2ecab5c945fa9ffc935457/index.html#L4-L5) and replay deterministically in synthetic mode. Client pinning stops accidental UI drift, while proving true backend coherence across stages still requires a server-issued `run_id` or snapshot digest. For the three-stage Lambda pipeline and walk-forward causal boundaries, see [Chapter 1](blog-newspulse-cs310.html) or the [NewsPulse brief](projects/newspulse-cs310.html).

## Which single field proves a Q3 table and chart came from one run? {#quick-unseen-self-check}

A `Q3` summary table and a `Q3` revenue chart both pass schema validation, yet the chart was exported before late refunds posted. What single field determines whether they belong to the same run?

<details>
<summary>Check yourself</summary>
<p>Compare the source snapshot revision (or run ID) recorded in each export. Shared <code>Q3</code> labels only name the reporting period; mismatched revisions require regenerating both artifacts from one snapshot.</p>
</details>
