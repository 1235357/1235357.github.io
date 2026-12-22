---
title: "Why a reviewer can flag a bug that GitHub never shows"
category: "Evaluation & Systems"
domain: "multi-agent-evaluation"
status: "published"
created: "2026-10-20"
updated: "2026-12-21"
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

# Why a reviewer can flag a bug that GitHub never shows

Imagine you click **Export** twice because the first click seems to do nothing. Both requests check the queue before either has saved a job. Each sees an empty queue. You get two exports.

Now imagine three AI reviewers reading that code. Two approve it. The third spots the race. You open GitHub code scanning and see no warning. Where did the objection go?

I traced that question through DebateEngine with a small example. The answer depends on which list holds the objection. You can move the same sentence between two parts of a review and watch the alert appear.

<a id="1-architecture-structured-rounds-instead-of-free-text-chat"></a>

## Follow the third reviewer’s objection

A useful review gives the next engineer something to try. “Check concurrency” leaves me guessing. “Pause both requests after the queue lookup, then release them together” tells me how to expose the bug.

The [critique schema](https://github.com/1235357/debate-engine/blob/6c3122fc5341af21d05b61772ae4acedbb8bdcf2/src/debate_engine/schemas/critique.py) asks reviewers to identify the affected code, classify the defect, rate its severity, give evidence, suggest a fix and state their confidence. Here’s how I’d follow that comment through a review.

| Stage | Passed artifact | What a human inspects |
|---|---|---|
| Critique | Typed defect, severity, evidence, fix, confidence | Whether the fix tests the cited risk |
| Peer reading | Copies labeled **Critic Alpha**, **Beta**, **Gamma** (adversarial flag visible) | Anonymized labels; prose can still hint style |
| Synthesis | Conclusion plus explicit disagreements and minority opinions | Whether duplicate-export dissent survives |

In Figure 1, follow the left side to the point where the judge combines the reviews. The [human ballot on the right](blog-reviewreceipt-blind.html) belongs to a separate project.

<figure class="kunling-figure" id="debate-engine-architecture-figure">
<div class="diagram-scroll-frame"><img src="figures/debate-engine-architecture.svg" alt="Left lane: DebateEngine structured critique, peer reading, synthesis, and export. Right lane: separate ReviewReceipt ballot." loading="eager" decoding="async"></div>
<figcaption><strong>Figure 1 — Typed critiques to review export.</strong> Trace the left DebateEngine lane from structured critique to synthesis; the right lane contrasts the separate ReviewReceipt ballot flow. <a href="figures/debate-engine-architecture.svg">SVG →</a> · <a href="figures/debate-engine-architecture.drawio">Draw.io →</a></figcaption>
</figure>

<a id="2-measuring-peer-pressure-worked-trace-of-anonymization-cis-and-sarif"></a>

## What changed when the reviewers revised their answers?

Suppose one reviewer changes the proposed job handling and another shortens a label. Both accept feedback. Only the first change addresses a major issue.

DebateEngine calls its measure of these revisions the Conformity Impact Score (CIS). Try predicting what will happen if I downgrade the first issue to minor and leave every word of the revisions alone.

| Local fixture revision | Critique | CIS count |
|---|---|---|
| “Repeat submission starts second job” → “Identical requests reuse saved job ID” | `MAJOR`, adopted | 1 meaningful; 1 high-severity adopted |
| “Progress labels use sentences” → “Choose short titles” | `MINOR`, adopted | 1 meaningful |

Figure 2 follows two different inputs. The score uses the revisions above. GitHub reads a file in Static Analysis Results Interchange Format (SARIF), which the exporter builds from the list of summarized critiques.

<figure class="kunling-figure" id="debate-cis-sarif-pipeline-figure">
<div class="diagram-scroll-frame"><img src="figures/debate-cis-sarif-pipeline.svg" alt="Top: two revisions produce CIS 0.50. Bottom: summary critique feeds SARIF exporter." loading="eager" decoding="async"></div>
<figcaption><strong>Figure 2 — Conformity scoring versus SARIF export.</strong> Top: revision history yields <code>CIS = 0.50</code>. Bottom: summary critiques map into CI SARIF alerts. <a href="figures/debate-cis-sarif-pipeline.svg">SVG →</a> · <a href="figures/debate-cis-sarif-pipeline.drawio">Draw.io →</a></figcaption>
</figure>

<a id="3-computing-the-conformity-index-cis-step-by-step"></a>

<div class="math-formula"><code>CIS = 1 - (adopted_high_severity_changes / total_stance_changes) = 1 - 1/2 = 0.50</code></div>

The [scoring code](https://github.com/1235357/debate-engine/blob/6c3122fc5341af21d05b61772ae4acedbb8bdcf2/src/debate_engine/eval/metrics.py#L206-L263) uses keyword overlap to decide whether the wording changed enough to count. It pairs feedback with revisions by round and role. Both edits count here, and only one matches an adopted major or critical critique.

## Run the two checks

Use a Python environment with [DebateEngine v0.2.0](https://github.com/1235357/debate-engine/tree/6c3122fc5341af21d05b61772ae4acedbb8bdcf2) installed. I used two invented revisions and a lightweight stand-in for the judge’s record so you can run the real scoring and export functions without calling a model.

```python
from types import SimpleNamespace as Record
from debate_engine.eval.metrics import compute_cis
from debate_engine.output.sarif import consensus_to_sarif

changes = [
    dict(role="jobs", old_claim="Repeat submission starts second job",
         new_claim="Identical requests reuse saved job ID", adopted=True),
    dict(role="ui", old_claim="Progress labels use sentences",
         new_claim="Choose short titles", adopted=True),
]
reviews = [dict(target_role="jobs", severity="MAJOR"),
           dict(target_role="ui", severity="MINOR")]
print(compute_cis(changes, reviews).value)
reviews[0]["severity"] = "MINOR"
print(compute_cis(changes, reviews).value)

risk = "Two requests can both see an empty queue."
review = Record(minority_opinions=[risk], critiques_summary=[])
def alerts():
    results = consensus_to_sarif(review)["runs"][0]["results"]
    return [item["level"] for item in results]

print(alerts())
review.critiques_summary.append(Record(
    severity="MAJOR", defect_type="Concurrency", target_area="Export",
    evidence=risk, suggested_fix="Claim the job ID atomically."))
print(alerts())
```

I got these four lines.

```text
0.5
1.0
[]
['warning']
```

The first two lines show why I wouldn’t use this score alone to say a reviewer gave in to peer pressure. I changed one severity label. The score doubled even though both revisions stayed exactly the same.

<a id="pydantic-v2-enforcement-at-the-serialization-boundary"></a>

The empty list on line three is the missing alert. The judge still has the objection in `minority_opinions`. The [exporter](https://github.com/1235357/debate-engine/blob/6c3122fc5341af21d05b61772ae4acedbb8bdcf2/src/debate_engine/output/sarif.py#L16-L38) loops over `critiques_summary`, which is empty. Adding the objection there as a major finding produces the warning on line four.

<a id="4-honest-operational-boundaries-limitations"></a>

## Would I merge the export change? {#applied-in-debateengine-v020}

I co-authored [DebateEngine v0.2.0](https://github.com/1235357/debate-engine/tree/6c3122fc5341af21d05b61772ae4acedbb8bdcf2) with `JerryshuaiwuDong` as an open-source Pydantic v2 Python package wired to a [GitHub Actions SARIF workflow](https://github.com/1235357/debate-engine/blob/6c3122fc5341af21d05b61772ae4acedbb8bdcf2/.github/workflows/debate-review.yml). For this example, I’d ask for one more check before merging. Send two requests with the same job key, hold both at the lookup, then let them proceed. Check that both callers get the same ID **and** that the queue contains exactly one job. A warning tells me where to look. That test would tell me whether the fix worked.

Next, [Chapter 2](blog-debate-engine-02-quorum-and-partial-review.html) examines what happens when one critic times out mid-review.

<a id="5-unseen-diagnostic-self-check-transfer-test"></a>

## Where do you find a judge objection missing from SARIF? {#quick-self-check}

The judge logs an unanswered cancellation concern inside `minority_opinions`, with no matching entry in `critiques_summary`. Where must a reviewer look, and what actually settles the risk?

<details>
<summary>Check yourself</summary>
<p>Check the consensus record or workflow review comment, since SARIF exports <code>critiques_summary</code> and can omit judge-only dissent. Then run a focused cancellation test against the service code.</p>
</details>
