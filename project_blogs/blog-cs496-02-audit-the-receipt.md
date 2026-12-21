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

A review folder arrives with `handoff.html`, `handoff.json`, and a passing `COMPLETE.json` receipt showing every hardware prerequisite met. Alongside it sits a draft answer claiming device recovery works over Bluetooth—even though the quoted documentation sentence reads *"connect by USB before recovery."*

A valid SHA-256 cryptographic receipt proves the files arrived unmodified, not that the quoted sentence supports Bluetooth. Keep file integrity, excerpt identity, and semantic entailment as three separate audit checks.

## Separate hashes, selection replay, and entailment

Conflating intact files with verified claims lets an extrapolated answer slip past review simply because its checksums passed:

<div class="compare-pair">
<div class="compare-card is-negative">
<p class="compare-title">Receipt treated as claim approval</p>
<p>Treats valid SHA-256 hashes and a satisfied hardware rule as approval for an extrapolated Bluetooth claim.</p>
</div>
<div class="compare-card is-positive">
<p class="compare-title">Three-layer handoff audit</p>
<p>Verifies member digests, replays the unique <code>text_sha256</code> selection from raw captures, then checks entailment against the exact quote.</p>
</div>
</div>

First recompute byte lengths and SHA-256 digests against `COMPLETE.json` while rejecting any unindexed extra files. Next, trace each entry in `selected_passages` (`lane`, URL, anchor, `text_sha256`, `capture_blob`) back to a unique candidate in the raw capture manifest ([retrieval_review.py](https://github.com/1235357/cs496-evidence-agent/blob/1d1479b95f28fdc1db6be34d74118c67f960fff5/retrieval_review.py#L23-L68)).

Test those gates on a fictional teaching fixture—quote: *"On devices with module X, connect by USB before recovery"*; caller reports module X; draft claims *"Recovery works over Bluetooth with module X."*

| Audit check | What it proves | Next step |
|---|---|---|
| Sizes & SHA-256 match receipt | Bundle matches `COMPLETE.json` | Trace quote to raw capture |
| Same URL, changed `text_sha256` | Old review binds stale bytes | Re-review fresh capture |
| Quote matches + module X passes | Hardware rule is satisfied | Inspect transport claim |
| Draft says Bluetooth; quote says USB | Quote supports USB only | Hold draft or narrow to USB |

## How the CS 496 handoff verifier checks a bundle {#applied-in-the-cs-496-handoff-verifier}

In my individual CS 496 prototype ([reviewer_handoff.py](https://github.com/1235357/cs496-evidence-agent/blob/1d1479b95f28fdc1db6be34d74118c67f960fff5/reviewer_handoff.py#L44-L59)), `handoff.json` keeps `answer_approved`, source authenticity, and semantic entailment `false` offline so a bundle never masquerades as signed-off advice. The USB/Bluetooth example above is a teaching fixture; you can reproduce deterministic passage recomputation and stale-scope rejection locally against [test_reviewer_handoff.py](https://github.com/1235357/cs496-evidence-agent/blob/1d1479b95f28fdc1db6be34d74118c67f960fff5/test_reviewer_handoff.py#L26-L43):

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
