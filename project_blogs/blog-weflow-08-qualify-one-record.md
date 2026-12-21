---
title: "What to do when a lead-screening batch comes back empty"
category: "Agents & MCP"
domain: "grounded-lead-screening"
status: "published"
created: "2026-12-11"
updated: "2026-12-21"
source_type: "multi-chapter-tutorial"
metadata_version: "2"
tags:
  - WeFlow-Harness
  - Evidence provenance
  - Structured output
  - Retry isolation
---

# What to Do When a Lead-Screening Batch Comes Back Empty

The sales team gave us ten companies to check. The results table was empty. Did every company fail the screening, or did the screening itself fail?

I investigated this problem in Forge. Here’s a simplified example you can reproduce. Ask a model to return ten company scores in a single JSON array. Suppose it runs out of space halfway through the seventh company. You can still see six complete scores in the text. A standard JSON parser rejects the whole array because the closing bracket never arrived.

## What should we retry?

We can ask for one company per request and save each reply as it arrives. That costs more requests and repeats the instructions. In return, a broken reply for company seven leaves the other nine results alone.

Each reply needs a numeric `fit_score` between 0 and 1, a buyer type and a reason. Check those fields before saving a score. If a reply is empty, record the error so you can find the company again. Giving it a zero would tell the sales team that someone checked the catalog and ruled it out.

## Three companies, three different decisions

Imagine we’re looking for buyers of industrial valves. These three fictional examples use the same screening rules. Which company needs another request?

| Record | Shared Batch | Isolated Call | Persisted Action |
| --- | --- | --- | --- |
| **C01** (matching valves) | Truncated (lost) | `fit_score: 0.8` | Save + source link → human review |
| **C02** (restaurant gear only) | Truncated (lost) | `fit_score: 0.0` | Save genuine `0.0` → skip retry |
| **C03** (short excerpt) | Truncated (lost) | Empty reply | Save error, `fit_score: null` → retry |

## The one-line bug that puts a company back in the queue

Try this in Python 3. The scores have already passed the format checks. Python uses `None` for a missing JSON value.

```python
scores = {"C01": 0.8, "C02": 0.0, "C03": None}
print([key for key, score in scores.items() if not score])
print([key for key, score in scores.items() if score is None])
```

The first line of output includes both C02 and C03. Python treats zero and `None` as false in a condition. The second check asks exactly what we need to know: which score is missing? Only C03 remains. Replace `None` in the dictionary with `0.0` and run it again. The second list should be empty.

## What should the sales team see?

Imagine opening the sales dashboard on Monday. Three companies came in. One looks promising, one sells the wrong equipment, and one still needs a second look. A dashboard that says "1 lead" hides the unfinished work.

Show two counts side by side. The team can review **1 candidate** now. The system has scored **2 of 3 companies**. Click the unfinished count and you should see just `C03`.

Try this handoff with a teammate. Ask them to retry the missing score twice. If the first retry succeeds, what should the second click do?

<details>
<summary>Compare the two clicks</summary>
<p>On the first click, save the result for C03. On the second, the retry queue should be empty. Check that C01 still appears only once and C02 still has its zero.</p>
</details>

## Why a search can return no leads {#applied-in-my-project-weflow-harness}

Yingda Yu and the Spartina contributors built [WeFlow-Harness](projects/weflow-harness.html). I investigated empty results in the related Forge screening workflow and documented the change to concurrent requests, one per company. To debug a similar failure, compare what the model returned with what the table could display.

[Strata Chapter 5](blog-strata-05-context-to-generation.html) explains why an answer can end mid-record. [WeFlow Chapter 7](blog-weflow-07-context-in-a-real-workflow.html) follows a result into a team conversation.

## Which record should you reopen? {#quick-unseen-self-check}

Suppose that on retry, `C03` returns valid JSON with `fit_score: 0.9`, citing a product that never appears in its catalog excerpt, while `C02` holds a grounded `0.0`. Which record should you reopen?

<details>
<summary>Check yourself</summary>
<p>Keep <code>C02</code>'s <code>0.0</code> and reopen <code>C03</code>. Valid JSON does not prove factual grounding—verify the cited product against <code>C03</code>'s source page or mark grounding unresolved.</p>
</details>
