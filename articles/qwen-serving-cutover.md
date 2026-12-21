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

Figure 1 shows two kinds of work that can start with the same chat interface. Follow the document request to the large model first. Later we’ll follow a separate classroom example where a small model asks Python to calculate a number.

<figure class="kunling-figure" id="heterogeneous-control-plane-figure">
<div class="diagram-scroll-frame"><img src="figures/heterogeneous-inference-control-plane.svg" alt="Heterogeneous inference control plane routing OpenAI-compatible requests across Tier 2 125B-A6B MoE on 24 GB GPU plus 250 GiB DDR5, Tier 3 local continuity and constrained JSON controller, and on-demand media pools gated by 0-token checks" loading="eager" decoding="async"></div>
<figcaption><strong>Figure 1 — Control plane routing.</strong> Unified <code>/v1/chat/completions</code> dispatch across hot-VRAM + DDR5 MoE serving, a local tool controller, and 0-token merge gates. <a href="figures/heterogeneous-inference-control-plane.svg">SVG →</a> · <a href="figures/heterogeneous-inference-control-plane.drawio">Draw.io →</a></figcaption>
</figure>

Every request pays three separate delays: waiting for an open execution slot, reading its own input prompt (prefill), and emitting output tokens (decode):

<div class="math-formula"><code>end-to-end latency = queue wait + prefill time + decode time</code></div>

Imagine a server that runs one request at a time. A 160,000-token document takes the slot at second 0 and releases it at second 31.5. A short question arrives at second 1.5. It waits 30 seconds before the server even reads it. At 55 tokens per second, writing a 55-token reply would take about one more second. Doubling output speed would save roughly half a second.

These are example timings. To test the explanation, send the same short question first to an idle worker and then behind the document. Compare the wait before processing starts. Figure 2 shows where to look on the serving side (lane A).

<figure class="kunling-figure" id="qwen-kv-speculative-serving-figure">
<div class="diagram-scroll-frame"><img src="figures/qwen-kv-speculative-serving.svg" alt="Execution trace showing single-slot 160k prefill contention versus tiered VRAM+DDR5 INT8 KV serving in Lane A, and the frozen Qwen2.5-3B constrained JSON tool-call controller with typed reference store in Lane B" loading="eager" decoding="async"></div>
<figcaption><strong>Figure 2 — Serving contention and typed tool control.</strong> Lane A checks prefill blocking and loaded model weights; Lane B validates JSON tool proposals against host-owned array handles. <a href="figures/qwen-kv-speculative-serving.svg">SVG →</a> · <a href="figures/qwen-kv-speculative-serving.drawio">Draw.io →</a></figcaption>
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
| **4. Explicit Refusal** | Ask for median with no median tool | Deterministic `{"action":"refuse"}` | Fabricated numeric output |

### Worked Trace: Frozen `Qwen2.5-3B` (`0 / 7` → `7 / 7`) {#worked-trace-frozen-qwen25-3b-0-7-7-7}

Consider the *zorp* benchmark task on a 200-row CSV: take every 5th price, square each value, sum the list, and divide by `1,000`. Direct prompting of a frozen `Qwen2.5-3B-Instruct` model produced `2.248888`. Moving the arrays behind Python handles produced the exact `5.88666`:

| Step | Tool Call | Stored / Returned |
| :--- | :--- | :--- |
| 1–3 | `column("price")` → `slice(v1, 5)` → `square(v2)` | `v1` → `v2` → `v3` (kept in Python) |
| 4–5 | `sum(v3)` → `div(5886.66, 1000)` | `5886.66` → `5.88666` |

When the model tried nesting a column lookup inside `sum`, a short schema error rejected the call and showed the legal handle syntax; on the next turn, the model emitted the valid two-step sequence.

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

You should see `@ref_2`, then `9`, then `retry`. Change the last reference to a nested object. The controller asks for a retry again because it expects the name of a stored result. This small exercise covers the handoff to Python. The 200-row task also needs slicing, squaring and division.

## How we checked local cutovers and the 3B controller {#3-applied-in-my-project}

On the serving side, Yingda Yu and I built the local routing and standby checks at Spartina Technology. On December 11, 2026, read-only engine metadata confirmed `Qwen3.8-Flash-Next` (`6` `UD-Q5_K_XL` shards, `1` execution slot, `262,144` context tokens)—an observed runtime configuration rather than a full-context throughput benchmark. The public [failover router](https://github.com/1235357/weflow-harness/blob/main/weflow/forge_bridge/llm_failover.py) enforces context fit and tier receipts, and you can model GPU and KV budgets directly in the [Systems Lab](browser-rag/systems-lab.html#sl-cell-strata).

Separately, I built the frozen `Qwen2.5-3B-Instruct` JSON tool controller for Northwestern CS 461, where moving execution into Python handles lifted fixed-suite accuracy from `0/7` direct prompting to `7/7` (`7/10` on exploratory cases). For the surrounding Strata chapters, start with [memory tiering in Chapter 1](blog-strata-01-moe-offload.html), [long-context KV budgets in Chapter 2](blog-strata-02-kv-mtp-262k.html), or [single-slot admission in Chapter 4](blog-strata-04-request-admission.html); both briefs live at [Heterogeneous Systems](projects/heterogeneous-systems.html) and [Qwen Tool-Call Controller](projects/qwen-tool-call-controller.html).

## What does a fast 15-token probe leave untested? {#4-quick-unseen-self-check}

You swap Model A to quantized Model B on a single-slot 24 GB host behind the shared alias `local-default`. One 15-token probe returns `HTTP 200` at `55 tok/s`. Which two failure modes are still untested?

<details>
<summary>Check yourself</summary>
<p>First, <code>HTTP 200</code> on a shared alias never proves Model B handled the call until you inspect the engine's loaded artifact and quantization string. Second, an idle 15-token probe measures empty-queue decode speed only and hides single-slot head-of-line queueing behind a 160k prefill.</p>
</details>
