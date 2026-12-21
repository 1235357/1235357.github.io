---
title: Single-GPU MoE Serving Cutovers and Constrained JSON Tool-Call Controllers
tags: [inference, kv-cache, moe-serving, tool-calling, validation]
category: technical-blog
status: engineering-tutorial
created: 2026-12-09
---

<span id="qwen25-3b-tool-call-controllers-and-single-gpu-moe-serving-cutovers"></span>

# Why a small request waits behind a big prompt

A local model passes a short health check at `55 tok/s`, then stalls for tens of seconds once a long prompt arrives. Meanwhile, a frozen 3B model states the right math steps for a table query yet outputs the wrong number.

Both bugs confuse two layers: **idle decode speed vs. single-slot prefill queueing** in serving, and **step planning vs. arithmetic execution** in small models.

## 1. Visual Walkthrough: Tiered Serving & Typed Control

Requests enter one OpenAI-compatible bus and route across a 24 GB VRAM + DDR5 MoE tier, a local JSON tool controller, and 0-token merge gates.

<figure class="kunling-figure" id="heterogeneous-control-plane-figure">
<div class="diagram-scroll-frame"><img src="figures/heterogeneous-inference-control-plane.svg" alt="Heterogeneous inference control plane routing OpenAI-compatible requests across Tier 2 125B-A6B MoE on 24 GB GPU plus 250 GiB DDR5, Tier 3 local continuity and constrained JSON controller, and on-demand media pools gated by 0-token checks" loading="eager" decoding="async"></div>
<figcaption><strong>Figure 1 — Control Plane.</strong> Unified <code>/v1/chat/completions</code> routing across hot-VRAM + DDR5 MoE serving, local tool control, and 0-token merge gates. <a href="figures/heterogeneous-inference-control-plane.svg">SVG →</a> · <a href="figures/heterogeneous-inference-control-plane.drawio">Draw.io →</a></figcaption>
</figure>

Every request pays three separate delays; a `160k` prefill blocks a `10`-token prompt in the single slot even while decode speed stays unchanged:

<div class="math-formula"><code>end-to-end latency = queue wait + prefill time + decode time</code></div>

Lane A below isolates prefill contention and engine weight checks; Lane B keeps arrays in Python behind `@ref_k` handles so a frozen 3B model never copies floats through text.

<figure class="kunling-figure" id="qwen-kv-speculative-serving-figure">
<div class="diagram-scroll-frame"><img src="figures/qwen-kv-speculative-serving.svg" alt="Execution trace showing single-slot 160k prefill contention versus tiered VRAM+DDR5 INT8 KV serving in Lane A, and the frozen Qwen2.5-3B constrained JSON tool-call controller with typed reference store in Lane B" loading="eager" decoding="async"></div>
<figcaption><strong>Figure 2 — Serving Contention &amp; Typed Controller.</strong> Lane A checks prefill blocking and loaded weights; Lane B validates JSON proposals against host-owned handles. <a href="figures/qwen-kv-speculative-serving.svg">SVG →</a> · <a href="figures/qwen-kv-speculative-serving.drawio">Draw.io →</a></figcaption>
</figure>

Dual-node failover pins interactive KV prefixes on the primary lane and checks prompt fit and circuit breakers before routing overflow to standby.

<figure class="kunling-figure" id="qwen-dual-node-failover-trace-figure">
<div class="diagram-scroll-frame"><img src="figures/qwen-dual-node-failover-trace.svg" alt="Dual-node 262K failover and KV prefix pinning architecture routing interactive turns to the primary master with an alternate route if the first choice cannot serve the request" loading="eager" decoding="async"></div>
<figcaption><strong>Figure 3 — Dual-Node Failover &amp; KV Pinning.</strong> Interactive turns stay isolated from single-slot background prefills via an explicit standby route. <a href="figures/qwen-dual-node-failover-trace.svg">SVG →</a> · <a href="figures/qwen-dual-node-failover-trace.drawio">Draw.io →</a></figcaption>
</figure>

<figure class="kunling-figure" id="strata-dual-node-hot-standby-figure">
<div class="diagram-scroll-frame"><img src="figures/strata-dual-node-hot-standby.svg" alt="Dual-node hot-standby local LLM serving architecture routing OpenAI-compatible agent requests across Node-A Primary and Node-B A5000 Strata Standby with a vision sidecar and alternate serving tiers" loading="eager" decoding="async"></div>
<figcaption><strong>Figure 4 — Hot-Standby &amp; Vision Sidecar.</strong> Each hop verifies prompt fit and availability before dispatch and logs every skipped or failed tier. <a href="figures/strata-dual-node-hot-standby.svg">SVG →</a> · <a href="figures/strata-dual-node-hot-standby.drawio">Draw.io →</a></figcaption>
</figure>

## 2. Boundary Contracts & Worked Numeric Trace

<div class="compare-pair">
<div class="compare-card is-negative">
<p class="compare-badge">NAIVE SMOKE CHECK</p>
<p class="compare-title">15-token probe on shared alias</p>
<p>Measures idle decode only. Masks stale checkpoints behind <code>HTTP 200</code> and misses head-of-line prefill stalls.</p>
</div>
<div class="compare-card is-positive">
<p class="compare-badge">CUTOVER CONTRACT</p>
<p class="compare-title">Weight digest + mixed-traffic probes</p>
<p>Matches loaded engine artifacts against release records, then tests capacity, contention, and decode separately.</p>
</div>
</div>

### Four-Layer Verification Checklist

| Layer | Probe | Pass Criterion | Failure Caught |
| :--- | :--- | :--- | :--- |
| **1. Weight Identity** | Compare `model` alias vs. `loaded_artifact` | Exact checkpoint + quant match | Stale weights behind `HTTP 200` |
| **2. Queue Contention** | `160k` prefill at `t=0s` + two `10`-tok probes at `1.5s` | Separate TTFT from decode `tok/s` | Short turn stalled by long prefill |
| **3. Handle Custody** | Pass arrays via `@ref_1`, `@ref_2` | Zero float copying by 3B model | Rounding or dropped rows |
| **4. Explicit Refusal** | Ask for median with no median tool | Deterministic `{"action":"refuse"}` | Fabricated numeric output |

### Worked Trace: Frozen `Qwen2.5-3B` (`0 / 7` → `7 / 7`)

Task (*zorp* on a 200-row CSV): take every 5th price, square, sum, and divide by `1,000`. Direct prompting gave `2.248888`. Passing Python handles gave the exact `5.88666`:

| Step | Tool Call | Stored / Returned |
| :--- | :--- | :--- |
| 1–3 | `column("price")` → `slice(v1, 5)` → `square(v2)` | `v1` → `v2` → `v3` (kept in Python) |
| 4–5 | `sum(v3)` → `div(5886.66, 1000)` | `5886.66` → `5.88666` |

When the model nested a lookup inside `sum`, a compact schema error taught the legal two-step handle call on the next turn.

### Minimal Cutover & Controller Contract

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

## 3. Applied in My Project

Part 3 of **Heterogeneous Local LLM & Strata Cutover** ([Ch. 01 MoE](blog-strata-01-moe-offload.html) · [Ch. 02 KV & MTP](blog-strata-02-kv-mtp-262k.html) · [Ch. 04 Admission](blog-strata-04-request-admission.html)). On Dec 11, 2026, read-only metadata reported `Qwen3.8-Flash-Next` (`6` `UD-Q5_K_XL` shards, `1` slot, `262,144` ctx); the public [failover router](https://github.com/1235357/weflow-harness/blob/main/weflow/forge_bridge/llm_failover.py) enforces context fit and tier receipts, and the [Systems Lab](browser-rag/systems-lab.html#sl-cell-strata) models VRAM/KV budgets interactively.

*Scope & attribution:* Local serving with Yingda Yu at Spartina Technology (Dec 11 inspected metadata, not a full-context benchmark); the frozen `Qwen2.5-3B-Instruct` controller (`0/7` direct vs. `7/7` fixed, `7/10` exploratory) is individual Northwestern CS 461 work ([Systems Brief](projects/heterogeneous-systems.html) · [Controller Brief](projects/qwen-tool-call-controller.html)).

## 4. Quick Unseen Self-Check

<div class="gz-callout is-verify">
  <p class="gz-callout-title">Unseen Cutover Check</p>
  <p>You swap Model A to quantized Model B on a single-slot 24 GB host under alias <code>local-default</code>. One 15-token probe returns <code>HTTP 200</code> at <code>55 tok/s</code>. Which two failure modes stay untested?</p>
</div>

<details>
<summary>Check yourself</summary>
<p>First, <code>HTTP 200</code> on a shared alias never proves Model B served the call until you verify the engine's loaded artifact and quantization. Second, an idle 15-token probe measures decode speed only and hides single-slot head-of-line queueing behind a 160k prefill.</p>
</details>
