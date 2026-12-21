---
title: "OSEF: An Author's Guide to Finding the Video Behind a Plan"
category: "Multimodal & Vision"
domain: "video-procedure-planning"
status: "published"
created: "2026-07-15"
updated: "2026-12-11"
source_type: "research-paper-walkthrough"
metadata_version: "2.0"
tags:
  - OSEF
  - CVSPP
  - Video Evidence
  - Compatible-Mass Decoding
  - Multimodal Grounding
  - Benchmark Audit
---

<a id="osef-an-authors-guided-walkthrough-of-cross-video-scene-procedure-planning-arxiv260729401v3"></a>

# OSEF: An Author's Guide to Finding the Video Behind a Plan

Two saved predictions return bin `[7, 7]`. **Make Soap** passes; **Make Salmon** fails. A planner can guess plausible steps from text priors while pointing to the wrong recording.

Grounded procedure planning requires one recording and one time window to jointly support the ordered steps. Follow [Figure 4](#osef-paper-fig4), [Figure 1](#osef-paper-fig1), [Figure 3](#osef-paper-fig3), and [Figure S3](#osef-paper-fig-s3).

<a id="5-reading-a-real-success-and-a-real-failure-side-by-side"></a>

## Follow two saved predictions

<figure class="kunling-figure" id="osef-paper-fig4">
<div class="diagram-scroll-frame"><a href="figures/osef-paper-fig4-success-vs-failure.png"><img src="figures/osef-paper-fig4-success-vs-failure.png" alt="Figure 4: Make Soap selects POS video V1; Make Salmon picks V4 over POS V2." width="1900" height="2534" loading="eager" decoding="async"></a></div>
<figcaption><strong>Paper Figure 4.</strong> Orange bars: video score; blue bars: planner attention. Both output bin <code>[7, 7]</code>, yet only Make Soap matches <code>POS</code> and all three steps. <a href="https://arxiv.org/html/2607.29401v3#S6.F4">Paper Fig. 4</a></figcaption>
</figure>

| Saved run | Selected vs. POS | Bin & IoU | Steps & verdict |
| --- | --- | --- | --- |
| **Make Soap (1496)** | V1 = POS | `[7, 7]`, `1/2 = 0.5` | All 3 COIN steps match → **joint pass**. |
| **Make Salmon (742)** | V4 ≠ POS V2 (4th) | `[7, 7]` in wrong video | Early commit ignores planner attention to V2; step 2 mismatches ([§6.6](https://arxiv.org/html/2607.29401v3#S6.SS6)). |

<a id="1-what-cross-video-scene-procedure-planning-cvspp-actually-demands"></a>

## Grounding video, window, and steps

In **cross-video scene procedure planning (CVSPP)**, the model maps a start–goal query, candidate videos, and step count to one `(video, window, ordered plan)` triple.

<figure class="kunling-figure" id="osef-paper-fig1">
<div class="diagram-scroll-frame"><a href="figures/osef-paper-fig1-cvspp-task.png"><img src="figures/osef-paper-fig1-cvspp-task.png" alt="Figure 1b: V2 clips 2-3 satisfy laptop repair; V3 clips 2-3 are a same-task decoy." width="2126" height="1560" loading="eager" decoding="async"></a></div>
<figcaption><strong>Paper Figure 1.</strong> V2 clips 2–3 (green) ground the repair; V3 clips 2–3 (orange dashed) are a same-task decoy at a different stage. <a href="https://arxiv.org/html/2607.29401v3#S1.F1">Paper Fig. 1</a></figcaption>
</figure>

**Joint success** requires *one reference* to match the video, interval `IoU >= 0.5`, and full ordered plan. Mixing V2's window with V3's plan `(A, D, C)` scores zero ([§4](https://arxiv.org/html/2607.29401v3#S4)).

<a id="3-inside-osef-token-global-evidence-fusion-compatible-mass-decoding"></a>
<a id="step-by-step-walkthrough-of-panel-a"></a>
<a id="why-compatible-mass-cm-decoding-works-the-hand-calculable-example-in-panel-b"></a>

## Delay commitment with Compatible-Mass decoding

Instead of locking onto one video first, OSEF scores candidate intervals across all videos, feeds interval-conditioned global context to the planner, and scores joint hypotheses.

<figure class="kunling-figure" id="osef-paper-fig3">
<div class="diagram-scroll-frame"><a href="figures/osef-paper-fig3-architecture-cm.png"><img src="figures/osef-paper-fig3-architecture-cm.png" alt="Figure 3: Interval-to-planner fusion (a) and Compatible-Mass pooling 0.30+0.29 beating 0.31 (b)." width="2481" height="2142" loading="eager" decoding="async"></a></div>
<figcaption><strong>Paper Figure 3.</strong> Panel (a) fuses interval evidence with planning. Panel (b) pools two overlapping V1 rows (<code>0.30 + 0.29 = 0.59</code>) to beat isolated V2 (<code>0.31</code>). <a href="https://arxiv.org/html/2607.29401v3#S5.F3">Paper Fig. 3</a></figcaption>
</figure>

<div class="math-formula"><code>CM(v, I, p) = sum_{J in v : IoU(I, J) &gt;= 0.5} P(v, J) * P(p | v, J)</code></div>

**Worked example (Panel b).** MAP picks isolated V2 (`0.31`). **Compatible-Mass (CM)** sums same-video intervals with `IoU >= 0.5` sharing the exact plan: two V1 rows overlapping by `6/7` pool to `0.30 + 0.29 = 0.59` ([§5.3](https://arxiv.org/html/2607.29401v3#S5.SS3) · [Appendix B.3](https://arxiv.org/html/2607.29401v3#osef-cm-examples)).

Primary NIV pairs 4 videos × 16 clips into `4 × (16 × 17 / 2) = 544` intervals; the planner reads all 64 relative-positioned clips. CrossTask uses a locator + window planner; COIN fuses local and global features ([§5](https://arxiv.org/html/2607.29401v3#S5)).

<a id="2-auditing-11-video-sources-before-trusting-any-score"></a>

## Audit the benchmark before ranking

<figure class="kunling-figure" id="osef-paper-fig2">
<div class="diagram-scroll-frame"><a href="figures/osef-paper-fig2-benchmark-audit.png"><img src="figures/osef-paper-fig2-benchmark-audit.png" alt="Figure 2: Native query screening and census of 25,750 eligible videos across eleven sources." width="2400" height="1350" loading="eager" decoding="async"></a></div>
<figcaption><strong>Paper Figure 2.</strong> Screens native queries (a) and partitions 25,750 videos across 11 sources (b), separating native labels from degenerate conversions and GUIDE overlap. <a href="https://arxiv.org/html/2607.29401v3#S3.F2">Paper Fig. 2</a></figcaption>
</figure>

Native datasets (NIV, COIN, CrossTask) anchor ranking. Converted caption sources can collapse onto repetitive plans, and GUIDE was withheld after 72.3% of validation query–plan pairs repeated training ([Chapter 2](blog-osef-02-benchmark-audit.html) · [§3](https://arxiv.org/html/2607.29401v3#S3)).

<a id="4-what-the-numbers-actually-show-and-where-evaluation-can-trick-you"></a>
<a id="41-nine-adapted-planner-families-vs-shared-plan-osef-paper-table-3a"></a>
<a id="42-compatible-mass-decoding-gain-without-retraining-paper-table-3b-table-4a"></a>

## Scores that test grounding

On 3-action NIV controls (Table 4a), **query-only** reaches **71.87%** plan accuracy yet **8.01%** joint success; adding video lifts joint success to **26.93%** ([§6.4](https://arxiv.org/html/2607.29401v3#S6.SS4)). With the trained model fixed (Table 3b, 3-seed mean; Table 3a omits interval overlap), CM improves joint success without retraining ([Table 3](https://arxiv.org/html/2607.29401v3#S5.T3)):

| Development pair | Steps | Cases/seed | MAP joint | CM joint | Gain (pp) |
| --- | ---: | ---: | ---: | ---: | ---: |
| NIV · OSEF | 3 | 333 | 26.93% | 29.33% | +2.40 |
| NIV · OSEF | 4 | 288 | 18.29% | 21.06% | +2.78 |
| CrossTask · locator + window | 3 | 2,028 | 24.62% | 27.25% | +2.63 |
| COIN · OSEF | 3 | 4,685 | 24.77% | 31.57% | +6.79 |

<a id="43-temporal-reference-sensitivity-a-genuine-evaluation-warning"></a>

### When timestamps or endpoints flip a pass

<figure class="kunling-figure" id="osef-paper-fig-s3">
<div class="diagram-scroll-frame"><a href="figures/osef-paper-fig-s3-reference-sensitivity.png"><img src="figures/osef-paper-fig-s3-reference-sensitivity.png" alt="Figure S3: At IoU 0.5 on 3-action NIV, grid projection flips CM-MAP from +2.40 to -3.10 pp." width="1700" height="1057" loading="eager" decoding="async"></a></div>
<figcaption><strong>Supplementary Figure S3.</strong> Rescoring identical 3-action NIV outputs at <code>IoU = 0.5</code> flips CM minus MAP from <code>+2.40</code> (16-bin) to <code>−3.10 pp</code> (unsnapped). <a href="https://arxiv.org/pdf/2607.29401v3#page=49">Fig. S3</a></figcaption>
</figure>

On 16 bins, CM vs. MAP scores **29.33% vs. 26.93%**; on unsnapped endpoints, **16.32% vs. 19.42%** ([Chapter 3](blog-osef-03-reference-sensitivity.html)). Separately, an 8-of-16 middle window passes `IoU = 0.5` while missing both endpoints: only **1,712 of 3,588** historical joint hits cover both endpoints ([PDF p. 19](https://arxiv.org/pdf/2607.29401v3#page=19)).

<a id="6-external-real-video-diagnostics-retaining-negative-mixed-evidence-honestly"></a>
<a id="61-five-matched-visual-banks-on-103-original-niv-recordings-figure-5"></a>
<a id="62-real-frame-dara-natural-opposite-order-diagnostics-figure-6"></a>
<a id="63-eventkitchen-cooking-stress-test-local-semantic-recognition-vs-linked-retrieval"></a>

## What stronger visual features still miss

<figure class="kunling-figure" id="osef-paper-fig5">
<div class="diagram-scroll-frame"><a href="figures/osef-paper-fig5-niv-visual-banks.png"><img src="figures/osef-paper-fig5-niv-visual-banks.png" alt="Figure S4: Five frozen visual feature banks evaluated on 103 NIV recordings." width="1900" height="675" loading="eager" decoding="async"></a></div>
<figcaption><strong>Supplementary Figure S4.</strong> InternVideo-Next leads raw local probes, yet no frozen bank beats text-only log loss once a text prior is added. <a href="https://arxiv.org/pdf/2607.29401v3#page=51">Fig. S4</a></figcaption>
</figure>

<figure class="kunling-figure" id="osef-paper-fig6">
<div class="diagram-scroll-frame"><a href="figures/osef-paper-fig6-dara-natural-orders.png"><img src="figures/osef-paper-fig6-dara-natural-orders.png" alt="Figure A.19: DaRA warehouse pairs with identical outer actions and swapped middle steps." width="1900" height="1510" loading="eager" decoding="async"></a></div>
<figcaption><strong>Supplementary Figure A.19.</strong> Swapped middle steps under shared outer labels. Frames: <a href="https://doi.org/10.5281/zenodo.10468174">DaRA v1</a> (<a href="https://creativecommons.org/licenses/by-nc/4.0/">CC BY-NC 4.0</a>), document masks preserved. <a href="https://arxiv.org/pdf/2607.29401v3#page=31">Supplement</a></figcaption>
</figure>

| External diagnostic | Given window | End-to-end grounded retrieval |
| --- | --- | --- |
| **NIV (5 banks, 103 videos)** | InternVideo-Next: `368/897` actions, `244/691` plans | With prior: `544` vs `540` plans, worse log loss (`0.700` vs `0.669` nats) |
| **DaRA (opposite order)** | Visual order features: `25/31` pairs | `11/639` joint hits vs `46/639` (text prior + locator) |
| **EventKitchen (cooking)** | Frozen vision–text: `46/233` uncalibrated actions | `3/450` calibrated joint hits ([PDF p. 52](https://arxiv.org/pdf/2607.29401v3#page=52)) |

## Applied in OSEF

OSEF couples delayed-commitment fusion with CM decoding across NIV, CrossTask, and COIN. Inspect the [OSEF brief](projects/osef-video-evidence.html), test CM pooling in the [Systems Lab OSEF cell](browser-rag/systems-lab.html#sl-cell-osef), or read the [arXiv v3 preprint](https://arxiv.org/abs/2607.29401v3) and [PDF](https://arxiv.org/pdf/2607.29401v3).

*Scope & attribution:* First-author walkthrough by Zhentong Ye and co-authors reproducing OSEF v3 figures ([CC BY 4.0](https://creativecommons.org/licenses/by/4.0/); DaRA Fig. A.19 CC BY-NC 4.0); gains reflect three-seed development cohorts under documented grids.

<a id="7-unseen-diagnostic-self-check-transfer-test"></a>

## Check yourself {#quick-unseen-self-check}

<div class="gz-callout is-verify">
<p class="gz-callout-title">Test pooling and rescoring</p>
<p>Two overlapping V1 intervals (<code>IoU &gt; 0.5</code>) assign <code>(A, B, C)</code> masses <code>0.24</code> and <code>0.22</code>, plus <code>0.05</code> to <code>(A, D, C)</code>; V2 has isolated mass <code>0.38</code>. Which wins under MAP vs. CM? Separately, a match scores <code>0.52</code> binned but <code>2.0 / 4.1</code> unsnapped—does it pass at <code>0.5</code>?</p>
</div>

<details>
<summary>Check yourself</summary>
<p>MAP picks V2 (<code>0.38</code>). CM pools compatible same-plan V1 rows (<code>0.24 + 0.22 = 0.46 &gt; 0.38</code>) and excludes <code>0.05</code> (different plan). Unsnapped IoU is <code>2.0 / 4.1 ≈ 0.488 &lt; 0.5</code>, so the same prediction fails.</p>
</details>
