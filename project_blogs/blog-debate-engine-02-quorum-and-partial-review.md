---
title: "When can a review continue after a critic fails?"
category: "Evaluation & Systems"
domain: "review-quorum-and-partial-results"
status: "published"
created: "2026-12-11"
updated: "2026-12-26"
source_type: "multi-chapter-tutorial"
metadata_version: "2"
tags:
  - DebateEngine
  - Review quorum
  - Partial results
---

# When can a review continue after a critic fails?

Imagine a nurse working from 10 p.m. Tuesday to 6 a.m. Wednesday. An engineer edits Tuesday’s roster. Will the six hours after midnight still appear on Wednesday?

Three automated reviewers read the patch. One flags a confusing date label. Another asks whether the edit could erase Wednesday’s hours. The specialist assigned to check the date change times out.

The engineer receives a summary. It mentions the risk, but nobody has checked Wednesday’s roster. The review can finish while the question that matters to the nurse remains open.

## What can two replies tell us?

A **quorum** is the minimum number of calls that must count toward a review. DebateEngine requires two out of three. With budget left, it also needs at least one readable critique before asking a model called the judge for a verdict.

<div class="compare-pair">
<div class="compare-card is-negative">
<p class="compare-title">What the review established</p>
<p>Two reviewers raised concerns. Neither ran the overnight shift test.</p>
</div>
<div class="compare-card is-positive">
<p class="compare-title">What to check next</p>
<p>Edit Tuesday’s shift. Open Wednesday’s roster and look for the hours from midnight to 6 a.m.</p>
</div>
</div>

In this invented schedule, assume every reply that arrives is readable. The first and last rows use the same two comments. Only the judge’s response changes.

| Three reviewers | Judge | What the engineer receives |
|---|---|---|
| 2 comments, 1 timeout | Returns a verdict | `COMPLETED` with the verdict and both comments |
| 1 comment, 2 timeouts | Skipped | `QUORUM_FAILED` with one comment |
| 2 comments, 1 timeout | Fails | `JUDGE_FAILED` with both comments |

## Does a malformed reply count? {#applied-in-debateengine-quickcritiqueengine}

Now suppose the second reviewer leaves out a required field. The first comment is still readable and the specialist still times out. What changes in the count?

The [original counter](https://github.com/1235357/debate-engine/blob/6c3122fc5341af21d05b61772ae4acedbb8bdcf2/src/debate_engine/orchestration/base.py#L196-L213) and [revision 124c0e6](https://github.com/1235357/debate-engine/blob/124c0e661ba933ded5d5332fc78fa2bd5da22cb2/src/debate_engine/orchestration/base.py#L200-L216) count calls the same way. Install the latter with `python -m pip install .` from its root in a Python 3.11+ virtual environment. This example changes only the second call’s status. It never contacts a model.

```python
from debate_engine.orchestration.base import check_quorum
from debate_engine.providers.llm_provider import CallResult

for second in ("SUCCESS", "PARSE_FAILED", "ROLE_FAILED"):
    statuses = ["SUCCESS", second, "ROLE_FAILED"]
    calls = [CallResult(status=s, model_used="demo") for s in statuses]
    allowed, count = check_quorum(calls)
    print(second, allowed, count)
```

```text
SUCCESS True 2
PARSE_FAILED True 2
ROLE_FAILED False 1
```

The first two lines both end in `True 2`. The counter accepts `SUCCESS` and `PARSE_FAILED`. It never reads the comments. The [older collection loop](https://github.com/1235357/debate-engine/blob/6c3122fc5341af21d05b61772ae4acedbb8bdcf2/src/debate_engine/orchestration/quick_critique.py#L265-L305) could append raw text after a failed parse. In [revision 124c0e6](https://github.com/1235357/debate-engine/blob/124c0e661ba933ded5d5332fc78fa2bd5da22cb2/src/debate_engine/orchestration/evidence.py#L20-L46), a comment survives only when the call succeeds and returns a structured `CritiqueSchema` object.

The [three-call illustration](https://1235357.github.io/debate-engine/?reply=unreadable#replay) shows why the extra check matters. With **B unreadable**, two calls count and only A’s comment reaches the judge. Switch to **Both unreadable**. Two calls still count, but the judge has nothing to read. The engine skips the judge and reports `NO_READABLE_CRITIQUES`. The illustration runs locally in the page. The following tests exercise Python.

### Where did the second comment go?

The browser routes `/api/quick-critique` and `/api/chat` both run one round. In [revision 201708c](https://github.com/1235357/debate-engine/blob/201708c0b4bb9f56a27e6144b1f0ce14abdb8039/src/debate_engine/api/server.py#L399-L483), the engine already knew both counts. Each route left them out of its response. [Revision 124c0e6](https://github.com/1235357/debate-engine/commit/124c0e661ba933ded5d5332fc78fa2bd5da22cb2) sends both counts through a [shared response function](https://github.com/1235357/debate-engine/blob/124c0e661ba933ded5d5332fc78fa2bd5da22cb2/src/debate_engine/api/server.py#L348-L386). A missing field or a `null` in an older record leaves the count unknown. A recorded zero means the engine counted none.

The [response tests](https://github.com/1235357/debate-engine/blob/124c0e661ba933ded5d5332fc78fa2bd5da22cb2/tests/test_demo_contract.py#L39-L83) use scripted replies. Here A’s reply fails to parse and the third call fails. Only B can supply a readable critique. Both routes return HTTP 200 in both cases. The last three columns come from `debate_metadata`.

| B’s reply | What happens to the judge | `qualifying_reviews` | `readable_critiques` | `termination_reason` |
|---|---|---|---|---|
| Readable | Called but fails | 2 | 1 | `JUDGE_FAILED` |
| Unreadable | Skipped | 2 | 0 | `NO_READABLE_CRITIQUES` |

Both responses report `quorum_achieved=false` because neither delivered a verdict. In the first, `partial_return=true` and B’s comment survives in `critiques_summary`. In the second, `partial_return=false` because there is nothing to return. The [result validator](https://github.com/1235357/debate-engine/blob/6c3122fc5341af21d05b61772ae4acedbb8bdcf2/src/debate_engine/schemas/consensus.py#L44-L67) rejects an empty list marked as a partial result.

### Can an earlier round fill the gap?

A separate job submitted to `POST /v1/debate` can run a second round. In the [payment retry tests](https://github.com/1235357/debate-engine/blob/124c0e661ba933ded5d5332fc78fa2bd5da22cb2/tests/test_round_evidence.py#L200-L229), the first round has three qualifying calls and two readable critiques. The second has two qualifying calls but only one readable critique. The judge receives counts from both rounds and the last round’s critique about a retry key expiring too soon.

Now change just one call in the second round from a success with the wrong type of object to a failure. The same single critique survives, but only one call counts. The job finishes with `QUORUM_FAILED` and no verdict. The first round cannot supply the missing call. In the [job result](https://github.com/1235357/debate-engine/blob/124c0e661ba933ded5d5332fc78fa2bd5da22cb2/src/debate_engine/orchestration/debate.py#L473-L541), the counts describe the final round.

[Chapter 1](blog-debate-engine.html) follows a surviving comment into a code alert. For the roster change, the missing evidence is still on Wednesday’s schedule.

## What if the only midnight-rollover critic timed out? {#quick-self-check}

A review returns `COMPLETED` with an approval on an overnight-shift patch, yet the only critic responsible for calendar boundaries timed out. What evidence do you need before merging?

<details>
<summary>Follow the shift across midnight</summary>
<p>Edit Tuesday’s roster in the intended time zone. Reopen Wednesday and verify that the same nurse still has all six hours from midnight to 6 a.m. <code>COMPLETED</code> tells us the judge returned a verdict. The roster shows whether the hours survived.</p>
</details>
