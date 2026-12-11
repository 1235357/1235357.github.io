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

A model receives an endoscopy image and the question “Is there a green/black box artifact?” The expected dataset answer is short. To learn from the response, you first have to know which image and question produced it, then decide what the split tests. The public LLaVA-GI collaborator repository contains the training configuration, example outputs, and saved question and answer files. This is collaborative student–faculty work at Wenzhou-Kean University. The scope here is dataset question answering. [Public project source](https://github.com/Lareina2441/LLaVA-GI/tree/a856fa5ee904fe345d1cbfdd9a33fa4b96b27e4a)

<a id="1-original-project-pipeline-authentic-sample-evaluation"></a>

## Follow an example from the public project

Start at the question and reference answer in Figure 1. Each prepared record pairs an image ID with a question and an answer. A single image can have multiple questions about it. That detail affects both the output join and the separation between training and validation.

<figure class="kunling-figure" id="llava-gi-authentic-figure">
<div class="diagram-scroll-frame"><img src="figures/llava-gi-authentic-pipeline-eval.png" alt="The original project visual includes a question and answer record, a training-loss plot, and displayed examples from the question-answering workflow." loading="eager" decoding="async"></div>
<figcaption><strong>Figure 1.</strong> Original project material. Individual examples show the format of the task and answer. The split and matching audit below describes the saved files directly.</figcaption>
</figure>

<a id="2-system-functional-decomposition"></a>

## Compare what changed in training

The project documents an adaptation of LLaVA v1.5 13B using low-rank adapters. Its example configuration enables LoRA with rank 128 and alpha 256, and specifies a two-layer multimodal projector and a separate projector learning rate. The configuration names the upstream LLaVA checkpoint. The collaborator repository links the merged adaptation weights. The configuration helps a reader understand the adaptation choices. It does not report a complete benchmark or deployment evaluation. [Training configuration](https://github.com/Lareina2441/LLaVA-GI/blob/a856fa5ee904fe345d1cbfdd9a33fa4b96b27e4a/README.md#3-model-training)

<figure class="kunling-figure" id="llava-gi-lora-pipeline-figure">
<div class="diagram-scroll-frame"><img src="figures/llava-gi-lora-pipeline.svg" alt="Diagram shows source image and question records, base checkpoint and LoRA configuration, followed by matching and auditing saved outputs." loading="eager" decoding="async"></div>
<figcaption><strong>Figure 2.</strong> The model can be adapted using the documented configuration. Whether the evaluation tests unfamiliar images requires a separate check of the saved split files. <a href="figures/llava-gi-lora-pipeline.svg">Open full-size SVG</a> · <a href="figures/llava-gi-lora-pipeline.drawio">Editable Draw.io source</a></figcaption>
</figure>

| What we can check | What the project provides |
| --- | --- |
| Training inputs | Image IDs and question–answer turns |
| Adaptation settings | Base checkpoint and documented LoRA parameters |
| Saved output alignment | Model response, image ID, and prompt used by the join |
| Evaluation scope | Train and validation image-ID sets, to audit before aggregating scores |

<a id="3-worked-data-trace-from-endoscopy-pixels-to-visual-tokens"></a>

## Join on the image and the question

The repository's example match uses an image ID and the question text together. An image-only join could attach an answer about one question to a different question about the same image. The public validation snapshot contains **322 question rows and 19 distinct image IDs**. Matching the saved predictions to the reference rows by image ID and exact prompt links **322 of 322 rows**, with one answer per key in this snapshot. [Validation records](https://github.com/Lareina2441/LLaVA-GI/blob/a856fa5ee904fe345d1cbfdd9a33fa4b96b27e4a/data/validation/dataset.json) · [Saved predictions](https://github.com/Lareina2441/LLaVA-GI/blob/a856fa5ee904fe345d1cbfdd9a33fa4b96b27e4a/data/validation/answer1.jsonl)

<figure class="kunling-figure" id="llava-gi-lora-vqa-flow-figure">
<div class="diagram-scroll-frame"><img src="figures/llava-gi-lora-vqa-flow.svg" alt="The audit first matches 322 outputs by image and question. It then compares image IDs across training and validation and finds one shared image ID for 16 validation rows." loading="eager" decoding="async"></div>
<figcaption><strong>Figure 3.</strong> The row join answers whether a prediction is attached to the right question. The image-ID intersection answers whether the public split separates source images. <a href="figures/llava-gi-lora-vqa-flow.svg">Open full-size SVG</a> · <a href="figures/llava-gi-lora-vqa-flow.drawio">Editable Draw.io source</a></figcaption>
</figure>

<a id="4-why-rouge-1-recall-alone-lies-and-how-paired-cider-catches-it"></a>

## Check what the split actually holds out

Compare the sets of image IDs from the saved training and validation files. This public snapshot has **one shared image ID**, which accounts for **16 validation question rows**. No exact image–question–answer tuple is present in both files. These observations are consistent: the same picture can appear with different questions. When the intended test is unfamiliar images, assign entire image IDs to a single split and report the disjointness check before interpreting scores. This audit describes the published data files at the pinned commit. [Training records](https://github.com/Lareina2441/LLaVA-GI/blob/a856fa5ee904fe345d1cbfdd9a33fa4b96b27e4a/data/train/dataset.json) · [Validation records](https://github.com/Lareina2441/LLaVA-GI/blob/a856fa5ee904fe345d1cbfdd9a33fa4b96b27e4a/data/validation/dataset.json)


Save the two split files as `train.json` and `validation.json`, and save the published predictions as `answers.jsonl`. The exported question rows put the human question first in `conversations`.

~~~python
import json
from pathlib import Path

train = json.loads(Path("train.json").read_text(encoding="utf-8"))
validation = json.loads(Path("validation.json").read_text(encoding="utf-8"))
predictions = [
    json.loads(line)
    for line in Path("answers.jsonl").read_text(encoding="utf-8").splitlines()
    if line.strip()
]

prediction_keys = {(row["question_id"], row["prompt"]) for row in predictions}
validation_keys = {
    (row["id"], row["conversations"][0]["value"])
    for row in validation
}
shared_ids = {row["id"] for row in train} & {row["id"] for row in validation}

print(len(validation_keys & prediction_keys))       # 322 matching keys
print(len(shared_ids))                              # 1 shared image ID
print(sum(row["id"] in shared_ids for row in validation))  # 16 rows
~~~

Word overlap answers a third question. In a teaching example with the one-word reference `yes`, both `yes` and `yes or no` have full unigram recall. Exact match or reviewing the answer category exposes the ambiguity. An overlap score measures text agreement with dataset references and carries no clinical validation.

<a id="5-unseen-diagnostic-self-check-transfer-test"></a>

## Check your understanding on another split

> Two question rows refer to frame A. One is used for training and the other for validation. The questions and answers differ. What will an exact row-duplicate check report, and what should you inspect next?

<details>
<summary>Check yourself</summary>
<p>The duplicate check can report no matching row. Compare image IDs across splits and consider grouping frames from the same recording when the evaluation is meant to test unfamiliar recordings. You can still have a complete prediction-to-question join in either situation.</p>
</details>
