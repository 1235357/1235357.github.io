---
title: Single-GPU MoE Serving Cutovers and Constrained JSON Tool-Call Controllers
tags: [inference, kv-cache, moe-serving, tool-calling, validation]
category: technical-blog
status: engineering-tutorial
created: 2026-12-09
---

<span id="qwen25-3b-tool-call-controllers-and-single-gpu-moe-serving-cutovers"></span>

# Why a small request waits behind a big prompt

You send a ten-word question to a local language model server that just passed its health check at `55` tokens per second, and the screen sits frozen for half a minute. Meanwhile, in a table-analysis task, a frozen 3-billion-parameter model writes out the right arithmetic steps in English and still prints the wrong final number.

Both failures come from conflating two layers. On the serving host, an idle speed check measures token output on an empty queue and hides **single-slot prompt queueing** behind a giant input. In the small model, prose reasoning mixes **step planning** with **floating-point execution**—asking a neural network to copy and sum hundreds of decimals in text.

## Separate prompt queues from tool execution {#1-visual-walkthrough-tiered-serving-typed-control}

In a mixed local deployment, requests arrive on one OpenAI-compatible `/v1/chat/completions` bus and split across tiers by job shape. Heavy chat traffic targets a Mixture-of-Experts (MoE) model—an architecture where only a subset of specialized sub-networks activates per token—split across 24 GB of graphics memory (VRAM) and 250 GiB of host RAM (DDR5). Structured tool routines stay on a local 3B controller, and deterministic merge gates validate output without spending model tokens.

Walk left to right through Figure 1: incoming traffic enters the shared router, chooses between the tiered MoE lane and the local JSON controller, and clears zero-token checks before a response leaves.

<figure class="kunling-figure" id="heterogeneous-control-plane-figure">
<div class="diagram-scroll-frame"><img src="figures/heterogeneous-inference-control-plane.svg" alt="Heterogeneous inference control plane routing OpenAI-compatible requests across Tier 2 125B-A6B MoE on 24 GB GPU plus 250 GiB DDR5, Tier 3 local continuity and constrained JSON controller, and on-demand media pools gated by 0-token checks" loading="eager" decoding="async"></div>
<figcaption><strong>Figure 1 — Control plane routing.</strong> Unified <code>/v1/chat/completions</code> dispatch across hot-VRAM + DDR5 MoE serving, a local tool controller, and 0-token merge gates. <a href="figures/heterogeneous-inference-control-plane.svg">SVG →</a> · <a href="figures/heterogeneous-inference-control-plane.drawio">Draw.io →</a></figcaption>
</figure>

Every request pays three separate delays: waiting for an open execution slot, reading its own input prompt (prefill), and emitting output tokens (decode):

<div class="math-formula"><code>end-to-end latency = queue wait + prefill time + decode time</code></div>

A single `160k`-token prefill occupies the sole execution slot and stalls a `10`-token prompt behind it even while decode throughput looks unchanged once generation starts. In Figure 2, Lane A separates that prefill contention from weight-identity checks and 8-bit key-value (INT8 KV) attention caching; Lane B keeps table arrays inside Python behind `@ref_k` handles so the 3B model never copies raw floats through text.

<figure class="kunling-figure" id="qwen-kv-speculative-serving-figure">
<div class="diagram-scroll-frame"><img src="figures/qwen-kv-speculative-serving.svg" alt="Execution trace showing single-slot 160k prefill contention versus tiered VRAM+DDR5 INT8 KV serving in Lane A, and the frozen Qwen2.5-3B constrained JSON tool-call controller with typed reference store in Lane B" loading="eager" decoding="async"></div>
<figcaption><strong>Figure 2 — Serving contention and typed tool control.</strong> Lane A checks prefill blocking and loaded model weights; Lane B validates JSON tool proposals against host-owned array handles. <a href="figures/qwen-kv-speculative-serving.svg">SVG →</a> · <a href="figures/qwen-kv-speculative-serving.drawio">Draw.io →</a></figcaption>
</figure>

To keep short interactive turns out of long background queues, a dual-node layout pins warm prompt prefixes on the primary lane and routes overflow to a standby server only after verifying context fit and circuit-breaker state (Figure 3).

<figure class="kunling-figure" id="qwen-dual-node-failover-trace-figure">
<div class="diagram-scroll-frame"><img src="figures/qwen-dual-node-failover-trace.svg" alt="Dual-node 262K failover and KV prefix pinning architecture routing interactive turns to the primary master with an alternate route if the first choice cannot serve the request" loading="eager" decoding="async"></div>
<figcaption><strong>Figure 3 — Dual-node failover and prefix pinning.</strong> Interactive turns stay isolated from single-slot background prefills through an explicit standby route. <a href="figures/qwen-dual-node-failover-trace.svg">SVG →</a> · <a href="figures/qwen-dual-node-failover-trace.drawio">Draw.io →</a></figcaption>
</figure>

Figure 4 adds the concrete hardware topology: Node-A serves primary interactive traffic while Node-B holds an RTX A5000 hot-standby instance plus a dedicated vision sidecar, checking prompt fit at every hop and logging each skipped or failed tier instead of falling through silently.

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

You can test both boundaries locally in Python without a GPU server—checking artifact identity before accepting a cutover and resolving `@ref_k` handles inside the host process:

```python
import json

def verify_cutover(resp: dict, artifact: str, quant: str) -> bool:
    return (quant in artifact) and (resp.get("system_fingerprint") == artifact)

class Controller:
    def __init__(self, tools: dict) -> None:
        self.tools, self.refs = tools, {}

    def step(self, raw: str) -> dict:
        msg = json.loads(raw)
        if msg["action"] == "refuse": return {"status": "refused"}
        if msg["action"] == "final": return {"status": "done", "result": self.refs.get(msg.get("ref", ""))}
        fn = self.tools.get(msg.get("tool", ""))
        if not fn: return {"status": "retry", "error": f"unknown_tool; available={sorted(self.tools)}"}
        args = {k: self.refs[v[1:]] if isinstance(v, str) and v.startswith("@") else v
                for k, v in (msg.get("args") or {}).items()}
        h = f"ref_{len(self.refs) + 1}"
        self.refs[h] = fn(**args)
        return {"status": "ok", "handle": f"@{h}"}
```

## How we checked local cutovers and the 3B controller {#3-applied-in-my-project}

On the serving side, Yingda Yu and I built the local routing and standby checks at Spartina Technology. On December 11, 2026, read-only engine metadata confirmed `Qwen3.8-Flash-Next` (`6` `UD-Q5_K_XL` shards, `1` execution slot, `262,144` context tokens)—an observed runtime configuration rather than a full-context throughput benchmark. The public [failover router](https://github.com/1235357/weflow-harness/blob/main/weflow/forge_bridge/llm_failover.py) enforces context fit and tier receipts, and you can model GPU and KV budgets directly in the [Systems Lab](browser-rag/systems-lab.html#sl-cell-strata).

Separately, I built the frozen `Qwen2.5-3B-Instruct` JSON tool controller for Northwestern CS 461, where moving execution into Python handles lifted fixed-suite accuracy from `0/7` direct prompting to `7/7` (`7/10` on exploratory cases). For the surrounding Strata chapters, start with [memory tiering in Chapter 1](blog-strata-01-moe-offload.html), [long-context KV budgets in Chapter 2](blog-strata-02-kv-mtp-262k.html), or [single-slot admission in Chapter 4](blog-strata-04-request-admission.html); both briefs live at [Heterogeneous Systems](projects/heterogeneous-systems.html) and [Qwen Tool-Call Controller](projects/qwen-tool-call-controller.html).

## What does a fast 15-token probe leave untested? {#4-quick-unseen-self-check}

You swap Model A to quantized Model B on a single-slot 24 GB host behind the shared alias `local-default`. One 15-token probe returns `HTTP 200` at `55 tok/s`. Which two failure modes are still untested?

<details>
<summary>Check yourself</summary>
<p>First, <code>HTTP 200</code> on a shared alias never proves Model B handled the call until you inspect the engine's loaded artifact and quantization string. Second, an idle 15-token probe measures empty-queue decode speed only and hides single-slot head-of-line queueing behind a 160k prefill.</p>
</details>
