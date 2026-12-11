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

Two questions refer to the same picture. One asks for a color, and the other asks for a shape. An evaluation spreadsheet can show both questions in the right rows even if the script that ran the model never passed either question to it. The public LLaVA-GI team repository gives us two ways to trace that handoff. [LLaVA-GI team repository at the pinned revision](https://github.com/Lareina2441/LLaVA-GI/tree/a856fa5ee904fe345d1cbfdd9a33fa4b96b27e4a)

## Read what goes into the program

The repository's `batch_test.py` reads the question and expected answer from the example. It gives the image filename to an interactive command and copies the question into the results row. The command gets no question argument, and the call to `subprocess.run` supplies no question on standard input. Follow the interactive command into `llava/serve/cli.py` and you can see that it waits for a line of input. It leaves the loop on a blank line or end of input before the generation call. A filled question column therefore tells you what the outer script saved. To establish what the model received, inspect what the child process actually reads. This is a reading of the checked-in code. [Batch wrapper](https://github.com/Lareina2441/LLaVA-GI/blob/a856fa5ee904fe345d1cbfdd9a33fa4b96b27e4a/batch_test.py#L13-L33) · [Interactive input and generation](https://github.com/Lareina2441/LLaVA-GI/blob/a856fa5ee904fe345d1cbfdd9a33fa4b96b27e4a/llava/serve/cli.py#L67-L104)

## Follow a question through the evaluation path

The documented evaluation route exports a question ID, image filename and question text to a file with one JSON record per line. The reference answer stays in the data used later for scoring. The evaluation script reads each question, inserts an image marker into the chat template, and passes the tokenized prompt and processed image together to `model.generate`. It records the original question text in the answer row. The rendered chat prompt has additional context, including the image marker and the template's roles. [Question export and evaluation command](https://github.com/Lareina2441/LLaVA-GI/blob/a856fa5ee904fe345d1cbfdd9a33fa4b96b27e4a/README.md#L263-L294) · [Prompt construction, generation, and answer record](https://github.com/Lareina2441/LLaVA-GI/blob/a856fa5ee904fe345d1cbfdd9a33fa4b96b27e4a/llava/eval/model_vqa.py#L36-L81)

Try a dry run with a drawing of a blue circle. Prepare two questions for the same image, “What color is it?” and “What shape is it?” Replace the model with a test double that records the request it receives. You should see two different question payloads, the image attached to both, and neither reference answer appended. Keep the reference labels `blue` and `circle` in the scorer's fixtures. This dry run checks the handoff without having to interpret a model's answers.

## Test a different failure

Both rows of a new test carry the correct question text and the correct image filename. The test double sees two distinct questions and an image marker in each prompt, but it receives the same image pixels in both calls. The requests were supposed to load two different fixture images. Which check would catch the problem?

<details class="chapter-note">
<summary>Check your reasoning</summary>
<p>Have the test double compare the pixels passed to it with the two expected fixture images, using a known preprocessing path. The saved filenames and image markers show that image references were present. Inspecting the actual image inputs catches the case where a loader or cache binds both requests to one picture.</p>
</details>

This walkthrough inspects public code from a collaborative, non-clinical research project. For the next step, follow the saved outputs through the separate join and split audit. [Read the LLaVA-GI data and evaluation audit](blog-llava-gi.html)
