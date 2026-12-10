# OSEF (arXiv:2607.29401v3): Evidence-to-Plan Conditioning, Compatible-Mass Decoding, and Single-Reference Sensitivity

> **Scope guardrail:** Zhentong Ye is first author of arXiv:2607.29401v3. Reported gains (+2.40 to +6.79 percentage points) and the NIV single-reference diagnostic (+2.40 pp vs. -3.10 pp) describe matched development-data comparisons under the stated protocol.

Procedural planning benchmarks ask systems to bridge from a starting state description and a goal state description across candidate instructional videos. **OSEF (One-Step Evidence Fusion)** predicts an ordered action sequence jointly with its supporting video and time interval—and then investigates how pooling probability mass across overlapping intervals compares with single-reference evaluation boundaries.

<figure class="kunling-figure" id="osef-evidence-fusion-figure">
<div class="diagram-scroll-frame"><img src="figures/osef-evidence-fusion.svg" alt="OSEF arXiv v3 pipeline contrasting baseline single-clip decoding with evidence-to-plan conditioning across a candidate interval lattice, compatible-mass probability pooling, and the 11-source 14-setting single-reference evaluation diagnostic" loading="lazy"></div>
<figcaption><strong>Figure 1 — OSEF Evidence-to-Plan Adapter, Compatible-Mass Decoding &amp; NIV Reference Sensitivity.</strong> Jointly predicting ordered action plans and supporting intervals across NIV, CrossTask, and COIN. <a href="figures/osef-evidence-fusion.svg">Open full-size SVG →</a> · <a href="figures/osef-evidence-fusion.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

## System Functional Decomposition

| Node | Subsystem Component | Formulation / Boundary | I/O Contract | Failure Mode Addressed |
| :--- | :--- | :--- | :--- | :--- |
| **1** | **Start & Goal Query** | Start state + goal state + candidate video pool | Encodes transition constraints jointly with candidate visual spans | Language-only priors hallucinating ungrounded step orders |
| **2** | **Candidate Interval Lattice** | Multi-video temporal segment proposals | Preserves multiple overlapping intervals per video (`IoU` measurable) | Dropping true plan spans due to brittle single-clip hard cuts |
| **3** | **Evidence-to-Plan Adapter** | Per-interval conditional plan decoding | Predicts complete ordered action sequence conditioned on span `h` | Collapsing contradictory intervals from the same video prematurely |
| **4** | **Compatible-Mass Decoding** | `sum_{h' in compat(plan)} P(plan, h' \| q)` | Pools probability across overlapping same-video spans predicting same plan | Boundary jitter fragmenting confidence across nearly identical spans |
| **5** | **11-Source Benchmark Matrix** | 14 settings · 9 planner families · NIV/CrossTask/COIN | Evaluates mean joint success across matched dev comparisons | Unmatched hyper-tuning hiding baseline variance |
| **6** | **Single-Reference NIV Check** | Fixed predictions vs. 16-bin &amp; original endpoints | `+2.40 pp` (16-bin) vs. `-3.10 pp` (original annotation endpoints) | Overclaiming robustness when temporal endpoint annotations shift |

## Why Collapsing Candidate Clips Early Loses Evidence

1. **Same video, different local spans:** A single long instructional clip often contains repeated sub-procedures or slightly offset demonstrations; scoring one coarse clip summary mixes incompatible evidence.
2. **Fragmented probability across near-duplicate proposals:** When three overlapping proposals in the same video independently support the exact same complete plan, winner-take-all span selection lets a split vote lose to a spurious alternate plan.
3. **Single-reference joint success sensitivity:** Requiring `(pred_video == ref_video) and (pred_plan == ref_plan) and (IoU >= tau)` against a single annotated reference punishes valid alternative proposals whose boundaries differ slightly from exact annotation cuts.

<div class="compare-pair">
<div class="compare-card is-positive">
<p class="compare-badge">《学习观》正例 · EXPLICIT COMPATIBILITY &amp; NEGATIVES REPORTED</p>
<p class="compare-title">Compatible-mass pooling + honest NIV endpoint diagnostic</p>
<p>Pooling overlapping intervals that endorse the identical complete action plan lifts mean joint success by <code>+2.40 to +6.79 pp</code> without retraining, while reporting the fixed-prediction shift to <code>-3.10 pp</code> on original NIV endpoints keeps benchmark limits visible.</p>
</div>
<div class="compare-card is-negative">
<p class="compare-badge">《学习观》反例 · CHERRY-PICKED BOUNDARY BINS</p>
<p class="compare-title">Pooling mismatched spans or omitting endpoint variance</p>
<p>Pooling probabilities across non-overlapping clips or different action sequences merges contradictory evidence, and hiding annotation-sensitivity swings overstates real deployment temporal precision.</p>
</div>
</div>

## Method Mechanics & Honest Diagnostic Reading

- **Zero-Retraining Compatible-Mass Pooling:** Two hypotheses `h'` and `h` are compatible iff they inhabit the same video, produce the identical complete action sequence, and achieve temporal `IoU >= tau_overlap`. Summing probability mass over compatible intervals improves aggregate plan+span ranking cleanly at inference time.
- **Interpreting the NIV Diagnostic:** With predictions and test items held strictly constant, switching the ground-truth reference representation from 16-bin intervals to original dataset timestamps turned a `+2.40 pp` delta into `-3.10 pp`. Publishing both results clarifies exactly how sensitive single-reference joint scoring is to endpoint granularity.

### Checkpoint Before Continuing

<div class="gz-callout is-verify">
<p class="gz-callout-title">Unseen-Case Self-Check (Predict Before Inspecting)</p>
<p>In one candidate video, interval <code>A</code> (<code>0:12–0:26</code>) supports plan <em>[Boil water -> Steep tea]</em> with probability <code>0.28</code>, overlapping interval <code>B</code> (<code>0:14–0:27</code>, IoU = <code>0.81</code>) supports the same plan with <code>0.24</code>, and disjoint interval <code>C</code> (<code>1:05–1:20</code>) in the same video supports <em>[Wash pot -> Heat milk]</em> with <code>0.34</code>.</p>
<p><strong>Question:</strong> What score does compatible-mass decoding assign to <code>A</code>'s plan, and why must interval <code>C</code> never pool into that mass?</p>
</div>

<details class="chapter-note">
<summary>Check your prediction: overlap + sequence equality requirement</summary>
<p>Intervals <code>A</code> and <code>B</code> share the same video, identical ordered sequence, and sufficient IoU (<code>0.81</code>), so compatible-mass decoding pools them to <code>0.52</code>, overtaking isolated candidate <code>C</code> (<code>0.34</code>). Interval <code>C</code> never pools with <code>A</code>/<code>B</code> because both its time span is disjoint and its predicted action sequence differs.</p>
</details>

*Explore further:* [OSEF Brief](projects/osef-video-evidence.html) · [arXiv:2607.29401v3](https://arxiv.org/abs/2607.29401v3) · [Browse All 22 Blogs](blog.html)
