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

A document-review job condenses a file on a local graphics card, then tries to score it on a primary inference tier. The primary server times out, so the failover router quietly retries the scoring call on the local card. Total tokens (`270`) look exact on the summary screen, yet the ledger still bills the primary server—hiding why the local GPU just saturated.

Never credit token usage to the **planned** route. Bind every count to the **responding tier receipt**, and leave incomplete hops explicitly marked `usage: unknown`.

## Planned route vs. responding receipt {#1-visual-contrast-planned-vs-receipt-bound-accounting}

Logging intended tiers instead of confirmed responders distorts capacity planning every time failover fires:

<div class="compare-pair">
<div class="compare-card is-negative">
<p class="compare-badge">PLANNED-ROUTE LEDGER</p>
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

## Read a dated engine receipt {#2-read-a-dated-engine-receipt}

Keep host configuration snapshots separate from per-request usage receipts. Below is a screened December 11, 2026 engine readback showing why an alias in a catalog cannot replace the file the engine actually loaded:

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

A separate file-system check confirmed six shards (`158,286,406,650` bytes); earlier streams showed empty text at a `16`-token cap versus `512 ms` to first text at `128` tokens—uncorrelated observations without shared request IDs, and without shard checksums or full-window runs.

### Worked Fallback Ledger {#worked-fallback-ledger}

| Step | Planned Tier | Responding Tier | Tokens | Fixed Ledger | Receipt Ledger |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Condense | Local | Local | `160 + 40` | Local `200` | Local `200` |
| Score | Primary | Local (fallback) | `60 + 10` | Primary `70` | Local `70` |
| **Total** | — | — | **`270`** | Local `200`, Primary `70` | **Local `270`** |

You can check the accounting rule on any list of attempt records with five lines of Python:

```python
def credit_usage(attempts: list[dict]) -> dict[str, int]:
    totals = {}
    for hop in attempts:
        if hop["status"] == "ok" and hop["tokens"] is not None:
            totals[hop["responder"]] = totals.get(hop["responder"], 0) + hop["tokens"]
    return totals  # failed hops remain usage: unknown instead of billing planned tiers
```

## How to identify the model that replied {#3-applied-in-my-project}

In the joint serving integration at Spartina Technology, we updated the **Forge document-review worker** on December 11, 2026 to persist the responding alias and usage emitted by the [public failover router](https://github.com/1235357/weflow-harness/blob/6a967e38926d50c0fdbeb7c9e00087419d0f7f5c/weflow/forge_bridge/llm_failover.py#L87-L110) in SQLite. Our SQLite regression tests verify fallback attribution through a stub router rather than forcing physical node failover.

This closes the Strata serving arc—linking back to [cutover verification](qwen-serving-cutover.html), [single-slot admission](blog-strata-04-request-admission.html), [retrieval-to-model isolation](blog-strata-05-context-to-generation.html), and the [Systems Brief](projects/heterogeneous-systems.html).

## Which tier gets billed after a fallback succeeds? {#4-quick-unseen-self-check}

A call tries local, fails over to standby, and gets `90 + 12 = 102` tokens back from standby. A later health check finds local healthy. How should the ledger record both attempts?

<details>
<summary>Check yourself</summary>
<p>Credit <code>102</code> tokens to standby and retain the failed local hop as <code>usage: unknown</code> unless correlated telemetry proves otherwise. A later health check confirms current availability only and cannot backfill an earlier attempt.</p>
</details>
