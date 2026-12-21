---
title: "ReviewReceipt: How can both reviewers agree without choosing a winner?"
category: "Evaluation & Systems"
domain: "blind-human-evaluation"
status: "published"
created: "2026-12-11"
updated: "2026-12-11"
source_type: "project-deep-dive"
metadata_version: "2.0"
tags:
  - ReviewReceipt
  - Human Adjudication
  - Result Exports
---

# ReviewReceipt: How can both reviewers agree without choosing a winner?

Two blind reviewers read a support ticket that forgets to mention the installed device version. Both click “Tie / cannot judge,” yet the raw exported JSON still contains `"agreement": true`. If a downstream script treats that boolean as permission to ship, it tries to promote a missing winner because `null === null` evaluates to `true`.

Shared abstention is not a winning preference—it is **Inconclusive**.

## Separate boolean equality from candidate selection

Keep raw vote equality distinct from a shippable decision by requiring two distinct reviewers and a non-null winning candidate ID:

<div class="compare-pair">
<div class="compare-card is-negative">
<p class="compare-title">Ship on <code>agreement: true</code></p>
<p><code>null === null</code> evaluates to <code>true</code>, turning missing-context ties into false wins.</p>
</div>
<div class="compare-card is-positive">
<p class="compare-title">Require distinct reviewers + non-null ID</p>
<p>Splits shared preference (<code>Aligned</code>) from shared abstention (<code>Inconclusive</code>).</p>
</div>
</div>

The server in [src/actions/blind.ts](https://github.com/1235357/reviewreceipt-deepspace/blob/b123d672b911a29da43ff9708fbeec68d1a548b5/src/actions/blind.ts#L34-L41) unmasks ties to `null` and sets raw `agreement` by comparing the two mapped values:

| Mapped choices | Raw `agreement` | Outcome | Owner action |
|---|:-:|---|---|
| `2`, `2` | `true` | **Aligned** | Verify Candidate 2 claims and rationales |
| `null`, `null` | `true` | **Inconclusive** | Supply missing version/criteria from reasons |
| `2`, `null` | `false` | **Disagreement** | Audit why Reviewer 1 accepted Candidate 2 |

You can verify all four cases—including duplicate reviewer rows—in seven lines of JavaScript:

```js
function classify(revealed, r1, r2) {
  if (!revealed || r1.reviewerId === r2.reviewerId) return 'Invalid';
  if (r1.choice === null && r2.choice === null) return 'Inconclusive';
  if (r1.choice !== null && r1.choice === r2.choice) return 'Aligned';
  return 'Disagreement';
}
```

## How ReviewReceipt exports classify shared ties {#applied-in-reviewreceipt-exports}

In ReviewReceipt, [decision-receipt.ts](https://github.com/1235357/reviewreceipt-deepspace/blob/b123d672b911a29da43ff9708fbeec68d1a548b5/src/scope/decision-receipt.ts#L4-L25) checks revealed state, distinct reviewer IDs, and a non-null mapped candidate before emitting **Aligned**, preserving the original question and written abstention reasons for a version-scoped re-run. Local receipt-formatter tests ([decision-receipt.test.ts](https://github.com/1235357/reviewreceipt-deepspace/blob/b123d672b911a29da43ff9708fbeec68d1a548b5/src/scope/decision-receipt.test.ts#L4-L9)) lock down these rules; for how complementary presentation orders unmask slots before export, see [Chapter 1](blog-reviewreceipt-blind.html).

## What if both agreeing rows share the same reviewer ID? {#quick-self-check}

A revealed export contains two Candidate 2 rows and `"agreement": true`, but both rows carry the exact same reviewer ID. What should the importer report?

<details class="chapter-note">
<summary>Check yourself</summary>
<p>Return no valid outcome and flag a duplicate-row defect; an aligned preference requires two distinct reviewer records from the room.</p>
</details>
