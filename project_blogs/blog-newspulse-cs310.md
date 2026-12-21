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

An earnings headline drops at 5:30 PM on Monday—ninety minutes after the stock market closed—yet it carries the exact same calendar date as Monday's closing price. Join news sentiment and daily prices on `date` alone, and your backtest quietly trades Monday's close using news nobody could have read before the bell.

Honest walk-forward backtesting isolates each decision day: fit normalization statistics and lag choices strictly on prior days, score predictions only against a later trading-day return, and validate every handoff between serverless stages.

<a id="1-three-stage-serverless-architecture-op-1-op-3"></a>

## Three-stage serverless pipeline

The command-line client (CLI) invokes three AWS Lambda handlers in sequence over shared DynamoDB tables, stopping downstream calls whenever an upstream contract check fails. Read Figure 1 across both bands: the top lane traces the three sequential Lambda stages over DynamoDB, while the bottom lane separates strict chronological signal fitting from live AWS versus local synthetic demo modes.

<figure class="kunling-figure" id="newspulse-serverless-pipeline-figure">
<div class="diagram-scroll-frame"><img src="figures/newspulse-serverless-pipeline.svg" alt="Client calls Analyze, Correlation, and Signal sequentially over DynamoDB while separating prior-data signal fitting from demo modes." loading="eager" decoding="async"></div>
<figcaption><strong>Figure 1 — Three staged requests and two demo modes.</strong> Top lane traces sequential Lambda calls over DynamoDB; bottom lane separates chronological signal rules from live AWS versus synthetic demo modes. <a href="figures/newspulse-serverless-pipeline.svg">SVG →</a> · <a href="figures/newspulse-serverless-pipeline.drawio">Draw.io →</a></figcaption>
</figure>

| Operation | DynamoDB state | Client output |
| --- | --- | --- |
| **Analyze** | Fetches/scores headlines → stores articles & daily UTC sentiment | Article count & sentiment summary |
| **Correlation** | Reads sentiment, fetches daily prices, caches price snapshot | Descriptive window correlation (incl. lag 0) |
| **Signal** | Reads sentiment + snapshot; fits lags 1–3 on strictly prior days | Latest signal + rule vs. always-up accuracy |

<a id="2-worked-causal-boundary-walk-forward-window-at-day-t"></a>

## Walk-forward causal window at day `t`

Lookback spans 30 calendar days strictly prior to `t`; forecast lag spans 1–3 later trading days. Walk along the timeline in Figure 2 from left to right: the fitted mean and standard deviation (z-score baseline) close strictly before day `t`, day-`t` Coordinated Universal Time (UTC) sentiment feeds the feature, and scoring waits for a subsequent trading-day close.

<figure class="kunling-figure" id="newspulse-walkforward-window-figure">
<div class="diagram-scroll-frame"><img src="figures/newspulse-walkforward-window.svg" alt="Timeline separating prior fit window, decision-date UTC sentiment feature, and later trading-day target return." loading="eager" decoding="async"></div>
<figcaption><strong>Figure 2 — Decision boundary versus future scoring target.</strong> Fit and z-score statistics stay strictly before day <code>t</code>; day-<code>t</code> UTC sentiment feeds the feature; a later trading-day return scores it. <a href="figures/newspulse-walkforward-window.svg">SVG →</a> · <a href="figures/newspulse-walkforward-window.drawio">Draw.io →</a></figcaption>
</figure>

<div class="math-formula"><code>Fit &amp; Z-score: [t - 30d, t)  |  Feature: UTC sentiment up to t  |  Score target: return(t + lag), lag in {1, 2, 3}</code></div>

On decision date **Monday, July 20** (with selected `lag = 1`):

| Record | Role on Monday |
| --- | --- |
| Prior 30-day sentiment & returns (`< Mon`) | Fits lag (`1–3`) & normalization baseline |
| Monday UTC sentiment bucket | Current sentiment feature |
| Monday closing return | **Excluded** from fit & baseline |
| Tuesday closing return | Out-of-sample scoring target |

You can test whether a rolling normalizer leaks future data locally in five lines of Python by perturbing a future day and asserting day `t`'s z-score does not move:

```python
def causal_zscore(series: list[float], t: int, lookback: int = 30) -> float:
    prior = series[max(0, t - lookback):t]
    mean = sum(prior) / len(prior)
    std = (sum((x - mean) ** 2 for x in prior) / len(prior)) ** 0.5
    return (series[t] - mean) / std  # mutating series[t+1:] leaves causal_zscore(series, t) bit-identical
```

<a id="3-why-the-public-demo-separates-synthetic-mode-from-live-aws-api-mode"></a>
<a id="4-concrete-stage-to-stage-json-contracts-op-1-op-2-op-3"></a>

## JSON contract and denominator guards

In the public console's fixed **Synthetic example** (`AAPL`, 90 days: `270` articles → `72` pairs → `20` predictions), Signal returns:

```json
{"ticker":"AAPL","signal":"neutral","backtest_days":20,"backtest_accuracy":0.45,"baseline_accuracy":0.55}
```

Neutral calls, missing future targets, and flat zero returns are excluded from both accuracy denominators. An offline weekday test fixture verifies exact `11/14` (rule) versus `5/14` (always-up baseline) accounting.

<a id="failure-mode-guards-across-serverless-hops"></a>

### Incomplete-window guards

Signal rejects incomplete price snapshots (instructing the caller to rerun Correlation) and skips historical days with too few samples or zero-variance prior sentiment.

<a id="5-honest-operational-boundaries-course-scope"></a>

## How our CS 310 team structured NewsPulse {#applied-in-newspulse-cs-310}

NewsPulse was our Northwestern CS 310 team project with Hong-ming Tan and Jintao Wang, where I built the signal/backtest handler and Python CLI. The [public console repository](https://github.com/1235357/newspulse-cs310-demo) ([pinned console](https://github.com/1235357/newspulse-cs310-demo/blob/d518d179664774395e2ecab5c945fa9ffc935457/index.html)) keeps fixed synthetic mode, live caller-supplied AWS endpoints, and labeled pasted imports separate. Note one subtle wording boundary: while console copy mentions excluding same-day news, the backend reads decision-date UTC news and scores strictly on a later trading day; fixtures test causal hygiene rather than live trading returns. Continue to [Chapter 2](blog-newspulse-02-keep-the-run-together.html) for multi-step run identity, or read the [NewsPulse brief](projects/newspulse-cs310.html).

<a id="6-unseen-diagnostic-self-check-transfer-test"></a>

## Where does future information leak into a full-year z-score? {#quick-unseen-self-check}

A classmate standardizes sentiment using one full-year mean and standard deviation, then lags the standardized feature by one day before scoring. Where does future information still enter?

<details>
<summary>Check yourself</summary>
<p>The full-year mean and standard deviation already embed future days unavailable at earlier decision dates; lagging the standardized feature leaves that leak intact. Verify causality by perturbing a later observation and confirming zero change to earlier fitted statistics.</p>
</details>
