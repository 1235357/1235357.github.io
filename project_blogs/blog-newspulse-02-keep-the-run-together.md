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

Run **Analyze** for `AAPL` over 90 days, then switch the window to 30 days before clicking **Correlation**. Both cards still display `AAPL`, disguising mismatched time windows as one run.

Multi-step clients must pin the full normalized request tuple across steps and mark pasted bundles unverified without a backend run ID.

## Pin normalized inputs across stages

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

## Replay & import provenance

Starting from 90-day `AAPL` Analyze in synthetic mode:

| Edit after 90-day Analyze | Observed behavior |
| --- | --- |
| Set `30` → **Run correlation** | Blocked: **Inputs changed. Reset first.** |
| Keep `90`, enter ` aapl ` | Normalizes to `AAPL`; runs cleanly. |
| Reset at `30`, run pipeline | `?days=30` pinned; guard covers `GET /signal/AAPL`. |

Pasting a mismatched bundle (`"days": 30` Analyze + `"days": 90` Correlation) passes field checks yet flags **Imported response — not independently verified**:

```json
{"analyze":{"ticker":"AAPL","articles":90,"days":30},"correlation":{"ticker":"AAPL","pairs":72,"days":90},"signal":{"ticker":"AAPL","backtest_days":20,"backtest_accuracy":0.45,"baseline_accuracy":0.55}}
```

## Applied in NewsPulse CS 310

Guards live in the [pinned console](https://github.com/1235357/newspulse-cs310-demo/blob/d518d179664774395e2ecab5c945fa9ffc935457/index.html#L4-L5). See [Chapter 1](blog-newspulse-cs310.html) and the [NewsPulse brief](projects/newspulse-cs310.html).

*Scope & attribution:* Synthetic-mode replay of the public console; proving backend coherence requires a shared `run_id` or snapshot digest.

## Check yourself {#quick-unseen-self-check}

<div class="gz-callout is-verify">
<p class="gz-callout-title">Verify artifact provenance</p>
<p>A <code>Q3</code> table and <code>Q3</code> chart both pass schema checks, yet the chart predates late refunds. What single field decides if they match?</p>
</div>

<details>
<summary>Check yourself</summary>
<p>Compare the source snapshot revision in each export. Shared <code>Q3</code> labels only name the period; mismatched revisions require regenerating both from one snapshot.</p>
</details>
