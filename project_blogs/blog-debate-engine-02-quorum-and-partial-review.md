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

Three critics inspect a shift-scheduling patch: one flags a date label, one questions Tuesday's effect on Wednesday's roster, and one times out. Dropping everything wastes findings; synthesizing blindly fakes coverage. A **quorum** gate separates *enough responses to synthesize* from *approval*.

## Quorum gating versus partial returns

<div class="compare-pair">
<div class="compare-card is-negative">
<p class="compare-title">Naive: drop all or fake consensus</p>
<p>Aborting discards valid critiques; synthesizing below quorum hides missing coverage.</p>
</div>
<div class="compare-card is-positive">
<p class="compare-title">Verified: quorum gate + partial state</p>
<p>Calls the judge only at quorum; otherwise returns <code>QUORUM_FAILED</code> or <code>JUDGE_FAILED</code> with surviving critiques.</p>
</div>
</div>

| 3-critic panel outcome | Engine branch | Returned payload |
|---|---|---|
| 2 critiques, 1 timeout + valid judge | Quorum met → synthesize | `COMPLETED` + synthesis & both critiques |
| 1 critique, 2 timeouts | Quorum missed → skip judge | `QUORUM_FAILED` + partial (1 critique) |
| 2 critiques, 1 timeout + judge error | Quorum met → judge fails | `JUDGE_FAILED` + partial (2 critiques) |

Two implementation edge cases: quorum counts `PARSE_FAILED` alongside `SUCCESS` (raw count can exceed valid critiques), and zero usable critiques raises a schema error because `partial_return=True` requires a nonempty list.

## Applied in DebateEngine QuickCritiqueEngine

DebateEngine's single-round `QuickCritiqueEngine` collects critic calls concurrently and isolates quorum checks from synthesis quality. Callers should verify valid critique counts and handle empty-list validation errors.

*Scope & attribution:* Traces v0.2.0 quick-critique branches on invented shift-scheduling inputs without live provider calls. [Collection](https://github.com/1235357/debate-engine/blob/6c3122fc5341af21d05b61772ae4acedbb8bdcf2/src/debate_engine/orchestration/quick_critique.py#L255-L345) · [Quorum](https://github.com/1235357/debate-engine/blob/6c3122fc5341af21d05b61772ae4acedbb8bdcf2/src/debate_engine/orchestration/base.py#L196-L213) · [Judge fail](https://github.com/1235357/debate-engine/blob/6c3122fc5341af21d05b61772ae4acedbb8bdcf2/src/debate_engine/orchestration/quick_critique.py#L347-L383) · [Partial builder](https://github.com/1235357/debate-engine/blob/6c3122fc5341af21d05b61772ae4acedbb8bdcf2/src/debate_engine/orchestration/quick_critique.py#L435-L502) · [Schema](https://github.com/1235357/debate-engine/blob/6c3122fc5341af21d05b61772ae4acedbb8bdcf2/src/debate_engine/schemas/consensus.py#L44-L67) · [SARIF export](blog-debate-engine.html)

## Check yourself {#quick-self-check}

A review returns `COMPLETED` with an approval on an overnight-shift patch, yet the only calendar-boundary critic timed out. What evidence must you obtain before merging?

<details>
<summary>Check yourself</summary>
<p>Verify whether surviving critiques tested midnight boundaries; if not, run a shift-across-midnight test in the target time zone. <code>COMPLETED</code> confirms quorum synthesis, not coverage of the missing critic's specialty.</p>
</details>
