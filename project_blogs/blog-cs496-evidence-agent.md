# CS 496 Evidence-Oriented Documentation Agent: Deterministic Version & Hardware Preconditions Before LLM Inference

> **Scope guardrail:** Individual Northwestern CS 496 research prototype (`1235357/cs496-evidence-agent`), separate from the team Northwestern Forge × Zebra practicum. Local workbench inspection emits `network_called=False` and leaves publication unapproved until human review.

Technical support RAG frequently fails even when retrieval finds topically relevant passages: instructions authored for Android 11 or Model Series A get stitched seamlessly into advice for Android 14 or Model Series B. The **CS 496 Evidence Agent** refuses to leave hardware and OS compatibility to language model attention—enforcing deterministic typed precondition checks *before* any LLM call runs.

<figure class="kunling-figure" id="cs496-version-precondition-figure">
<div class="diagram-scroll-frame"><img src="figures/cs496-version-precondition-gate.svg" alt="CS 496 Version-Aware Support Evidence Gate routing user device/OS state through a typed precondition state machine, splitting missing facts (clarify) from failed requirements (fail-closed stop before LLM) and writing immutable COMPLETE.json audit receipts" loading="lazy"></div>
<figcaption><strong>Figure 1 — Typed Hardware &amp; Version Precondition Gate (<code>cs496-evidence-agent</code>).</strong> Distinguishing unknown context (clarify) from violated prerequisites (fail-closed halt before model inference). <a href="figures/cs496-version-precondition-gate.svg">Open full-size SVG →</a> · <a href="figures/cs496-version-precondition-gate.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

## System Functional Decomposition

| Node | Subsystem Component | Module / Boundary | I/O Contract | Failure Mode Prevented |
| :--- | :--- | :--- | :--- | :--- |
| **1** | **Target Context Extractor** | `version_role_review.py` | Captures declared product family, OS build, &amp; operator role | Mixing incompatible hardware manuals in shared top-k pools |
| **2** | **Applicability Filter** | Version &amp; SKU matcher | Restricts candidate evidence strictly to matching version bounds | Retrieving deprecated 2022 instructions for 2026 devices |
| **3** | **3-Way Precondition Gate** | Missing vs. Failed vs. Met | Unknown -> clarify question; Failed -> stop prior to LLM | Hallucinating "it works anyway" when RAM/OS check fails |
| **4** | **Source-Grounded Drafter** | Configured LLM step (gated) | Runs solely when preconditions are explicitly verified | Spending tokens or issuing unsafe drafts on unmet requirements |
| **5** | **Exclusive Workbench Bundle** | `case_workbench.py` | Writes `COMPLETE.json` with `network_called=False` on inspect | Partial failed directories masquerading as finished audits |
| **6** | **Human Review Sign-Off** | Explicit flag separation | `answer_approved=False`, `publication_approved=False` until review | Treating local tool execution as customer-facing approval |

## Why Prompt-Only "Check the Version Carefully" Fails

1. **Dense embeddings minimize release-number tokens:** Comparing *"Zebra ET40 OS 13 config"* against *"ET40 OS 11 config"* shares 90% semantic overlap, so cosine scores barely separate them.
2. **Missing facts vs. broken preconditions require opposite responses:** When a caller hasn't stated their Android OS version, guessing is wrong—the system must ask for clarification. When a caller explicitly reports OS 10 while the fix requires OS 13+, asking polite follow-ups is also wrong—execution must stop fail-closed cleanly.

<div class="compare-pair">
<div class="compare-card is-positive">
<p class="compare-badge">《学习观》正例 · 3-BRANCH TYPED GATE</p>
<p class="compare-title">Separate Missing (Clarify) vs. Violated (Fail-Closed Stop) vs. Met (Draft)</p>
<p>Deterministic Python precondition predicates run first: missing attributes pause for clarification, violated OS/numeric bounds block before model inference, and <code>case_workbench.py</code> seals the audit receipt cleanly.</p>
</div>
<div class="compare-card is-negative">
<p class="compare-badge">《学习观》反例 · UNSCOPED COSINE TOP-K</p>
<p class="compare-title">Retrieving top passages across all releases and asking LLM to filter</p>
<p>Feeding mixed-release chunks into the prompt invites silent flag confusion, and without exclusive directory creation + late <code>COMPLETE.json</code> commit, crashed runs leave partial unverified bundles behind.</p>
</div>
</div>

## Receipt Custody Inside `case_workbench.py`

- **Exclusive Creation + Late Commit:** `write_bundle(directory, ...)` creates the target directory using `mkdir(exist_ok=False)` and commits `COMPLETE.json` *last*—guaranteeing no downstream tool ever reads a half-written evidence directory.
- **Zero-Network Inspect Guarantee:** Inspection mode keeps `network_called=False` and `model_inference_performed=False`, separating read-only case inspection from LLM synthesis.

### Checkpoint Before Continuing

<div class="gz-callout is-verify">
<p class="gz-callout-title">Unseen-Case Self-Check (Predict Before Inspecting)</p>
<p>A technician submits a support query targeting an undocumented firmware branch: Case A provides <code>os_version=None</code> (omitted), while Case B provides <code>os_version=10</code> against a procedure requiring <code>os_version >= 12</code>.</p>
<p><strong>Question:</strong> Which two distinct actions should the CS 496 precondition gate take in Case A vs. Case B—and in either case, does the LLM generator run?</p>
</div>

<details class="chapter-note">
<summary>Check your prediction: clarify vs. stop, zero pre-gate LLM inference</summary>
<p>Case A enters the <strong>missing-fact clarification</strong> branch to request the exact OS build; Case B enters the <strong>failed-prerequisite stop</strong> branch explaining the <code>&gt;= 12</code> requirement. In neither case does the LLM synthesis step run.</p>
</details>

*Explore further:* [CS 496 Brief](projects/cs496-support-evidence-gate.html) · [GitHub Repo (`cs496-evidence-agent`)](https://github.com/1235357/cs496-evidence-agent) · [Browse All 22 Blogs](blog.html)
