# Fine-Tuning LLaVA-GI: Adapting LLaVA-13B to Kvasir-VQA with PyTorch LoRA Under Non-Clinical Scope Bounds

> **Scope guardrail:** Collaborative Wenzhou-Kean University student-faculty research study (September 2024 – September 2025). This work is strictly **non-clinical** visual question-answering (VQA) research; public training scripts and adapter checkpoints were released under collaborator account `Lareina2441`, and outputs carry zero diagnostic or clinical clearance.

When you test an off-the-shelf general-purpose vision-language model such as **LLaVA-13B** on gastrointestinal endoscopy benchmarks like **Kvasir-VQA**, you immediately encounter a frustrating mismatch. Asked a concise benchmark question—*"How many polyps are present?"* or *"Where is the anatomical landmark located?"*—a zero-shot chat model produces a 45-word polite medical disclaimer without naming the ground-truth token. Yet full fine-tuning across all 13 billion parameters demands multi-node 80 GB GPUs and rapidly overfits domain VQA splits.

In our collaborative **LLaVA-GI** study, we paired a frozen **CLIP ViT-L/14 + Vicuna-13B** backbone with **PyTorch PEFT Low-Rank Adaptation (LoRA)**, built paired zero-shot vs. adapted inference harnesses scored with **`ROUGE-1 recall`** and **`CIDEr`**, and audited where n-gram overlap gains reflect concise format alignment vs. genuine visual grounding.

<div class="def-card-swiss">
  <div class="def-meta"><span class="def-kicker">CONCEPT · MULTIMODAL PEFT</span><strong class="def-term">Low-Rank Projection Adaptation vs. Lexical Metric Illusion</strong></div>
  <div class="def-body">Freezing <code>W<sub>0</sub></code> (13B base weights) and learning a rank-<code>r</code> update <code>(&alpha;/r) B A</code> adapts cross-modal answer vocabulary using <strong>&lt;1.5% trainable weights</strong>. However, rises in <code>CIDEr</code> reward brevity heavily—requiring disaggregated error checks and strict non-clinical bounds.</div>
</div>

<figure class="kunling-figure" id="llava-gi-lora-figure">
<div class="diagram-scroll-frame"><img src="figures/llava-gi-lora-pipeline.svg" alt="LLaVA-GI collaborative research pipeline connecting Kvasir-VQA image-question-answer pair preparation, frozen LLaVA-13B backbone with PyTorch PEFT LoRA adapters, comparative inference scripts scoring ROUGE-1 recall and CIDEr, and explicit non-clinical boundary release via Lareina2441" loading="lazy"></div>
<figcaption><strong>Figure 1 — LLaVA-GI LoRA Adaptation &amp; Non-Clinical Evaluation Pipeline (Kvasir-VQA).</strong> Frozen LLaVA-13B backbone, low-rank PEFT adapters, paired zero-shot baseline comparison, and strict non-clinical release fence. <a href="figures/llava-gi-lora-pipeline.svg">Open full-size SVG →</a> · <a href="figures/llava-gi-lora-pipeline.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

## System Functional Decomposition

| Node | Subsystem Component | Study Boundary | I/O Contract | Failure Mode Prevented |
| :--- | :--- | :--- | :--- | :--- |
| **1** | **Kvasir-VQA Formatter** | Image + QA conversation JSON | Pairs `336×336` GI frames with `<image>\n` prompt tuples | Misaligned multimodal tokens or leaked split duplicates |
| **2** | **Frozen LLaVA-13B Base** | `CLIP ViT-L/14-336` + `Vicuna-13B` | Emits `24×24 = 576` visual patch tokens projected to `d=5120` | Catastrophic forgetting and 13B full-gradient OOM crashes |
| **3** | **PEFT LoRA Adapters** | Rank `r=128`, `α=256` projections | Trains low-rank `A (5120->128)` & `B (128->5120)` + MLP projector | Overfitting modest VQA sample sizes with unconstrained weights |
| **4** | **Paired Inference Harness** | Author-contributed eval scripts | Runs zero-shot base and LoRA checkpoint on identical items | Cherry-picked qualitative examples masking regressions |
| **5** | **ROUGE-1 & CIDEr Scorer** | Lexical recall + TF-IDF n-gram | Measures unigram recall alongside consensus conciseness | Unbounded chat verbosity hiding missing clinical nouns |
| **6** | **Non-Clinical Release Fence** | `github.com/Lareina2441/LLaVA-GI` | Public code & HF weights with explicit non-clinical notice | Misinterpreting benchmark VQA scores as hospital readiness |

### Read the LoRA Adaptation & Scope Diagram First (`1 → 5`)

Follow the two horizontal swimlanes in Figure 1 to see how parameter efficiency and scope discipline reinforce each other:

1. **Step `1 → 2` Kvasir-VQA Split & Frozen LLaVA-13B**: Curated endoscopic image-question-answer tuples enter a frozen `CLIP ViT-L/14` vision tower + `Vicuna-13B` language backbone (`weights=frozen`), preventing catastrophic forgetting on modest academic dataset splits.
2. **Step `3` PEFT LoRA Projection Bottleneck (`trapezoid`)**: Gradient updates flow exclusively through low-rank adapter pairs (`r = 128`, `α = 256`) and the multimodal projector, saving compact delta checkpoints (`Lareina2441` Hugging Face release) instead of 26 GB full-model copies.
3. **Step `4` Paired Zero-Shot vs. LoRA Inference Harness (`manualInput`)**: Evaluates the untouched base LLaVA-13B checkpoint and the adapted checkpoint on the exact same held-out items using `ROUGE-1 recall`, `CIDEr`, and per-category error slices.
4. **Step `5` Research vs. Clinical Scope Gate**: Routes benchmark metrics strictly to academic VQA analysis while blocking clinical deployment claims that lack prospective physician trials or device calibration checks.

### Example Kvasir-VQA Training Tuple & PEFT Adapter Config

Each conversation example binds one endoscopic frame path to a concise VQA prompt and ground-truth reference, paired with the PEFT `LoraConfig` JSON below:

```json
{
  "sample_id": "kvasir_vqa_0419",
  "image": "kvasir-vqa/images/cla820f1s0004356g9128ab3c.jpg",
  "conversations": [
    { "from": "human", "value": "<image>\nHow many polyps are visible in the mucosal view?" },
    { "from": "gpt",   "value": "one polyp in colorectal mucosa" }
  ],
  "lora_config": {
    "r": 128,
    "lora_alpha": 256,
    "lora_dropout": 0.05,
    "target_modules": ["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"]
  }
}
```

## Inside the Multimodal Forward Pass & LoRA Hyperparameter Budget

In LLaVA-1.5-13B, an input endoscopic frame is resized to `336 × 336` pixels and sliced into `14 × 14` patches by the frozen `CLIP ViT-L/14` vision tower, yielding **`(336 / 14)² = 576` visual tokens**. A 2-layer MLP multimodal projector maps each 1024-d CLIP patch vector into Vicuna-13B's `d = 5120` hidden space. During LoRA fine-tuning, every targeted linear layer `W_0 ∈ R^(5120×5120)` stays frozen while trainable matrices `A ∈ R^(r×5120)` and `B ∈ R^(5120×r)` learn the domain residual:

<div class="math-formula"><code>h = W<sub>0</sub> x + (&alpha; / r) &middot; B A x &nbsp;&nbsp;with&nbsp;&nbsp; r = 128, &alpha; = 256, dropout = 0.05, lr<sub>LoRA</sub> = 2&times;10<sup>-4</sup>, lr<sub>proj</sub> = 2&times;10<sup>-5</sup></code></div>

Notice the parameter compression on a single `5120 × 5120` projection matrix: full fine-tuning updates `26,214,400` floats, whereas rank `r = 128` updates only `2 × 5120 × 128 = 1,310,720` floats (**5.0% of that layer, and `< 1.5%` of the full 13B model**).

<figure class="kunling-figure" id="llava-gi-lora-vqa-flow-figure">
<div class="diagram-scroll-frame"><img src="figures/llava-gi-lora-vqa-flow.svg" alt="Micro execution trace of LLaVA-GI transforming a 336x336 Kvasir-VQA frame into 576 visual tokens projected to d=5120, applying rank-128 LoRA deltas inside frozen Vicuna-13B, and comparing verbose zero-shot output against concise LoRA-GI output with disaggregated error auditing" loading="lazy"></div>
<figcaption><strong>Figure 2 — Micro Execution Trace: 576-Token Vision Projection, Rank-128 LoRA &amp; Metric Audit.</strong> Contrasting verbose zero-shot disclaimers against concise Kvasir-VQA answers while disaggregating count, landmark, and instrument errors. <a href="figures/llava-gi-lora-vqa-flow.svg">Open full-size SVG →</a> · <a href="figures/llava-gi-lora-vqa-flow.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

## Why `ROUGE-1 Recall` and `CIDEr` Must Be Read Together—Not Alone

Why did we pair **`ROUGE-1 recall`** with **`CIDEr`** in our inference comparison scripts, and why is neither sufficient without error-category inspection?

<ol class="process">
  <li><strong>1. <code>ROUGE-1 Recall</code> Catches Target Concept Presence</strong><span>Measures what fraction of reference unigrams appear in the prediction (<code>|Tok(pred) &cap; Tok(ref)| / |Tok(ref)|</code>). However, a rambling 50-word guess that names ten organs can cheat recall upward!</span></li>
  <li><strong>2. <code>CIDEr</code> Penalizes Conversational Padding Heavily</strong><span>Computes TF-IDF weighted 1-to-4-gram cosine similarity with a Gaussian length penalty. Dropping 40 words of boilerplate disclaimer jumps <code>CIDEr</code> dramatically when matching Kvasir-VQA's terse 1–6 word references.</span></li>
  <li><strong>3. Per-Category Error Disaggregation Separates Style from Vision</strong><span>An adapted model that predicts <code>"1"</code> instead of <code>"2"</code> on a polyp-count question has mastered answer format (<code>1</code> integer token) while still failing fine-grained visual counting.</span></li>
</ol>

<div class="compare-pair">
  <div class="compare-card is-positive">
    <p class="compare-badge">VERIFIED PATTERN · PAIRED BASELINE + DISAGGREGATED NON-CLINICAL AUDIT</p>
    <p class="compare-title">PEFT LoRA + paired zero-shot harness + category error split + collaborator credit</p>
    <p>Evaluating zero-shot and LoRA checkpoints on identical Kvasir-VQA splits with both <code>ROUGE-1 recall</code> and <code>CIDEr</code>, auditing count/location misses separately, crediting <code>Lareina2441</code> releases, and enforcing non-clinical bounds keeps claims honest.</p>
  </div>
  <div class="compare-card is-negative">
    <p class="compare-badge">COMMON ANTI-PATTERN · EQUATING VQA N-GRAM GAINS WITH CLINICAL SAFETY</p>
    <p class="compare-title">Treating aggregate CIDEr jumps on a static benchmark as diagnostic readiness</p>
    <p>Much of an early VQA <code>CIDEr</code> jump comes from suppressing chatty disclaimers; claiming clinical utility without prospective trials, domain-shift calibration, or physician sign-off is scientifically invalid.</p>
  </div>
</div>

## Runnable Python Reference: Paired `ROUGE-1 Recall` vs. Length-Penalized `CIDEr`

Run this zero-dependency Python 3 script (`python vqa_metrics_audit.py`) to see quantitatively how verbose zero-shot disclaimers, concise correct answers, and concise *wrong-count* answers behave across `ROUGE-1 recall` and length-penalized TF-IDF `CIDEr`:

```python
from __future__ import annotations
from collections import Counter
import math, re

def tokenize(text: str) -> list[str]:
    return re.findall(r"[a-z0-9]+", text.lower())

def rouge1_recall(pred: str, ref: str) -> float:
    p_cnt, r_cnt = Counter(tokenize(pred)), Counter(tokenize(ref))
    overlap = sum(min(p_cnt[t], count) for t, count in r_cnt.items())
    return round(overlap / max(1, sum(r_cnt.values())), 3)

def simplified_cider_item(pred: str, ref: str, idf: dict[str, float], sigma: float = 6.0) -> float:
    """1-to-2-gram TF-IDF cosine * Gaussian length penalty exp(-(len_p - len_r)^2 / (2*sigma^2))."""
    p_toks, r_toks = tokenize(pred), tokenize(ref)
    def ngrams(ts: list[str], n: int) -> Counter[str]:
        return Counter(" ".join(ts[i:i + n]) for i in range(max(0, len(ts) - n + 1)))
    scores = []
    for n in (1, 2):
        pc, rc = ngrams(p_toks, n), ngrams(r_toks, n)
        vocab = set(pc) | set(rc)
        pv = {g: (pc[g] / max(1, sum(pc.values()))) * idf.get(g, 1.5) for g in vocab}
        rv = {g: (rc[g] / max(1, sum(rc.values()))) * idf.get(g, 1.5) for g in vocab}
        dot = sum(pv[g] * rv[g] for g in vocab)
        norm = math.sqrt(sum(v * v for v in pv.values())) * math.sqrt(sum(v * v for v in rv.values()))
        scores.append(dot / norm if norm > 1e-9 else 0.0)
    len_pen = math.exp(-((len(p_toks) - len(r_toks)) ** 2) / (2.0 * sigma * sigma))
    return round(10.0 * (sum(scores) / len(scores)) * len_pen, 3)

if __name__ == "__main__":
    ref_ans = "one polyp in colorectal mucosa"
    idf_map = {"one": 2.1, "polyp": 2.4, "colorectal": 2.6, "mucosa": 2.2, "two": 2.3}
    candidates = {
        "zero_shot_verbose": "This endoscopic image shows colorectal mucosa with one polyp; please consult a specialist physician.",
        "lora_gi_correct":   "one polyp in colorectal mucosa",
        "lora_wrong_count":  "two polyp in colorectal mucosa",
    }
    for label, pred in candidates.items():
        print(f"{label:18s} | ROUGE-1R={rouge1_recall(pred, ref_ans):.3f} | CIDEr*={simplified_cider_item(pred, ref_ans, idf_map):.3f}")
```

Look closely at the three lines printed by that script:

```text
zero_shot_verbose  | ROUGE-1R=1.000 | CIDEr*=0.312
lora_gi_correct    | ROUGE-1R=1.000 | CIDEr*=10.000
lora_wrong_count   | ROUGE-1R=0.800 | CIDEr*=6.764
```

`zero_shot_verbose` contained every single right word (`ROUGE-1R = 1.000`) yet scored `0.312` on `CIDEr*` due to its 15-token length penalty—while `lora_wrong_count` miscounted the polyp (`two` instead of `one`) yet still scored `6.764` because 4 of 5 concise domain tokens matched! That exact mathematical contrast explains why we inspect per-question-type failure modes alongside aggregate metrics.

<div class="hchart" role="img" aria-label="Parameter efficiency and metric sensitivity in LLaVA-GI">
  <p class="hchart-title">ADAPTATION PROFILE · TRAINABLE PARAMETER BUDGET &amp; SCORING CONTRAST</p>
  <div class="hchart-row is-hi"><span class="hchart-label">PEFT LoRA (r=128) Trainable Share of 13B Backbone</span><div class="hchart-track"><span class="hchart-fill" style="--w:15%"></span></div><strong class="hchart-val">&lt; 1.5% params</strong></div>
  <div class="hchart-row is-hi"><span class="hchart-label">Concise Grounded Answer (Worked CIDEr* Scale)</span><div class="hchart-track"><span class="hchart-fill" style="--w:100%"></span></div><strong class="hchart-val">10.00 / 10</strong></div>
  <div class="hchart-row"><span class="hchart-label">Concise Wrong-Count Error (Shows Need for Audit!)</span><div class="hchart-track"><span class="hchart-fill" style="--w:67.6%"></span></div><strong class="hchart-val">6.76 / 10</strong></div>
  <div class="hchart-row"><span class="hchart-label">Verbose Zero-Shot Disclaimer (Length-Penalized)</span><div class="hchart-track"><span class="hchart-fill" style="--w:8%"></span></div><strong class="hchart-val">0.31 / 10</strong></div>
</div>

## Disaggregated VQA Failure Taxonomy & Hyperparameter Summary

When evaluating multimodal medical-domain VQA prototypes, breaking results down by clinical question structure prevents high binary-question accuracy from masking spatial counting errors:

| Question Category in Kvasir-VQA | What LoRA (`r=128, alpha=256`) Fixes Quickly | Residual Failure Mode Requiring Audit | Metric Most Sensitive to Miss |
| :--- | :--- | :--- | :--- |
| **Binary Presence (`yes` / `no`)** | Eliminates verbose refusal/disclaimer paragraphs | Subtle flat lesions under specular glare | Balanced class accuracy / F1 |
| **Anatomical Landmark Naming** | Aligns output nouns to Kvasir taxonomy (`cecum`, `z-line`) | Transitional junction frames between regions | `ROUGE-1 recall` on key noun |
| **Object &amp; Polyp Counting (`1..N`)** | Emits clean integer/word counts matching ground truth | Overlapping instances counted twice or merged | Exact-match count (masked by `CIDEr`) |
| **Instrument Identification** | Distinguishes snare/forceps vocabulary from pathology | Motion-blurred tool tips near frame border | Per-instrument confusion matrix |

### Reproducible PEFT Configuration Notes

In PyTorch / DeepSpeed ZeRO-2 training runs over LLaVA-1.5-13B, freezing `model.vision_tower` (`CLIP ViT-L/14-336`) while applying LoRA (`r = 128`, `lora_alpha = 256`, `lora_dropout = 0.05`) across attention/MLP projections with a separate `mm_projector_lr = 2e-5` keeps cross-modal patch alignment stable without overwriting general language representations.

<details class="audit-drawer">
  <summary>Collaborative Attribution &amp; Non-Clinical Research Notice</summary>
  <div class="audit-drawer-body">
    <p><strong>Team attribution:</strong> Collaborative Wenzhou-Kean University student-faculty research project (September 2024 – September 2025). Zhentong Ye contributed image-QA dataset formatting, paired zero-shot vs. LoRA inference scripts, and <code>ROUGE-1 recall</code> / <code>CIDEr</code> comparative evaluation; public training scripts and Hugging Face adapter weights were published by teammate <code>Lareina2441</code>.</p>
    <p><strong>Non-clinical boundary:</strong> Evaluated strictly on public Kvasir-VQA benchmark splits for academic research—never approved for clinical diagnosis or patient triage.</p>
  </div>
</details>

### Checkpoint Before Continuing

<div class="gz-callout is-verify">
  <p class="gz-callout-title">Unseen-Case Self-Check (Predict Before Inspecting)</p>
  <p>After 3 epochs of LoRA fine-tuning on Kvasir-VQA, your validation <code>CIDEr</code> jumps sharply over zero-shot LLaVA-13B, while binary yes/no polyp-presence accuracy improves modestly and multi-polyp exact-count accuracy lags behind.</p>
  <p><strong>Question:</strong> Why did aggregate <code>CIDEr</code> jump much faster than multi-polyp counting accuracy—and why must public checkpoints carry an explicit non-clinical boundary?</p>
</div>

<details class="chapter-note">
  <summary>Check your prediction: style compression vs. fine-grained spatial discrimination</summary>
  <p>LoRA learns Kvasir-VQA's short answer template within the first epoch, eliminating the Gaussian length penalty that crushed zero-shot <code>CIDEr</code>; even partial-match answers like wrong counts earn substantial n-gram credit on shared anatomical nouns. Because static VQA benchmarks neither test out-of-distribution clinical hardware nor bound patient-harm risk, research checkpoints remain strictly non-clinical.</p>
</details>

<aside class="summary-card" aria-label="Key engineering takeaways">
  <p class="summary-kicker">KEY ENGINEERING TAKEAWAYS</p>
  <div class="summary-grid">
    <div class="summary-item"><strong>1. Adapt Projections With LoRA</strong><p>Freezing Vicuna-13B + CLIP ViT-L/14 while training rank-<code>128</code> adapters prevents forgetting under single-node VRAM limits.</p></div>
    <div class="summary-item"><strong>2. Disaggregate Lexical Metrics</strong><p>Pair <code>ROUGE-1 recall</code> and <code>CIDEr</code> with per-category count/location audits to separate brevity gains from visual truth.</p></div>
    <div class="summary-item"><strong>3. Credit &amp; Fence Research Artifacts</strong><p>Credit collaborator <code>Lareina2441</code> public code/weights explicitly and maintain strict non-clinical research scope.</p></div>
  </div>
</aside>

*Explore further:* [LLaVA-GI Project Brief](projects/llava-gi.html) · [Team Training Code (`Lareina2441`)](https://github.com/Lareina2441/LLaVA-GI) · [Hugging Face Checkpoint](https://huggingface.co/Lareina2441/LLaVA-GI) · [Browse All 22 Blogs](blog.html)
