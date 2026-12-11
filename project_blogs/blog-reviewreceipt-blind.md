---
title: "ReviewReceipt (DeepSpace): Order-Masked Blind Evaluation and Tamper-Evident Human Adjudication Ballots"
category: "Evaluation & Systems"
domain: "blind-human-evaluation"
status: "published"
created: "2026-10-28"
updated: "2026-12-11"
source_type: "project-deep-dive"
metadata_version: "2.0"
tags:
  - ReviewReceipt
  - Blind Evaluation
  - Order Masking
  - Human Adjudication
  - React
  - Hono
---

# ReviewReceipt (DeepSpace): Order-Masked Blind Evaluation and Tamper-Evident Human Adjudication Ballots

> **Scope guardrail:** Personal open-source web application (`1235357/reviewreceipt-deepspace`, live at `scopecheck-zye.app.space`). ReviewReceipt removes presentation-order bias and model-identity bias during pairwise human review; a blinded preference win records relative human rater judgment on the supplied prompts, not an absolute universal benchmark claim.

Start with a subtle bias that ruins almost every ad-hoc "human eval spreadsheet" in AI engineering teams.

Suppose your team evaluates two RAG architectures—your new `Candidate B` against the incumbent `Baseline A`—by pasting both answers into a shared Google Doc and asking two engineers to vote. Even well-intentioned reviewers fall into three measurable traps:
1. **Brand / authorship anchoring:** Seeing *"New Pipeline"* vs *"Old Baseline"* (or *"Model X"* vs *"Model Y"*) primes reviewers before they read sentence two.
2. **Presentation-order (primacy) bias:** When both answers are reasonably good, reviewers disproportionately pick whichever answer sits on the left (`Column A`)—especially after reading 15 items in a row.
3. **Post-hoc vote drift:** When the spreadsheet shows who voted for what before everyone finishes, the second reviewer glances at the first reviewer's score or edits their own rationale after seeing the model reveal.

**ReviewReceipt (DeepSpace)** turns the Elephant–Goldfish cold-review principle into a lightweight **React + TypeScript + Hono** blind comparison workspace: it seals candidate identities server-side, assigns **complementary presentation orders (`order1 !== order2`)** across paired raters, locks votes irreversibly with mandatory rationales, and exports a tamper-evident **Review Receipt** only after blind ballots close.

---

## 1. Architecture: Server-Sealed Identities & Complementary Order Masking

Read **Figure 1** to trace where candidate identities stay sealed (server-side vault) versus what the browser `/blind` workspace actually receives:

<figure class="kunling-figure" id="reviewreceipt-blind-ballot-flow-figure">
<div class="diagram-scroll-frame"><img src="figures/reviewreceipt-blind-ballot-flow.svg" alt="ReviewReceipt architecture showing Room and Identity Vault sealing identity1 and identity2 server-side, Complementary Order Mask enforcing order1 not equal to order2 across Rater 1 and Rater 2, stripped neutral Answer A and Answer B comparator, immutable submitBlindVote ballot lock, and unmask receipt export" loading="eager" decoding="async"></div>
<figcaption><strong>Figure 1 — ReviewReceipt Blind Adjudication Architecture.</strong> Candidate identities remain sealed behind server-side room tokens until immutable ballots lock, preventing browser DevTools inspection from leaking model labels. <a href="figures/reviewreceipt-blind-ballot-flow.svg">Open full-size SVG →</a> · <a href="figures/reviewreceipt-blind-ballot-flow.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

| Stage | Subsystem Component | Source Boundary | Input / Output Contract | Failure Mode Prevented |
| :--- | :--- | :--- | :--- | :--- |
| **1** | **Room & Identity Vault** | `src/actions/blind.ts` (`createRoom`) | Stores `identity1`, `identity2` sealed away from rater invite tokens | Leaking vendor/author names in JSON payloads or DOM attributes |
| **2** | **Complementary Order Mask** | `order1 !== order2` invariant | Assigns `('0', '1')` to Rater 1 and `('1', '0')` to Rater 2 deterministically | Systematic left-column primacy bias skewing pairwise totals |
| **3** | **Stripped `/blind` Comparator** | React side-by-side workspace | Renders neutral `Answer A` & `Answer B` with rubric criteria only | Formatting tells, model headers, or live peer vote visibility |
| **4** | **Immutable Ballot Lock** | `submitBlindVote()` | Commits `A` / `B` / `tie` + non-empty written rationale irreversibly | Retroactive vote editing after seeing the reveal or peer verdict |
| **5** | **Unmask & Receipt Export** | Server-side permutation inverter | Maps `Answer A/B` back through each rater's mask into an auditable receipt | Manual copy-paste transposition errors when unblinding spreadsheets |

---

## 2. Worked Permutation Trace: Why `order1 !== order2` Cancels Column Bias

Look at **Figure 2** to trace how one comparison room guarantees balanced exposure and clean server-side unblinding:

<figure class="kunling-figure" id="reviewreceipt-permutation-unmask-figure">
<div class="diagram-scroll-frame"><img src="figures/reviewreceipt-permutation-unmask.svg" alt="Micro execution trace showing Candidate X and Candidate Y mapped to Rater 1 as Answer A equals X and Answer B equals Y while Rater 2 receives Answer A equals Y and Answer B equals X, followed by immutable ballot submission and server-side permutation unmasking into one canonical ballot receipt" loading="eager" decoding="async"></div>
<figcaption><strong>Figure 2 — Micro Execution Trace: Complementary Permutation Masking &amp; Server-Side Unmasking.</strong> Because Rater 1 and Rater 2 receive opposite column orders, a reviewer who blindly clicks the left column cancels out rather than inflating either candidate. <a href="figures/reviewreceipt-permutation-unmask.svg">Open full-size SVG →</a> · <a href="figures/reviewreceipt-permutation-unmask.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

Trace one concrete ballot room comparing `Candidate X` (`BM25 + RRF`) and `Candidate Y` (`Dense Only`):

| Step | Rater 1 (`/blind?token=r1`) | Rater 2 (`/blind?token=r2`) | Server Vault State |
| :--- | :--- | :--- | :--- |
| **1. Mask Assignment** | `mask = [X, Y]` (`Answer A = X`, `Answer B = Y`) | `mask = [Y, X]` (`Answer A = Y`, `Answer B = X`) | Enforces `order1 !== order2`; neither browser JSON contains `"BM25"` or `"Dense"` |
| **2. Blind Vote** | Picks **`Answer A`** + rationale: *"Cites exact Q4 revenue row."* | Picks **`Answer B`** + rationale: *"Avoided conflating FY24/FY25."* | Both ballots locked irreversibly; unsubmitted rater still cannot view peer choice |
| **3. Server Unmask** | `mask[0]` -> **`Candidate X`** | `mask[1]` -> **`Candidate X`** | Unanimous **`2–0` for `Candidate X`** despite opposite UI button clicks (`A` vs `B`)! |

Now contrast what happens if both raters are lazy and blindly click **`Answer A`** (left-column bias): Rater 1 maps to `Candidate X`, Rater 2 maps to `Candidate Y`, yielding an honest **`1–1` split** instead of a fake **`2–0` landslide**!

---

## 3. Concrete Server-to-Client Payload Boundary (`src/actions/blind.ts`)

Why is server-side sealing mandatory when evaluating AI outputs? Because any reviewer who opens Chrome DevTools -> Network (or inspects React component props) immediately sees any field included in the HTTP response. Compare the sealed server vault record against the stripped payload actually sent to Rater 2's browser:

```json
// 1. Server-side Vault (NEVER transmitted before both blind ballots lock)
{
  "roomId": "rm_9f2a7c",
  "prompt": "Compare FY2025 gross margin drivers across both RAG pipelines.",
  "identity1": "hybrid_bm25_rrf_k60",
  "identity2": "dense_only_top5",
  "raterMasks": {
    "tok_rater_1": ["identity1", "identity2"],
    "tok_rater_2": ["identity2", "identity1"]
  }
}

// 2. HTTP Response to Rater 2 (/api/blind/room?token=tok_rater_2)
{
  "roomId": "rm_9f2a7c",
  "prompt": "Compare FY2025 gross margin drivers across both RAG pipelines.",
  "answerA": "Data Center gross margin expanded to 75.0% in FY2025...",
  "answerB": "NVIDIA revenue grew significantly across AI segments...",
  "peerStatus": "hidden_until_locked",
  "ballotLocked": false
}
```

Notice three structural invariants in Payload 2:
1. **Zero identity leakage:** Neither `identity1`, `identity2`, nor `raterMasks` appears anywhere in the JSON response or HTML DOM.
2. **Symmetric peer isolation:** `peerStatus` never reveals whether Rater 1 voted `A`, `B`, or `tie` until Rater 2 commits an irreversible ballot with a non-empty written rationale.
3. **Deterministic unmasking:** Once all assigned rater tokens have submitted, the server inverts `raterMasks[token][choiceIndex]` and writes an immutable receipt containing timestamps, verbatim rationales, and per-candidate vote totals.
4. **Tamper-evident audit export:** Each exported Review Receipt includes a canonical JSON summary binding the prompt, both anonymized candidate texts, each rater's assigned permutation mask, their locked rationale, and the unmasked tally. Because the receipt records both the raw UI choice (`A`/`B`/`tie`) and the server-side mask that produced the unmasked winner, an external reviewer can re-verify every room tally independently without trusting the UI frontend or asking raters to re-vote.

---

## 4. Honest Operational Boundaries & Statistical Limits

- **Relative pairwise judgment, not absolute truth:** A blinded `2–0` preference win proves that two human raters preferred Candidate X over Candidate Y on a specific rubric without order or label bias. It does **not** prove Candidate X is factually error-free on unseen queries.
- **Formatting tells require upstream normalization:** If Candidate X always emits Markdown tables with bold headers while Candidate Y emits plain paragraphs, attentive raters may still infer authorship from visual style. ReviewReceipt strips model headers, but teams should also normalize output formatting before creating rooms.
- **Small-sample variance:** Complementary masking (`order1 !== order2`) eliminates systematic column primacy bias across paired raters, yet statistical significance still requires enough distinct prompts (e.g., `>= 30` representative queries) rather than extrapolating from 3 cherry-picked examples.

---

## 5. Unseen Diagnostic Self-Check (`学习观` Transfer Test)

> **Check your model on an unseen scenario:**
>
> A developer builds a blind A/B UI in React by fetching `{ candidateA: { model: "gpt-new", text: "..." }, candidateB: { model: "baseline", text: "..." } }` from `/api/room`, randomly shuffling the array inside `useEffect()` in the browser, and simply not rendering the `.model` property in JSX.
>
> 1. Why does this design fail ReviewReceipt's blind-evaluation boundary even though the UI displays neutral labels `"Option 1"` and `"Option 2"`?
> 2. If 10 pairs are evaluated by 2 raters using independent coin-flips (`Math.random() < 0.5`) instead of complementary masks (`order1 !== order2`), what failure can still occur on small review sets?
>
> *Check yourself:* (1) Sending `.model` to the browser leaks candidate identity in the Network tab and React state, and client-side shuffling cannot prove server-enforced permutation integrity. (2) Independent coin flips across 2 raters give both raters the exact same column order 50% of the time—allowing left-column primacy bias to double-count rather than cancel out as guaranteed by `order1 !== order2`.
