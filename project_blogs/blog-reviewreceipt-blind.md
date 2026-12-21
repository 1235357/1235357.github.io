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

Two reviewers grade the exact same pair of draft answers. Reviewer 1 picks **A** and Reviewer 2 picks **B**. At first glance they split down the middle—until you check presentation order and discover each reviewer saw the pair reversed, meaning opposite letters represent complete agreement on the same candidate.

Counterbalanced blind evaluation eliminates left-column habits and peer anchoring by freezing the rubric, assigning complementary orders (`Order 1` vs `Order 2`), and keeping candidate identities sealed on the server until both ballots lock.

<a id="1-architecture-server-sealed-identities-complementary-order-masking"></a>

## Seal identities behind complementary orders

The server binds two distinct registered reviewers to one random presentation order and its exact reverse, withholding candidate IDs, peer votes, and written rationales until both participants lock their choices.

Read Figure 1 from left to right: the middle panels show each reviewer seeing opposite slot assignments without candidate metadata, and the right panel reveals server-mapped identities only after both lock gates close.

<figure class="kunling-figure" id="reviewreceipt-blind-ballot-flow-figure">
<div class="diagram-scroll-frame"><img src="figures/reviewreceipt-blind-ballot-flow.svg" alt="Two reviewers see opposite orders; server unmasks candidate identities only after both ballots lock." loading="eager" decoding="async"></div>
<figcaption><strong>Figure 1 — Complementary orders to unmasked receipt.</strong> Opposite slot assignments stay sealed on the server until both ballots lock, then unmask into one decision receipt. <a href="figures/reviewreceipt-blind-ballot-flow.svg">SVG →</a> · <a href="figures/reviewreceipt-blind-ballot-flow.drawio">Draw.io →</a></figcaption>
</figure>

<a id="2-worked-permutation-trace-why-order1-order2-cancels-column-bias"></a>

## Unmask visible slots back to candidates

Figure 2 traces Candidate 2 across swapped slots: Order 1 displays Candidate 2 in Slot B while Order 2 puts it in Slot A, so votes `B` and `A` unmask to the same winner while mindless first-column clicks (`A`, `A`) diverge into disagreement.

<figure class="kunling-figure" id="reviewreceipt-permutation-unmask-figure">
<div class="diagram-scroll-frame"><img src="figures/reviewreceipt-permutation-unmask.svg" alt="Candidate 2 appears in slot B for Order 1 and slot A for Order 2; votes B and A both map to Candidate 2." loading="eager" decoding="async"></div>
<figcaption><strong>Figure 2 — Tracing Candidate 2 across swapped slots.</strong> Order 1 votes B and Order 2 votes A—both unmask to Candidate 2, while column-biased (A, A) votes split. <a href="figures/reviewreceipt-permutation-unmask.svg">SVG →</a> · <a href="figures/reviewreceipt-permutation-unmask.drawio">Draw.io →</a></figcaption>
</figure>

| Assignment | Slot A | Slot B | Agreement (`B`, `A`) | Position bias (`A`, `A`) |
|---|---|---|---|---|
| Order 1 (Reviewer 1) | Candidate 1 | Candidate 2 | `B` → **Candidate 2** | `A` → **Candidate 1** |
| Order 2 (Reviewer 2) | Candidate 2 | Candidate 1 | `A` → **Candidate 2** | `A` → **Candidate 2** |

You can test the slot-unmasking rule locally in five lines of JavaScript:

```js
function unmask(order, vote) {
  if (vote === 'TIE') return null;
  return order[vote === 'A' ? 0 : 1];
}
// unmask(['C1','C2'], 'B') === 'C2' && unmask(['C2','C1'], 'A') === 'C2'
```

Because each candidate holds Slot A once, pure first-slot bias splits instead of faking consensus. Ties stay explicitly `null`, and order balance alone never proves factual accuracy.

<a id="3-concrete-server-to-client-payload-boundary-srcactionsblindts"></a>

## Separate locked ballots from progress sync

Once submitted, a ballot is immutable ([src/actions/blind.ts](https://github.com/1235357/reviewreceipt-deepspace/blob/b123d672b911a29da43ff9708fbeec68d1a548b5/src/actions/blind.ts#L17-L44)). Progress synchronization carries only room and reviewer status so network retries never leak a peer's vote or allow re-voting:

| State | Exposed payload |
|---|---|
| 1 vote locked | Submission count and caller's lock status only |
| 2 votes locked | Candidate IDs, answers, visible votes, mapped choices, reasons |
| Export | Raw JSON or readable text receipt (no cryptographic attestation) |

<a id="4-honest-operational-boundaries-statistical-limits"></a>

## How ReviewReceipt seals and unmasks ballots {#applied-in-reviewreceipt}

I built ReviewReceipt as a React and Hono web app. Its [public demo](https://scopecheck-zye.app.space/) compares two illustrative edits for Zebra's [Soft Scan Trigger](https://techdocs.zebra.com/datawedge/15-0/guide/api/softscantrigger/) page across two local slots, while authenticated rooms restrict voting to distinct registered members. Local unit tests ([blind.test.ts](https://github.com/1235357/reviewreceipt-deepspace/blob/b123d672b911a29da43ff9708fbeec68d1a548b5/src/actions/blind.test.ts#L24-L32)) verify permutation mapping, lock immutability, and pre-reveal payload gating; multi-account production collaboration sits outside local tests, and shipping a winning edit still requires verifying technical claims against official docs. Next, [Chapter 2](blog-reviewreceipt-02-no-winner.html) handles the edge case where both reviewers agree on a tie.

<a id="5-unseen-diagnostic-self-check-transfer-test"></a>

## What happens when one blind reviewer picks a slot and the other calls a tie? {#quick-self-check}

Reviewer 1 sees `[K, L]` and votes **B**; Reviewer 2 sees `[L, K]` and chooses **Tie** because the ticket cites conflicting software development kit (SDK) versions. What does the unmasked receipt report, and what comes next?

<details>
<summary>Check yourself</summary>
<p>Vote 1 unmasks to <strong>L</strong> and Vote 2 maps to <code>null</code> (tie), yielding disagreement with no winner. Confirm the target SDK version and verify matching official docs under the same rubric before shipping.</p>
</details>
