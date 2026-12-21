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

Both reviewers pick “Tie / cannot judge” because a ticket omits the device version—yet raw JSON reports `agreement: true`. Treating boolean equality as ship permission fails with no winning candidate; shared abstention is **Inconclusive**.

## Separate boolean equality from candidate selection

<div class="compare-pair">
<div class="compare-card is-negative">
<p class="compare-title">Naive: ship on <code>agreement: true</code></p>
<p><code>null === null</code> evaluates to <code>true</code>, turning missing-context ties into false wins.</p>
</div>
<div class="compare-card is-positive">
<p class="compare-title">Verified: require distinct reviewers + non-null ID</p>
<p>Splits shared preference (<code>Aligned</code>) from shared abstention (<code>Inconclusive</code>).</p>
</div>
</div>

The server unmasks ties to `null` and tests value equality for raw `agreement`:

| Mapped choices | Raw `agreement` | Outcome | Owner action |
|---|:-:|---|---|
| `2`, `2` | `true` | **Aligned** | Verify Candidate 2 claims and rationales |
| `null`, `null` | `true` | **Inconclusive** | Supply missing version/criteria from reasons |
| `2`, `null` | `false` | **Disagreement** | Audit why Reviewer 1 accepted Candidate 2 |

## Applied in ReviewReceipt exports

`decision-receipt.ts` enforces revealed state, two distinct reviewers, and a non-null candidate before emitting **Aligned**, preserving the original question and abstention reasons for a version-scoped re-run.

*Scope & attribution:* Covered by local receipt-formatter unit tests in ReviewReceipt. [Server](https://github.com/1235357/reviewreceipt-deepspace/blob/b123d672b911a29da43ff9708fbeec68d1a548b5/src/actions/blind.ts#L34-L41) · [Rules](https://github.com/1235357/reviewreceipt-deepspace/blob/b123d672b911a29da43ff9708fbeec68d1a548b5/src/scope/decision-receipt.ts#L4-L25) · [Tests](https://github.com/1235357/reviewreceipt-deepspace/blob/b123d672b911a29da43ff9708fbeec68d1a548b5/src/scope/decision-receipt.test.ts#L4-L9) · [Blind unmasking](blog-reviewreceipt-blind.html)

## Check yourself {#quick-self-check}

A revealed export has two Candidate 2 rows and `agreement: true`, but both rows carry the same reviewer ID. What should the importer report?

<details class="chapter-note">
<summary>Check yourself</summary>
<p>Return no valid outcome and flag a duplicate-row defect; aligned preference requires two distinct reviewer records from the room.</p>
</details>
