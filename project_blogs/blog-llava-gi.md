# Fine-Tuning LLaVA-GI: Adapting LLaVA-13B to Kvasir-VQA with PyTorch LoRA Under Non-Clinical Scope Bounds

> **Scope guardrail:** Collaborative Wenzhou-Kean University student-faculty research study (2024–2025). This work is strictly non-clinical visual question-answering research; public training code and model checkpoints were released under collaborator `Lareina2441`, and outputs carry zero clinical or diagnostic approval.

Adapting general-purpose vision-language models like **LLaVA-13B** to domain-specific imagery faces a two-part tension: full fine-tuning across 13B weights overfits modest visual QA splits quickly and consumes heavy GPU VRAM, whereas zero-shot prompting produces polished clinical-sounding prose detached from gastrointestinal landmarks in **Kvasir-VQA**. Pairing PyTorch LoRA parameter-efficient adaptation with matched lexical/generation comparison (`ROUGE-1 recall`, `CIDEr`) keeps iteration grounded and reproducible.

<figure class="kunling-figure" id="llava-gi-lora-figure">
<div class="diagram-scroll-frame"><img src="figures/llava-gi-lora-pipeline.svg" alt="LLaVA-GI collaborative research pipeline connecting Kvasir-VQA image-question-answer pair preparation, frozen LLaVA-13B backbone with PyTorch PEFT LoRA adapters, comparative inference scripts scoring ROUGE-1 recall and CIDEr, and explicit non-clinical boundary release via Lareina2441" loading="lazy"></div>
<figcaption><strong>Figure 1 — LLaVA-GI LoRA Adaptation &amp; Non-Clinical Evaluation Pipeline (Kvasir-VQA).</strong> Frozen multimodal backbone, low-rank adapters, and explicit non-clinical scope boundary. <a href="figures/llava-gi-lora-pipeline.svg">Open full-size SVG →</a> · <a href="figures/llava-gi-lora-pipeline.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

## System Functional Decomposition

| Node | Subsystem Component | Study Boundary | I/O Contract | Failure Mode Prevented |
| :--- | :--- | :--- | :--- | :--- |
| **1** | **Kvasir-VQA Data Formatter** | Image + QA conversation tuples | Pairs endoscopic images cleanly with verified ground-truth answers | Unaligned multimodal prompts or dropped visual region references |
| **2** | **Frozen LLaVA-13B Backbone** | Vision encoder + projector + LLM base | Keeps pretrained 13B knowledge frozen during domain adaptation | Catastrophic forgetting and out-of-memory VRAM exhaustion |
| **3** | **PyTorch / PEFT LoRA Adapters** | Low-rank trainable projection matrices | Adapts cross-modal phrasing to concise Kvasir-VQA conventions | Unbounded weight updates overfitting small VQA sample counts |
| **4** | **Inference Comparison Harness** | Contributed inference scripts | Emits baseline vs. fine-tuned answers cleanly on split items | Anecdotal cherry-picked screenshots hiding regression patterns |
| **5** | **Answer Overlap Metrics** | `ROUGE-1 recall` + `CIDEr` | Evaluates phrasing consistency against Kvasir-VQA references | Unmeasured conversational verbosity masking factual misses |
| **6** | **Non-Clinical Release Scope** | `github.com/Lareina2441/LLaVA-GI` | Public code &amp; Hugging Face checkpoint under research notice | Implying medical device clearance from benchmark VQA metrics |

## Why Zero-Shot Chat Prose & Unchecked N-Gram Scores Both Mislead

1. **Zero-shot 13B models ramble politely instead of answering directly:** When asked concise diagnostic dataset questions (*"How many polyps are visible?"*), general instruction models frequently output cautious disclaimers without naming the Kvasir-VQA answer token.
2. **Surface lexical metrics alone cannot verify diagnostic truth:** High `ROUGE-1` or `CIDEr` confirms alignment with benchmark phrasing style and concise visual grounding patterns, yet never establishes clinical safety outside the curated dataset distribution.

<div class="compare-pair">
<div class="compare-card is-positive">
<p class="compare-badge">《学习观》正例 · TRACEABLE SPLIT &amp; BOUNDED CLAIM</p>
<p class="compare-title">PEFT LoRA + paired baseline inference + explicit non-clinical boundary</p>
<p>Trainable adapters adjust domain answer structure cleanly inside <code>Kvasir-VQA</code> without altering frozen base weights, while attribution to <code>Lareina2441</code> and explicit non-clinical scope preserve honesty.</p>
</div>
<div class="compare-card is-negative">
<p class="compare-badge">《学习观》反例 · UNSCOPED DIAGNOSTIC CLAIMS</p>
<p class="compare-title">Equating high CIDEr/ROUGE on a VQA dataset with hospital readiness</p>
<p>Presenting a LoRA VQA prototype as clinically deployable omits calibration shift, adversarial imaging noise, and prospective physician oversight.</p>
</div>
</div>

### Checkpoint Before Continuing

<div class="gz-callout is-verify">
<p class="gz-callout-title">Unseen-Case Self-Check (Predict Before Inspecting)</p>
<p>On a held-out split, the LoRA-adapted LLaVA-13B checkpoint improves average <code>CIDEr</code> cleanly over zero-shot prompting, largely because it stops outputting multi-sentence disclaimers and matches Kvasir-VQA’s short phrasing format.</p>
<p><strong>Question:</strong> Why must a researcher inspect per-category errors alongside aggregate <code>ROUGE-1</code>/<code>CIDEr</code> scores rather than treating template conciseness as complete visual accuracy?</p>
</div>

<details class="chapter-note">
<summary>Check your prediction: phrasing alignment vs. visual grounding accuracy</summary>
<p>Automated lexical metrics reward exact format and stopword conciseness strongly; an adapted model can mimic benchmark answer style even when misidentifying subtle visual features. Disaggregated inspection of wrong answers separates true visual grounding gains from purely stylistic matching—and keeps clinical claims strictly out of scope.</p>
</details>

*Explore further:* [LLaVA-GI Project Brief](projects/llava-gi.html) · [Training Code (`Lareina2441`)](https://github.com/Lareina2441/LLaVA-GI) · [HF Checkpoint](https://huggingface.co/Lareina2441/LLaVA-GI) · [Browse All 22 Blogs](blog.html)
