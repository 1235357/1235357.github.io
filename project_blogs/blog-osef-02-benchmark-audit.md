---
title: "OSEF: Which videos belong in the ranking?"
category: "Multimodal & Vision"
domain: "video-procedure-planning"
status: "published"
created: "2026-12-11"
updated: "2026-12-11"
source_type: "research-paper-walkthrough"
metadata_version: "2"
tags:
  - OSEF
  - CVSPP
  - Benchmark Audit
  - Evaluation Design
  - Dataset Splits
---

# OSEF: Which videos belong in the ranking?

An inventory of **25,750 eligible videos** sounds decisive until you inspect its labels. Only **9,986 videos** carry native procedure annotations; the rest come from caption conversions or overlapping splits where models score well without grounding actions in video.

Audit three quantities before ranking any planner: native label coverage, exact query–plan split overlap, and whether a blind training-majority plan matches the learned model.

## Read the two scales in Figure 2

One recording generates multiple three-action windows, so video counts and window counts measure different populations.

<figure class="kunling-figure" id="osef-benchmark-audit-fig2">
<div class="diagram-scroll-frame"><a href="figures/osef-paper-fig2-benchmark-audit.png"><img src="figures/osef-paper-fig2-benchmark-audit.png" alt="OSEF Figure 2: Native query screening and census of 25,750 videos and 192,493 windows." width="2400" height="1350" loading="eager" decoding="async"></a></div>
<figcaption><strong>Paper Figure 2.</strong> Panel (a) screens native queries; panel (b) splits 25,750 videos (left) and 192,493 three-action windows (right) into four audit groups. OSEF v3 (<a href="https://arxiv.org/html/2607.29401v3#S3.F2">paper</a> · <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>).</figcaption>
</figure>

Across eleven sources ([Table 2](https://arxiv.org/pdf/2607.29401v3#page=4)), NIV (`147`), COIN (`7,341`), and CrossTask (`2,498`) supply **9,986 native videos (38.8%)** and **35,179 windows (18.3%)**:

| Group in Figure 2(b) | Videos | Role in evaluation |
| --- | ---: | --- |
| **Native labels** (NIV, COIN, CrossTask) | 9,986 | Primary ranking under explicit validation cohorts. |
| **Usable converted** (HiREST, GoalStep) | 965 | Plan diagnostics only; excluded from ranking. |
| **Label-degenerate converted** | 12,518 | Exposes collapsed labels where majority plans tie models. |
| **GUIDE overlap warning** | 2,281 | Counted in inventory, withheld from ranking. |
| **Total inventory (3-action)** | **25,750** | Full pool—not the validation denominator. |

Always quote the evaluated cohort, not inventory size: COIN holds `19,269` inventory windows, whereas mixed validation evaluates `4,685` (`4,700` historical; [Appendix A.2](https://arxiv.org/pdf/2607.29401v3#page=33)).

## Separate split overlap from label degeneracy

<div class="math-formula"><code>GUIDE exact query–plan overlap = 933 / 1,291 = 72.3%  →  722 plan hits, 0 joint hits</code></div>

<div class="compare-pair">
<div class="compare-card is-negative">
<p class="compare-badge">SPLIT OVERLAP · GUIDE (1,291 VAL)</p>
<p class="compare-title">High plan score, zero grounding</p>
<p>Exact <code>(query, plan)</code> pairs repeat training in 933/1,291 cases. Historical predictions hit 722 plans yet 0 joint videos (<a href="https://arxiv.org/pdf/2607.29401v3#page=37">Table A.1</a>).</p>
</div>
<div class="compare-card is-negative">
<p class="compare-badge">LABEL DEGENERACY · EGOLEARN (5,674)</p>
<p class="compare-title">Majority plan beats learned planner</p>
<p>Fixing saved video intervals and substituting the single training-majority plan lifts joint hits from 17 to 18.</p>
</div>
</div>

Lexical checks remain separate too: target-phrase leakage is `0/2,028` (CrossTask) and `0/4,685` (COIN), yet recurring query families still cross splits ([Appendix A.2](https://arxiv.org/pdf/2607.29401v3#page=34)). Keep recording-ID reuse, exact `(query, plan)` overlap, and fixed-evidence majority substitution separate with explicit denominators.

## Applied in OSEF

This audit isolates the native ranking cohorts in [Chapter 1](blog-osef-video-evidence.html) and the [OSEF brief](projects/osef-video-evidence.html) before the temporal checks in [Chapter 3](blog-osef-03-reference-sensitivity.html). See [§3](https://arxiv.org/html/2607.29401v3#S3) and [preprint](https://arxiv.org/abs/2607.29401v3).

*Scope & attribution:* Counts reflect OSEF v3 by Zhentong Ye and co-authors; exact-pair overlap does not detect paraphrases or near-duplicate footage.

## Check yourself {#quick-unseen-self-check}

<div class="gz-callout is-verify">
<p class="gz-callout-title">Audit a converted dataset</p>
<p>A source yields <strong>240 validation windows from 60 videos</strong> (0 shared video IDs), <strong>90 repeated exact query–plan pairs</strong>, and <strong>7 shared feature-row hashes</strong>. On fixed locations, the model gets <strong>9 joint hits</strong> vs. <strong>11</strong> for the training-majority plan. What should you record, and can it rank new procedures?</p>
</div>

<details>
<summary>Check yourself</summary>
<p>Report <code>90/240 = 37.5%</code> exact overlap, 0 shared video IDs, and 7 shared feature hashes mapped back to recordings—each with its own denominator. Because the majority plan wins (11 vs. 9), keep it diagnostic only until splits separate recordings and query families with discriminative labels.</p>
</details>
