---
title: "CS 496: How to audit an evidence handoff"
category: "Evaluation & Systems"
domain: "evidence-handoff-audit"
status: "published"
created: "2026-12-11"
updated: "2026-12-11"
source_type: "multi-chapter-tutorial"
metadata_version: "2"
tags:
  - CS 496
  - Evidence Review
  - Source Identity
---

# CS 496: How to audit an evidence handoff

You receive `handoff.html`, `handoff.json`, and `COMPLETE.json`. The report quotes a support guide and says the documented prerequisites are met. A draft then claims that a specific recovery step works over Bluetooth. Follow the same passage from the report back to the capture before approving that claim. You will need to check the files, the identity of the chosen excerpt, and the scope of the sentence the draft relies on. [Read the CS 496 prototype case study](projects/cs496-support-evidence-gate.html)

## Follow the quoted text back to the selection

Start with `COMPLETE.json`. Its file list records the byte count and SHA-256 digest of each output member. Recompute them from the received files and check the directory contains exactly the listed members plus the receipt. Then open the `Selected evidence` section of the HTML report. Find the same passage under `selected_passages` in `handoff.json`. The HTML shows the source, anchor, retrieval lane, excerpt digest, raw capture digest, and quoted excerpt. [Bundle format](https://github.com/1235357/cs496-evidence-agent/blob/1d1479b95f28fdc1db6be34d74118c67f960fff5/CASE_WORKBENCH.md) · [Handoff renderer](https://github.com/1235357/cs496-evidence-agent/blob/1d1479b95f28fdc1db6be34d74118c67f960fff5/reviewer_handoff.py#L77-L89)

When the original inputs are available, recompute the review from the original manifest, captures, and explicit judgment. Locate the same lane, URL, anchor, `text_sha256`, and `capture_blob`, then compare the normalized excerpt. The implementation requires exactly one matching candidate and checks the original bytes against the retrieval trace. The originating review also binds to the case question and the reviewed scope. These checks can catch a selection copied from another question or a different snapshot of the same URL. [Selection and raw capture checks](https://github.com/1235357/cs496-evidence-agent/blob/1d1479b95f28fdc1db6be34d74118c67f960fff5/retrieval_review.py#L23-L68) · [Passage reconstruction](https://github.com/1235357/cs496-evidence-agent/blob/1d1479b95f28fdc1db6be34d74118c67f960fff5/reviewer_handoff.py#L15-L30)

## Decide what the receipt lets you conclude

Use this fictional capture to practice reading the boundary. The passage says, “On devices with recovery module X, connect by USB before starting recovery.” The technician reported module X. The draft says, “Recovery works over Bluetooth when module X is present.”

| What you observe | What that check establishes | What to do next |
| --- | --- | --- |
| The bundle file count, byte lengths, and hashes match. | The outputs correspond to the delivered completion receipt. | Trace the quote back to the selection and source. |
| The URL and heading are the same, but the excerpt digest changed. | The old selection identifies different bytes. | Reinspect the captured source and review a fresh selection. |
| The excerpt matches and the device report satisfies the module rule. | The reported module satisfies the bound comparison. | Read the connection requirement in the passage. |
| The draft asserts Bluetooth support and the passage instructs the reader to connect by USB. | The passage supports a USB instruction. Bluetooth still needs applicable evidence. | Hold the draft, find a source that covers Bluetooth, or narrow the answer to what the passage supports. |

The distinction is represented in the actual handoff. The selected passage and caller judgments appear alongside fields for answer approval, source authenticity, and semantic entailment. Semantic entailment asks whether the source actually supports the sentence the draft makes. The offline handoff keeps those verification and approval flags false. [Handoff fields](https://github.com/1235357/cs496-evidence-agent/blob/1d1479b95f28fdc1db6be34d74118c67f960fff5/reviewer_handoff.py#L44-L59)

### Reproduce the two identity checks

From a checkout of the linked source, run the two public tests. The first recomputes an explicitly selected passage and compares the handoff's decision trace and selected binding with the recomputed result. It also checks the handoff flags. The second rejects a selection after the scope digest is replaced. The USB exercise above is a separate teaching fixture. [Public test cases](https://github.com/1235357/cs496-evidence-agent/blob/1d1479b95f28fdc1db6be34d74118c67f960fff5/test_reviewer_handoff.py#L26-L43)

```text
python -B -m unittest -v test_reviewer_handoff.HandoffTests.test_selected_recomputed test_reviewer_handoff.HandoffTests.test_stale_rejected
```

## Try the audit on an unchanged URL

A second technician sends the same product guide URL and anchor. They say a paragraph was shortened. The fresh handoff verifies against its own completion receipt, but someone used the previous review to approve the new draft. What two comparisons would you make before using the draft?

<details>
<summary>Check yourself</summary>
<p>First compare the fresh normalized excerpt digest and raw capture digest with the passage bound to the previous judgment, then check that the question and scope still match. If the selected text changed, review the new selection. Second compare each consequential draft claim with the newly reviewed quote in its applicable edition and operation. A fresh completion receipt establishes which files arrived. The sentence itself still needs support from the excerpt.</p>
</details>

[Revisit how CS 496 compares a reviewed rule with reported device state](blog-cs496-evidence-agent.html)
