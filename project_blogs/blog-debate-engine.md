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

Three reviewers see a proposal for an export service. One asks what happens when a user clicks **Export** twice. A review that keeps this question visible gives the team a concrete test to run. A single approval count tells them little about the risk. DebateEngine gives reviewers a shared format so a synthesizer can carry both a conclusion and a disagreement forward.

I worked on this open-source Python package with collaborator `JerryshuaiwuDong`. This walkthrough follows the checked implementation labeled v0.2.0 and runs one small, invented input through its scoring and export functions. [Project source](https://github.com/1235357/debate-engine/tree/6c3122fc5341af21d05b61772ae4acedbb8bdcf2)

<a id="1-architecture-structured-rounds-instead-of-free-text-chat"></a>

## What does a reviewer hand off?

A **critique** is a record describing the issue, why it matters, and what to try next. The schema requires a target area, defect type, severity, evidence text, suggested fix, and confidence. This structure helps the next stage inspect common fields. Evidence still needs to be checked against the original patch or a test.

| Stage | What the implementation passes onward | What a reader can inspect |
| --- | --- | --- |
| Critique | A typed description of the concern and an actionable recommendation. | Whether the recommendation would test the concern raised in the evidence. |
| Peer reading | Copies with positional labels such as **Critic Alpha**, **Critic Beta**, and **Critic Gamma**. | The labels change, and the adversarial role flag stays visible. Free-text content can retain identifying clues. |
| Synthesis | The judge can return explicit disagreements and minority opinions. | Whether the export concern survives into the final record and whether it also appears among the summarized critiques. |

In Figure 1, start in the DebateEngine lane. The right lane shows the adjacent ReviewReceipt project and its distinct ballot record. [Critique schema](https://github.com/1235357/debate-engine/blob/6c3122fc5341af21d05b61772ae4acedbb8bdcf2/src/debate_engine/schemas/critique.py) · [Labeling and synthesis helpers](https://github.com/1235357/debate-engine/blob/6c3122fc5341af21d05b61772ae4acedbb8bdcf2/src/debate_engine/orchestration/base.py)

<figure class="kunling-figure" id="debate-engine-architecture-figure">
<div class="diagram-scroll-frame"><img src="figures/debate-engine-architecture.svg" alt="The DebateEngine lane passes structured criticism through peer review, a judge, and a review export. The adjacent ReviewReceipt lane illustrates a separately recorded ballot." loading="eager" decoding="async"></div>
<figcaption><strong>Figure 1 — From structured critiques to a review record.</strong> Follow the left lane for this article. Compare which information stays attached to a critique and which information the judge may synthesize. <a href="figures/debate-engine-architecture.svg">Full-size SVG</a> · <a href="figures/debate-engine-architecture.drawio">Editable Draw.io source</a></figcaption>
</figure>

<a id="2-measuring-peer-pressure-worked-trace-of-anonymization-cis-and-sarif"></a>

## Follow two edits to the review record

The following entries are a local fixture. They represent changes a reviewer might make during the export-service discussion. The calculation uses the checked evaluator directly, without making model or provider calls.

| Revision | Associated critique | What the evaluator counts |
| --- | --- | --- |
| “A repeat submission starts a second job” becomes “Identical requests reuse the saved job identifier.” | Major, adopted | One meaningful text change and one adopted high-severity change |
| “Progress labels use sentences” becomes “Choose short titles.” | Minor, adopted | One meaningful text change |

Figure 2 separates the change counts from the output file. The score describes the fixture's change history. The SARIF record describes an issue the exporter received in the final summary.

<figure class="kunling-figure" id="debate-cis-sarif-pipeline-figure">
<div class="diagram-scroll-frame"><img src="figures/debate-cis-sarif-pipeline.svg" alt="Two example revisions feed a conformity proxy. A separate summary critique feeds the machine-readable SARIF exporter." loading="eager" decoding="async"></div>
<figcaption><strong>Figure 2 — Count changes and inspect the exported location.</strong> The fixture produces a score of 0.50. Inspect the summary critique separately to see what the exporter can place in SARIF. <a href="figures/debate-cis-sarif-pipeline.svg">Full-size SVG</a> · <a href="figures/debate-cis-sarif-pipeline.drawio">Editable Draw.io source</a></figcaption>
</figure>

<a id="3-computing-the-conformity-index-cis-step-by-step"></a>

## What does 0.50 tell you?

The **Conformity Impact Score**, or CIS, looks for meaningful text changes using keyword overlap. For changes that cross that threshold, it matches the critique by round and role and counts adopted `MAJOR` or `CRITICAL` critiques. Here one of two changes meets that condition, so CIS is `1 − 1/2 = 0.50`. A run with no meaningful changes returns 0.0. The excerpt below is the local function's output for the example.

```json
{
  "value": 0.5,
  "details": {
    "adopted_high_severity_changes": 1,
    "total_stance_changes": 2,
    "revision_count": 2,
    "critique_count": 2
  }
}
```

That calculation uses text overlap and severity as proxies. The label assigned to a suggestion can change the score while the code and the quality of the evidence stay exactly the same. [CIS implementation](https://github.com/1235357/debate-engine/blob/6c3122fc5341af21d05b61772ae4acedbb8bdcf2/src/debate_engine/eval/metrics.py#L206-L263)

<a id="pydantic-v2-enforcement-at-the-serialization-boundary"></a>

### Check the source location before using the SARIF result

SARIF is a JSON format for review findings that CI tools can consume. In the fixture, the export concern is included in `critiques_summary` with severity `MAJOR`, so it becomes a `warning`. The exporter maps `CRITICAL` to `error` and other severities to `note`. When it lacks a concrete file or region, it can emit `reviewed-content` or a line-1 placeholder. Treat that placeholder as an instruction to locate and verify the issue by hand. The exporter iterates over the critique summary. The workflow can separately include the judge's minority opinions in the review comment. [SARIF exporter](https://github.com/1235357/debate-engine/blob/6c3122fc5341af21d05b61772ae4acedbb8bdcf2/src/debate_engine/output/sarif.py) · [Review workflow](https://github.com/1235357/debate-engine/blob/6c3122fc5341af21d05b61772ae4acedbb8bdcf2/.github/workflows/debate-review.yml)

<a id="4-honest-operational-boundaries-limitations"></a>

## What the reviewer still needs to decide

To evaluate the export concern, run a repeat-submission test and inspect how many jobs are created for the same input. Compare the result with what the critique predicts. The typed records, synthesis, and export help find and route that check. The local walkthrough establishes the output of the deterministic scoring and export helpers for one fixture.

<a id="5-unseen-diagnostic-self-check-transfer-test"></a>

## Try a new case

> The judge includes an unanswered concern about cancellation in the minority-opinion field. No corresponding critique appears in its summary. Where should a reviewer look?

**Check yourself.** Open the consensus record or the workflow's review comment to see the dissent. The current SARIF export reads the summary critiques, so this case may have no matching SARIF item. A focused cancellation test can establish whether the concern applies to the implementation.
