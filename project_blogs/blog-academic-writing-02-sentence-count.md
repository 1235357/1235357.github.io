---
title: "Why did the sentence count change when the draft stayed the same?"
category: "Agents & MCP"
domain: "academic-writing-diagnostics"
status: "published"
created: "2026-12-11"
updated: "2026-12-11"
source_type: "project-deep-dive"
metadata_version: "2.0"
tags:
  - Academic Writing
  - Python Diagnostics
  - LaTeX
  - Measurement
---

# Why did the sentence count change when the draft stayed the same?

A writing checker can report a different sentence count for the same file after an upgrade. Before revising the draft, ask which sentences each version actually counted. The writing guide's prose tool gives us a small example: an older default excluded all sentences shorter than four words. The published guide now keeps short sentences such as “Transfer was weak.” because they can carry the result that a reader needs to notice. [Earlier sentence filter](https://github.com/1235357/research-english-academic-paper-writing-guide/blob/036777d921b528f922df5fb74a6bdb07ec8aafbd/skills/research-english-academic-paper-writing-guide/scripts/measure_prose_rhythm.py#L98-L117) · [Current sentence filter](https://github.com/1235357/research-english-academic-paper-writing-guide/blob/ee478d93b3d9bee5979c0cd8e6163231b802b3e2/skills/research-english-academic-paper-writing-guide/scripts/measure_prose_rhythm.py#L98-L118)

## Run the same text through both versions

Save this invented example as example.tex. From a checkout of the writing guide, run the script once per linked revision on that same file outside the checkout, using `python skills/research-english-academic-paper-writing-guide/scripts/measure_prose_rhythm.py /path/to/example.tex`.

~~~tex
\begin{document}
\section{Related Work}
The model retrieves a candidate paragraph.
We keep the revision number.
The reviewer checks the quoted line.
A delayed source leaves the claim unresolved.
The report preserves that outcome.
Transfer was weak.
\end{document}
~~~

| Output | Earlier revision | Current revision |
| --- | ---: | ---: |
| Sentences counted | 5 | 6 |
| Mean sentence length, words | 5.8 | 5.3 |
| Standard deviation divided by mean | 0.129 | 0.234 |

The earlier script measures lengths 6, 5, 6, 7, and 5. The current script also measures the three-word final sentence. Both versions receive the same draft. The changed input to the calculation is the set of sentences the splitter keeps. A human review can now ask whether that short result is explained by the surrounding evidence. [Current calculation and reported fields](https://github.com/1235357/research-english-academic-paper-writing-guide/blob/ee478d93b3d9bee5979c0cd8e6163231b802b3e2/skills/research-english-academic-paper-writing-guide/scripts/measure_prose_rhythm.py#L121-L156)

## Check a different change in the measured text

A teammate compares the result from the original LaTeX file with a plain-text export from the PDF. The export places “Figure saved.” between two paragraphs. The latest script keeps two-word sentences. How would you tell whether the reported difference comes from the draft or the extraction?

<details class="chapter-note">
<summary>Check your reasoning</summary>
<p>Open the source and check whether “Figure saved.” belongs to a body paragraph or to a caption. The LaTeX input path filters figure and table blocks before splitting sentences. The plain-text input path uses the extracted text as supplied. Compare the same body text under the same revision and keep any real short conclusions. Then read the surrounding claims before deciding what to edit.</p>
</details>

[Inspect the LaTeX filter](https://github.com/1235357/research-english-academic-paper-writing-guide/blob/ee478d93b3d9bee5979c0cd8e6163231b802b3e2/skills/research-english-academic-paper-writing-guide/scripts/measure_prose_rhythm.py#L53-L95) · [Read the separate paper-title check](blog-academic-writing-skill.html)
