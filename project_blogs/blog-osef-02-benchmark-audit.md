---
title: "OSEF: Which videos belong in the ranking?"
category: "Multimodal & Vision"
domain: "video-procedure-planning"
status: "published"
created: "2026-12-11"
updated: "2026-12-11"
source_type: "research-paper-walkthrough"
metadata_version: "2"
tags:
  - OSEF
  - CVSPP
  - Benchmark Audit
  - Evaluation Design
  - Dataset Splits
---

# OSEF: Which videos belong in the ranking?

In Figure 2, our three-action inventory contains **25,750 eligible videos**. Sources with native procedure labels account for **9,986**. Before using either count to describe a ranking experiment, find which videos and cases that experiment actually used.

In cross-video scene procedure planning (CVSPP), one case asks for the recording, the time window, and an ordered set of actions that connects a described start state to a goal state. A source can supply enough material to construct many such cases while still making it difficult to tell whether a model learned to choose among plausible plans. This chapter follows that decision from the inventory to the audit. [Task and prediction examples](blog-osef-video-evidence.html) · [Paper section on benchmark construction](https://arxiv.org/html/2607.29401v3#S3)

## Read the two scales in Figure 2

<figure class="kunling-figure" id="osef-benchmark-audit-fig2">
<div class="diagram-scroll-frame"><a href="figures/osef-paper-fig2-benchmark-audit.png"><img src="figures/osef-paper-fig2-benchmark-audit.png" alt="Original OSEF Figure 2. Panel (a) shows the native query screening step. Panel (b) counts 25,750 eligible videos across four audit groups and shows a separate scale for three-action windows." width="2400" height="1350" loading="eager" decoding="async"></a></div>
<figcaption><strong>Paper Figure 2.</strong> In panel (a), the wording check covers queries from sources with native procedure labels. In panel (b), the left bars count videos, and the right bars count constructed three-action windows. Figure reproduced from OSEF v3 by Zhentong Ye and co-authors. <a href="https://arxiv.org/html/2607.29401v3#S3.F2">Figure 2 in the paper</a> · <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a></figcaption>
</figure>

Start with three sources that supply original action labels: NIV, COIN and CrossTask. Their left bars add to **147 + 7,341 + 2,498 = 9,986 videos**, or **38.8%** of the inventory. Add the right bars for those same sources and get **1,024 + 19,269 + 14,886 = 35,179 windows**, or **18.3%** of all **192,493** three-action windows. One video can produce multiple windows. The proportions answer different questions. [Original source counts and label types in Table 2](https://arxiv.org/pdf/2607.29401v3#page=4)

You can check the left side of the figure by adding the four published totals. All counts include training and validation records from the historical inventory.

| Group in Figure 2(b) | Eligible videos | How the paper uses the group |
| --- | ---: | --- |
| Native labels | 9,986 | NIV, COIN and CrossTask supply procedure labels for the native comparisons. Each comparison states its cohort and candidate policy. |
| Usable converted | 965 | HiREST and Ego4D GoalStep support plan diagnostics. The paper excludes converted rows from method ranking. |
| Label-degenerate converted | 12,518 | Retained to show where label construction can make a repetitive plan competitive. |
| GUIDE overlap warning | 2,281 | Counted in the inventory and withheld from ranking. |
| **Total** | **25,750** | Eligible videos across the eleven sources at the three-action setting. |

The inventory establishes how much material was constructed. Use the analyzed cohort in the experiment section when quoting a score. For example, COIN contributes 19,269 three-action windows to the inventory. The mixed-candidate joint evaluation uses a particular 4,685-window COIN validation cohort. The appendix records 4,700 validation windows for the earlier historical construction. [Appendix A.2, candidate pools and evaluation populations](https://arxiv.org/pdf/2607.29401v3#page=33)

## Check what the 72.3% measures

The GUIDE audit asks whether the same **query text and ordered reference plan**, taken together, occurred in the training data for each validation case. The paper reports **933 matches among 1,291 validation cases**. Divide 933 by 1,291 and round to one decimal place to get **72.3%**. The remaining 358 cases have no match under that exact-pair check. That count leaves paraphrases and footage duplication unresolved. [GUIDE overlap audit and exact numerator in the supplement](https://arxiv.org/pdf/2607.29401v3#page=37)

The overlap makes it possible for a predictor to see a familiar query–plan combination while evaluating a different candidate recording. It does not establish that a particular model memorized a plan. To investigate what visual evidence the model used, examine the prediction side. In the paper's saved historical GUIDE run, the model has **722 complete-plan hits** among those 1,291 cases and **zero joint hits**. Joint evaluation requires the selected video, enough overlap with the reference interval, and the full ordered plan to match one annotated reference. These results describe the recorded cases and leave the cause of the mismatch unresolved. [Task scoring in Section 4](https://arxiv.org/pdf/2607.29401v3#page=3) · [Fixed-output counts in Appendix Table A.1](https://arxiv.org/pdf/2607.29401v3#page=37)

The paper also checks whether specified target phrases survive in native query text. The exact phrase check found **0/2,028** CrossTask and **0/4,685** COIN three-action mixed-validation queries with those phrases. The appendix still reports recurring query text across those splits. A lexical audit and a query-family audit therefore need separate tests. [Native-query and split checks in Appendix A.2](https://arxiv.org/pdf/2607.29401v3#page=34)

## Change only the plan to test the labels

Take the stored video and interval predictions from a converted source and leave them fixed. Replace each predicted plan with the most frequent training plan for that source. This asks how much the original planner added on that saved evidence.

In the 5,674 historical EgoLearn cases, the stored outputs yield **17 joint hits**. Replacing only their plans yields **18 joint hits**. The fixed-evidence comparison establishes what happens on this cohort when the plan changes. Both counts are small, and the training-majority plan is competitive on this diagnostic. Before using such a source to rank models on their ability to distinguish different procedures, audit the label distribution and cases whose action labels vary. [Fixed-location comparison in Appendix Table A.1](https://arxiv.org/pdf/2607.29401v3#page=37)

When repeating the audit, keep three checks separate. Match recording IDs across splits to detect reuse. Match each fully specified query with its ordered plan to measure exact overlap. Finally, reuse the saved video and interval predictions while substituting the majority plan. Record the denominator and the candidate policy alongside each result so another reader can tell which part of the pipeline the check tested.

## Try the audit on a different dataset

In this fictional audit, a new source yields **240 validation windows from 60 recordings**. None of the validation video IDs occurs in training. Ninety validation windows repeat exact training query–plan pairs, and seven individual feature-row hashes occur on both sides. Keeping the stored locations fixed, the model gives nine joint hits and the training-majority plan gives eleven. What should the audit record, and can these results decide a ranking on new procedures?

<details class="chapter-note">
<summary>Check your reasoning</summary>
<p>Record <strong>90/240 = 37.5%</strong> exact query–plan overlap, zero repeated video IDs under the stated comparison, and seven shared feature-row hashes. Each rate needs its own unit. Map shared feature rows back to the candidate recordings before reporting how many cases they affect. Eleven versus nine shows that the simple plan is competitive on these saved locations and this cohort. Retain the source for diagnosis. Before ranking methods on new procedures, define an evaluation cohort separated by recording and query family, check for near duplicates, and report whether its labels distinguish the procedures being compared.</p>
</details>

[Return to the main OSEF walkthrough](blog-osef-video-evidence.html) · [Continue to the reference-sensitivity study](blog-osef-03-reference-sensitivity.html) · [Read the public preprint](https://arxiv.org/abs/2607.29401v3)
