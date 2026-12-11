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

Two people review the same pair of answers. One picks Answer A and the other picks Answer B. They may agree because they saw the candidates in different orders. ReviewReceipt records each choice against the reviewer's own order, then maps both choices back to the original candidates.

Try the public example with a real question about an on-screen barcode trigger. The two proposed documentation edits and the two review slots are illustrative. Freeze the question and rubric before voting, then see how swapping the order changes the meaning of A and B. [ReviewReceipt example](https://scopecheck-zye.app.space/) · [Example packet and order mapping](https://github.com/1235357/reviewreceipt-deepspace/blob/b123d672b911a29da43ff9708fbeec68d1a548b5/src/scope/blind-demo.ts)

<a id="1-architecture-server-sealed-identities-complementary-order-masking"></a>

## Give each reviewer the same question and a different order

The signed-in workspace assigns two distinct registered reviewers and stores one random first order plus its opposite. While either ballot is pending, the owner can see progress. Each reviewer can see the frozen question, criteria and answers labeled A and B in their assigned order. The candidate identity fields, the other reviewer's choice and their reasons are withheld until both votes are locked. [Room creation and reader-specific view](https://github.com/1235357/reviewreceipt-deepspace/blob/b123d672b911a29da43ff9708fbeec68d1a548b5/src/actions/blind.ts#L17-L44)

<figure class="kunling-figure" id="reviewreceipt-blind-ballot-flow-figure">
<div class="diagram-scroll-frame"><img src="figures/reviewreceipt-blind-ballot-flow.svg" alt="Two reviewers receive the same answer pair in opposite orders. Only after both choices and reasons are stored does the application map those choices back to the original candidates and show a result." loading="eager" decoding="async"></div>
<figcaption><strong>Figure 1. From assigned answer order to a review result.</strong> Compare the assigned slots in the middle with the mapped result on the right. The exported receipt records the comparison. <a href="figures/reviewreceipt-blind-ballot-flow.svg">Open full-size SVG</a> · <a href="figures/reviewreceipt-blind-ballot-flow.drawio">Editable Draw.io source</a></figcaption>
</figure>

<a id="2-worked-permutation-trace-why-order1-order2-cancels-column-bias"></a>

## Map two visible answers back to the candidates

<figure class="kunling-figure" id="reviewreceipt-permutation-unmask-figure">
<div class="diagram-scroll-frame"><img src="figures/reviewreceipt-permutation-unmask.svg" alt="Illustrative trace. Reviewer 1 sees Candidate 2 in slot B and votes B. Reviewer 2 sees Candidate 2 in slot A and votes A. Both votes therefore map to Candidate 2." loading="lazy" decoding="async"></div>
<figcaption><strong>Figure 2. Follow the same candidate through the swap.</strong> Circle Candidate 2 in both reviewer rows. After the two votes lock, trace each chosen label to the candidate it actually identifies. The example uses two hypothetical votes. <a href="figures/reviewreceipt-permutation-unmask.svg">Open full-size SVG</a> · <a href="figures/reviewreceipt-permutation-unmask.drawio">Editable Draw.io source</a></figcaption>
</figure>

| Reviewer | Visible Answer A | Visible Answer B | Example vote | Mapped choice |
| :--- | :--- | :--- | :--- | :--- |
| 1 | Candidate 1 | Candidate 2 | B | Candidate 2 |
| 2 | Candidate 2 | Candidate 1 | A | Candidate 2 |

Now give both reviewers an A vote. The first vote maps to Candidate 1 and the second to Candidate 2. Both candidates occupy the first position once. This balances position exposure for that pair. It cannot tell you how much position, answer style or prior familiarity influenced either reviewer. A tie stays separate from a vote for either candidate. [Mapping logic and order tests](https://github.com/1235357/reviewreceipt-deepspace/blob/b123d672b911a29da43ff9708fbeec68d1a548b5/src/actions/blind.test.ts#L24-L32)

<a id="3-concrete-server-to-client-payload-boundary-srcactionsblindts"></a>

## Separate a saved vote from a progress update

After a reviewer locks a choice and a reason, another action cannot overwrite it with a different choice or rationale. The separate progress receipt carries the room and reviewer identifiers for participants. It has no choice or reason. If progress fails to sync after the ballot saves, the ballot remains recorded and the reviewer can resync without voting again. [Vote and progress actions](https://github.com/1235357/reviewreceipt-deepspace/blob/b123d672b911a29da43ff9708fbeec68d1a548b5/src/actions/blind.ts#L45-L62) · [Progress receipt schema](https://github.com/1235357/reviewreceipt-deepspace/blob/b123d672b911a29da43ff9708fbeec68d1a548b5/src/schemas/blind-schema.ts)

| Moment | What the reader can use |
| :--- | :--- |
| One vote is locked | Submitted count and their own locked state. |
| Both votes are locked | The candidate identities, original answers, both visible choices, mapped choices and reasons. |
| Results are exported | Raw result JSON for inspection or a readable receipt showing the question, criteria, result and reasons. |

The readable receipt is a text export of the revealed review. The app also offers a raw JSON export. These describe the result and its reasoning. They provide no cryptographic attestation. [Workspace export and result view](https://github.com/1235357/reviewreceipt-deepspace/blob/b123d672b911a29da43ff9708fbeec68d1a548b5/src/pages/%28app%29/%28protected%29/blind.tsx) · [Readable receipt formatter](https://github.com/1235357/reviewreceipt-deepspace/blob/b123d672b911a29da43ff9708fbeec68d1a548b5/src/scope/decision-receipt.ts)

<a id="4-honest-operational-boundaries-statistical-limits"></a>

## Decide what the agreement supports

The result tells you what two reviewers preferred under a particular question and rubric. To adopt the barcode note, check the selected claims against the versioned Soft Scan Trigger guide and the supported device configuration. The no-account comparison runs in two slots on the same device. The authenticated workspace has registered reviewers and membership checks. The public repository records local validation scope and leaves full production multi-account collaboration unverified. [Official Soft Scan Trigger guide](https://techdocs.zebra.com/datawedge/15-0/guide/api/softscantrigger/) · [Project verification scope](https://github.com/1235357/reviewreceipt-deepspace/blob/b123d672b911a29da43ff9708fbeec68d1a548b5/README.md)

<a id="5-unseen-diagnostic-self-check-transfer-test"></a>

## Try a new review pair

Reviewer 1 sees `[K, L]` and votes B. Reviewer 2 sees `[L, K]` and selects tie because the two answers cite different SDK versions. Predict what the receipt can say when both votes have been recorded. What evidence would you seek before shipping?

<details>
<summary>Check yourself</summary>

The first vote maps to L. The second records no candidate, so the outcomes differ. Neither visible slot label can settle which SDK version the prompt concerns. Verify the requested version and the relevant official sections under the same frozen rubric before deciding.

</details>
