---
title: "CS 496 Evidence-Oriented Documentation Agent: Deterministic Version & Hardware Preconditions Before LLM Inference"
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

# CS 496 Evidence-Oriented Documentation Agent: Deterministic Version & Hardware Preconditions Before LLM Inference

> **Scope guardrail:** Individual Northwestern CS 496 research prototype (`1235357/cs496-evidence-agent`), built independently from the team Northwestern Forge × Zebra practicum. Local offline workbench inspection emits `network_called=False` and keeps `answer_approved=False` and `publication_approved=False` until explicit human review.

Start with a concrete enterprise support failure that standard RAG almost always gets wrong.

Suppose a warehouse technician opens a documentation assistant and asks: *"How do I enable Zero-Touch Wi-Fi Enterprise Enrollment on our ET40 tablet?"* A standard embedding retriever searches your vector database, finds a beautifully written configuration guide with `0.91` cosine similarity, and hands it to an LLM. The LLM prints five confident steps. There is only one problem: **that guide applies to Android 11 / LifeGuard Build X, while the technician's fleet is running Android 13 where that intent API was deprecated—and the ticket never even stated the device's OS build!**

Dense vector embeddings cannot act as version gates because *"Enable Zero-Touch Wi-Fi on Android 11"* and *"Enable Zero-Touch Wi-Fi on Android 13"* are **98% lexically and semantically identical** in embedding space. Asking the LLM to *"be careful about versions"* in the system prompt fails for the same reason: once incompatible chunks enter the prompt window, generation blends valid and obsolete instructions together.

In my **CS 496 Evidence-Oriented Documentation Agent**, every user query passes through a **3-valued deterministic precondition gate (`MISSING`, `FAILED`, `MET`)** *before* any retrieval chunk is admitted or any LLM token is spent.

---

## 1. Architecture: Precondition Gate Before Retrieval and Generation

Read **Figure 1** from left to right. Notice where the LLM sits—behind a strict deterministic gate that short-circuits both missing facts and violated hardware/OS bounds at zero token cost:

<figure class="kunling-figure" id="cs496-version-precondition-gate-figure">
<div class="diagram-scroll-frame"><img src="figures/cs496-version-precondition-gate.svg" alt="CS 496 Evidence-Oriented Documentation Agent architecture showing Target Context Extractor, 3-valued Precondition Gate returning MISSING FAILED or MET, Version-Scoped Retriever filtering min_os and max_os bounds, Gated Draft Synthesizer, and crash-safe COMPLETE.json receipt" loading="eager" decoding="async"></div>
<figcaption><strong>Figure 1 — Precondition-Gated Documentation Agent Pipeline.</strong> Deterministic OS/SKU/RAM validation and applicability-span filtering run strictly before LLM draft synthesis; offline inspection never calls external APIs. <a href="figures/cs496-version-precondition-gate.svg">Open full-size SVG →</a> · <a href="figures/cs496-version-precondition-gate.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

| Stage | Subsystem Component | Module / Boundary | Input / Output Contract | Failure Mode Prevented |
| :--- | :--- | :--- | :--- | :--- |
| **1** | **Target Context Extractor** | `version_role_review.py` | Normalizes declared device SKU, OS integer/semver, RAM, and user role | Ambiguous free-text tickets bypassing structured version checks |
| **2** | **3-Valued Precondition Gate** | `evaluate_preconditions()` | Returns `MISSING`, `FAILED`, or `MET` plus exact violated/missing field trace | Conflating *"user forgot to state OS"* (`MISSING`) with *"hardware unsupported"* (`FAILED`) |
| **3** | **Version-Scoped Retriever** | Applicability span filter | Admits only passages whose `[min_os, max_os]` and SKU allowlist cover the caller | High-cosine obsolete docs leaking into the prompt |
| **4** | **Gated Draft Synthesizer** | Configured LLM step | Invoked **if and only if** gate state equals `MET` and scoped evidence is non-empty | Burning tokens or hallucinating workarounds for unsupported hardware |
| **5** | **Crash-Safe Receipt Store** | `mkdir(exist_ok=False)` + `COMPLETE.json` | Writes atomic run directory & final receipt with explicit approval booleans | Silent partial-write corruption or unapproved drafts looking finalized |

---

## 2. Worked Execution Trace: Three Inputs, Three Distinct Gate Decisions

Why use **3-valued logic (`MISSING`, `FAILED`, `MET`)** instead of a plain boolean `valid: true/false`? Because a support engineer needs completely different follow-up actions when a ticket omits required context versus when the hardware genuinely violates a documented minimum requirement (**Figure 2**):

<figure class="kunling-figure" id="cs496-precondition-decision-tree-figure">
<div class="diagram-scroll-frame"><img src="figures/cs496-precondition-decision-tree.svg" alt="Decision tree contrasting MISSING OS field prompting clarification at 0 tokens, FAILED hardware precondition emitting explicit incompatibility citation at 0 tokens, and MET precondition unlocking version-scoped retrieval and draft synthesis" loading="eager" decoding="async"></div>
<figcaption><strong>Figure 2 — Micro Execution Trace: 3-Valued Precondition Decision Tree.</strong> Separating <code>MISSING</code> (ask for missing fields) from <code>FAILED</code> (cite exact minimum bound) keeps both off the LLM path. <a href="figures/cs496-precondition-decision-tree.svg">Open full-size SVG →</a> · <a href="figures/cs496-precondition-decision-tree.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

Suppose the feature rule requires `sku in {"ET40", "TC53"}`, `os_major >= 13`, and `ram_gb >= 4`:

| Incoming Ticket Context | Gate Verdict | LLM Called? | Exact System Action |
| :--- | :---: | :---: | :--- |
| `{"sku": "ET40", "os_major": null, "ram_gb": 4}` | **`MISSING`** | **No (`0` tokens)** | Emits structured clarification request: *"Please provide `os_major` before retrieving enrollment steps."* |
| `{"sku": "ET40", "os_major": 11, "ram_gb": 4}` | **`FAILED`** | **No (`0` tokens)** | Emits deterministic refusal citing rule `os_major >= 13` (`observed: 11 < required: 13`)—never invents a hack. |
| `{"sku": "ET40", "os_major": 13, "ram_gb": 4}` | **`MET`** | **Only after scoped chunks match** | Filters corpus strictly to chunks covering `ET40` + `13 ∈ [min_os, max_os]`, then drafts with line-pinned citations. |

And here is an authentic offline workbench receipt (`COMPLETE.json`) emitted on inspection—note how network isolation and human sign-off flags are explicit data fields, never hidden assumptions:

```json
{
  "run_id": "2026-11-18T14-22-09Z_et40_check",
  "mode": "offline_inspect",
  "gate_verdict": "MISSING",
  "missing_fields": ["os_major"],
  "violated_rules": [],
  "network_called": false,
  "chunks_admitted": 0,
  "answer_approved": false,
  "publication_approved": false
}
```

---

## 3. Why `mkdir(exist_ok=False)` + `COMPLETE.json` Matters for Workbench Reliability

A subtle operational bug in local Python agent prototypes is writing JSON logs directly into a reused folder inside a `try/except` block. If the process crashes halfway through writing a draft or two runs collide on the same timestamp slug, the folder still contains stale artifacts from an earlier pass—and a downstream audit script cannot tell whether a run succeeded or died mid-flight.

The workbench avoids that trap with two tiny stdlib guarantees:
1. **Exclusive run directory creation (`Path(run_dir).mkdir(exist_ok=False)`):** OS-level atomic directory creation guarantees two concurrent runs can never interleave files in the same workspace.
2. **Terminal sentinel (`COMPLETE.json` written last via temp-file + `os.replace`):** Any run folder missing `COMPLETE.json` is automatically classified as `INCOMPLETE_CRASHED` rather than silently treated as a valid empty audit.

---

## 4. Worked Corpus Admission Trace: Why High Cosine Fails Without Metadata Bounds

Consider a concrete index slice of three passages retrieved for the query *"Enable Zero-Touch Wi-Fi Enterprise Enrollment on ET40"* when the user declares `{"sku": "ET40", "os_major": 13, "ram_gb": 4}`:

| Passage ID | Dense Cosine | Declared Applicability `[min_os, max_os]` & SKU | Standard Vector Top-3 | CS 496 Precondition-Scoped Filter |
| :--- | :---: | :--- | :---: | :--- |
| `doc_et40_a11_legacy` | **`0.92`** | `sku: ["ET40"]`, `os: [11, 12]` (deprecated intent) | **Rank #1 (Leaks obsolete steps!)** | **Rejected before ranking** (`13 > max_os=12`) |
| `doc_tc53_a13_wifi` | `0.89` | `sku: ["TC53"]`, `os: [13, 14]` (different radio HAL) | **Rank #2 (Wrong device SKU!)** | **Rejected before ranking** (`"ET40" not in sku`) |
| `doc_et40_a13_current` | `0.84` | `sku: ["ET40", "ET45"]`, `os: [13, 14]` | Rank #3 (buried below 2 traps) | **Rank #1 (Only admitted evidence!)** |

In a standard top-3 RAG pipeline, `0.92` and `0.89` dominate the prompt window—and the generator blends the Android 11 deprecated intent API with the Android 13 steps, producing a plausible-looking command sequence that fails on the warehouse floor. By evaluating `sku in chunk.skus` and `chunk.min_os <= os_major <= chunk.max_os` deterministically *before* similarity ranking, the two traps never reach the prompt at all.

### What Happens When `MET` Still Yields Zero Admitted Chunks?

Passing the precondition gate (`MET`) does **not** force the agent to write an answer. If the user's device satisfies `os_major >= 13` and `ram_gb >= 4`, yet zero indexed passages cover that exact SKU/OS intersection (`chunks_admitted == 0`), the synthesizer stays bypassed and emits an explicit `NO_APPLICABLE_EVIDENCE` receipt rather than falling back to parametric memory.

---

## 5. Honest Operational Boundaries & Scope Limits

- **Prototype scope, not enterprise deployment:** `cs496-evidence-agent` is an individual Northwestern CS 496 research codebase (`offline_inspect` mode defaults to `network_called=False`), distinct from the team Zebra practicum deliverables.
- **Metadata quality ceiling:** Precondition filtering is only as accurate as the `[min_os, max_os]` and SKU tags extracted during ingestion. If an upstream manual omits its minimum OS version in prose, the ingestion parser must flag `APPLICABILITY_UNKNOWN` for human review rather than guessing an open-ended range `[0, 99]`.
- **Approval separation:** Generating a grounded draft sets `answer_approved=False` and `publication_approved=False` by construction; external publishing requires an out-of-band human sign-off step outside the prototype.

---

## 6. Unseen Diagnostic Self-Check (`学习观` Transfer Test)

> **Check your model on an unseen scenario:**
>
> An engineer builds a Kubernetes upgrade assistant using a vector database of release notes from `v1.26` through `v1.31`. A user asks: *"Can I remove `PodSecurityPolicy` flags on my cluster?"* without mentioning their cluster version. The engineer's code checks `if user.k8s_version >= 1.25`, hits `None >= 1.25`, catches `TypeError`, treats it as `False`, and returns: *"Your cluster does not support removing `PodSecurityPolicy` flags."*
>
> 1. Which failure in 3-valued precondition logic just happened?
> 2. How should the gate separate this case from a user who explicitly passes `k8s_version = 1.23`, and should the LLM be called in either case?
>
> *Check yourself:* (1) The code collapsed **`MISSING`** (`k8s_version is None`) into **`FAILED`** (`False`), telling a user whose cluster might already be on `v1.30` that they are unsupported! (2) Return `MISSING` (`missing_fields: ["k8s_version"]`) to request the cluster version, and reserve `FAILED` strictly for explicit `k8s_version < 1.25`. Neither `MISSING` nor `FAILED` should invoke the LLM (`0` tokens spent).
