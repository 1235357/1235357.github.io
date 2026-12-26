---
title: "OSEF: An Author's Guide to Finding the Video Behind a Plan"
category: "Multimodal & Vision"
domain: "video-procedure-planning"
status: "published"
created: "2026-07-15"
updated: "2026-12-26"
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

A video assistant opens a soap-making demonstration at the right place. For a salmon recipe, it opens the wrong recording. In both saved examples the assistant chose bin 7, and the annotations named bins 7 and 8. Comparing those numbers alone would give each answer the same score.

The position tells us where to look inside a recording. It cannot tell us which recording to open or what happens there. [Figure 4](#osef-paper-fig4) shows these two answers from an earlier baseline. [Figure 3](#osef-paper-fig3) shows how OSEF compares candidate recordings and plans before it chooses a segment.

<a id="5-reading-a-real-success-and-a-real-failure-side-by-side"></a>

## Follow two saved predictions

In Figure 4, `POS` marks the recording named by the reference. The orange bars rank the videos. The model takes the highest saved score for each recording and applies a softmax across the four scores. The blue bars show how much attention the planner gave each video, summed over clips and averaged across six queries for the endpoints of the steps.

For soap, the orange score puts V1 first (0.379) and V2 last (0.179). The tallest blue bar belongs to V2 (0.289). For salmon, orange ranks V4 first (0.294) and the reference video V2 last (0.182). Blue again peaks at V2 (0.265).

<figure class="kunling-figure" id="osef-paper-fig4">
<div class="diagram-scroll-frame"><img src="figures/osef-paper-fig4-success-vs-failure.png" alt="In Figure 4 the baseline picks V1 for soap and V4 for salmon. The reference videos are V1 and V2. The blue bars peak at V2 in both examples." width="1900" height="2534" loading="eager" decoding="async"></div>
<figcaption><strong>Figure 4. What the baseline selected in two COIN examples.</strong> The highest orange bar identifies the selected recording. The blue bars describe attention. They do not show what caused the model to choose a label. <a href="https://arxiv.org/html/2607.29401v3#S6.F4">Paper Fig. 4</a></figcaption>
</figure>

| Saved example | Selected recording | Predicted and annotated bins | Ordered steps and verdict |
| --- | --- | --- | --- |
| **Make Soap (1496)** | V1 matches POS V1 | `[7, 7]` covers one of two bins in `[7, 8]`. | All three entries repeat COIN action 386. The model matches each one. **Joint pass.** |
| **Make Salmon (742)** | V4 misses POS V2 | `[7, 7]` covers the same fraction by index, in the wrong recording. | Steps 1 and 3 match. At step 2 the model predicts “add seasoning on the salmon” for “add seasoning.” **Joint failure.** [§6.6](https://arxiv.org/html/2607.29401v3#S6.SS6) |

If we followed the tallest blue bar, we would switch the soap example away from the correct video. The baseline planner could see all the clips in both examples. The bars alone cannot tell us how either plan would change if we selected another recording.

<a id="1-what-cross-video-scene-procedure-planning-cvspp-actually-demands"></a>

## Grounding video, window, and steps

My co-authors and I call this task **Cross-Video Scene Procedure Planning (CVSPP)**. The input describes a starting state and a goal, supplies a set of recordings and specifies the number of steps. The answer contains one recording, one time window for the entire plan and the ordered action labels.

In Figure 1, clips 2–3 in V2 show the requested stage of a laptop repair. Clips 2–3 in V3 show a different stage of the same task. To score a **joint success**, the recording and every action label must match one reference in order. The windows must also overlap by at least half their union. This fraction is the intersection over union (IoU). The salmon answer would still fail if we corrected its middle step but left the recording unchanged ([§4](https://arxiv.org/html/2607.29401v3#S4)).

<figure class="kunling-figure" id="osef-paper-fig1">
<div class="diagram-scroll-frame"><img src="figures/osef-paper-fig1-cvspp-task.png" alt="Figure 1b shows two laptop repairs. Clips 2–3 of V2 show the requested stage. The same positions in V3 show another stage." width="2126" height="1560" loading="eager" decoding="async"></div>
<figcaption><strong>Figure 1. Choosing the right stage of a repair.</strong> The green outline marks V2. The dashed orange outline marks the similar clips in V3. <a href="https://arxiv.org/html/2607.29401v3#S1.F1">Paper Fig. 1</a></figcaption>
</figure>

<a id="3-inside-osef-token-global-evidence-fusion-compatible-mass-decoding"></a>
<a id="step-by-step-walkthrough-of-panel-a"></a>
<a id="why-compatible-mass-cm-decoding-works-the-hand-calculable-example-in-panel-b"></a>

## Delay commitment with Compatible-Mass decoding

The NIV system in Figure 3(a) starts with four recordings. Dividing each into 16 bins gives 64 clips. Each video has `16 + 15 + … + 1 = 136` possible windows, for a total of 544. For each window, the planner can use all 64 clips and their positions relative to that window. The system can then compare complete answers across recordings.

Figure 3(b) shows what happens when two windows support the same plan. Maximum a posteriori (MAP) decoding takes the most probable single answer, here a window in V2 with probability 0.31. The two V1 windows overlap by 6/7. Each clears the 0.5 cutoff for pooling with the other. For their shared plan, **Compatible-Mass (CM)** decoding adds the two contributions, `0.30 + 0.29 = 0.59`. That is enough to favor V1 in the illustration. The full calculation uses the other probabilities to choose the exact endpoints ([§5.3](https://arxiv.org/html/2607.29401v3#S5.SS3), [Appendix B.3](https://arxiv.org/html/2607.29401v3#osef-cm-examples)).

<figure class="kunling-figure" id="osef-paper-fig3">
<div class="diagram-scroll-frame"><img src="figures/osef-paper-fig3-architecture-cm.png" alt="Figure 3 shows the NIV planner comparing 544 windows and an example in which two overlapping V1 windows contribute 0.59 to one plan, more than V2’s 0.31." width="2481" height="2142" loading="eager" decoding="async"></div>
<figcaption><strong>Figure 3. How overlapping segments can change the selected video.</strong> Panel (a) shows the clips the planner can use. Panel (b) compares two rules for choosing an answer from the same scores. <a href="https://arxiv.org/html/2607.29401v3#S5.F3">Paper Fig. 3</a></figcaption>
</figure>

<div class="math-formula"><code>CM(v, I, p) = sum_{J in v : IoU(I, J) &gt;= 0.5} P(v, J) * P(p | v, J)</code></div>

Fix a video `v`, a proposed window `I` and a complete plan `p`. For each window `J` in that video that overlaps `I` by at least half their union, multiply the probability of the window by the probability of `p` given that window. The plan contributes even if another plan ranks first in `J`. The small example below contains only the three displayed contributions. Each row gives a video, a time range with the end excluded, a plan and its joint probability.

```python
def cm_score(rows: list[tuple[str, tuple[int, int], tuple, float]], target_idx: int, min_iou: float = 0.5) -> float:
    v0, (s0, e0), p0, _ = rows[target_idx]
    iou = lambda a, b: max(0, min(a[1], b[1]) - max(a[0], b[0])) / (max(a[1], b[1]) - min(a[0], b[0]))
    return round(sum(m for v, box, p, m in rows if v == v0 and p == p0 and iou((s0, e0), box) >= min_iou), 4)
rows = [("V1", (1, 7), ("a", "b", "c"), 0.30),
        ("V1", (1, 8), ("a", "b", "c"), 0.29),
        ("V2", (1, 7), ("d", "e", "f"), 0.31)]
print(cm_score(rows, 0), cm_score(rows, 2))       # 0.59 0.31
print(cm_score(rows, 0, 0.9), cm_score(rows, 2, 0.9))  # 0.30 0.31
```

Only the cutoff changes in the second call. The V1 windows still overlap by 6/7, which falls below 0.9. V2 now wins among these candidates. The paper also applies the two rules to a locator and window planner on CrossTask and to a system combining local and global features on COIN ([§5](https://arxiv.org/html/2607.29401v3#S5)).

<a id="2-auditing-11-video-sources-before-trusting-any-score"></a>

## Audit the benchmark before ranking

Which recordings belong in the comparison? Figure 2 counts 25,750 eligible videos across eleven sources, including training data. We ranked models on selected validation examples from NIV, COIN and CrossTask. On GUIDE, 933 of 1,291 validation questions and plans appeared together in training. We kept GUIDE in the inventory and left it out of the rankings. [Chapter 2](blog-osef-02-benchmark-audit.html) follows those counts back to the splits in [§3](https://arxiv.org/html/2607.29401v3#S3).

<figure class="kunling-figure" id="osef-paper-fig2">
<div class="diagram-scroll-frame"><img src="figures/osef-paper-fig2-benchmark-audit.png" alt="Figure 2 separates question screening from an inventory of 25,750 videos and 192,493 three-action windows." width="2400" height="1350" loading="eager" decoding="async"></div>
<figcaption><strong>Figure 2. Which questions and recordings entered the study?</strong> Panel (a) checks for action names in questions. Panel (b) counts videos separately from the three-step windows they yield. <a href="https://arxiv.org/html/2607.29401v3#S3.F2">Paper Fig. 2</a></figcaption>
</figure>

<a id="4-what-the-numbers-actually-show-and-where-evaluation-can-trick-you"></a>
<a id="41-nine-adapted-planner-families-vs-shared-plan-osef-paper-table-3a"></a>
<a id="42-compatible-mass-decoding-gain-without-retraining-paper-table-3b-table-4a"></a>

## Scores that test grounding

Table 4(a) compares two models trained separately with matched starting weights and budgets. Both use MAP decoding. Neither receives the reference window as input. In the **query-only** condition, visual features are set to zero. The model keeps the question, the positions of candidate windows and learned biases. On 333 three-step NIV development cases, it averaged **71.87%** for the plan alone and **8.01%** for joint success over three runs. With visual features, the corresponding averages were **70.27%** and **26.93%**. Choosing by plan accuracy alone would have favored the model that found fewer complete answers ([§6.4](https://arxiv.org/html/2607.29401v3#S6.SS4)).

Table 3(b) starts with the trained scores from each run and changes only the decoder. The table below uses a 16-bin reference and requires IoU of at least 0.5. Each row gives the number of steps `T` and cases per run. Gains in percentage points (pp) use the counts across three runs before rounding. The earlier FULL-SR score in Table 3(a) checks the video and plan but leaves the time window out ([Table 3](https://arxiv.org/html/2607.29401v3#S5.T3)).

| Cohort | T | Cases | MAP joint success | CM joint success | Gain |
| --- | ---: | ---: | ---: | ---: | ---: |
| NIV (OSEF) | 3 | 333 | 26.93% | 29.33% | +2.40 pp |
| NIV (OSEF) | 4 | 288 | 18.29% | 21.06% | +2.78 pp |
| CrossTask (locator and window planner) | 3 | 2,028 | 24.62% | 27.25% | +2.63 pp |
| COIN (OSEF) | 3 | 4,685 | 24.77% | 31.57% | +6.79 pp |

<a id="43-temporal-reference-sensitivity-a-genuine-evaluation-warning"></a>

### When timestamps or endpoints flip a pass

In the three-step NIV row, CM leads by **2.40 points** on the grid. Scoring those same predictions against unrounded annotation boundaries puts CM at **16.32%** and MAP at **19.42%**. CM now trails by **3.10 points**. [Chapter 3](blog-osef-03-reference-sensitivity.html) follows one example through both rules.

Even a passing segment can omit the beginning and end. A window covering the middle eight of sixteen bins has IoU 0.5 against the entire sequence. In a separate check, we expanded historical one-bin predictions to eight bins and kept the video and plan fixed. Of the **3,588** joint matches after expansion, only **1,712** included both ends of the reference ([PDF p. 19](https://arxiv.org/pdf/2607.29401v3#page=19)).

<figure class="kunling-figure" id="osef-paper-fig-s3">
<div class="diagram-scroll-frame"><img src="figures/osef-paper-fig-s3-reference-sensitivity.png" alt="Figure S3 shows CM leading by 2.40 percentage points on the grid and trailing by 3.10 on unrounded three-step NIV annotations at an evaluation cutoff of 0.5." width="1700" height="1057" loading="eager" decoding="async"></div>
<figcaption><strong>Supplementary Figure S3. The same answers can change places.</strong> At 0.5 in the upper-left panel, the two scoring rules put the difference on opposite sides of zero. <a href="https://arxiv.org/pdf/2607.29401v3#page=49">Fig. S3</a></figcaption>
</figure>

<a id="6-external-real-video-diagnostics-retaining-negative-mixed-evidence-honestly"></a>
<a id="61-five-matched-visual-banks-on-103-original-niv-recordings-figure-5"></a>
<a id="62-real-frame-dara-natural-opposite-order-diagnostics-figure-6"></a>
<a id="63-eventkitchen-cooking-stress-test-local-semantic-recognition-vs-linked-retrieval"></a>

## What stronger visual features still miss

Suppose someone has already found the relevant segment. Can the model identify the steps inside it? Supplementary Figure S4 compares five sets of visual features on 103 NIV training recordings. With the boundaries of each step supplied, InternVideo-Next gave the best raw score, 368 of 897 actions. A second test supplied the window around each three-step plan.

On the **same 691 supplied windows**, adding InternVideo-Next to text raised the number of exact plans from 540 to 544. The average log loss rose from 0.669 to 0.700 nats. Log loss also takes account of how much probability the model assigned to each correct answer. Lower is better. The combined model got four more plans right yet did worse on this second measure. Both scores include 11 windows where the comparison used the same fallback to text. None of these tests required finding the window.

<figure class="kunling-figure" id="osef-paper-fig5">
<div class="diagram-scroll-frame"><img src="figures/osef-paper-fig5-niv-visual-banks.png" alt="Figure S4 compares five sets of visual features with known boundaries on 103 NIV training recordings. Adding InternVideo-Next to text yields four more correct plans and higher log loss." width="1900" height="675" loading="eager" decoding="async"></div>
<figcaption><strong>Supplementary Figure S4. Recognizing steps in a supplied clip.</strong> The action counts use 897 steps. The plan counts and log losses use 691 three-step windows. <a href="https://arxiv.org/pdf/2607.29401v3#page=51">Fig. S4</a></figcaption>
</figure>

In the first DaRA pair in Figure A.19, one worker adds packing material before removing an elastic band. The other reverses those steps. When the model had both windows and both possible orders, it paired them correctly in 25 of 31 cases. When it had to predict the full plans, it never got both plans in a pair right. A separate search used 639 queries. Its denominator counts individual queries, so the search score cannot measure a change from 25 of 31 pairs.

<figure class="kunling-figure" id="osef-paper-fig6">
<div class="diagram-scroll-frame"><img src="figures/osef-paper-fig6-dara-natural-orders.png" alt="In Figure A.19 the DaRA warehouse workers carry out the same first and last steps but perform the two middle steps in reverse order." width="1900" height="1510" loading="eager" decoding="async"></div>
<figcaption><strong>Supplementary Figure A.19. The middle steps change places.</strong> Frames from <a href="https://doi.org/10.5281/zenodo.10468174">DaRA v1</a> (<a href="https://creativecommons.org/licenses/by-nc/4.0/">CC BY-NC 4.0</a>) retain the masks over documents. <a href="https://arxiv.org/pdf/2607.29401v3#page=31">Supplement</a></figcaption>
</figure>

| Test | What the model received | Measured result |
| --- | --- | --- |
| **NIV · Single steps** | The annotated start and end of each step | InternVideo-Next recognized `368/897` actions. |
| **NIV · Three-step plans** | The correct window for each of 691 plans | Vision alone matched `244/691` plans. Text alone matched `540/691` with log loss of `0.669` nats. Together they matched `544/691` with loss of `0.700` nats. |
| **DaRA · Order** | Two clips and both candidate orders | The model assigned the orders correctly in `25/31` pairs. |
| **DaRA · Search** | Both planners used the same predicted locations. | Ordered visual features gave `11/639` joint matches. The text model with the same locator gave `46/639`. |
| **EventKitchen · Single steps** | Annotated action times | Image and text matching identified `46/233` actions whose labels were absent from local training. |
| **EventKitchen · Search** | The first and last action IDs, with the recording and window left to find | The calibrated model combined visual scores with plan frequencies and made `3/450` joint matches ([PDF p. 52](https://arxiv.org/pdf/2607.29401v3#page=52)). |

## What a joint match means for the viewer {#applied-in-osef}

For a viewer pressing play, the first distinction is who found the segment. A second is how much of the annotated procedure the segment covers. The results in [OSEF v3](https://arxiv.org/abs/2607.29401v3) ([PDF](https://arxiv.org/pdf/2607.29401v3)) measure agreement with the available annotations on development data. The figures use [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) except DaRA Figure A.19 (CC BY-NC 4.0).

The [Systems Lab OSEF cell](browser-rag/systems-lab.html#sl-cell-osef) illustrates pooling for a fixed plan. Its two windows overlap by 10/14, or 5/7. Figure 3 uses 6/7, so the examples separate at different cutoffs. The [OSEF case brief](projects/osef-video-evidence.html) summarizes the development comparison.

<a id="7-unseen-diagnostic-self-check-transfer-test"></a>

## When the winning clip still misses the cutoff {#quick-unseen-self-check}

In a second illustration, two V1 windows with IoU of 0.6 contribute 0.24 and 0.22 to one plan. A different sequence gets 0.05. A single V2 answer has 0.38. Assume the remaining 0.11 belongs to another recording. MAP picks V2. Pooling the two compatible V1 entries gives 0.46 and selects V1. The 0.05 belongs to the other sequence.

<div class="gz-callout is-verify">
<p>Suppose the selected clip has IoU 0.52 on the grid. Using the unrounded reference gives 2.0 seconds in common over 4.1 seconds in total. That fraction is about 0.488. The clip still wins the comparison among candidates, but it misses the evaluation cutoff of 0.5.</p>
</div>
