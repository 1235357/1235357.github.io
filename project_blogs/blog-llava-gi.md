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

One endoscopy image often spawns a dozen short VQA questions (*"Is there a green/black box artifact?"*). Joining outputs on image ID alone attaches answers to the wrong prompt; deduplicating only exact `(image, Q, A)` triples lets the same frame leak across train and validation.

Before trusting any score, verify three things: composite-key alignment, image-ID split disjointness, and metrics that penalize verbose hedging.

<a id="1-original-project-pipeline-authentic-sample-evaluation"></a>
<a id="2-system-functional-decomposition"></a>
<a id="3-worked-data-trace-from-endoscopy-pixels-to-visual-tokens"></a>

## Visual walkthrough: LoRA adaptation and audit

LLaVA-GI adapts LLaVA v1.5 13B with LoRA (`r = 128`, `alpha = 256`) and a two-layer multimodal projector.

<figure class="kunling-figure" id="llava-gi-authentic-figure">
<div class="diagram-scroll-frame"><img src="figures/llava-gi-authentic-pipeline-eval.png" alt="LLaVA-GI Kvasir-VQA example record, training loss curve, and sample predictions." loading="eager" decoding="async"></div>
<figcaption><strong>Figure 1.</strong> Authentic project artifact showing Kvasir-VQA format and training loss; split disjointness is audited directly on the saved JSON files below.</figcaption>
</figure>

<figure class="kunling-figure" id="llava-gi-lora-pipeline-figure">
<div class="diagram-scroll-frame"><img src="figures/llava-gi-lora-pipeline.svg" alt="LLaVA-13B LoRA adaptation pipeline followed by output alignment and split auditing." loading="eager" decoding="async"></div>
<figcaption><strong>Figure 2.</strong> Training adapts LLaVA-13B via LoRA; testing unseen images requires auditing split IDs separately. <a href="figures/llava-gi-lora-pipeline.svg">SVG</a> · <a href="figures/llava-gi-lora-pipeline.drawio">Draw.io</a></figcaption>
</figure>

<figure class="kunling-figure" id="llava-gi-lora-vqa-flow-figure">
<div class="diagram-scroll-frame"><img src="figures/llava-gi-lora-vqa-flow.svg" alt="Audit flow matching 322 outputs on composite keys and finding 1 shared image covering 16 validation rows." loading="eager" decoding="async"></div>
<figcaption><strong>Figure 3.</strong> Composite <code>(image_id, prompt)</code> keys match <code>322/322</code> outputs; train–val image intersection exposes 1 shared image (16 rows). <a href="figures/llava-gi-lora-vqa-flow.svg">SVG</a> · <a href="figures/llava-gi-lora-vqa-flow.drawio">Draw.io</a></figcaption>
</figure>

## Split audit and ROUGE-1 vs. CIDEr

In the pinned snapshot (`322` validation questions across `19` images), composite keys align `322/322` rows, yet `1` image ID leaks across splits:

| Audit check | Observed count | Takeaway |
| --- | --- | --- |
| Composite join `(id, prompt)` | `322 / 322` (`19` images) | Every prediction binds to its exact question. |
| Exact `(image, Q, A)` dedup | `0` duplicates | Misses shared frames asked new questions. |
| Image-ID intersection | `1` shared ID (`16` rows) | Assign whole image IDs to one split. |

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

## Applied in LLaVA-GI

Inspect the pinned [LLaVA-GI repository](https://github.com/Lareina2441/LLaVA-GI/tree/a856fa5ee904fe345d1cbfdd9a33fa4b96b27e4a) ([training config](https://github.com/Lareina2441/LLaVA-GI/blob/a856fa5ee904fe345d1cbfdd9a33fa4b96b27e4a/README.md#3-model-training), plus train/validation JSON and `answer1.jsonl` in the repo), the [LLaVA-GI brief](projects/llava-gi.html), and [Chapter 2 inference trace](blog-llava-gi-02-question-through-inference.html).

*Scope & attribution:* Collaborative student–faculty dataset-QA research at Wenzhou-Kean University; text-overlap metrics measure dataset agreement only and carry zero clinical validation.

<a id="5-unseen-diagnostic-self-check-transfer-test"></a>

## Check yourself {#quick-unseen-self-check}

<div class="gz-callout is-verify">
<p class="gz-callout-title">Catch split leakage beyond exact duplicates</p>
<p>Frame <code>A</code> appears in train and validation with different questions and answers. What does exact row deduplication report, and what should you check next?</p>
</div>

<details>
<summary>Check yourself</summary>
<p>Exact row deduplication reports zero duplicates because the Q&amp;A strings differ. Intersect image IDs across splits next—and group frames by recording or patient whenever testing generalization to unseen procedures.</p>
</details>
