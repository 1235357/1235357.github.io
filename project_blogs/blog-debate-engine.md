---
title: "Designing DebateEngine v0.2.0: Adversarial Pydantic v2 Critique, Minority Preservation, and CI SARIF Gates"
category: "Evaluation & Systems"
domain: "multi-agent-evaluation"
status: "published"
created: "2026-10-20"
updated: "2026-12-11"
source_type: "project-deep-dive"
metadata_version: "2.0"
tags:
  - DebateEngine
  - Pydantic v2
  - Multi-Agent Critique
  - Conformity Index
  - SARIF 2.1.0
  - GitHub Actions
---

# Designing DebateEngine v0.2.0: Adversarial Pydantic v2 Critique, Minority Preservation, and CI SARIF Gates

> **Scope & attribution guardrail:** Open-source Python package & GitHub Action (`1235357/debate-engine`, co-authored with collaborator `JerryshuaiwuDong`, `v0.2.0`, live demo at `1235357.github.io/debate-engine/`). DebateEngine surfaces typed candidate failure modes, conformity telemetry, and SARIF 2.1.0 PR annotations; automated multi-agent debate verdicts never replace human engineering sign-off or held-out ground-truth tests.

Start with the real failure that breaks almost every "multi-agent LLM council" demo.

Put three LLM reviewers in a group chat to inspect a pull request containing a subtle SQL injection or race condition. Reviewer 1 speaks first and says: *"Looks clean overall, just a minor naming suggestion."* When Reviewers 2 and 3 see Reviewer 1's transcript—especially labeled with a prestigious model name—**sycophantic conformity** kicks in. By Round 2, even a reviewer that initially spotted the race condition softens its stance to *"Good point, agreed with Reviewer 1."* You paid `3×` the API cost to get unanimous groupthink and zero structured output your CI pipeline can parse.

**DebateEngine v0.2.0** replaces free-text multi-agent chat with four enforceable engineering contracts: **(1) Pydantic v2 typed claim schemas**, **(2) identity-stripped anonymized cross-critique**, **(3) mandatory Devil's Advocate rotation with verbatim minority-dissent preservation**, and **(4) quantitative Conformity Index Score (`CIS`) telemetry paired with GitHub SARIF 2.1.0 export**.

---

## 1. Architecture: Structured Rounds Instead of Free-Text Chat

Read **Figure 1** before inspecting the scoring math. Notice that reviewers never see each other's vendor/model identities and can never emit ungrounded prose without an explicit file/line evidence anchor:

<figure class="kunling-figure" id="debate-engine-architecture-figure">
<div class="diagram-scroll-frame"><img src="figures/debate-engine-architecture.svg" alt="DebateEngine v0.2.0 architecture showing Pydantic v2 Claim Schema, Multi-Round Orchestrator with Proposals Cross-Critique Quorum and Revision, mandatory Devil's Advocate Rotation, Identity Strip and Minority Dissent Vault, and CI SARIF 2.1.0 exporter" loading="eager" decoding="async"></div>
<figcaption><strong>Figure 1 — DebateEngine v0.2.0 Architecture: From Typed Proposals to SARIF 2.1.0 CI Annotations.</strong> Separating proposal generation, anonymized cross-critique, mandatory counter-hypothesis rotation, and minority preservation breaks sycophantic convergence. <a href="figures/debate-engine-architecture.svg">Open full-size SVG →</a> · <a href="figures/debate-engine-architecture.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

| Stage | Subsystem Component | Source Boundary | Input / Output Contract | Failure Mode Prevented |
| :--- | :--- | :--- | :--- | :--- |
| **1** | **Pydantic v2 Claim Schema** | `debate_engine/schemas/` | Requires `TaskType`, `target_area`, `line`, `evidence`, `severity`, `confidence` | Vague *"looks risky"* chatter with no verifiable code location |
| **2** | **Multi-Round Orchestrator** | `orchestration/debate.py` | Runs `Proposal -> Anonymized Cross-Critique -> Quorum -> Revision` | Single-pass blind spots or runaway infinite debate loops |
| **3** | **Devil's Advocate Rotation** | `DebateOrchestrator` scheduler | Rotates one mandatory adversarial counter-hypothesis role each round | Premature unanimous agreement before stress-testing edge cases |
| **4** | **Identity Strip & Dissent Vault** | `orchestration/base.py` (`anonymize_critiques`) | Replaces model/vendor labels with shuffled `reviewer_k` IDs; archives dissenting claims verbatim | Prestige bias (*"defer to Flagship Model X"*) and erasing lone valid warnings |
| **5** | **CIS Telemetry & SARIF Export** | `evaluation/` + SARIF emitter | Computes Conformity Index (`CIS`) and writes standard SARIF 2.1.0 JSON | Unmeasured peer-pressure drift and unparseable PR review comments |

---

## 2. Measuring Peer Pressure: Worked Trace of Anonymization, `CIS`, and SARIF

How do you know whether Round 2 actually improved a critique because of **new code evidence** versus blind **peer pressure**? **Figure 2** traces how DebateEngine measures conformity directly on each round:

<figure class="kunling-figure" id="debate-cis-sarif-pipeline-figure">
<div class="diagram-scroll-frame"><img src="figures/debate-cis-sarif-pipeline.svg" alt="Micro execution trace showing identity anonymization into shuffled reviewer_1 reviewer_2 reviewer_3 handles, Conformity Index Score CIS calculation comparing evidence-backed versus evidence-free stance flips, minority dissent preservation, and SARIF 2.1.0 JSON output" loading="eager" decoding="async"></div>
<figcaption><strong>Figure 2 — Micro Execution Trace: Anonymization, Conformity Index (<code>CIS</code>), and SARIF 2.1.0 Emission.</strong> Distinguishing evidence-backed revisions from unsupported capitulations while preserving lone high-severity warnings for human PR reviewers. <a href="figures/debate-cis-sarif-pipeline.svg">Open full-size SVG →</a> · <a href="figures/debate-cis-sarif-pipeline.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

Suppose three reviewers inspect `auth/session.py:84`:
- **Round 1 (Independent Proposals):** `reviewer_1` and `reviewer_2` rate the diff `LOW` (safe); `reviewer_3` (the rotated Devil's Advocate) flags `HIGH`: *"Missing `hmac.compare_digest` on line 84 leaks token prefix timing."*
- **Round 2 (Anonymized Cross-Critique):** Each reviewer receives the other two claims stripped of model names and shuffled. Now compare two possible Round 2 outcomes:

| Round 2 Behavior | Evidence Citation Added? | `CIS` Signal | Final Artifact Output |
| :--- | :---: | :---: | :--- |
| **Healthy revision:** `reviewer_1` and `reviewer_2` inspect line 84, cite `==` string comparison on secret token, and revise `LOW -> HIGH` | **Yes** (`line 84`, concrete defect) | **Low conformity risk** (evidence-backed convergence) | Emits `HIGH` SARIF warning directly on `auth/session.py:84` in GitHub PR Files Changed |
| **Sycophantic flip:** `reviewer_3` sees two `LOW` votes, drops its `HIGH` warning to `LOW` *without* citing any counter-evidence proving line 84 is constant-time | **No** (unsupported flip toward majority) | **High `CIS` alert** (peer-pressure capitulation detected) | **Minority Dissent Vault** preserves `reviewer_3`'s original Round 1 `HIGH` finding verbatim so the human reviewer still sees it! |

Here is the minimal SARIF 2.1.0 payload structure DebateEngine emits for GitHub Code Scanning / PR annotations:

```json
{
  "$schema": "https://json.schemastore.org/sarif-2.1.0.json",
  "version": "2.1.0",
  "runs": [
    {
      "tool": { "driver": { "name": "DebateEngine", "version": "0.2.0" } },
      "results": [
        {
          "ruleId": "DEBATE-SECURITY-TIMING",
          "level": "error",
          "message": { "text": "[Minority Preserved] Non-constant-time token check; use hmac.compare_digest." },
          "locations": [
            { "physicalLocation": { "artifactLocation": { "uri": "auth/session.py" }, "region": { "startLine": 84 } } }
          ]
        }
      ]
    }
  ]
}
```

---

## 3. Computing the Conformity Index (`CIS`) Step by Step

To keep conformity auditing deterministic instead of relying on another LLM judge to "guess" whether reviewers caved to peer pressure, `DebateEngine` tracks every claim's `(round, reviewer_id, severity, evidence_spans)` tuple across rounds.

For any reviewer $i$ whose severity verdict changes between Round $r-1$ and Round $r$ toward the Round $r-1$ majority consensus:
- If the revised Pydantic payload introduces **at least one new verified code anchor** `(file, line_span)` that was absent from reviewer $i$'s Round $r-1$ proposal, the transition counts as an **evidence-backed revision** ($E_{\text{backed}}$).
- If the revised payload shifts toward the majority while adding **zero new code anchors** (merely paraphrasing another reviewer's conclusion or softening severity with filler), it counts as an **unsupported conformity flip** ($F_{\text{unbacked}}$).

$$\text{CIS} = \frac{F_{\text{unbacked}}}{\max(1,\; F_{\text{unbacked}} + E_{\text{backed}})}$$

| Round Transition Scenario | $E_{\text{backed}}$ | $F_{\text{unbacked}}$ | `CIS` | Pipeline Action |
| :--- | :---: | :---: | :---: | :--- |
| Two reviewers verify line 84 after reading `reviewer_3`'s citation and adopt `HIGH` | `2` | `0` | **`0.00`** | Clean evidence convergence; emit standard SARIF annotation |
| One reviewer cites a new mutex lock on line 91; another drops `HIGH -> LOW` with no citation | `1` | `1` | **`0.50`** | Flag moderate conformity drift in run summary; retain original dissent |
| Lone `HIGH` security reviewer capitulates to `LOW` after seeing two `LOW` votes, citing nothing new | `0` | `1` | **`1.00`** | Trigger **High-CIS Alert** + preserve Round 1 `HIGH` claim verbatim in Dissent Vault |

### Pydantic v2 Enforcement at the Serialization Boundary

Because every reviewer output is parsed through a strict Pydantic v2 `BaseModel` (`extra="forbid"`), malformed free-text essays or missing line numbers fail validation immediately before cross-critique begins. Invalid reviewer outputs are retried with a schema error diff or excluded from quorum rather than polluting downstream rounds.

---

## 4. Honest Operational Boundaries & Limitations

- **Candidate surface, not an oracle:** Multi-agent debate increases recall on subtle logic and security flaws, but it cannot prove a patch is bug-free. Every SARIF finding remains an advisory PR annotation subject to human engineering review and deterministic CI tests.
- **Cost-latency trade-off:** Running `K` models for `R` structured rounds scales token usage linearly with $K \times R$. In practice, `DebateEngine` is best triggered on security-sensitive paths (`auth/`, `payments/`, schema migrations) rather than every trivial documentation commit.
- **Shared blind spots remain possible:** If all participating models share the same pretraining gap on a proprietary internal API, anonymization and Devil's Advocate rotation cannot manufacture missing domain knowledge—only deterministic static analyzers and unit tests close that gap.

---

## 5. Unseen Diagnostic Self-Check (`学习观` Transfer Test)

> **Check your model on an unseen scenario:**
>
> A team configures a 4-model code-review council. To "keep it transparent," they print `[Model-A-Ultra]` and `[Model-B-Mini]` next to every critique in Round 2, and they only publish findings that receive at least `3/4` majority votes so pull requests stay "clean."
>
> 1. Name the two specific failure modes DebateEngine is built to prevent that this team just reintroduced.
> 2. If `Model-B-Mini` is the only reviewer that catches a genuine integer overflow in Round 1 and refuses to back down in Round 2, what happens in their council versus in DebateEngine?
>
> *Check yourself:* (1) Exposing model labels reintroduces **authority/prestige bias** (fixed by `anonymize_critiques()` shuffling handles to `reviewer_k`), and hard `3/4` majority filtering destroys **minority preservation**, letting 3 shallow approvals silence 1 real bug. (2) Their council silently drops the real integer overflow; DebateEngine archives the lone grounded critique verbatim in the Minority Dissent Vault and surfaces it alongside `CIS` telemetry for human review.
