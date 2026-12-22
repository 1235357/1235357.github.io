---
title: "When can a review continue after a critic fails?"
category: "Evaluation & Systems"
domain: "review-quorum-and-partial-results"
status: "published"
created: "2026-12-11"
updated: "2026-12-21"
source_type: "multi-chapter-tutorial"
metadata_version: "2"
tags:
  - DebateEngine
  - Review quorum
  - Partial results
---

# When can a review continue after a critic fails?

Imagine a nurse working from 10 p.m. Tuesday to 6 a.m. Wednesday. You change Tuesday’s roster. Will the Wednesday morning shift still appear?

Three automated reviewers look at your patch. One flags a confusing date label. Another asks whether the edit could erase Wednesday’s shift. The reviewer assigned to test midnight boundaries times out.

I’d keep both comments. I’d also want to see that shift on Wednesday’s roster before approving the patch. DebateEngine makes the first decision for you. The second takes a test.

## What can two replies tell us?

A **quorum** is the minimum number of replies needed to continue. In this example, two of the three calls must count. A separate model, the judge, then tries to combine the comments into one review.

<div class="compare-pair">
<div class="compare-card is-negative">
<p class="compare-title">What a green status can hide</p>
<p>Two reviewers replied. Neither ran the overnight shift test.</p>
</div>
<div class="compare-card is-positive">
<p class="compare-title">What to check next</p>
<p>Edit Tuesday’s shift. Open Wednesday’s roster and look for the hours from midnight to 6 a.m.</p>
</div>
</div>

Here are three possible outcomes for this invented schedule. For now, assume every reply that arrives can be read.

| 3-critic panel outcome | Engine branch | Returned payload |
|---|---|---|
| 2 critiques, 1 timeout + valid judge | Quorum met → synthesize | `COMPLETED` + synthesis & both critiques |
| 1 critique, 2 timeouts | Quorum missed → skip judge | `QUORUM_FAILED` + partial (1 critique) |
| 2 critiques, 1 timeout + judge error | Quorum met → judge fails | `JUDGE_FAILED` + partial (2 critiques) |

## Does a malformed reply count? {#applied-in-debateengine-quickcritiqueengine}

Suppose the second reviewer responds, but the program can’t read the expected fields. Would the judge still get called? You can test the counting function from [DebateEngine v0.2.0](https://github.com/1235357/debate-engine/blob/6c3122fc5341af21d05b61772ae4acedbb8bdcf2/src/debate_engine/orchestration/base.py#L196-L213) with three simulated panels.

With Python 3.11 or later, install the project in a virtual environment with `python -m pip install .` from the repository root. The exercise uses local objects and makes no model calls.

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

Compare the first two lines. The counter accepts both `SUCCESS` and `PARSE_FAILED`. Now look at the [loop that collects the comments](https://github.com/1235357/debate-engine/blob/6c3122fc5341af21d05b61772ae4acedbb8bdcf2/src/debate_engine/orchestration/quick_critique.py#L265-L305). A failed parse can contribute a fallback comment if the parser produced one. If it returned nothing, the count still goes up, but the list gets no new comment.

That distinction changes what I’d show in a review screen. Put the number of counted calls beside the comments a person can actually read. If there are no comments, [the result validator](https://github.com/1235357/debate-engine/blob/6c3122fc5341af21d05b61772ae4acedbb8bdcf2/src/debate_engine/schemas/consensus.py#L44-L67) rejects a partial result with an empty list. The counter alone can’t tell you whether a summary was produced.

[Chapter 1](blog-debate-engine.html) follows a finished review into a code alert. Before moving on, try deciding whether you would approve the roster change.

## What if the only midnight-rollover critic timed out? {#quick-self-check}

A review returns `COMPLETED` with an approval on an overnight-shift patch, yet the only critic responsible for calendar boundaries timed out. What evidence do you need before merging?

<details>
<summary>Check yourself</summary>
<p>Check whether any surviving critique covered midnight rollovers; if not, run a shift-across-midnight test in the target time zone. <code>COMPLETED</code> proves quorum synthesis ran, not that the missing critic's specialty was checked.</p>
</details>
