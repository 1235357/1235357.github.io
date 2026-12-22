---
title: "When NewsPulse can use a headline in its backtest"
category: "Evaluation & Systems"
domain: "serverless-time-series"
status: "published"
created: "2026-11-28"
updated: "2026-12-21"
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

Suppose a company announces earnings at 5:30 p.m. in New York on Monday. Could I have used that headline to trade at 4 p.m.? Of course not. But if I join two tables on Monday’s date, the headline and the closing price land on the same row.

I wrote the signal and backtest handler and the Python command-line client for NewsPulse, our Northwestern CS 310 team project. The line I had to draw was between the day a headline belongs to and the moment a reader could act on it.

NewsPulse groups headlines by UTC day. The announcement fits inside Monday’s UTC bucket, which closes hours after the New York market. I can use that completed bucket to study a later return. To simulate a 4 p.m. decision, I would need to check when each headline actually reached the system and cut the input off at 4 p.m.

<a id="1-three-stage-serverless-architecture-op-1-op-3"></a>

## Three-stage serverless pipeline

I split the client’s work into three calls. Follow the top row of Figure 1 and ask what the next call needs. For example, if Correlation fails to save the prices, Signal has no complete price history to score against. The client stops there.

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

Try changing Tuesday’s news. What should happen to Monday’s score? In this small example the two earlier observations are 1 and 3. Their mean is 2 and their standard deviation is 1. Monday’s 4 is two standard deviations above that mean.

```python
from statistics import mean, pstdev

def score(values, t):
    prior = values[max(0, t - 30):t]
    if len(prior) < 2 or pstdev(prior) == 0:
        return None
    return (values[t] - mean(prior)) / pstdev(prior)

news = [1, 3, 4, 5]  # Thursday, Friday, Monday, Tuesday
before = score(news, 2)
news[3] = 500
after = score(news, 2)
print(before, after)
assert before == after == 2.0
```

Both numbers print as `2.0`. Now replace the slice with `values[:]` and run it again. The assertion fails. Tuesday has changed the scale we used on Monday. This test catches that particular mistake. It cannot tell us when Monday’s headlines arrived.

<a id="3-why-the-public-demo-separates-synthetic-mode-from-live-aws-api-mode"></a>
<a id="4-concrete-stage-to-stage-json-contracts-op-1-op-2-op-3"></a>

## JSON contract and denominator guards

In the public console's fixed **Synthetic example** (`AAPL`, 90 days: `270` articles → `72` pairs → `20` predictions), Signal returns:

```json
{"ticker":"AAPL","signal":"neutral","backtest_days":20,"backtest_accuracy":0.45,"baseline_accuracy":0.55}
```

In the example, the rule got 9 of 20 right. Always predicting an increase got 11 right. Why divide by 20 when we started with 270 articles? Several articles can contribute to one day. We also skip neutral calls, missing future returns and flat days for both methods.

A separate weekday test uses deliberately chosen inputs and gives 11/14 for the rule and 5/14 for always predicting an increase. The winner flips. The useful check is whether both methods counted the same 14 cases.

<a id="failure-mode-guards-across-serverless-hops"></a>

### Incomplete-window guards

Signal rejects incomplete price snapshots (instructing the caller to rerun Correlation) and skips historical days with too few samples or zero-variance prior sentiment.

<a id="5-honest-operational-boundaries-course-scope"></a>

## How our CS 310 team structured NewsPulse {#applied-in-newspulse-cs-310}

I worked with Hong-ming Tan and Jintao Wang. In the [public console](https://github.com/1235357/newspulse-cs310-demo), choose **Synthetic example** to reproduce the numbers above. You can also supply AWS endpoints or paste results from a previous run.

One phrase in the [console](https://github.com/1235357/newspulse-cs310-demo/blob/d518d179664774395e2ecab5c945fa9ffc935457/index.html) about excluding same-day news can mislead you. Monday’s news goes into the signal. Monday’s return stays out of the fit. Tuesday supplies the answer for a one-day lag.

What happens if you change the date range between calls? [Try it in Chapter 2](blog-newspulse-02-keep-the-run-together.html) or [open the project brief](projects/newspulse-cs310.html).

<a id="6-unseen-diagnostic-self-check-transfer-test"></a>

## Where does future information leak into a full-year z-score? {#quick-unseen-self-check}

A classmate standardizes sentiment using one full-year mean and standard deviation, then lags the standardized feature by one day before scoring. Where does future information still enter?

<details>
<summary>Check yourself</summary>
<p>The full-year mean and standard deviation already embed future days unavailable at earlier decision dates; lagging the standardized feature leaves that leak intact. Verify causality by perturbing a later observation and confirming zero change to earlier fitted statistics.</p>
</details>
