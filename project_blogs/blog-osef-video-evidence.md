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

Pull up two saved runs from our instructional-video planner. Both predict the exact same time bin `[7, 7]` for a three-step task. **Make Soap** passes completely; **Make Salmon** fails completely.

That failure is the whole reason we wrote OSEF. A planner can guess plausible step sequences from language habits alone while pointing to the wrong video clip. Grounded procedure planning demands that *one recording* and *one time window* jointly justify the ordered steps—and as you will see in [Figure 4](#osef-paper-fig4) and [Figure 3](#osef-paper-fig3), committing to a video too early discards the very signal the planner needed to recover.

<a id="5-reading-a-real-success-and-a-real-failure-side-by-side"></a>

## Follow two saved predictions

Start with the two saved examples in Figure 4. Each row compares two bars across candidate recordings: orange shows the video-retrieval score, and blue shows where the planner placed its visual attention. In **Make Soap**, both bars agree on the true positive video (`POS`, `V1`), the predicted bin `[7, 7]` overlaps the reference enough to clear an Intersection over Union (IoU — overlap divided by union) threshold of `0.5`, and all three action steps match. In **Make Salmon**, the locator commits early to `V4`, ignoring the planner's stronger blue attention mass on the true video `V2`, and step 2 goes wrong as a result.

<figure class="kunling-figure" id="osef-paper-fig4">
<div class="diagram-scroll-frame"><img src="figures/osef-paper-fig4-success-vs-failure.png" alt="Figure 4: Make Soap selects POS video V1; Make Salmon picks V4 over POS V2." width="1900" height="2534" loading="eager" decoding="async"></div>
<figcaption><strong>Paper Figure 4 — Success versus early-commit failure.</strong> Orange bars show video score; blue bars show planner attention. Both runs output bin <code>[7, 7]</code>, yet only Make Soap matches <code>POS</code> and all three steps. <a href="https://arxiv.org/html/2607.29401v3#S6.F4">Paper Fig. 4</a></figcaption>
</figure>

| Saved run | Selected vs. POS | Bin & IoU | Steps & verdict |
| --- | --- | --- | --- |
| **Make Soap (1496)** | V1 = POS | `[7, 7]`, `1/2 = 0.5` | All 3 COIN steps match → **joint pass**. |
| **Make Salmon (742)** | V4 ≠ POS V2 (4th) | `[7, 7]` in wrong video | Early commit ignores planner attention to V2; step 2 mismatches ([§6.6](https://arxiv.org/html/2607.29401v3#S6.SS6)). |

<a id="1-what-cross-video-scene-procedure-planning-cvspp-actually-demands"></a>

## Grounding video, window, and steps

We formalize this setting as **Cross-Video Scene Procedure Planning (CVSPP)**: given a start–goal query, a pool of candidate recordings, and a step count, the system must return one coupled `(video, window, ordered plan)` triple.

Figure 1 illustrates why a same-task decoy breaks decoupled scoring. Video `V2` clips 2–3 (green) satisfy the queried laptop-repair stage, while video `V3` clips 2–3 (orange dashed) show a similar repair at a different stage. Under **joint success**, a *single* ground-truth reference must match the selected video, clear `IoU >= 0.5` on the time window, and match the entire ordered plan. Borrowing `V2`'s window while predicting `V3`'s step order `(A, D, C)` scores zero ([§4](https://arxiv.org/html/2607.29401v3#S4)).

<figure class="kunling-figure" id="osef-paper-fig1">
<div class="diagram-scroll-frame"><img src="figures/osef-paper-fig1-cvspp-task.png" alt="Figure 1b: V2 clips 2-3 satisfy laptop repair; V3 clips 2-3 are a same-task decoy." width="2126" height="1560" loading="eager" decoding="async"></div>
<figcaption><strong>Paper Figure 1 — The CVSPP grounding contract.</strong> V2 clips 2–3 (green) ground the queried repair stage; V3 clips 2–3 (orange dashed) are a same-task decoy from a different stage. <a href="https://arxiv.org/html/2607.29401v3#S1.F1">Paper Fig. 1</a></figcaption>
</figure>

<a id="3-inside-osef-token-global-evidence-fusion-compatible-mass-decoding"></a>
<a id="step-by-step-walkthrough-of-panel-a"></a>
<a id="why-compatible-mass-cm-decoding-works-the-hand-calculable-example-in-panel-b"></a>

## Delay commitment with Compatible-Mass decoding

Why did early commitment fail on Make Salmon, and why does picking the single highest-scoring interval fail even after joint fusion? In standard Maximum A Posteriori (MAP) decoding, a single isolated peak beats a cluster of slightly shifted intervals that all agree on the exact same action plan.

Walk through both halves of Figure 3. Panel (a) shows our delayed-commitment fusion: instead of hard-selecting one video upfront, OSEF scores candidate intervals across all videos, feeds interval-conditioned global context into the planner, and keeps joint `(video, interval, plan)` hypotheses alive until decoding. Panel (b) shows **Compatible-Mass (CM)** decoding on a hand-calculable example: isolated `V2` has the highest single-row probability (`0.31`), so MAP picks `V2`. Yet two overlapping `V1` intervals (overlapping by `6/7 >= 0.5`) support the exact same plan with masses `0.30` and `0.29`—pooling them yields `0.59`, overturning the isolated decoy without retraining a single weight ([§5.3](https://arxiv.org/html/2607.29401v3#S5.SS3), [Appendix B.3](https://arxiv.org/html/2607.29401v3#osef-cm-examples)).

<figure class="kunling-figure" id="osef-paper-fig3">
<div class="diagram-scroll-frame"><img src="figures/osef-paper-fig3-architecture-cm.png" alt="Figure 3: Interval-to-planner fusion (a) and Compatible-Mass pooling 0.30+0.29 beating 0.31 (b)." width="2481" height="2142" loading="eager" decoding="async"></div>
<figcaption><strong>Paper Figure 3 — Delayed fusion and Compatible-Mass pooling.</strong> Panel (a) fuses interval evidence into planning. Panel (b) pools two overlapping V1 rows (<code>0.30 + 0.29 = 0.59</code>) to beat isolated V2 (<code>0.31</code>). <a href="https://arxiv.org/html/2607.29401v3#S5.F3">Paper Fig. 3</a></figcaption>
</figure>

<div class="math-formula"><code>CM(v, I, p) = sum_{J in v : IoU(I, J) &gt;= 0.5} P(v, J) * P(p | v, J)</code></div>

You can verify Panel (b) directly in six lines of Python:

```python
def cm_score(rows: list[tuple[str, tuple[int, int], tuple, float]], target_idx: int, min_iou: float = 0.5) -> float:
    v0, (s0, e0), p0, _ = rows[target_idx]
    iou = lambda a, b: max(0, min(a[1], b[1]) - max(a[0], b[0])) / (max(a[1], b[1]) - min(a[0], b[0]))
    return round(sum(m for v, box, p, m in rows if v == v0 and p == p0 and iou((s0, e0), box) >= min_iou), 4)
# Two V1 boxes [1,7] (0.30) and [1,8] (0.29) share IoU=6/7>=0.5 -> 0.59 > V2's 0.31
```

On primary NIV runs, each example pairs 4 candidate videos × 16 clips into `4 × (16 × 17 / 2) = 544` candidate intervals while the planner reads all 64 relative-positioned clips. CrossTask pairs a locator with a window planner, and COIN fuses local and global visual features ([§5](https://arxiv.org/html/2607.29401v3#S5)).

<a id="2-auditing-11-video-sources-before-trusting-any-score"></a>

## Audit the benchmark before ranking

Before trusting any leaderboard gain, we audited eleven instructional-video sources covering 25,750 eligible videos (Figure 2). Panel (a) screens native queries, while Panel (b) separates native procedure datasets—NIV, COIN, and CrossTask—from caption-converted sources whose labels collapse onto repetitive majority plans and from GUIDE, which we withheld from ranking after finding that `72.3%` of validation query–plan pairs repeated training. For the full cohort breakdown, see [Chapter 2](blog-osef-02-benchmark-audit.html) and [§3](https://arxiv.org/html/2607.29401v3#S3).

<figure class="kunling-figure" id="osef-paper-fig2">
<div class="diagram-scroll-frame"><img src="figures/osef-paper-fig2-benchmark-audit.png" alt="Figure 2: Native query screening and census of 25,750 eligible videos across eleven sources." width="2400" height="1350" loading="eager" decoding="async"></div>
<figcaption><strong>Paper Figure 2 — Eleven-source benchmark audit.</strong> Screens native queries (a) and partitions 25,750 videos across 11 sources (b), separating native labels from degenerate conversions and GUIDE overlap. <a href="https://arxiv.org/html/2607.29401v3#S3.F2">Paper Fig. 2</a></figcaption>
</figure>

<a id="4-what-the-numbers-actually-show-and-where-evaluation-can-trick-you"></a>
<a id="41-nine-adapted-planner-families-vs-shared-plan-osef-paper-table-3a"></a>
<a id="42-compatible-mass-decoding-gain-without-retraining-paper-table-3b-table-4a"></a>

## Scores that test grounding

On 3-action NIV controls (Table 4a), a **query-only** model that never sees video still hits **71.87%** plan accuracy—yet only **8.01%** joint success. Adding video evidence lifts joint success to **26.93%** ([§6.4](https://arxiv.org/html/2607.29401v3#S6.SS4)). Holding the trained model fixed across three random seeds (Table 3b; Table 3a omits interval overlap), swapping MAP for CM decoding raises joint success across every native cohort (`T` steps, `Cases` per seed) without retraining ([Table 3](https://arxiv.org/html/2607.29401v3#S5.T3)):

| Cohort | T | Cases | MAP | CM | Gain |
| --- | ---: | ---: | ---: | ---: | ---: |
| NIV (OSEF) | 3 | 333 | 26.93% | 29.33% | +2.40 pp |
| NIV (OSEF) | 4 | 288 | 18.29% | 21.06% | +2.78 pp |
| CrossTask (loc. + win.) | 3 | 2,028 | 24.62% | 27.25% | +2.63 pp |
| COIN (OSEF) | 3 | 4,685 | 24.77% | 31.57% | +6.79 pp |

<a id="43-temporal-reference-sensitivity-a-genuine-evaluation-warning"></a>

### When timestamps or endpoints flip a pass

We also caught an evaluation trap we refused to hide. In Supplementary Figure S3, rescoring the *exact same* frozen 3-action NIV outputs at `IoU = 0.5` moves CM minus MAP from **+2.40 pp** on the snapped 16-bin grid (**29.33% vs. 26.93%**) down to **−3.10 pp** on unsnapped continuous endpoints (**16.32% vs. 19.42%**)—explored step by step in [Chapter 3](blog-osef-03-reference-sensitivity.html). Separately, a middle 8-of-16 bin window can clear `IoU = 0.5` while missing both start and end boundaries: only **1,712 of 3,588** historical joint hits cover both endpoints ([PDF p. 19](https://arxiv.org/pdf/2607.29401v3#page=19)).

<figure class="kunling-figure" id="osef-paper-fig-s3">
<div class="diagram-scroll-frame"><img src="figures/osef-paper-fig-s3-reference-sensitivity.png" alt="Figure S3: At IoU 0.5 on 3-action NIV, grid projection flips CM-MAP from +2.40 to -3.10 pp." width="1700" height="1057" loading="eager" decoding="async"></div>
<figcaption><strong>Supplementary Figure S3 — Temporal reference sensitivity.</strong> Rescoring identical 3-action NIV outputs at <code>IoU = 0.5</code> flips CM minus MAP from <code>+2.40 pp</code> (16-bin grid) to <code>−3.10 pp</code> (unsnapped endpoints). <a href="https://arxiv.org/pdf/2607.29401v3#page=49">Fig. S3</a></figcaption>
</figure>

<a id="6-external-real-video-diagnostics-retaining-negative-mixed-evidence-honestly"></a>
<a id="61-five-matched-visual-banks-on-103-original-niv-recordings-figure-5"></a>
<a id="62-real-frame-dara-natural-opposite-order-diagnostics-figure-6"></a>
<a id="63-eventkitchen-cooking-stress-test-local-semantic-recognition-vs-linked-retrieval"></a>

## What stronger visual features still miss

Swapping in stronger frozen video encoders helps local recognition far more than end-to-end grounded retrieval. Look at Supplementary Figure S4 first: across five matched visual feature banks on 103 original NIV recordings, InternVideo-Next leads raw local probes (`368/897` actions, `244/691` plans), yet once a text prior is added, no frozen visual bank beats text-only log loss (`0.700` vs `0.669` nats).

<figure class="kunling-figure" id="osef-paper-fig5">
<div class="diagram-scroll-frame"><img src="figures/osef-paper-fig5-niv-visual-banks.png" alt="Figure S4: Five frozen visual feature banks evaluated on 103 NIV recordings." width="1900" height="675" loading="eager" decoding="async"></div>
<figcaption><strong>Supplementary Figure S4 — Five visual feature banks on 103 NIV videos.</strong> InternVideo-Next leads raw local probes, yet no frozen bank beats text-only log loss once a text prior is added. <a href="https://arxiv.org/pdf/2607.29401v3#page=51">Fig. S4</a></figcaption>
</figure>

Figure A.19 pushes that gap harder on DaRA warehouse footage where pairs share identical outer actions and swap middle steps: local visual features separate `25/31` opposite-order pairs when given the true window, yet full end-to-end grounded retrieval lands only `11/639` joint hits versus `46/639` for a text prior plus locator—and EventKitchen cooking stress tests show the same collapse (`46/233` uncalibrated local actions vs `3/450` calibrated joint hits).

<figure class="kunling-figure" id="osef-paper-fig6">
<div class="diagram-scroll-frame"><img src="figures/osef-paper-fig6-dara-natural-orders.png" alt="Figure A.19: DaRA warehouse pairs with identical outer actions and swapped middle steps." width="1900" height="1510" loading="eager" decoding="async"></div>
<figcaption><strong>Supplementary Figure A.19 — DaRA opposite-order pairs.</strong> Shared outer labels with swapped middle steps. Frames from <a href="https://doi.org/10.5281/zenodo.10468174">DaRA v1</a> (<a href="https://creativecommons.org/licenses/by-nc/4.0/">CC BY-NC 4.0</a>), document masks preserved. <a href="https://arxiv.org/pdf/2607.29401v3#page=31">Supplement</a></figcaption>
</figure>

| External diagnostic | Given window | End-to-end grounded retrieval |
| --- | --- | --- |
| **NIV (5 banks, 103 videos)** | InternVideo-Next: `368/897` actions, `244/691` plans | With prior: `544` vs `540` plans, worse log loss (`0.700` vs `0.669` nats) |
| **DaRA (opposite order)** | Visual order features: `25/31` pairs | `11/639` joint hits vs `46/639` (text prior + locator) |
| **EventKitchen (cooking)** | Frozen vision–text: `46/233` uncalibrated actions | `3/450` calibrated joint hits ([PDF p. 52](https://arxiv.org/pdf/2607.29401v3#page=52)) |

## How OSEF ties fusion, pooling, and negative checks together {#applied-in-osef}

In [OSEF v3](https://arxiv.org/abs/2607.29401v3) ([PDF](https://arxiv.org/pdf/2607.29401v3)), my co-authors and I pair delayed-commitment interval fusion with Compatible-Mass decoding across NIV, CrossTask, and COIN, keeping our benchmark audits, grid-sensitivity reversals, and mixed external-video findings visible alongside the gains (three-seed development cohorts under documented grids; figures reproduced under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), DaRA Fig. A.19 under CC BY-NC 4.0). You can experiment with Compatible-Mass pooling interactively in the [Systems Lab OSEF cell](browser-rag/systems-lab.html#sl-cell-osef) or read the [OSEF case brief](projects/osef-video-evidence.html).

<a id="7-unseen-diagnostic-self-check-transfer-test"></a>

## Try Compatible-Mass pooling and timestamp rescoring by hand {#quick-unseen-self-check}

Two overlapping `V1` intervals (`IoU > 0.5`) assign plan `(A, B, C)` probability masses `0.24` and `0.22`, plus `0.05` to `(A, D, C)`; candidate `V2` has one isolated mass of `0.38`. Which candidate wins under MAP versus Compatible-Mass decoding? Separately, a prediction scores `0.52` on binned grids yet `2.0 / 4.1` on unsnapped timestamps—does it still pass at `0.5`?

<details>
<summary>Check yourself</summary>
<p>MAP picks V2 (<code>0.38</code>). Compatible-Mass pools the compatible same-plan V1 rows (<code>0.24 + 0.22 = 0.46 &gt; 0.38</code>) while excluding <code>0.05</code> because its plan differs. On unsnapped timestamps, IoU drops to <code>2.0 / 4.1 ≈ 0.488 &lt; 0.5</code>, so the exact same prediction fails.</p>
</details>
