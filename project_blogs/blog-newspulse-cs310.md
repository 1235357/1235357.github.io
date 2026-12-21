---
title: "When NewsPulse can use a headline in its backtest"
category: "Evaluation & Systems"
domain: "serverless-time-series"
status: "published"
created: "2026-11-28"
updated: "2026-12-11"
source_type: "project-deep-dive"
metadata_version: "2.0"
tags:
  - NewsPulse
  - CS 310
  - AWS Lambda
  - Walk-Forward Backtest
  - Look-Ahead Bias
  - Serverless
---

<a id="newspulse-cs-310-pipeline-staged-aws-lambda-execution-walk-forward-backtests-and-honest-demo-boundaries"></a>

# When NewsPulse can use a headline in its backtest

A headline published after market close shares the same calendar date as that day's closing price. Joining news and prices on `date` quietly leaks future returns into the backtest.

Honest time-series backtesting isolates each decision date: fit parameters strictly on prior days, score only against a later trading-day return, and validate every stage boundary.

<a id="1-three-stage-serverless-architecture-op-1-op-3"></a>

## Three-stage serverless pipeline

The CLI calls three AWS Lambda handlers in order via DynamoDB, halting downstream hops on validation errors.

<figure class="kunling-figure" id="newspulse-serverless-pipeline-figure">
<div class="diagram-scroll-frame"><img src="figures/newspulse-serverless-pipeline.svg" alt="Client calls Analyze, Correlation, and Signal sequentially over DynamoDB while separating prior-data signal fitting from demo modes." loading="eager" decoding="async"></div>
<figcaption><strong>Figure 1 — Three requests, two modes.</strong> Top lane traces staged client calls and DynamoDB state; bottom lane separates chronological signal rules from live AWS vs. local demo modes. <a href="figures/newspulse-serverless-pipeline.svg">SVG</a> · <a href="figures/newspulse-serverless-pipeline.drawio">Draw.io</a></figcaption>
</figure>

| Operation | DynamoDB state | Client output |
| --- | --- | --- |
| **Analyze** | Fetches/scores headlines → stores articles & daily UTC sentiment | Article count & sentiment summary |
| **Correlation** | Reads sentiment, fetches daily prices, caches price snapshot | Descriptive window correlation (incl. lag 0) |
| **Signal** | Reads sentiment + snapshot; fits lags 1–3 on strictly prior days | Latest signal + rule vs. always-up accuracy |

<a id="2-worked-causal-boundary-walk-forward-window-at-day-t"></a>

## Walk-forward causal window at day `t`

Lookback counts 30 calendar days; lag counts 1–3 trading days.

<figure class="kunling-figure" id="newspulse-walkforward-window-figure">
<div class="diagram-scroll-frame"><img src="figures/newspulse-walkforward-window.svg" alt="Timeline separating prior fit window, decision-date UTC sentiment feature, and later trading-day target return." loading="eager" decoding="async"></div>
<figcaption><strong>Figure 2 — Decision vs. later outcome.</strong> Fit and z-score statistics stay strictly before day <code>t</code>; day-<code>t</code> UTC sentiment feeds the feature; a later trading-day return scores it. <a href="figures/newspulse-walkforward-window.svg">SVG</a> · <a href="figures/newspulse-walkforward-window.drawio">Draw.io</a></figcaption>
</figure>

<div class="math-formula"><code>Fit &amp; Z-score: [t - 30d, t)  |  Feature: UTC sentiment up to t  |  Score target: return(t + lag), lag in {1, 2, 3}</code></div>

On decision date **Monday, July 20** (selected `lag = 1`):

| Record | Role on Monday |
| --- | --- |
| Prior 30-day sentiment & returns (`< Mon`) | Fits lag (`1–3`) & normalization baseline |
| Monday UTC sentiment bucket | Current sentiment feature |
| Monday closing return | **Excluded** from fit & baseline |
| Tuesday closing return | Out-of-sample scoring target |

<a id="3-why-the-public-demo-separates-synthetic-mode-from-live-aws-api-mode"></a>
<a id="4-concrete-stage-to-stage-json-contracts-op-1-op-2-op-3"></a>

## JSON contract and denominator guards

In the public console's fixed **Synthetic example** (`AAPL`, 90 days: `270` articles → `72` pairs → `20` predictions), Signal returns:

```json
{"ticker":"AAPL","signal":"neutral","backtest_days":20,"backtest_accuracy":0.45,"baseline_accuracy":0.55}
```

Neutral calls, missing future targets, and flat returns are excluded from both accuracy denominators. An offline weekday test fixture verifies exact `11/14` (rule) vs. `5/14` (always-up) accounting.

<a id="failure-mode-guards-across-serverless-hops"></a>

### Incomplete-window guards

Signal rejects incomplete price snapshots (requesting a Correlation rerun) and skips historical days with too few samples or zero-variance prior sentiment.

<a id="5-honest-operational-boundaries-course-scope"></a>

## Applied in NewsPulse CS 310

The public console separates fixed synthetic mode, live caller-supplied AWS endpoints, and labeled pasted imports ([pinned console](https://github.com/1235357/newspulse-cs310-demo/blob/d518d179664774395e2ecab5c945fa9ffc935457/index.html) · [repo](https://github.com/1235357/newspulse-cs310-demo)). While console text mentions excluding same-day news, the backend uses decision-date UTC news and scores strictly on a later trading day. See the [NewsPulse brief](projects/newspulse-cs310.html) and [Chapter 2 run identity](blog-newspulse-02-keep-the-run-together.html).

*Scope & attribution:* Northwestern CS 310 team project with Hong-ming Tan, Jintao Wang, and Zhentong Ye (signal/backtest handler & Python CLI); fixtures verify causal hygiene, not live trading returns.

<a id="6-unseen-diagnostic-self-check-transfer-test"></a>

## Check yourself {#quick-unseen-self-check}

<div class="gz-callout is-verify">
<p class="gz-callout-title">Spot hidden normalization leakage</p>
<p>A classmate standardizes sentiment using one full-year mean and standard deviation, then lags the standardized feature by one day before scoring. Where does future information still enter?</p>
</div>

<details>
<summary>Check yourself</summary>
<p>The full-year mean and standard deviation already embed future days unavailable at earlier decisions; lagging the feature leaves that leak intact. Verify causality by perturbing a later observation and confirming zero change to earlier fitted statistics.</p>
</details>
