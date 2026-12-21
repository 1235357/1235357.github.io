---
title: "CS 496 Evidence Agent: When Do the Instructions Apply?"
category: "Evaluation & Systems"
domain: "version-aware-rag"
status: "published"
created: "2026-11-15"
updated: "2026-12-11"
source_type: "project-deep-dive"
metadata_version: "2.0"
tags:
  - CS 496
  - Precondition Gate
  - Version-Scoped RAG
  - Fail-Closed
  - Crash-Safe Workbench
---

<a id="cs-496-evidence-oriented-documentation-agent-deterministic-version-hardware-preconditions-before-llm-inference"></a>

# CS 496 Evidence Agent: When do the instructions apply?

A search returns the right procedure, yet the ticket never names the device's installed release. Confusing a document's edition with the caller's software turns accurate prose into unusable steps. A fail-closed precondition gate checks typed version and hardware bounds *before* any model drafts an answer.

<a id="1-architecture-precondition-gate-before-retrieval-and-generation"></a>

## Review the passage before checking the device

The offline workbench splits into **Inspect** (find candidate excerpts) and **Review** (recompute selection and bind a typed rule—minimum dotted version, integer platform, or exact component label—to product, edition, operation, URL, and excerpt hash).

<figure class="kunling-figure" id="cs496-version-precondition-gate-figure">
<div class="diagram-scroll-frame"><img src="figures/cs496-version-precondition-gate.svg" alt="Offline workbench reviews scope and excerpts, then checks typed prerequisites before optional drafting." loading="eager" decoding="async"></div>
<figcaption><strong>Figure 1. Prerequisite gate before drafting.</strong> Narrow scope, bind a reviewed excerpt into a typed rule, and verify device state before any provider path runs. <a href="figures/cs496-version-precondition-gate.svg">SVG</a> · <a href="figures/cs496-version-precondition-gate.drawio">Draw.io</a></figcaption>
</figure>

<a id="2-worked-execution-trace-three-inputs-three-distinct-gate-decisions"></a>

## Three-valued gate: UNKNOWN, UNMET, and MET

Fixture rule: release `>= 15.0.90`, platform `>= 15`, imager `X`. Holding platform and imager valid, three releases yield three deterministic verdicts:

| Reported release | Verdict | Emitted status |
|---|:-:|---|
| Omitted or `15.0` | `UNKNOWN` | `CLARIFY_PRECONDITION_STATE` (missing 3rd component) |
| `15.0.9` | `UNMET` | `DOCUMENTED_PRECONDITION_NOT_MET` (`9 < 90`) |
| `15.0.90` | `MET` | `REVIEW_CANDIDATE_PRECONDITIONS_MET` (unapproved candidate) |

Known `UNMET` overrides `UNKNOWN`—skip clarification when a device already fails. Even `MET` keeps `device_observation_verified` and `answer_approved` `false`.

<figure class="kunling-figure" id="cs496-precondition-decision-tree-figure">
<div class="diagram-scroll-frame"><img src="figures/cs496-precondition-decision-tree.svg" alt="Top: three-valued version check against 15.0.90. Bottom: exclusive writes sealed by COMPLETE.json." loading="eager" decoding="async"></div>
<figcaption><strong>Figure 2. Gate verdict versus write completion.</strong> Top: deterministic three-valued check against <code>15.0.90</code>. Bottom: exclusive directory writes sealed last by <code>COMPLETE.json</code>. <a href="figures/cs496-precondition-decision-tree.svg">SVG</a> · <a href="figures/cs496-precondition-decision-tree.drawio">Draw.io</a></figcaption>
</figure>

<a id="3-why-mkdirexist_okfalse-completejson-matters-for-workbench-reliability"></a>

## Crash-safe writes and scope-pinned rules

Exclusive directory and file creation writes `COMPLETE.json` (lengths + hashes) last; mid-write aborts leave no receipt, while `network_called`, `answer_approved`, and `publication_approved` stay `false`.

<a id="4-worked-corpus-admission-trace-why-high-cosine-fails-without-metadata-bounds"></a>
<a id="what-happens-when-met-still-yields-zero-admitted-chunks"></a>

High cosine similarity across editions or products still fails without matching metadata scope. Excerpt hashes pin exact bytes, and an empty rule set routes back to rule retrieval instead of guessing.

<a id="5-honest-operational-boundaries-scope-limits"></a>

## Applied in my CS 496 Evidence Agent

Built as an individual Northwestern CS 496 prototype (separate from the team [Forge × Zebra practicum](blog-zebra-techdocs.html)), pairing deterministic prerequisite checks with crash-safe offline handoffs before optional API drafting.

*Scope & attribution:* Authored fixtures verify local rule binding, three-valued gating, and partial-write detection; they do not benchmark live devices or open-ticket accuracy. [Repo](https://github.com/1235357/cs496-evidence-agent/tree/1d1479b95f28fdc1db6be34d74118c67f960fff5) · [Workbench](https://github.com/1235357/cs496-evidence-agent/blob/1d1479b95f28fdc1db6be34d74118c67f960fff5/CASE_WORKBENCH.md) · [Typed rules](https://github.com/1235357/cs496-evidence-agent/blob/1d1479b95f28fdc1db6be34d74118c67f960fff5/TYPED_PRECONDITIONS.md) · [Evaluator](https://github.com/1235357/cs496-evidence-agent/blob/1d1479b95f28fdc1db6be34d74118c67f960fff5/typed_precondition.py#L15-L53) · [Policy](https://github.com/1235357/cs496-evidence-agent/blob/1d1479b95f28fdc1db6be34d74118c67f960fff5/precondition_policy.py#L22-L61) · [Writer](https://github.com/1235357/cs496-evidence-agent/blob/1d1479b95f28fdc1db6be34d74118c67f960fff5/case_workbench.py#L41-L57) · [Tests](https://github.com/1235357/cs496-evidence-agent/blob/1d1479b95f28fdc1db6be34d74118c67f960fff5/test_typed_precondition.py#L1-L41)

<a id="6-unseen-diagnostic-self-check-transfer-test"></a>

## Check yourself {#quick-self-check}

<div class="gz-callout is-verify">
<p class="gz-callout-title">Unseen transfer check</p>
<p>A guide requires a minimum controller firmware and a specific sensor. A technician reports the matching sensor with blank firmware, then later reports firmware below the minimum. What must the gate return each time?</p>
</div>

<details>
<summary>Check yourself</summary>
<p>First return <code>UNKNOWN</code> and request the firmware version. Once an exact version falls below the minimum, return <code>UNMET</code> and block drafting—a matching sensor never offsets a missing or failed bound.</p>
</details>
