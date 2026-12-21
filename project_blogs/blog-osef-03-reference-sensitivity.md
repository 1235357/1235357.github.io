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

Two decoders predict the exact same three-step cooking clip from the exact same saved model outputs. You do not retrain a weight, swap a video, or relabel a single step—you only change whether the ground-truth start and end timestamps round onto a coarse timeline grid or stay exact. That single rounding rule flips which decoder finishes first.

Temporal grounding metrics depend quietly on how continuous timestamps are discretized. Lock the time base before reading results, or a rounding rule can reverse your conclusion.

## Read Figure S3 across cutoffs and grids

When my co-authors and I rescored identical 3-action NIV predictions at a `0.5` Intersection over Union (IoU — overlap divided by union) threshold, Compatible-Mass (CM) pooling led single-best Maximum A Posteriori (MAP) decoding by **+2.40 percentage points (pp)** on snapped 16-bin references, yet trailed by **−3.10 pp** on unsnapped continuous endpoints ([§6.5](https://arxiv.org/html/2607.29401v3#S6.SS5)).

Walk through Supplementary Figure S3 along both axes: moving horizontally tightens or loosens the **evaluation IoU cutoff** on frozen saved outputs, while jumping vertically between curves switches the **reference projection** while leaving the decoder's internal compatibility threshold fixed at `0.5`.

<figure class="kunling-figure" id="osef-reference-sensitivity-fig-s3">
<div class="diagram-scroll-frame"><img src="figures/osef-paper-fig-s3-reference-sensitivity.png" alt="OSEF Figure S3: Paired CM minus MAP deltas across evaluation IoU cutoffs for three reference conventions." width="1700" height="1057" loading="eager" decoding="async"></div>
<figcaption><strong>Supplementary Figure S3 — Rescoring frozen outputs across conventions.</strong> In 3-action NIV at <code>0.5</code> (upper-left), the original 16-bin grid sits at <code>+2.40 pp</code> while unsnapped endpoints drop to <code>−3.10 pp</code>. OSEF v3 (<a href="https://arxiv.org/pdf/2607.29401v3#page=49">supplement</a> · <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>).</figcaption>
</figure>

Across 3 seeds × 333 cases at `IoU = 0.5`, 16-bin scoring gives CM **29.33%** versus MAP **26.93%**; unsnapped endpoints flip that to **16.32%** versus **19.42%**. Look at the upper-right panel (4-action NIV) to see the other half of the lesson: all three reference conventions stay above zero there, showing that reference sensitivity is cohort-specific—and even a paired `0` delta can hide equal numbers of `+1` and `−1` case flips.

## Recompute the reversal by hand

In OSEF, we compare three projections of normalized endpoints `[s, e)` onto 16 discrete bins where bin `m` spans `[m/16, (m+1)/16)` ([Appendix C.3](https://arxiv.org/pdf/2607.29401v3#page=48)):

<div class="math-formula"><code>IoU(P, R) = |P ∩ R| / |P ∪ R|  |  A: [floor(15s), ceil(15e)]  |  B: exact [s, e)  |  D: outward cover</code></div>

Take a simple hand-worked reference `[4.5, 6.5)` (in bin units) where both decoders match the true video and plan, MAP predicts `[5, 6)`, and CM predicts `[6, 8)`:

| Convention | Reference | MAP `[5, 6)` IoU | CM `[6, 8)` IoU | Pass at 0.5 |
| --- | --- | ---: | ---: | --- |
| **A · Original grid** | `[4, 8)` | 1/4 | **1/2** | CM |
| **B · Unsnapped** | `[4.5, 6.5)` | **1/2** | 1/7 | MAP |
| **D · Outward cover** | `[4, 7)` | 1/3 | 1/4 | Neither |

Verify all three rows locally in five lines of Python:

```python
def iou(p: tuple[float, float], r: tuple[float, float]) -> float:
    inter = max(0.0, min(p[1], r[1]) - max(p[0], r[0]))
    return inter / ((p[1] - p[0]) + (r[1] - r[0]) - inter)
# Convention A [4,8): CM=0.5, MAP=0.25; Convention B [4.5,6.5): MAP=0.5, CM=0.143
```

Never confuse rescoring frozen predictions with tuning a decoder parameter on the same split:

<div class="compare-pair">
<div class="compare-card is-positive">
<p class="compare-badge">RESCORING FROZEN OUTPUTS (FIG. S3)</p>
<p class="compare-title">Only the ruler changes</p>
<p>Identical saved predictions are scored across grids and evaluation cutoffs to expose boundary sensitivity.</p>
</div>
<div class="compare-card is-negative">
<p class="compare-badge">TUNING DECODER CUTOFF (APP. C.3)</p>
<p class="compare-title">The predictions themselves change</p>
<p>Raising CM compatibility <code>0.5 → 0.9</code> across 2,304 NIV pairs drops <code>IoU@0.5</code> hits (604 → 481) while raising <code>IoU@0.9</code> hits (8 → 46).</p>
</div>
</div>

## What we pre-registered in OSEF {#applied-in-osef}

In [OSEF v3 (§6.5 & Appendix C.3)](https://arxiv.org/abs/2607.29401v3), my co-authors and I treat time base, projection rule, evaluation cutoff, and cohort as pre-registered decisions: use a discrete grid primary metric only when the downstream interface selects discrete bins, report alternative projections as sensitivity checks, and treat any grid chosen *after* inspecting Figure S3 as exploratory until verified on unused cases. Revisit [Chapter 1](blog-osef-video-evidence.html) for Compatible-Mass pooling, [Chapter 2](blog-osef-02-benchmark-audit.html) for the 11-source benchmark audit, or the [OSEF case brief](projects/osef-video-evidence.html).

## Where does frozen rescoring stop and decoder tuning begin? {#quick-unseen-self-check}

Two frozen predictions matching the true video and plan output `[2, 5)` and `[3, 4)` against ground-truth reference `[3, 5)`. A team scores both at `0.5`, rescores at `0.6`, and then proposes rerunning Model 2 with a new decoding compatibility cutoff on the same validation split. What changes at each step, and what should they publish?

<details>
<summary>Check yourself</summary>
<p>Their IoUs are <code>2/3</code> and <code>1/2</code>: both pass at <code>0.5</code>, while only the first passes at <code>0.6</code> (frozen rescoring). Rerunning Model 2 changes the predictions themselves; publish the pre-registered <code>0.5</code> primary result, report <code>0.6</code> as sensitivity, mark split-tuned decoder settings exploratory, and validate frozen configs on unused cases.</p>
</details>
