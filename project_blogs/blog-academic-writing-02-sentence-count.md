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

You upgrade a prose-rhythm checker, re-run it on an untouched manuscript draft, and suddenly the sentence count jumps from `5` to `6` while sentence-length variability nearly doubles (`0.129` to `0.234`). Nothing in your paper changed—the upgraded parser stopped discarding short three-word findings like *"Transfer was weak."*

Before rewriting prose to chase a diagnostic number, check which text units the parser actually kept.

## Compare the two splitter filters

Dropping short sentences hides punchy conclusions and makes pacing look flatter than readers experience:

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

Save this invented six-sentence `.tex` fixture as `example.tex` and run `python skills/research-english-academic-paper-writing-guide/scripts/measure_prose_rhythm.py example.tex`:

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

Measuring spread via the coefficient of variation (`CV = standard deviation / mean`) across both pinned commits produces two different profiles for the exact same file:

| Metric | Earlier (`>=4`w) | Current |
| --- | ---: | ---: |
| Sentences | 5 (`6,5,6,7,5`) | 6 (`+3`w) |
| Mean words | 5.8 | 5.3 |
| Std / mean (CV) | 0.129 | 0.234 |

## What changed inside the prose-rhythm splitter {#applied-in-academic-writing-guide-skill}

Comparing the [earlier sentence filter](https://github.com/1235357/research-english-academic-paper-writing-guide/blob/036777d921b528f922df5fb74a6bdb07ec8aafbd/skills/research-english-academic-paper-writing-guide/scripts/measure_prose_rhythm.py#L98-L117) against the [current splitter and LaTeX stripper](https://github.com/1235357/research-english-academic-paper-writing-guide/blob/ee478d93b3d9bee5979c0cd8e6163231b802b3e2/skills/research-english-academic-paper-writing-guide/scripts/measure_prose_rhythm.py#L53-L118) shows how a single minimum-word threshold shifts summary metrics without touching a single word of the manuscript. Rhythm statistics guide inspection rather than dictating edits—for how deterministic text rules stay separate from scientific claim verification, see [Chapter 1](blog-academic-writing-skill.html).

## Why did a PDF export shift the sentence count against the source file? {#quick-unseen-self-check}

Exporting a draft to PDF inserts the standalone caption *"Figure saved."* between two paragraphs, changing sentence counts compared with `.tex` under the current script. How do you diagnose the discrepancy?

<details>
<summary>Check yourself</summary>
<p>Check whether <em>"Figure saved."</em> lives inside a figure block in <code>.tex</code>. The LaTeX path strips figure environments before splitting sentences, whereas plain-text PDF extraction counts every line—always compare identical body text under one script revision.</p>
</details>
