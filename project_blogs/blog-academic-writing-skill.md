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

A warning about the word `novel` can tell you that a title spends space on a vague claim. It cannot tell you whether the underlying method is new. The [writing guide's title checker](https://github.com/1235357/research-english-academic-paper-writing-guide/blob/ee478d93b3d9bee5979c0cd8e6163231b802b3e2/skills/research-english-academic-paper-writing-guide/scripts/check_title.py) provides a concrete way to see this boundary. Its rules inspect one title string at a time.

<a id="1-architecture-four-zero-dependency-diagnostic-passes-before-revision"></a>

## Run the actual check

From the writing guide repository, run the standard-library script on this example:

~~~console
python skills/research-english-academic-paper-writing-guide/scripts/check_title.py "A Novel Framework for Visual Question Answering"
~~~

The output counts seven words and reports one finding, `redundancy_signal: matched 'novel'`. The script does not read a manuscript or results table. A different title, `Compatible-Mass Decoding for Cross-Video Procedure Planning`, returns six words and no deterministic red flags. That second result tells you which strings the checker did not match. You still need to verify whether the wording identifies the method and task accurately.

<figure class="kunling-figure" id="academic-writing-skill-diagnostics-figure">
<div class="diagram-scroll-frame"><img src="figures/academic-writing-skill-diagnostics.svg" alt="The title checker reads one title, applies deterministic text rules, and prints its findings for an author to review separately against the manuscript." loading="eager" decoding="async"></div>
<figcaption><strong>Figure 1.</strong> The executable title check supplies a narrow finding. The author uses the manuscript and results table to decide whether a new title is accurate. <a href="figures/academic-writing-skill-diagnostics.svg">Open full-size SVG</a> · <a href="figures/academic-writing-skill-diagnostics.drawio">Editable Draw.io source</a></figcaption>
</figure>

<a id="2-worked-diagnostic-pass-from-draft-paragraph-to-evidence-bound-fix"></a>

## Trace a result back to its evidence

Suppose a draft says, “The method improves performance everywhere.” For OSEF, the public tables let you specify what changed and what was held constant. Across four matched comparisons on three native development benchmarks, compatible-mass decoding improved mean joint success by 2.40–6.79 percentage points without retraining. A separate NIV comparison changed the temporal reference and reversed the direction of the difference. Both observations belong in an explanation of scope. [OSEF v3](https://arxiv.org/abs/2607.29401v3) · [Walk through the tables](blog-osef-video-evidence.html)

<figure class="kunling-figure" id="academic-skill-diagnostic-pass-figure">
<div class="diagram-scroll-frame"><img src="figures/academic-skill-diagnostic-pass.svg" alt="Author checks an overbroad claim against the exact evaluated setting and checks whether a separate result limits that claim." loading="eager" decoding="async"></div>
<figcaption><strong>Figure 2.</strong> A manual revision example. Recheck the comparison, split, and reference definition before and after the edit. <a href="figures/academic-skill-diagnostic-pass.svg">Open full-size SVG</a> · <a href="figures/academic-skill-diagnostic-pass.drawio">Editable Draw.io source</a></figcaption>
</figure>

<a id="3-concrete-line-pinned-diagnostic-json-safe-latex-tokenization"></a>

## Keep the tool output separate from the editorial decision

<a id="integrating-diagnostics-into-an-agent-editing-loop"></a>

### Use the smallest tool that answers the question

| Question | Evidence to check |
| --- | --- |
| Does the title use a known filler word? | `check_title.py` reports the matching text rule. |
| Is the prose rhythm unusually uniform? | [The rhythm script](https://github.com/1235357/research-english-academic-paper-writing-guide/blob/ee478d93b3d9bee5979c0cd8e6163231b802b3e2/skills/research-english-academic-paper-writing-guide/scripts/measure_prose_rhythm.py) reports sentence-length statistics for the text it extracts. |
| Does a claim preserve the experimental comparison? | Read the original table, dataset split, metric, and relevant conditions. |
| Did the result survive a different reference convention? | Compare runs with documented reference definitions and review the change in result. |

<a id="4-honest-operational-boundaries-limits"></a>

## Review what the title checker cannot see

A title can pass every text rule and still name the wrong baseline or hide a limited evaluation setting. Review the paper's claim and the underlying table before accepting an edit. The repository credits Yu Jing for the course material and identifies the scripts as optional aids. [Project and attribution](https://github.com/1235357/research-english-academic-paper-writing-guide/blob/ee478d93b3d9bee5979c0cd8e6163231b802b3e2/README.md)

<a id="5-unseen-diagnostic-self-check-transfer-test"></a>

## Try a new revision

> A reviewer asks you to shorten “The method improved joint success on a matched development split, but the direction changed under a different temporal reference” to “The method consistently improved joint success.” Which part of the evidence would you check first?

<details>
<summary>Check yourself</summary>
<p>Follow the word “consistently” to the comparisons it would cover. The reference sensitivity result changes direction, so the shorter sentence expands the claim beyond the tested evidence. Keep the positive comparison and qualify its reference setting.</p>
</details>
