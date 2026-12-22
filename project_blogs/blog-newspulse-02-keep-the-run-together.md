---
title: "When does one NewsPulse run end?"
category: "Evaluation & Systems"
domain: "serverless-request-consistency"
status: "published"
created: "2026-12-11"
updated: "2026-12-22"
source_type: "multi-chapter-tutorial"
metadata_version: "2.0"
tags:
  - NewsPulse
  - Serverless
  - Request identity
  - Response validation
---

# When does one NewsPulse run end?

Try this in the NewsPulse demo with synthetic data. Pick AAPL, set the window to 90 days and click **Analyze**. Now change the window to 30 days. Should **Correlation** run?

I would expect the second chart to explain the first. But the sentiment score on screen still includes 60 days of news that the new price comparison would leave out. Both cards could say AAPL and both calculations could be correct. Reading them together would still be a mistake.

## Pin normalized inputs across stages

The console remembers what you asked for when you clicked Analyze. Before the next step it compares four values. Which company? How many days? Sample or live data? Which server?

<div class="compare-pair">
<div class="compare-card is-negative">
<p class="compare-badge">Check the ticker alone</p>
<p class="compare-title">AAPL matches</p>
<p>Pairs 90-day Analyze with 30-day Correlation under one <code>AAPL</code> label.</p>
</div>
<div class="compare-card is-positive">
<p class="compare-badge">Check all four inputs</p>
<p class="compare-title">90 days differs from 30</p>
<p>Reset to start a 30-day analysis, or restore 90 days to continue.</p>
</div>
</div>

Here is a small version of the check. Run it with Node.js. The extra spaces in the second ticker disappear before the comparison. Changing the window still matters.

```js
const key = r => JSON.stringify([
  r.ticker.trim().toUpperCase(), r.days, r.mode, r.endpoint
]);
const first = {ticker: "AAPL", days: 90, mode: "sample", endpoint: "/demo"};
const saved = key(first);
for (const edit of [{ticker: " aapl "}, {days: 30}, {endpoint: "/other"}]) {
  console.log(key({...first, ...edit}) === saved ? "Continue" : "Reset first");
}
```

You should see one **Continue** and two **Reset first** messages. In the console, returning the window to 90 lets you keep the original analysis. Resetting discards it.

## Replay & import provenance

| Edit after 90-day Analyze | Observed behavior |
| --- | --- |
| Set `30` → **Run correlation** | Blocked: **Inputs changed. Reset first.** |
| Keep `90`, enter ` aapl ` | Normalizes to `AAPL`; runs cleanly. |
| Reset at `30`, run pipeline | `?days=30` pinned; guard covers `GET /signal/AAPL`. |

Now try an import. A pasted result bypasses the clicks you just tested. Look at the two `days` fields below. A validator that only checks for positive integers will accept both.

```json
{"analyze":{"ticker":"AAPL","articles":90,"days":30},"correlation":{"ticker":"AAPL","pairs":72,"days":90},"signal":{"ticker":"AAPL","backtest_days":20,"backtest_accuracy":0.45,"baseline_accuracy":0.55}}
```

## How the NewsPulse console pins run state {#applied-in-newspulse-cs-310}

The [NewsPulse console](https://github.com/1235357/newspulse-cs310-demo/blob/d518d179664774395e2ecab5c945fa9ffc935457/index.html#L4-L5) labels pasted results **Imported response — not independently verified**. In this example the windows disagree outright. Change both to 90 and the warning still makes sense. Someone could have fetched fresh articles between the two calls.

To check that possibility I would want each response to carry a revision that identifies the input data the server actually read. A shared request label only helps if the server keeps that data fixed throughout the run. [Chapter 1](blog-newspulse-cs310.html) follows the three stages. The [project brief](projects/newspulse-cs310.html) shows where each runs.

## Try it on two monthly reports

Here is a separate exercise with invented employee IDs. Two March reports each show three active people. Would a check on the total catch a stale dashboard?

```js
const payroll = {revision: 8, ids: ["A", "B", "D"]};
const dashboard = {revision: 7, ids: ["A", "B", "C"]};
function compare(a, b) {
  const only = (x, y) => x.ids.filter(id => !y.ids.includes(id));
  return [a.revision === b.revision, only(a, b), only(b, a)];
}
console.log(JSON.stringify(compare(payroll, dashboard)));
console.log(JSON.stringify(compare(payroll, {...dashboard, revision: 8})));
```

The first line prints `[false,["D"],["C"]]`. D appears only in payroll. C appears only on the dashboard. We know where to look, but we still don't know whether anyone joined or left.

The second line changes only the label. The first value becomes `true` and both differences survive. To fix the report, first agree on what "active" means and when March ends. Then rebuild both lists from the same source revision and compare them again.

Now suppose the names match. Each employee gets one $100 allowance for March. A and B each belong to one team. D belongs to two. If you attach a team name to every payment, how much will the dashboard show?

```js
const payments = [["A", 100], ["B", 100], ["D", 100]];
const teams = {A: ["Sales"], B: ["Support"], D: ["Sales", "Support"]};
const rows = payments.flatMap(([id, amount]) =>
  teams[id].map(team => [id, amount, team])
);
for (const report of [payments, rows]) {
  console.log(new Set(report.map(r => r[0])).size,
              report.reduce((sum, r) => sum + r[1], 0));
}
```

You get `3 300` and `3 400`. Print `rows` and look for D. The same payment appears once under Sales and once under Support. Counting distinct people hides the extra row.

For the company total, sum the original payments. For a team breakdown, ask who pays for D. If the teams split the cost equally, Sales and Support each report $150. Try changing D’s allowance to $120. Each team should now report $160, and the two totals should add up to $320.

## Can you trust two exports labeled Q3? {#quick-unseen-self-check}

A `Q3` summary table and a `Q3` revenue chart both pass schema validation, yet the chart was exported before late refunds posted. What would you check before presenting them together?

<details>
<summary>Check yourself</summary>
<p>Compare the source revisions and confirm how each export handles refunds. Shared <code>Q3</code> labels only name the reporting period; mismatched revisions require regenerating both artifacts from one snapshot.</p>
</details>
