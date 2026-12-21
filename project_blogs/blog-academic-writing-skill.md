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

You run a lint script on a draft paper title—`"A Novel Framework for Visual Question Answering"`—and it flags `novel`. You delete the word, re-run the script, and every check turns green. All that green check actually proved is that the title dropped a filler adjective; it says nothing about whether the method is genuinely new or whether the abstract still overstates a result that flipped sign under a sensitivity check.

Keep fast deterministic text diagnostics strictly separate from evidence-bound editorial decisions.

<a id="1-architecture-four-zero-dependency-diagnostic-passes-before-revision"></a>
<a id="2-worked-diagnostic-pass-from-draft-paragraph-to-evidence-bound-fix"></a>

## Deterministic lint vs. evidence-bound revision

Try [check_title.py](https://github.com/1235357/research-english-academic-paper-writing-guide/blob/ee478d93b3d9bee5979c0cd8e6163231b802b3e2/skills/research-english-academic-paper-writing-guide/scripts/check_title.py) locally on one string with zero external packages:

~~~console
python skills/research-english-academic-paper-writing-guide/scripts/check_title.py "A Novel Framework for Visual Question Answering"
~~~

It reports `7 words` and `redundancy_signal: matched 'novel'`. Passing `"Compatible-Mass Decoding for Cross-Video Procedure Planning"` prints `6 words` and zero red flags—verifying clean surface tokens, never scientific validity.

Figure 1 draws that boundary cleanly: zero-dependency scripts inspect one title or paragraph for mechanical patterns, while matching quantitative claims back to tables stays an explicit human check.

<figure class="kunling-figure" id="academic-writing-skill-diagnostics-figure">
<div class="diagram-scroll-frame"><img src="figures/academic-writing-skill-diagnostics.svg" alt="Title checker runs text rules on one string; author separately audits manuscript claims." loading="eager" decoding="async"></div>
<figcaption><strong>Figure 1 — Surface lint versus claim audit.</strong> Deterministic rules inspect one title string; matching manuscript claims to experimental tables stays an author step. <a href="figures/academic-writing-skill-diagnostics.svg">SVG →</a> · <a href="figures/academic-writing-skill-diagnostics.drawio">Draw.io →</a></figcaption>
</figure>

Figure 2 walks through that second half on a concrete revision: before tightening a draft claim, trace it against the exact evaluated split, baseline, and any known sensitivity reversal so compression never turns a bounded finding into an unqualified promise.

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

## What breaks if you shorten a qualified finding to "consistently improved"? {#quick-unseen-self-check}

A reviewer suggests tightening *"improved on a matched split, but flipped under another temporal reference"* into *"consistently improved joint success."* What evidence should you check before accepting the edit?

<details>
<summary>Check yourself</summary>
<p>Check every comparison implied by <em>"consistently."</em> Because the temporal reference sensitivity run flips direction, the shorter wording overstates tested evidence—keep the reported gain while explicitly qualifying its reference grid.</p>
</details>
