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

Two questions target the same fixture image—one asks for its color and the other asks for its shape. You open the saved evaluation spreadsheet and both questions sit neatly in their prompt column, yet the wrapper script never actually passed either question to the vision-language model.

A populated prompt column proves only what the outer loop wrote to disk. Always verify what actually enters `model.generate`.

## Compare outer logging vs. actual model input

Static inspection of the pinned LLaVA-GI scripts reveals how easily a broken subprocess wrapper can look like a completed batch run alongside a working evaluator:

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

Swap out the heavy 13B checkpoint for a tiny recording test double on one synthetic blue-circle image paired with two questions (*"What color?"*, *"What shape?"*):

| Field | Must reach `model.generate`? | Test-double assertion |
| --- | --- | --- |
| Prompt + image marker | Yes (distinct per row) | Two distinct rendered prompts, each with the image token. |
| Pixel tensor | Yes (row's image) | Matches expected preprocessed fixture pixels, not just filename. |
| Reference answer | **No** (scorer only) | Labels (`blue`, `circle`) never appear in the prompt. |

You can assert all three handoff invariants locally without a GPU in eight lines of Python:

```python
seen = []
def fake_generate(prompt_text: str, pixel_bytes: bytes) -> str:
    seen.append((prompt_text, pixel_bytes))
    return "stub"

# After running two rows ("What color?", "What shape?") on one fixture image:
assert len({p for p, _ in seen}) == 2 and all("<image>" in p for p, _ in seen)
assert all("blue" not in p and "circle" not in p for p, _ in seen)
```

## What static inspection found in LLaVA-GI {#applied-in-llava-gi}

In our static code audit of the collaborative, non-clinical [LLaVA-GI repository](https://github.com/Lareina2441/LLaVA-GI/tree/a856fa5ee904fe345d1cbfdd9a33fa4b96b27e4a), comparing [batch_test.py](https://github.com/Lareina2441/LLaVA-GI/blob/a856fa5ee904fe345d1cbfdd9a33fa4b96b27e4a/batch_test.py#L13-L33) and [cli.py](https://github.com/Lareina2441/LLaVA-GI/blob/a856fa5ee904fe345d1cbfdd9a33fa4b96b27e4a/llava/serve/cli.py#L67-L104) against the working [model_vqa.py](https://github.com/Lareina2441/LLaVA-GI/blob/a856fa5ee904fe345d1cbfdd9a33fa4b96b27e4a/llava/eval/model_vqa.py#L36-L81) evaluation script showed why dry-run handoff tests belong in every VQA pipeline before spending GPU hours. For the split-leakage audit on the saved Kvasir-VQA outputs, see [Chapter 1](blog-llava-gi.html) or the [LLaVA-GI brief](projects/llava-gi.html).

## How do you catch two rows silently sharing one cached image? {#quick-unseen-self-check}

Two evaluation rows log distinct image filenames, distinct questions, and valid image markers, yet the recording test double receives identical pixel arrays for two different fixture images. What check catches that silent bug?

<details>
<summary>Check yourself</summary>
<p>Hash or compare the preprocessed pixel tensors passed into the test double against both fixture images. Filenames and prompt markers only validate string metadata, whereas pixel inspection catches stale loader caches binding both calls to one image.</p>
</details>
