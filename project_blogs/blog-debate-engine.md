---
title: "How DebateEngine turns a disagreement into a review artifact"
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
  - Conformity Impact Score
  - SARIF 2.1.0
  - GitHub Actions
---

<a id="designing-debateengine-v020-adversarial-pydantic-v2-critique-minority-preservation-and-ci-sarif-gates"></a>

# How DebateEngine turns a disagreement into a review artifact

Three reviewers inspect a pull request for an export service. Two approve it, while the third asks what happens if a user double-clicks **Export** and launches two overlapping jobs. Collapsing that review into a majority vote erases the duplicate-job warning before anyone writes a regression test.

Replacing free-form chat threads with a typed critique schema keeps both the judge's synthesis and dissenting minority objections intact as structured artifacts that continuous integration (CI) can inspect.

<a id="1-architecture-structured-rounds-instead-of-free-text-chat"></a>

## Pass typed critiques instead of free-text chat

Every critique object in the [Pydantic v2 schema](https://github.com/1235357/debate-engine/blob/6c3122fc5341af21d05b61772ae4acedbb8bdcf2/src/debate_engine/schemas/critique.py) requires six fields—target area, defect type, severity, evidence, suggested fix, and confidence—so downstream stages inspect concrete claims rather than vague prose.

| Stage | Passed artifact | What a human inspects |
|---|---|---|
| Critique | Typed defect, severity, evidence, fix, confidence | Whether the fix tests the cited risk |
| Peer reading | Copies labeled **Critic Alpha**, **Beta**, **Gamma** (adversarial flag visible) | Anonymized labels; prose can still hint style |
| Synthesis | Conclusion plus explicit disagreements and minority opinions | Whether duplicate-export dissent survives |

Follow the left lane of Figure 1 from typed critiques through anonymized peer reading into synthesis and export; the right lane contrasts the separate blind human-ballot workflow in [ReviewReceipt](blog-reviewreceipt-blind.html).

<figure class="kunling-figure" id="debate-engine-architecture-figure">
<div class="diagram-scroll-frame"><img src="figures/debate-engine-architecture.svg" alt="Left lane: DebateEngine structured critique, peer reading, synthesis, and export. Right lane: separate ReviewReceipt ballot." loading="eager" decoding="async"></div>
<figcaption><strong>Figure 1 — Typed critiques to review export.</strong> Trace the left DebateEngine lane from structured critique to synthesis; the right lane contrasts the separate ReviewReceipt ballot flow. <a href="figures/debate-engine-architecture.svg">SVG →</a> · <a href="figures/debate-engine-architecture.drawio">Draw.io →</a></figcaption>
</figure>

<a id="2-measuring-peer-pressure-worked-trace-of-anonymization-cis-and-sarif"></a>

## Compute CIS and inspect the SARIF export

To check whether critics cave to peer pressure without adopting substantive fixes, we track two separate outputs: the **Conformity Impact Score (CIS)**—a heuristic ratio measuring how many stance shifts lacked an adopted high-severity critique—and a **Static Analysis Results Interchange Format (SARIF)** report for GitHub code-scanning alerts.

Run two invented export-service revisions locally through the evaluator to see both outputs diverge:

| Local fixture revision | Critique | CIS count |
|---|---|---|
| “Repeat submission starts second job” → “Identical requests reuse saved job ID” | `MAJOR`, adopted | 1 meaningful; 1 high-severity adopted |
| “Progress labels use sentences” → “Choose short titles” | `MINOR`, adopted | 1 meaningful |

Read Figure 2 top to bottom: the upper lane computes `CIS = 0.50` across those two revisions, while the lower lane serializes `critiques_summary` into CI SARIF alerts without conflating the two signals.

<figure class="kunling-figure" id="debate-cis-sarif-pipeline-figure">
<div class="diagram-scroll-frame"><img src="figures/debate-cis-sarif-pipeline.svg" alt="Top: two revisions produce CIS 0.50. Bottom: summary critique feeds SARIF exporter." loading="eager" decoding="async"></div>
<figcaption><strong>Figure 2 — Conformity scoring versus SARIF export.</strong> Top: revision history yields <code>CIS = 0.50</code>. Bottom: summary critiques map into CI SARIF alerts. <a href="figures/debate-cis-sarif-pipeline.svg">SVG →</a> · <a href="figures/debate-cis-sarif-pipeline.drawio">Draw.io →</a></figcaption>
</figure>

<a id="3-computing-the-conformity-index-cis-step-by-step"></a>

<div class="math-formula"><code>CIS = 1 - (adopted_high_severity_changes / total_stance_changes) = 1 - 1/2 = 0.50</code></div>

The [CIS helper](https://github.com/1235357/debate-engine/blob/6c3122fc5341af21d05b61772ae4acedbb8bdcf2/src/debate_engine/eval/metrics.py#L206-L263) identifies meaningful edits via keyword overlap and counts adopted `MAJOR` or `CRITICAL` matches (returning `0.0` when no meaningful edits occurred). Because severity drives the numerator, relabeling a critique's severity shifts the proxy even when the underlying evidence has not changed.

```json
{
  "cis": { "value": 0.5, "adopted_high_severity_changes": 1, "total_stance_changes": 2 },
  "sarif_map": { "CRITICAL": "error", "MAJOR": "warning", "other": "note" }
}
```

You can verify the exact CIS arithmetic and SARIF severity mapping locally in five lines of Python:

```python
def score_and_map(adopted_high: int, total_changes: int, severity: str) -> tuple[float, str]:
    cis = 0.0 if total_changes == 0 else round(1.0 - adopted_high / total_changes, 2)
    level = {"CRITICAL": "error", "MAJOR": "warning"}.get(severity, "note")
    return cis, level  # score_and_map(1, 2, "MAJOR") -> (0.5, "warning")
```

<a id="pydantic-v2-enforcement-at-the-serialization-boundary"></a>

Notice an important export boundary in [sarif.py](https://github.com/1235357/debate-engine/blob/6c3122fc5341af21d05b61772ae4acedbb8bdcf2/src/debate_engine/output/sarif.py): SARIF iterates `critiques_summary` (`MAJOR → warning`) and falls back to `reviewed-content` at line 1 whenever concrete file regions are absent. Judge-only entries stored exclusively in `minority_opinions` stay in the consensus record and workflow review comment rather than the SARIF list.

<a id="4-honest-operational-boundaries-limitations"></a>

## How DebateEngine v0.2.0 structures review runs {#applied-in-debateengine-v020}

I co-authored [DebateEngine v0.2.0](https://github.com/1235357/debate-engine/tree/6c3122fc5341af21d05b61772ae4acedbb8bdcf2) with `JerryshuaiwuDong` as an open-source Pydantic v2 Python package wired to a [GitHub Actions SARIF workflow](https://github.com/1235357/debate-engine/blob/6c3122fc5341af21d05b61772ae4acedbb8bdcf2/.github/workflows/debate-review.yml). The worked trace above runs our deterministic scoring and export helpers locally on one invented fixture without live model calls; proving whether the export service actually blocks duplicate jobs still requires an executable concurrency test. Next, [Chapter 2](blog-debate-engine-02-quorum-and-partial-review.html) examines what happens when one critic times out mid-review.

<a id="5-unseen-diagnostic-self-check-transfer-test"></a>

## Where do you find a judge objection missing from SARIF? {#quick-self-check}

The judge logs an unanswered cancellation concern inside `minority_opinions`, with no matching entry in `critiques_summary`. Where must a reviewer look, and what actually settles the risk?

<details>
<summary>Check yourself</summary>
<p>Check the consensus record or workflow review comment, since SARIF exports <code>critiques_summary</code> and can omit judge-only dissent. Then run a focused cancellation test against the service code.</p>
</details>
