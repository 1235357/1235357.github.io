---
title: "OSEF: When the Scoring Rule Changes the Winner"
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
  - Temporal Grounding
  - Evaluation Design
  - Intersection over Union
---

# OSEF: When the Scoring Rule Changes the Winner

A viewer wants to see a short procedure that begins at 4.5 seconds and ends at 6.5 seconds. One clip runs from 5 to 6 seconds. Another runs from 6 to 8. The first covers a full second of the action and the second covers only half a second. A scorer that first rounds the annotation to a grid can still give the second clip the higher score.

Those seconds are an illustration. In the study, my co-authors and I kept the outputs from three runs on 333 three-action NIV development examples. Changing how the scorer represented the annotated boundaries reversed the ranking of the two methods.

## Read Figure S3 across cutoffs and grids

Maximum a posteriori (MAP) decoding picks the most likely combination of recording, interval and plan. Compatible-Mass (CM) decoding pools support for the same plan across overlapping intervals in one recording. A joint match requires the right recording, the full sequence of actions in order and enough overlap with one reference ([§6.5](https://arxiv.org/html/2607.29401v3#S6.SS5)).

The overlap measure is intersection over union (IoU), the time the windows share divided by the time covered by either window. In Figure S3, the horizontal axis gives the minimum IoU for a match. The vertical axis shows CM’s joint success rate minus MAP’s in percentage points. The separate cutoff for deciding which intervals CM can pool stays at 0.5.

<figure class="kunling-figure" id="osef-reference-sensitivity-fig-s3">
<div class="diagram-scroll-frame"><img src="figures/osef-paper-fig-s3-reference-sensitivity.png" alt="In the upper-left panel, the three-step NIV gap between CM and MAP changes sign at a fixed evaluation cutoff of 0.5 when the reference boundaries change." width="1700" height="1057" loading="eager" decoding="async"></div>
<figcaption><strong>Supplementary Figure S3. Scoring the same answers three ways.</strong> In the upper-left panel at 0.5, CM leads by 2.40 percentage points on the 16-bin grid and trails by 3.10 points with unrounded annotation boundaries. OSEF v3 (<a href="https://arxiv.org/pdf/2607.29401v3#page=49">supplement</a> · <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>).</figcaption>
</figure>

With a cutoff of 0.5, switching from the 16-bin grid to unrounded boundaries brought CM’s score from **29.33% to 16.32%** and MAP’s from **26.93% to 19.42%**. Both scores fell, and CM lost enough matches to put MAP ahead.

The upper-right panel shows a different outcome. On the 288 four-action NIV cases at 0.5, CM retained its lead under both rules. An average can hide individual changes. One example that starts to pass can cancel one that stops passing.

## Recompute the reversal by hand

Number the 16 bins from 0 to 15. Bin `m` covers `[m/16, (m+1)/16)` of the video. For NIV we normalized the annotated start and end by the number of rows in the original feature data. We did not independently check those positions against a playback clock. In the 16-second illustration each bin lasts one second ([Appendix C.3](https://arxiv.org/pdf/2607.29401v3#page=48)).

<div class="math-formula"><code>IoU(P, R) = |P ∩ R| / |P ∪ R|</code></div>

Write the normalized start as `s = 4.5/16` and the end as `e = 6.5/16`. Rule A gives the first and last **included bin numbers**. The first is `floor(15s) = 4` and the last is `ceil(15e) = 7`. Bin 7 ends at second 8, so the scorer uses `[4, 8)`.

Rule B keeps the unrounded interval `[4.5, 6.5)`. Rule D takes the smallest covering set of whole bins, from `floor(16s)` through `ceil(16e) − 1` inclusive. Here those are bins 4 through 6, giving `[4, 7)`. In the table, MAP has the short cut and CM the longer cut. Both have the right video and plan.

| Convention | Reference | MAP `[5, 6)` IoU | CM `[6, 8)` IoU | Pass at 0.5 |
| --- | --- | ---: | ---: | --- |
| **A · Paper grid** | `[4, 8)` | 1/4 | **1/2** | CM |
| **B · Unsnapped** | `[4.5, 6.5)` | **1/2** | 1/7 | MAP |
| **D · Outward cover** | `[4, 7)` | 1/3 | 1/4 | Neither |

Under rule B, the longer cut shares half a second with the reference. Their union runs from 4.5 to 8 seconds. Dividing 0.5 by 3.5 gives 1/7. The shorter cut fits inside the two-second reference, so its one second of overlap gives 1/2. This calculation reproduces both columns for each row.

```python
from fractions import Fraction

def iou(p, r):
    shared = max(0, min(p[1], r[1]) - max(p[0], r[0]))
    union = (p[1] - p[0]) + (r[1] - r[0]) - shared
    return Fraction(shared) / Fraction(union)

for ref in [(4, 8), (4.5, 6.5), (4, 7)]:
    print(iou((5, 6), ref), iou((6, 8), ref))
```

So far the two clips have stayed fixed. A separate study changed which windows the decoder could pool. That step can change the clip a viewer sees.

<div class="compare-pair">
<div class="compare-card is-positive">
<p class="compare-badge">Scoring saved answers · Figure S3</p>
<p class="compare-title">The scorer sees a different reference</p>
<p>Keep the video, interval and action labels for each prediction. Change the boundary rule or the required overlap and count the matches again.</p>
</div>
<div class="compare-card is-negative">
<p class="compare-badge">Changing the decoder · Appendix C.3</p>
<p class="compare-title">The decoder can select a different window</p>
<p>Eight models each answered 288 four-action NIV cases, giving 2,304 predictions per setting. Raising CM’s pooling cutoff from 0.5 to 0.9 reduced joint matches at an evaluation cutoff of 0.5 from 604 to 481. At an evaluation cutoff of 0.9, matches rose from 8 to 46.</p>
</div>
</div>

## Which timing rule fits the viewer’s needs? {#applied-in-osef}

The contrast in [OSEF v3 (§6.5 and Appendix C.3)](https://arxiv.org/abs/2607.29401v3) matters when a product lets a viewer choose a clip. A player that offers only whole bins and one that can seek to a precise time may need different tests. For a future comparison, specify the cases, time scale, boundary rule and required overlap before looking at results. If a setting was chosen after seeing the scores, test it on unused cases.

[Chapter 1](blog-osef-video-evidence.html) follows the selection of a segment. [Chapter 2](blog-osef-02-benchmark-audit.html) explains how we counted validation cases. The [OSEF case brief](projects/osef-video-evidence.html) summarizes the development results.

## One more change to the scoring cutoff {#quick-unseen-self-check}

Suppose the reference is `[3, 5)` and two saved predictions cover `[2, 5)` and `[3, 4)`. Both match the recording and ordered actions. Their overlap scores are 2/3 and 1/2.

<div class="gz-callout is-verify">
<p>Both predictions pass at 0.5. At 0.6 only the first passes. Neither clip moved. Changing the pooling cutoff would require the candidate scores and a new decoding run. The two saved clips alone cannot tell us which windows that run would select.</p>
</div>
