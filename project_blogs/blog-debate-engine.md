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

Three reviewers inspect an export service; one asks what happens when a user clicks **Export** twice. A single approval count erases that failure mode, whereas a typed critique schema preserves both the judge's conclusion and minority dissent as actionable tests.

<a id="1-architecture-structured-rounds-instead-of-free-text-chat"></a>

## Pass typed critiques instead of free-text chat

Each critique requires six fields—target area, defect type, severity, evidence, suggested fix, and confidence—so later stages verify concrete claims rather than vague prose.

| Stage | Passed artifact | What a human inspects |
|---|---|---|
| Critique | Typed defect, severity, evidence, fix, confidence | Whether the fix tests the cited risk |
| Peer reading | Copies labeled **Critic Alpha**, **Beta**, **Gamma** (adversarial flag visible) | Anonymized labels; prose can still hint style |
| Synthesis | Conclusion plus explicit disagreements and minority opinions | Whether duplicate-export dissent survives |

<figure class="kunling-figure" id="debate-engine-architecture-figure">
<div class="diagram-scroll-frame"><img src="figures/debate-engine-architecture.svg" alt="Left lane: DebateEngine structured critique, peer reading, synthesis, and export. Right lane: separate ReviewReceipt ballot." loading="eager" decoding="async"></div>
<figcaption><strong>Figure 1. Typed critiques to review export.</strong> Trace the left DebateEngine lane; the right lane contrasts the separate ReviewReceipt ballot model. <a href="figures/debate-engine-architecture.svg">SVG</a> · <a href="figures/debate-engine-architecture.drawio">Draw.io</a></figcaption>
</figure>

<a id="2-measuring-peer-pressure-worked-trace-of-anonymization-cis-and-sarif"></a>

## Compute CIS and inspect the SARIF export

Two invented export-service revisions run directly through the local evaluator separate change-history scoring from CI export:

| Local fixture revision | Critique | CIS count |
|---|---|---|
| “Repeat submission starts second job” → “Identical requests reuse saved job ID” | `MAJOR`, adopted | 1 meaningful; 1 high-severity adopted |
| “Progress labels use sentences” → “Choose short titles” | `MINOR`, adopted | 1 meaningful |

<figure class="kunling-figure" id="debate-cis-sarif-pipeline-figure">
<div class="diagram-scroll-frame"><img src="figures/debate-cis-sarif-pipeline.svg" alt="Top: two revisions produce CIS 0.50. Bottom: summary critique feeds SARIF exporter." loading="eager" decoding="async"></div>
<figcaption><strong>Figure 2. Separate conformity scoring from SARIF export.</strong> Top: revision history yields <code>CIS = 0.50</code>. Bottom: summary critiques map into CI SARIF alerts. <a href="figures/debate-cis-sarif-pipeline.svg">SVG</a> · <a href="figures/debate-cis-sarif-pipeline.drawio">Draw.io</a></figcaption>
</figure>

<a id="3-computing-the-conformity-index-cis-step-by-step"></a>

<div class="math-formula"><code>CIS = 1 - (adopted_high_severity_changes / total_stance_changes) = 1 - 1/2 = 0.50</code></div>

**Conformity Impact Score (CIS)** flags meaningful edits via keyword overlap and counts adopted `MAJOR`/`CRITICAL` matches (`0.0` if no meaningful edits occur); relabeling severity shifts the proxy even when evidence is unchanged.

```json
{
  "cis": { "value": 0.5, "adopted_high_severity_changes": 1, "total_stance_changes": 2 },
  "sarif_map": { "CRITICAL": "error", "MAJOR": "warning", "other": "note" }
}
```

<a id="pydantic-v2-enforcement-at-the-serialization-boundary"></a>

SARIF export iterates `critiques_summary` (`MAJOR → warning`) and emits `reviewed-content` / line-1 placeholders when concrete regions are missing—read the consensus record or workflow comment for judge minority opinions.

<a id="4-honest-operational-boundaries-limitations"></a>

## Applied in DebateEngine v0.2.0

Co-authored with `JerryshuaiwuDong` as an open-source Pydantic v2 Python package with GitHub Actions SARIF export; validating the export bug itself still requires a repeat-submission job-count test.

*Scope & attribution:* Runs deterministic v0.2.0 scoring and export helpers locally on one invented fixture without provider calls. [Source](https://github.com/1235357/debate-engine/tree/6c3122fc5341af21d05b61772ae4acedbb8bdcf2) · [Schema](https://github.com/1235357/debate-engine/blob/6c3122fc5341af21d05b61772ae4acedbb8bdcf2/src/debate_engine/schemas/critique.py) · [Orchestration](https://github.com/1235357/debate-engine/blob/6c3122fc5341af21d05b61772ae4acedbb8bdcf2/src/debate_engine/orchestration/base.py) · [CIS](https://github.com/1235357/debate-engine/blob/6c3122fc5341af21d05b61772ae4acedbb8bdcf2/src/debate_engine/eval/metrics.py#L206-L263) · [SARIF](https://github.com/1235357/debate-engine/blob/6c3122fc5341af21d05b61772ae4acedbb8bdcf2/src/debate_engine/output/sarif.py) · [Workflow](https://github.com/1235357/debate-engine/blob/6c3122fc5341af21d05b61772ae4acedbb8bdcf2/.github/workflows/debate-review.yml)

<a id="5-unseen-diagnostic-self-check-transfer-test"></a>

## Check yourself {#quick-self-check}

<div class="gz-callout is-verify">
<p class="gz-callout-title">Unseen transfer check</p>
<p>The judge logs an unanswered cancellation concern in <code>minority_opinions</code>, with no entry in <code>critiques_summary</code>. Where must a reviewer look, and what settles it?</p>
</div>

<details>
<summary>Check yourself</summary>
<p>Check the consensus record or workflow review comment, since SARIF exports <code>critiques_summary</code> and can omit judge-only dissent. Then run a focused cancellation test on the code.</p>
</details>
