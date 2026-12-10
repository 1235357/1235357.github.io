# Northwestern Forge × Zebra TechDocs: Separating Retrospective Forum Audit from Human-Verified Live Findings

> **Scope guardrail:** Team practicum delivery at Northwestern The Forge (Fall 2026). All cited findings use public Zebra Technologies documentation; cross-model accuracy leaderboards and private corporate telemetry are intentionally excluded.

Enterprise SDK documentation spans hardware revisions, OS releases, and API deprecation windows where a misplaced flag wastes hours of developer triage. In the Northwestern Forge × Zebra practicum, our team kept **54 retrospective developer forum cases** cleanly separate from **9 human-verified findings on live Zebra TechDocs**, presenting both inside a plain-English 4-tab evaluation portal without publishing fabricated model leaderboards.

<figure class="kunling-figure" id="forge-docs-workflow-figure">
<div class="diagram-scroll-frame"><img src="figures/forge-docs-workflow.svg" alt="Northwestern Forge x Zebra TechDocs verification workflow linking pinned live capture on techdocs.zebra.com, 54 retrospective forum pattern reviews, 9 human-verified live TechDocs findings, and the 4-tab plain-English portal without cross-model leaderboards" loading="lazy"></div>
<figcaption><strong>Figure 1 — Documentation Verification Pipeline: Source Capture to Adjudicated Findings.</strong> Separating retrospective forum diagnostics from live-page verification while pinning public URLs cleanly. <a href="figures/forge-docs-workflow.svg">Open full-size SVG →</a> · <a href="figures/forge-docs-workflow.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

## System Functional Decomposition

| Node | Subsystem Component | Artifact / Route | Verification Scope | Pitfall Prevented |
| :--- | :--- | :--- | :--- | :--- |
| **1** | **Pinned Source Capture** | `zebra-public-site-archive` (`techdocs.zebra.com`) | Captures live doc pages with timestamps &amp; SHA-256 hashes | Silent vendor edits invalidating cited line evidence |
| **2** | **Retrospective Forum Audit** | `54` public developer forum questions | Extracts documentation gap patterns for technical writers | Mixing past forum ambiguity with live page accuracy claims |
| **3** | **Live TechDocs Adjudication** | `9` human-verified live findings | Verifies discrepancies directly against current TechDocs pages | Automated heuristic scores masquerading as doc truth |
| **4** | **4-Tab Plain-English Portal** | `zebra-techdocs-practicum.vercel.app` | Presents both tracks clearly with source URL citations | Opaque grading matrices confusing engineering stakeholders |
| **5** | **Exhibition Handoff Bundle** | `DELIVERY.md` · 4-page PDF report | Pinned exhibition snapshot separated from ad-hoc notes | Unverified draft metrics entering client review packets |
| **6** | **Non-Leaderboard Guardrail** | Intentional exclusion policy | Withholds synthetic cross-model percentage comparisons | False statistical certainty on small or open-ended QA slices |

## Why Blending Forum Logs with Live Doc Scores Misleads Teams

1. **Historical forum questions describe outdated SDK versions:** Counting an old 2022 forum complaint as a defect against 2026 documentation misallocates technical writer effort.
2. **LLM judges confuse fluent prose with verified procedure steps:** A model judge often awards high helpfulness scores to explanations that omit a mandatory Android permission or scanner profile precondition.
3. **Leaderboard win-rates create false precision:** Comparing `Model A (74%)` vs. `Model B (71%)` on a 54-item mixed slice suggests statistical separation where noise dominates.

<div class="compare-pair">
<div class="compare-card is-positive">
<p class="compare-badge">《学习观》正例 · TRACK SEPARATION &amp; SOURCE LINKS</p>
<p class="compare-title">54 retrospective cases + 9 live verified findings (no synthetic rank)</p>
<p>Technical writers inspect exactly which 54 forum patterns motivated checks, see the 9 live discrepancies linked directly to current URLs, and know cross-model leaderboards were intentionally withheld.</p>
</div>
<div class="compare-card is-negative">
<p class="compare-badge">《学习观》反例 · MERGED CONFOUNDED DASHBOARD</p>
<p class="compare-title">Combining unverified forum tags into a model leaderboard %</p>
<p>Lumping historical forum hits together with live docs and reporting a synthetic model pass percentage hides version drift and pressures teams to tune prompts rather than fix documentation gaps.</p>
</div>
</div>

## Plain-English Delivery & Boundary Discipline

- **Browser-Native Verification Checks:** Patterns surfaced across the `54` retrospective forum cases informed concrete checks on device prerequisites, deprecated parameter names, and cross-link gaps.
- **Explicit Source Traceability:** Each of the `9` human-verified live findings links verbatim to the captured `techdocs.zebra.com` URL archived in `1235357/zebra-public-site-archive`.
- **Companion Individual Extension:** My separate Northwestern CS 496 prototype (`cs496-evidence-agent`) extends these version-mismatch lessons into deterministic precondition gating prior to LLM calls.

### Checkpoint Before Continuing

<div class="gz-callout is-verify">
<p class="gz-callout-title">Unseen-Case Self-Check (Predict Before Inspecting)</p>
<p>A reviewer sees that Model X solves 41 of 54 retrospective forum cases while Model Y solves 39, and asks whether to publish a bar chart declaring Model X "3.7% better on Zebra TechDocs."</p>
<p><strong>Question:</strong> Why does this practicum intentionally block that bar chart, and what two numbers remain valid to present together?</p>
</div>

<details class="chapter-note">
<summary>Check your prediction: sample provenance &amp; honest disaggregation</summary>
<p>Those 54 cases are retrospective public forum questions used to design writer checks—not a controlled benchmark on current live docs. Publishing a headline comparative % treats an exploratory audit slice as a held-out leaderboard. Instead, the portal keeps the <strong>54 retrospective forum cases</strong> and <strong>9 verified live TechDocs findings</strong> cleanly disaggregated with exact URLs.</p>
</details>

*Explore further:* [Forge × Zebra Project Brief](projects/zebra-techdocs.html) · [Live 4-Tab Portal](https://zebra-techdocs-practicum.vercel.app/) · [CS 496 Evidence Agent Deep-Dive](blog-cs496-evidence-agent.html) · [Browse All 22 Blogs](blog.html)
