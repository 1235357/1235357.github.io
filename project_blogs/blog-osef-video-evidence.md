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

Four repair videos show someone working on a laptop. Which one shows a disk being removed, where does that happen, and what actions connect those states? A model can guess the right steps and still point to footage of a different repair. Our paper studies how to make the steps and the evidence agree.

Start with the marked clips in Figure 1, then compare the saved soap and salmon predictions. Figure 3 explains how the model makes its final choice. The tables and supplementary figures show where that choice helps and where it still fails.

This guide follows the public preprint by Zhentong Ye and co-authors. It uses the paper's original figures and distinguishes diagrams that explain the method from results measured on recordings. [Read arXiv v3](https://arxiv.org/abs/2607.29401v3) · [Open the full paper and supplement](https://arxiv.org/pdf/2607.29401v3)

<a id="1-what-cross-video-scene-procedure-planning-cvspp-actually-demands"></a>

## Find the recording, the time window, and the steps

In Figure 1(b), start at the box on the left. It describes a laptop with the disk inside and the desired state with the disk removed. The diagram marks clips 2–3 of video V2 as the supporting window. Clips 2–3 in V3 have the same clip numbers and depict the same kind of repair, so the task name alone cannot tell you which row to choose.

<figure class="kunling-figure" id="osef-paper-fig1">
<div class="diagram-scroll-frame"><a href="figures/osef-paper-fig1-cvspp-task.png"><img src="figures/osef-paper-fig1-cvspp-task.png" alt="Figure 1, panel b. The laptop query points to clips 2 and 3 of V2. The corresponding clips of V3 are marked as a same-task decoy." width="2126" height="1560" loading="eager" decoding="async"></a></div>
<figcaption><strong>Paper Figure 1.</strong> The top row separates three earlier task formulations. The bottom row shows why a relevant recording and a plausible plan must agree. The candidate tiles illustrate the task. <a href="https://arxiv.org/html/2607.29401v3#S1.F1">Figure 1 in the paper</a></figcaption>
</figure>

With the start and end frames already provided, a model can focus on predicting the steps. A moment-retrieval system instead locates a described event. In **cross-video scene procedure planning** (CVSPP), the model gets a text description of the start and goal, candidate videos, and a requested number of actions. It must return all three outputs together: the video, the time window, and the ordered action labels.

We count a **joint success** only when one annotated reference supports all three. For the interval we use intersection over union (IoU), which divides the shared duration by the duration covered by either interval. At a threshold of 0.5, an overlap of one bin out of two passes if the bins come from the same recording and the entire ordered label sequence matches that reference. Mixing the video from one reference with the plan from another earns no joint credit. [Task formulation and joint evaluation](https://arxiv.org/html/2607.29401v3#S4)

> Does the plan have evidence? Ask whether one annotated example supports the recording, the time window, and every ordered action.

<a id="5-reading-a-real-success-and-a-real-failure-side-by-side"></a>

## Follow two saved predictions

Figure 4 shows two COIN cases in which the evidence branch chooses one video and interval. Read the orange video scores first, then look at the reference bins and the action labels on the right.

<figure class="kunling-figure" id="osef-paper-fig4">
<div class="diagram-scroll-frame"><a href="figures/osef-paper-fig4-success-vs-failure.png"><img src="figures/osef-paper-fig4-success-vs-failure.png" alt="Figure 4. Make Soap selects the reference video V1 and matches all three action labels. Make Salmon selects V4 instead of reference video V2 and differs on the second action." width="1900" height="2534" loading="lazy" decoding="async"></a></div>
<figcaption><strong>Paper Figure 4.</strong> Both runs return the same bin indices, [7, 7], but only the soap result matches the reference video and plan. The tiles stand for archived recordings. Orange bars show normalized video scores. Blue bars show average attention from the planner's endpoint queries. <a href="https://arxiv.org/html/2607.29401v3#S6.F4">Figure 4 in the paper</a></figcaption>
</figure>

**Make Soap, sample 1496.** The selected video is V1, the reference video. The prediction covers one of the two inclusive reference bins, so its IoU is 1 ÷ 2 = 0.5. The three predicted labels match three consecutive COIN annotation records that share an action label. This is agreement with the released annotations.

**Make Salmon, sample 742.** V4 wins the evidence score while the reference video V2 ranks fourth. The planner's attention is highest on V2, but it cannot change which video the evidence branch returned in this hard-selection run. The second action label also differs. Matching bin numbers across two different videos supplies no temporal evidence for joint success. [Case analysis and attention definitions](https://arxiv.org/html/2607.29401v3#S6.SS6)

<a id="3-inside-osef-token-global-evidence-fusion-compatible-mass-decoding"></a>
<a id="step-by-step-walkthrough-of-panel-a"></a>
<a id="why-compatible-mass-cm-decoding-works-the-hand-calculable-example-in-panel-b"></a>

## Keep the evidence until it is time to choose

The failure above motivates delaying the final choice. In Figure 3(a), the evidence branch scores where an interval could begin and end. In the example configuration, each of four videos has 16 bins. Each video has 16 × 17 ÷ 2 = 136 possible inclusive intervals, so there are 544 candidate intervals in all. The interval-conditioned planner can read the candidate clip features while estimating an ordered plan for each interval. The model combines an interval's probability and the probabilities of the actions in its complete plan.

<figure class="kunling-figure" id="osef-paper-fig3">
<div class="diagram-scroll-frame"><a href="figures/osef-paper-fig3-architecture-cm.png"><img src="figures/osef-paper-fig3-architecture-cm.png" alt="Figure 3. Panel a goes from query and video features to interval scores and complete action plans. Panel b illustrates two overlapping intervals in V1 that share a plan and one higher-scoring individual hypothesis in V2." width="2481" height="2142" loading="lazy" decoding="async"></a></div>
<figcaption><strong>Paper Figure 3.</strong> Follow the scored intervals to the planner in panel (a). Then read the three rounded masses in panel (b). Pooling only the two eligible V1 rows beats the isolated V2 row. <a href="https://arxiv.org/html/2607.29401v3#S5.F3">Figure 3 in the paper</a></figcaption>
</figure>

In the illustrative panel (b), **maximum a posteriori decoding** (MAP) chooses the single most probable video–interval–plan hypothesis. That is V2 with a mass of 0.31. **Compatible-mass decoding** considers how much probability supports a proposed output. The two displayed V1 intervals have IoU 6/7, meet the same-video rule, and agree on the entire plan, so each shown V1 interval can pool around 0.30 + 0.29 ≈ 0.59. The figure states the corresponding lower bound as greater than 0.588. A different video or a one-label change would prevent pooling, regardless of time overlap.

This changes the final decoding rule. The matched comparisons below reuse the corresponding trained model for MAP and compatible mass. The implementation searches a pool of candidate complete plans, so the example illustrates the rule without claiming an exhaustive search over every possible action sequence. [Method and decoding](https://arxiv.org/html/2607.29401v3#S5.SS3)

<a id="2-auditing-11-video-sources-before-trusting-any-score"></a>

## Check what the benchmark can measure

A video source can have many clips but provide little evidence that a system distinguishes between different action sequences. Figure 2 shows how the paper checks this before comparing models.

<figure class="kunling-figure" id="osef-paper-fig2">
<div class="diagram-scroll-frame"><a href="figures/osef-paper-fig2-benchmark-audit.png"><img src="figures/osef-paper-fig2-benchmark-audit.png" alt="Figure 2 shows the native-query check and a census dividing 25,750 eligible videos among native procedure labels, usable converted labels, degenerate converted labels, and GUIDE cases withheld from ranking." width="2400" height="1350" loading="lazy" decoding="async"></a></div>
<figcaption><strong>Paper Figure 2.</strong> Panel (a) shows a wording check for native queries. Panel (b) accounts for all 25,750 eligible videos across the eleven sources, including categories that were unsuitable for model ranking. <a href="https://arxiv.org/html/2607.29401v3#S3.F2">Figure 2 in the paper</a></figcaption>
</figure>

Native procedural labels from COIN, CrossTask, and NIV form the foundation of the ranking comparisons. Converted sources illustrate different failure modes. For example, converting broad captions into discrete labels can leave many clips sharing the same plan. GUIDE was withheld from ranking after the audit found that 72.3% of validation pairs already appeared in training. The census includes those videos so readers can see how much material each decision affected. [Benchmark construction and source inventory](https://arxiv.org/html/2607.29401v3#S3)

<a id="4-what-the-numbers-actually-show-and-where-evaluation-can-trick-you"></a>
<a id="41-nine-adapted-planner-families-vs-shared-plan-osef-paper-table-3a"></a>
<a id="42-compatible-mass-decoding-gain-without-retraining-paper-table-3b-table-4a"></a>

## Read the scores that test the claim

The **complete-plan score** checks the action sequence. **Joint success** also requires supporting video and time. Table 4(a) exposes the difference with matched NIV three-action input controls. The query-only fit scored 71.87% on complete plans and 8.01% on joint success. The fit with query and video scored 70.27% on complete plans and 26.93% on joint success. A text query can carry enough information to predict many action labels, while evidence selection remains unresolved. [Input and oracle controls](https://arxiv.org/html/2607.29401v3#S6.SS4)

Table 3(b) asks a narrower question. With the trained system fixed within each development-data pair, what changes when the decoder pools support across compatible intervals? The joint-success column is the mean over three matched seeds. The paper reports the paired changes from unrounded values.

| Development comparison | Actions | Cases per seed | MAP joint success | Compatible-mass joint success | Change in percentage points |
| --- | ---: | ---: | ---: | ---: | ---: |
| NIV · OSEF | 3 | 333 | 26.93% | 29.33% | +2.40 |
| NIV · OSEF | 4 | 288 | 18.29% | 21.06% | +2.78 |
| CrossTask · locator and window planner | 3 | 2,028 | 24.62% | 27.25% | +2.63 |
| COIN · OSEF | 3 | 4,685 | 24.77% | 31.57% | +6.79 |

If you compare planner families in Table 3(a), read its video–plan column as a different measure. That comparison omits interval overlap and uses a broader inventory with source-specific candidate pools. [Table 3 in the paper](https://arxiv.org/html/2607.29401v3#S5.T3)

<a id="43-temporal-reference-sensitivity-a-genuine-evaluation-warning"></a>

### The timestamps can reverse the result

Keep the NIV three-action predictions and reference examples fixed. With references projected onto 16 bins, compatible mass gains 2.40 points over MAP. Evaluate against the original annotation endpoints and the same predictions score 19.42% with MAP and 16.32% with compatible mass, so compatible mass trails MAP by 3.10 points. Near the overlap threshold, changing the reference representation can change which predictions pass. For a new dataset, record the time base along with the model, decoder, and threshold. [Temporal-reference analysis](https://arxiv.org/html/2607.29401v3#S6.SS5)

<a id="6-external-real-video-diagnostics-retaining-negative-mixed-evidence-honestly"></a>
<a id="61-five-matched-visual-banks-on-103-original-niv-recordings-figure-5"></a>

## See what stronger video features still miss

The supplementary studies ask what extra visual information buys under different levels of help. None changes the four matched development comparisons above.

<figure class="kunling-figure" id="osef-paper-fig5">
<div class="diagram-scroll-frame"><a href="figures/osef-paper-fig5-niv-visual-banks.png"><img src="figures/osef-paper-fig5-niv-visual-banks.png" alt="Supplementary Figure S4 compares five frozen visual feature banks on the same NIV recordings, with separate bars for annotator-supplied action windows and complete plans." width="1900" height="675" loading="lazy" decoding="async"></a></div>
<figcaption><strong>Paper supplementary Figure S4.</strong> InternVideo-Next led the raw local action and supplied-window plan counts among the five frozen banks. With a text prior added, no bank improved the text-only plan log loss. <a href="https://arxiv.org/pdf/2607.29401v3#page=51">Figure S4 in the supplement</a></figcaption>
</figure>

On 103 historical NIV training recordings, the local probes receive the annotated step boundaries or the outer window. InternVideo-Next recognizes 368 of 897 annotated action occurrences and predicts 244 of 691 full plans without the text prior. With the prior it predicts 544 plans exactly, compared with 540 for text alone, but its mean log loss is higher (0.700 versus 0.669 nats). The probe tests representations with supplied locations, leaving retrieval as a separate question.

<a id="62-real-frame-dara-natural-opposite-order-diagnostics-figure-6"></a>

<figure class="kunling-figure" id="osef-paper-fig6">
<div class="diagram-scroll-frame"><a href="figures/osef-paper-fig6-dara-natural-orders.png"><img src="figures/osef-paper-fig6-dara-natural-orders.png" alt="Two pairs of DaRA warehouse recordings. Within each pair the first and last action labels are shared, while adding filling material and removing an elastic band occur in opposite orders." width="1900" height="1510" loading="lazy" decoding="async"></a></div>
<figcaption><strong>Paper supplementary Figure A.19.</strong> The middle two actions swap order even though the outer action labels match. These are credited DaRA v1 frames with document regions masked, reproduced from the public supplement under the dataset's CC BY-NC 4.0 attribution. <a href="https://arxiv.org/pdf/2607.29401v3#page=31">DaRA examples in the supplement</a></figcaption>
</figure>

In a separate warehouse corpus, order-aware features identified the observed assignment for 25 of 31 opposite-order pairs when given the correct recordings and outer windows. The pairs reuse recordings and are development diagnostics. Once the system has to find its own recording and interval, the ordered visual variant achieves 11 of 639 joint successes, compared with 46 of 639 for the text prior plus a visual locator. Selecting between two supplied orders is easier to test and yields a different result from finding the entire linked answer.

<a id="63-eventkitchen-cooking-stress-test-local-semantic-recognition-vs-linked-retrieval"></a>

In a separate cooking stress test, image–text alignment recognizes 46 of 233 locally unseen action instances on the native time grid. With the recording, interval, and intermediate plan all unknown, the calibrated system scores 3 joint successes in 450 proxy retrieval queries. Together these examples show which inputs a local probe supplies and which work a retrieval system still has to do. [Supplementary diagnostics](https://arxiv.org/pdf/2607.29401v3#page=51)

<a id="7-unseen-diagnostic-self-check-transfer-test"></a>

## Try a new case

In a new example, two intervals from the same recording overlap above 0.5. The first gives the plan (A, B, C) mass 0.24. The second gives (A, B, C) mass 0.22 and (A, D, C) mass 0.05. A different recording gives its best plan mass 0.38, with no other compatible support. Which plan wins under MAP? Which wins under compatible mass? Should the 0.05 be pooled?

<details>
<summary>Check yourself and reveal the reasoning</summary>
<p>MAP picks the 0.38 hypothesis. Compatible mass can sum 0.24 and 0.22 because the intervals meet the overlap rule and agree on the video and every label. The pooled 0.46 beats 0.38. The 0.05 supports a different plan and stays separate.</p>
<p>If the two 0.24 and 0.22 hypotheses were in different recordings, neither would receive credit for the other's mass. A system reporting a high plan-only score would still need a joint-success check on the recording, interval, and ordered actions.</p>
</details>
