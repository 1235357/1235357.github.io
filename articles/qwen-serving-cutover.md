---
title: Single-GPU MoE Serving Cutovers and Constrained JSON Tool-Call Controllers
tags: [inference, kv-cache, moe-serving, tool-calling, validation]
category: technical-blog
status: engineering-tutorial
created: 2026-12-09
updated: 2026-12-21
---

<span id="qwen25-3b-tool-call-controllers-and-single-gpu-moe-serving-cutovers"></span>

# Why a small request waits behind a big prompt

Suppose you switch the model behind `local-default`. Your first request comes back at 55 tokens per second. Then a teammate submits a long document and your next question takes half a minute to show its first word. Did the switch work?

I’d start with the request ID. Find the routing entry for that ID, follow it to the worker that handled the request, and check which weights that worker had loaded at the time. The name you typed can stay the same through a server change.

Once you know which worker answered, look at when it started. A fast answer can spend most of its life waiting in a queue.

## Separate prompt queues from tool execution {#1-visual-walkthrough-tiered-serving-typed-control}

A model name can stay the same through an upgrade. In Figure 1, worker B loaded two versions of the model. Use the load number on the request to tell which one answered.

<figure class="kunling-figure" id="heterogeneous-control-plane-figure">
<div class="diagram-scroll-frame"><img src="figures/heterogeneous-inference-control-plane.svg" alt="Request r7 went to worker B after load 12. The log identifies the new weights. Load 11 on the same worker had the old weights." loading="eager" decoding="async"></div>
<figcaption><strong>Figure 1.</strong> Worker B loaded two versions of the model. Both used Q5. The record for request <code>r7</code> points to load 12, when the new weights were in memory.</figcaption>
</figure>

Every request pays three separate delays: waiting for an open execution slot, reading its own input prompt (prefill), and emitting output tokens (decode):

<div class="math-formula"><code>time on this server = queue wait + prefill time + decode time</code></div>

Imagine a server that runs one request at a time. A 160,000-token document takes the slot at second 0 and releases it at second 31.5. A short question arrives at second 1.5. It waits 30 seconds before the server even reads it. At 55 tokens per second, writing a 55-token reply would take about one more second. Doubling output speed would save roughly half a second.

These are example timings. To test the explanation, send the same short question first to an idle worker and then behind the document. Compare the wait before processing starts. Figure 2 shows where to look on the serving side (lane A).

<figure class="kunling-figure" id="qwen-kv-speculative-serving-figure">
<div class="diagram-scroll-frame"><img src="figures/qwen-kv-speculative-serving.svg" alt="Two independent examples. A question waits 30 seconds for a free slot. For three books at $12 each, a $5 cost per book leaves $21. Deducting it once gives $31." loading="eager" decoding="async"></div>
<figcaption><strong>Figure 2.</strong> The top example follows the wait for a model. The bottom example follows a separate classroom project where an agent called Python tools. The timings and book prices are illustrative.</figcaption>
</figure>

Would moving the short question help? The standby worker needs room for the request and may have to read the whole conversation again. Follow Figure 3 from the primary worker to the standby and compare that extra reading time with the queue wait you could avoid.

<figure class="kunling-figure" id="qwen-dual-node-failover-trace-figure">
<div class="diagram-scroll-frame"><img src="figures/qwen-dual-node-failover-trace.svg" alt="Dual-node 262K failover and KV prefix pinning architecture routing interactive turns to the primary master with an alternate route if the first choice cannot serve the request" loading="eager" decoding="async"></div>
<figcaption><strong>Figure 3 — Dual-node failover and prefix pinning.</strong> Interactive turns stay isolated from single-slot background prefills through an explicit standby route. <a href="figures/qwen-dual-node-failover-trace.svg">SVG →</a> · <a href="figures/qwen-dual-node-failover-trace.drawio">Draw.io →</a></figcaption>
</figure>

In Figure 4, Node B has an RTX A5000 and a separate service for images. If a request stays on Node A, look for the reason the router skipped B. A skipped worker and a worker that tried and failed call for different fixes.

<figure class="kunling-figure" id="strata-dual-node-hot-standby-figure">
<div class="diagram-scroll-frame"><img src="figures/strata-dual-node-hot-standby.svg" alt="Dual-node hot-standby local LLM serving architecture routing OpenAI-compatible agent requests across Node-A Primary and Node-B A5000 Strata Standby with a vision sidecar and alternate serving tiers" loading="eager" decoding="async"></div>
<figcaption><strong>Figure 4 — Hot-standby topology and vision sidecar.</strong> Each hop checks prompt fit and availability before dispatch and records every skipped or failed tier. <a href="figures/strata-dual-node-hot-standby.svg">SVG →</a> · <a href="figures/strata-dual-node-hot-standby.drawio">Draw.io →</a></figcaption>
</figure>

## Four cutover probes and a worked arithmetic trace {#2-boundary-contracts-worked-numeric-trace}

Swapping a checkpoint behind a shared alias looks successful to any script that only checks `HTTP 200` on a short prompt. Compare what a quick smoke ping tests against a cutover contract:

<div class="compare-pair">
<div class="compare-card is-negative">
<p class="compare-badge">15-TOKEN SMOKE CHECK</p>
<p class="compare-title">Idle ping on a shared alias</p>
<p>Measures empty-queue decode only. Hides stale checkpoints behind <code>HTTP 200</code> and misses head-of-line prefill stalls.</p>
</div>
<div class="compare-card is-positive">
<p class="compare-badge">CUTOVER CONTRACT</p>
<p class="compare-title">Weight digest + mixed-traffic probes</p>
<p>Matches loaded engine artifacts against release records, then measures capacity, queue contention, and decode separately.</p>
</div>
</div>

### Four-Layer Verification Checklist {#four-layer-verification-checklist}

| Layer | Probe | Pass Criterion | Failure Caught |
| :--- | :--- | :--- | :--- |
| **1. Weight Identity** | Compare `model` alias vs. `loaded_artifact` | Exact checkpoint + quant match | Stale weights behind `HTTP 200` |
| **2. Queue Contention** | `160k` prefill at `t=0s` + two `10`-tok probes at `1.5s` | Separate time to first token (TTFT) from decode `tok/s` | Short turn stalled by long prefill |
| **3. Handle Custody** | Pass arrays via `@ref_1`, `@ref_2` | Zero float copying by 3B model | Rounding or dropped rows |
| **4. Missing tool** | Ask for a median when the task provides no way to compute it | The agent explicitly declines | It substitutes a different statistic |

### One cost per item or per order? {#worked-trace-frozen-qwen25-3b-0-7-7-7}

Take a print shop that sells books for $12 each. Every copy costs $5 to print. One book leaves $7. Here are two ways an agent might try to work that out, using invented prices.

| When to subtract $5 | One book | Three books |
| --- | --- | --- |
| Once per order | 12 × 1 − 5 = $7 | 12 × 3 − 5 = $31 |
| Once per book | (12 − 5) × 1 = $7 | (12 − 5) × 3 = $21 |

Both formulas give $7 for one book. With three copies the first leaves out two printing costs. If the $5 pays for a single box per order, the first formula gives the right answer.

Python can keep each intermediate value under a short name and pass it to the next tool. In the original experiment, following these names shows that the filter selected the right rows. The first wrong decision came when the agent multiplied before it subtracted the per-item cost.

### Minimal Cutover & Controller Contract {#minimal-cutover-controller-contract}

Try this offline. The two rows below stand in for a router log and a worker’s load record. The fields are invented for the exercise. A real deployment needs a record tied to the correct worker and load event. The chat response’s `system_fingerprint` alone won’t tell you the checkpoint filename.

```python
route = {"request": "r7", "worker": "B", "load": 12}
loads = {("B", 11): ("old", "Q5"), ("B", 12): ("new", "Q5")}

def matches_release(row):
    key = row["worker"], row["load"]
    return loads.get(key) == ("new", "Q5")

print(matches_release(route))
print(matches_release(dict(route, load=11)))
print(matches_release(dict(route, worker="A")))
```

You get `True`, `False`, `False`. For load 11 we know the worker had old weights. For A we have no matching record. Keep those explanations separate when investigating a failed check.

Now try the classroom example on three prices. The model supplies a JSON instruction. Python keeps the values and returns a reference to the sum.

```python
import json

refs = {"@ref_1": [2, 3, 4]}

def step(raw):
    call = json.loads(raw)
    if call.get("action") == "refuse":
        return "refused"
    key = call.get("ref")
    if not isinstance(key, str) or key not in refs:
        return "retry"
    if call.get("action") == "final":
        return refs[key]
    if call.get("tool") != "sum" or not isinstance(refs[key], list):
        return "retry"
    handle = f"@ref_{len(refs) + 1}"
    refs[handle] = sum(refs[key])
    return handle

print(step('{"tool":"sum","ref":"@ref_1"}'))
print(step('{"action":"final","ref":"@ref_2"}'))
print(step('{"tool":"sum","ref":"@ref_9"}'))
```

The example returns @ref_2, 9 and retry. An unknown list or an unsupported tool such as median produces retry. The agent still has to decide to decline the request. Only an explicit refusal produces refused here.

## How we checked local cutovers and the 3B controller {#3-applied-in-my-project}

I worked on local routing and standby checks at Spartina Technology. On December 11, 2026, read-only engine metadata confirmed `Qwen3.8-Flash-Next` (`6` `UD-Q5_K_XL` shards, `1` execution slot, `262,144` context tokens)—an observed runtime configuration rather than a full-context throughput benchmark. The public [failover router](https://github.com/1235357/weflow-harness/blob/main/weflow/forge_bridge/llm_failover.py) enforces context fit and tier receipts, and you can model GPU and KV budgets directly in the [Systems Lab](browser-rag/systems-lab.html#sl-cell-strata).

In a separate project for Northwestern CS 461, I kept `Qwen2.5-3B-Instruct` fixed. Plain prompting solved none of the seven original tasks. With the Python tools and controller, the same model passed all seven, including one correct refusal. It passed seven of ten additional tasks. All three misses ran without a tool error. In one, the agent deducted a per-item cost only once per row. The scoring rule allowed 1% numerical error and counted correct refusals.

For the surrounding Strata chapters, start with [memory tiering in Chapter 1](blog-strata-01-moe-offload.html), [long-context KV budgets in Chapter 2](blog-strata-02-kv-mtp-262k.html), or [single-slot admission in Chapter 4](blog-strata-04-request-admission.html); both briefs live at [Heterogeneous Systems](projects/heterogeneous-systems.html) and [Qwen Tool-Call Controller](projects/qwen-tool-call-controller.html).

## What does a fast 15-token probe leave untested? {#4-quick-unseen-self-check}

You swap Model A to quantized Model B on a single-slot 24 GB host behind the shared alias `local-default`. One 15-token probe returns `HTTP 200` at `55 tok/s`. Which two failure modes are still untested?

<details>
<summary>Check yourself</summary>
<p>First, <code>HTTP 200</code> on a shared alias never proves Model B handled the call until you inspect the engine's loaded artifact and quantization string. Second, an idle 15-token probe measures empty-queue decode speed only and hides single-slot head-of-line queueing behind a 160k prefill.</p>
</details>
