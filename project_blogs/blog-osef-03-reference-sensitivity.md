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

Freeze the exact same predictions, videos, and action labels—change only how ground-truth timestamps snap to intervals. At `IoU = 0.5` on 3-action NIV, Compatible-Mass decoding leads MAP by **+2.40 pp** on binned references and trails by **−3.10 pp** on unsnapped endpoints ([§6.5](https://arxiv.org/html/2607.29401v3#S6.SS5)).

Temporal grounding scores depend silently on reference discretization. Lock the time base before reading results, or a rounding rule can flip the winner.

## Read Figure S3 across cutoffs and grids

Horizontal steps change the **evaluation IoU cutoff** on frozen outputs; vertical jumps change the **reference projection** while decoding compatibility stays fixed at `0.5`.

<figure class="kunling-figure" id="osef-reference-sensitivity-fig-s3">
<div class="diagram-scroll-frame"><a href="figures/osef-paper-fig-s3-reference-sensitivity.png"><img src="figures/osef-paper-fig-s3-reference-sensitivity.png" alt="OSEF Figure S3: Paired CM minus MAP deltas across evaluation IoU cutoffs for three reference conventions." width="1700" height="1057" loading="eager" decoding="async"></a></div>
<figcaption><strong>Supplementary Figure S3.</strong> Fixed outputs rescored across conventions. In 3-action NIV at <code>0.5</code> (upper-left), original grid sits at <code>+2.40 pp</code> while unsnapped endpoints drop to <code>−3.10 pp</code>. OSEF v3 (<a href="https://arxiv.org/pdf/2607.29401v3#page=49">supplement</a> · <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>).</figcaption>
</figure>

At `0.5` (3 seeds × 333 cases), 16-bin scoring gives CM **29.33%** vs. MAP **26.93%**; unsnapped endpoints give **16.32%** vs. **19.42%**. On 4-action NIV (upper-right), all three conventions stay above zero—sensitivity is cohort-specific, and each paired zero can hide `+1`/`−1` flips.

## Recompute the reversal by hand

OSEF compares three projections of normalized endpoints `[s, e)` onto 16 bins where bin `m` spans `[m/16, (m+1)/16)` ([Appendix C.3](https://arxiv.org/pdf/2607.29401v3#page=48)):

<div class="math-formula"><code>IoU(P, R) = |P ∩ R| / |P ∪ R|  |  A: [floor(15s), ceil(15e)]  |  B: exact [s, e)  |  D: outward cover</code></div>

Take an illustrative reference `[4.5, 6.5)` (in cell units) with matching video and plan: MAP returns `[5, 6)` and CM returns `[6, 8)`:

| Convention | Reference | MAP `[5, 6)` IoU | CM `[6, 8)` IoU | Pass at 0.5 |
| --- | --- | ---: | ---: | --- |
| **A · Original grid** | `[4, 8)` | 1/4 | **1/2** | CM |
| **B · Unsnapped** | `[4.5, 6.5)` | **1/2** | 1/7 | MAP |
| **D · Outward cover** | `[4, 7)` | 1/3 | 1/4 | Neither |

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

## Applied in OSEF

Pre-register time base, projection rule, cutoff, and cohort before comparing decoders—use a grid primary metric only if the UI selects discrete bins, and report alternative grids as sensitivity checks. Pair with [Chapter 1](blog-osef-video-evidence.html), [Chapter 2](blog-osef-02-benchmark-audit.html), the [OSEF brief](projects/osef-video-evidence.html), and [preprint](https://arxiv.org/abs/2607.29401v3).

*Scope & attribution:* Reproduced from OSEF v3 §6.5 and Appendix C.3 by Zhentong Ye and co-authors; choosing a grid after inspecting Figure S3 is exploratory until validated on unused cases.

## Check yourself {#quick-unseen-self-check}

<div class="gz-callout is-verify">
<p class="gz-callout-title">Separate rescoring from tuning</p>
<p>Two frozen predictions matching video and plan return <code>[2, 5)</code> and <code>[3, 4)</code> against reference <code>[3, 5)</code>. A team scores at <code>0.5</code>, rescores at <code>0.6</code>, then proposes rerunning Model 2 with a new decoding cutoff on the same split. What changes, and what should they publish?</p>
</div>

<details>
<summary>Check yourself</summary>
<p>IoUs are <code>2/3</code> and <code>1/2</code>: both pass at <code>0.5</code>, only the first passes at <code>0.6</code> (frozen rescoring). Rerunning Model 2 alters predictions; publish the pre-registered <code>0.5</code> primary result, report <code>0.6</code> as sensitivity, label split-tuned cutoffs exploratory, and validate frozen configs on unused cases.</p>
</details>
