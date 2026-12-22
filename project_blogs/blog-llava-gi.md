---
title: "LLaVA-GI: What counts as a held-out question?"
category: "Multimodal & Vision"
domain: "medical-vqa-research"
status: "published"
created: "2025-09-01"
updated: "2026-12-21"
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

Suppose I show you a picture and ask whether it has a black border. Tomorrow I show you the same picture and ask how many objects you see. The question is new. Would you count the picture as new too?

I ran into that distinction while checking the saved files from LLaVA-GI, a student and faculty project at Wenzhou-Kean University. The model answers questions about endoscopy images. I wanted to know how many questions in the evaluation came from images absent from training.

There were 322 questions. Every saved prediction matched a different question, yet **16 questions shared one image ID with the training set**. Here’s how both results can be true.

<a id="1-original-project-pipeline-authentic-sample-evaluation"></a>
<a id="2-system-functional-decomposition"></a>
<a id="3-worked-data-trace-from-endoscopy-pixels-to-visual-tokens"></a>

## Adapt the model with LoRA, then audit the saved splits {#visual-walkthrough-lora-adaptation-and-audit}

The team used LoRA, a technique that trains small sets of extra weights to adapt an existing model. In Figure 1, follow the loss curve. A falling curve tells us how well the model fit the training examples. Where would you look to find out whether the evaluation used fresh pictures?

<figure class="kunling-figure" id="llava-gi-authentic-figure">
<div class="diagram-scroll-frame"><img src="figures/llava-gi-authentic-pipeline-eval.png" alt="LLaVA-GI Kvasir-VQA example record, training loss curve, and sample predictions." loading="eager" decoding="async"></div>
<figcaption><strong>Figure 1 — Authentic Kvasir-VQA training artifacts.</strong> Example prompt record, training loss curve, and sample predictions; split disjointness is audited separately on the saved JSON files below.</figcaption>
</figure>

Follow the right side of Figure 2. For this check, you can leave the model turned off. You need the training records, the validation records and the saved predictions.

<figure class="kunling-figure" id="llava-gi-lora-pipeline-figure">
<div class="diagram-scroll-frame"><img src="figures/llava-gi-lora-pipeline.svg" alt="LLaVA-13B LoRA adaptation pipeline followed by output alignment and split auditing." loading="eager" decoding="async"></div>
<figcaption><strong>Figure 2 — LoRA training versus split auditing.</strong> Training adapts LLaVA-13B with LoRA; verifying generalization to unseen frames requires checking split IDs separately. <a href="figures/llava-gi-lora-pipeline.svg">SVG →</a> · <a href="figures/llava-gi-lora-pipeline.drawio">Draw.io →</a></figcaption>
</figure>

In Figure 3, notice where the question text drops out of the comparison. To find the right answer for a question, keep both the image ID and the question. To find a repeated picture, keep just the image ID.

<figure class="kunling-figure" id="llava-gi-lora-vqa-flow-figure">
<div class="diagram-scroll-frame"><img src="figures/llava-gi-lora-vqa-flow.svg" alt="Audit flow matching 322 outputs on composite keys and finding 1 shared image covering 16 validation rows." loading="eager" decoding="async"></div>
<figcaption><strong>Figure 3 — Composite-key join and image-ID intersection.</strong> Composite <code>(image_id, prompt)</code> keys match <code>322/322</code> outputs; train–val image intersection exposes 1 shared frame (16 rows). <a href="figures/llava-gi-lora-vqa-flow.svg">SVG →</a> · <a href="figures/llava-gi-lora-vqa-flow.drawio">Draw.io →</a></figcaption>
</figure>

## Reproduce the counts

Download [the exact project snapshot](https://github.com/Lareina2441/LLaVA-GI/archive/a856fa5ee904fe345d1cbfdd9a33fa4b96b27e4a.zip), unzip it and run this Python 3 script from the folder containing `data`. Both splits use the filename `dataset.json` in different folders.

~~~python
from pathlib import Path
import json

data = Path("data")
def rows(split):
    return json.loads((data / split / "dataset.json").read_text(encoding="utf-8"))

train, valid = rows("train"), rows("validation")
lines = (data / "validation" / "answer1.jsonl").read_text(encoding="utf-8")
answers = [json.loads(line) for line in lines.splitlines() if line.strip()]

def key(row):
    return row["id"], row["conversations"][0]["value"]

def triple(row):
    return (*key(row), row["conversations"][1]["value"])

expected = {key(r) for r in valid}
actual = {(r["question_id"], r["prompt"]) for r in answers}
assert len(valid) == len(expected) == len(answers) == len(actual)
assert expected == actual
images = {r["id"] for r in valid}
shared = images & {r["id"] for r in train}
copies = {triple(r) for r in train} & {triple(r) for r in valid}
print(len(expected), len(images), len(copies))
print(len(shared), sum(r["id"] in shared for r in valid))
~~~

The first line prints `322 19 0`. There are 322 distinct questions paired with image IDs, spread across 19 image IDs. Zero complete image, question and answer triples repeat across the two files. The assertions also check that a duplicate prediction cannot hide a missing one.

The second line prints `1 16`. One image ID occurs in both files. It accounts for 16 validation questions. Excluding it leaves **306 questions across 18 image IDs** for a separate score. These counts alone cannot tell us whether the model memorized anything or how much its score would change.

<a id="4-why-rouge-1-recall-alone-lies-and-how-paired-cider-catches-it"></a>

## Would you give “yes or no” full credit?

For a reference answer of “yes”, count the reference words that appear in “yes or no”. You found one out of one. That gives full credit under ROUGE-1 recall even though the reader still needs an answer.

<div class="compare-pair">
<div class="compare-card is-negative">
<p class="compare-badge">ROUGE-1 UNIGRAM RECALL</p>
<p class="compare-title"><code>"yes or no"</code> ties <code>"yes"</code> (1.0)</p>
<p>Unigram recall gives full credit to hedged non-answers that merely contain the reference token.</p>
</div>
<div class="compare-card is-positive">
<p class="compare-badge">EXACT MATCH</p>
<p class="compare-title">Only “yes” passes</p>
<p>A strict comparison rejects “yes or no”. It also rejects “Yes.” unless you normalize case and punctuation first.</p>
</div>
</div>

## Choosing a score for the question {#applied-in-llava-gi}

For a yes/no task I’d decide which spellings count before scoring, then inspect ambiguous answers separately. For longer descriptions, the project also discusses CIDEr, which compares word sequences with reference descriptions. Neither score establishes clinical accuracy.

[See the project and training settings](https://github.com/Lareina2441/LLaVA-GI/tree/a856fa5ee904fe345d1cbfdd9a33fa4b96b27e4a). [Chapter 2](blog-llava-gi-02-question-through-inference.html) follows a question into the model call. [Project overview](projects/llava-gi.html)

<a id="5-unseen-diagnostic-self-check-transfer-test"></a>

## Try changing the image ID {#quick-unseen-self-check}

Suppose someone saves an identical copy of a training image under a new ID in validation. What would the second line print if that were the only overlap?

<details>
<summary>Check your prediction</summary>
<p>It would print <code>0 0</code>. To catch a renamed copy, compare the decoded pixels. To test whether the model handles an entirely new recording, keep all frames from each recording together when splitting the data.</p>
</details>
