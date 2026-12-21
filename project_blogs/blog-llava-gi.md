---
title: "LLaVA-GI: What counts as a held-out question?"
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

<a id="fine-tuning-llava-gi-adapting-llava-13b-to-kvasir-vqa-with-pytorch-lora-under-non-clinical-scope-bounds"></a>

# LLaVA-GI: What counts as a held-out question?

A single gastrointestinal endoscopy image often generates a dozen short visual question answering (VQA) prompts (*"Is there a green/black box artifact?"*, *"How many polyps are visible?"*). Join saved model predictions on image ID alone and answers silently slide onto the wrong question. Deduplicate only exact `(image, question, answer)` rows and the exact same endoscopy frame can sit in both training and validation splits under a different question—inflating validation metrics on an image the model already memorized.

Before trusting any score on a multi-question image dataset, verify three boundaries: composite-key alignment, image-level split disjointness, and scoring rules that reject hedged non-answers.

<a id="1-original-project-pipeline-authentic-sample-evaluation"></a>
<a id="2-system-functional-decomposition"></a>
<a id="3-worked-data-trace-from-endoscopy-pixels-to-visual-tokens"></a>

## Adapt the model with LoRA, then audit the saved splits {#visual-walkthrough-lora-adaptation-and-audit}

LLaVA-GI fine-tunes LLaVA v1.5 13B on Kvasir-VQA using Low-Rank Adaptation (LoRA—injecting compact trainable rank-`128`, `alpha = 256` adapter matrices instead of updating all 13 billion frozen weights) alongside a two-layer multimodal vision-to-language projector.

Walk through the three figures below in sequence. Figure 1 shows the authentic project artifacts—a Kvasir-VQA example record, the training loss curve, and sample outputs—whose split hygiene cannot be inferred from a falling loss curve alone.

<figure class="kunling-figure" id="llava-gi-authentic-figure">
<div class="diagram-scroll-frame"><img src="figures/llava-gi-authentic-pipeline-eval.png" alt="LLaVA-GI Kvasir-VQA example record, training loss curve, and sample predictions." loading="eager" decoding="async"></div>
<figcaption><strong>Figure 1 — Authentic Kvasir-VQA training artifacts.</strong> Example prompt record, training loss curve, and sample predictions; split disjointness is audited separately on the saved JSON files below.</figcaption>
</figure>

Figure 2 separates the model-adaptation pipeline on the left from the post-hoc dataset audit on the right, showing why adapter training and held-out verification are independent gates.

<figure class="kunling-figure" id="llava-gi-lora-pipeline-figure">
<div class="diagram-scroll-frame"><img src="figures/llava-gi-lora-pipeline.svg" alt="LLaVA-13B LoRA adaptation pipeline followed by output alignment and split auditing." loading="eager" decoding="async"></div>
<figcaption><strong>Figure 2 — LoRA training versus split auditing.</strong> Training adapts LLaVA-13B with LoRA; verifying generalization to unseen frames requires checking split IDs separately. <a href="figures/llava-gi-lora-pipeline.svg">SVG →</a> · <a href="figures/llava-gi-lora-pipeline.drawio">Draw.io →</a></figcaption>
</figure>

Figure 3 traces the concrete file check on the pinned snapshot: joining predictions on composite `(image_id, prompt)` keys aligns all `322/322` answers, while intersecting image IDs across `train.json` and `validation.json` exposes `1` shared image covering `16` validation rows.

<figure class="kunling-figure" id="llava-gi-lora-vqa-flow-figure">
<div class="diagram-scroll-frame"><img src="figures/llava-gi-lora-vqa-flow.svg" alt="Audit flow matching 322 outputs on composite keys and finding 1 shared image covering 16 validation rows." loading="eager" decoding="async"></div>
<figcaption><strong>Figure 3 — Composite-key join and image-ID intersection.</strong> Composite <code>(image_id, prompt)</code> keys match <code>322/322</code> outputs; train–val image intersection exposes 1 shared frame (16 rows). <a href="figures/llava-gi-lora-vqa-flow.svg">SVG →</a> · <a href="figures/llava-gi-lora-vqa-flow.drawio">Draw.io →</a></figcaption>
</figure>

## Split audit and ROUGE-1 vs. CIDEr

In the pinned snapshot (`322` validation questions spanning `19` images), exact row deduplication reported zero leaks while an image-ID intersection caught the shared frame immediately:

| Audit check | Observed count | Takeaway |
| --- | --- | --- |
| Composite join `(id, prompt)` | `322 / 322` (`19` images) | Every prediction binds to its exact question. |
| Exact `(image, Q, A)` dedup | `0` duplicates | Misses shared frames asked new questions. |
| Image-ID intersection | `1` shared ID (`16` rows) | Assign whole image IDs to one split. |

Run this 8-line Python script directly on `train.json`, `validation.json`, and `answers.jsonl` to reproduce the exact `322`, `1`, `16` counts without a GPU:

~~~python
import json
from pathlib import Path
tr, va = [json.loads(Path(f).read_text(encoding="utf-8")) for f in ("train.json", "validation.json")]
pr = [json.loads(x) for x in Path("answers.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()]
pk = {(r["question_id"], r["prompt"]) for r in pr}
vk = {(r["id"], r["conversations"][0]["value"]) for r in va}
shared = {r["id"] for r in tr} & {r["id"] for r in va}
print(len(vk & pk), len(shared), sum(r["id"] in shared for r in va))  # 322 1 16
~~~

<a id="4-why-rouge-1-recall-alone-lies-and-how-paired-cider-catches-it"></a>

Metric choice matters just as much as split hygiene. **ROUGE-1** unigram recall checks only whether reference words appear anywhere in the output, so a hedged reply like `"yes or no"` ties `"yes"` at `1.0`. Pairing exact match with **CIDEr** (a consensus score that weights rarer domain terms higher via TF-IDF) exposes hedging immediately:

<div class="compare-pair">
<div class="compare-card is-negative">
<p class="compare-badge">ROUGE-1 UNIGRAM RECALL</p>
<p class="compare-title"><code>"yes or no"</code> ties <code>"yes"</code> (1.0)</p>
<p>Unigram recall gives full credit to hedged non-answers that merely contain the reference token.</p>
</div>
<div class="compare-card is-positive">
<p class="compare-badge">EXACT MATCH &amp; CIDEr</p>
<p class="compare-title">Penalizes hedging, weights specifics</p>
<p>Exact match rejects extra filler; TF-IDF CIDEr rewards rare domain terms over generic words.</p>
</div>
</div>

## What the split audit caught in LLaVA-GI {#applied-in-llava-gi}

LLaVA-GI was collaborative student–faculty dataset-QA research at Wenzhou-Kean University, pinned in the [LLaVA-GI repository](https://github.com/Lareina2441/LLaVA-GI/tree/a856fa5ee904fe345d1cbfdd9a33fa4b96b27e4a) (including the [training configuration](https://github.com/Lareina2441/LLaVA-GI/blob/a856fa5ee904fe345d1cbfdd9a33fa4b96b27e4a/README.md#3-model-training), `train.json`, `validation.json`, and `answer1.jsonl`). Text-overlap metrics measure dataset agreement strictly for non-clinical research and carry zero clinical validation. For a static audit of whether prompts actually reach `model.generate`, continue to [Chapter 2](blog-llava-gi-02-question-through-inference.html), or view the [LLaVA-GI brief](projects/llava-gi.html).

<a id="5-unseen-diagnostic-self-check-transfer-test"></a>

## What if the same frame appears in both splits with new questions? {#quick-unseen-self-check}

Endoscopy frame `A` appears in both training and validation splits, paired with different questions and answers in each split. What does exact row deduplication report, and what check catches the leak?

<details>
<summary>Check yourself</summary>
<p>Exact row deduplication reports zero duplicates because the question and answer strings differ. Intersect image IDs across splits next—and group frames by recording or patient whenever testing generalization to unseen procedures.</p>
</details>
