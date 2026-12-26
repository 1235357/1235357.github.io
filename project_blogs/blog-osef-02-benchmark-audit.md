---
title: "OSEF: Which videos belong in the ranking?"
category: "Multimodal & Vision"
domain: "video-procedure-planning"
status: "published"
created: "2026-12-11"
updated: "2026-12-26"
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

On GUIDE, the planner returned 722 correct plans in 1,291 validation cases. A viewer who also needed the right video and a sufficiently close time window got no complete matches. We found another striking count in the same split. In 933 cases the question and its annotated plan had already appeared together in training.

Those totals answer different questions. One counts correct predictions, the other counts repeated examples. Neither tells us which answers the model remembered. My co-authors and I kept GUIDE in the inventory and left it out of the model rankings.

## Read the two scales in Figure 2

The eleven sources supplied 25,750 eligible recordings. A single recording can yield many windows of three consecutive actions. Figure 2(b) therefore counts 192,493 windows alongside those recordings. Both counts include training and validation. Panel (a) examines the words in a question, a separate check that becomes important when a whole question recurs.

<figure class="kunling-figure" id="osef-benchmark-audit-fig2">
<div class="diagram-scroll-frame"><img src="figures/osef-paper-fig2-benchmark-audit.png" alt="Figure 2 shows question screening and the video inventory. Three native sources account for 9,986 of 25,750 videos and 35,179 of 192,493 windows." width="2400" height="1350" loading="eager" decoding="async"></div>
<figcaption><strong>Figure 2. Eleven sources, counted in two ways.</strong> Panel (a) checks questions for action names. Panel (b) groups recordings on the left and three-action windows on the right. OSEF v3 (<a href="https://arxiv.org/html/2607.29401v3#S3.F2">paper</a> · <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>).</figcaption>
</figure>

The three native procedure sources in [Table 2](https://arxiv.org/pdf/2607.29401v3#page=4) contributed 147 eligible recordings from NIV, 7,341 from COIN and 2,498 from CrossTask. Together they account for **9,986 videos (38.8%)** and **35,179 windows (18.3%)**. Of the eight other sources, six used action labels derived from descriptions. Charades-Ego and GUIDE retained labels from their source datasets.

| Group in Figure 2(b) | Videos | Role in evaluation |
| --- | ---: | --- |
| **Native procedures** (NIV, COIN, CrossTask) | 9,986 | We ranked models on the selected validation examples in these sources. |
| **Plans derived from descriptions** (HiREST, GoalStep) | 965 | We used these examples to examine plan predictions separately. |
| **Frequent repeated predictions** (Charades-Ego, ActivityNet, YouCook2, EgoLearn, TACoS) | 12,518 | In some sources, always guessing the same plan matched the model. |
| **GUIDE** | 2,281 | We left this source out of the rankings because so many question and plan pairs recurred. |
| **Total inventory** | **25,750** | Each recording supplies at least one three-action window. |

To reconstruct a score, follow one source into its split. COIN’s historical inventory of 19,269 windows included 14,569 for training and 4,700 for validation. The later mixed split had 14,558 training windows and **4,685 validation cases**. That last number is the denominator for each run of the three-step COIN comparison ([Appendix A.2](https://arxiv.org/pdf/2607.29401v3#page=33)).

## Separate split overlap from label degeneracy

The GUIDE split check needs only questions and reference plans. A second test on EgoLearn requires saved predictions. It asks how often the system would still succeed if it chose the most common training plan for every location.

<div class="math-formula"><code>GUIDE · Repeated question and plan pairs = 933 / 1,291 = 72.3%</code></div>

<div class="compare-pair">
<div class="compare-card is-negative">
<p class="compare-badge">GUIDE · 1,291 validation cases</p>
<p class="compare-title">Which answers also found the right segment?</p>
<p>The saved predictions matched 722 plans. In 535 cases the recording also matched. None of those cases cleared the window overlap requirement (<a href="https://arxiv.org/pdf/2607.29401v3#page=37">Table A.1</a>).</p>
</div>
<div class="compare-card is-negative">
<p class="compare-badge">EgoLearn · 5,674 validation cases</p>
<p class="compare-title">What changed when we replaced the plan?</p>
<p>We kept each predicted recording and window fixed. The model and the constant guess each matched 105 plans. Joint matches rose from 17 to 18 because the correct plans fell on different cases.</p>
</div>
</div>

In this example each validation row has one reference. Its `loc_ok` field records whether the saved video and interval match that reference. The calling code supplies the most frequent plan in training. If several references are valid for one example, the location and the replacement plan must agree with the same reference.

```python
def audit_split(train_rows, val_rows, majority_plan):
    val_rows = list(val_rows)
    if not val_rows:
        raise ValueError("At least one validation example is required")
    majority_plan = tuple(majority_plan)
    train_pairs = {(r["query"], tuple(r["plan"])) for r in train_rows}
    overlap = sum((r["query"], tuple(r["plan"])) in train_pairs for r in val_rows)
    maj_hits = sum(tuple(r["plan"]) == majority_plan and r["loc_ok"] for r in val_rows)
    return overlap / len(val_rows), maj_hits  # keep overlap and majority substitution separate
```

Changing a saved location can change the second result while leaving the repetition count alone. Changing the words in a validation question can change the first result while leaving the saved location and labels alone. The EgoLearn substitution by itself tells us nothing about how often questions repeated.

There is a third distinction. In the mixed validation sets, no question contained an exact action phrase from the catalogue, across 2,028 CrossTask and 4,685 COIN cases. Yet **2,014** of those CrossTask questions and **4,312** of those COIN questions appeared verbatim in training ([Appendix A.2](https://arxiv.org/pdf/2607.29401v3#page=34)). A question can recur without naming the answer.

## How the audit shaped OSEF's ranking cohorts {#applied-in-osef}

We used selected NIV, COIN and CrossTask validation sets for the primary comparisons in [OSEF v3 (§3)](https://arxiv.org/html/2607.29401v3#S3), [Chapter 1](blog-osef-video-evidence.html) and the [OSEF brief](projects/osef-video-evidence.html). Matching strings can miss paraphrases, and distinct recording IDs can still refer to similar footage. Even with the same examples and the same predictions, changing how a scorer rounds times can reverse a ranking. [Chapter 3](blog-osef-03-reference-sensitivity.html) shows how.

## A small example with three separate counts {#quick-unseen-self-check}

Imagine a collection of 240 validation windows from 60 videos. No recording ID appears in both splits, yet 90 validation questions and plans occur together in training. Seven feature rows also share a hash across splits. The question and plan overlap is 90/240, or 37.5%. The seven matching rows need to be traced back to their recordings before drawing conclusions about duplicate footage.

<div class="gz-callout is-verify">
<p>At the saved locations the model gets 9 joint matches and the most frequent training plan gets 11. Suppose we reword only the 90 repeated questions so none matches training. The exact repetition count falls to zero. If we keep the predictions and labels fixed, the two joint counts remain 9 and 11. A new run would be needed to see how the planner actually responds to those questions.</p>
</div>
