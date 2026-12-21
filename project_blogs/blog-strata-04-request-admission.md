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

Your monitoring script queries the model list endpoint `/v1/models` and gets an `HTTP 200` reply in **35 milliseconds**. Ten seconds later, every short chat request sent to the exact same host times out. How can a service report healthy while dropping interactive traffic?

Listing loaded models reads control-plane metadata without touching the generation queue. Chat completions must acquire the engine's **single execution slot**—and on a local host running a giant multi-hour prompt prefill, that slot is already locked.

## Control-plane health vs. data-plane admission {#1-visual-contrast-control-plane-vs-single-slot-queue}

A liveness ping only proves the HTTP server loop can answer; admission testing proves a prompt can actually enter generation before the caller's deadline expires:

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

## Queue math, November 8 logs, and a single-slot replay {#2-queue-math-incident-log-replay}

Measure admission, queue delay, and time to first token (TTFT) on one clock or a correlated server trace:

<div class="math-formula"><code>admission = max(arrival, slot_free);  queue_wait = admission − arrival;  TTFT = queue_wait + prefill</code></div>

Across screened internal operational logs from our serving host, three separate observations showed why capacity checks, liveness pings, and interactive admission must stay distinct:

| Check | Recorded Outcome | Scope Limit |
| :--- | :--- | :--- |
| **Nov 8 capacity** | `Qwen3.8-27B`, 1 slot, `262,144` ctx: `236,798` tokens in `11,252.6 s` (`2` tok `OK`) | Fit (`25,346` headroom); 2 tokens ≠ steady decode rate |
| **Nov 8 contention** | `/v1/models` `35 ms` HTTP 200; short chats timed out | Proves slot blocking; lacks matched queue timestamps |
| **Dec 11 readback** | `Qwen3.8-Flash-Next`, `6` `UD-Q5_K_XL` shards, `1` slot, `262,144` ctx | Later runtime config only, not a benchmark |

### Single-Slot Replay (`arrival=1`, `work=0.4s`, `deadline=2s`) {#single-slot-replay-arrival1-work04s-deadline2s}

You can reproduce the timeout transition without a GPU using this 9-line synthetic schedule:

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

Report timeouts as an explicit bucket instead of dropping them from average latency. For engine-side slot semantics and benchmark timing definitions, see the [llama.cpp server slot docs](https://github.com/ggml-org/llama.cpp/blob/master/tools/server/README.md) and [vLLM's benchmarking CLI guide](https://docs.vllm.ai/en/stable/benchmarking/cli/).

## What happens when the queue fills up {#3-applied-in-my-project}

The November 8 incident shaped the admission probes and standby routing Yingda Yu and I built for **Heterogeneous Strata Serving** at Spartina Technology. The Nov 8 and Dec 11 rows above come from screened internal operational logs, while the JavaScript replay uses synthetic timings so anyone can trace the deadline math locally. For the cutover checklist and failover topology, see [Chapter 3](qwen-serving-cutover.html) and the [Systems Brief](projects/heterogeneous-systems.html), or test VRAM and slot budgets in the [Systems Lab](browser-rag/systems-lab.html#sl-cell-strata).

## Does a failover retry fit inside the original deadline? {#4-quick-unseen-self-check}

A request has a `2.0 s` deadline. A router waits `0.9 s` on the primary, then fails over to a standby taking `1.4 s`. Does it meet the window, and what must the receipt record?

<details>
<summary>Check yourself</summary>
<p>No: elapsed time is <code>0.9 + 1.4 = 2.3 s &gt; 2.0 s</code>. Propagate the original deadline across failover and record the standby's actual loaded checkpoint and quantization, not the shared alias.</p>
</details>
