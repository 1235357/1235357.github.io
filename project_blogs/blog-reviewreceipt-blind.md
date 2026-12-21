---
title: "ReviewReceipt: What does a two-person preference tell you?"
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

<a id="reviewreceipt-deepspace-order-masked-blind-evaluation-and-tamper-evident-human-adjudication-ballots"></a>

# ReviewReceipt: What does a two-person preference tell you?

Two reviewers grade the same pair of answers: one picks **A** and the other picks **B**. If they viewed the pair in opposite orders, those opposite letters mean complete agreement. Counterbalanced blind evaluation freezes the rubric, assigns complementary orders (`Order 1` vs `Order 2`), and reveals candidate identities only after both votes lock.

<a id="1-architecture-server-sealed-identities-complementary-order-masking"></a>

## Seal identities behind complementary orders

The server binds two distinct registered reviewers to one random presentation order and its exact reverse, withholding candidate IDs, peer votes, and reasons until both lock.

<figure class="kunling-figure" id="reviewreceipt-blind-ballot-flow-figure">
<div class="diagram-scroll-frame"><img src="figures/reviewreceipt-blind-ballot-flow.svg" alt="Two reviewers see opposite orders; server unmasks candidate identities only after both ballots lock." loading="eager" decoding="async"></div>
<figcaption><strong>Figure 1. Complementary orders to unmasked receipt.</strong> Compare opposite slot assignments in the middle with server-mapped identities revealed only after both locks. <a href="figures/reviewreceipt-blind-ballot-flow.svg">SVG</a> · <a href="figures/reviewreceipt-blind-ballot-flow.drawio">Draw.io</a></figcaption>
</figure>

<a id="2-worked-permutation-trace-why-order1-order2-cancels-column-bias"></a>

## Unmask visible slots back to candidates

<figure class="kunling-figure" id="reviewreceipt-permutation-unmask-figure">
<div class="diagram-scroll-frame"><img src="figures/reviewreceipt-permutation-unmask.svg" alt="Candidate 2 appears in slot B for Order 1 and slot A for Order 2; votes B and A both map to Candidate 2." loading="eager" decoding="async"></div>
<figcaption><strong>Figure 2. Trace Candidate 2 across swapped slots.</strong> Order 1 votes B and Order 2 votes A—both unmask to Candidate 2. <a href="figures/reviewreceipt-permutation-unmask.svg">SVG</a> · <a href="figures/reviewreceipt-permutation-unmask.drawio">Draw.io</a></figcaption>
</figure>

| Assignment | Slot A | Slot B | Agreement (`B`, `A`) | Position bias (`A`, `A`) |
|---|---|---|---|---|
| Order 1 (Reviewer 1) | Candidate 1 | Candidate 2 | `B` → **Candidate 2** | `A` → **Candidate 1** |
| Order 2 (Reviewer 2) | Candidate 2 | Candidate 1 | `A` → **Candidate 2** | `A` → **Candidate 2** |

Each candidate holds Slot A once, so pure first-slot bias splits instead of faking consensus (ties stay separate; order balance alone never proves factual accuracy).

<a id="3-concrete-server-to-client-payload-boundary-srcactionsblindts"></a>

## Separate locked ballots from progress sync

Locked ballots are immutable; a separate progress receipt carries only room and reviewer IDs so sync retries never leak votes or trigger re-voting:

| State | Exposed payload |
|---|---|
| 1 vote locked | Submission count and caller's lock status only |
| 2 votes locked | Candidate IDs, answers, visible votes, mapped choices, reasons |
| Export | Raw JSON or readable text receipt (no cryptographic attestation) |

<a id="4-honest-operational-boundaries-statistical-limits"></a>

## Applied in ReviewReceipt

In my React + Hono app, the [public demo](https://scopecheck-zye.app.space/) compares two illustrative edits for Zebra's [Soft Scan Trigger](https://techdocs.zebra.com/datawedge/15-0/guide/api/softscantrigger/) doc in two local slots, while the authenticated room enforces registered membership; shipping a preferred edit still requires verifying technical claims against the official guide.

*Scope & attribution:* Repo tests verify local permutation mapping, lock immutability, and payload gating; multi-account production collaboration remains outside local validation. [Demo](https://github.com/1235357/reviewreceipt-deepspace/blob/b123d672b911a29da43ff9708fbeec68d1a548b5/src/scope/blind-demo.ts) · [Actions](https://github.com/1235357/reviewreceipt-deepspace/blob/b123d672b911a29da43ff9708fbeec68d1a548b5/src/actions/blind.ts#L17-L44) · [Tests](https://github.com/1235357/reviewreceipt-deepspace/blob/b123d672b911a29da43ff9708fbeec68d1a548b5/src/actions/blind.test.ts#L24-L32) · [Schema](https://github.com/1235357/reviewreceipt-deepspace/blob/b123d672b911a29da43ff9708fbeec68d1a548b5/src/schemas/blind-schema.ts) · [Formatter](https://github.com/1235357/reviewreceipt-deepspace/blob/b123d672b911a29da43ff9708fbeec68d1a548b5/src/scope/decision-receipt.ts) · [README](https://github.com/1235357/reviewreceipt-deepspace/blob/b123d672b911a29da43ff9708fbeec68d1a548b5/README.md)

<a id="5-unseen-diagnostic-self-check-transfer-test"></a>

## Check yourself {#quick-self-check}

<div class="gz-callout is-verify">
<p class="gz-callout-title">Unseen unmasking check</p>
<p>Reviewer 1 sees <code>[K, L]</code> and votes <strong>B</strong>; Reviewer 2 sees <code>[L, K]</code> and picks <strong>Tie</strong> over conflicting SDK versions. What does the receipt report, and what comes next?</p>
</div>

<details>
<summary>Check yourself</summary>
<p>Vote 1 maps to <strong>L</strong> and Vote 2 maps to <code>null</code> (tie), yielding disagreement with no winner. Confirm the target SDK version and verify matching official docs under the same rubric before shipping.</p>
</details>
