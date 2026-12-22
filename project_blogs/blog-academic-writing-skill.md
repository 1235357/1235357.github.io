---
title: "What can a paper-title check actually tell you?"
category: "Agents & MCP"
domain: "academic-writing-diagnostics"
status: "published"
created: "2026-10-12"
updated: "2026-12-21"
source_type: "project-deep-dive"
metadata_version: "2.0"
tags:
  - Agent Skills
  - Academic Writing
  - Python Diagnostics
  - LaTeX
  - Evidence-Bound Revision
---

<a id="research-english-academic-paper-writing-skill-v475-zero-dependency-python-diagnostics-evidence-bound-revision"></a>

# What can a paper-title check actually tell you?

I gave my title checker a made-up title, *A Novel Framework for Visual Question Answering*. It flagged one word. I deleted it and the warning disappeared.

What did the second run tell me about the originality of the work? Try the same edit before reading on.

<a id="1-architecture-four-zero-dependency-diagnostic-passes-before-revision"></a>
<a id="2-worked-diagnostic-pass-from-draft-paragraph-to-evidence-bound-fix"></a>

## Change one word

Try [check_title.py](https://github.com/1235357/research-english-academic-paper-writing-guide/blob/ee478d93b3d9bee5979c0cd8e6163231b802b3e2/skills/research-english-academic-paper-writing-guide/scripts/check_title.py) locally on one string with zero external packages:

~~~console
python skills/research-english-academic-paper-writing-guide/scripts/check_title.py "A Novel Framework for Visual Question Answering"
~~~

The first run counts seven words and flags `novel`. Remove that word and run the command again. The script counts six words and finds no warning. It never reads the paper.

I find that useful when editing. Once I see a word like “novel,” I can ask a better question. What could a reader do with this method that they couldn’t do before?

<figure class="kunling-figure" id="academic-writing-skill-diagnostics-figure">
<div class="diagram-scroll-frame"><img src="figures/academic-writing-skill-diagnostics.svg" alt="Title checker runs text rules on one string; author separately audits manuscript claims." loading="eager" decoding="async"></div>
<figcaption><strong>Figure 1 — Surface lint versus claim audit.</strong> Deterministic rules inspect one title string; matching manuscript claims to experimental tables stays an author step. <a href="figures/academic-writing-skill-diagnostics.svg">SVG →</a> · <a href="figures/academic-writing-skill-diagnostics.drawio">Draw.io →</a></figcaption>
</figure>

## Can I say the method wins?

Here’s an example from my own work. In OSEF, a model picks a video, identifies a time interval and predicts a sequence of actions. To score the interval, we compare it with a reference segment. Imagine marking that segment on a timeline divided into 16 equal boxes. Moving its endpoints to box boundaries can change how much of it overlaps the prediction.

My co-authors and I kept the predictions fixed and rescored the same three-action NIV examples. We required the intersection of the intervals to cover at least half their union. We compared a method that pools compatible predictions with one that picks the single most likely prediction.

| How we marked the reference | Difference in joint success for pooling |
| --- | --- |
| Endpoints snapped to the 16-box grid | 2.40 percentage points ahead |
| Original continuous endpoints | 3.10 percentage points behind |

I’d write “Pooling led on the grid and fell behind with continuous timestamps.” The [original figure and scoring example](blog-osef-03-reference-sensitivity.html) show how a boundary can move a prediction across the cutoff.

<figure class="kunling-figure" id="academic-skill-diagnostic-pass-figure">
<div class="diagram-scroll-frame"><img src="figures/academic-skill-diagnostic-pass.svg" alt="Author compares overbroad draft claim against evaluated split and sensitivity reversal before editing." loading="eager" decoding="async"></div>
<figcaption><strong>Figure 2 — Evidence-bound revision pass.</strong> Trace every quantitative claim to its evaluated split, baseline, and boundary reversal before rewriting prose. <a href="figures/academic-skill-diagnostic-pass.svg">SVG →</a> · <a href="figures/academic-skill-diagnostic-pass.drawio">Draw.io →</a></figcaption>
</figure>

<a id="3-concrete-line-pinned-diagnostic-json-safe-latex-tokenization"></a>
<a id="integrating-diagnostics-into-an-agent-editing-loop"></a>

## Match each question to its evidence

| Writing question | Smallest valid check |
| --- | --- |
| Filler wording in title? | `check_title.py` deterministic string rules. |
| Uniform prose rhythm? | [measure_prose_rhythm.py](https://github.com/1235357/research-english-academic-paper-writing-guide/blob/ee478d93b3d9bee5979c0cd8e6163231b802b3e2/skills/research-english-academic-paper-writing-guide/scripts/measure_prose_rhythm.py) sentence-length stats. |
| Overbroad claim (*"improves everywhere"*)? | Pin exact table, split, metric (OSEF: `+2.40–6.79 pp` on 4 matched native pairs). |
| Survives another reference grid? | Report opposite-sign sensitivity (3-action NIV timestamp reversal). |

<a id="4-honest-operational-boundaries-limits"></a>

## How the writing skill separates linting from evidence {#applied-in-academic-writing-guide-skill}

These zero-dependency Python helpers live in the [research-english-academic-paper-writing-guide repository](https://github.com/1235357/research-english-academic-paper-writing-guide/blob/ee478d93b3d9bee5979c0cd8e6163231b802b3e2/README.md), building on Yu Jing's academic paper-writing course methodology as optional deterministic aids—passing text rules never replaces checking experimental tables. You can trace the OSEF claim above directly in [OSEF v3](https://arxiv.org/abs/2607.29401v3) and its [walkthrough](blog-osef-video-evidence.html), or see how a parser filter change alters sentence counts on an unchanged LaTeX draft in [Chapter 2](blog-academic-writing-02-sentence-count.html).

<a id="5-unseen-diagnostic-self-check-transfer-test"></a>

## Try the edit again {#quick-unseen-self-check}

A teammate suggests “Pooling consistently improved joint success on the 16-bin grid.” Does adding the grid condition settle the question?

<details>
<summary>Check yourself. Revisit the word “consistently”</summary>
<p>The grid condition identifies which row to read. That row gives one aggregate difference. To say the gain held across datasets or runs, you would need a result for each one. For this table, write “On three-action NIV with 16-bin references, pooling led by 2.40 percentage points.”</p>
</details>
