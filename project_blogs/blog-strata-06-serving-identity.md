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

## Read a dated engine receipt

On December 11, 2026, the application host requested health, engine properties, and the model catalog from the local inference host. The following excerpt transcribes selected response fields under shorter labels. It contains the values needed to check the serving claim without access to either host.

```json
{
  "observed_at_utc": "2026-12-11T13:12:13Z",
  "health": {"http_status": 200, "status": "ok"},
  "engine_properties": {
    "http_status": 200,
    "build": "Strata 0.1.73",
    "reported_model_file": "Qwen3.8-Flash-Next-UD-Q5_K_XL-00001-of-00006.gguf",
    "execution_slots": 1,
    "configured_context_tokens": 262144
  },
  "model_catalog": {
    "http_status": 200,
    "legacy_alias": "qwen4-35b-a3b-ud-q4_k_m"
  }
}
```

The application host reached the inference service. Use `reported_model_file` to identify the checkpoint the engine reported, and use `legacy_alias` to check which old name the catalog continued to offer. At 13:14:38 UTC, a separate file-metadata check found six nonempty GGUF shards totaling 158,286,406,650 bytes. That observation establishes file presence and size. The receipt does not contain checksums or a request that filled the configured window.

An earlier check on December 11 recorded two short streams through the same host-to-host path using the Flash Next alias. With a 16-token output cap, one request returned HTTP 200 and the stream end marker without any visible answer text. With a 128-token cap, the other produced its first visible text at about 512 ms and finished with `stop` and the stream end marker. These are two separate requests. The saved summary does not tie either request to the later engine-properties response by request ID. To measure serving performance, record time to first visible text, completion status, input and output size, and queue wait for the same request across a defined workload. [Compare with the earlier single-slot contention experiment](blog-strata-04-request-admission.html)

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

[Follow selected evidence into a model request](blog-strata-05-context-to-generation.html) · [Read the systems case study](projects/heterogeneous-systems.html)
