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

You receive `handoff.html`, `handoff.json`, and `COMPLETE.json` showing prerequisites met, alongside a draft claiming recovery works over Bluetooth. A valid receipt proves intact files—not that the quoted sentence entails Bluetooth. Check file integrity, excerpt identity, and semantic entailment as three separate gates.

## Separate hashes, selection replay, and entailment

<div class="compare-pair">
<div class="compare-card is-negative">
<p class="compare-title">Naive: receipt as claim approval</p>
<p>Treats valid SHA-256 hashes and a satisfied hardware rule as approval for an extrapolated Bluetooth claim.</p>
</div>
<div class="compare-card is-positive">
<p class="compare-title">Verified: three-layer audit</p>
<p>Verifies member digests, replays the unique <code>text_sha256</code> selection from raw captures, then checks entailment against the exact quote.</p>
</div>
</div>

Recompute byte counts and SHA-256 digests against `COMPLETE.json` (rejecting extra files), then match `selected_passages` (`lane`, URL, anchor, `text_sha256`, `capture_blob`) back to a single candidate in the original manifest.

Fictional boundary check—quote: *"On devices with module X, connect by USB before recovery"*; caller reports module X; draft claims *"Recovery works over Bluetooth with module X."*

| Audit check | What it proves | Next step |
|---|---|---|
| Sizes & SHA-256 match receipt | Bundle matches `COMPLETE.json` | Trace quote to raw capture |
| Same URL, changed `text_sha256` | Old review binds stale bytes | Re-review fresh capture |
| Quote matches + module X passes | Hardware rule is satisfied | Inspect transport claim |
| Draft says Bluetooth; quote says USB | Quote supports USB only | Hold draft or narrow to USB |

## Applied in the CS 496 handoff verifier

In CS 496, `handoff.json` keeps `answer_approved`, source authenticity, and semantic entailment `false` offline. Reproduce selection recomputation and stale-scope rejection locally:

```text
python -B -m unittest -v test_reviewer_handoff.HandoffTests.test_selected_recomputed test_reviewer_handoff.HandoffTests.test_stale_rejected
```

*Scope & attribution:* The USB/Bluetooth case is a teaching fixture; public unit tests verify deterministic passage recomputation and stale-scope rejection offline. [Case study](projects/cs496-support-evidence-gate.html) · [Bundle](https://github.com/1235357/cs496-evidence-agent/blob/1d1479b95f28fdc1db6be34d74118c67f960fff5/CASE_WORKBENCH.md) · [Renderer](https://github.com/1235357/cs496-evidence-agent/blob/1d1479b95f28fdc1db6be34d74118c67f960fff5/reviewer_handoff.py#L44-L59) · [Capture checks](https://github.com/1235357/cs496-evidence-agent/blob/1d1479b95f28fdc1db6be34d74118c67f960fff5/retrieval_review.py#L23-L68) · [Tests](https://github.com/1235357/cs496-evidence-agent/blob/1d1479b95f28fdc1db6be34d74118c67f960fff5/test_reviewer_handoff.py#L26-L43) · [Precondition gate](blog-cs496-evidence-agent.html)

## Check yourself {#quick-self-check}

A fresh capture keeps the same URL and anchor after a paragraph is shortened; its new `COMPLETE.json` passes, yet someone reuses the prior review. Which two checks must run first?

<details>
<summary>Check yourself</summary>
<p>First compare the new <code>text_sha256</code>, raw capture digest, and scope against the old review—changed bytes invalidate it. Second verify every consequential draft claim against the newly reviewed quote, since a receipt proves delivery, not entailment.</p>
</details>
