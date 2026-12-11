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

A support engineer finds a guide for the requested operation, but the ticket never states what software is installed on the device. A guide's edition and the device's installed release are different facts. Confusing the two can turn a relevant paragraph into a recommendation the user cannot follow. In my individual Northwestern CS 496 prototype, a reviewer can bind a requirement to a selected excerpt and check it against the caller's reported release, platform, or hardware. The team Northwestern Forge × Zebra practicum has a separate record. [Public prototype](https://github.com/1235357/cs496-evidence-agent/tree/1d1479b95f28fdc1db6be34d74118c67f960fff5) · [Team practicum](blog-zebra-techdocs.html)

<a id="1-architecture-precondition-gate-before-retrieval-and-generation"></a>

## Review the passage before you check the device

The local workbench has two stages. **Inspect** finds candidate excerpts in caller-supplied captures and shows them for review. **Review** takes a separate, explicit judgment and recomputes the original selection from the inputs. For a typed requirement, the reviewer binds the rule to a product, document edition, operation, source URL, and hash of the selected excerpt. The typed evaluator compares that rule to caller-reported state. It can check a minimum dotted software version, a minimum positive integer, or an exact component label. [Local workbench](https://github.com/1235357/cs496-evidence-agent/blob/1d1479b95f28fdc1db6be34d74118c67f960fff5/CASE_WORKBENCH.md) · [Reviewed typed prerequisites](https://github.com/1235357/cs496-evidence-agent/blob/1d1479b95f28fdc1db6be34d74118c67f960fff5/TYPED_PRECONDITIONS.md)

<figure class="kunling-figure" id="cs496-version-precondition-gate-figure">
<div class="diagram-scroll-frame"><img src="figures/cs496-version-precondition-gate.svg" alt="The offline prototype reviews task scope and applicable captured passages before comparing typed prerequisites. Possible outcomes include requesting clarification, stopping for evidence or review, and continuing with an unapproved evidence candidate." loading="eager" decoding="async"></div>
<figcaption><strong>From a ticket to an evidence candidate.</strong> The workbench narrows and reviews the evidence before a separate provider path can consider drafting. A statement in the selected passage still needs a reviewer to interpret it before it becomes a typed rule. <a href="figures/cs496-version-precondition-gate.svg">Full-size SVG</a> · <a href="figures/cs496-version-precondition-gate.drawio">Editable Draw.io source</a></figcaption>
</figure>

<a id="2-worked-execution-trace-three-inputs-three-distinct-gate-decisions"></a>

## Try three versions against the same reviewed rule

The public test fixture defines an example operation that requires release `15.0.90` or later, platform `15` or later, and imager label `X`. These are invented requirements in a policy test. In the table, the platform and imager satisfy their rules throughout. Only the reported installed version changes. [Typed evaluator tests](https://github.com/1235357/cs496-evidence-agent/blob/1d1479b95f28fdc1db6be34d74118c67f960fff5/test_typed_precondition.py#L1-L41)

| Reported installed release | What the policy can establish | Actual status |
| --- | --- | --- |
| Omitted, or `15.0` | The rule expects three numeric components. The available input leaves the comparison unknown. | `CLARIFY_PRECONDITION_STATE` |
| `15.0.9` | The third component is 9. It falls below the required 90. | `DOCUMENTED_PRECONDITION_NOT_MET` |
| `15.0.90` | The reported release meets the minimum and the other supplied requirements are met. | `REVIEW_CANDIDATE_PRECONDITIONS_MET` |

There is no provider request in the local workbench. The separate API workbench considers a draft only after the selected evidence and the applicable review gates are satisfied. Even the passing fixture keeps `device_observation_verified` and `answer_approved` false. Where both a known failure and an unknown value are present, the policy reports the documented failure. [Typed comparison](https://github.com/1235357/cs496-evidence-agent/blob/1d1479b95f28fdc1db6be34d74118c67f960fff5/typed_precondition.py#L15-L53) · [Policy routing](https://github.com/1235357/cs496-evidence-agent/blob/1d1479b95f28fdc1db6be34d74118c67f960fff5/precondition_policy.py#L22-L61) · [Provider planning](https://github.com/1235357/cs496-evidence-agent/blob/1d1479b95f28fdc1db6be34d74118c67f960fff5/api_workbench.py#L27-L80)

<figure class="kunling-figure" id="cs496-precondition-decision-tree-figure">
<div class="diagram-scroll-frame"><img src="figures/cs496-precondition-decision-tree.svg" alt="A test fixture compares an unknown release, 15.0.9, and 15.0.90 against a minimum of 15.0.90. A separate row shows the offline workbench writing artifacts and adding a completion receipt last." loading="lazy" decoding="async"></div>
<figcaption><strong>Comparison and file completion answer different questions.</strong> In the upper row, the version result changes with the reported input. In the lower row, the receipt describes the files written by the offline workbench. <a href="figures/cs496-precondition-decision-tree.svg">Full-size SVG</a> · <a href="figures/cs496-precondition-decision-tree.drawio">Editable Draw.io source</a></figcaption>
</figure>

<a id="3-why-mkdirexist_okfalse-completejson-matters-for-workbench-reliability"></a>

## Tell a finished handoff from a partial write

The workbench prepares its output before reserving a new directory, creates each file exclusively, and writes `COMPLETE.json` last. The receipt lists file lengths and content hashes. Reusing a directory would make it harder to tell whether a file came from the current run or an older one. In the public test, interrupting the second write leaves the first artifact behind, but no receipt. To accept a completed local handoff, read the receipt, compare the files and their hashes, and make sure the directory has the expected members. The receipt's `network_called`, `answer_approved`, and `publication_approved` fields stay false in this offline path. [Bundle writer](https://github.com/1235357/cs496-evidence-agent/blob/1d1479b95f28fdc1db6be34d74118c67f960fff5/case_workbench.py#L41-L57) · [Partial-write test](https://github.com/1235357/cs496-evidence-agent/blob/1d1479b95f28fdc1db6be34d74118c67f960fff5/test_case_workbench.py#L54-L70)

<a id="4-worked-corpus-admission-trace-why-high-cosine-fails-without-metadata-bounds"></a>

## A good match still needs the right scope

Suppose a search brings up three excerpts about the same feature. One describes an older release, another describes a different product, and the third covers the reviewed product, document edition, and operation. Text similarity can make all three look promising. The reviewed scope determines which passage can support the rule. Its hash binds the exact selected text to that rule, while source authority and the reviewer's interpretation still need separate checks.

<a id="what-happens-when-met-still-yields-zero-admitted-chunks"></a>

### What if the rule is missing?

The typed mode routes an empty rule set to retrieval of a reviewed rule. The workbench also has separate statuses for unresolved scope and evidence that needs review. These are useful stopping points. A support engineer can ask for a specific fact or find the exact passage before considering a draft. [Typed rules and empty-rule behavior](https://github.com/1235357/cs496-evidence-agent/blob/1d1479b95f28fdc1db6be34d74118c67f960fff5/TYPED_PRECONDITIONS.md)

<a id="5-honest-operational-boundaries-scope-limits"></a>

## What the prototype verifies today

The implementation and fixtures demonstrate how reviewed passages are bound, how reported values are compared, and how a local handoff is recorded. The public repo describes authored development controls. The tests do not establish how a real device behaves or how accurately the system answers an independent set of support tickets. [Public evaluation and scope](https://github.com/1235357/cs496-evidence-agent/blob/1d1479b95f28fdc1db6be34d74118c67f960fff5/README.md#evaluation)

<a id="6-unseen-diagnostic-self-check-transfer-test"></a>

## Try the distinction on a different device

A repair guide mentions a minimum controller firmware and a specific sensor. The technician gives you the sensor model but leaves the firmware field blank. Later the technician reports an exact version below the reviewed minimum. How should the workbench handle each input?

<details>
<summary>Check yourself</summary>
<p>Ask for the firmware version while the field is unknown. After the technician reports an exact version below the bound, explain the documented requirement and keep the case out of the draft path. A matching sensor means one rule was satisfied. It cannot supply the missing firmware fact or compensate for a failed requirement.</p>
</details>
