# OSEF (arXiv:2607.29401v3): Evidence-to-Plan Conditioning, Compatible-Mass Decoding, and Single-Reference Sensitivity

> **Scope guardrail:** Zhentong Ye is first author of arXiv:2607.29401v3. Reported gains (`+2.40` to `+6.79` percentage points) and the 3-action NIV single-reference diagnostic (`+2.40 pp` on 16-bin intervals vs. `-3.10 pp` on original annotation endpoints) describe matched development-data comparisons under the stated protocol.

Imagine asking a procedural AI assistant: *"Given raw dough on a counter (start state) and a baked pizza on a cooling rack (goal state), which instructional video in our library shows how to get there, what are the ordered steps, and which exact timestamps prove it?"* Most multimodal pipelines fail in one of two ways. Pure language planners hallucinate plausible-sounding step sequences that contradict the actual video library, while two-stage "pick-one-clip-then-plan" systems split their probability vote across slightly offset temporal windows in the same video—letting a noisy wrong clip win by default.

**OSEF (One-Step Evidence Fusion)** solves this split-vote failure by conditioning complete ordered action plans on individual candidate video intervals and then pooling probability mass across *compatible* overlapping spans at inference time—requiring **zero retraining**—while auditing exactly how sensitive single-reference benchmarks are to temporal annotation boundaries.

<div class="def-card-swiss">
  <div class="def-meta"><span class="def-kicker">CONCEPT · MULTIMODAL DECODING</span><strong class="def-term">Compatible-Mass Interval Pooling</strong></div>
  <div class="def-body">Two candidate hypotheses <code>h</code> and <code>h'</code> are compatible if and only if they belong to the <strong>same video</strong>, predict the <strong>exact same ordered action sequence</strong>, and overlap temporally with <code>IoU &ge; &tau;<sub>overlap</sub></code>. Pooling their posterior mass prevents boundary jitter from fragmenting support.</div>
</div>

<figure class="kunling-figure" id="osef-evidence-fusion-figure">
<div class="diagram-scroll-frame"><img src="figures/osef-evidence-fusion.svg" alt="OSEF arXiv v3 pipeline contrasting baseline single-clip decoding with evidence-to-plan conditioning across a candidate interval lattice, compatible-mass probability pooling, and the 11-source 14-setting single-reference evaluation diagnostic" loading="lazy"></div>
<figcaption><strong>Figure 1 — OSEF Evidence-to-Plan Adapter, Compatible-Mass Decoding &amp; Reference Sensitivity (arXiv v3).</strong> Conditioning complete action sequences on candidate video spans across NIV, CrossTask, and COIN (11 video sources, 14 settings, 9 planner families). <a href="figures/osef-evidence-fusion.svg">Open full-size SVG →</a> · <a href="figures/osef-evidence-fusion.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

## System Functional Decomposition

| Node | Subsystem Component | Formulation / Boundary | I/O Contract | Failure Mode Addressed |
| :--- | :--- | :--- | :--- | :--- |
| **1** | **Start & Goal Query** | Start text + goal text + candidate video pool | Encodes state transition jointly against candidate timelines | Language priors inventing ungrounded step orders |
| **2** | **Candidate Interval Lattice** | Multi-video temporal segment proposals | Retains overlapping spans `[t_start, t_end]` per video | Hard top-1 clip cuts discarding true supporting spans |
| **3** | **Evidence-to-Plan Adapter** | Per-interval conditional plan decoder | Scores complete ordered plan `π` conditioned on span `h` | Prematurely averaging incompatible spans in a long video |
| **4** | **Compatible-Mass Decoder** | Zero-retraining overlap mass summation | Sums `P(π, h' \| q)` over same-video, same-plan overlaps | Boundary jitter splitting vote mass across near-duplicates |
| **5** | **11-Source Benchmark Suite** | `14` settings · `9` planner families · `3` datasets | Matched dev comparisons on NIV, CrossTask & COIN | Unmatched data splits confounding planner comparisons |
| **6** | **Single-Reference NIV Audit** | Fixed predictions vs. 16-bin & raw endpoints | `+2.40 pp` (16-bin) vs. `-3.10 pp` (original endpoints) | Overclaiming temporal robustness when ref cutoffs shift |

### Read the Architecture Diagram First (`[01] → [06]`)

Walk through Figure 1's three visual zones before checking the pooling equation:

1. **Top Crimson Swimlane (Unpooled Single-Clip Baseline)**: Selecting a single top-ranked clip upfront discards overlapping runner-up windows from the same video, leaving probability mass fragmented whenever boundary proposals jitter by `1–2` seconds.
2. **`[01] → [02]` Query & Candidate Interval Lattice**: Inside the main green swimlane, the start/goal state pair queries a multi-video candidate set while retaining multiple overlapping temporal spans `(video_id, [t_start, t_end])` per video.
3. **`[03]` Evidence-to-Plan Conditional Adapter (`manualInput`)**: Instead of pooling raw visual embeddings across an entire video, the adapter decodes a complete ordered action sequence `π = (a_1, ..., a_K)` conditioned on *each* candidate interval individually.
4. **`[04]` Compatible-Mass Decoder (`trapezoid`)**: At inference time—with zero gradient updates—posterior mass is summed strictly across intervals sharing the **same video**, the **identical complete action sequence**, and **sufficient temporal overlap (`IoU >= tau_ov`)**.
5. **`[05] → [06]` Right Benchmark & Reference-Sensitivity Swimlane**: Evaluates matched development comparisons across **11 video sources** (`14` settings, `9` planner families on NIV, CrossTask, and COIN) and isolates how switching 16-bin vs. raw NIV reference endpoints shifts scores under fixed predictions.

### Example Candidate Lattice Payload & Pooled Inference Output

```json
{
  "query": { "start_state": "cold water in kettle", "goal_state": "steeped green tea" },
  "tau_overlap": 0.50,
  "candidates": [
    { "id": "A", "video": "v_7", "span_sec": [12.0, 26.0], "plan": ["boil_water", "steep_tea"], "posterior": 0.28 },
    { "id": "B", "video": "v_7", "span_sec": [14.0, 27.0], "plan": ["boil_water", "steep_tea"], "posterior": 0.24 },
    { "id": "C", "video": "v_7", "span_sec": [65.0, 80.0], "plan": ["wash_pot", "heat_milk"], "posterior": 0.34 }
  ],
  "compatible_mass_winner": { "id": "A", "pooled_neighbors": ["A", "B"], "pooled_mass": 0.52 }
}
```

## Mathematical Formulation & Worked Numerical Walkthrough

Why must action planning be conditioned *per interval* before pooling, rather than averaging all visual features of a video upfront? A 6-minute instructional video often demonstrates two different sub-tasks—say brewing tea at `0:12–0:27` and frothing milk at `1:05–1:20`. Averaging the whole video blurs contradictory visual states; keeping separate interval proposals without pooling fragments probability mass across `0:12–0:26` and `0:14–0:27`.

OSEF scores each hypothesis `h = (v, π, I)` with posterior `P(h | q)` where `v` is the video ID, `π = (a_1, ..., a_K)` is the complete ordered action sequence, and `I = [t_s, t_e]` is the temporal interval. Compatible-mass decoding aggregates support strictly over compatible neighbors before evaluating strict single-reference joint success:

<div class="math-formula"><code>Score<sub>compat</sub>(h | q) = &Sigma;<sub>h' &isin; H</sub> P(h' | q) &middot; &Iota;[ v' = v &and; &pi;' = &pi; &and; IoU(I', I) &ge; &tau;<sub>ov</sub> ] &nbsp;&nbsp;|&nbsp;&nbsp; JointSuccess = &Iota;[ v = v<sup>*</sup> &and; &pi; = &pi;<sup>*</sup> &and; IoU(I, I<sup>*</sup>) &ge; &tau;<sub>eval</sub> ]</code></div>

<figure class="kunling-figure" id="osef-compatible-mass-pooling-figure">
<div class="diagram-scroll-frame"><img src="figures/osef-compatible-mass-pooling.svg" alt="Worked numerical trace of OSEF compatible-mass pooling where overlapping intervals A (0.28) and B (0.24, IoU 0.81) in video v_7 pool to 0.52 overtaking disjoint interval C (0.34), alongside the 16-bin (+2.40 pp) vs original endpoint (-3.10 pp) NIV diagnostic" loading="lazy"></div>
<figcaption><strong>Figure 2 — Worked Execution Trace: Compatible-Mass Vote Recovery &amp; NIV Endpoint Shift.</strong> Top lane walks through the exact 3-interval numerical example (<code>0.28 + 0.24 = 0.52 &gt; 0.34</code>); bottom lane holds predictions constant while swapping 16-bin vs. raw NIV reference timestamps. <a href="figures/osef-compatible-mass-pooling.svg">Open full-size SVG →</a> · <a href="figures/osef-compatible-mass-pooling.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

<ol class="process">
  <li><strong>1. Compute Pairwise Temporal IoU</strong><span>For Interval A (<code>[12.0s, 26.0s]</code>) and Interval B (<code>[14.0s, 27.0s]</code>) in video <code>v_7</code>, intersection is <code>26.0 - 14.0 = 12.0s</code> and union is <code>27.0 - 12.0 = 15.0s</code>, yielding <code>IoU = 12 / 15 = 0.80 &ge; 0.50</code>.</span></li>
  <li><strong>2. Verify Complete Sequence Equality</strong><span>Both A and B decode the exact same ordered sequence <code>&pi;_1 = ("boil_water", "steep_tea")</code>, so their posterior masses pool: <code>0.28 + 0.24 = 0.52</code>.</span></li>
  <li><strong>3. Reject Disjoint or Conflicting Spans</strong><span>Interval C (<code>[65.0s, 80.0s]</code>, <code>P = 0.34</code>) has <code>IoU = 0.00</code> and predicts <code>&pi;_2 = ("wash_pot", "heat_milk")</code>. Winner-take-all would pick C (<code>0.34 &gt; 0.28</code>); compatible-mass decoding rightly selects A (<code>0.52 &gt; 0.34</code>).</span></li>
</ol>

<div class="compare-pair">
  <div class="compare-card is-positive">
    <p class="compare-badge">VERIFIED PATTERN · COMPATIBLE POOLING &amp; HONEST DIAGNOSTICS</p>
    <p class="compare-title">Zero-retraining overlap pooling + fixed-prediction reference sensitivity audit</p>
    <p>Pooling overlapping intervals that endorse the identical complete action plan lifts mean joint success by <code>+2.40 to +6.79 pp</code> across four matched dev comparisons, while reporting the shift to <code>-3.10 pp</code> on raw NIV endpoints exposes single-reference granularity limits.</p>
  </div>
  <div class="compare-card is-negative">
    <p class="compare-badge">COMMON ANTI-PATTERN · UNCONSTRAINED POOLING OR CHERRY-PICKED BINS</p>
    <p class="compare-title">Summing mass across different plans or hiding annotation-boundary swings</p>
    <p>Marginalizing over all spans in a video merges contradictory procedures, while reporting only discretized 16-bin gains conceals how brittle single-reference <code>IoU &ge; &tau;</code> cutoffs can be.</p>
  </div>
</div>

## Runnable Python Reference: Compatible-Mass Decoder & Single-Reference Evaluator

Run this self-contained stdlib script (`python osef_pooling_demo.py`) to reproduce both the compatible-mass vote recovery and the fixed-prediction reference shift:

```python
from __future__ import annotations
from dataclasses import dataclass

@dataclass(frozen=True)
class Hypothesis:
    hid: str
    video: str
    plan: tuple[str, ...]
    span: tuple[float, float]
    prob: float

def temporal_iou(a: tuple[float, float], b: tuple[float, float]) -> float:
    inter = max(0.0, min(a[1], b[1]) - max(a[0], b[0]))
    union = max(a[1], b[1]) - min(a[0], b[0])
    return inter / union if union > 0.0 else 0.0

def decode_compatible_mass(cands: list[Hypothesis], tau_overlap: float = 0.50) -> tuple[Hypothesis, float]:
    best_h, best_mass = cands[0], -1.0
    for h in cands:
        pooled = sum(
            other.prob for other in cands
            if other.video == h.video and other.plan == h.plan and temporal_iou(other.span, h.span) >= tau_overlap
        )
        if pooled > best_mass:
            best_h, best_mass = h, round(pooled, 4)
    return best_h, best_mass

def joint_success(pred: Hypothesis, ref_video: str, ref_plan: tuple[str, ...], ref_span: tuple[float, float], tau: float = 0.50) -> bool:
    return (pred.video == ref_video) and (pred.plan == ref_plan) and (temporal_iou(pred.span, ref_span) >= tau)

if __name__ == "__main__":
    hyps = [
        Hypothesis("A", "v_7", ("boil_water", "steep_tea"), (12.0, 26.0), 0.28),
        Hypothesis("B", "v_7", ("boil_water", "steep_tea"), (14.0, 27.0), 0.24),
        Hypothesis("C", "v_7", ("wash_pot", "heat_milk"), (65.0, 80.0), 0.34),
    ]
    top1_naive = max(hyps, key=lambda x: x.prob)
    winner, mass = decode_compatible_mass(hyps, tau_overlap=0.50)
    print(f"Winner-take-all pick: {top1_naive.hid} (prob={top1_naive.prob}, plan={top1_naive.plan})")
    print(f"Compatible-mass pick: {winner.hid} (pooled_mass={mass}, plan={winner.plan})")
    print("Pass on 16-bin coarse ref [11.25, 26.25]:", joint_success(winner, "v_7", winner.plan, (11.25, 26.25)))
    print("Pass on shifted raw ref   [18.50, 33.00]:", joint_success(winner, "v_7", winner.plan, (18.50, 33.00)))
```

Output:

```text
Winner-take-all pick: C (prob=0.34, plan=('wash_pot', 'heat_milk'))
Compatible-mass pick: A (pooled_mass=0.52, plan=('boil_water', 'steep_tea'))
Pass on 16-bin coarse ref [11.25, 26.25]: True
Pass on shifted raw ref   [18.50, 33.00]: False
```

<div class="hchart" role="img" aria-label="OSEF arXiv v3 matched development gains and NIV reference sensitivity">
  <p class="hchart-title">EMPIRICAL SUMMARY · MATCHED DEV JOINT-SUCCESS DELTA (PERCENTAGE POINTS)</p>
  <div class="hchart-row is-hi"><span class="hchart-label">Peak Matched Dev Setting (Compatible-Mass Pooling)</span><div class="hchart-track"><span class="hchart-fill" style="--w:88%"></span></div><strong class="hchart-val">+6.79 pp</strong></div>
  <div class="hchart-row is-hi"><span class="hchart-label">3-Action NIV on 16-Bin Reference Grid (Fixed Preds)</span><div class="hchart-track"><span class="hchart-fill" style="--w:54%"></span></div><strong class="hchart-val">+2.40 pp</strong></div>
  <div class="hchart-row"><span class="hchart-label">3-Action NIV on Original Raw Endpoints (Same Preds)</span><div class="hchart-track"><span class="hchart-fill" style="--w:22%"></span></div><strong class="hchart-val">-3.10 pp</strong></div>
</div>

## Decoding Regimes & Evaluation Sensitivity Matrix

Comparing the four candidate aggregation strategies side by side clarifies why **both** constraints—sequence equality and temporal overlap—are indispensable:

| Decoding Strategy | Aggregates Across Videos? | Requires Identical Plan `π`? | Requires `IoU >= tau_ov`? | Observed Failure or Benefit |
| :--- | :--- | :--- | :--- | :--- |
| **Top-1 Winner-Take-All** | No (single span) | N/A | N/A | Loses to split votes across near-duplicate overlapping windows |
| **Whole-Video Marginal** | Same video, all spans | Yes | **No** (`IoU` ignored) | Sums disjoint repeated attempts (`0:12` + `4:40`), blurring localization |
| **Span-Only Overlap Sum** | Same video | **No** (any plan) | Yes | Merges contradictory action orders decoded on ambiguous boundaries |
| **OSEF Compatible-Mass** | Same video only | **Yes (`π' == π`)** | **Yes (`IoU >= tau_ov`)** | `+2.40` to `+6.79 pp` matched dev gain with zero retraining |

### Reading the 11-Source Benchmark & Single-Reference Boundary Honestly

Across our benchmark suite spanning **11 instructional video sources** and **14 evaluation settings across 9 planner families** on **NIV, CrossTask, and COIN**, holding candidate pools and development splits strictly matched prevents hyperparameter drift from masquerading as algorithmic progress. Equally important, the single-reference NIV diagnostic demonstrates why procedural video benchmarks should evaluate both discretized temporal grids and raw human timestamps: when an instructional step fades gradually over 4 seconds (e.g., pouring water slows to a drip), two reasonable timestamp conventions can flip a strict `IoU >= 0.50` predicate without any change in model quality.

<details class="audit-drawer">
  <summary>Preprint Version Lineage &amp; Protocol Provenance (arXiv:2607.29401v3)</summary>
  <div class="audit-drawer-body">
    <p><strong>Version progression:</strong> First-author research preprint by Zhentong Ye (Wenzhou-Kean University), updated in <code>arXiv:2607.29401v3</code> (November 28, 2026) from the July 2026 <code>v1</code> archive. All reported deltas (<code>+2.40</code> to <code>+6.79 pp</code> and the <code>+2.40 pp</code> vs. <code>-3.10 pp</code> fixed-prediction NIV reference diagnostic) reflect matched development-data comparisons under the paper's stated single-reference protocol.</p>
  </div>
</details>

### Checkpoint Before Continuing

<div class="gz-callout is-verify">
  <p class="gz-callout-title">Unseen-Case Self-Check (Predict Before Inspecting)</p>
  <p>Suppose Interval D (<code>0:13–0:26</code>, <code>P = 0.25</code>) and Interval E (<code>0:14–0:27</code>, <code>P = 0.26</code>) occur in the same video with <code>IoU = 0.85</code>, but D predicts <em>[Add salt → Boil pasta]</em> while E predicts <em>[Boil pasta → Add salt]</em>.</p>
  <p><strong>Question:</strong> Does OSEF compatible-mass decoding pool D and E to <code>0.51</code>, and why did the 3-action NIV diagnostic flip from <code>+2.40 pp</code> to <code>-3.10 pp</code> when model outputs did not change at all?</p>
</div>

<details class="chapter-note">
  <summary>Check your prediction: ordered sequence equality &amp; reference-grid sensitivity</summary>
  <p>No—D and E do <strong>not</strong> pool: compatible-mass decoding requires <code>&pi;' == &pi;</code> (identical complete action order), because reversing step order changes the procedure's causal semantics. And in the NIV diagnostic, holding predictions fixed while replacing coarse 16-bin reference intervals with raw human timestamp endpoints shifted which candidate spans cleared the strict <code>IoU &ge; &tau;</code> cutoff—proving that single-reference joint metrics measure predictor-to-annotation alignment as much as procedural planning.</p>
</details>

<aside class="summary-card" aria-label="Key engineering takeaways">
  <p class="summary-kicker">KEY ENGINEERING TAKEAWAYS</p>
  <div class="summary-grid">
    <div class="summary-item"><strong>1. Condition Plans Per Interval</strong><p>Decode complete action sequences on each candidate span before aggregating so multi-topic videos stay disentangled.</p></div>
    <div class="summary-item"><strong>2. Pool Only Compatible Spans</strong><p>Enforcing same-video, same-plan, and <code>IoU &ge; &tau;<sub>ov</sub></code> recovers split probability mass with zero retraining.</p></div>
    <div class="summary-item"><strong>3. Audit Reference Granularity</strong><p>Hold predictions fixed across coarse vs. raw reference timestamps to expose benchmark boundary sensitivity honestly.</p></div>
  </div>
</aside>

*Explore further:* [OSEF Project Brief](projects/osef-video-evidence.html) · [arXiv:2607.29401v3 Preprint](https://arxiv.org/abs/2607.29401v3) · [Browse All 22 Blogs](blog.html)
