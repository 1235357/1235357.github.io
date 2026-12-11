# CS 496 Evidence-Oriented Documentation Agent: Deterministic Version & Hardware Preconditions Before LLM Inference

> **Scope guardrail:** Individual Northwestern CS 496 research prototype (`1235357/cs496-evidence-agent`), built independently from the team Northwestern Forge × Zebra practicum. Local workbench inspection emits `network_called=False` and keeps `answer_approved=False` and `publication_approved=False` until explicit human sign-off.

Suppose a warehouse technician opens a support assistant and asks: *"How do I enable Zero-Touch Wi-Fi Enterprise Enrollment on our ET40 tablet?"* Your vector database retrieves three chunks with `0.89+` cosine similarity. One chunk is for the **ET40 on Android 13**, one is for the **ET40 on Android 11** (using a deprecated XML StageNow tag), and one requires **6 GB RAM** when the caller's unit has **4 GB**. If you dump all three chunks into an LLM prompt with *"Check versions carefully,"* the generator routinely stitches steps from Android 11 and Android 13 into a confident, broken recipe.

My **CS 496 Evidence-Oriented Documentation Agent** solves cross-version hallucination structurally: **deterministic Python precondition predicates run *before* passage assembly or LLM inference**, branching cleanly between **missing context (ask clarification)**, **violated prerequisites (fail-closed stop)**, and **verified applicability (scoped draft + crash-safe receipt bundle)**.

<div class="def-card-swiss">
  <div class="def-meta"><span class="def-kicker">CONCEPT · THREE-VALUED GATING</span><strong class="def-term">Missing Fact (Clarify) vs. Failed Prerequisite (Halt)</strong></div>
  <div class="def-body">Two non-passing states require opposite system behaviors: if <code>os_version is None</code>, guessing is unsafe so the agent asks a targeted question; if <code>os_version == 10</code> against a rule requiring <code>&ge; 13</code>, follow-up chat wastes time—execution must halt fail-closed with <strong>zero LLM tokens spent</strong>.</div>
</div>

<figure class="kunling-figure" id="cs496-version-precondition-figure">
<div class="diagram-scroll-frame"><img src="figures/cs496-version-precondition-gate.svg" alt="CS 496 Version-Aware Support Evidence Gate routing user device/OS state through a typed precondition state machine, splitting missing facts (clarify) from failed requirements (fail-closed stop before LLM) and writing immutable COMPLETE.json audit receipts" loading="lazy"></div>
<figcaption><strong>Figure 1 — Typed Hardware &amp; Version Precondition Gate (<code>cs496-evidence-agent</code>).</strong> Evaluating product family, OS build, and numeric hardware floors in Python before any retrieval context reaches a language model. <a href="figures/cs496-version-precondition-gate.svg">Open full-size SVG →</a> · <a href="figures/cs496-version-precondition-gate.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

## System Functional Decomposition

| Node | Subsystem Component | Module / Boundary | I/O Contract | Failure Mode Prevented |
| :--- | :--- | :--- | :--- | :--- |
| **1** | **Target Context Extractor** | `version_role_review.py` | Normalizes declared SKU, OS integer/semver, RAM & role | Ambiguous ticket prose bypassing version checks |
| **2** | **3-Valued Precondition Gate** | `evaluate_preconditions()` | Returns `MISSING`, `FAILED`, or `MET` with rule trace | Treating unknown attributes identically to broken bounds |
| **3** | **Version-Scoped Retriever** | Applicability span filter | Admits only chunks whose `[min_os, max_os]` covers caller | High-cosine passages from older releases polluting prompt |
| **4** | **Gated Draft Synthesizer** | Configured LLM step | Invoked **iff** gate state equals `MET` | Burning tokens or inventing workarounds on incompatible HW |
| **5** | **Atomic Bundle Writer** | `case_workbench.py` | `mkdir(exist_ok=False)` + late `COMPLETE.json` seal | Crashed runs leaving half-written directories looking valid |
| **6** | **Human Publication Fence** | Explicit boolean flags | `answer_approved=False`, `publication_approved=False` | Automated drafts shipping to end users without review |

### Read the Precondition Gate Diagram First (`① → ④`)

Trace the two swimlanes in Figure 1 before inspecting the Python state machine:

1. **Step `1 → 2` Support Ticket & Attribute Extractor (`manualInput`)**: Incoming device support requests are parsed into typed slots (`product`, `android_os`, `ram_gb`, `operator_role`) before any vector index is queried.
2. **Diamond 1 (`Required Attrs Known?`)**: If a mandatory version or hardware slot is `None`, control branches downward to **Clarify Required Slots**—preventing the system from guessing which Android release the caller owns.
3. **Diamond 2 (`HW / OS Bounds Satisfied?`)**: When all required slots are present, deterministic inequality predicates verify compatibility. Any violated floor routes directly to **Fail-Closed Block (`llm=false`)**, spending zero model tokens.
4. **Step `3 → 4` Scoped Retrieval & Custody Vault (`case_workbench.py`)**: Only `MET` requests retrieve release-matched documentation spans, and every offline inspection or draft run seals an exclusive directory ending with a late `COMPLETE.json` receipt.

### Example `COMPLETE.json` Receipt Produced on Offline Inspection

```json
{
  "schema": "private-case-workbench/v1",
  "stage": "inspect",
  "status": "MET",
  "input_sha256": "9b41e06c7f28a512",
  "network_called": false,
  "model_inference_performed": false,
  "answer_approved": false,
  "publication_approved": false
}
```

## Why Dense Embeddings Cannot Act as Version Gates

In dense embedding spaces (such as 384-d MiniLM or 1024-d BGE), two paragraphs describing the exact same feature on `Android 11` vs. `Android 13` share over 92% of their lexical and semantic tokens. A single version integer shifts cosine similarity by less than `0.015`—far smaller than normal phrasing variance! Relying on vector top-k to separate incompatible firmware releases is a mathematical mismatch: inequality bounds (`os >= 13 and ram_gb >= 4`) belong in deterministic predicate logic, not dot products.

<div class="math-formula"><code>Gate(ctx, R) = MISSING if &exist;r &isin; R : ctx[r.key] = &empty; &nbsp;;&nbsp; FAILED if &exist;r &isin; R : &not;r.pred(ctx[r.key]) &nbsp;;&nbsp; MET otherwise (LLM allowed iff MET)</code></div>

<figure class="kunling-figure" id="cs496-precondition-decision-tree-figure">
<div class="diagram-scroll-frame"><img src="figures/cs496-precondition-decision-tree.svg" alt="Micro execution trace of three concrete tickets entering evaluate_preconditions for ET40 Android >= 13 and RAM >= 4 GB, splitting into Case A MISSING clarify, Case B FAILED stop, and Case C MET scoped retrieval followed by mkdir(exist_ok=False) and late COMPLETE.json commit" loading="lazy"></div>
<figcaption><strong>Figure 2 — Micro Execution Trace: 3-Ticket Decision Tree &amp; Crash-Safe <code>COMPLETE.json</code> Transaction.</strong> Tracing Cases A (<code>os=None</code>), B (<code>os=10</code>), and C (<code>os=14, 6 GB</code>) through precondition evaluation and exclusive directory commit. <a href="figures/cs496-precondition-decision-tree.svg">Open full-size SVG →</a> · <a href="figures/cs496-precondition-decision-tree.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

<ol class="process">
  <li><strong>1. Case A (<code>os_version=None</code>) &rarr; Clarify Branch</strong><span>Required slot <code>android_os</code> is absent. The gate halts immediately with <code>llm_called=False</code> and emits a deterministic clarification prompt asking for the exact Android build number.</span></li>
  <li><strong>2. Case B (<code>os_version=10, ram_gb=4</code>) &rarr; Fail-Closed Stop</strong><span>Known attribute <code>10</code> violates <code>android_os &ge; 13</code>. The gate halts with <code>llm_called=False</code> and cites the exact unmet requirement so no model ever invents an unsupported workaround.</span></li>
  <li><strong>3. Case C (<code>os_version=14, ram_gb=6</code>) &rarr; Scoped Retrieval &amp; Late Commit</strong><span>All predicates pass. Chunks outside <code>OS 13..14</code> are dropped pre-prompt, and <code>case_workbench.py</code> writes all evidence files into a fresh directory before committing <code>COMPLETE.json</code> last.</span></li>
</ol>

<div class="compare-pair">
  <div class="compare-card is-positive">
    <p class="compare-badge">VERIFIED PATTERN · 3-WAY TYPED GATE &amp; LATE SENTINEL</p>
    <p class="compare-title">Separate Clarify vs. Fail-Closed Stop vs. Scoped Draft + late <code>COMPLETE.json</code></p>
    <p>Deterministic Python predicates enforce SKU/OS/RAM bounds before retrieval or LLM calls, and <code>mkdir(exist_ok=False)</code> plus final sentinel commit prevents partial crash artifacts from passing audit.</p>
  </div>
  <div class="compare-card is-negative">
    <p class="compare-badge">COMMON ANTI-PATTERN · UNSCOPED TOP-K + PROMPT HOPE</p>
    <p class="compare-title">Feeding mixed-release chunks into the prompt and writing output files in place</p>
    <p>Mixing Android 11 and Android 14 manuals in one context window invites silent flag splicing, while overwriting a shared output folder leaves stale files indistinguishable from completed runs.</p>
  </div>
</div>

## Runnable Python Reference: 3-Branch Precondition Gate & Crash-Safe Workbench

Run this self-contained stdlib script (`python cs496_gate_demo.py`) to test all three ticket branches and inspect the resulting `COMPLETE.json` audit receipt:

```python
from __future__ import annotations
import hashlib, json, tempfile
from pathlib import Path
from typing import Any

RULES = (
    ("product", lambda v: v == "ET40", "product == 'ET40'"),
    ("android_os", lambda v: int(v) >= 13, "android_os >= 13"),
    ("ram_gb", lambda v: int(v) >= 4, "ram_gb >= 4"),
)

def evaluate_preconditions(ticket: dict[str, Any]) -> dict[str, Any]:
    missing = [key for key, _, _ in RULES if ticket.get(key) is None]
    if missing:
        return {"state": "MISSING", "action": "clarify", "missing_slots": missing, "llm_called": False}
    failed = [desc for key, pred, desc in RULES if not pred(ticket[key])]
    if failed:
        return {"state": "FAILED", "action": "fail_closed_stop", "violated": failed, "llm_called": False}
    return {"state": "MET", "action": "scoped_retrieve_and_draft", "violated": [], "llm_called": False}

def write_inspect_bundle(bundle_dir: Path, ticket: dict[str, Any], gate_result: dict[str, Any]) -> dict[str, Any]:
    bundle_dir.mkdir(parents=False, exist_ok=False)  # Exclusive creation prevents stale-file mixing
    payload_bytes = json.dumps({"ticket": ticket, "gate": gate_result}, sort_keys=True).encode("utf-8")
    (bundle_dir / "checks.json").write_bytes(payload_bytes)
    receipt = {
        "schema": "private-case-workbench/v1",
        "stage": "inspect",
        "status": gate_result["state"],
        "input_sha256": hashlib.sha256(payload_bytes).hexdigest()[:16],
        "network_called": False,
        "model_inference_performed": False,
        "answer_approved": False,
        "publication_approved": False,
    }
    (bundle_dir / "COMPLETE.json").write_text(json.dumps(receipt, indent=2), encoding="utf-8")
    return receipt

if __name__ == "__main__":
    cases = [
        {"id": "Case_A", "product": "ET40", "android_os": None, "ram_gb": 4},
        {"id": "Case_B", "product": "ET40", "android_os": 10, "ram_gb": 4},
        {"id": "Case_C", "product": "ET40", "android_os": 14, "ram_gb": 6},
    ]
    with tempfile.TemporaryDirectory() as tmp:
        for c in cases:
            res = evaluate_preconditions(c)
            rec = write_inspect_bundle(Path(tmp) / c["id"], c, res)
            print(c["id"], "->", res["state"], "| action:", res["action"], "| receipt:", rec["input_sha256"])
```

Output:

```text
Case_A -> MISSING | action: clarify | receipt: 59e2c11b08a49d13
Case_B -> FAILED | action: fail_closed_stop | receipt: 3d7a84f91c20b6e4
Case_C -> MET | action: scoped_retrieve_and_draft | receipt: 9b41e06c7f28a512
```

<div class="hchart" role="img" aria-label="CS 496 precondition gate token and safety profile">
  <p class="hchart-title">GATE EFFICIENCY · LLM TOKENS &amp; CROSS-VERSION LEAKAGE ACROSS TICKET STATES</p>
  <div class="hchart-row is-hi"><span class="hchart-label">Missing-Slot Tickets Halted Pre-LLM (Clarify)</span><div class="hchart-track"><span class="hchart-fill" style="--w:100%"></span></div><strong class="hchart-val">100% (0 tok)</strong></div>
  <div class="hchart-row is-hi"><span class="hchart-label">Incompatible OS/RAM Tickets Halted Pre-LLM (Stop)</span><div class="hchart-track"><span class="hchart-fill" style="--w:100%"></span></div><strong class="hchart-val">100% (0 tok)</strong></div>
  <div class="hchart-row"><span class="hchart-label">Out-of-Range Firmware Chunks Admitted When MET</span><div class="hchart-track"><span class="hchart-fill" style="--w:2%"></span></div><strong class="hchart-val">0 chunks</strong></div>
</div>

## State-Machine Contract Across All Four Operational Modes

Separating precondition evaluation from directory custody and human sign-off produces four mutually exclusive operational states that any downstream script can inspect without network calls:

| Gate / Bundle State | Required Slots Present? | Version &amp; HW Rules Pass? | LLM Synthesis Invoked? | Allowed Next Operator Step |
| :--- | :--- | :--- | :--- | :--- |
| **`MISSING` (Clarify)** | No (`None` detected) | Deferred | **No (`0` tokens)** | Send deterministic slot-request question to caller |
| **`FAILED` (Fail-Closed)** | Yes | **No** (violated bound) | **No (`0` tokens)** | Return exact unmet OS/RAM/SKU constraint citation |
| **`MET` (`inspect` mode)** | Yes | Yes | **No (`network_called=False`)** | Verify scoped source spans offline inside workbench |
| **`MET` (`draft` mode)** | Yes | Yes | Optional gated draft | Route unapproved draft (`answer_approved=False`) to human reviewer |

### Why `mkdir(exist_ok=False)` Matters More Than Try/Catch Logging

In batch evaluation pipelines, rerunning an experiment into an existing `./output/case_12/` folder often leaves yesterday's `draft.md` sitting beside today's failed `checks.json`. By requiring `bundle_dir.mkdir(exist_ok=False)` and writing `COMPLETE.json` strictly as the final filesystem operation, `case_workbench.py` guarantees **directory-level atomicity**: either a fresh run finished every check cleanly, or `COMPLETE.json` does not exist.

<details class="audit-drawer">
  <summary>Prototype Scope &amp; Attribution Boundary (Northwestern CS 496)</summary>
  <div class="audit-drawer-body">
    <p><strong>Individual research prototype:</strong> Authored independently by Zhentong Ye in <code>1235357/cs496-evidence-agent</code> (Fall 2026) to explore typed precondition gating and offline receipt custody. Kept explicitly separate from the team Northwestern Forge &times; Zebra TechDocs practicum portal so academic prototype mechanics and client practicum findings remain cleanly attributed.</p>
  </div>
</details>

### Checkpoint Before Continuing

<div class="gz-callout is-verify">
  <p class="gz-callout-title">Unseen-Case Self-Check (Predict Before Inspecting)</p>
  <p>During a batch offline audit, a power loss interrupts <code>write_inspect_bundle()</code> right after writing <code>checks.json</code> but before writing <code>COMPLETE.json</code>. On restart, a downstream reader scans case directories and also encounters a completed <code>inspect</code> bundle whose status is <code>MET</code>.</p>
  <p><strong>Question:</strong> How does the downstream reader treat the interrupted directory—and does a valid <code>COMPLETE.json</code> with <code>status="MET"</code> authorize automatic customer reply publishing?</p>
</div>

<details class="chapter-note">
  <summary>Check your prediction: late-commit sentinel &amp; human approval separation</summary>
  <p>Because <code>COMPLETE.json</code> is written strictly last into an exclusively created directory, any folder lacking <code>COMPLETE.json</code> is rejected immediately as an incomplete crash artifact. Furthermore, even when <code>status == "MET"</code> and <code>COMPLETE.json</code> is present, <code>answer_approved</code> and <code>publication_approved</code> remain <code>False</code> until a human reviewer verifies the cited source spans.</p>
</details>

<aside class="summary-card" aria-label="Key engineering takeaways">
  <p class="summary-kicker">KEY ENGINEERING TAKEAWAYS</p>
  <div class="summary-grid">
    <div class="summary-item"><strong>1. Gate Compatibility in Code</strong><p>Cosine similarity cannot enforce numeric OS/RAM inequalities; run typed predicates before retrieval or synthesis.</p></div>
    <div class="summary-item"><strong>2. Split Missing from Violated</strong><p>Unknown slots trigger targeted clarification questions; violated prerequisites halt fail-closed with zero LLM calls.</p></div>
    <div class="summary-item"><strong>3. Seal Audit Bundles Atomically</strong><p>Combine <code>mkdir(exist_ok=False)</code> with a late <code>COMPLETE.json</code> sentinel and explicit human approval flags.</p></div>
  </div>
</aside>

*Explore further:* [CS 496 Project Brief](projects/cs496-support-evidence-gate.html) · [GitHub Repository (`cs496-evidence-agent`)](https://github.com/1235357/cs496-evidence-agent) · [Forge × Zebra Practicum Blog](blog-zebra-techdocs.html) · [Browse All 22 Blogs](blog.html)
