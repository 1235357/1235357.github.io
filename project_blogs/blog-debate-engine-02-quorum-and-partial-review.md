---
title: "When can a review continue after a critic fails?"
category: "Evaluation & Systems"
domain: "review-quorum-and-partial-results"
status: "published"
created: "2026-12-11"
updated: "2026-12-11"
source_type: "multi-chapter-tutorial"
metadata_version: "2"
tags:
  - DebateEngine
  - Review quorum
  - Partial results
---

# When can a review continue after a critic fails?

Three reviewers inspect a shift-scheduling patch: one flags a confusing date label, one asks whether Tuesday's edit breaks Wednesday's roster, and the third times out before replying. Aborting the whole run throws away two concrete warnings; running synthesis anyway pretends the panel had complete coverage.

A **quorum** gate—the minimum number of returned critics required before the judge may synthesize—separates *enough replies to summarize* from *permission to merge*.

## Quorum gating versus partial returns

Keep missing critics explicit in the status payload instead of forcing an all-or-nothing drop:

<div class="compare-pair">
<div class="compare-card is-negative">
<p class="compare-title">Drop all or fake consensus</p>
<p>Aborting discards valid critiques; synthesizing below quorum hides missing coverage.</p>
</div>
<div class="compare-card is-positive">
<p class="compare-title">Quorum gate + partial state</p>
<p>Calls the judge only at quorum; otherwise returns <code>QUORUM_FAILED</code> or <code>JUDGE_FAILED</code> with surviving critiques.</p>
</div>
</div>

On an invented three-critic shift-scheduling panel (quorum = 2), the orchestrator branches cleanly into three states:

| 3-critic panel outcome | Engine branch | Returned payload |
|---|---|---|
| 2 critiques, 1 timeout + valid judge | Quorum met → synthesize | `COMPLETED` + synthesis & both critiques |
| 1 critique, 2 timeouts | Quorum missed → skip judge | `QUORUM_FAILED` + partial (1 critique) |
| 2 critiques, 1 timeout + judge error | Quorum met → judge fails | `JUDGE_FAILED` + partial (2 critiques) |

You can reproduce all three transitions locally in six lines of Python:

```python
def review_branch(critiques: list[str], quorum: int, judge_ok: bool) -> tuple[str, list[str]]:
    if len(critiques) < quorum:
        return ("QUORUM_FAILED", critiques) if critiques else ("EMPTY_ERROR", [])
    return ("COMPLETED", critiques) if judge_ok else ("JUDGE_FAILED", critiques)
```

Two real implementation edge cases matter when wiring callers to `v0.2.0`: first, the quorum counter in [base.py](https://github.com/1235357/debate-engine/blob/6c3122fc5341af21d05b61772ae4acedbb8bdcf2/src/debate_engine/orchestration/base.py#L196-L213) counts `PARSE_FAILED` alongside `SUCCESS`, so raw reply count can exceed usable critiques; second, returning zero usable critiques triggers a Pydantic validation error because [ConsensusResult](https://github.com/1235357/debate-engine/blob/6c3122fc5341af21d05b61772ae4acedbb8bdcf2/src/debate_engine/schemas/consensus.py#L44-L67) requires a non-empty list whenever `partial_return=True`.

## How QuickCritiqueEngine handles partial panels {#applied-in-debateengine-quickcritiqueengine}

In DebateEngine's single-round [QuickCritiqueEngine](https://github.com/1235357/debate-engine/blob/6c3122fc5341af21d05b61772ae4acedbb8bdcf2/src/debate_engine/orchestration/quick_critique.py#L255-L345), critic calls run concurrently and hand off to explicit partial builders when quorum misses or the judge fails. This walkthrough traces those v0.2.0 branches on invented shift-scheduling inputs without live provider calls; downstream callers still need to check valid critique counts and handle empty-list schema errors. For how finished critiques map into Conformity Impact Score and SARIF alerts, see [Chapter 1](blog-debate-engine.html).

## What if the only midnight-rollover critic timed out? {#quick-self-check}

A review returns `COMPLETED` with an approval on an overnight-shift patch, yet the only critic responsible for calendar boundaries timed out. What evidence do you need before merging?

<details>
<summary>Check yourself</summary>
<p>Check whether any surviving critique covered midnight rollovers; if not, run a shift-across-midnight test in the target time zone. <code>COMPLETED</code> proves quorum synthesis ran, not that the missing critic's specialty was checked.</p>
</details>
