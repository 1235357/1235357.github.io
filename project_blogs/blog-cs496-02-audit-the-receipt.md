---
title: "CS 496: How to audit an evidence handoff"
category: "Evaluation & Systems"
domain: "evidence-handoff-audit"
status: "published"
created: "2026-12-11"
updated: "2026-12-21"
source_type: "multi-chapter-tutorial"
metadata_version: "2"
tags:
  - CS 496
  - Evidence Review
  - Source Identity
---

# CS 496: How to audit an evidence handoff

Imagine reviewing a support reply before it goes to a customer. The customer has module X. Every hardware check passed. You open the draft and the manual side by side.

> **Draft:** Recovery works over Bluetooth with module X.

> **Manual:** On devices with module X, connect by USB before recovery.

Would you send the reply? Before you decide, consider one more fact. Every file in the review folder matches its recorded SHA-256 hash. Does that change your answer?

## What does a passing receipt tell you?

In this fictional case, the folder contains a readable report (`handoff.html`), the underlying records (`handoff.json`) and a list of expected files and fingerprints (`COMPLETE.json`). A perfect copy of a bad draft passes a file check.

<div class="compare-pair">
<div class="compare-card is-negative">
<p class="compare-title">Stop at the file check</p>
<p>The files match the receipt and the caller has module X. You send the draft. The caller now needs Bluetooth instructions the manual never supplied.</p>
</div>
<div class="compare-card is-positive">
<p class="compare-title">Read the instruction too</p>
<p>You find the original passage and underline the connection it specifies. You can tell the caller to connect by USB. Bluetooth would need its own source.</p>
</div>
</div>

Here is how I would review the folder.

1. **Check the files.** Compare the file list, byte lengths and SHA-256 hashes with `COMPLETE.json`. Stop if an extra file appears outside the list.
2. **Find the original sentence.** For each entry in `selected_passages`, use its `lane`, URL, anchor, `text_sha256` and `capture_blob` to locate exactly one match in the raw captures. [The selection code](https://github.com/1235357/cs496-evidence-agent/blob/1d1479b95f28fdc1db6be34d74118c67f960fff5/retrieval_review.py#L23-L68) shows how to repeat this search.
3. **Read the claim against the sentence.** Does the sentence support the advice? This is the *entailment* check. The manual specifies USB. It leaves the question of Bluetooth support open.

Try changing one detail at a time.

| Audit check | What it proves | Next step |
|---|---|---|
| Sizes & SHA-256 match receipt | Bundle matches `COMPLETE.json` | Trace quote to raw capture |
| Same URL, changed `text_sha256` | Old review binds stale bytes | Re-review fresh capture |
| Quote matches + module X passes | Hardware rule is satisfied | Inspect transport claim |
| Draft says Bluetooth, quote says USB | Bluetooth is unverified | Hold draft or narrow to USB |

## How the CS 496 handoff verifier checks a bundle {#applied-in-the-cs-496-handoff-verifier}

I built the offline verifier for my individual CS 496 project. [The handoff writer](https://github.com/1235357/cs496-evidence-agent/blob/1d1479b95f28fdc1db6be34d74118c67f960fff5/reviewer_handoff.py#L44-L59) leaves `answer_approved` set to `false` in `handoff.json`. The flags for source authenticity and semantic entailment also stay false. A reviewer still needs to check who published the manual and what it says.

To try the automated checks, run these two tests from the project directory. The first repeats passage selection. The second checks whether the verifier rejects a stale review. Both live in [test_reviewer_handoff.py](https://github.com/1235357/cs496-evidence-agent/blob/1d1479b95f28fdc1db6be34d74118c67f960fff5/test_reviewer_handoff.py#L26-L43).

```text
python -B -m unittest -v test_reviewer_handoff.HandoffTests.test_selected_recomputed test_reviewer_handoff.HandoffTests.test_stale_rejected
```

For the upstream three-valued precondition gate that creates these bundles, see [Chapter 1](blog-cs496-evidence-agent.html) or the [CS 496 project brief](projects/cs496-support-evidence-gate.html).

## Can a shortened page reuse an older passing review? {#quick-self-check}

A fresh capture keeps the same URL and anchor after a paragraph is shortened; its new `COMPLETE.json` passes, yet someone reuses the prior review. Which two checks must run first?

<details>
<summary>Check yourself</summary>
<p>First compare the new <code>text_sha256</code>, raw capture digest, and scope against the old review—changed bytes invalidate it. Second verify every consequential draft claim against the newly reviewed quote, since a receipt proves delivery, not entailment.</p>
</details>
