---
title: "Local inference: When a healthy service cannot take a chat request"
category: "Systems & Serving"
domain: "single-slot-request-admission"
status: "published"
created: "2026-12-11"
updated: "2026-12-21"
source_type: "engineering-retrospective"
metadata_version: "2"
tags:
  - Strata
  - Request admission
  - Long context
  - Time to first token
---

# Local inference: When a healthy service cannot take a chat request

On November 8, our model server returned its list of models in 35 milliseconds. Short chat requests to the same server timed out. If you had been watching only the first check, you’d have seen a healthy service.

The server had one execution slot. While one request used it, another could still ask for the list of models. That made a long wait for the slot a plausible explanation. We were missing the timestamp that would settle it. When did the worker actually start each short request?

## Control-plane health vs. data-plane admission {#1-visual-contrast-control-plane-vs-single-slot-queue}

Try sending these two requests while a long document is being processed. For the chat request, stop the clock when the first token arrives. If the caller gives up first, record that too.

<div class="compare-pair">
<div class="compare-card is-negative">
<p class="compare-badge">CONTROL-PLANE HEALTH</p>
<p class="compare-title">GET /v1/models → 200 (35 ms)</p>
<p>The server can list its models while the worker is busy.</p>
</div>
<div class="compare-card is-positive">
<p class="compare-badge">DATA-PLANE ADMISSION</p>
<p class="compare-title">Short chat during live prefill</p>
<p>Record when the request arrives, when the worker takes it and when the first token reaches the caller.</p>
</div>
</div>

## Queue math, November 8 logs, and a single-slot replay {#2-queue-math-incident-log-replay}

Imagine a caller willing to wait two seconds. If the worker takes the request after 1.8 seconds, it has just 0.2 seconds left to read the input and produce the first token. A request can get a slot and still miss its deadline.

<div class="math-formula"><code>time to first token = wait for a slot + time from admission to the first token</code></div>

Here’s what we could reconstruct from the server logs. The December configuration is included because the same context limit appeared on a different model.

| Observation | What we recorded | What I’d check next |
| --- | --- | --- |
| Nov 8, long input | Qwen3.8-27B processed 236,798 tokens in 11,252.6 seconds and returned two tokens, `OK`. | The input fit the 262,144-token limit. Use a longer reply to measure sustained output speed. |
| Nov 8, short requests | The model list returned HTTP 200 in 35 ms. Short chats timed out. | Join each arrival to its worker start time to distinguish waiting from slow processing. |
| Dec 11, configuration | Qwen3.8-Flash-Next reported six UD-Q5_K_XL shards, one slot and a 262,144-token context. | Repeat the mixed workload on this configuration before comparing the two models. |

### Single-Slot Replay (`arrival=1`, `work=0.4s`, `deadline=2s`) {#single-slot-replay-arrival1-work04s-deadline2s}

In this simulation, the request arrives at second 1 and expires at second 3. The worker needs 0.4 seconds to produce the first token. Predict the last time the slot can open and still meet the deadline. Then run this in Node.js.

```js
function firstToken({ arrival, slotFree, work, deadline }) {
  const admit = Math.max(arrival, slotFree), cutoff = arrival + deadline;
  if (admit > cutoff) return { outcome: 'timeout_awaiting_slot' };
  const queue = admit - arrival;
  if (admit + work > cutoff) return { outcome: 'timeout_after_admit', queue };
  return { outcome: 'first_token', queue, ttft: queue + work };
}
for (const slotFree of [1, 2.6, 2.8, 8]) {
  console.log(slotFree, firstToken({ arrival: 1, slotFree, work: 0.4, deadline: 2 }));
}
```

| Slot opens at | What the caller sees |
| --- | --- |
| 1 s | The first token arrives after 0.4 s. |
| 2.6 s | The first token arrives exactly at the deadline. This simulation counts it as on time. |
| 2.8 s | The worker starts, but the caller gives up before the first token. |
| 8 s | The caller gives up five seconds before the slot opens. |

If we average only the two successes, we report 1.2 seconds. That sounds comfortably inside the deadline. Half the callers got no answer at all. Report both the success count and the latency of successful requests.

Compare the [llama.cpp server slots](https://github.com/ggml-org/llama.cpp/blob/master/tools/server/README.md) with the [vLLM benchmark metrics](https://docs.vllm.ai/en/stable/benchmarking/cli/) when choosing what to log.

## What happens when the queue fills up {#3-applied-in-my-project}

At Spartina Technology, Yingda Yu and I worked on admission checks and standby routing for Strata. The November incident explains why I’d include a short chat in a service check. It also raises a harder question. If the primary worker is busy, how long can we spend trying another one?

[Chapter 3](qwen-serving-cutover.html) traces the request to the worker that answered. The [systems brief](projects/heterogeneous-systems.html) shows where the standby sits. [Chapter 5](blog-strata-05-context-to-generation.html) follows the request into generation.

## Does a failover retry fit inside the original deadline? {#4-quick-unseen-self-check}

A request has a `2.0 s` deadline. A router waits `0.9 s` on the primary, then fails over to a standby taking `1.4 s`. Does it meet the window, and what must the receipt record?

<details>
<summary>Check yourself</summary>
<p>The caller has only 1.1 seconds left when the standby takes over. Total time is <code>0.9 + 1.4 = 2.3 s &gt; 2.0 s</code>. Propagate the original deadline across failover and record the standby's actual loaded checkpoint and quantization, not the shared alias.</p>
</details>
