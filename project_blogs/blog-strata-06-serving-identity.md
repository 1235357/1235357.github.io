---
title: "Which model service actually did the work?"
category: "Systems & Serving"
domain: "serving-identity-and-usage"
status: "published"
created: "2026-12-11"
updated: "2026-12-11"
source_type: "multi-chapter-tutorial"
metadata_version: "2"
tags:
  - Model serving
  - Failover
  - Token accounting
  - Source receipts
---

# Which model service actually did the work?

A background job condenses a public technical document on a local worker and asks a primary service to score the result. The primary is unavailable, so the router sends scoring to the local worker. The job finishes with the right total number of tokens, but the usage chart attributes the scoring tokens to the primary. Reading that chart, you would think there was spare local capacity when the local worker had actually done both steps.

## Follow the request from name to result

An alias in a model list tells clients which name they can request. A routing decision tells the application which service it intends to ask first. The public reference router returns an alias for the service that replied. When the serving response also reports token counts, keep those counts beside the responding alias. Checking the loaded artifact is a separate way to verify which checkpoint a running engine reports. For a particular request, correlate that engine evidence with the response when you need to identify the checkpoint as well as the serving tier. [Read how the public reference router returns the responding alias](https://github.com/1235357/weflow-harness/blob/6a967e38926d50c0fdbeb7c9e00087419d0f7f5c/weflow/forge_bridge/llm_failover.py#L87-L110)

The Forge document-review worker originally assigned tokens from its distillation step to a fixed local alias and scoring tokens to a fixed primary alias. On December 11, 2026, the code changed both paths to keep the completed routing response and store the returned serving alias with its prompt and completion counts. The tests used a stub router and a real temporary SQLite ledger. They held total usage constant while switching the scoring response from primary to local, then checked the per-service rows. That verifies attribution in the tested code. It provides no observation of a physical failover. [How the local serving case checks loaded weights](qwen-serving-cutover.html)

## Rework the ledger from two receipts

The sample receipts below are invented. Add prompt and completion tokens on each row, then group the rows by the serving field the response actually returned.

| Step | Intended tier | Tier returned on completion | Prompt + completion tokens | Fixed ledger entry | Receipt-based entry |
| --- | --- | --- | --- | --- | --- |
| Condense the document | Local worker | Local worker | 160 + 40 | Local 200 | Local 200 |
| Score the condensed document | Primary | Local worker via fallback | 60 + 10 | Primary 70 | Local 70 |
| Total | | | 270 | Local 200, Primary 70 | Local 270 |

The cycle still totals **270 tokens**. The service breakdown is what changes. The table includes completed responses carrying counts. A missing response receipt leaves usage unknown for that attempt, even if a router indicates where it sent the request. A current model-list or configuration read can confirm availability and the configured window at the time of the check. It cannot fill in a request’s missing usage or demonstrate that a full workload ran successfully. [See the separate capacity and contention checks](blog-strata-04-request-admission.html)

## Try a request with missing usage before opening the answer

A summary request first goes to a local service, then moves to a standby. Only the standby returns a completed response, reporting 90 prompt tokens and 12 completion tokens. A later health check shows the local service available. Where should the 102 known tokens appear, and what should the record say about the local attempt?

<details>
<summary>Check your reasoning</summary>
<p>Attribute 102 reported tokens to standby. Keep the local attempt in the trace, with usage unknown unless independent correlated evidence establishes it. A later health check establishes service availability at that observation time. It cannot recover the usage of an earlier request.</p>
</details>

[Follow selected evidence into a model request](blog-strata-05-context-to-generation.html)
