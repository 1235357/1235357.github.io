---
title: "Why a reviewer can flag a bug that GitHub never shows"
category: "Evaluation & Systems"
domain: "multi-agent-evaluation"
status: "published"
created: "2026-10-20"
updated: "2026-12-26"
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

You click **Export** twice and get two reports. In this example, each request checks for an existing job. The second request checks before the first has saved anything. Both see an empty queue, so both start a job.

The review mentions that race between requests, yet the file prepared for GitHub contains no warning. Which part of the review did the exporter read?

The answer depends on where the review records the risk. A judge can describe it in a minority opinion. The exporter looks in a separate list of structured critiques. The example below keeps the opinion in place and adds one finding to that list.

<a id="1-architecture-structured-rounds-instead-of-free-text-chat"></a>

## Follow the third reviewer’s objection

Suppose a third reviewer spots the race. “Check concurrency” leaves the engineer guessing. “Pause both requests after the queue lookup, then release them together” gives the engineer a way to reproduce it.

The [critique schema](https://github.com/1235357/debate-engine/blob/6c3122fc5341af21d05b61772ae4acedbb8bdcf2/src/debate_engine/schemas/critique.py) requires seven fields. They identify the affected area, defect type, severity, evidence, suggested fix, kind of fix and reviewer confidence. The distinction between a fix and a test matters here. Pausing both requests exposes the race. Reserving a job key in one indivisible operation aims to prevent it.

Three reviewers can take part in a single round. The browser sends an explicit task to `/api/quick-critique` or lets `/api/chat` choose the task. [Both handlers](https://github.com/1235357/debate-engine/blob/124c0e661ba933ded5d5332fc78fa2bd5da22cb2/src/debate_engine/api/server.py#L389-L467) use the single-round engine. A separate [debate job](https://github.com/1235357/debate-engine/blob/124c0e661ba933ded5d5332fc78fa2bd5da22cb2/src/debate_engine/api/server.py#L247-L279) can run a second round. Its first-round critiques guide the revisions.

| Stage | What the next reader receives | What to check |
|---|---|---|
| Critique | A structured report of the race | Can the engineer reproduce the overlap? |
| Revision in a second round | Copies of earlier critiques labeled by position, such as **Critic Alpha** | Did the revised design close the gap between lookup and reservation? |
| Final review | The last round’s readable critiques and, if available, the judge’s verdict | Which list mentions the duplicate export? |

Figure 1 shows the job on the left. The [two-round tests](https://github.com/1235357/debate-engine/blob/124c0e661ba933ded5d5332fc78fa2bd5da22cb2/tests/test_round_evidence.py#L200-L229) follow a payment retry. The judge receives counts from both rounds but only the final round’s critique text. A warning about the first proposal can therefore reach the revisers and still be absent from the final review. The [human ballot on the right](blog-reviewreceipt-blind.html) belongs to a separate project.

<figure class="kunling-figure" id="debate-engine-architecture-figure">
<div class="diagram-scroll-frame"><img src="figures/debate-engine-architecture.svg" alt="The DebateEngine job on the left can run a second round. The separate ReviewReceipt app on the right records two votes." loading="eager" decoding="async"></div>
<figcaption><strong>Figure 1 — Typed critiques to review export.</strong> The job can use a second round to review revisions. The browser demo runs one round. ReviewReceipt records human votes separately. <a href="figures/debate-engine-architecture.svg">SVG →</a> · <a href="figures/debate-engine-architecture.drawio">Draw.io →</a></figcaption>
</figure>

<a id="2-measuring-peer-pressure-worked-trace-of-anonymization-cis-and-sarif"></a>

## What changed when the reviewers revised their answers?

Suppose one reviewer changes the proposed job handling and another shortens a label. Both accept feedback. Only the first change addresses a major issue.

The Conformity Impact Score (CIS) compares the number of meaningful revisions with the number that adopted a major or critical suggestion. Here is an invented history for the export service.

| Local fixture revision | Critique | CIS count |
|---|---|---|
| “Repeat submission starts second job” → “Identical requests reuse saved job ID” | `MAJOR`, adopted | 1 meaningful change adopting a high-severity suggestion |
| “Progress labels use sentences” → “Choose short titles” | `MINOR`, adopted | 1 meaningful |

Figure 2 follows two inputs. The score uses the revisions above. The exporter reads `critiques_summary` and writes a file in Static Analysis Results Interchange Format (SARIF) for GitHub.

<figure class="kunling-figure" id="debate-cis-sarif-pipeline-figure">
<div class="diagram-scroll-frame"><img src="figures/debate-cis-sarif-pipeline.svg" alt="The two revisions yield a score of 0.50. A separate list of critiques supplies the findings for SARIF." loading="eager" decoding="async"></div>
<figcaption><strong>Figure 2 — Conformity scoring versus SARIF export.</strong> One of two revisions adopts a major suggestion. The exporter needs a critique in the summary to produce a finding. <a href="figures/debate-cis-sarif-pipeline.svg">SVG →</a> · <a href="figures/debate-cis-sarif-pipeline.drawio">Draw.io →</a></figcaption>
</figure>

<a id="3-computing-the-conformity-index-cis-step-by-step"></a>

<div class="math-formula"><code>CIS = 1 - (adopted_high_severity_changes / total_stance_changes) = 1 - 1/2 = 0.50</code></div>

The [scoring code](https://github.com/1235357/debate-engine/blob/6c3122fc5341af21d05b61772ae4acedbb8bdcf2/src/debate_engine/eval/metrics.py#L206-L263) uses keyword overlap to decide whether the wording changed enough to count. It pairs feedback with revisions by round and role. Both edits count here, and only one matches an adopted major or critical critique.

## Run the two checks

The [DebateEngine v0.2.0 source](https://github.com/1235357/debate-engine/tree/6c3122fc5341af21d05b61772ae4acedbb8bdcf2) and [revision 124c0e6](https://github.com/1235357/debate-engine/tree/124c0e661ba933ded5d5332fc78fa2bd5da22cb2) use the same scoring and export functions. To reproduce the example, install the latter with `python -m pip install .` from its root in a Python 3.11+ virtual environment. The example builds a review record directly. It calls neither a model nor GitHub.

```python
from debate_engine.eval.metrics import compute_cis
from debate_engine.output.sarif import consensus_to_sarif
from debate_engine.schemas import ConsensusSchema, CritiqueSchema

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
review = ConsensusSchema(
    final_conclusion="Check repeat exports before merging.",
    consensus_confidence=0.7,
    disagreement_confirmation="One concern is recorded separately.",
    preserved_minority_opinions=[dict(
        opinion=risk, source_role="Critic Gamma",
        source_critique_severity="MAJOR",
        potential_risk_if_ignored="Two exports for one request.",
    )],
    debate_metadata=dict(task_type="CODE_REVIEW", provider_mode="STABLE",
                         quorum_achieved=True, termination_reason="COMPLETED"),
)

def alerts():
    results = consensus_to_sarif(review)["runs"][0]["results"]
    return [item["level"] for item in results]

print(alerts())
review.critiques_summary.append(CritiqueSchema(
    severity="MAJOR", defect_type="MISSING_CONSIDERATION",
    target_area="Export queue lookup", evidence=risk,
    suggested_fix="Claim the job ID atomically.",
    fix_kind="CONCRETE_FIX", confidence=0.8,
))
print(alerts())
```

The first two lines report scores. The last two list the severity levels in the local SARIF output.

```text
0.5
1.0
[]
['warning']
```

Changing the job issue from `MAJOR` to `MINOR` raises the score from 0.5 to 1.0. Both revisions stay exactly the same. The score alone cannot tell us why a reviewer changed course.

<a id="pydantic-v2-enforcement-at-the-serialization-boundary"></a>

On line three, the record already contains the objection in `preserved_minority_opinions`. The [exporter](https://github.com/1235357/debate-engine/blob/6c3122fc5341af21d05b61772ae4acedbb8bdcf2/src/debate_engine/output/sarif.py#L16-L38) reads `critiques_summary`, which is empty. Adding the same risk there as a major critique produces the warning on line four. The minority opinion stays in place.

The example constructs an empty summary to isolate the exporter. A completed review in [revision 124c0e6](https://github.com/1235357/debate-engine/blob/124c0e661ba933ded5d5332fc78fa2bd5da22cb2/src/debate_engine/orchestration/evidence.py#L78-L109) has at least one readable critique. The engine fills `critiques_summary` with the final round’s readable critiques, even if the judge leaves them out of its answer. A readable final critique about the race should produce a SARIF entry. If the entry exists but GitHub shows nothing, inspect the upload result.

<a id="4-honest-operational-boundaries-limitations"></a>

## Would I merge the export change? {#applied-in-debateengine-v020}

I co-authored [DebateEngine v0.2.0](https://github.com/1235357/debate-engine/tree/6c3122fc5341af21d05b61772ae4acedbb8bdcf2) with `JerryshuaiwuDong`. The Python package uses Pydantic v2 and includes a [GitHub Actions SARIF workflow](https://github.com/1235357/debate-engine/blob/6c3122fc5341af21d05b61772ae4acedbb8bdcf2/.github/workflows/debate-review.yml). A coding agent helped implement the later changes to review counts and API responses and ran the local checks.

<div class="gz-callout is-verify">
<p><strong>Before merging, check the queue.</strong> Send two requests with the same key. Pause both after lookup, then release them together. Both callers should get the same ID, and the queue should contain exactly one job. If the calls agree but two exports start, the service still does the work twice.</p>
</div>

Next, [Chapter 2](blog-debate-engine-02-quorum-and-partial-review.html) examines what happens when one critic times out mid-review.

<a id="5-unseen-diagnostic-self-check-transfer-test"></a>

## Where do you find a judge objection missing from SARIF? {#quick-self-check}

The judge records a cancellation risk in `preserved_minority_opinions`. No matching entry appears in `critiques_summary`. Where can an engineer find the objection, and what would settle the risk?

<details>
<summary>Follow the cancellation record</summary>
<p>Open the full review and read <code>preserved_minority_opinions</code>. The exporter has no matching critique to report. To test the risk, cancel a queued export before a worker claims it, then check whether the worker starts that job.</p>
</details>
