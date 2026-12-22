---
title: "ReviewReceipt: What does a two-person preference tell you?"
category: "Evaluation & Systems"
domain: "blind-human-evaluation"
status: "published"
created: "2026-10-28"
updated: "2026-12-21"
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

Suppose a job listing says, “Start in January. You can stay through the summer.” You can only start in June. Which summary would help you decide whether to apply?

1. **Summer internship available.**
2. **January start required. Summer extension optional.**

I’d pick the second. The first gets the season right and leaves out the detail that decides whether I can take the job.

Now give those summaries to two reviewers. One clicks **B**, the other clicks **A**. Before you call that a split decision, check what each person saw.

<a id="1-architecture-server-sealed-identities-complementary-order-masking"></a>

## Give both readers the same question

In ReviewReceipt I can set one rule before either person votes. For this example the rule is “Keep the required start date distinct from any optional extension.” That gives the reviewers a reason to prefer a longer answer even if they usually like concise writing.

The server picks an order for the first reviewer and reverses it for the second. It shows each person the drafts without author labels or the other person’s vote. Follow the two middle panels in Figure 1. The same answer changes places.

<figure class="kunling-figure" id="reviewreceipt-blind-ballot-flow-figure">
<div class="diagram-scroll-frame"><img src="figures/reviewreceipt-blind-ballot-flow.svg" alt="Two reviewers see opposite orders; server unmasks candidate identities only after both ballots lock." loading="eager" decoding="async"></div>
<figcaption><strong>Figure 1 — Complementary orders to unmasked receipt.</strong> Opposite slot assignments stay sealed on the server until both ballots lock, then unmask into one decision receipt. <a href="figures/reviewreceipt-blind-ballot-flow.svg">SVG →</a> · <a href="figures/reviewreceipt-blind-ballot-flow.drawio">Draw.io →</a></figcaption>
</figure>

<a id="2-worked-permutation-trace-why-order1-order2-cancels-column-bias"></a>

## Track the January requirement across both screens

In Figure 2, follow Candidate 2. That’s the summary that mentions January. The first reviewer finds it under B. The second finds it under A.

<figure class="kunling-figure" id="reviewreceipt-permutation-unmask-figure">
<div class="diagram-scroll-frame"><img src="figures/reviewreceipt-permutation-unmask.svg" alt="Candidate 2 appears in slot B for Order 1 and slot A for Order 2; votes B and A both map to Candidate 2." loading="eager" decoding="async"></div>
<figcaption><strong>Figure 2 — Tracing Candidate 2 across swapped slots.</strong> Order 1 votes B and Order 2 votes A—both unmask to Candidate 2, while two first-column clicks (A, A) split. <a href="figures/reviewreceipt-permutation-unmask.svg">SVG →</a> · <a href="figures/reviewreceipt-permutation-unmask.drawio">Draw.io →</a></figcaption>
</figure>

| Assignment | Slot A | Slot B | Agreement (`B`, `A`) | Both click A (`A`, `A`) |
|---|---|---|---|---|
| Order 1 (Reviewer 1) | Candidate 1 | Candidate 2 | `B` → **Candidate 2** | `A` → **Candidate 1** |
| Order 2 (Reviewer 2) | Candidate 2 | Candidate 1 | `A` → **Candidate 2** | `A` → **Candidate 2** |

Run the three pairs below. Then change the first pair from B, A to B, B. Can you predict which reviewer will switch summaries? This small JavaScript example reproduces the mapping for the two orders in the table. The server uses lowercase `tie` when a reviewer abstains.

```js
function answer(order, vote) {
  if (vote === 'tie') return null;
  if (vote !== 'A' && vote !== 'B') throw Error('Unknown vote');
  return order[vote === 'A' ? 0 : 1];
}
for (const [first, second] of [['B', 'A'], ['A', 'A'], ['B', 'tie']]) {
  console.log(answer([1, 2], first), answer([2, 1], second));
}
```

```text
2 2
1 2
2 null
```

The first pair agreed on the January summary. The second pair both clicked the first column and ended up with different answers. Reversing the order makes that pattern visible. Two clicks alone can’t tell us whether either person had a habit of choosing the first column.

<a id="3-concrete-server-to-client-payload-boundary-srcactionsblindts"></a>

## What can the second reviewer see?

Suppose the first person has already voted. The [room handler](https://github.com/1235357/reviewreceipt-deepspace/blob/b123d672b911a29da43ff9708fbeec68d1a548b5/src/actions/blind.ts#L17-L44) returns the question, the rule, the number of votes and whether the caller has voted. A reviewer also gets the drafts in their assigned order. The owner sees the progress without the reviewers’ choices.

Once both votes are in, the room reveals the answer identities, each vote, the answer number it mapped to and the written reasons. I’d read the reasons first. If both reviewers picked Candidate 2 because it sounded more formal, I’d still need to check whether January really was mandatory.

<a id="4-honest-operational-boundaries-statistical-limits"></a>

## How ReviewReceipt seals and unmasks ballots {#applied-in-reviewreceipt}

I built ReviewReceipt as a React and Hono web app. Its [public demo](https://scopecheck-zye.app.space/) compares two illustrative edits for Zebra's [Soft Scan Trigger](https://techdocs.zebra.com/datawedge/15-0/guide/api/softscantrigger/) page across two local slots, while authenticated rooms restrict voting to distinct registered members. Local unit tests ([blind.test.ts](https://github.com/1235357/reviewreceipt-deepspace/blob/b123d672b911a29da43ff9708fbeec68d1a548b5/src/actions/blind.test.ts#L24-L32)) cover the two orders, locked votes and what the server returns before the reveal. To see why two people can also agree without selecting either draft, try [the four vote pairs in Chapter 2](blog-reviewreceipt-02-no-winner.html).

<a id="5-unseen-diagnostic-self-check-transfer-test"></a>

## What happens when one blind reviewer picks a slot and the other calls a tie? {#quick-self-check}

Reviewer 1 sees `[K, L]` and votes **B**; Reviewer 2 sees `[L, K]` and chooses **Tie** because the ticket cites conflicting software development kit (SDK) versions. What does the unmasked receipt report, and what comes next?

<details>
<summary>Check yourself</summary>
<p>Vote 1 unmasks to <strong>L</strong> and Vote 2 maps to <code>null</code> (tie), yielding disagreement with no winner. Confirm the target SDK version and verify matching official docs under the same rubric before shipping.</p>
</details>
