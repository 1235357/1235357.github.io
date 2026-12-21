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

Where does a step in a video end? An annotator can mark the exact moment. A scoring program might move that boundary onto a grid. Would you choose the same decoder either way?

We tried both scoring rules on 333 three-action examples from the NIV development set across three seeds. We kept each decoder’s predictions fixed. Changing how we represented the annotated times reversed the ranking.

## Read Figure S3 across cutoffs and grids

When my co-authors and I rescored identical 3-action NIV predictions at a `0.5` Intersection over Union (IoU — overlap divided by union) threshold, Compatible-Mass (CM) pooling led single-best Maximum A Posteriori (MAP) decoding by **+2.40 percentage points (pp)** on snapped 16-bin references, yet trailed by **−3.10 pp** on unsnapped continuous endpoints ([§6.5](https://arxiv.org/html/2607.29401v3#S6.SS5)).

Start in the upper-left panel of Figure S3. Find 0.5 on the horizontal axis and compare the curves there. A point above zero means CM wins. Below zero, MAP wins. Moving left or right changes how much overlap the scorer requires. The decoder’s own threshold stays at 0.5.

<figure class="kunling-figure" id="osef-reference-sensitivity-fig-s3">
<div class="diagram-scroll-frame"><img src="figures/osef-paper-fig-s3-reference-sensitivity.png" alt="OSEF Figure S3: Paired CM minus MAP deltas across evaluation IoU cutoffs for three reference conventions." width="1700" height="1057" loading="eager" decoding="async"></div>
<figcaption><strong>Supplementary Figure S3 — Rescoring frozen outputs across conventions.</strong> In 3-action NIV at <code>0.5</code> (upper-left), the original 16-bin grid sits at <code>+2.40 pp</code> while unsnapped endpoints drop to <code>−3.10 pp</code>. OSEF v3 (<a href="https://arxiv.org/pdf/2607.29401v3#page=49">supplement</a> · <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>).</figcaption>
</figure>

With the 16-bin grid, CM scored **29.33%** and MAP scored **26.93%**. With exact endpoints, CM scored **16.32%** and MAP scored **19.42%**.

Now try the upper-right panel. For four-action examples, all three curves stay above zero. CM keeps its lead. To find out which examples changed, compare the individual outcomes. One gain and one loss cancel in the average.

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
