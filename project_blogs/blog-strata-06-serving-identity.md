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

A job condenses a doc locally, then tries to score it on a primary tier. The primary fails, so the router falls back locally. Total tokens (`270`) look exact, yet the ledger still bills the primary — hiding local GPU saturation.

Never credit tokens to the **planned** route. Bind usage strictly to the **responding tier receipt**, and mark incomplete hops `usage: unknown`.

## 1. Visual Contrast: Planned vs. Receipt-Bound Accounting

<div class="compare-pair">
<div class="compare-card is-negative">
<p class="compare-badge">FIXED-INTENT LEDGER</p>
<p class="compare-title">Logs planned tier (Local 200, Primary 70)</p>
<p>Masks failover saturation on the local GPU and skews capacity metrics whenever fallback triggers.</p>
</div>
<div class="compare-card is-positive">
<p class="compare-badge">RECEIPT-BOUND LEDGER</p>
<p class="compare-title">Logs responding tier (Local 270)</p>
<p>Credits tokens only to the service that completed the call; failed hops stay explicitly <code>unknown</code>.</p>
</div>
</div>

<a id="read-a-dated-engine-receipt"></a>

## 2. Read a dated engine receipt

Keep host configuration snapshots separate from per-request usage receipts. Below is a screened December 11, 2026 engine readback:

```json
{
  "observed_at_utc": "2026-12-11T13:12:13Z",
  "engine_properties": {
    "build": "Strata 0.1.73",
    "reported_model_file": "Qwen3.8-Flash-Next-UD-Q5_K_XL-00001-of-00006.gguf",
    "execution_slots": 1,
    "configured_context_tokens": 262144
  },
  "model_catalog": {"legacy_alias": "qwen4-35b-a3b-ud-q4_k_m"}
}
```

A separate check confirmed six shards (`158,286,406,650` bytes); earlier streams showed empty text at a `16`-token cap vs. `512 ms` first text at `128` tokens — uncorrelated observations without shared request IDs.

### Worked Fallback Ledger

| Step | Planned Tier | Responding Tier | Tokens | Fixed Ledger | Receipt Ledger |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Condense | Local | Local | `160 + 40` | Local `200` | Local `200` |
| Score | Primary | Local (fallback) | `60 + 10` | Primary `70` | Local `70` |
| **Total** | — | — | **`270`** | Local `200`, Primary `70` | **Local `270`** |

## How to identify the model that replied {#3-applied-in-my-project}

We updated the **Forge document-review worker** (Dec 11, 2026) to store the responding alias and usage from the [public failover router](https://github.com/1235357/weflow-harness/blob/6a967e38926d50c0fdbeb7c9e00087419d0f7f5c/weflow/forge_bridge/llm_failover.py#L87-L110) in SQLite. See [Ch. 03 · Cutover](qwen-serving-cutover.html), [Ch. 04 · Admission](blog-strata-04-request-admission.html), [Ch. 05 · Evidence](blog-strata-05-context-to-generation.html), and [Systems Brief](projects/heterogeneous-systems.html).

*Scope & attribution:* Joint serving work at Spartina Technology; SQLite tests verify fallback attribution via a stub router (not physical failover), and Dec 11 metadata/file sizes omit shard checksums and full-window runs.

## Check yourself {#4-quick-unseen-self-check}

A call tries local, fails over to standby, and gets `90 + 12 = 102` tokens back from standby. A later health check finds local healthy. How should the ledger record both attempts?

<details>
<summary>Check yourself</summary>
<p>Credit <code>102</code> tokens to standby and retain the failed local hop as <code>usage: unknown</code> unless correlated telemetry proves otherwise. A later health check confirms current availability only and cannot backfill an earlier attempt.</p>
</details>
