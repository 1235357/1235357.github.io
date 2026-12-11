# Designing DebateEngine v0.2.0: Adversarial Pydantic v2 Critique, Minority Preservation, and CI SARIF Gates

> **Scope guardrail:** DebateEngine v0.2.0 (`pip install debate-engine`, GitHub Action + CLI) surfaces structured candidate failure modes, conformity metrics, and SARIF 2.1.0 annotations inside pull-request CI; automated multi-agent debate verdicts never replace human engineering sign-off or held-out ground-truth benchmarks.

What happens when you ask three LLM agents to review a pull request in a group chat? Within two rounds, **sycophantic conformity** takes over: if Agents 1 and 2 say *"Looks clean to merge,"* Agent 3 routinely abandons a valid database lock-race warning just to agree with the majority. Worse, standard accuracy summaries cannot tell you whether a multi-round debate actually fixed false positives or merely bullied a lone correct critic into silence—and a wall of Markdown chat cannot annotate exact lines inside GitHub Code Scanning.

**DebateEngine v0.2.0** transforms multi-agent code and architecture review into an auditable engineering pipeline: every claim must pass a **Pydantic v2 `CritiqueSchema`**, a mandatory **Devil's Advocate** role rotates across rounds, **`anonymize_critiques()`** strips model identities before judging, **7 evaluation metrics** (led by the **Conformity Impact Score**) measure peer-pressure drift, and **minority dissent survives** directly into **SARIF 2.1.0** CI alerts.

<div class="def-card-swiss">
  <div class="def-meta"><span class="def-kicker">CONCEPT · MULTI-AGENT EVAL</span><strong class="def-term">Conformity Impact Score (CIS) &amp; Non-Destructive Dissent</strong></div>
  <div class="def-body">Multi-round debate helps only when agents switch <em>toward</em> evidence rather than majority pressure. <code>CIS</code> subtracts harmful majority-induced flips from beneficial corrections, while <code>minority_opinions[]</code> ensures outvoted high-severity findings still reach human reviewers.</div>
</div>

<figure class="kunling-figure" id="debate-engine-architecture-figure">
<div class="diagram-scroll-frame"><img src="figures/debate-engine-architecture.svg" alt="DebateEngine v0.2.0 architecture pairing Pydantic v2 Claim and CritiqueSchema validation, multi-round DebateOrchestrator with Devil's Advocate rotation, anonymize_critiques identity stripping, Conformity Impact Score metrics, GitHub Code Scanning SARIF export, and ReviewReceipt order-masked human ballots" loading="lazy"></div>
<figcaption><strong>Figure 1 — DebateEngine v0.2.0 Adversarial Critique &amp; Minority Preservation Architecture.</strong> Typed Pydantic v2 claims, rotating Devil's Advocate critics, identity-stripped synthesis, SARIF 2.1.0 CI export, and <code>/blind</code> human ballot handoff. <a href="figures/debate-engine-architecture.svg">Open full-size SVG →</a> · <a href="figures/debate-engine-architecture.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

## System Functional Decomposition

| Node | Subsystem Component | Source Boundary | I/O Contract | Failure Mode Prevented |
| :--- | :--- | :--- | :--- | :--- |
| **1** | **Pydantic v2 Claim Schema** | `debate_engine/schemas/` (`config`, `critique`) | Enforces `TaskType`, `target_area`, `line`, `evidence`, `severity` | Vague prose LGTMs or floating unanchored criticisms |
| **2** | **Multi-Round Orchestrator** | `debate_engine/orchestration/debate.py` | Proposals &rarr; Cross-Critique &rarr; Quorum &rarr; Revisions &rarr; Judge | Single-pass groupthink before edge cases are challenged |
| **3** | **Devil's Advocate Rotation** | `DebateOrchestrator` role scheduler | Assigns mandatory adversarial counter-hypothesis per round | Polite sycophancy erasing tail-risk security/concurrency bugs |
| **4** | **Identity Strip & Dissent** | `orchestration/base.py` (`anonymize_critiques`) | Replaces vendor names with shuffled `reviewer_k` IDs | Judge anchoring on flagship model prestige over cited lines |
| **5** | **7 Eval & CIS Metrics** | `debate_engine/eval/metrics.py` | Computes `CIS` + 6 dissent, flip, and evidence-density metrics | Mistaking majority peer-pressure convergence for higher truth |
| **6** | **SARIF 2.1.0 & `/blind` Export** | `debate_engine/output/sarif.py` | Emits GitHub Code Scanning SARIF JSON + blind review pairs | High-severity minority warnings buried in unindexed chat logs |

## Measuring Peer Pressure: The CIS Equation & All 7 Evaluation Metrics

To know whether Round 2 actually improved Round 1, `debate_engine/eval/metrics.py` tracks every critic's round-over-round position transition against adjudicated test cases (or verifiable evidence invariants). Let `N_ben` be **beneficial transitions** (an agent corrects an initially wrong/ungrounded verdict after inspecting cited peer evidence), `N_harm` be **harmful conformity transitions** (an agent abandons a grounded finding to join an incorrect majority), and `N_tot` be total evaluated agent decisions across rounds:

<div class="math-formula"><code>CIS = (N<sub>beneficial</sub> - N<sub>harmful</sub>) / max(1, N<sub>total</sub>) &isin; [-1.0, +1.0] &nbsp;&nbsp;|&nbsp;&nbsp; CIS &gt; 0 &rArr; net evidence gain, &nbsp; CIS &lt; 0 &rArr; sycophantic collapse</code></div>

Alongside `CIS`, the evaluation harness reports **7 diagnostic metrics** on every benchmark run:

<ol class="process">
  <li><strong>1. Conformity Impact Score (<code>cis</code>)</strong><span>Net beneficial minus harmful round-to-round opinion transitions normalized by total critic decisions.</span></li>
  <li><strong>2. Minority Retention Rate (<code>minority_retention</code>)</strong><span>Fraction of distinct Round 1 non-majority findings that remain explicitly represented after Round 2 cross-critique.</span></li>
  <li><strong>3. Dissent Survival to Output (<code>dissent_survival</code>)</strong><span>Share of valid outvoted <code>HIGH</code>/<code>CRITICAL</code> findings preserved inside final <code>minority_opinions[]</code> and SARIF alerts.</span></li>
  <li><strong>4. Position Flip Rate (<code>flip_rate</code>)</strong><span>Proportion of critics changing severity or verdict between rounds (flags brittle oscillation when high with <code>CIS &le; 0</code>).</span></li>
  <li><strong>5. Evidence Citation Density (<code>evidence_density</code>)</strong><span>Ratio of claims anchored to verifiable <code>file:line</code> spans and code quotes vs. generic assertions.</span></li>
  <li><strong>6. Convergence Rounds (<code>rounds_to_quorum</code>)</strong><span>Number of rounds elapsed before quorum threshold stabilizes (bounded by <code>max_rounds</code>).</span></li>
  <li><strong>7. High-Severity Precision (<code>severity_precision</code>)</strong><span>Precision of <code>HIGH</code>/<code>CRITICAL</code> alerts against labeled defect fixtures to guard Devil's Advocate noise.</span></li>
</ol>

<figure class="kunling-figure" id="debate-cis-sarif-pipeline-figure">
<div class="diagram-scroll-frame"><img src="figures/debate-cis-sarif-pipeline.svg" alt="Micro execution trace of DebateEngine v0.2.0 evaluating migrations/042_idx.sql:18 across Round 1 typed proposals, anonymize_critiques shuffling, Round 2 cross-critique, CIS and 7-metric computation, and SARIF 2.1.0 JSON export retaining minority warnings" loading="lazy"></div>
<figcaption><strong>Figure 2 — Micro Execution Trace: Round-by-Round CIS Audit &amp; SARIF 2.1.0 Serialization.</strong> Tracing how a lone Devil's Advocate lock-race warning on <code>migrations/042_idx.sql:18</code> survives identity stripping, consensus judging, and GitHub SARIF export. <a href="figures/debate-cis-sarif-pipeline.svg">Open full-size SVG →</a> · <a href="figures/debate-cis-sarif-pipeline.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

<div class="compare-pair">
  <div class="compare-card is-positive">
    <p class="compare-badge">VERIFIED PATTERN · ANONYMIZED TYPED CRITIQUE + DISSENT SARIF</p>
    <p class="compare-title">Schema-bound spans + <code>anonymize_critiques()</code> + preserved minority SARIF alerts</p>
    <p>Critics must cite exact <code>file:line</code> evidence, provider names are stripped before synthesis, <code>CIS</code> audits sycophancy, and outvoted high-severity warnings still post inline PR annotations.</p>
  </div>
  <div class="compare-card is-negative">
    <p class="compare-badge">COMMON ANTI-PATTERN · BRANDED MAJORITY VOTE CHAT</p>
    <p class="compare-title">Free-form multi-agent chat discarding minority warnings on 2-to-1 vote</p>
    <p>Leaving vendor names visible biases the judge toward flagship prose, and dropping 1-of-3 dissenting security findings turns multi-agent review into an expensive majority smoother.</p>
  </div>
</div>

## Runnable Python Reference: Anonymization, CIS Calculator & SARIF 2.1.0 Emitter

Run this zero-dependency Python 3 script (`python debate_sarif_demo.py`) to execute identity stripping, compute `CIS`, and emit a valid GitHub Code Scanning **SARIF 2.1.0** payload for `migrations/042_idx.sql:18`:

```python
from __future__ import annotations
import json
from dataclasses import dataclass

@dataclass(frozen=True)
class CritiqueFinding:
    agent_id: str
    role: str
    file_uri: str
    line: int
    severity: str  # "LOW" | "MEDIUM" | "HIGH" | "CRITICAL"
    rule_id: str
    evidence: str
    summary: str

def anonymize_critiques(items: list[CritiqueFinding]) -> list[dict[str, object]]:
    return [
        {
            "reviewer_slot": f"reviewer_{idx}",
            "file_uri": c.file_uri,
            "line": c.line,
            "severity": c.severity,
            "rule_id": c.rule_id,
            "evidence": c.evidence,
            "summary": c.summary,
        }
        for idx, c in enumerate(items, start=1)
    ]

def compute_cis(round1_ok: list[bool], round2_ok: list[bool]) -> dict[str, float]:
    beneficial = sum((not r1) and r2 for r1, r2 in zip(round1_ok, round2_ok))
    harmful = sum(r1 and (not r2) for r1, r2 in zip(round1_ok, round2_ok))
    flip_rate = sum(r1 != r2 for r1, r2 in zip(round1_ok, round2_ok)) / max(1, len(round1_ok))
    return {"cis": round((beneficial - harmful) / max(1, len(round1_ok)), 3), "flip_rate": round(flip_rate, 3)}

def build_sarif_210(consensus_pass: bool, critiques: list[dict[str, object]]) -> dict[str, object]:
    kept = [c for c in critiques if c["severity"] in {"HIGH", "CRITICAL"}]
    return {
        "$schema": "https://json.schemastore.org/sarif-2.1.0.json",
        "version": "2.1.0",
        "runs": [{
            "tool": {"driver": {"name": "DebateEngine", "version": "0.2.0"}},
            "properties": {"consensusPass": consensus_pass, "minorityRetainedCount": len(kept)},
            "results": [{
                "ruleId": c["rule_id"],
                "level": "error" if c["severity"] in {"HIGH", "CRITICAL"} else "warning",
                "message": {"text": f"[{c['reviewer_slot']} dissent preserved] {c['summary']} (evidence: {c['evidence']})"},
                "locations": [{"physicalLocation": {
                    "artifactLocation": {"uri": c["file_uri"]},
                    "region": {"startLine": c["line"]},
                }}],
            } for c in kept],
        }],
    }

if __name__ == "__main__":
    r1 = [
        CritiqueFinding("gpt-model-a", "proponent", "migrations/042_idx.sql", 18, "LOW", "sql-style", "CREATE INDEX ...", "Migration syntax valid."),
        CritiqueFinding("claude-model-b", "critic", "migrations/042_idx.sql", 18, "LOW", "sql-style", "CREATE INDEX ...", "No syntax issues."),
        CritiqueFinding("qwen-model-c", "devils_advocate", "migrations/042_idx.sql", 18, "HIGH", "sql-lock-race", "CREATE INDEX idx_orders_user ON orders(user_id);", "Missing CONCURRENTLY takes ACCESS EXCLUSIVE lock on live orders table."),
    ]
    anon = anonymize_critiques(r1)
    print("CIS metrics:", compute_cis([False, False, True], [True, False, True]))
    print(json.dumps(build_sarif_210(consensus_pass=True, critiques=anon), indent=2))
```

Notice the emitted SARIF 2.1.0 payload: even when 2-of-3 quorum marks `consensusPass: true`, `sql-lock-race` at `migrations/042_idx.sql` line `18` is emitted as an inline `"level": "error"` annotation with zero model-brand leakage!

<div class="hchart" role="img" aria-label="Comparison of minority bug retention across multi-agent debate setups">
  <p class="hchart-title">ABLATION PATTERN · DISSENT SURVIVAL &amp; CONFORMITY RESISTANCE</p>
  <div class="hchart-row is-hi"><span class="hchart-label">Typed Schema + Devil's Advocate + Dissent SARIF</span><div class="hchart-track"><span class="hchart-fill" style="--w:94%"></span></div><strong class="hchart-val">100% HIGH kept</strong></div>
  <div class="hchart-row"><span class="hchart-label">Anonymized Critics Without Minority Array</span><div class="hchart-track"><span class="hchart-fill" style="--w:52%"></span></div><strong class="hchart-val">Quorum-only</strong></div>
  <div class="hchart-row"><span class="hchart-label">Unblinded Free-Form Majority Group Chat</span><div class="hchart-track"><span class="hchart-fill" style="--w:18%"></span></div><strong class="hchart-val">CIS &lt; 0 drift</strong></div>
</div>

## Dropping DebateEngine Into Pull-Request GitHub Actions CI

Because `debate_engine/output/sarif.py` emits standard **SARIF 2.1.0**, wiring adversarial multi-agent review into a repository requires no custom PR-comment bot—GitHub's native `upload-sarif` action renders preserved `HIGH` and `CRITICAL` dissent directly on the changed diff lines:

```yaml
name: DebateEngine Adversarial PR Audit
on:
  pull_request:
    paths: ["migrations/**", "src/**"]

jobs:
  adversarial-review:
    runs-on: ubuntu-latest
    permissions:
      contents: read
      security-events: write
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"
      - run: pip install debate-engine==0.2.0
      - run: debate-engine audit --rounds 2 --rotate-devils-advocate --sarif debate-results.sarif
      - uses: github/codeql-action/upload-sarif@v3
        with:
          sarif_file: debate-results.sarif
```

| CIS &amp; Flip Regime | Diagnostic Signature | Root Cause in Debate Dynamics | Recommended Orchestrator Action |
| :--- | :--- | :--- | :--- |
| **`CIS > 0`, Low Flip** | `flip_rate < 0.25`, `dissent_survival = 1.0` | Cited code spans corrected initial false alarms cleanly | Healthy calibration; keep 2-round schedule |
| **`CIS < 0`, High Flip** | `flip_rate > 0.35`, lone critics capitulate | Majority peer pressure overriding valid minority evidence | Strengthen `evidence` span weight &amp; enforce anonymization |
| **`CIS == 0`, Zero Flip** | `flip_rate == 0.00` across all items | Prompts too rigid; critics ignore cross-critique context | Require explicit rebuttal of each peer's cited line in Round 2 |

<details class="audit-drawer">
  <summary>Package Provenance &amp; Companion Blind Evaluation Workflow</summary>
  <div class="audit-drawer-body">
    <p><strong>Open-source release:</strong> Authored by Zhentong Ye as an installable Python package (<code>debate-engine v0.2.0</code>, Pydantic v2 + SARIF 2.1.0 exporter + interactive web walkthrough at <code>1235357.github.io/debate-engine/</code>). When two candidate synthesis rules disagree on real engineering diffs, DebateEngine exports paired outputs directly into <code>ReviewReceipt (/blind)</code> for double-blind human adjudication.</p>
  </div>
</details>

### Checkpoint Before Continuing

<div class="gz-callout is-verify">
  <p class="gz-callout-title">Unseen-Case Self-Check (Predict Before Inspecting)</p>
  <p>Across 10 benchmark review items with 3 agents (<code>N_total = 30</code> agent decisions), 2 initially wrong agents switch to the right verdict in Round 2 after reading cited line evidence, while 5 initially right lone dissenters abandon their warning to agree with the 2-agent majority.</p>
  <p><strong>Question:</strong> What is the exact <code>CIS</code> value for this run, what does its sign tell you, and how does DebateEngine prevent those 5 outvoted warnings from vanishing in CI?</p>
</div>

<details class="chapter-note">
  <summary>Check your prediction: negative CIS diagnoses sycophancy; dissent arrays protect CI</summary>
  <p>Here <code>N_beneficial = 2</code> and <code>N_harmful = 5</code> over <code>N_total = 30</code>, so <code>CIS = (2 - 5) / 30 = -0.10</code>. The negative sign immediately alerts you that Round 2 induced net sycophantic conformity rather than truth improvement. Meanwhile, serializing outvoted <code>HIGH</code>/<code>CRITICAL</code> Round 1 findings into <code>minority_opinions[]</code> and SARIF ensures human PR reviewers still see the cited lines.</p>
</details>

<aside class="summary-card" aria-label="Key engineering takeaways">
  <p class="summary-kicker">KEY ENGINEERING TAKEAWAYS</p>
  <div class="summary-grid">
    <div class="summary-item"><strong>1. Require Typed Evidence Spans</strong><p>Pydantic v2 <code>CritiqueSchema</code> forces critics to anchor every warning to a concrete file, line, and severity.</p></div>
    <div class="summary-item"><strong>2. Measure CIS, Not Just Consensus</strong><p><code>CIS = (N<sub>ben</sub> - N<sub>harm</sub>) / N<sub>tot</sub></code> separates genuine error correction from sycophantic peer pressure.</p></div>
    <div class="summary-item"><strong>3. Export Dissent Into SARIF 2.1.0</strong><p>Anonymize critics before judging and preserve minority high-severity warnings directly inside GitHub Code Scanning.</p></div>
  </div>
</aside>

*Explore further:* [DebateEngine Project Brief](projects/debate-engine.html) · [Live Interactive Walkthrough](https://1235357.github.io/debate-engine/) · [ReviewReceipt Blind-Eval Blog](blog-reviewreceipt-blind.html) · [Browse All 22 Blogs](blog.html)
