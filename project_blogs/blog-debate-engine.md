# Designing DebateEngine v0.2.0: Adversarial Pydantic v2 Critique, Minority Preservation, and CI SARIF Gates

> **Scope guardrail:** DebateEngine v0.2.0 highlights structured candidate failure modes, dissent metrics, and SARIF findings cleanly inside CI; automated debate verdicts do not replace human engineering sign-off or held-out ground-truth benchmarks.

When you ask three vanilla LLM reviewers to critique the same code diff or architecture plan, they collapse rapidly toward agreement: minor edge-case warnings get smoothed away by majority prose summaries. **DebateEngine** prevents premature consensus by forcing typed Pydantic v2 critique schemas, rotating an explicit Devil’s Advocate critic, computing Conformity Impact Scores, and preserving dissenting risks in SARIF outputs.

<figure class="kunling-figure" id="debate-engine-architecture-figure">
<div class="diagram-scroll-frame"><img src="figures/debate-engine-architecture.svg" alt="DebateEngine v0.2.0 architecture pairing Pydantic v2 Claim and CritiqueSchema validation, multi-round DebateOrchestrator with Devil's Advocate rotation, anonymize_critiques identity stripping, Conformity Impact Score metrics, GitHub Code Scanning SARIF export, and ReviewReceipt order-masked human ballots" loading="lazy"></div>
<figcaption><strong>Figure 1 — DebateEngine Adversarial Critique &amp; Minority Preservation Pipeline.</strong> Typed cross-critique rounds feeding identity-stripped synthesis, CI SARIF export, and blinded human evaluation. <a href="figures/debate-engine-architecture.svg">Open full-size SVG →</a> · <a href="figures/debate-engine-architecture.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

## System Functional Decomposition

| Node | Subsystem Component | Source Boundary | I/O Contract | Failure Mode Prevented |
| :--- | :--- | :--- | :--- | :--- |
| **1** | **Typed Task & Claim Schema** | `debate_engine/schemas/` (`config`, `critique`) | Pydantic v2 `TaskType`, `target_area`, `evidence`, `severity` enums | Unstructured prose comments with floating unanchored claims |
| **2** | **Multi-Round Orchestrator** | `debate_engine/orchestration/debate.py` | Proposals -> Cross-Critique -> Quorum -> Revisions -> Judge | First-pass consensus before edge cases are challenged |
| **3** | **Devil’s Advocate Rotation** | `DebateOrchestrator` role assignment | Assigns mandatory adversarial counter-critique each round | Sycophantic agreement erasing security/reliability warnings |
| **4** | **Identity Stripping & Dissent** | `orchestration/base.py` (`anonymize_critiques`) | Strips model/critic names &amp; preserves minority risk flags | Judge anchoring on flagship brand prestige vs. evidence |
| **5** | **7 Eval & CIS Metrics** | `debate_engine/eval/metrics.py` | Tracks Conformity Impact Score (CIS) &amp; minority retention | Blindly praising debate loops that simply induce conformity |
| **6** | **SARIF & Blind Handoff** | `debate_engine/output/sarif.py` | Emits GitHub Code Scanning SARIF + optional `/blind` ballot pairs | Critical findings buried outside PR review annotations |

## Why Naive Multi-Agent Voting Smooths Away Real Bugs

1. **Peer-pressure convergence without evidence checks:** Seeing two peer models say *"LGTM"* pushes a third model to abandon a valid race-condition warning unless its critique format requires concrete `target_area` and `evidence` fields.
2. **Sycophancy vs. genuine correction:** Standard accuracy checks never tell you whether debate improved truth or merely bullied correct minorities into consensus (`CIS` separates both!).
3. **Markdown summaries cannot block pull requests cleanly:** Only standardized SARIF 2.1.0 findings integrate into GitHub Code Scanning check runs with exact file ranges and severities.

<div class="compare-pair">
<div class="compare-card is-positive">
<p class="compare-badge">《学习观》正例 · TYPED CLAIMS + DISSENT RETENTION</p>
<p class="compare-title"><code>CritiqueSchema</code> + Devil’s Advocate + preserved minority verdicts</p>
<p>Critics submit Pydantic-validated findings with <code>evidence</code> spans, model names are stripped via <code>anonymize_critiques()</code> before judging, and losing warnings survive inside <code>minority_opinions</code> and SARIF alerts.</p>
</div>
<div class="compare-card is-negative">
<p class="compare-badge">《学习观》反例 · UNTYPED MAJORITY CHAT</p>
<p class="compare-title">Free-form markdown group chat keeping only majority opinion</p>
<p>Allowing prose agreement without schema enforcement buries dissenting security bugs under consensus wording and strips file-line accountability from CI pipelines.</p>
</div>
</div>

### Checkpoint Before Continuing

<div class="gz-callout is-verify">
<p class="gz-callout-title">Unseen-Case Self-Check (Predict Before Inspecting)</p>
<p>During a 3-agent PR audit, Agents 1 and 2 rate a SQL migration clean, while the rotating Devil’s Advocate flags an unindexed lock-table race citing <code>migrations/042_idx.sql:18</code>, though Quorum still leans toward approval.</p>
<p><strong>Question:</strong> What happens to the Devil’s Advocate warning before and after Judge synthesis—and why does DebateEngine strip critic names first?</p>
</div>

<details class="chapter-note">
<summary>Check your prediction: anonymized judging &amp; non-destructive minority retention</summary>
<p><code>anonymize_critiques()</code> strips agent identities so the judge evaluates <code>migrations/042_idx.sql:18</code> strictly on cited evidence rather than model rank; even if consensus passes, the flagged risk stays serialized in <code>minority_opinions</code> and severity-filtered SARIF output so a human reviewer inspects it.</p>
</details>

*Explore further:* [DebateEngine Project Brief](projects/debate-engine.html) · [Live Interactive Walkthrough](https://1235357.github.io/debate-engine/) · [ReviewReceipt Blind-Eval Blog](blog-reviewreceipt-blind.html) · [Browse All 22 Blogs](blog.html)
