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

A company announcement and a closing price can share a calendar date even when the announcement came later. A database join on those dates looks right, but it can make the backtest count information the rule would not have had. NewsPulse addresses that problem by choosing a later trading date for the outcome and fitting the rule anew for each historical decision.

NewsPulse was a three-person Northwestern CS 310 project with Hong-ming Tan, Jintao Wang, and me. My part was the signal and backtest handler and the Python command-line client. The independent public browser console is an educational frontend that lets you follow the three operations with fixed example data. [Public demo source](https://github.com/1235357/newspulse-cs310-demo)

<a id="1-three-stage-serverless-architecture-op-1-op-3"></a>

## What crosses each service boundary?

The Python client calls the operations in order and checks each response before moving on. The AWS handlers exchange stored inputs through DynamoDB. The client uses each response to decide whether to proceed.

| Operation | What it reads or writes | What the client learns |
| --- | --- | --- |
| **Analyze** | Fetches and scores headlines, then stores articles and daily sentiment. | How many articles were analyzed and how they were summarized. |
| **Correlation** | Reads stored sentiment and obtains daily prices. The price snapshot is available to the signal handler. | How sentiment and returns were associated within the requested period, including descriptive lag zero. |
| **Signal** | Reads sentiment and the price snapshot. It fits its own predictive rule on prior data with lags of one to three trading days. | The latest heuristic label and how frequently the rule and an always-up baseline matched realized directions over the same evaluated cases. |

Read the upper lane in Figure 1 from left to right. The client validates each response. The signal handler applies the chronological rules.

<figure class="kunling-figure" id="newspulse-serverless-pipeline-figure">
<div class="diagram-scroll-frame"><img src="figures/newspulse-serverless-pipeline.svg" alt="A client calls Analyze, Correlation, and Signal in order. The lower lane distinguishes the signal handler’s prior-data fit from the two browser console modes." loading="eager" decoding="async"></div>
<figcaption><strong>Figure 1 — Three requests, two modes.</strong> The upper lane shows the request sequence. The lower lane separates the signal's date rules, the caller's AWS integration, and the local example. <a href="figures/newspulse-serverless-pipeline.svg">Full-size SVG</a> · <a href="figures/newspulse-serverless-pipeline.drawio">Editable Draw.io source</a></figcaption>
</figure>

<a id="2-worked-causal-boundary-walk-forward-window-at-day-t"></a>

## Follow one decision across the cutoff

Take a hypothetical Monday, July 20, and suppose that the fit selects lag 1. The 30-calendar-day window ends on Monday. Lag fitting uses only news observations and realized return dates strictly before Monday. The normalization baseline also uses only earlier sentiment days. The recent sentiment feature can include the Monday UTC news bucket. The prediction therefore targets the first later trading date, Tuesday in this example, and receives its score only from the return for that date.

| Record | Use at the Monday decision |
| --- | --- |
| Earlier sentiment and known returns within the window | Eligible for fitting the lag |
| Monday UTC sentiment | Eligible for the recent sentiment feature |
| Monday return | Excluded from the prior fit |
| Tuesday return when Tuesday is the lag-1 target | Used later to score the prediction |

Lag counts trading dates in the available price series. The lookback counts calendar days. Figure 2 places the fit, feature, and outcome on separate parts of the timeline so you can see which information is available at each step.

<figure class="kunling-figure" id="newspulse-walkforward-window-figure">
<div class="diagram-scroll-frame"><img src="figures/newspulse-walkforward-window.svg" alt="Prior observations feed the fit, the current UTC sentiment bucket can feed the signal, and a later trading-day return scores it." loading="eager" decoding="async"></div>
<figcaption><strong>Figure 2 — A decision and its later outcome.</strong> Read the top lane from the historical window to scoring. The lower lane shows why date buckets cannot establish a same-day forecast and why the statistics must remain inside the prior window. <a href="figures/newspulse-walkforward-window.svg">Full-size SVG</a> · <a href="figures/newspulse-walkforward-window.drawio">Editable Draw.io source</a></figcaption>
</figure>

<a id="3-why-the-public-demo-separates-synthetic-mode-from-live-aws-api-mode"></a>

## Walk the public browser example

Open the public console source or its rendered page and keep **Synthetic example** selected. With the default `AAPL` and 90 days, run the operations one at a time. Expand **Response fields** after each step. Analyze shows 270 articles, Correlation shows 72 pairs, and Signal shows 20 example predictions. Those numbers come from fixed browser responses and illustrate what the interface displays.

The public console describes excluding same-day news. In the course backend, the reference date matters. The news feature can include the decision date, and the measured return is from a later trading date. For live use, the console makes requests through an AWS endpoint supplied by an authorized caller. The import option checks the shape of pasted responses and labels them as imported. [Public console implementation at the reviewed commit](https://github.com/1235357/newspulse-cs310-demo/blob/d518d179664774395e2ecab5c945fa9ffc935457/index.html)

<a id="4-concrete-stage-to-stage-json-contracts-op-1-op-2-op-3"></a>

## Read the denominator before reading the score

In the default browser example, the final card displays this subset of the response fields:

```json
{
  "ticker": "AAPL",
  "signal": "neutral",
  "backtest_days": 20,
  "backtest_accuracy": 0.45,
  "baseline_accuracy": 0.55
}
```

These values illustrate the response shape. A separate offline test runs the Python signal handler against generated rows and an in-memory database substitute. Its weekday-history case checks 14 evaluated predictions and the exact fractions 11/14 for the rule and 5/14 for the baseline. The expected counts verify the test fixture's accounting. In the handler, a neutral prediction, a missing later target, or a flat target return is excluded from both counts. The latest signal label can be neutral even when historical predictions were scorable.

<a id="failure-mode-guards-across-serverless-hops"></a>

### What happens when the input window is incomplete?

The backend requires a complete price snapshot before evaluating the signal and can return an error asking the caller to run Correlation again. Too few observations or a constant prior sentiment series can leave the normalization baseline unavailable. In a historical pass that decision is skipped. The staged client stops dependent requests if the preceding response fails validation.

<a id="5-honest-operational-boundaries-course-scope"></a>

## What the results establish

The code and offline fixtures exercise date handling, cache coverage, output validation, and the shared denominator. The public console lets a reader follow those interfaces without connecting to AWS. Directional accuracy is a comparison over eligible outcomes in the selected sample. An evaluation of trading performance would need a different design, including costs and an independently observed market run.

<a id="6-unseen-diagnostic-self-check-transfer-test"></a>

## Try a new case

> A classmate uses one mean and standard deviation from the whole year, then shifts the feature back one day before scoring each prediction. Where can future information still enter?

**Check yourself.** The mean and standard deviation already contain observations that were unavailable on earlier decision dates. Lagging the feature leaves that dependency in place. To check the boundary, set aside a later observation and confirm that changing it cannot alter the earlier fitted statistics.
