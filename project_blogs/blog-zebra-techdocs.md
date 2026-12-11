---
title: "Northwestern Forge × Zebra TechDocs: Separating Retrospective Forum Audit from Human-Verified Live Findings"
category: "Evaluation & Systems"
domain: "documentation-verification"
status: "published"
created: "2026-12-02"
updated: "2026-12-11"
source_type: "project-deep-dive"
metadata_version: "2.0"
tags:
  - Zebra TechDocs
  - Northwestern The Forge
  - Documentation Verification
  - SHA-256 Pinning
  - Human Adjudication
  - Browser Harness
---

# Northwestern Forge × Zebra TechDocs: Separating Retrospective Forum Audit from Human-Verified Live Findings

> **Scope & attribution guardrail:** Team practicum delivery at Northwestern The Forge (Fall 2026, delivered December 2026; team repo collaboration with `Tmkbs` on `zebra-evidence-framework`, client portal and archive at `zebra-techdocs-practicum.vercel.app` and `1235357/zebra-public-site-archive`). All cited findings reference public Zebra Technologies documentation (`techdocs.zebra.com`); cross-model commercial accuracy leaderboards and private corporate telemetry are intentionally excluded.

Start with a real mistake we caught—and corrected—during our enterprise practicum with Zebra Technologies' technical documentation team.

Enterprise hardware and SDK documentation changes constantly across Android versions and device lines (`StageNow`, `Enterprise Browser`, `DataWedge`). Early in our audit, an automated version-label parser scanned live `techdocs.zebra.com` pages and flagged **`8/26 (31%)`** pages as having version mismatches. That looked like a dramatic headline for a client slide deck—until we inspected the raw HTML by hand. Our script had missed the `<header>` version-selector dropdown and mistaken legitimate `Version History` changelog entries for contradictions!

If we had presented that raw script output—or run three LLMs over historical forum posts and plotted a *"Model A beat Model B by 74% vs 61%"* leaderboard—we would have destroyed our credibility with technical writers.

Instead, we built a **two-track, SHA-256-pinned verification workflow** that keeps **54 retrospective public developer forum cases** (screened from `2,852` forum posts to design writer checklists) strictly separate from **9 human-verified discrepancies on live `techdocs.zebra.com` pages**, backed by a zero-backend Chrome MV3 multi-agent research harness and a plain-English 4-tab client portal.

---

## 1. Architecture: Two-Track Separation & SHA-256 Live Snapshot Pinning

Read **Figure 1** to see why retrospective forum analysis and live documentation verification never share a denominator:

<figure class="kunling-figure" id="forge-docs-workflow-figure">
<div class="diagram-scroll-frame"><img src="figures/forge-docs-workflow.svg" alt="Northwestern Forge x Zebra TechDocs verification workflow linking pinned live capture on techdocs.zebra.com, 54 retrospective forum pattern reviews, 9 human-verified live TechDocs findings, and the 4-tab plain-English portal without cross-model leaderboards" loading="eager" decoding="async"></div>
<figcaption><strong>Figure 1 — Documentation Verification Pipeline: Source Capture to Adjudicated Findings.</strong> Separating 54 retrospective forum diagnostics from 9 live-page verifications while pinning public URLs and SHA-256 archive digests. <a href="figures/forge-docs-workflow.svg">Open full-size SVG →</a> · <a href="figures/forge-docs-workflow.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

| Track / Component | Artifact or Route | Verification Scope | Pitfall Prevented |
| :--- | :--- | :--- | :--- |
| **1 · Pinned Source Capture** | `zebra-public-site-archive` (`techdocs.zebra.com`) | Captures live HTML pages with UTC timestamps & SHA-256 digests | Citing shifted or updated web pages that no longer match the audit claim |
| **2 · Track A: Retrospective Forum Audit** | `54` EMC cases (screened from `2,852` posts) | Mines recurring OS/SDK friction patterns to design 4 reusable pre-publish writer checks | Presenting resolved or outdated forum threads as active live-page bugs |
| **3 · Track B: Live TechDocs Adjudication** | `9` human-verified live findings | Verifies concrete discrepancies (e.g., `StageNow 5.14`, `Enterprise Browser` casing, `DataWedge 15.0` key names) against exact line spans | Publishing automated parser false positives (`8/26` bug) without human review |
| **4 · Plain-English Client Portal** | `zebra-techdocs-practicum.vercel.app` (strict `default-src 'none'` CSP) + 4-page exec PDF (`25/25` live links) | Presents 60-second takeaways, 4 writer checks, and before/after examples without AI jargon | Overwhelming non-AI stakeholders with terms like *"corpus"*, *"groundedness"*, or raw `.zip` dumps |

---

## 2. Micro Trace: Verbatim `>=16`-Character Offset Verification & Browser Harness

To assist human reviewers without paying cloud database costs (`$0/month`), the companion Chrome MV3 research harness runs inside browser `IndexedDB` + ephemeral `chrome.storage.session`, organizing nine bounded roles (`Planner -> Collector -> TechDocs Scout -> Retriever -> Analyst -> Stateless Goldfish Reviewer -> Quality Gate -> Pattern Analyst -> Writer`) with MV3 service-worker power-loss guards (`OUTCOME_UNKNOWN`) and strict verbatim quote checks (**Figure 2**):

<figure class="kunling-figure" id="zebra-source-pinned-audit-figure">
<div class="diagram-scroll-frame"><img src="figures/zebra-source-pinned-audit.svg" alt="Micro execution trace showing Track A 54 retrospective forum questions mining writer check taxonomies versus Track B live techdocs.zebra.com SHA-256 snapshot capture feeding human line-span adjudication for 9 verified live findings while blocking synthetic leaderboard claims" loading="eager" decoding="async"></div>
<figcaption><strong>Figure 2 — Micro Execution Trace: SHA-256 Snapshot Pinning &amp; Two-Track Audit Separation.</strong> Track A mines 54 historical forum threads into writer rubrics; Track B binds each of the 9 live discrepancies to an immutable archive digest and line span. <a href="figures/zebra-source-pinned-audit.svg">Open full-size SVG →</a> · <a href="figures/zebra-source-pinned-audit.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

Every retained live finding must pass two deterministic checks before human adjudication:
1. **Verbatim span alignment:** Every quoted evidence string (`>= 16` characters) must match exact character offsets in the SHA-256-pinned live HTML (`32/32` retained conclusions matched live HTML verbatim in campus vLLM verification runs).
2. **Human line-span sign-off:** Automated flags remain strictly *candidates* until a human verifies the live URL, rules out `<header>` dropdown or changelog artifacts, and writes a plain-English remediation action for the writer team.

| Delivery Decision | What Technical Teams Usually Ship | What We Shipped After Stakeholder Feedback |
| :--- | :--- | :--- |
| **Headline metric** | Cross-model accuracy leaderboard (`"LLM A: 74% vs LLM B: 68%"`) mixing old forum posts and live docs | Zero commercial leaderboards; explicit split between `54` retrospective forum patterns and `9` verified live page fixes |
| **Packaging & tone** | Dense AI jargon (*"corpus"*, *"groundedness"*, *"hallucination rate"*) inside downloadable `.zip` archives | Plain-English 4-tab Vercel portal (`default-src 'none'` CSP) + 4-page executive PDF with `25/25` clickable source links |
| **Automation trust** | Raw parser counts (`8/26 = 31%` version errors) cited directly | Parser bug caught via raw HTML audit; every live finding manually verified against SHA-256 snapshot |

---

## 3. Worked Snapshot Record & MV3 Power-Loss Guard

To make the separation between Track A (`54` retrospective forum cases) and Track B (`9` human-verified live findings) auditable months after delivery, every live discrepancy is stored as a pinned JSON record rather than a free-form slide bullet. Notice how the record pins the exact archive SHA-256 digest, the verbatim substring (`>= 16` chars), the character offset span inside the archived HTML, and the human adjudication verdict:

```json
{
  "finding_id": "LIVE-DW-04",
  "track": "track_b_live_techdocs",
  "source_url": "https://techdocs.zebra.com/datawedge/15-0/guide/api/setconfig/",
  "captured_utc": "2026-11-19T18:42:11Z",
  "html_sha256": "8d4a2f1c9b0e7d6c5a4b3f2e1d0c9b8a7f6e5d4c3b2a10987654321fedcba987",
  "quote_span": [14820, 14889],
  "verbatim_quote": "decoder_code128 parameter expects string boolean in DataWedge 15.0",
  "parser_flag": "parameter_casing_mismatch",
  "human_adjudication": {
    "status": "VERIFIED_LIVE_DEFECT",
    "excluded_header_or_changelog": true,
    "writer_action": "Align table key casing with XML example block on line 412."
  }
}
```

### Why MV3 Service Workers Need `OUTCOME_UNKNOWN`

Running the nine-role research harness inside a zero-backend Chrome Manifest V3 extension exposed a subtle browser reliability trap. Chrome can suspend an MV3 service worker after ~30 seconds of idle wait while an upstream LLM request is still in flight. If the extension simply restarts the request blindly on wake-up, it duplicates findings or silently corrupts the local `IndexedDB` queue; if it marks the job `FAILED`, reviewers lose partial work.

Our harness persists a write-ahead checkpoint *before* dispatching each role (`Planner` through `Writer`). If the service worker terminates mid-call, recovery marks the step `OUTCOME_UNKNOWN` and forces an explicit idempotent re-check of the pinned snapshot instead of guessing whether the previous write landed.

---

## 4. Honest Operational Boundaries & What This Audit Does Not Claim

- **No commercial model ranking:** Even though campus vLLM runs assisted candidate extraction (`32/32` retained quotes aligned verbatim to live HTML), we intentionally refused to publish cross-model accuracy charts. A model's recall on historical developer forum posts is confounded by training-data cutoff dates and does not measure live documentation quality.
- **No automated auto-patching:** The 4-tab client portal (`default-src 'none'` CSP) surfaces human-adjudicated findings and four reusable pre-publish checks for technical writers; it never opens automated pull requests against Zebra's internal CMS.
- **Point-in-time live validity:** Live web documentation evolves weekly. Every Track B finding is guaranteed accurate *for the exact UTC timestamp and SHA-256 snapshot* archived in `zebra-public-site-archive`; once Zebra updates a page, the digest changes and re-verification is required.

---

## 5. Unseen Diagnostic Self-Check (`学习观` Transfer Test)

> **Check your model on an unseen scenario:**
>
> A consulting team audits a cloud provider's API docs. They scrape 120 Stack Overflow threads from 2022–2025, run an automated regex script over today's live docs that flags 19 pages containing the word `"deprecated"`, and report to the VP of Documentation: *"Our AI audit proved 19 live documentation defects and showed Model X is 82% accurate on your docs."*
>
> Identify the **three** verification failures in that statement using the Northwestern Forge × Zebra methodology.
>
> *Check yourself:* (1) **Conflated tracks:** Historical forum friction (2022–2025) cannot be merged with live-page defect counts into one accuracy score. (2) **Unadjudicated parser noise:** Matching the string `"deprecated"` catches intentional migration banners and changelogs just like our missed `<header>` / `Version History` parser bug—only human adjudication against a SHA-256-pinned live snapshot establishes a verified live defect. (3) **Confounded leaderboard claim:** Claiming `"82% accuracy"` without a human-adjudicated ground-truth rubric and source-pinned URLs misleads non-technical stakeholders.
