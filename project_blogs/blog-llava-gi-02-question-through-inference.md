---
title: "LLaVA-GI: Did the model get the question?"
category: "Multimodal & Vision"
domain: "medical-vqa-research"
status: "published"
created: "2026-12-11"
updated: "2026-12-21"
source_type: "project-deep-dive"
metadata_version: "2.0"
tags:
  - LLaVA-GI
  - Vision-Language Models
  - Prompt Construction
  - Evaluation
---

# LLaVA-GI: Did the model get the question?

Imagine a blue circle and two questions. What color is it? What shape is it? If both questions appear in a results file, how many times did the model see them?

I tried to answer that by tracing one question through the LLaVA-GI code. I found two separate places where the trip could end. The first surprised me because it had nothing to do with images.

## What static inspection found in LLaVA-GI {#applied-in-llava-gi}

In [the batch script](https://github.com/Lareina2441/LLaVA-GI/blob/a856fa5ee904fe345d1cbfdd9a33fa4b96b27e4a/batch_test.py#L13-L38), look at the first three items in the command list.

```python
["CUDA_VISIBLE_DEVICES=0", "python", "-m"]
```

In a shell, the first item can set a GPU preference. Here Python hands the list to `subprocess.run` without a shell. It looks for a program literally called `CUDA_VISIBLE_DEVICES=0`. On a typical machine that raises `FileNotFoundError` before the script can write the CSV.

Now suppose we move that setting into the child process environment and put Python first. Where does the question go?

The script reads it into a variable called `question` and later copies it into the results row. The command passes the image path but leaves out the question. [The interactive program](https://github.com/Lareina2441/LLaVA-GI/blob/a856fa5ee904fe345d1cbfdd9a33fa4b96b27e4a/llava/serve/cli.py#L67-L104) calls `input()`. It can wait for someone to type or exit if the input stream has ended. Neither path automatically supplies the question from the row.

## Try it with two questions and no GPU

This small Python program replaces the model with a child process that echoes what it reads. I deliberately give it an empty stream on the first pass so the exercise never waits for keyboard input. Predict what each column will contain.

```python
import subprocess
import sys

echo = [sys.executable, "-c", "import sys; print(sys.stdin.readline().strip())"]
for question in ["What color?", "What shape?"]:
    for sent in ["", question]:
        result = subprocess.run(
            echo, input=sent, text=True, capture_output=True, check=True
        )
        print(question, "->", repr(result.stdout.strip()))
```

```text
What color? -> ''
What color? -> 'What color?'
What shape? -> ''
What shape? -> 'What shape?'
```

The left column stays filled even when the child reads nothing. That is why I would check the receiving end before scoring a single answer.

## Where to look in a real model call

[The separate batch evaluator](https://github.com/Lareina2441/LLaVA-GI/blob/a856fa5ee904fe345d1cbfdd9a33fa4b96b27e4a/llava/eval/model_vqa.py#L36-L81) reads the question from each record’s `text` field. It inserts an image marker into the conversation, converts the prompt into token IDs and prepares the image as a grid of numbers. Follow `input_ids` and `images` into `model.generate`.

For the blue circle, I would record those two inputs just before generation. The question tokens should change between calls. The image values should stay the same. Keep the expected answers, blue and circle, with the scorer so the model cannot read them in the prompt.

This code review explains what to inspect in a new run. It cannot identify which script produced an existing spreadsheet. [Chapter 1](blog-llava-gi.html) asks a different question about saved results. Did the evaluation reuse training images?

## What if the question stays the same? {#quick-unseen-self-check}

Ask “What color?” twice, first with a blue circle and then with a red one. The filenames differ. Both calls receive identical image values. What would you compare before blaming the model?

<details>
<summary>Check your prediction</summary>
<p>Prepare each image separately with the same preprocessing settings. First confirm that the two prepared images still differ. Then compare each one with the values recorded at generation. If the second call still contains the blue circle, trace the loader and its cache. If preprocessing already made the images identical, start there instead.</p>
</details>

[Return to the LLaVA-GI project](projects/llava-gi.html)
