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

Suppose you run Analyze for `AAPL` over 90 days. Before running Correlation, you shorten the window to 30 days. Both response cards would show the same ticker, so a screen could make them look like two steps of one run. The NewsPulse browser console prevents this combination by remembering the inputs from the first operation. [Pinned public console source](https://github.com/1235357/newspulse-cs310-demo/blob/d518d179664774395e2ecab5c945fa9ffc935457/index.html#L5)

## Reset when a request changes

The console trims and uppercases the ticker and converts the history window to a number. It stores those values together with the operating mode and the normalized endpoint for that run. Before the next operation it compares the new values with the stored ones. If they differ, the existing cards remain visible and the console asks for a reset before making another request.

The table records a local replay of the public console's script in synthetic mode. You can repeat the steps in the console. Each row starts from the 90-day Analyze result. [Console controls and request code](https://github.com/1235357/newspulse-cs310-demo/blob/d518d179664774395e2ecab5c945fa9ffc935457/index.html#L4-L5)

| Change after Analyze | What happens next |
| --- | --- |
| Change `90` to `30` and select **Run correlation** | The console says **Inputs changed. Reset first.** The 90-day Analyze card remains the only result. |
| Keep `90` and enter ` aapl ` | The normalized ticker is still `AAPL`. Correlation runs with the 90-day window. |
| Set `30`, reset, and run the pipeline | Analyze and Correlation both show `?days=30`. The Signal request is `GET /signal/AAPL`. The console's history check still covers that step, even though the request URL omits the window. |

## Check what an imported bundle proves

Paste this synthetic bundle into the console's import view. Analyze uses the 30-day fixture counts and Correlation uses the 90-day fixture count. The code checks three response bodies for a consistent ticker and validates each operation's fields. [Import validation and display labels](https://github.com/1235357/newspulse-cs310-demo/blob/d518d179664774395e2ecab5c945fa9ffc935457/index.html#L5)

```json
{
  "analyze": {"message":"success","ticker":"AAPL","articles":90,"new_articles":30,"days":30},
  "correlation": {"message":"success","ticker":"AAPL","correlation":0.24,"best_lag":1,"pairs":72,"days":90},
  "signal": {"message":"success","ticker":"AAPL","signal":"neutral","backtest_days":20,
             "backtest_accuracy":0.45,"baseline_accuracy":0.55}
}
```

The bundle passes and receives the console's **Imported response — not independently verified** label. A shared run identifier or source-snapshot reference from the backend would give readers a way to check whether the records belong together.

## Try it on a different service

A reporting tool imports a table and a chart. Both say `Q3` and pass schema validation. The chart was exported before refunds were posted. What single piece of evidence would help you decide whether to publish them together?

<details>
<summary>Check your reasoning</summary>
<p>Compare the source snapshot recorded by each export. If they came from different revisions, regenerate both from one snapshot. A shared quarter label describes the period covered and leaves the underlying revision open.</p>
</details>
