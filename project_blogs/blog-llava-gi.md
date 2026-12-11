---
title: "Fine-Tuning LLaVA-GI: Adapting LLaVA-13B to Kvasir-VQA with PyTorch LoRA Under Non-Clinical Scope Bounds"
category: "Multimodal & Vision"
domain: "medical-vqa-research"
status: "published"
created: "2025-09-01"
updated: "2026-12-11"
source_type: "project-deep-dive"
metadata_version: "2.0"
tags:
  - LLaVA-GI
  - LoRA
  - PEFT
  - Kvasir-VQA
  - Multimodal Evaluation
  - Non-Clinical Research
---

# Fine-Tuning LLaVA-GI: Adapting LLaVA-13B to Kvasir-VQA with PyTorch LoRA Under Non-Clinical Scope Bounds

> **Scope & attribution guardrail:** Collaborative Wenzhou-Kean University student–faculty research study (September 2024 – September 2025). This work is strictly **non-clinical** visual question-answering (VQA) research on the public `Kvasir-VQA` dataset; training scripts and merged LoRA checkpoints were published under collaborator account `Lareina2441` (`github.com/Lareina2441/LLaVA-GI`, `huggingface.co/Lareina2441/LLaVA-GI`). No output carries diagnostic or clinical clearance.

If you have never fine-tuned a vision-language model on medical images, begin with a concrete failure that happens the moment you evaluate a general-purpose model off the shelf.

Show an unadapted **LLaVA-13B** checkpoint an endoscopy frame from **Kvasir-VQA** (`SimulaMet-HOST/Kvasir-VQA`) and ask: *"Is there a green/black box artifact?"* or *"Are there any abnormalities in the image? Check all that are present."* A general VLM trained on natural web photographs typically responds with a polite paragraph: *"The image shows the interior of a digestive tract with pinkish mucosal tissue; there may be some inflammation or a polyp present, please consult a doctor."*

That answer fails in two ways at once:
1. **Domain-blind visual grounding:** The CLIP vision backbone and projector have rarely seen endoscopic imaging artifacts (such as picture-in-picture green tracker overlays), polyp morphology, or ulcerative colitis mucosal patterns.
2. **Evaluation metric trap:** If you score that verbose paragraph with `ROUGE-1 Recall` alone, repeating five common clinical words can accidentally hit high recall while burying or contradicting the exact concise label (`"ulcerative colitis"` or `"yes"`).

In the **LLaVA-GI** collaborative study, we adapted LLaVA-13B to `Kvasir-VQA` using parameter-efficient **PyTorch LoRA (`PEFT`)** on small-scale GPUs—and paired the training pipeline with a strict evaluation discipline that reads `ROUGE-1 Recall` and length-penalized `CIDEr` together so verbose guessing cannot masquerade as visual grounding.

---

## 1. Original Project Pipeline & Authentic Sample Evaluation

Before looking at the architectural internals, look at the authentic diagram from the `LLaVA-GI` repository showing the exact Kvasir-VQA JSON conversation tuple, the real endoscopy image, the LoRA training loss curve, and a real batch-evaluation row (`Image D`: Expert `"ulcerative colitis"` vs. LLaVA-GI `"ulcerative colitis"`):

<figure class="kunling-figure" id="llava-gi-authentic-figure">
<div class="diagram-scroll-frame"><img src="figures/llava-gi-authentic-pipeline-eval.png" alt="Original LLaVA-GI project figure showing Kvasir-VQA conversation JSON preprocessing, endoscopy frame with green box artifact, PEFT LoRA training loss curve on small-scale GPUs, and batch evaluation comparing Expert Answer ulcerative colitis with LLaVA-GI Answer" loading="eager" decoding="async"></div>
<figcaption><strong>Figure 1 (Original Repository Artifact) — LLaVA-GI end-to-end training and batch evaluation workflow.</strong> Shows a real Kvasir-VQA conversation tuple (<code>"Is there a green/black box artifact?" -> "yes"</code>), LoRA PEFT convergence on small-scale GPUs, and an authentic held-out evaluation comparison on ulcerative colitis.</figcaption>
</figure>

---

## 2. System Functional Decomposition

To understand what actually changes inside a 13-billion-parameter multimodal model during LoRA adaptation (and what stays frozen), trace the 5-stage pipeline in **Figure 2**:

<figure class="kunling-figure" id="llava-gi-lora-pipeline-figure">
<div class="diagram-scroll-frame"><img src="figures/llava-gi-lora-pipeline.svg" alt="LLaVA-GI fine-tuning pipeline showing Kvasir-VQA JSON formatting, frozen CLIP ViT-L/14-336 vision tower, trainable MLP projector, LoRA rank-128 adapters on Vicuna-13B, and paired zero-shot versus fine-tuned evaluation under non-clinical scope bounds" loading="eager" decoding="async"></div>
<figcaption><strong>Figure 2 — LLaVA-GI LoRA Adaptation &amp; Scope Boundary Pipeline.</strong> Frozen CLIP patch encoding and base Vicuna-13B weights remain intact while low-rank LoRA adapters and the vision-to-language MLP projector learn gastrointestinal VQA grounding. <a href="figures/llava-gi-lora-pipeline.svg">Open full-size SVG →</a> · <a href="figures/llava-gi-lora-pipeline.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

| Stage | Subsystem Component | Study Boundary | Input / Output Contract | Failure Mode Prevented |
| :--- | :--- | :--- | :--- | :--- |
| **1** | **Kvasir-VQA Formatter** | Image + QA conversation JSON | Pairs `336×336` GI frames with `<image>\n` question/answer tuples | Misaligned image IDs or unescaped conversation turns |
| **2** | **Frozen Vision & Base LLM** | `CLIP ViT-L/14-336` + `Vicuna-13B` | Emits `24×24 = 576` visual patch tokens projected to `d = 5120` | Catastrophic forgetting and GPU OOM from full 13B weight updates |
| **3** | **PEFT LoRA Adapters** | Rank `r = 128`, `α = 256` projections | Trains low-rank `A (5120 -> 128)` and `B (128 -> 5120)` + MLP projector | Fitting 13B multimodal fine-tuning inside small-scale GPU VRAM |
| **4** | **Paired Inference Harness** | Same-item zero-shot vs. LoRA eval | Runs base LLaVA-13B and LLaVA-GI on identical JSONL prompts | Cherry-picking examples or comparing mismatched prompt templates |
| **5** | **Dual-Metric & Scope Gate** | `ROUGE-1 Recall` + `CIDEr` + non-clinical guard | Flags verbose recall inflation and enforces research-only disclaimer | Mistaking n-gram overlap for clinical accuracy |

---

## 3. Worked Data Trace: From Endoscopy Pixels to Visual Tokens

Here is one concrete training tuple straight from the `Kvasir-VQA` preprocessing format (shown in Figure 1):

```json
{
  "id": "cla820gl1s3pv071u6kb331te",
  "image": "cla820gl1s3pv071u6kb331te.jpg",
  "conversations": [
    {
      "from": "human",
      "value": "<image>\nIs there a green/black box artifact?"
    },
    {
      "from": "gpt",
      "value": "yes"
    }
  ]
}
```

Trace the exact tensor dimensions through one forward pass (**Figure 3**):

1. **Patch tokenization (`CLIP ViT-L/14-336`):** The `336×336` endoscopy image is divided into `14×14` patches, producing $24 \times 24 = \mathbf{576}$ visual patch embeddings.
2. **Multimodal projection (`mm_projector`):** A trainable 2-layer MLP maps each visual patch into Vicuna-13B's `5120`-dimensional hidden space (`[576, 5120]`) and splices those tokens right where `<image>` appears in the prompt.
3. **Low-rank adaptation (`LoRA`):** Instead of updating a full `5120 × 5120` projection matrix $W_0$ (`26.2M` parameters per layer), LoRA freezes $W_0$ and learns two small matrices $A \in \mathbb{R}^{128 \times 5120}$ and $B \in \mathbb{R}^{5120 \times 128}$ (`1.31M` parameters — a `20×` reduction per adapted matrix), scaled by $\frac{\alpha}{r} = \frac{256}{128} = 2.0$:
   $$h = W_0 x + \frac{\alpha}{r} B (A x)$$
   Initializing $B = 0$ ensures training starts at the exact zero-shot LLaVA-13B behavior before gradually steering attention toward endoscopic findings, instrument types, and color/artifact cues.

<figure class="kunling-figure" id="llava-gi-lora-vqa-flow-figure">
<div class="diagram-scroll-frame"><img src="figures/llava-gi-lora-vqa-flow.svg" alt="Micro execution trace showing 336x336 endoscopy image encoded into 576 CLIP patch tokens, projected to 5120-d space, routed through frozen Vicuna-13B plus LoRA rank-128 adapters, and evaluated with paired ROUGE-1 Recall and CIDEr checks" loading="eager" decoding="async"></div>
<figcaption><strong>Figure 3 — Micro Execution Trace: Visual Patch Projection, LoRA Delta, and Paired VQA Evaluation.</strong> Tracing exact tensor shapes from <code>336×336</code> RGB pixels to <code>576×5120</code> visual tokens and dual-metric scoring. <a href="figures/llava-gi-lora-vqa-flow.svg">Open full-size SVG →</a> · <a href="figures/llava-gi-lora-vqa-flow.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

---

## 4. Why `ROUGE-1 Recall` Alone Lies (and How Paired `CIDEr` Catches It)

Medical VQA datasets like `Kvasir-VQA` contain many crisp 1-to-4-word ground-truth answers (`"yes"`, `"polyp"`, `"ulcerative colitis"`, `"1"`). Look at what happens when two models answer the reference `"ulcerative colitis"`:

| Candidate Response | `ROUGE-1 Recall` | Length-Penalized `CIDEr` Behavior | Engineering Diagnosis |
| :--- | :---: | :---: | :--- |
| **Verbose hedging guess:** `"The endoscopy frame shows possible polyp, normal mucosa, or ulcerative colitis requiring further review."` | **`1.00`** (contains both target words!) | **Low** (TF-IDF + Gaussian length penalty punishes 13 extraneous words) | **False confidence:** recall looks perfect while the answer hedges across incompatible findings |
| **Concise grounded match:** `"ulcerative colitis"` | **`1.00`** | **High** (exact n-gram match, zero length penalty) | **True format + label alignment** on the benchmark split |
| **Short wrong class:** `"polyp"` | `0.00` | `0.00` | Clean, visible misclassification (never masked by verbosity) |

Even when both `ROUGE-1 Recall` and `CIDEr` agree, **lexical agreement is never clinical validation**. A benchmark checkpoint trained on public Kvasir-VQA splits has not been tested across hospital endoscope vendors, lighting calibration shifts, rare pathologies, or clinical error costs—which is why our scope guardrail strictly restricts LLaVA-GI to non-clinical VQA methodology research.

---

## 5. Unseen Diagnostic Self-Check (`学习观` Transfer Test)

> **Check your model on an unseen scenario** (predict before checking the note below):
>
> A student adapts a 7B vision-language model to a dermatology VQA dataset where 60% of ground-truth answers are `"yes"` or `"no"` and 40% are 2-word lesion names. They report two results:
> 1. They initialized both LoRA matrices $A$ and $B$ with standard Gaussian noise $\mathcal{N}(0, 0.02)$ instead of zero-initializing $B$, and training loss spiked immediately on step 1.
> 2. On evaluation, their model outputs 40-word disclaimers containing `"yes or no depending on lesion type"` and scores `0.94` on `ROUGE-1 Recall`, so they claim the model is ready for clinic triage.
>
> Identify both technical errors from first principles.
>
> *Check yourself:* (1) Non-zero $B$ adds random perturbations $\frac{\alpha}{r} BAx$ directly onto frozen $W_0 x$ at step 0, destroying the pretrained vision-language alignment before the first gradient step; $B$ must start at `0`. (2) `ROUGE-1 Recall` rewards stuffing both `"yes"` and `"no"` into a long paragraph without penalizing extra tokens (which paired `CIDEr` / exact-match would expose), and lexical VQA overlap never proves out-of-distribution clinical safety.
