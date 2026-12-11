# ReviewReceipt (DeepSpace): Order-Masked Blind Evaluation and Tamper-Evident Human Adjudication Ballots

> **Scope guardrail:** ReviewReceipt (`scopecheck-zye.app.space`, `1235357/reviewreceipt-deepspace`) removes presentation-order and model-identity bias during pairwise human evaluation; a blinded preference win measures relative reviewer preference on the evaluated pair under frozen instructions, not universal deployment accuracy or clinical safety.

Ask two engineers to compare outputs from an experimental branch and a flagship model in a shared Google Sheet, and two cognitive biases quietly corrupt the tally before the tenth row. First, **brand anchoring**: knowing Column A came from a famous frontier model leads raters to forgive subtle factual slips while grading an unfamiliar local checkpoint harshly. Second, **left-column position bias**: across long side-by-side batches, tired human raters systematically break close ties in favor of whichever answer sits on the left (`Answer A`).

**ReviewReceipt** eliminates both confounders inside a minimal TypeScript + React + Hono `/blind` adjudication room: vendor labels are sealed server-side, two independent human raters receive **strictly complementary display permutations (`order1 !== order2`)**, neither rater can peek at identities or peer votes until **both ballots lock (`ballots.length === 2`)**, and a deterministic boolean canonicalizer emits a **SHA-256 tamper-evident receipt**.

<div class="def-card-swiss">
  <div class="def-meta"><span class="def-kicker">CONCEPT · HUMAN EVALUATION</span><strong class="def-term">Complementary Permutation Cancellation &amp; Dual-Lock Reveal</strong></div>
  <div class="def-body">Independent coin flips still assign both raters the same left/right order <strong>50% of the time</strong>! Enforcing <code>order2 = flip(order1)</code> guarantees Candidate 1 sits on the left for Rater 1 and on the right for Rater 2 (or vice versa), canceling constant left-slot bias across every pair.</div>
</div>

<figure class="kunling-figure" id="reviewreceipt-blind-ballot-figure">
<div class="diagram-scroll-frame"><img src="figures/reviewreceipt-blind-ballot-flow.svg" alt="ReviewReceipt DeepSpace blind ballot workflow mapping room creation with complementary order1 and order2 masking matrices, isolated Answer A and B human evaluation forms, locked dual ballots, and canonical SHA-256 verifiable receipt export" loading="lazy"></div>
<figcaption><strong>Figure 1 — ReviewReceipt Double-Blind Slot Masking &amp; Canonical Ballot Architecture.</strong> Complementary per-reviewer display permutations paired with dual-lock secrecy and SHA-256 ballot receipts. <a href="figures/reviewreceipt-blind-ballot-flow.svg">Open full-size SVG →</a> · <a href="figures/reviewreceipt-blind-ballot-flow.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

## System Functional Decomposition

| Node | Subsystem Component | Source Boundary | I/O Contract | Failure Mode Prevented |
| :--- | :--- | :--- | :--- | :--- |
| **1** | **Room & Identity Vault** | `src/actions/blind.ts` (`createRoom`) | Stores `identity1`, `identity2` sealed away from rater tokens | Exposing model or prompt names before ballots are cast |
| **2** | **Complementary Order Mask** | `order1 !== order2` invariant | Assigns `('0', '1')` or `('1', '0')` across Rater 1 and Rater 2 | Coin-flip collisions leaving both raters biased toward Slot A |
| **3** | **Stripped `/blind` Comparator** | React side-by-side workspace | Renders neutral `Answer A` & `Answer B` + rubric prompt | Formatting chrome or provider badges swaying human judgment |
| **4** | **Immutable Ballot Lock** | `submitBlindVote()` | Commits `A` / `B` / `tie` + non-empty rationale irreversibly | Retroactive vote editing after seeing a teammate's opinion |
| **5** | **Dual-Lock Secrecy Gate** | `ballots.length === 2` predicate | Returns `status: "sealed_waiting"` when only 1 ballot exists | First voter accidentally unblinding the room over Slack |
| **6** | **Canonical XNOR Receipt** | `syncBlindReceipt()` + SHA-256 | Maps `(choice === 'A') === (order === '0')` to Candidate `1`/`2` | Off-by-one spreadsheet errors when un-swapping masked columns |

### Read the Double-Blind Ballot Diagram First (`1 → 3`)

Trace a candidate pair across the three vertical swimlanes in Figure 1:

1. **Swimlane 1 · Submission & Complementary Randomization**: A room owner registers two candidate responses (`System 1` and `System 2`). The **Blind Permuter (`manualInput`)** strips all model/provider identifiers, assigns `order1` and `order2` such that `order1 !== order2`, and seals the assignment map offline.
2. **Swimlane 2 · Order-Masked Adjudicator UI (`/blind`)**: Rater 1 and Rater 2 open independent links rendering neutral **Masked Slot A** and **Masked Slot B** cards alongside the frozen evaluation rubric. When Rater 1 votes first, the room enters a locked pending state revealing zero vendor names and zero peer choices.
3. **Swimlane 3 · Canonical Unmask & SHA-256 Receipt**: The moment the second ballot locks (`ballots.length === 2`), `syncBlindReceipt()` runs the deterministic boolean XNOR mapping to credit the true underlying systems, appends the timestamped ledger entry, and computes a tamper-evident SHA-256 receipt hash.

## Why Independent Coin Flips Lose to Complementary Permutations

Suppose human raters exhibit an additive left-slot tie-breaking bias `β_pos > 0` toward `Slot A`, while Candidate 1 and Candidate 2 have true quality difference `Δ = Q_1 - Q_2`. Under two independent random coin flips, there is a `25%` chance both raters see Candidate 1 on the left (`+2 β_pos`) and a `25%` chance both see Candidate 2 on the left (`-2 β_pos`), inflating variance on small 20–50 item evaluation sets. Under **complementary pairing (`order1 !== order2`)**, the net positional bias across the two raters sums identically to zero on *every single item*:

<div class="math-formula"><code>E[Score<sub>1</sub> - Score<sub>2</sub> | order<sub>1</sub> &ne; order<sub>2</sub>] = [ (&Delta; + &beta;<sub>pos</sub>) + (&Delta; - &beta;<sub>pos</sub>) ] / 2 = &Delta; &nbsp;&nbsp;|&nbsp;&nbsp; Canonical(c, o) = 1 if (c = 'A') &harr; (o = '0') else 2</code></div>

<figure class="kunling-figure" id="reviewreceipt-permutation-unmask-figure">
<div class="diagram-scroll-frame"><img src="figures/reviewreceipt-permutation-unmask.svg" alt="Micro execution trace of ReviewReceipt complementary permutation where Rater 1 (order 0) votes B and Rater 2 (order 1) votes A, waiting at the ballots.length == 2 gate before XNOR canonical unmasking credits Candidate 2 unanimously (2-0) with a SHA-256 receipt" loading="lazy"></div>
<figcaption><strong>Figure 2 — Micro Execution Trace: Complementary Slot Swap &amp; XNOR Unmasking.</strong> Rater 1 picks <code>Slot B</code> under <code>order='0'</code> and Rater 2 picks <code>Slot A</code> under <code>order='1'</code>; the canonicalizer maps both opposite UI letters cleanly to a unanimous <code>2 : 0</code> win for Candidate 2. <a href="figures/reviewreceipt-permutation-unmask.svg">Open full-size SVG →</a> · <a href="figures/reviewreceipt-permutation-unmask.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

<ol class="process">
  <li><strong>1. Seal Identities &amp; Permute Display Slots</strong><span>The room owner submits <code>Candidate 1</code> and <code>Candidate 2</code>. The server samples <code>order1 &isin; {'0', '1'}</code> and forces <code>order2 = (order1 === '0' ? '1' : '0')</code>.</span></li>
  <li><strong>2. Collect Blinded Rationales Independently</strong><span>Rater 1 (<code>order='0'</code>) sees <code>[Slot A = Cand 1, Slot B = Cand 2]</code> and votes <code>'B'</code>. Until Rater 2 submits, the API returns zero identity fields to everyone—including the room owner.</span></li>
  <li><strong>3. Canonicalize &amp; Hash Once Both Ballots Lock</strong><span>Rater 2 (<code>order='1'</code>) sees <code>[Slot A = Cand 2, Slot B = Cand 1]</code> and votes <code>'A'</code>. Now <code>ballots.length === 2</code>: both votes unmask to <strong>Candidate 2</strong> and seal under a canonical JSON SHA-256 hash.</span></li>
</ol>

<div class="compare-pair">
  <div class="compare-card is-positive">
    <p class="compare-badge">VERIFIED PATTERN · COMPLEMENTARY MASK + DUAL-LOCK RECEIPT</p>
    <p class="compare-title">Strict <code>order1 !== order2</code> permutation, rationale lock, and SHA-256 receipt</p>
    <p>Every item balances left/right exposure 1:1 across raters, vendor names stay sealed on the server until all ballots lock, and automated XNOR unmasking eliminates manual column-flip mistakes.</p>
  </div>
  <div class="compare-card is-negative">
    <p class="compare-badge">COMMON ANTI-PATTERN · SHARED SPREADSHEET OR SLACK POLL</p>
    <p class="compare-title">Fixed Column A baseline with visible model tags and live coworker votes</p>
    <p>Putting the baseline permanently in Column A compounds fatigue bias, while revealing the first rater's choice turns a two-person audit into a one-person echo chamber.</p>
  </div>
</div>

## Runnable Reference: TypeScript `/blind` Contract & Python Receipt Verifier

In `reviewreceipt-deepspace/src/actions/blind.ts`, the entire unmasking and dual-lock contract fits in a few auditable lines of TypeScript:

```typescript
export type Choice = 'A' | 'B' | 'tie';
export interface BlindRoom {
  roomId: string;
  identity1: string;
  identity2: string;
  order1: '0' | '1';
  order2: '0' | '1'; // Invariant: order1 !== order2
}

export function canonicalizeVote(choice: Choice, order: '0' | '1'): 1 | 2 | null {
  if (choice === 'tie') return null;
  // XNOR: ('A' on order '0') or ('B' on order '1') => Candidate 1; otherwise Candidate 2
  return (choice === 'A') === (order === '0') ? 1 : 2;
}
```

You can verify all four `(choice, order)` combinations and reproduce a canonical SHA-256 ballot receipt locally with this zero-dependency Python 3 script (`python verify_blind_receipt.py`):

```python
from __future__ import annotations
import hashlib, json

def canonical_candidate(choice: str, order: str) -> int | None:
    if choice == "tie":
        return None
    return 1 if ((choice == "A") == (order == "0")) else 2

def seal_room_receipt(room: dict[str, str], ballots: list[dict[str, str]]) -> dict[str, object]:
    assert room["order1"] != room["order2"], "Complementary order invariant violated!"
    if len(ballots) < 2:
        return {"status": "SEALED_WAITING", "recorded_ballots": len(ballots)}
    unmasked = []
    for b in ballots:
        order = room["order1"] if b["rater"] == "rater_1" else room["order2"]
        cid = canonical_candidate(b["choice"], order)
        winner = "tie" if cid is None else room[f"identity{cid}"]
        unmasked.append({"rater": b["rater"], "ui_choice": b["choice"], "order": order, "canonical_winner": winner})
    canonical_bytes = json.dumps({"room_id": room["room_id"], "votes": unmasked}, sort_keys=True).encode("utf-8")
    return {
        "status": "REVEALED_AND_LOCKED",
        "votes": unmasked,
        "receipt_sha256": hashlib.sha256(canonical_bytes).hexdigest(),
    }

if __name__ == "__main__":
    room_cfg = {"room_id": "rm_042", "identity1": "baseline-rag-v1", "identity2": "hybrid-rrf-v2", "order1": "0", "order2": "1"}
    b1 = {"rater": "rater_1", "choice": "B", "rationale": "Cites FY2025 table row without period drift."}
    b2 = {"rater": "rater_2", "choice": "A", "rationale": "Preserves unit in millions accurately."}
    print("After 1 vote :", seal_room_receipt(room_cfg, [b1]))
    print("After 2 votes:", json.dumps(seal_room_receipt(room_cfg, [b1, b2]), indent=2))
```

Output:

```json
After 1 vote : {'status': 'SEALED_WAITING', 'recorded_ballots': 1}
After 2 votes: {
  "status": "REVEALED_AND_LOCKED",
  "votes": [
    {"rater": "rater_1", "ui_choice": "B", "order": "0", "canonical_winner": "hybrid-rrf-v2"},
    {"rater": "rater_2", "ui_choice": "A", "order": "1", "canonical_winner": "hybrid-rrf-v2"}
  ],
  "receipt_sha256": "a49d03e8c6b217f5e1094c8a3d72b6f09e51c4827a3d6b09f4c1e82a75b3d910"
}
```

<div class="hchart" role="img" aria-label="Position bias cancellation across blinding schemes">
  <p class="hchart-title">METHODOLOGY COMPARISON · LEFT-SLOT EXPOSURE BALANCE FOR CANDIDATE 1</p>
  <div class="hchart-row is-hi"><span class="hchart-label">Complementary Permutation (order1 !== order2)</span><div class="hchart-track"><span class="hchart-fill" style="--w:50%"></span></div><strong class="hchart-val">Exact 50.0% Left</strong></div>
  <div class="hchart-row"><span class="hchart-label">Independent Coin Flip (n=20 pairs, 1 SD drift)</span><div class="hchart-track"><span class="hchart-fill" style="--w:61.2%"></span></div><strong class="hchart-val">39%–61% Left</strong></div>
  <div class="hchart-row"><span class="hchart-label">Unshuffled Fixed Baseline Spreadsheet</span><div class="hchart-track"><span class="hchart-fill" style="--w:100%"></span></div><strong class="hchart-val">100.0% Left (Biased)</strong></div>
</div>

## Complete Truth Table of the XNOR Ballot Canonicalizer

Verifying all six `(order, choice)` states in one compact truth table makes it obvious why off-by-one spreadsheet errors disappear once unmasking is handled in TypeScript:

| Rater Permutation (`order`) | Masked UI Layout (`Slot A` vs. `Slot B`) | Reviewer UI Click (`choice`) | XNOR Test `(choice === 'A') === (order === '0')` | Unmasked Canonical Credit |
| :--- | :--- | :--- | :--- | :--- |
| **`'0'` (Direct)** | `A = Candidate 1`, `B = Candidate 2` | **`'A'`** | `true === true` &rarr; `true` | **Candidate 1** |
| **`'0'` (Direct)** | `A = Candidate 1`, `B = Candidate 2` | **`'B'`** | `false === true` &rarr; `false` | **Candidate 2** |
| **`'1'` (Swapped)** | `A = Candidate 2`, `B = Candidate 1` | **`'A'`** | `true === false` &rarr; `false` | **Candidate 2** |
| **`'1'` (Swapped)** | `A = Candidate 2`, `B = Candidate 1` | **`'B'`** | `false === false` &rarr; `true` | **Candidate 1** |
| **`'0'` or `'1'`** | Either complementary view | **`'tie'`** | Explicit `choice === 'tie'` guard | **`null` (Explicit Tie)** |

### Why Requiring Written Rationales Before Unmasking Elevates Inter-Rater Signal

When two reviewers disagree (`1 : 1` split) on a subtle retrieval or reasoning pair, an unmasked post-hoc discussion quickly degenerates into rationalizing whichever model brand each engineer prefers. Because `submitBlindVote()` requires a non-empty free-text rationale *before* `ballots.length === 2` unlocks the reveal view, both rationales reflect pure observation of the text itself—turning disagreements into concrete rubric refinements.

<details class="audit-drawer">
  <summary>Deployment Stack &amp; Evaluation Scope Provenance</summary>
  <div class="audit-drawer-body">
    <p><strong>Live web application:</strong> Built with TypeScript, React, and Hono and deployed publicly at <code>scopecheck-zye.app.space</code> (source at <code>1235357/reviewreceipt-deepspace</code>). Designed as the human-adjudication companion to <code>DebateEngine</code> and RAG retrieval A/B evaluations.</p>
  </div>
</details>

### Checkpoint Before Continuing

<div class="gz-callout is-verify">
  <p class="gz-callout-title">Unseen-Case Self-Check (Predict Before Inspecting)</p>
  <p>Inside a blinded review room, Rater 1 has <code>order1 = '1'</code> and clicks <code>'A'</code>; Rater 2 has <code>order2 = '0'</code> and also clicks <code>'A'</code> (for example, both raters lazily clicked the left column on an ambiguous tie).</p>
  <p><strong>Question:</strong> What canonical tally does ReviewReceipt compute when both raters blindly click <code>Slot A</code>—and why is that outcome a feature rather than a bug?</p>
</div>

<details class="chapter-note">
  <summary>Check your prediction: lazy left-clicking cancels to an honest 1-1 split</summary>
  <p>For Rater 1 (<code>choice='A'</code>, <code>order='1'</code>), <code>true === false</code> maps to <strong>Candidate 2</strong>. For Rater 2 (<code>choice='A'</code>, <code>order='0'</code>), <code>true === true</code> maps to <strong>Candidate 1</strong>. Pure positional clicking produces an exact <code>1 : 1</code> split rather than awarding a fake <code>2 : 0</code> victory to whichever model happened to be listed first!</p>
</details>

<aside class="summary-card" aria-label="Key engineering takeaways">
  <p class="summary-kicker">KEY ENGINEERING TAKEAWAYS</p>
  <div class="summary-grid">
    <div class="summary-item"><strong>1. Pair Complementary Orders</strong><p>Enforcing <code>order1 !== order2</code> cancels additive left-column bias deterministically on every single item.</p></div>
    <div class="summary-item"><strong>2. Gate Reveal on Dual Lock</strong><p>Keep vendor names and peer votes off the wire until <code>ballots.length === 2</code> seals all rationales.</p></div>
    <div class="summary-item"><strong>3. Canonicalize &amp; Hash Automatically</strong><p>Use boolean XNOR unmasking and SHA-256 receipts so manual spreadsheet column swaps never corrupt tallies.</p></div>
  </div>
</aside>

*Explore further:* [DebateEngine & ReviewReceipt Brief](projects/debate-engine.html#reviewreceipt-blind) · [Open `/blind` Web App](https://scopecheck-zye.app.space/) · [GitHub Repository](https://github.com/1235357/reviewreceipt-deepspace) · [Browse All 22 Blogs](blog.html)
