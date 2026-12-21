---
title: "What can a paper-title check actually tell you?"
category: "Agents & MCP"
domain: "academic-writing-diagnostics"
status: "published"
created: "2026-10-12"
updated: "2026-12-11"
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

Flagging `novel` proves a title wastes space on filler—not whether the method is actually new. Keep fast deterministic text checks strictly separate from evidence-bound editorial decisions.

<a id="1-architecture-four-zero-dependency-diagnostic-passes-before-revision"></a>
<a id="2-worked-diagnostic-pass-from-draft-paragraph-to-evidence-bound-fix"></a>

## Deterministic lint vs. evidence-bound revision

Run [check_title.py](https://github.com/1235357/research-english-academic-paper-writing-guide/blob/ee478d93b3d9bee5979c0cd8e6163231b802b3e2/skills/research-english-academic-paper-writing-guide/scripts/check_title.py) on one string:

~~~console
python skills/research-english-academic-paper-writing-guide/scripts/check_title.py "A Novel Framework for Visual Question Answering"
~~~

It prints `7 words` and `redundancy_signal: matched 'novel'`. `Compatible-Mass Decoding for Cross-Video Procedure Planning` prints `6 words` and zero red flags—confirming only clean tokens, never scientific accuracy.

<figure class="kunling-figure" id="academic-writing-skill-diagnostics-figure">
<div class="diagram-scroll-frame"><img src="figures/academic-writing-skill-diagnostics.svg" alt="Title checker runs text rules on one string; author separately audits manuscript claims." loading="eager" decoding="async"></div>
<figcaption><strong>Figure 1.</strong> Deterministic rules inspect one title string; matching claims to tables stays an author step. <a href="figures/academic-writing-skill-diagnostics.svg">SVG</a> · <a href="figures/academic-writing-skill-diagnostics.drawio">Draw.io</a></figcaption>
</figure>

<figure class="kunling-figure" id="academic-skill-diagnostic-pass-figure">
<div class="diagram-scroll-frame"><img src="figures/academic-skill-diagnostic-pass.svg" alt="Author compares overbroad draft claim against evaluated split and sensitivity reversal before editing." loading="eager" decoding="async"></div>
<figcaption><strong>Figure 2.</strong> Trace every quantitative claim to its evaluated split, baseline, and boundary reversal before revising. <a href="figures/academic-skill-diagnostic-pass.svg">SVG</a> · <a href="figures/academic-skill-diagnostic-pass.drawio">Draw.io</a></figcaption>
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

## Applied in Academic Writing Guide Skill

Zero-dependency helpers live in the [writing guide repo](https://github.com/1235357/research-english-academic-paper-writing-guide/blob/ee478d93b3d9bee5979c0cd8e6163231b802b3e2/README.md). Trace the OSEF claim in [OSEF v3](https://arxiv.org/abs/2607.29401v3) and its [walkthrough](blog-osef-video-evidence.html), or inspect parser drift in [Chapter 2](blog-academic-writing-02-sentence-count.html).

*Scope & attribution:* Optional deterministic aids crediting Yu Jing's course methodology; passing text rules never replaces checking experimental tables.

<a id="5-unseen-diagnostic-self-check-transfer-test"></a>

## Check yourself {#quick-unseen-self-check}

<div class="gz-callout is-verify">
<p class="gz-callout-title">Catch claim drift during compression</p>
<p>A reviewer suggests shortening <em>"improved on a matched split, but flipped under another temporal reference"</em> to <em>"consistently improved joint success."</em> What evidence should you check first?</p>
</div>

<details>
<summary>Check yourself</summary>
<p>Check every comparison implied by <em>"consistently."</em> Because the reference sensitivity run flips direction, the edit overstates tested evidence—keep the gain while qualifying its reference grid.</p>
</details>
