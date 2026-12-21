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

A search finds the exact setup procedure in a 15.0 manual, yet the support ticket never mentions which software release is installed on the caller's handheld. If a retrieval-augmented generation (RAG) assistant skips that check and starts drafting, accurate prose from the wrong edition turns into broken steps on the user's device.

Rather than hoping a language model notices a version footnote inside a prompt, a fail-closed precondition gate checks typed software and hardware bounds *before* any model inference runs.

<a id="1-architecture-precondition-gate-before-retrieval-and-generation"></a>

## Review the passage before checking the device

The offline workbench separates **Inspect** (searching candidate excerpts) from **Review** (recomputing passage selection and binding a typed rule—a minimum dotted version, an integer platform floor, or an exact component label—to the product, edition, operation, URL, and excerpt SHA-256 hash).

Follow Figure 1 from left to right: scope narrowing runs first, a human-reviewed excerpt binds a typed rule, and the deterministic precondition gate evaluates caller device state before any external model provider is even reachable.

<figure class="kunling-figure" id="cs496-version-precondition-gate-figure">
<div class="diagram-scroll-frame"><img src="figures/cs496-version-precondition-gate.svg" alt="Offline workbench reviews scope and excerpts, then checks typed prerequisites before optional drafting." loading="eager" decoding="async"></div>
<figcaption><strong>Figure 1 — Prerequisite gate before drafting.</strong> Narrow scope, bind a reviewed excerpt into a typed rule, and verify device state before any provider path runs. <a href="figures/cs496-version-precondition-gate.svg">SVG →</a> · <a href="figures/cs496-version-precondition-gate.drawio">Draw.io →</a></figcaption>
</figure>

<a id="2-worked-execution-trace-three-inputs-three-distinct-gate-decisions"></a>

## Three-valued gate: UNKNOWN, UNMET, and MET

Take a fixture rule requiring release `>= 15.0.90`, platform `>= 15`, and imager `X`. Holding platform and imager valid, three caller inputs produce three distinct deterministic verdicts:

| Reported release | Verdict | Emitted status |
|---|:-:|---|
| Omitted or `15.0` | `UNKNOWN` | `CLARIFY_PRECONDITION_STATE` (missing 3rd component) |
| `15.0.9` | `UNMET` | `DOCUMENTED_PRECONDITION_NOT_MET` (`9 < 90`) |
| `15.0.90` | `MET` | `REVIEW_CANDIDATE_PRECONDITIONS_MET` (unapproved candidate) |

A known failure (`UNMET`) always overrides missing fields (`UNKNOWN`)—there is no point asking follow-up questions once a device already fails a hard floor. Even `MET` keeps `device_observation_verified` and `answer_approved` set to `false` until a reviewer signs off.

You can run that exact version-tuple gate locally in eight lines of Python:

```python
def check_min_version(reported: str | None, floor: tuple[int, int, int] = (15, 0, 90)) -> str:
    if not reported:
        return "UNKNOWN"
    parts = [int(p) for p in reported.split(".") if p.isdigit()]
    if len(parts) < len(floor):
        return "UNKNOWN"
    return "MET" if tuple(parts[:len(floor)]) >= floor else "UNMET"
# "15.0" -> UNKNOWN; "15.0.9" -> UNMET; "15.0.90" -> MET
```

Figure 2 maps both halves of the offline contract: the top path branches on `15.0.90` to produce the three-valued gate verdict, while the bottom path shows how exclusive directory creation seals completed bundles with `COMPLETE.json` last.

<figure class="kunling-figure" id="cs496-precondition-decision-tree-figure">
<div class="diagram-scroll-frame"><img src="figures/cs496-precondition-decision-tree.svg" alt="Top: three-valued version check against 15.0.90. Bottom: exclusive writes sealed by COMPLETE.json." loading="eager" decoding="async"></div>
<figcaption><strong>Figure 2 — Gate verdict versus write completion.</strong> Top: deterministic three-valued check against <code>15.0.90</code>. Bottom: exclusive directory writes sealed last by <code>COMPLETE.json</code>. <a href="figures/cs496-precondition-decision-tree.svg">SVG →</a> · <a href="figures/cs496-precondition-decision-tree.drawio">Draw.io →</a></figcaption>
</figure>

<a id="3-why-mkdirexist_okfalse-completejson-matters-for-workbench-reliability"></a>

## Crash-safe writes and scope-pinned rules

To prevent half-written folders from posing as finished audits, the [case workbench writer](https://github.com/1235357/cs496-evidence-agent/blob/1d1479b95f28fdc1db6be34d74118c67f960fff5/case_workbench.py#L41-L57) creates every output directory with `exist_ok=False` and writes `COMPLETE.json` (recording exact byte lengths and hashes) as the final step. Any crash before that final write leaves no completion receipt, and offline runs keep `network_called`, `answer_approved`, and `publication_approved` fixed at `false`.

<a id="4-worked-corpus-admission-trace-why-high-cosine-fails-without-metadata-bounds"></a>
<a id="what-happens-when-met-still-yields-zero-admitted-chunks"></a>

High vector similarity across product lines or editions still fails without matching metadata scope. Excerpt hashes bind exact captured bytes, and if a `MET` check still yields zero admitted chunks inside the pinned scope, the pipeline routes back to rule retrieval instead of guessing.

<a id="5-honest-operational-boundaries-scope-limits"></a>

## How the CS 496 prototype enforces prerequisites {#applied-in-my-cs-496-evidence-agent}

I built [cs496-evidence-agent](https://github.com/1235357/cs496-evidence-agent/tree/1d1479b95f28fdc1db6be34d74118c67f960fff5) as an individual Northwestern CS 496 prototype—separate from the team [Forge × Zebra practicum](blog-zebra-techdocs.html)—to test deterministic prerequisite gating ([typed_precondition.py](https://github.com/1235357/cs496-evidence-agent/blob/1d1479b95f28fdc1db6be34d74118c67f960fff5/typed_precondition.py#L15-L53) and [precondition_policy.py](https://github.com/1235357/cs496-evidence-agent/blob/1d1479b95f28fdc1db6be34d74118c67f960fff5/precondition_policy.py#L22-L61)) and crash-safe offline handoffs before optional API drafting.

Authored unit fixtures ([test_typed_precondition.py](https://github.com/1235357/cs496-evidence-agent/blob/1d1479b95f28fdc1db6be34d74118c67f960fff5/test_typed_precondition.py#L1-L41)) verify rule binding, three-valued gating, and partial-write detection locally; they do not benchmark live hardware or open-ticket accuracy. Next, [Chapter 2](blog-cs496-02-audit-the-receipt.html) walks through auditing the resulting handoff bundle once it reaches a reviewer.

<a id="6-unseen-diagnostic-self-check-transfer-test"></a>

## What should the gate return when firmware starts blank and then fails? {#quick-self-check}

A guide requires a minimum controller firmware version and a specific sensor model. A technician first reports the matching sensor with blank firmware, then replies later with a firmware version below the floor. What must the gate return each time?

<details>
<summary>Check yourself</summary>
<p>First return <code>UNKNOWN</code> and request the firmware version. Once an exact version falls below the minimum, return <code>UNMET</code> and block drafting—a matching sensor never offsets a missing or failed bound.</p>
</details>
