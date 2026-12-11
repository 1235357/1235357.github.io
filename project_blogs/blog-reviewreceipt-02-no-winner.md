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

Two reviewers are checking drafts of a device guide. Both select “Tie / cannot judge” because the question omits the device version. The raw ReviewReceipt result contains `agreement: true`. If a downstream report treats that field as permission to adopt a draft, it has no candidate to name. The readable receipt calls the same result **inconclusive**. [Server result fields](https://github.com/1235357/reviewreceipt-deepspace/blob/b123d672b911a29da43ff9708fbeec68d1a548b5/src/actions/blind.ts#L34-L41) · [Readable outcome and follow-up](https://github.com/1235357/reviewreceipt-deepspace/blob/b123d672b911a29da43ff9708fbeec68d1a548b5/src/scope/decision-receipt.ts#L4-L25)

## Read the two fields separately

The server maps a reviewer’s choice to an underlying candidate number. It uses `null` if the reviewer picked “Tie / cannot judge.” The exported `agreement` field compares those two mapped values for equality. The readable receipt checks first that the review is revealed and has results from two distinct reviewers. It then distinguishes a shared non-selection from a shared preference. [Outcome rules and test cases](https://github.com/1235357/reviewreceipt-deepspace/blob/b123d672b911a29da43ff9708fbeec68d1a548b5/src/scope/decision-receipt.test.ts#L4-L9)

| Mapped choices in a revealed review | Raw `agreement` | Readable outcome | What the owner can do |
| --- | --- | --- | --- |
| `2`, `2` | `true` | Aligned | Inspect the two reasons and verify the claims in candidate 2. |
| `null`, `null` | `true` | Inconclusive | Read the reasons to see what facts or criteria are missing. |
| `2`, `null` | `false` | Disagreement | Examine what the reviewer who selected candidate 2 treated as sufficient. |

Apply the middle row to the device guide. Both reasons mention the missing version. Keep the original question, criteria and reasons together in the receipt. Check the actual device version, then use it in a new comparison with a version-specific criterion. The first review documents the ambiguity it encountered. [Receipt formatter](https://github.com/1235357/reviewreceipt-deepspace/blob/b123d672b911a29da43ff9708fbeec68d1a548b5/src/scope/decision-receipt.ts#L17-L26)

## Try a damaged result file

A downstream importer receives a revealed result with two rows. Both list candidate 2, both have the same reviewer identifier, and the file says `agreement: true`. What should the importer report before anyone uses this result to choose a draft?

<details class="chapter-note">
<summary>Check your reasoning</summary>
<p>The outcome rule returns no outcome for two rows from the same reviewer. Investigate whether the importer duplicated a row and trace the result back to the room. Two matching values can only support an aligned preference once the records establish two distinct reviewers.</p>
</details>

[Read how the underlying candidate is identified](blog-reviewreceipt-blind.html)
