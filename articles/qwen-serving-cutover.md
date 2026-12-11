---
title: Single-GPU MoE Serving Cutovers and Constrained JSON Tool-Call Controllers
tags: [inference, kv-cache, moe-serving, tool-calling, validation]
category: technical-blog
status: engineering-tutorial
created: 2026-12-09
---

<span id="qwen25-3b-tool-call-controllers-and-single-gpu-moe-serving-cutovers"></span>

# Why a small request waits behind a big prompt

A local model returns a fluent reply to a short health check. Then a long document arrives, and the next short request takes tens of seconds. The model can still read the document and answer. What was the short request waiting for?

Send the same short request twice: once to an idle server, and once while the server is reading a large prompt. Keep the model, hardware, and output limit fixed. If the time until the first token grows and the later tokens still arrive at the same speed, start by inspecting how the engine schedules requests and reads prompts.

A separate Northwestern CS 461 experiment starts from another real failure. A small model describes the right steps for calculating a number from a table and still returns the wrong number. Follow that calculation later in the article, then run a short replay with Python. You will be able to see which part changed without a GPU or the original table.

I worked on local serving with Yingda Yu at Spartina Technology. The controller runs and course results are from my individual CS 461 work.

<figure class="kunling-figure" id="heterogeneous-control-plane-figure">
<div class="diagram-scroll-frame"><img src="figures/heterogeneous-inference-control-plane.svg" alt="Heterogeneous inference control plane routing OpenAI-compatible requests across Tier 2 125B-A6B MoE on 24 GB GPU plus 250 GiB DDR5, Tier 3 local continuity and constrained JSON controller, and on-demand media pools gated by 0-token checks" loading="eager" decoding="async"></div>
<figcaption><strong>Figure 1 — Heterogeneous Inference Control Plane &amp; Tiered Failover Bus.</strong> Unified <code>/v1/chat/completions</code> routing across hot-VRAM + DDR5 MoE serving, local continuity tool controllers, and 0-token worktree merge gates. <a href="figures/heterogeneous-inference-control-plane.svg">Open full-size SVG →</a> · <a href="figures/heterogeneous-inference-control-plane.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

## Part 1: Why "It Fits in Context" Does Not Mean "It Serves Cleanly"

When a request arrives, the model first processes the input. This phase is called *prefill*. Its next job is to produce output tokens, one at a time, during *decode*. If the engine serves one request at a time, a short request can spend most of its time waiting while a big prompt is being read.

The serving walkthrough uses three different probes:

| Probe | What you change | What to observe |
| --- | --- | --- |
| Capacity | Run one long prompt containing a known marker. | Does the prompt fit, and can the model recover the marker? |
| Contention | Send two short requests while one long prompt owns the slot. | How long until each short request produces its first token? |
| Decode | Send a short request with an empty queue. | How quickly do output tokens arrive after prefill? |

Use the browser exercise to vary the context length and memory assumptions. For request arrival, slot waiting, and timeouts, follow the separate single-slot exercise in Chapter 4. [Open the context-memory model](browser-rag/systems-lab.html#sl-cell-strata) · [Work through the request-admission incident](blog-strata-04-request-admission.html)

<div class="math-formula"><code>end-to-end latency = queue wait + prefill time + decode time</code></div>

To fit longer conversations, the engine can store its attention cache with 8-bit values instead of 16-bit values, halving the bytes per stored element. Model weights, runtime workspace, and other state still occupy memory. Fitting a longer prompt and keeping short requests responsive require separate checks.

### The Compatibility Alias Trap During Model Cutovers

An alias is the stable model name your clients request. It keeps them working during a migration. It also makes a smoke test easy to misread: a successful reply can come from the previous checkpoint or a fallback tier.

Record the tier that served the request and compare its loaded checkpoint and quantization with a trusted engine release record. Then repeat the short-request test with overlapping work. The code example below shows how the first check works with fixture data.

### Check the running model before comparing versions

On December 11, 2026, the engine's own metadata reported the Qwen3.8-Flash-Next label on a six-shard `UD-Q5_K_XL` GGUF, one configured request slot, and a context setting of 262,144 tokens. The read-only inspection checked the loaded configuration. It did not run a prompt at that length or benchmark the queue.

For the next cutover, record the loaded checkpoint and quantization next to the slot count and context setting, then run the capacity and contention probes above. Treat earlier Qwen4 timings as observations of that earlier runtime. A document retrieval experiment changes the evidence that reaches the model. A cutover experiment holds the input fixed and measures what happens after arrival.

## Part 2: Lifting Frozen `Qwen2.5-3B` from `0 / 7` to `7 / 7` with a Typed Controller

One course task asked for a statistic called *zorp* on a 200-row CSV. Take every fifth price, square those values, add the squares, and divide by 1,000. The direct model response stated the right procedure and reported `2.248888`. The expected answer was `5.88666`.

Here is what the controller ran on that same task:

| Step | Tool action | Returned value |
| --- | --- | --- |
| 1 | Read the price column. | `v1`, a handle for the stored list |
| 2 | Select every fifth value from `v1`. | `v2`, the selected prices |
| 3 | Square the selected values in `v2`. | `v3`, the squared values |
| 4 | Add the values in `v3`. | `5886.66` |
| 5 | Divide the sum by 1,000. | `5.88666` |

Python kept the lists behind the handles. The frozen model only chose the next operation and named the result it wanted to use. You can check the last calculation by hand.

<figure class="kunling-figure" id="qwen-kv-speculative-serving-figure">
<div class="diagram-scroll-frame"><img src="figures/qwen-kv-speculative-serving.svg" alt="Execution trace showing single-slot 160k prefill contention versus tiered VRAM+DDR5 INT8 KV serving in Lane A, and the frozen Qwen2.5-3B constrained JSON tool-call controller with typed reference store in Lane B" loading="eager" decoding="async"></div>
<figcaption><strong>Figure 2 — Execution Trace: VRAM+DDR5 MoE Cutover Audit &amp; Constrained JSON Controller.</strong> Lane A isolates prefill queue blocking and loaded-weight identity checks; Lane B validates strict JSON proposals against a host-owned reference store. <a href="figures/qwen-kv-speculative-serving.svg">Open full-size SVG →</a> · <a href="figures/qwen-kv-speculative-serving.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

Instead of fine-tuning weights, we moved execution authority into a deterministic **Python controller** built around four rules:

<ol class="process">
  <li><strong>1. Proposal-Only JSON Envelope</strong><span>The course controller parses one tool call, final answer, or refusal at a time. Python executes only registered tools. The toy script below expresses these choices using an <code>action</code> field.</span></li>
  <li><strong>2. Pass-by-Reference Handle Store</strong><span>Keep arrays in Python and pass a short handle, such as <code>v1</code> in the course run or <code>@ref_1</code> in the toy script. The model can refer to the prior result without copying its values into a reply.</span></li>
  <li><strong>3. Actionable Schema Error Feedback</strong><span>When argument types or required keys fail validation, the controller feeds a compact deterministic error back for bounded retry rather than crashing.</span></li>
  <li><strong>4. Explicit Missing-Capability Refusal</strong><span>The course task asking for a median succeeded by declining because no median tool was registered. The toy script makes refusal a separate response.</span></li>
</ol>

In the sum-of-units task, the model tried to put a column lookup inside a sum. The controller's error asked it to call `column` first and reuse the returned handle. The model followed the suggestion and computed the sum on its next two tool calls. An error message can teach the next legal step.

## Runnable Python Reference: Cutover Probe & Reference-Passing Tool Controller

Save the replay below as `controller_demo.py` and run it with Python 3. It uses two synthetic latency values to demonstrate reference passing. The alias checker uses a fixture convention in which the response fingerprint equals the loaded artifact string. On a real gateway, compare a trusted engine release record with the gateway's documented identity fields.

```python
from __future__ import annotations
import json
from typing import Any, Callable

def verify_cutover_receipt(alias_resp: dict[str, Any], engine_loaded_artifact: str, expected_quant: str) -> dict[str, Any]:
    """Fail closed if an HTTP 200 compatibility alias masks stale or wrong-quantization weights."""
    served_id = alias_resp.get("system_fingerprint", "")
    ok = (expected_quant in engine_loaded_artifact) and (served_id == engine_loaded_artifact)
    return {
        "cutover_verified": ok,
        "client_alias": alias_resp.get("model"),
        "engine_artifact": engine_loaded_artifact,
        "reason": "matched" if ok else "alias_to_artifact_mismatch",
    }

class ConstrainedToolController:
    def __init__(self, tools: dict[str, Callable[..., Any]]) -> None:
        self.tools = tools
        self.refs: dict[str, Any] = {}

    def step(self, raw_json: str) -> dict[str, Any]:
        try:
            msg = json.loads(raw_json)
        except json.JSONDecodeError as exc:
            return {"status": "retry", "error": f"invalid_json: {exc.msg}"}

        action = msg.get("action")
        if action == "refuse":
            return {"status": "refused", "missing_capability": msg.get("reason", "unsupported_operation")}
        if action == "final":
            val = self.refs.get(msg.get("ref", ""), msg.get("answer"))
            return {"status": "done", "result": val}
        if action != "call_tool":
            return {"status": "retry", "error": "action must be call_tool, final, or refuse"}

        tool_name = msg.get("tool", "")
        if tool_name not in self.tools:
            return {"status": "retry", "error": f"unknown_tool:{tool_name}; available={sorted(self.tools)}"}

        resolved_args = {
            k: (self.refs[v[1:]] if isinstance(v, str) and v.startswith("@") and v[1:] in self.refs else v)
            for k, v in (msg.get("args") or {}).items()
        }
        try:
            out = self.tools[tool_name](**resolved_args)
        except TypeError as exc:
            return {"status": "retry", "error": f"arg_validation_failed:{exc}"}
        handle = f"ref_{len(self.refs) + 1}"
        self.refs[handle] = out
        return {"status": "ok", "handle": f"@{handle}", "preview_type": type(out).__name__}

if __name__ == "__main__":
    ctrl = ConstrainedToolController({
        "load_latencies": lambda: [56.0, 58.0],
        "mean_sec": lambda values: round(sum(values) / len(values), 2),
    })
    check = verify_cutover_receipt(
        {"model": "local-default", "system_fingerprint": "previous-Q4"},
        "target-Q5",
        "Q5",
    )
    print(json.dumps({"cutover_verified": check["cutover_verified"], "reason": check["reason"]}))
    print(json.dumps(ctrl.step('{"action":"call_tool","tool":"load_latencies","args":{}}')))
    print(json.dumps(ctrl.step('{"action":"call_tool","tool":"mean_sec","args":{"values":"@ref_1"}}')))
    print(json.dumps(ctrl.step('{"action":"final","ref":"ref_2"}')))
```

The stale identity check fails. The three controller turns still pass the two fixture values safely and compute their mean:

```json
{"cutover_verified": false, "reason": "alias_to_artifact_mismatch"}
{"status": "ok", "handle": "@ref_1", "preview_type": "list"}
{"status": "ok", "handle": "@ref_2", "preview_type": "float"}
{"status": "done", "result": 57.0}
```

In the actual course experiment, direct prompting passed **0 / 7** and the controller passed **7 / 7** fixed tasks under the course's 1% numeric tolerance and expected-refusal rubric. The same controller passed **7 / 10** questions used during development. Three wrong calculations ran with zero tool errors. For those cases, the next place to look is the sequence of operations in the trace.

## Cutover & Controller Verification Checklist

When migrating a single-workstation MoE tier or wrapping a small local model in a tool loop, run these four checks in order:

| Verification Layer | Concrete Probe | Passing Criterion | Failure Symptom Caught |
| :--- | :--- | :--- | :--- |
| **1. Weight Identity** | Compare gateway `model` alias vs. runtime `loaded_artifact` | Exact checkpoint + quantization string match | `HTTP 200` compatibility alias routing to old weights |
| **2. Mixed-Traffic Contention** | Fire `160k`-token prefill at `t=0s` + two `10`-token probes at `t=1.5s` | Measure time to first token separately from decode `tok/s` | Short request slowed down by a long prefill |
| **3. Controller Reference Custody** | Pass multi-row outputs via `@ref_1`, `@ref_2` handles | Zero raw array re-serialization by 3B model | Silent float rounding or dropped rows across multi-turn tool chains |
| **4. Explicit Refusal Branch** | Ask for a median when no median tool is registered | Deterministic `{"action": "refuse"}` JSON | Small model fabricating plausible fake tool outputs |

<details class="audit-drawer">
  <summary>Implementation Provenance &amp; Reproducibility Notes</summary>
  <div class="audit-drawer-body">
    <p><strong>Serving trace:</strong> The local-serving figures explain the configuration and request paths. The <a href="https://github.com/1235357/weflow-harness/blob/main/weflow/forge_bridge/llm_failover.py">public router implementation</a> shows candidate ordering, context checks, and circuit-breaker logic. The Python exercise uses synthetic latency values.</p>
    <p><strong>Tool-call controller experiment:</strong> Individual Northwestern CS 461 study using frozen <code>Qwen2.5-3B-Instruct</code> weights across 7 fixed tasks (<code>0 / 7</code> direct prompting vs. <code>7 / 7</code> controlled) and 10 separate exploratory semantic tasks (<code>7 / 10</code>).</p>
  </div>
</details>

### Checkpoint Before Continuing

<div class="gz-callout is-verify">
  <p class="gz-callout-title">What did the smoke test leave unmeasured?</p>
  <p>You upgrade a single-slot 24 GB GPU workstation from Model A to quantized Model B while keeping the client-facing model name <code>local-default</code>. A single 15-token smoke test returns <code>HTTP 200</code> at <code>55 tok/s</code>.</p>
  <p><strong>Question:</strong> Which two failure modes remain completely untested by that smoke probe before you promote the cutover to live traffic?</p>
</div>

<details class="chapter-note">
  <summary>Check your prediction: weight-identity verification and mixed-traffic queuing</summary>
  <p>First, <code>HTTP 200</code> on a shared alias like <code>local-default</code> does not prove Model B's weights handled the request unless you inspect the runtime engine's loaded artifact digest. Second, a single 15-token probe measures empty-queue decode speed but completely hides head-of-line blocking when a 160k-token prefill arrives alongside interactive callers.</p>
</details>

<figure class="kunling-figure" id="qwen-dual-node-failover-trace-figure">
<div class="diagram-scroll-frame"><img src="figures/qwen-dual-node-failover-trace.svg" alt="Dual-node 262K failover and KV prefix pinning architecture routing interactive turns to the primary master with an alternate route if the first choice cannot serve the request" loading="eager" decoding="async"></div>
<figcaption><strong>Figure 3 — Dual-Node 262K Failover &amp; Turn-Boundary KV Prefix Pinning.</strong> Isolating interactive turns from single-slot background jobs with a separate standby route shown schematically. <a href="figures/qwen-dual-node-failover-trace.svg">Open full-size SVG →</a> · <a href="figures/qwen-dual-node-failover-trace.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

<aside class="summary-card" aria-label="Key engineering takeaways">
  <p class="summary-kicker">KEY ENGINEERING TAKEAWAYS</p>
  <div class="summary-grid">
    <div class="summary-item"><strong>1. Separate Capacity from Contention</strong><p>Benchmark overlapping long-prefill (<code>160k</code>) and short-probe (<code>10-token</code>) traffic separately from isolated decode <code>tok/s</code>.</p></div>
    <div class="summary-item"><strong>2. Verify Engine Weights, Not Aliases</strong><p>Pin the inference engine's loaded checkpoint and quantization digest alongside rollback configs on every cutover.</p></div>
    <div class="summary-item"><strong>3. Keep Tool State in Host Code</strong><p>Passing typed <code>@ref_k</code> handles and actionable schema errors lifted frozen <code>Qwen2.5-3B</code> from <code>0 / 7</code> to <code>7 / 7</code>.</p></div>
  </div>
</aside>

*Explore further:* [Heterogeneous Systems Case Study](projects/heterogeneous-systems.html) · [Qwen2.5-3B Controller Case Study](projects/qwen-tool-call-controller.html) · [Browse the engineering journal](blog.html)

## Dual-Node Hot-Standby Cutover & Vision Sidecar (Pillar 3 · Ch. 03)

This chapter is **Part 3 of the Heterogeneous Local LLM & Multimodal Serving series** (following [Ch. 01: Strata MoE Offload on 24 GB VRAM + 250 GiB DDR5](blog-strata-01-moe-offload.html) and [Ch. 02: 262K Context Budgeting, INT8 KV & 4-Token MTP](blog-strata-02-kv-mtp-262k.html)).

Routing adds a third question: where can the request go if its current tier is unavailable? The [public router](https://github.com/1235357/weflow-harness/blob/main/weflow/forge_bridge/llm_failover.py) can prefer the primary, prefer a local tier, or use only local tiers. It checks whether a prompt fits each candidate and whether recent failures have temporarily disabled the route. The receipt names the tier that replied and lists which other attempts were skipped or failed.

<figure class="kunling-figure" id="strata-dual-node-hot-standby-figure">
<div class="diagram-scroll-frame"><img src="figures/strata-dual-node-hot-standby.svg" alt="Dual-node hot-standby local LLM serving architecture routing OpenAI-compatible agent requests across Node-A Primary and Node-B A5000 Strata Standby with a vision sidecar and alternate serving tiers" loading="eager" decoding="async"></div>
<figcaption><strong>Figure — Dual-Node Hot-Standby Cutover &amp; Multimodal Vision Sidecar.</strong> Read the diagram from the client to the candidate tier. The candidate must fit the prompt and be available before the router sends it. The public implementation documents which outcomes appear in the receipt. <a href="figures/strata-dual-node-hot-standby.svg">Open full-size SVG →</a> · <a href="figures/strata-dual-node-hot-standby.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

Explore the live VRAM/DDR5/MTP budget calculator in the [Multi-System Glass-Box Lab](browser-rag/systems-lab.html).
