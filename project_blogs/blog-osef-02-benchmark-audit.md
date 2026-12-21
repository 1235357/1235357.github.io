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

When my co-authors and I assembled eleven instructional-video sources for OSEF, the raw pool looked massive: **25,750 eligible videos** and **192,493 three-action windows**. Then we inspected how those labels were built. Only **9,986 videos** actually carried native procedure annotations—the rest came from caption conversions or overlapping splits where a model could look accurate without grounding actions in video at all.

Before ranking any cross-video procedure planner, audit three separate quantities: native label coverage, exact query–plan overlap between train and validation, and whether substituting a single blind training-majority plan beats the learned planner.

## Read the two scales in Figure 2

One long recording can generate dozens of three-action windows, so video counts and window counts measure completely different denominators. Read Figure 2 left to right: Panel (a) screens native queries first, and Panel (b) splits the inventory on two parallel bars—**25,750 videos** on the left and **192,493 three-action windows** on the right—into four distinct audit groups.

<figure class="kunling-figure" id="osef-benchmark-audit-fig2">
<div class="diagram-scroll-frame"><img src="figures/osef-paper-fig2-benchmark-audit.png" alt="OSEF Figure 2: Native query screening and census of 25,750 videos and 192,493 windows." width="2400" height="1350" loading="eager" decoding="async"></div>
<figcaption><strong>Paper Figure 2 — Screening eleven video sources.</strong> Panel (a) screens native queries; panel (b) partitions 25,750 videos (left) and 192,493 three-action windows (right) into four audit groups. OSEF v3 (<a href="https://arxiv.org/html/2607.29401v3#S3.F2">paper</a> · <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>).</figcaption>
</figure>

Across all eleven sources ([Table 2](https://arxiv.org/pdf/2607.29401v3#page=4)), NIV (`147`), COIN (`7,341`), and CrossTask (`2,498`) supply **9,986 native videos (38.8%)** and **35,179 windows (18.3%)**:

| Group in Figure 2(b) | Videos | Role in evaluation |
| --- | ---: | --- |
| **Native labels** (NIV, COIN, CrossTask) | 9,986 | Primary ranking under explicit validation cohorts. |
| **Usable converted** (HiREST, GoalStep) | 965 | Plan diagnostics only; excluded from ranking. |
| **Label-degenerate converted** | 12,518 | Exposes collapsed labels where majority plans tie models. |
| **GUIDE overlap warning** | 2,281 | Counted in inventory, withheld from ranking. |
| **Total inventory (3-action)** | **25,750** | Full pool—not the validation denominator. |

Always report the evaluated cohort rather than raw inventory size: COIN holds `19,269` inventory windows, whereas mixed validation evaluates `4,685` (`4,700` historical; [Appendix A.2](https://arxiv.org/pdf/2607.29401v3#page=33)).

## Separate split overlap from label degeneracy

Two completely different dataset failures produce misleading scores, and catching one does not catch the other:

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

You can run both screening checks on any train/validation JSON split in six lines of Python before launching training:

```python
def audit_split(train_rows, val_rows, majority_plan):
    train_pairs = {(r["query"], tuple(r["plan"])) for r in train_rows}
    overlap = sum((r["query"], tuple(r["plan"])) in train_pairs for r in val_rows)
    maj_hits = sum(tuple(r["plan"]) == majority_plan and r["loc_ok"] for r in val_rows)
    return overlap / len(val_rows), maj_hits  # keep overlap and majority substitution separate
```

Lexical checks stay separate too: exact target-phrase leakage is `0/2,028` on CrossTask and `0/4,685` on COIN, yet recurring query families still cross splits ([Appendix A.2](https://arxiv.org/pdf/2607.29401v3#page=34)). Keep recording-ID reuse, exact `(query, plan)` overlap, and fixed-evidence majority substitution separate—each with its own denominator.

## How the audit shaped OSEF's ranking cohorts {#applied-in-osef}

In [OSEF v3 (§3)](https://arxiv.org/html/2607.29401v3#S3), my co-authors and I used this audit to restrict primary model ranking to the native NIV, COIN, and CrossTask cohorts walked through in [Chapter 1](blog-osef-video-evidence.html) and the [OSEF brief](projects/osef-video-evidence.html), while keeping converted and overlapping sources strictly diagnostic. Remember one boundary of our exact-pair check: matching exact strings catches verbatim repeats, not paraphrases or near-duplicate footage. Next, [Chapter 3](blog-osef-03-reference-sensitivity.html) shows how even on clean native splits, a timestamp rounding convention can flip which decoder wins.

## Can a source rank new procedures when the majority plan wins? {#quick-unseen-self-check}

A converted source yields **240 validation windows from 60 videos** (`0` shared video IDs), **90 repeated exact query–plan pairs**, and **7 shared feature-row hashes**. Holding predicted locations fixed, the learned model gets **9 joint hits** while substituting the training-majority plan gets **11**. What should you report, and should this source rank new procedures?

<details>
<summary>Check yourself</summary>
<p>Report <code>90/240 = 37.5%</code> exact query–plan overlap, <code>0</code> shared video IDs, and <code>7</code> shared feature hashes traced back to their recordings—each with its own denominator. Because the blind majority plan beats the model (11 vs. 9), keep the source diagnostic only until splits separate recordings and query families with discriminative labels.</p>
</details>
