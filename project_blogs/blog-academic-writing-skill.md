# Research & English Academic Paper Writing Skill (v4.7.5): Zero-Dependency Python Diagnostics & Evidence-Bound Revision

> **Scope guardrail:** Open-source Agent Skill &amp; 13-lecture curriculum authored at `1235357/research-english-academic-paper-writing-guide` (`v4.7.5`, 3 GitHub Stars). Automated diagnostic checks inspect structure, claim-verb strength, and figure/prose alignment without fabricating experimental measurements or inventing citations.

LLMs "polishing" academic LaTeX drafts predictably trigger two frustrations for researchers: they flatten precise empirical claims into generic adjective fluff (*"groundbreaking, comprehensive, novel"*), OR they subtly rewrite cautious bounded findings into exaggerated performance statements unsupported by the experiment tables. This Agent Skill turns a 13-lecture academic writing methodology into repeatable **zero-dependency Python diagnostics** and venue-aware revision loops.

<figure class="kunling-figure" id="academic-writing-skill-figure">
<div class="diagram-scroll-frame"><img src="figures/academic-writing-skill-diagnostics.svg" alt="Research and English Academic Paper Writing Skill v4.7.5 workflow parsing paper title, abstract, claim sentences, and Markdown/LaTeX sections through zero-dependency Python diagnostics before generating bounded, citation-checked revision patches" loading="lazy"></div>
<figcaption><strong>Figure 1 — Academic Paper Writing Skill (<code>v4.7.5</code>) Diagnostic &amp; Bounded Revision Pipeline.</strong> Separating objective prose/claim structural checks from evidence-preserving drafting. <a href="figures/academic-writing-skill-diagnostics.svg">Open full-size SVG →</a> · <a href="figures/academic-writing-skill-diagnostics.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

## System Functional Decomposition

| Node | Subsystem Component | Workflow Layer | I/O Contract | Failure Mode Prevented |
| :--- | :--- | :--- | :--- | :--- |
| **1** | **Section & LaTeX Ingestion** | Manuscript Markdown / `.tex` parser | Extracts title, abstract moves, section headers &amp; citations | Editing disjoint sentences while blind to overall paper argument arc |
| **2** | **Title & Abstract Analyzer** | Zero-dependency Python script | Scores title clarity, filler word density &amp; 5-move abstract balance | Bloated titles hiding core task/contribution under buzzwords |
| **3** | **Claim-Strength Diagnostic** | Hedging &amp; inflated-verb detector | Flags overclaiming adjectives &amp; ambiguous pronoun antecedents | LLMs rewriting cautious bounds into unjustified SOTA boasts |
| **4** | **Venue & Reviewer Rubrics** | 13-lecture &amp; top-venue rules | Checks Introduction gap-motivation alignment and Table readability | Generic English grammar edits that ignore reviewer skepticism |
| **5** | **Evidence-Locked Patcher** | Bounded revision rules | Keeps exact numeric digits, dataset names &amp; baselines frozen | Generative "polish" mutating reported accuracy or scope caveats |
| **6** | **Packaged Skill v4.7.5** | `SKILL.md` + scripts bundle | Runs offline across coding agents cleanly with standard Python | Requiring opaque hosted SaaS tools or fragile binary installs |

## Why Blind AI Proofreading Hurts Peer-Review Chances

1. **Smoother prose often hides weaker logic:** Replacing awkward but logically explicit transitions with sleek cliché phrases makes reviewers struggle to verify what the paper *proved* vs. what it *conjectured*.
2. **Numeric/citation hallucination during paraphrasing:** Asking an assistant to *"tighten Section 4 by 20%"* often drops dataset match caveats (`matched development splits` -> unqualified improvement).

<div class="compare-pair">
<div class="compare-card is-positive">
<p class="compare-badge">《学习观》正例 · DIAGNOSTIC METRICS FIRST, FROZEN NUMBERS</p>
<p class="compare-title">Zero-dependency Python flags + evidence-locked sentence edits</p>
<p>Deterministic scripts isolate passive clusters, bloated titles, and floating antecedents first; every revision retains exact numbers, dataset conditions, and honest negative baselines verbatim.</p>
</div>
<div class="compare-card is-negative">
<p class="compare-badge">《学习观》反例 · UNCONSTRAINED GRAMMAR REWRITE</p>
<p class="compare-title">One-click "make this sound like NeurIPS" prompt rewriting</p>
<p>Rewriting entire subsections without claim/number invariants injects exaggerated adjectives (*"unprecedented"*, *"guarantees"*) that immediately trigger reviewer mistrust.</p>
</div>
</div>

### Checkpoint Before Continuing

<div class="gz-callout is-verify">
<p class="gz-callout-title">Unseen-Case Self-Check (Predict Before Inspecting)</p>
<p>An author runs an unguarded prose rewriter to shorten an Abstract from 220 to 160 words. The rewrite trims <em>"across four matched development comparisons under fixed 16-bin windows"</em> into <em>"achieves state-of-the-art planning accuracy across benchmarks."</em></p>
<p><strong>Question:</strong> Which concrete evaluation boundary did the unguarded polish violate, and why does this skill separate diagnostic flagging from numeric preservation?</p>
</div>

<details class="chapter-note">
<summary>Check your prediction: preserving scope qualifiers under compression</summary>
<p>The rewrite traded an honest scope qualifier (<code>matched development comparisons under 16-bin windows</code>) for an unverified <code>state-of-the-art</code> claim—the exact integrity break peer reviewers reject. Separating deterministic diagnostic flags from evidence-locked revision preserves numeric fidelity even when compressing word counts.</p>
</details>

*Explore further:* [GitHub Skill Repository (`v4.7.5`)](https://github.com/1235357/research-english-academic-paper-writing-guide) · [Latest Release v4.7.5](https://github.com/1235357/research-english-academic-paper-writing-guide/releases/latest) · [Browse All 22 Blogs](blog.html)
