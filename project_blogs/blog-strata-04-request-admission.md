---
title: "Local inference: When a healthy service cannot take a chat request"
category: "Systems & Serving"
domain: "single-slot-request-admission"
status: "published"
created: "2026-12-11"
updated: "2026-12-11"
source_type: "engineering-retrospective"
metadata_version: "2"
tags:
  - Strata
  - Request admission
  - Long context
  - Time to first token
---

# Local inference: When a healthy service cannot take a chat request

`/v1/models` answered `HTTP 200` in **35 ms**, yet every short chat request timed out on the exact same host. Why did a "healthy" service drop interactive traffic?

Model listing reads control-plane metadata without touching the generation queue, while chat completions must acquire the engine's **single execution slot** — locked inside a multi-hour prefill.

## 1. Visual Contrast: Control Plane vs. Single-Slot Queue

<div class="compare-pair">
<div class="compare-card is-negative">
<p class="compare-badge">CONTROL-PLANE HEALTH</p>
<p class="compare-title">GET /v1/models → 200 (35 ms)</p>
<p>Skips the generation slot. Proves the HTTP daemon is alive, not that a prompt can enter before timeout.</p>
</div>
<div class="compare-card is-positive">
<p class="compare-badge">DATA-PLANE ADMISSION</p>
<p class="compare-title">Short chat during live prefill</p>
<p>Separates queue wait, prefill, and timeout as first-class outcomes under real contention.</p>
</div>
</div>

## 2. Queue Math, Incident Log & Replay

Measure every stage on one clock (or correlated server trace):

<div class="math-formula"><code>admission = max(arrival, slot_free);  queue_wait = admission − arrival;  TTFT = queue_wait + prefill</code></div>

| Check | Recorded Outcome | Scope Limit |
| :--- | :--- | :--- |
| **Nov 8 capacity** | `Qwen3.8-27B`, 1 slot, `262,144` ctx: `236,798` tokens in `11,252.6 s` (`2` tok `OK`) | Fit (`25,346` headroom); 2 tokens ≠ steady decode rate |
| **Nov 8 contention** | `/v1/models` `35 ms` HTTP 200; short chats timed out | Proves slot blocking; lacks matched queue timestamps |
| **Dec 11 readback** | `Qwen3.8-Flash-Next`, `6` `UD-Q5_K_XL` shards, `1` slot, `262,144` ctx | Later runtime config only, not a benchmark |

### Single-Slot Replay (`arrival=1`, `work=0.4s`, `deadline=2s`)

```js
function firstToken({ arrival, slotFree, work, deadline }) {
  const admit = Math.max(arrival, slotFree), cutoff = arrival + deadline;
  if (admit > cutoff) return { outcome: 'timeout_awaiting_slot' };
  const queue = admit - arrival;
  if (admit + work > cutoff) return { outcome: 'timeout_after_admit', queue };
  return { outcome: 'first_token', queue, ttft: queue + work };
}
// Idle (slotFree=1) → first_token (queue=0, ttft=0.4)
// Busy (slotFree=8) → timeout_awaiting_slot (cutoff t=3, 5s before slot frees)
```

Treat timeouts as an explicit bucket, never averaged out. Refs: [llama.cpp slots](https://github.com/ggml-org/llama.cpp/blob/master/tools/server/README.md) · [vLLM timing](https://docs.vllm.ai/en/stable/benchmarking/cli/).

## What happens when the queue fills up {#3-applied-in-my-project}

This incident shaped admission probes and standby routing in **Heterogeneous Strata Serving** ([Ch. 03 · Cutover](qwen-serving-cutover.html) · [Systems Brief](projects/heterogeneous-systems.html) · [Systems Lab](browser-rag/systems-lab.html#sl-cell-strata)).

*Scope & attribution:* Joint serving work with Yingda Yu at Spartina Technology; Nov 8 and Dec 11 rows are screened internal operational logs, while the JS schedule uses synthetic timings.

## Check yourself {#4-quick-unseen-self-check}

A request has a `2.0 s` deadline. A router waits `0.9 s` on the primary, then fails over to a standby taking `1.4 s`. Does it meet the window, and what must the receipt record?

<details>
<summary>Check yourself</summary>
<p>No: elapsed time is <code>0.9 + 1.4 = 2.3 s &gt; 2.0 s</code>. Propagate the original deadline across failover and record the standby's actual loaded checkpoint and quantization, not the shared alias.</p>
</details>
