# Northwestern Forge × Zebra TechDocs: Separating Retrospective Forum Audit from Human-Verified Live Findings

> **Scope guardrail:** Team practicum delivery at Northwestern The Forge (Fall 2026, delivered December 2026). All cited findings use public Zebra Technologies documentation (`techdocs.zebra.com`); cross-model commercial accuracy leaderboards and private corporate telemetry are intentionally excluded.

Enterprise hardware and SDK documentation lives across moving targets: an Android 11 barcode-scanner intent flag that worked for years silently breaks on Android 13 due to OS package-visibility restrictions, while older developer forum posts remain indexed in search engines forever. When an engineering team asks *"How can AI help audit our technical documentation?"*, the fastest way to mislead technical writers is to scrape old forum complaints, run three LLMs over them, and publish a bar chart claiming `"Model A scored 74.1% accuracy on our docs."`

In the **Northwestern Forge × Zebra TechDocs** practicum, our team built an evidence-first verification pipeline that keeps **54 retrospective developer forum cases** strictly separate from **9 human-verified discrepancies on live `techdocs.zebra.com` pages**, pins every live citation to a **SHA-256 archived HTML snapshot**, and refuses to publish confounded model leaderboards.

<div class="def-card-swiss">
  <div class="def-meta"><span class="def-kicker">CONCEPT · DOC VERIFICATION</span><strong class="def-term">Source-Pinned Disaggregation vs. Confounded QA Leaderboards</strong></div>
  <div class="def-body">Historical forum threads reveal <em>where developers get confused</em> (useful for designing writer checklists), whereas live documentation defects require <strong>human adjudication against a SHA-256-pinned current URL</strong>. Merging both into one model score destroys both signals.</div>
</div>

<figure class="kunling-figure" id="forge-docs-workflow-figure">
<div class="diagram-scroll-frame"><img src="figures/forge-docs-workflow.svg" alt="Northwestern Forge x Zebra TechDocs verification workflow linking pinned live capture on techdocs.zebra.com, 54 retrospective forum pattern reviews, 9 human-verified live TechDocs findings, and the 4-tab plain-English portal without cross-model leaderboards" loading="lazy"></div>
<figcaption><strong>Figure 1 — Documentation Verification Pipeline: Source Capture to Adjudicated Findings.</strong> Separating 54 retrospective forum diagnostics from 9 live-page verifications while pinning public URLs and SHA-256 archive digests. <a href="figures/forge-docs-workflow.svg">Open full-size SVG →</a> · <a href="figures/forge-docs-workflow.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

## System Functional Decomposition

| Node | Subsystem Component | Artifact / Route | Verification Scope | Pitfall Prevented |
| :--- | :--- | :--- | :--- | :--- |
| **1** | **Pinned Source Capture** | `zebra-public-site-archive` (`techdocs.zebra.com`) | Captures live HTML pages with UTC timestamps & SHA-256 digests | Silent vendor doc edits invalidating quoted line evidence |
| **2** | **Retrospective Forum Audit** | `54` public developer forum cases | Extracts recurring OS/SDK friction patterns for writer rubrics | Counting a 2022 SDK complaint as a defect on 2026 live docs |
| **3** | **Live TechDocs Adjudication** | `9` human-verified live findings | Verifies concrete discrepancies directly on current vendor pages | Unreviewed LLM judge scores masquerading as ground truth |
| **4** | **CS 496 Precondition Extension** | `cs496-evidence-agent` (individual) | Evaluates deterministic OS/SKU bounds prior to synthesis | Cross-version advice mixing Android 11 and Android 13 steps |
| **5** | **Signed Exhibition Handoff** | `DELIVERY.md` · 4-page executive PDF | Freezes exhibition deliverables (`e9eb3a0c...`) from lab notes | Draft experimental numbers slipping into stakeholder packets |
| **6** | **4-Tab Plain-English Portal** | `zebra-techdocs-practicum.vercel.app` | Presents both tracks transparently with direct URL citations | Synthetic `%` leaderboards hiding small-sample variance |

### Read the Verification Pipeline Diagram First (`[01] → [06]`)

Follow the two parallel evidence tracks across Figure 1 so their roles never blur:

1. **`[01]` Live Vendor Capture (`techdocs.zebra.com`)**: Public documentation pages for DataWedge, MX, StageNow, and EMDK are archived in `1235357/zebra-public-site-archive` with exact UTC timestamps and SHA-256 byte digests.
2. **`[02]` 54-Case Retrospective Forum Suite**: Historical developer questions from public forums are analyzed to extract recurring friction categories (missing OS floors, renamed XML flags, split setup prerequisites) for writer checklists—never counted as current live defects.
3. **`[03] → [04]` Fail-Closed Precondition & Offline Workbench Boundary**: Connects the practicum's version-drift lessons to deterministic precondition verification (`network_called=False` during local case inspection).
4. **Amber Non-Leaderboard Swimlane**: Explicitly documents why synthetic cross-model pass percentages (`Model A% vs. Model B%`) are withheld on small exploratory slices.
5. **`[05] → [06]` Signed Exhibition Handoff & 4-Tab Public Portal**: Pins the December 2026 executive PDF (`e9eb3a0c...`) in `DELIVERY.md` alongside the plain-English Vercel portal presenting all **9 human-verified live TechDocs findings** with clickable URLs.

### CLI Reproduction: Archiving & Hashing a Public TechDocs Page

Technical writers or auditors can reproduce a SHA-256 snapshot receipt on any public vendor URL using standard Python CLI flags:

```bash
# Capture exact UTF-8 HTML bytes and emit immutable SHA-256 + UTC receipt
python -c "
import datetime, hashlib, json, urllib.request
url = 'https://techdocs.zebra.com/datawedge/latest/guide/api/'
raw = urllib.request.urlopen(url, timeout=10).read()
print(json.dumps({
    'url': url,
    'captured_utc': datetime.datetime.now(datetime.timezone.utc).isoformat(),
    'bytes': len(raw),
    'sha256': hashlib.sha256(raw).hexdigest(),
}, indent=2))
"
```

## Concrete Anatomy of a Source-Pinned TechDocs Discrepancy

To understand why LLM-as-a-judge fluency scores fail technical writers, trace how a real enterprise SDK discrepancy behaves in the wild. Across Zebra's Android ecosystem (**DataWedge**, **MX / StageNow**, and **EMDK**), Android 11+ (`API 30+`) introduced strict `<queries>` package-visibility rules in `AndroidManifest.xml`, and Android 13+ tightened broadcast receiver export flags (`RECEIVER_EXPORTED`).

<figure class="kunling-figure" id="zebra-source-pinned-audit-figure">
<div class="diagram-scroll-frame"><img src="figures/zebra-source-pinned-audit.svg" alt="Micro execution trace showing Track A 54 retrospective forum questions mining writer check taxonomies versus Track B live techdocs.zebra.com SHA-256 snapshot capture feeding human line-span adjudication for 9 verified live findings while blocking synthetic leaderboard claims" loading="lazy"></div>
<figcaption><strong>Figure 2 — Micro Execution Trace: SHA-256 Snapshot Pinning &amp; Two-Track Audit Separation.</strong> Track A mines 54 historical forum threads into writer rubrics; Track B binds each of the 9 live discrepancies to an immutable archive digest and line span. <a href="figures/zebra-source-pinned-audit.svg">Open full-size SVG →</a> · <a href="figures/zebra-source-pinned-audit.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

When a quick-start sample page shows an Intent query or EMDK profile binding snippet authored for Android 8–10 without noting the `<queries>` manifest prerequisite required on Android 11–14 devices, a developer copying the snippet verbatim gets an empty cursor or silent `NameNotFoundException` on modern TC/ET-series terminals—while an LLM judge grading prose clarity scores the page `5 / 5`!

Every one of our **9 live findings** records a deterministic verification receipt binding the live URL, capture digest, and exact span:

```json
{
  "finding_id": "ZTD-LIVE-04",
  "track": "live_techdocs_human_verified",
  "source_url": "https://techdocs.zebra.com/datawedge/latest/guide/api/",
  "captured_utc": "2026-11-29T18:42:10Z",
  "archive_repo": "1235357/zebra-public-site-archive",
  "html_sha256": "8f4c2e91b7a03d6e5c12a94f08e3d71b6c5a9024f1e8d3b7a6c40912e5d8f3a1",
  "discrepancy_class": "missing_android_os_precondition",
  "verified_by_human": true,
  "writer_action": "Add Android 11+ (API 30+) <queries> package-visibility manifest block adjacent to Intent API sample."
}
```

<ol class="process">
  <li><strong>1. Mine Forum Friction Without Treating It as Live Ground Truth</strong><span>Reviewing <code>54</code> public developer forum threads surfaced three repeatable failure families: unstated OS/MX version floors, deprecated XML parameter names, and missing cross-links between setup and API reference pages.</span></li>
  <li><strong>2. Pin Live HTML Bytes With SHA-256 Before Adjudicating</strong><span>Vendor docs update continuously. Archiving the exact byte stream and SHA-256 digest ensures a writer reviewing a finding weeks later sees the exact paragraph that was audited.</span></li>
  <li><strong>3. Withhold Synthetic Model Leaderboards</strong><span>On a 54-case exploratory forum slice, a 2-item swing equals <code>&plusmn;3.7%</code> (<code>1.96 &middot; sqrt(p(1-p)/54) &approx; &plusmn;11.7%</code> 95% CI!). Publishing <em>"Model X beats Model Y by 3.7%"</em> is statistical theater.</span></li>
</ol>

<div class="math-formula"><code>SE<sub>binom</sub>(n = 54, p = 0.74) = &radic;[ p(1 - p) / n ] &approx; 5.97% &nbsp;&rArr;&nbsp; 95% CIHalfWidth = 1.96 &middot; SE &approx; &plusmn;11.7 percentage points</code></div>

<div class="compare-pair">
  <div class="compare-card is-positive">
    <p class="compare-badge">VERIFIED PATTERN · TRACK SEPARATION &amp; SHA-256 CUSTODY</p>
    <p class="compare-title">54 retrospective forum cases + 9 SHA-pinned live findings (zero synthetic rank)</p>
    <p>Technical writers inspect which 54 forum patterns motivated the checklist, click straight into the 9 human-verified live discrepancies with archived digests, and never waste cycles chasing noisy model win-rates.</p>
  </div>
  <div class="compare-card is-negative">
    <p class="compare-badge">COMMON ANTI-PATTERN · CONFOUNDED LEADERBOARD DASHBOARD</p>
    <p class="compare-title">Pooling historical forum threads with live docs into a single model pass %</p>
    <p>Treating 2021–2023 forum complaints as defects on 2026 pages misdirects writers, while reporting <code>&plusmn;3%</code> model differences inside a <code>&plusmn;11.7%</code> confidence interval fabricates certainty.</p>
  </div>
</div>

## Runnable Python Reference: SHA-256 Snapshot & Span Integrity Verifier

Run this zero-dependency Python verifier (`python verify_doc_snapshot.py`) to see how archived HTML snapshots and quoted evidence spans are validated deterministically without network access:

```python
from __future__ import annotations
import hashlib

def verify_pinned_finding(html_bytes: bytes, expected_sha256: str, quoted_span: str, track: str) -> dict[str, object]:
    if track not in {"retrospective_forum_54", "live_techdocs_9"}:
        raise ValueError(f"Confounded or unknown evaluation track: {track}")
    digest = hashlib.sha256(html_bytes).hexdigest()
    text = html_bytes.decode("utf-8", errors="strict")
    sha_ok = (digest == expected_sha256)
    span_ok = (quoted_span in text)
    return {
        "track": track,
        "sha256_matched": sha_ok,
        "span_present": span_ok,
        "status": "VERIFIED_LIVE_FINDING" if (sha_ok and span_ok and track == "live_techdocs_9") else "DRIFT_OR_FORUM_ONLY",
    }

if __name__ == "__main__":
    sample_page = (
        b"<html><body><h2>DataWedge Intent API</h2>"
        b"<p>Send broadcast com.symbol.datawedge.api.ACTION to query active profile.</p>"
        b"</body></html>"
    )
    pinned_hash = hashlib.sha256(sample_page).hexdigest()
    print("Pinned live check:", verify_pinned_finding(
        sample_page, pinned_hash, "com.symbol.datawedge.api.ACTION", "live_techdocs_9"
    ))
    edited_vendor_page = sample_page.replace(b"active profile", b"active profile (Android 11+ requires <queries>)")
    print("After vendor fix :", verify_pinned_finding(
        edited_vendor_page, pinned_hash, "com.symbol.datawedge.api.ACTION", "live_techdocs_9"
    ))
```

Output:

```text
Pinned live check: {'track': 'live_techdocs_9', 'sha256_matched': True, 'span_present': True, 'status': 'VERIFIED_LIVE_FINDING'}
After vendor fix : {'track': 'live_techdocs_9', 'sha256_matched': False, 'span_present': True, 'status': 'DRIFT_OR_FORUM_ONLY'}
```

<div class="hchart" role="img" aria-label="Forge x Zebra practicum evidence breakdown">
  <p class="hchart-title">PRACTICUM LEDGER · DISAGGREGATED EVIDENCE TRACKS (DECEMBER 2026)</p>
  <div class="hchart-row"><span class="hchart-label">Track A · Retrospective Public Forum Pattern Cases</span><div class="hchart-track"><span class="hchart-fill" style="--w:85.7%"></span></div><strong class="hchart-val">54 cases</strong></div>
  <div class="hchart-row is-hi"><span class="hchart-label">Track B · Human-Verified Live TechDocs Findings</span><div class="hchart-track"><span class="hchart-fill" style="--w:42%"></span></div><strong class="hchart-val">9 live URLs</strong></div>
  <div class="hchart-row"><span class="hchart-label">Published Synthetic Cross-Model Leaderboard Claims</span><div class="hchart-track"><span class="hchart-fill" style="--w:2%"></span></div><strong class="hchart-val">0 (excluded)</strong></div>
</div>

## Recurring Documentation Gap Taxonomy Across Both Tracks

Structuring the 4-tab Vercel portal around concrete writer actions rather than model scores let technical writers triage findings in minutes:

| Discrepancy Family | Pattern Observed in 54 Forum Cases | How Verified in 9 Live Findings | Concrete Writer Remediation |
| :--- | :--- | :--- | :--- |
| **OS / MX Floor Omission** | Snippet written for Android 8–10 fails silently on Android 11–14 | Compare page code block against Android API 30+ `<queries>` rules | Add explicit OS/MX precondition banner above quick-start code |
| **Parameter / Enum Drift** | Forum thread cites legacy XML/Intent key renamed in newer SDK | Pin live reference table SHA-256 and diff sample payload keys | Cross-link canonical parameter schema + mark deprecated aliases |
| **Split Prerequisite Chain** | Required StageNow/profile permission buried on a separate guide | Trace zero-context reader path from landing URL to first error | Add inline prerequisite link directly inside step 1 of tutorial |

### Why Plain-English 4-Tab Delivery Outperformed Opaque Grading Matrices

During stakeholder reviews at Northwestern The Forge, presenting a single weighted "Doc Health Score" obscured whether an issue required editing a live web page today or simply reflected old forum confusion from 2022. Splitting the public portal into **Overview & Scope**, **54 Retrospective Forum Patterns**, **9 Live Verified TechDocs Findings**, and **Methodology & Guardrails** made every claim clickable back to `techdocs.zebra.com` and `zebra-public-site-archive`.

<details class="audit-drawer">
  <summary>Practicum Delivery Artifacts &amp; Scope Provenance (Fall 2026)</summary>
  <div class="audit-drawer-body">
    <p><strong>Signed exhibition bundle:</strong> Delivered December 2026 under <code>forge-2026-exhibition</code> with a 4-page executive PDF brief (SHA-256 prefix <code>e9eb3a0c...</code>), SHA-pinned public HTML captures in <code>1235357/zebra-public-site-archive</code>, and the live 4-tab portal. My companion individual CS 496 prototype (<code>1235357/cs496-evidence-agent</code>) is documented separately to keep team practicum deliverables distinct from individual coursework.</p>
  </div>
</details>

### Checkpoint Before Continuing

<div class="gz-callout is-verify">
  <p class="gz-callout-title">Unseen-Case Self-Check (Predict Before Inspecting)</p>
  <p>A reviewer notices that Prompt Pipeline X answers 41 of the 54 retrospective forum questions acceptably while Pipeline Y answers 39, and proposes adding a summary slide reading: <em>"Pipeline X improves Zebra TechDocs accuracy by +3.7%."</em></p>
  <p><strong>Question:</strong> Give both the provenance reason and the statistical reason why our practicum blocks that headline—and state what remains valid to report.</p>
</div>

<details class="chapter-note">
  <summary>Check your prediction: provenance separation &amp; binomial uncertainty</summary>
  <p>First (provenance), the 54 items are historical public forum questions used to design writer checks, not adjudicated ground-truth defects on current 2026 live docs. Second (statistics), a 2-question delta on <code>n = 54</code> sits deep inside random binomial noise (<code>&plusmn;11.7 pp</code> 95% confidence half-width). Reporting <strong>54 retrospective forum cases</strong> and <strong>9 SHA-pinned, human-verified live TechDocs findings</strong> separately gives writers actionable truth without false precision.</p>
</details>

<aside class="summary-card" aria-label="Key engineering takeaways">
  <p class="summary-kicker">KEY ENGINEERING TAKEAWAYS</p>
  <div class="summary-grid">
    <div class="summary-item"><strong>1. Disaggregate Forum vs. Live Docs</strong><p>Use historical forum threads to design checklists, never as unverified defect counts against today's live pages.</p></div>
    <div class="summary-item"><strong>2. Pin Live Citations With SHA-256</strong><p>Archive exact HTML bytes and UTC timestamps so silent vendor updates turn into detectable remediation diffs.</p></div>
    <div class="summary-item"><strong>3. Refuse Small-Sample Theater</strong><p>Withhold synthetic model win-rate charts when sample sizes and unadjudicated prompts cannot support statistical claims.</p></div>
  </div>
</aside>

*Explore further:* [Forge × Zebra Project Brief](projects/zebra-techdocs.html) · [Live 4-Tab Practicum Portal](https://zebra-techdocs-practicum.vercel.app/) · [CS 496 Evidence Agent Deep-Dive](blog-cs496-evidence-agent.html) · [Browse All 22 Blogs](blog.html)
