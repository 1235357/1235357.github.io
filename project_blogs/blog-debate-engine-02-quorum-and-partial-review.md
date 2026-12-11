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

A team asks three automated reviewers to check a shift-scheduling change. One points out a confusing date label. A second asks whether a change to Tuesday might affect Wednesday's roster. The third times out. Should the system send the two responses to a judge, return the comments without a verdict, or discard the review?

DebateEngine's single-round `QuickCritiqueEngine` separates the decision to proceed from the outcome of synthesis. It runs the critic calls together and collects their outcomes individually. Its **quorum** is the minimum number of qualifying calls needed before trying the judge. That threshold says nothing about which recommendation the judge should choose. [Critic collection and quorum check](https://github.com/1235357/debate-engine/blob/6c3122fc5341af21d05b61772ae4acedbb8bdcf2/src/debate_engine/orchestration/quick_critique.py#L255-L345)

## Walk the same review through three outcomes

Assume the cost budget has room and any successful critic returns a typed critique. These invented cases trace the actual branches in the quick-critique code.

| Critic responses | What happens next | What the team receives |
| --- | --- | --- |
| Two critiques, one timeout | The engine calls the judge. The judge returns a valid synthesis. | The synthesis and both available critiques. Wednesday still needs a test if the evidence is inconclusive. |
| One critique, two timeouts | The engine skips the judge because quorum was missed. | `QUORUM_FAILED` and the available critique as a partial result. |
| Two critiques, one timeout | The engine calls the judge. The judge does not return a valid synthesis. | `JUDGE_FAILED` and both available critiques as a partial result. |

The counter also includes `PARSE_FAILED` alongside `SUCCESS`. A provider can respond with text that fails the critique schema, so the count alone cannot tell you how many valid critiques reached the judge. There is a separate edge case at zero usable critiques. The partial builder requests `partial_return=True`, while the result schema requires a nonempty critique list for that flag. A caller should handle the resulting validation failure when the builder receives an empty list. [Quorum implementation](https://github.com/1235357/debate-engine/blob/6c3122fc5341af21d05b61772ae4acedbb8bdcf2/src/debate_engine/orchestration/base.py#L196-L213) · [Judge failure branch](https://github.com/1235357/debate-engine/blob/6c3122fc5341af21d05b61772ae4acedbb8bdcf2/src/debate_engine/orchestration/quick_critique.py#L347-L383) · [Partial builder](https://github.com/1235357/debate-engine/blob/6c3122fc5341af21d05b61772ae4acedbb8bdcf2/src/debate_engine/orchestration/quick_critique.py#L435-L502) · [Result validation](https://github.com/1235357/debate-engine/blob/6c3122fc5341af21d05b61772ae4acedbb8bdcf2/src/debate_engine/schemas/consensus.py#L44-L67)

## Try one apparently successful review

A review returns `COMPLETED`. The only critic who normally checks calendar boundaries timed out. The other two submitted valid critiques and the judge recommends approval. The proposed code changes when the next day starts for overnight shifts. What evidence would you seek before using that recommendation?

<details>
<summary>Check your reasoning</summary>
<p>Read the available comments and identify whether either critic supplied evidence about overnight boundaries. Check the behavior with a shift crossing midnight in the affected time zone, or obtain a focused review that covers that case. The completed run establishes that the available critiques were synthesized. It cannot fill the missing reviewer’s gap.</p>
</details>

[See what the review exports after synthesis](blog-debate-engine.html)
