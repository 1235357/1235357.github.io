# ReviewReceipt (DeepSpace): Order-Masked Blind Evaluation and Tamper-Evident Human Adjudication Ballots

> **Scope guardrail:** ReviewReceipt removes ordering and model-identity bias during pairwise human evaluation; a blinded preference win measures relative reviewer preference on the evaluated pair, not statistical deployment accuracy or clinical safety.

When engineers compare outputs from two candidate systems side by side, two subtle cognitive biases skew nearly every spreadsheet: **left/right slot anchoring** ("Answer A usually looks like the incumbent baseline") and **model brand expectations** ("Model X sounds smarter, so forgive its edge error"). **ReviewReceipt (`scopecheck-zye.app.space`)** eliminates both inside a focused `/blind` TypeScript + React + Hono review workspace.

<figure class="kunling-figure" id="reviewreceipt-blind-ballot-figure">
<div class="diagram-scroll-frame"><img src="figures/reviewreceipt-blind-ballot-flow.svg" alt="ReviewReceipt DeepSpace blind ballot workflow mapping room creation with complementary order1 and order2 masking matrices, isolated Answer A and B human evaluation forms, locked dual ballots, and canonical SHA-256 verifiable receipt export" loading="lazy"></div>
<figcaption><strong>Figure 1 — ReviewReceipt Double-Blind Slot Masking &amp; Canonical Ballot Flow.</strong> Complementary per-reviewer display permutations paired with locked dual-ballot receipts. <a href="figures/reviewreceipt-blind-ballot-flow.svg">Open full-size SVG →</a> · <a href="figures/reviewreceipt-blind-ballot-flow.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

## System Functional Decomposition

| Node | Subsystem Component | Source Boundary | I/O Contract | Failure Mode Prevented |
| :--- | :--- | :--- | :--- | :--- |
| **1** | **Room & Identity Setup** | `src/actions/blind.ts` (`Room`) | Registers `identity1`, `identity2` separately from rater tokens | Exposing vendor/model labels to reviewers pre-ballot |
| **2** | **Complementary Order Mask** | `order1 !== order2` permutation | Flips Answer A/B slot order per independent reviewer | Position bias where reviewers consistently favor Column A |
| **3** | **Masked UI Comparator** | React `/blind` workspace | Shows pure stripped `Answer A` &amp; `Answer B` + rubric prompt | Style/title anchoring biasing human judgment |
| **4** | **Immutable Ballot Submission** | `submitBlindVote()` | Locks `A` / `B` / `tie` + mandatory rationale before reveal | Retroactive edit bias after seeing coworker vote or vendor |
| **5** | **Dual-Lock Reveal Gate** | `ballots.length === 2` condition | Keeps identities hidden until all assigned ballots lock | Premature unblinding influencing the second human adjudicator |
| **6** | **Canonical Ballot Receipt** | `syncBlindReceipt()` + SHA-256 | Maps reviewer vote `(order === '0')` back to true candidate `1` or `2` | Confusion between masked UI display labels and real system IDs |

## Why Unblinded Side-by-Side Spreadsheets Fail

1. **Position effects accumulate quietly across long review batches:** Fatigue leads reviewers to tie-break slightly faster toward Column A unless display slot assignments permute deterministically across raters.
2. **Knowing the author alters rubric strictness:** A reviewer checking a prototype from an experimental branch reads skeptically, whereas an expected flagship brand receives benefit-of-the-doubt readings.
3. **Manual recoding introduces off-by-one labeling bugs:** Flipping columns in a spreadsheet without deterministic ballot canonicalization risks swapping winning counts.

<div class="compare-pair">
<div class="compare-card is-positive">
<p class="compare-badge">《学习观》正例 · COMPLEMENTARY MASK + CANONICAL LOCK</p>
<p class="compare-title">Strict <code>order1 !== order2</code> masking &amp; locked <code>ballots.length === 2</code> reveal</p>
<p>Reviewer 1 inspects <code>(Candidate 1, Candidate 2)</code> while Reviewer 2 inspects <code>(Candidate 2, Candidate 1)</code> cleanly masked; neither sees vendor names until both locked ballots canonicalize into verifiable receipts.</p>
</div>
<div class="compare-card is-negative">
<p class="compare-badge">《学习观》反例 · UNMASKED CHAT POLLS</p>
<p class="compare-title">Shared branded comparison thread with unlocked instant visibility</p>
<p>Displaying model names upfront and streaming peer votes live turns independent adjudication into sequential social anchoring, corrupting win/tie ratios before final tallies settle.</p>
</div>
</div>

### Checkpoint Before Continuing

<div class="gz-callout is-verify">
<p class="gz-callout-title">Unseen-Case Self-Check (Predict Before Inspecting)</p>
<p>Inside a blinded review room, Reviewer 2 has <code>order = '1'</code> (meaning Candidate 2 renders in slot <code>A</code> and Candidate 1 renders in slot <code>B</code>) and submits choice <code>'A'</code> before Reviewer 1 has finished voting.</p>
<p><strong>Question:</strong> Which real underlying candidate does <code>canonical = (x.choice === 'A') === (order === '0') ? 1 : 2</code> credit, and can Reviewer 2 see Candidate 2’s true name immediately after clicking Submit?</p>
</div>

<details class="chapter-note">
<summary>Check your prediction: slot un-permutation &amp; dual-lock secrecy</summary>
<p>Because <code>choice === 'A'</code> is <code>true</code> and <code>order === '0'</code> is <code>false</code>, they differ, so the canonicalizer maps the vote accurately back to <strong>Candidate 2</strong>. And no: Reviewer 2 still sees a sealed wait state until <code>ballots.length === 2</code> locks both reviewers’ votes.</p>
</details>

*Explore further:* [DebateEngine &amp; ReviewReceipt Brief](projects/debate-engine.html#reviewreceipt-blind) · [Open /blind Web App](https://scopecheck-zye.app.space/) · [GitHub Repo](https://github.com/1235357/reviewreceipt-deepspace) · [Browse All 22 Blogs](blog.html)
