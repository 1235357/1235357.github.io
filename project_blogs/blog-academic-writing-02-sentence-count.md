---
title: "Why did the sentence count change when the draft stayed the same?"
category: "Agents & MCP"
domain: "academic-writing-diagnostics"
status: "published"
created: "2026-12-11"
updated: "2026-12-21"
source_type: "project-deep-dive"
metadata_version: "2.0"
tags:
  - Academic Writing
  - Python Diagnostics
  - LaTeX
  - Measurement
---

# Why did the sentence count change when the draft stayed the same?

I ran two versions of a writing tool on the same six sentences. One counted five. Before looking at the code, can you spot the sentence it skipped?

## Read the draft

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

## Count the words in the last line

“Transfer was weak.” has a subject, a verb and a finding. It has only three words. The earlier script kept a sentence if splitting it on whitespace produced at least four pieces. The later script lowered that minimum to one.

I saved the example as `example.tex` and ran the same command in each revision of the writing guide.

~~~sh
python skills/research-english-academic-paper-writing-guide/scripts/measure_prose_rhythm.py example.tex
~~~

| What the script measured | Earlier revision | Later revision |
| --- | --- | --- |
| Words in each sentence | 6, 5, 6, 7, 5 | 6, 5, 6, 7, 5, 3 |
| Mean length in words | 5.8 | 5.3 |
| Relative spread (CV) | 0.129 | 0.234 |

The last line pulls the average down and puts one observation farther from the average. Both changes raise the coefficient of variation (CV), which divides the population standard deviation by the mean. A reader sees exactly the same paragraph in both runs.

## Which comparison would I trust? {#applied-in-academic-writing-guide-skill}

To check whether an edit changed the rhythm of a paper, I would run both drafts through the same script and compare the sentences it kept. Here I did the reverse. I held the draft fixed to test the tool.

Compare the [earlier sentence filter](https://github.com/1235357/research-english-academic-paper-writing-guide/blob/036777d921b528f922df5fb74a6bdb07ec8aafbd/skills/research-english-academic-paper-writing-guide/scripts/measure_prose_rhythm.py#L98-L117) against the [later splitter](https://github.com/1235357/research-english-academic-paper-writing-guide/blob/ee478d93b3d9bee5979c0cd8e6163231b802b3e2/skills/research-english-academic-paper-writing-guide/scripts/measure_prose_rhythm.py#L53-L118). Search for `min_words` in each. [Chapter 1](blog-academic-writing-skill.html) looks at a different question. What can a text check tell us about the evidence behind a claim?

## Try changing one word {#quick-unseen-self-check}

Replace the last sentence with “Transfer was surprisingly weak.” Predict the two counts before running the scripts again.

<details>
<summary>Check the counts</summary>
<p>Both count six. The last sentence now meets the four-word minimum. A single adverb changed what the older script could see. Would you keep “surprisingly” in the paper? That depends on whether you can explain what result you expected.</p>
</details>
