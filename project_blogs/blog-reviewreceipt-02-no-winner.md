---
title: "ReviewReceipt: How can both reviewers agree without choosing a winner?"
category: "Evaluation & Systems"
domain: "blind-human-evaluation"
status: "published"
created: "2026-12-11"
updated: "2026-12-21"
source_type: "project-deep-dive"
metadata_version: "2.0"
tags:
  - ReviewReceipt
  - Human Adjudication
  - Result Exports
---

# ReviewReceipt: How can both reviewers agree without choosing a winner?

Imagine a support team has two drafts of a reply. One tells the customer to install an update. The other says to keep the current version. The ticket leaves out the one detail both reviewers need. Which version is the customer running?

Both reviewers choose **Tie / cannot judge**. You open the result and find `"agreement": true`. Which reply would you send?

I’d ask the customer for the version first. To see why the report says the reviewers agree, follow what happens to their votes.

## What did each person actually choose?

In [Chapter 1](blog-reviewreceipt-blind.html), the two reviewers see the same drafts in opposite orders. For this example, the update instructions appear as A for one reader and B for the other.

| Reviewer | A | B | Click to recommend the update |
|---|---|---|---|
| First | Update | Keep | A |
| Second | Keep | Update | B |

The [server](https://github.com/1235357/reviewreceipt-deepspace/blob/b123d672b911a29da43ff9708fbeec68d1a548b5/src/actions/blind.ts#L34-L41) translates each letter back to the original answer number, called `canonical`. Here A and B both map to answer 1. A tie maps to `null`, meaning the reviewer picked neither answer.

The server compares the two numbers after that translation. In JavaScript, `null === null` is true too. That one comparison gives the same result for two very different conversations.

<div class="compare-pair">
<div class="compare-card is-positive">
<p class="compare-title">“We both picked Update.”</p>
<p>Both votes map to 1. Check the reviewers’ reasons against the release notes before sending the reply.</p>
</div>
<div class="compare-card is-negative">
<p class="compare-title">“We both need the version.”</p>
<p>Both votes map to <code>null</code>. Get the missing detail and review the drafts again.</p>
</div>
</div>

## Try four pairs of votes {#applied-in-reviewreceipt-exports}

The [receipt formatter](https://github.com/1235357/reviewreceipt-deepspace/blob/b123d672b911a29da43ff9708fbeec68d1a548b5/src/scope/decision-receipt.ts#L4-L25) checks whether the votes have been revealed and whether two different people voted. Then it checks what they chose.

Save the example as `votes.mjs` in the [project root](https://github.com/1235357/reviewreceipt-deepspace/tree/b123d672b911a29da43ff9708fbeec68d1a548b5) and run `node votes.mjs` with Node.js 24. I used sample votes with the answer numbers already filled in. The function that decides the outcome comes directly from the project.

```js
import { reviewOutcome } from './src/scope/decision-receipt.ts';

const a = { reviewerId: 'r1', choice: 'A', canonical: 1 };
const b = { reviewerId: 'r2', choice: 'B', canonical: 1 };
const tie = row => ({ ...row, choice: 'tie', canonical: null });

for (const results of [[a, b], [tie(a), tie(b)], [a, tie(b)], [a, a]]) {
  const equal = results[0].canonical === results[1].canonical;
  console.log(equal, reviewOutcome({ revealed: true, results }));
}
```

Here’s what I got. Read the first column as “Are the two values equal?” and the second as “What can I conclude?”

```text
true aligned
true inconclusive
false disagreement
true null
```

On the third line one person picked Update and the other abstained. The word `disagreement` can make it sound as though someone recommended Keep. Nobody did. I’d read the written reasons before asking the reviewers to resolve a dispute.

## Why does the last line say null? {#quick-self-check}

The last pair is `[a, a]`. What would go wrong if you counted it as two votes for Update?

<details class="chapter-note">
<summary>Check yourself</summary>
<p>Both rows belong to the same person. Here <code>null</code> means the formatter cannot produce a valid decision. Two different people who both abstain still produce a valid receipt marked <code>inconclusive</code>. Check the <a href="https://github.com/1235357/reviewreceipt-deepspace/blob/b123d672b911a29da43ff9708fbeec68d1a548b5/src/scope/decision-receipt.test.ts#L4-L9">receipt tests</a> for both cases.</p>
</details>
