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

A prose checker reports a different sentence count and rhythm score after an upgrade on an unchanged draft. Before editing text, verify which units the parser kept.

## Compare the two splitter filters

<div class="compare-pair">
<div class="compare-card is-negative">
<p class="compare-badge">EARLIER (&gt;= 4 WORDS)</p>
<p class="compare-title">Drops short findings</p>
<p>Discards <em>"Transfer was weak."</em>, counting 5 sentences and flattening variance.</p>
</div>
<div class="compare-card is-positive">
<p class="compare-badge">CURRENT FILTER</p>
<p class="compare-title">Keeps short claims</p>
<p>Retains 3-word conclusions so length variance reflects real pacing.</p>
</div>
</div>

## Minimal reproducible LaTeX diff

Run `python skills/research-english-academic-paper-writing-guide/scripts/measure_prose_rhythm.py example.tex` on this fixture:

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

| Metric | Earlier (`>=4`w) | Current |
| --- | ---: | ---: |
| Sentences | 5 (`6,5,6,7,5`) | 6 (`+3`w) |
| Mean words | 5.8 | 5.3 |
| Std / mean (CV) | 0.129 | 0.234 |

## Applied in Academic Writing Guide Skill

Inspect the [earlier filter](https://github.com/1235357/research-english-academic-paper-writing-guide/blob/036777d921b528f922df5fb74a6bdb07ec8aafbd/skills/research-english-academic-paper-writing-guide/scripts/measure_prose_rhythm.py#L98-L117), [current filter](https://github.com/1235357/research-english-academic-paper-writing-guide/blob/ee478d93b3d9bee5979c0cd8e6163231b802b3e2/skills/research-english-academic-paper-writing-guide/scripts/measure_prose_rhythm.py#L98-L118), [LaTeX filter](https://github.com/1235357/research-english-academic-paper-writing-guide/blob/ee478d93b3d9bee5979c0cd8e6163231b802b3e2/skills/research-english-academic-paper-writing-guide/scripts/measure_prose_rhythm.py#L53-L95), [reported fields](https://github.com/1235357/research-english-academic-paper-writing-guide/blob/ee478d93b3d9bee5979c0cd8e6163231b802b3e2/skills/research-english-academic-paper-writing-guide/scripts/measure_prose_rhythm.py#L121-L156), and [Chapter 1](blog-academic-writing-skill.html).

*Scope & attribution:* Replay of two pinned commits on an invented fixture; rhythm numbers guide inspection rather than dictating edits.

## Check yourself {#quick-unseen-self-check}

<div class="gz-callout is-verify">
<p class="gz-callout-title">Separate extraction from body prose</p>
<p>A PDF export inserts <em>"Figure saved."</em> between paragraphs, shifting counts vs. <code>.tex</code> under the current script. How do you diagnose it?</p>
</div>

<details>
<summary>Check yourself</summary>
<p>Check whether <em>"Figure saved."</em> is a caption in <code>.tex</code>. The LaTeX path strips figure blocks before splitting, whereas plain text counts every line—compare identical body text under one revision.</p>
</details>
