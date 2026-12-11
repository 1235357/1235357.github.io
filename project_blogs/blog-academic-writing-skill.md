---
title: "Research & English Academic Paper Writing Skill (v4.7.5): Zero-Dependency Python Diagnostics & Evidence-Bound Revision"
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

# Research & English Academic Paper Writing Skill (`v4.7.5`): Zero-Dependency Python Diagnostics & Evidence-Bound Revision

> **Scope guardrail:** Open-source Agent Skill and 13-lecture curriculum authored at `1235357/research-english-academic-paper-writing-guide` (`v4.7.5`, 3 GitHub Stars, green CI). Deterministic Python diagnostics audit structure, hype inflation, pronoun ambiguity, and orphan references; they never invent citations, alter experimental results, or substitute for domain peer review.

Start with a failure every graduate researcher sees the first time they paste a LaTeX draft into an LLM and type *"Polish this paragraph to sound more academic."*

The model dutifully returns glossy prose—and quietly commits four academic sins:
1. **Claim inflation:** It upgrades your careful finding (*"reduces latency by 12% on batch size 1"*) into an unverified brag (*"dramatically revolutionizes inference efficiency across all workloads"*).
2. **Broken LaTeX & citation drift:** It rewrites `\cite{smith2024}` spans, drops negative caveats from your limitations paragraph, or introduces dangling `This shows that...` sentences with no clear noun antecedent.
3. **Title bloat & missing Abstract moves:** It prefixes titles with filler (*"A Novel Study on..."*) while leaving out the concrete numerical result or gap statement reviewers expect in the first 150 words.
4. **Orphan tables & figures:** It leaves `Table 2` or `Figure 3` referenced only as `(see Table 2)` without interpreting what the reader is supposed to conclude from the numbers.

**Research & English Academic Paper Writing Guide (`v4.7.5`)** turns a 13-lecture scholarly writing curriculum into an **executable, zero-dependency Python diagnostic skill**: before an agent touches a single sentence of your manuscript, deterministic stdlib scripts parse your `.tex` or `.md` draft, strip `%` comments while preserving `\cite{}` and math spans, and emit line-pinned structural findings so every edit remains strictly evidence-bound.

---

## 1. Architecture: Four Zero-Dependency Diagnostic Passes Before Revision

Read **Figure 1** to see why deterministic parsing runs *before* any LLM rewrite suggestion:

<figure class="kunling-figure" id="academic-writing-skill-diagnostics-figure">
<div class="diagram-scroll-frame"><img src="figures/academic-writing-skill-diagnostics.svg" alt="Research and English Academic Paper Writing Skill v4.7.5 architecture showing stdlib LaTeX and Markdown Parser, Title and 5-Move Abstract Analyzer, Claim-Verb and Bare-This Antecedent Scanner, Table and Figure Cross-Reference Checker, and evidence-bound revision loop" loading="eager" decoding="async"></div>
<figcaption><strong>Figure 1 — Zero-Dependency Python Academic Manuscript Diagnostics Architecture.</strong> Four stdlib analyzers inspect structure, claim calibration, antecedent clarity, and figure/table interpretation before any rewrite is proposed. <a href="figures/academic-writing-skill-diagnostics.svg">Open full-size SVG →</a> · <a href="figures/academic-writing-skill-diagnostics.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

| Stage | Subsystem Component | Workflow Layer | Input / Output Contract | Failure Mode Prevented |
| :--- | :--- | :--- | :--- | :--- |
| **1** | **LaTeX / Markdown Parser** | Stdlib `.tex` & `.md` tokenizer | Strips `%` comments while preserving `\cite{}`, `\ref{}`, and `$...$` math spans | False alarms inside commented-out text or accidental math corruption |
| **2** | **Title & 5-Move Analyzer** | Lectures 1–4 structural rubric | Checks title filler prefixes (`"A Study of..."`) and Abstract Moves 1–5 (Context, Gap, Method, Quantitative Result, Scope) | Bloated titles or abstracts that hide the main contribution until line 10 |
| **3** | **Claim & Antecedent Scanner** | Lectures 5–9 style & logic audit | Flags unquantified hype adjectives (`"revolutionary"`, `"groundbreaking"`) and bare sentence-initial `This` / `It` | Overclaimed contributions and ambiguous pronouns forcing reviewers to re-read |
| **4** | **Table & Figure Ref Checker** | Cross-reference consistency pass | Matches every `\label{tab:...}` / `\label{fig:...}` against prose references & checks for interpretive takeaway sentences | Orphan tables/figures or passive *"Table 3 shows the results."* stubs |

---

## 2. Worked Diagnostic Pass: From Draft Paragraph to Evidence-Bound Fix

Trace one concrete 3-sentence draft paragraph passing through the diagnostic scanner (**Figure 2**):

<figure class="kunling-figure" id="academic-skill-diagnostic-pass-figure">
<div class="diagram-scroll-frame"><img src="figures/academic-skill-diagnostic-pass.svg" alt="Micro execution trace of a draft LaTeX abstract passing through comment stripping, hype-verb and bare-This detection, 5-Move gap verification, and producing a line-pinned JSON diagnostic report before bounded revision" loading="eager" decoding="async"></div>
<figcaption><strong>Figure 2 — Micro Execution Trace: Line-Pinned Manuscript Audit Before Bounded Revision.</strong> Every warning cites exact line number, rule ID, and non-destructive repair constraint (never fabricate metrics or citations). <a href="figures/academic-skill-diagnostic-pass.svg">Open full-size SVG →</a> · <a href="figures/academic-skill-diagnostic-pass.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

**Original draft (`intro.tex:42-44`):**
> `A Novel Study on Fast Video Retrieval.`  
> `Our groundbreaking method outperforms baselines in Table 2. This proves it generalizes everywhere.`

**Exact diagnostic findings emitted (`0` external pip packages):**

| Line | Rule ID | Detected Defect | Evidence-Bound Repair Constraint |
| :---: | :--- | :--- | :--- |
| `42` | `TITLE_FILLER_PREFIX` | Leading filler `"A Novel Study on..."` wastes title budget | Lead directly with the mechanism and task (no empty `"Novel"` / `"Study of"`) |
| `43` | `HYPE_UNQUANTIFIED` | `"groundbreaking"` + `"outperforms"` with zero numbers | Replace hype with exact metric delta from `Table 2` (or flag `[AUTHOR_METRIC_NEEDED]`) |
| `44` | `BARE_THIS_ANTECEDENT` + `SCOPE_OVERCLAIM` | Bare `"This"` has unclear antecedent; `"generalizes everywhere"` exceeds evidence | Name the noun (`"This 2.4-point gain..."`) and state the exact tested dataset boundary |

**Evidence-bound revision (zero invented facts):**
> `Compatible-Mass Decoding for Cross-Video Procedure Planning.`  
> `Table 2 shows that compatible-mass decoding increases mean joint success by 2.40–6.79 percentage points across three native benchmarks. This gain holds without retraining on those matched development splits, though performance remains sensitive to temporal reference projection.`

---

## 3. Unseen Diagnostic Self-Check (`学习观` Transfer Test)

> **Check your model on an unseen scenario:**
>
> An author runs a manuscript diagnostic script on a draft containing:  
> `% TODO: Our revolutionary model achieves 99% accuracy!`  
> `Figure 4 shows the ablation results. It is clearly superior across all settings.`
>
> 1. Should the scanner raise a `HYPE_UNQUANTIFIED` alert on the first line? Why or why not?
> 2. Name the **two** distinct structural defects in the second line, and explain what the agent MUST do if the draft does not yet contain the exact numeric delta for Figure 4.
>
> *Check yourself:* (1) **No** — `%` starts a LaTeX comment, which Stage 1 strips before prose scanning so commented-out drafts do not trigger false alarms. (2) Line 2 has both a **passive orphan/stub figure mention** (*"Figure 4 shows..."* with zero takeaway) and a **bare pronoun + unquantified overclaim** (*"It is clearly superior across all settings"*). If the numeric delta is absent from the draft, the skill must emit an explicit placeholder/question for the author rather than inventing a number.
