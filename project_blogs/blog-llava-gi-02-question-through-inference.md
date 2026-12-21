---
title: "LLaVA-GI: Did the model get the question?"
category: "Multimodal & Vision"
domain: "medical-vqa-research"
status: "published"
created: "2026-12-11"
updated: "2026-12-11"
source_type: "project-deep-dive"
metadata_version: "2.0"
tags:
  - LLaVA-GI
  - Vision-Language Models
  - Prompt Construction
  - Evaluation
---

# LLaVA-GI: Did the model get the question?

Two questions target one image—asking for its color and its shape. An evaluation CSV can display both questions cleanly even when the wrapper script never sent either prompt to the model.

A filled question column only proves what the outer script logged. Verify what actually reaches `model.generate`.

## Compare outer logging vs. actual model input

<div class="compare-pair">
<div class="compare-card is-negative">
<p class="compare-badge">BROKEN · batch_test.py → cli.py</p>
<p class="compare-title">Logs prompt without sending it</p>
<p>Copies the question to CSV but invokes <code>cli.py</code> with only the image flag and empty <code>stdin</code>; EOF exits before <code>model.generate</code> runs.</p>
</div>
<div class="compare-card is-positive">
<p class="compare-badge">VERIFIED · model_vqa.py</p>
<p class="compare-title">Binds prompt, token, and pixels</p>
<p>Reads JSONL prompts, injects the image token into the chat template, and passes tokenized text + pixels together to <code>model.generate</code>.</p>
</div>
</div>

## Handoff contract & dry-run check

Replace the model with a recording test double on a blue-circle image with two questions (*"What color?"*, *"What shape?"*):

| Field | Must reach `model.generate`? | Test-double assertion |
| --- | --- | --- |
| Prompt + image marker | Yes (distinct per row) | Two distinct rendered prompts, each with the image token. |
| Pixel tensor | Yes (row's image) | Matches expected preprocessed fixture pixels, not just filename. |
| Reference answer | **No** (scorer only) | Labels (`blue`, `circle`) never appear in the prompt. |

## Applied in LLaVA-GI

Compare [batch_test.py](https://github.com/Lareina2441/LLaVA-GI/blob/a856fa5ee904fe345d1cbfdd9a33fa4b96b27e4a/batch_test.py#L13-L33) and [cli.py](https://github.com/Lareina2441/LLaVA-GI/blob/a856fa5ee904fe345d1cbfdd9a33fa4b96b27e4a/llava/serve/cli.py#L67-L104) against the [eval command](https://github.com/Lareina2441/LLaVA-GI/blob/a856fa5ee904fe345d1cbfdd9a33fa4b96b27e4a/README.md#L263-L294) and [model_vqa.py](https://github.com/Lareina2441/LLaVA-GI/blob/a856fa5ee904fe345d1cbfdd9a33fa4b96b27e4a/llava/eval/model_vqa.py#L36-L81), then review the [split audit](blog-llava-gi.html) and [LLaVA-GI brief](projects/llava-gi.html).

*Scope & attribution:* Static code inspection of the pinned collaborative, non-clinical [LLaVA-GI repository](https://github.com/Lareina2441/LLaVA-GI/tree/a856fa5ee904fe345d1cbfdd9a33fa4b96b27e4a).

## Check yourself {#quick-unseen-self-check}

<div class="gz-callout is-verify">
<p class="gz-callout-title">Catch a silent image-loader bug</p>
<p>Two rows log distinct filenames, prompts, and image markers, yet the test double receives identical pixel arrays for two different fixture images. What check catches it?</p>
</div>

<details>
<summary>Check yourself</summary>
<p>Hash or compare the preprocessed pixel tensors passed to the test double against both fixture images. Filenames and prompt markers only check string metadata, whereas pixel inspection catches stale caches binding both calls to one image.</p>
</details>
