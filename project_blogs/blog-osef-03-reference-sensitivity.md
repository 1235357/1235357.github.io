---
title: "OSEF: When the Scoring Rule Changes the Winner"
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
  - Temporal Grounding
  - Evaluation Design
  - Intersection over Union
---

# OSEF: When the Scoring Rule Changes the Winner

At an overlap cutoff of 0.5, compatible-mass decoding leads by **2.40 percentage points** on one set of three-action NIV reference intervals and trails by **3.10 points** on another. The compared predictions, candidate lists, reference videos, and reference action labels stay fixed. In Figure S3, find the upper-left panel and ask what changes between the blue circle and the orange square at 0.5. [OSEF v3, §6.5](https://arxiv.org/html/2607.29401v3#S6.SS5)

## Read one point, then move along the curve

<figure class="kunling-figure" id="osef-reference-sensitivity-fig-s3">
<div class="diagram-scroll-frame"><a href="figures/osef-paper-fig-s3-reference-sensitivity.png"><img src="figures/osef-paper-fig-s3-reference-sensitivity.png" alt="OSEF supplementary Figure S3. Four NIV panels show paired compatible-mass minus MAP joint-success differences by evaluation overlap cutoff for three ways of representing reference intervals. In the upper-left panel at 0.5, the original-grid point is above zero and the unsnapped point is below zero." width="1700" height="1057" loading="eager" decoding="async"></a></div>
<figcaption><strong>Supplementary Figure S3.</strong> The curves compare fixed predictions on the same development cases within each panel. The vertical axis gives the mean paired change in joint success in percentage points. The dashed zero line marks equal aggregate scores. Reproduced from OSEF v3 by Zhentong Ye and co-authors. <a href="https://arxiv.org/pdf/2607.29401v3#page=49">Original figure and analysis</a> · <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a></figcaption>
</figure>

The horizontal axis is the **evaluation cutoff**. Each prediction passes when one annotated reference matches its video and complete action sequence and the intersection over union (IoU) of the two intervals meets that cutoff. Move along one curve to apply a different scoring cutoff to the same outputs. Move vertically between curves at a fixed cutoff to change the reference representation. Compatible-mass decoding uses its own **compatibility cutoff of 0.5** throughout the figure. That determines which same-video intervals can contribute probability to the same complete plan before a prediction is saved. [Appendix C.3 and Figure S3](https://arxiv.org/pdf/2607.29401v3#page=49)

Read the upper-left panel at 0.5. With the original grid, compatible mass (CM) scores **29.33%** and maximum a posteriori decoding (MAP) scores **26.93%**. With the unsnapped annotation endpoints, CM scores **16.32%** and MAP scores **19.42%**. Subtract MAP from CM separately within each reference convention. The panel uses three seeds with **333 development cases per seed**. The other panels show four-action OSEF and a separate CONQUER-derived replay for each action count. For example, at a 0.5 cutoff all three four-action OSEF points are above zero in the upper-right panel. The three-action reversal and the four-action result each belong to their own cohort and setting. [Main §6.5](https://arxiv.org/html/2607.29401v3#S6.SS5) · [Seed and case counts in the Figure S3 caption](https://arxiv.org/pdf/2607.29401v3#page=49)

For each paired case, a CM-only success contributes +1 to the gap, a MAP-only success contributes −1, and agreement contributes zero. A plotted zero can therefore hide cases that change in opposite directions. You can reproduce the subtraction from the reported aggregate percentages. To recompute the curve or count the two directions of disagreement, you would need the stored prediction intervals and reference records for each case and seed. The hand calculation below uses invented intervals to make the procedure inspectable.

## Change the reference by hand

The supplement starts with the same normalized annotation endpoints and represents them three ways. The original legacy grid **A** sets the inclusive first and last bin indices to floor(15 × start) and ceil(15 × end), clamped to 0–15. The unsnapped reference **B** retains the normalized endpoints. The outward grid cover **D** includes every 16-bin cell with positive overlap. A grid bin numbered m spans [m/16, (m + 1)/16). The procedure changes the scoring interval while keeping the identity and action labels of the reference. [Appendix C.3, reference conventions](https://arxiv.org/pdf/2607.29401v3#page=48)

Take an illustrative case and express time in units of one grid cell. The recorded endpoint pair is **[4.5, 6.5)**. MAP returns **[5, 6)** and CM returns **[6, 8)**. Both returns match the same reference video and complete plan. For each reference, compute IoU as overlap length divided by union length. A score of exactly 0.5 passes.

| Reference convention | Reference in grid-cell units | MAP IoU | CM IoU |
| --- | --- | ---: | ---: |
| A · Original grid | [4, 8) | 1/4 | **1/2** |
| B · Unsnapped | [4.5, 6.5) | **1/2** | 1/7 |
| D · Outward cover | [4, 7) | 1/3 | 1/4 |

Under A, CM covers two of the four cells and passes. Under B, MAP covers one of the reference's two cells and passes. CM overlaps B by half a cell, and their union spans three and a half cells. Under D, the two returns each overlap by one cell, but their unions differ. The reversal comes entirely from rescoring the stored intervals.

## Choose the protocol before reading the scores

Start from the task. An application that displays 16 selectable bins might justify a primary grid-based score. A task that promises continuous annotation bounds can require a score on that time base. Before comparing decoders, record the time base and endpoint conversion, reference identities, overlap cutoff, seed and case cohort, and the one-reference rule. Preserve both decoded outputs. Then present the primary comparison and the other plausible conventions as sensitivity checks. Choosing a convention from the curve after inspecting which decoder it favors makes that result exploratory. An independent comparison can apply the chosen protocol on previously unused cases.

The preprint separately varies the **decoding** cutoff with fixed scores and references. Raising it from 0.5 to 0.9 changes the decoder’s outputs. In the reported NIV check, successes at the 0.5 **evaluation** cutoff fall from **604 to 481**, while successes at the 0.9 evaluation cutoff rise from **8 to 46**. The cross-check uses **2,304 NIV fit–case pairs**. It answers a different experimental question from Figure S3. Keep the cutoff and the frozen inputs visible whenever you report either result. [Appendix C.3, changing the decoding cutoff](https://arxiv.org/pdf/2607.29401v3#page=48)

## Try the same distinction in a new evaluation

A team freezes two predictions for the same reference video and plan. One returns [2, 5), the other [3, 4), and the reference is [3, 5). The team first scores at 0.5 and then at 0.6. Next it proposes rerunning the second decoder with a different compatibility cutoff and choosing the best setting from this same set. What changes in each step, and what would you publish?

<details class="chapter-note">
<summary>Check your reasoning</summary>
<p>The overlaps are 2/3 and 1/2. Both pass at 0.5, while only the first passes at 0.6. The first step rescored fixed outputs. The proposed decoder rerun can change the second output and is a new comparison. Keep the original 0.5 result if it was the predefined primary one, report 0.6 as a sensitivity check, and label any setting selected from the same cases as exploratory. Apply a frozen configuration and scoring protocol to unused cases before making a new comparative claim.</p>
</details>

[Read the saved predictions in Chapter 1](blog-osef-video-evidence.html) · [Read the benchmark audit in Chapter 2](blog-osef-02-benchmark-audit.html) · [Read the public preprint](https://arxiv.org/abs/2607.29401v3)
