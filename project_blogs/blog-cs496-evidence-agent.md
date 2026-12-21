---
title: "CS 496 Evidence Agent: When Do the Instructions Apply?"
category: "Evaluation & Systems"
domain: "version-aware-rag"
status: "published"
created: "2026-11-15"
updated: "2026-12-21"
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

A caller needs help setting up a handheld scanner. You find the procedure in the 15.0 manual. The caller says, "Yes, mine runs 15.0." Would you send the steps?

Look at the last number in the requirement. The procedure needs `15.0.90` or later. Both `15.0.9` and `15.0.90` start with the digits the caller gave you. Only one qualifies.

In my CS 496 project, I put a Python check between document search and the language model that drafts the reply. In a retrieval-augmented generation (RAG) system, search finds a passage about the right problem. The check asks whether the caller can use it. When a required detail is missing, drafting waits. Engineers call this a *fail-closed* design.

<a id="1-architecture-precondition-gate-before-retrieval-and-generation"></a>

## Review the passage before checking the device

How does Python know which number matters? A reviewer identifies the requirement in the manual. I split that work into two steps in the offline workbench.

1. **Inspect** searches the relevant product and edition for passages about the requested operation.
2. **Review** repeats the selection and records the rule alongside the product, edition, operation, source URL and a fingerprint of the excerpt (its SHA-256 hash).

The rule determines how to compare values. A software release has several numbers, a platform minimum uses one integer, and a component label must match exactly. In Figure 1, find the point where the caller's details enter the process. By then the reviewer has already chosen the rule.

<figure class="kunling-figure" id="cs496-version-precondition-gate-figure">
<div class="diagram-scroll-frame"><img src="figures/cs496-version-precondition-gate.svg" alt="Offline workbench reviews scope and excerpts, then checks typed prerequisites before optional drafting." loading="eager" decoding="async"></div>
<figcaption><strong>Figure 1 — Prerequisite gate before drafting.</strong> Narrow scope, bind a reviewed excerpt into a typed rule, and verify device state before any provider path runs. <a href="figures/cs496-version-precondition-gate.svg">SVG →</a> · <a href="figures/cs496-version-precondition-gate.drawio">Draw.io →</a></figcaption>
</figure>

<a id="2-worked-execution-trace-three-inputs-three-distinct-gate-decisions"></a>

## Three-valued gate: UNKNOWN, UNMET, and MET

In this example, the scanner needs release `>= 15.0.90`, platform `>= 15` and imager `X`. Assume the platform and imager match. Try deciding what to say to each caller before reading the status column.

| Reported release | Verdict | Emitted status |
|---|:-:|---|
| Omitted or `15.0` | `UNKNOWN` | `CLARIFY_PRECONDITION_STATE` (missing 3rd component) |
| `15.0.9` | `UNMET` | `DOCUMENTED_PRECONDITION_NOT_MET` (`9 < 90`) |
| `15.0.90` | `MET` | `REVIEW_CANDIDATE_PRECONDITIONS_MET` (unapproved candidate) |

Now take away the imager label. If the caller reports `15.0.9`, would you still ask them to look up the imager? The release already rules out the procedure. A known failure (`UNMET`) takes priority over missing information (`UNKNOWN`).

A `MET` result means the reported values passed the checks. The workbench still records `device_observation_verified` and `answer_approved` as `false`. Someone still has to verify the device and review the answer.

Try the version comparison on its own in Python 3.10 or later. This small example accepts three numeric components. It treats incomplete or malformed input as unknown.

```python
def check_min_version(reported: str | None, floor: tuple[int, int, int] = (15, 0, 90)) -> str:
    if not reported:
        return "UNKNOWN"
    parts = reported.split(".")
    if len(parts) != len(floor) or any(not p.isascii() or not p.isdigit() for p in parts):
        return "UNKNOWN"
    return "MET" if tuple(map(int, parts)) >= floor else "UNMET"
for release in ("15.0", "15.0.9", "15.0.90", "15.x.0.90"):
    print(release, check_min_version(release))
# UNKNOWN, UNMET, MET, UNKNOWN
```

Suppose the check returns `MET` and the computer shuts down while saving the result. Can the next reviewer use the files? Figure 2 shows why the answer depends on a second check.

<figure class="kunling-figure" id="cs496-precondition-decision-tree-figure">
<div class="diagram-scroll-frame"><img src="figures/cs496-precondition-decision-tree.svg" alt="Top: three-valued version check against 15.0.90. Bottom: exclusive writes sealed by COMPLETE.json." loading="eager" decoding="async"></div>
<figcaption><strong>Figure 2 — Gate verdict versus write completion.</strong> Top: deterministic three-valued check against <code>15.0.90</code>. Bottom: exclusive directory writes sealed last by <code>COMPLETE.json</code>. <a href="figures/cs496-precondition-decision-tree.svg">SVG →</a> · <a href="figures/cs496-precondition-decision-tree.drawio">Draw.io →</a></figcaption>
</figure>

<a id="3-why-mkdirexist_okfalse-completejson-matters-for-workbench-reliability"></a>

## How can a reviewer spot an interrupted write?

The [case workbench writer](https://github.com/1235357/cs496-evidence-agent/blob/1d1479b95f28fdc1db6be34d74118c67f960fff5/case_workbench.py#L41-L57) starts with a fresh folder. Python's `exist_ok=False` stops it from mixing new files with an old run. The writer saves `COMPLETE.json` last. That file lists the byte length and hash of each saved item.

A reviewer can now reject a folder with a missing receipt or a file that fails the comparison. Even a complete offline run leaves `network_called`, `answer_approved` and `publication_approved` set to `false`.

<a id="4-worked-corpus-admission-trace-why-high-cosine-fails-without-metadata-bounds"></a>
<a id="what-happens-when-met-still-yields-zero-admitted-chunks"></a>

Imagine the device passes every check, but the closest search result comes from a newer manual. A high similarity score cannot change its edition. The workbench checks the product and edition and uses the hash to identify the reviewed excerpt. If no passage qualifies, it goes back to look for a matching rule.

<a id="5-honest-operational-boundaries-scope-limits"></a>

## How the CS 496 prototype enforces prerequisites {#applied-in-my-cs-496-evidence-agent}

I built [this individual CS 496 prototype](https://github.com/1235357/cs496-evidence-agent/tree/1d1479b95f28fdc1db6be34d74118c67f960fff5) at Northwestern. My work on the [Forge × Zebra practicum](blog-zebra-techdocs.html) was a separate team project.

To follow the scanner example in code, start with the rule types in [typed_precondition.py](https://github.com/1235357/cs496-evidence-agent/blob/1d1479b95f28fdc1db6be34d74118c67f960fff5/typed_precondition.py#L15-L53). Then look at [precondition_policy.py](https://github.com/1235357/cs496-evidence-agent/blob/1d1479b95f28fdc1db6be34d74118c67f960fff5/precondition_policy.py#L22-L61) to see how several checks lead to one decision before optional API drafting.

I used [local test cases](https://github.com/1235357/cs496-evidence-agent/blob/1d1479b95f28fdc1db6be34d74118c67f960fff5/test_typed_precondition.py#L1-L41) to check rule selection, the three decisions and interrupted writes. Measuring accuracy on real support tickets would also require observations from actual devices. [Chapter 2](blog-cs496-02-audit-the-receipt.html) picks up where these checks leave off. What if every file is intact and the draft still gives the wrong advice?

<a id="6-unseen-diagnostic-self-check-transfer-test"></a>

## What should the gate return when firmware starts blank and then fails? {#quick-self-check}

A guide requires a minimum controller firmware version and a specific sensor model. A technician first reports the matching sensor with blank firmware, then replies later with a firmware version below the floor. What must the gate return each time?

<details>
<summary>Check yourself</summary>
<p>First return <code>UNKNOWN</code> and request the firmware version. Once an exact version falls below the minimum, return <code>UNMET</code> and block drafting—a matching sensor never offsets a missing or failed bound.</p>
</details>
