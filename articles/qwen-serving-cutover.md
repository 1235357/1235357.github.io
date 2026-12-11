---
title: Single-GPU MoE Serving Cutovers and Constrained JSON Tool-Call Controllers
tags: [inference, kv-cache, moe-serving, tool-calling, validation]
category: technical-blog
status: engineering-tutorial
created: 2026-12-09
---

# Qwen2.5-3B Tool-Call Controllers and Single-GPU MoE Serving Cutovers

> **Scope guardrail:** This tutorial synthesizes sanitized local serving observations co-developed with Yingda Yu at Spartina Technology (single 24 GB GPU + 250 GiB DDR5 host RAM) alongside my individual Northwestern CS 461 frozen `Qwen2.5-3B-Instruct` tool-call controller experiment (`0 / 7` direct prompting vs. `7 / 7` controlled). Zero private hostnames, network routes, or credentials appear here.

Local LLM deployments routinely fail on two invisible traps that never show up in single-prompt demos. First, at the **serving layer**, a long context window that fits in memory can still stall every concurrent caller behind a single execution slot, while an OpenAI-compatible model alias can return `HTTP 200` from old weights after a cutover. Second, at the **agent control layer**, asking a small frozen model to emit multi-step tool calls via raw prompt instructions collapses on syntax drift, lost intermediate values, and hallucinated capabilities.

This tutorial walks through both layers end to end: how we tier **125B-A6B sparse Mixture-of-Experts (MoE)** weights and **INT8 KV caches** across VRAM and DDR5 while auditing cutovers, and how a deterministic **Python JSON tool-call controller** lifts a frozen `Qwen2.5-3B-Instruct` checkpoint from `0 / 7` to `7 / 7` verified task completions.

<div class="def-card-swiss">
  <div class="def-meta"><span class="def-kicker">CONCEPT · SERVING &amp; CONTROL</span><strong class="def-term">Head-of-Line Prefill Blocking &amp; Controller State Isolation</strong></div>
  <div class="def-body">On a single-slot GPU runtime, end-to-end latency equals <strong>queue wait plus prefill plus decode</strong>: one 160k-token prefill monopolizes compute cores for tens of seconds. Pairing tiered MoE serving with a host-side Python JSON controller keeps both memory budgets and multi-step tool execution deterministic.</div>
</div>

<figure class="kunling-figure" id="heterogeneous-control-plane-figure">
<div class="diagram-scroll-frame"><img src="figures/heterogeneous-inference-control-plane.svg" alt="Heterogeneous inference control plane routing OpenAI-compatible requests across Tier 2 125B-A6B MoE on 24 GB GPU plus 250 GiB DDR5, Tier 3 local continuity and constrained JSON controller, and on-demand media pools gated by 0-token checks" loading="eager" decoding="async"></div>
<figcaption><strong>Figure 1 — Heterogeneous Inference Control Plane &amp; Tiered Failover Bus.</strong> Unified <code>/v1/chat/completions</code> routing across hot-VRAM + DDR5 MoE serving, local continuity tool controllers, and 0-token worktree merge gates. <a href="figures/heterogeneous-inference-control-plane.svg">Open full-size SVG →</a> · <a href="figures/heterogeneous-inference-control-plane.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

## Part 1: Why "It Fits in Context" Does Not Mean "It Serves Cleanly"

When configuring a single-workstation inference tier (one **24 GB GPU** paired with **250 GiB DDR5** host RAM), engineers often look only at maximum context capacity or isolated tokens-per-second (`tok/s`). Early in our testing, we ran a quantized `Qwen4-35B-A3B` runtime configured with a `1,048,576`-token limit. In a single-request needle-in-a-haystack probe, it recovered a planted marker inside a `994,261`-token prompt. That proved the KV cache allocation fit without an out-of-memory crash—nothing more.

Next, we replayed a realistic **mixed-length workload** against that single execution slot:

1. At `t = 0.0 s`, Caller A submitted a long document prompt of roughly **`160,000` input tokens**.
2. At `t = 1.5 s`, Callers B and C each submitted tiny **`10`-token** interactive tool probes.
3. Callers B and C did not finish in `0.2 s`; they waited **`56.95 s`** and **`57.15 s`** end-to-end because the single slot could not preempt or interleave Caller A's prefill and decode pass.

<div class="math-formula"><code>T<sub>e2e</sub>(req<sub>i</sub>) = T<sub>queue_wait</sub>(slot_busy) + N<sub>prompt</sub> / R<sub>prefill</sub> + N<sub>output</sub> / R<sub>decode</sub> &nbsp;&nbsp;|&nbsp;&nbsp; Bytes<sub>KV</sub> = 2 &middot; L &middot; H<sub>kv</sub> &middot; d<sub>head</sub> &middot; N<sub>ctx</sub> &middot; b<sub>quant</sub></code></div>

Quantizing the KV cache from FP16 (`b = 2` bytes) to **INT8 (`b = 1` byte)** halves per-token KV footprint across a `262,144`-token window, leaving enough of the 24 GB VRAM budget for active hot MoE experts while cold routed experts stay pinned in 250 GiB DDR5 RAM over PCIe. When we cut the standby tier over to a quantized **`Qwen3.8-Flash-Next`** (`125B-A6B` MoE class, `262,144`-token configured limit), short-prompt decode probes measured **`56.3 tok/s`** with reasoning disabled and **`44.4 tok/s`** with reasoning enabled.

### The Compatibility Alias Trap During Model Cutovers

During that cutover, we hit a second production lesson: **an API model name can outlive its weights**. To avoid breaking downstream agents during migration, routing gateways map legacy model names via compatibility aliases. Querying the old model string returned `HTTP 200` with fluent text—making a naive health check pass even if a config typo still pointed at the previous checkpoint or a fallback tier.

<div class="hchart" role="img" aria-label="Serving latency and controller pass-rate benchmarks">
  <p class="hchart-title">BENCHMARK · OBSERVED SERVING THROUGHPUT &amp; CONTROLLER RELIABILITY</p>
  <div class="hchart-row is-hi"><span class="hchart-label">Qwen3.8-Flash-Next Decode (Reasoning Off)</span><div class="hchart-track"><span class="hchart-fill" style="--w:88%"></span></div><strong class="hchart-val">56.3 tok/s</strong></div>
  <div class="hchart-row"><span class="hchart-label">Qwen3.8-Flash-Next Decode (Reasoning On)</span><div class="hchart-track"><span class="hchart-fill" style="--w:70%"></span></div><strong class="hchart-val">44.4 tok/s</strong></div>
  <div class="hchart-row"><span class="hchart-label">10-Token Probe Behind 160k Prefill (1-Slot)</span><div class="hchart-track"><span class="hchart-fill" style="--w:95%"></span></div><strong class="hchart-val">57.15 s wait</strong></div>
  <div class="hchart-row is-hi"><span class="hchart-label">Qwen2.5-3B + Python JSON Controller (CS 461)</span><div class="hchart-track"><span class="hchart-fill" style="--w:100%"></span></div><strong class="hchart-val">7 / 7 tasks</strong></div>
  <div class="hchart-row"><span class="hchart-label">Qwen2.5-3B Direct Free-Form Prompting</span><div class="hchart-track"><span class="hchart-fill" style="--w:4%"></span></div><strong class="hchart-val">0 / 7 tasks</strong></div>
</div>

## Part 2: Lifting Frozen `Qwen2.5-3B` from `0 / 7` to `7 / 7` with a Typed Controller

Small local models (`3B`–`7B` parameters) are ideal for low-latency Tier 3 continuity lanes, yet fail miserably when asked to orchestrate multi-step tools in raw prose. In my Northwestern CS 461 study using a frozen **`Qwen2.5-3B-Instruct`** checkpoint across 7 multi-step tool tasks, direct prompting scored **`0 / 7`**: the model wrapped JSON in conversational text, corrupted intermediate arrays when copying previous tool outputs, and fabricated numbers when an operation was unsupported.

<figure class="kunling-figure" id="qwen-kv-speculative-serving-figure">
<div class="diagram-scroll-frame"><img src="figures/qwen-kv-speculative-serving.svg" alt="Execution trace showing single-slot 160k prefill contention versus tiered VRAM+DDR5 INT8 KV serving in Lane A, and the frozen Qwen2.5-3B constrained JSON tool-call controller with typed reference store in Lane B" loading="eager" decoding="async"></div>
<figcaption><strong>Figure 2 — Execution Trace: VRAM+DDR5 MoE Cutover Audit &amp; Constrained JSON Controller.</strong> Lane A isolates prefill queue blocking and loaded-weight identity checks; Lane B validates strict JSON proposals against a host-owned reference store. <a href="figures/qwen-kv-speculative-serving.svg">Open full-size SVG →</a> · <a href="figures/qwen-kv-speculative-serving.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

Instead of fine-tuning weights, we moved execution authority into a deterministic **Python controller** built around four rules:

<ol class="process">
  <li><strong>1. Proposal-Only JSON Envelope</strong><span>The model emits strictly one JSON object per turn (<code>{"action": "call_tool" | "final" | "refuse", ...}</code>). Python owns all parsing and side effects.</span></li>
  <li><strong>2. Pass-by-Reference Handle Store</strong><span>Every executed tool output is stored in Python under an immutable handle (<code>ref_1</code>, <code>ref_2</code>) so the 3B model passes <code>{"rows": "@ref_1"}</code> instead of re-serializing 80 lines of numbers.</span></li>
  <li><strong>3. Actionable Schema Error Feedback</strong><span>When argument types or required keys fail validation, the controller feeds a compact deterministic error back for bounded retry rather than crashing.</span></li>
  <li><strong>4. Explicit Missing-Capability Refusal</strong><span>When a task requests an unavailable tool (e.g., live external wire transfer), <code>"action": "refuse"</code> is a first-class schema branch rather than a hallucination trigger.</span></li>
</ol>

<div class="compare-pair">
  <div class="compare-card is-positive">
    <p class="compare-badge">VERIFIED PATTERN · ENGINE WEIGHTS + HOST CONTROLLER</p>
    <p class="compare-title">Audit loaded artifact hashes, test mixed prefill traffic, and bind tool results by reference</p>
    <p>Cutovers verify the runtime engine's loaded checkpoint ID alongside overlapping short/long latency probes, while small tool models propose strict JSON actions against Python-managed <code>@ref_k</code> handles.</p>
  </div>
  <div class="compare-card is-negative">
    <p class="compare-badge">COMMON ANTI-PATTERN · HTTP 200 ALIASES &amp; PROSE TOOL CHAINS</p>
    <p class="compare-title">Trusting compatibility aliases or letting a 3B model copy raw tool tables in chat</p>
    <p>Assuming <code>HTTP 200</code> proves new weights ran hides stale aliases, and forcing small models to echo multi-row tool outputs across turns causes silent digit corruption.</p>
  </div>
</div>

## Runnable Python Reference: Cutover Probe & Reference-Passing Tool Controller

You can run the complete stdlib script below locally with `python controller_demo.py`—zero GPU or server required—to see both the cutover alias assertion and the `@ref_k` controller loop in action:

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
        "load_latencies": lambda: [56.95, 57.15],
        "mean_sec": lambda values: round(sum(values) / len(values), 2),
    })
    print(ctrl.step('{"action":"call_tool","tool":"load_latencies","args":{}}'))
    print(ctrl.step('{"action":"call_tool","tool":"mean_sec","args":{"values":"@ref_1"}}'))
    print(ctrl.step('{"action":"final","ref":"ref_2"}'))
```

Running those three deterministic turns yields:

```json
{"status": "ok", "handle": "@ref_1", "preview_type": "list"}
{"status": "ok", "handle": "@ref_2", "preview_type": "float"}
{"status": "done", "result": 57.05}
```

With this controller, the frozen `Qwen2.5-3B-Instruct` model passed **`7 / 7`** fixed course tasks (including an expected refusal when asked to invoke a nonexistent external capability). To probe where syntactic validation ends and semantic planning limits begin, we ran a separate 10-task exploratory suite: **`7 / 10`** succeeded, while the 3 failures came from semantically valid tool sequences choosing the wrong filter column—proving why structural validation and semantic evaluation must be measured separately.

## Cutover & Controller Verification Checklist

When migrating a single-workstation MoE tier or wrapping a small local model in a tool loop, run these four checks in order:

| Verification Layer | Concrete Probe | Passing Criterion | Failure Symptom Caught |
| :--- | :--- | :--- | :--- |
| **1. Weight Identity** | Compare gateway `model` alias vs. runtime `loaded_artifact` | Exact checkpoint + quantization string match | `HTTP 200` compatibility alias routing to old weights |
| **2. Mixed-Traffic Contention** | Fire `160k`-token prefill at `t=0s` + two `10`-token probes at `t=1.5s` | Measure queue wait separately from decode `tok/s` | `56.95s–57.15s` head-of-line stalls hidden by empty-queue benchmarks |
| **3. Controller Reference Custody** | Pass multi-row outputs via `@ref_1`, `@ref_2` handles | Zero raw array re-serialization by 3B model | Silent float rounding or dropped rows across multi-turn tool chains |
| **4. Explicit Refusal Branch** | Prompt for an unregistered capability (e.g., external payment) | Deterministic `{"action": "refuse"}` JSON | Small model fabricating plausible fake tool outputs |

<details class="audit-drawer">
  <summary>Implementation Provenance &amp; Reproducibility Notes</summary>
  <div class="audit-drawer-body">
    <p><strong>Serving tier observations:</strong> Recorded collaboratively with Yingda Yu at Spartina Technology on a 24 GB GPU + 250 GiB DDR5 workstation comparing single-slot <code>Qwen4-35B-A3B</code> long-context prefill contention against quantized <code>Qwen3.8-Flash-Next</code> (<code>262,144</code>-token configured window, INT8 KV cache, <code>56.3 tok/s</code> reasoning-off and <code>44.4 tok/s</code> reasoning-on short-probe decode rates).</p>
    <p><strong>Tool-call controller experiment:</strong> Individual Northwestern CS 461 study using frozen <code>Qwen2.5-3B-Instruct</code> weights across 7 fixed tasks (<code>0 / 7</code> direct prompting vs. <code>7 / 7</code> controlled) and 10 separate exploratory semantic tasks (<code>7 / 10</code>).</p>
  </div>
</details>

### Checkpoint Before Continuing

<div class="gz-callout is-verify">
  <p class="gz-callout-title">Unseen-Case Self-Check (Predict Before Inspecting)</p>
  <p>You upgrade a single-slot 24 GB GPU workstation from Model A to quantized Model B while keeping the client-facing model name <code>local-default</code>. A single 15-token smoke test returns <code>HTTP 200</code> at <code>55 tok/s</code>.</p>
  <p><strong>Question:</strong> Which two failure modes remain completely untested by that smoke probe before you promote the cutover to live traffic?</p>
</div>

<details class="chapter-note">
  <summary>Check your prediction: weight-identity verification and mixed-traffic queuing</summary>
  <p>First, <code>HTTP 200</code> on a shared alias like <code>local-default</code> does not prove Model B's weights handled the request unless you inspect the runtime engine's loaded artifact digest. Second, a single 15-token probe measures empty-queue decode speed but completely hides head-of-line blocking when a 160k-token prefill arrives alongside interactive callers.</p>
</details>

<figure class="kunling-figure" id="qwen-dual-node-failover-trace-figure">
<div class="diagram-scroll-frame"><img src="figures/qwen-dual-node-failover-trace.svg" alt="Dual-node 262K failover and KV prefix pinning architecture routing interactive turns to the primary master while a single-slot standby preempts background batch jobs in under 1 second" loading="eager" decoding="async"></div>
<figcaption><strong>Figure 3 — Dual-Node 262K Failover &amp; Turn-Boundary KV Prefix Pinning.</strong> Isolating interactive turns from single-slot background jobs behind a priority slot bus and sub-second failover preemption. <a href="figures/qwen-dual-node-failover-trace.svg">Open full-size SVG →</a> · <a href="figures/qwen-dual-node-failover-trace.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

<aside class="summary-card" aria-label="Key engineering takeaways">
  <p class="summary-kicker">KEY ENGINEERING TAKEAWAYS</p>
  <div class="summary-grid">
    <div class="summary-item"><strong>1. Separate Capacity from Contention</strong><p>Benchmark overlapping long-prefill (<code>160k</code>) and short-probe (<code>10-token</code>) traffic separately from isolated decode <code>tok/s</code>.</p></div>
    <div class="summary-item"><strong>2. Verify Engine Weights, Not Aliases</strong><p>Pin the inference engine's loaded checkpoint and quantization digest alongside rollback configs on every cutover.</p></div>
    <div class="summary-item"><strong>3. Keep Tool State in Host Code</strong><p>Passing typed <code>@ref_k</code> handles and actionable schema errors lifted frozen <code>Qwen2.5-3B</code> from <code>0 / 7</code> to <code>7 / 7</code>.</p></div>
  </div>
</aside>

*Explore further:* [Heterogeneous Systems Case Study](projects/heterogeneous-systems.html) · [Qwen2.5-3B Controller Case Study](projects/qwen-tool-call-controller.html) · [Browse All 22 Blogs](blog.html)

## Dual-Node Hot-Standby Cutover & Vision Sidecar (Pillar 3 · Ch. 03)

This chapter is **Part 3 of the Heterogeneous Local LLM & Multimodal Serving series** (following [Ch. 01: Strata MoE Offload on 24 GB VRAM + 250 GiB DDR5](blog-strata-01-moe-offload.html) and [Ch. 02: 262K Context Budgeting, INT8 KV & 4-Token MTP](blog-strata-02-kv-mtp-262k.html)).

In continuous multi-agent operation, `Node-A Primary` (multi-GPU tensor-parallel serving) and `Node-B A5000 Standby` (Strata single-GPU + `250 GiB` DDR5 heterogeneous MoE + `strata-vision` BF16 multimodal sidecar) sit behind one OpenAI-compatible gateway supporting three explicit failover profiles (`flash_primary`, `a5000_primary`, and `dual_262k`). Strict TLS CA verification (never disabling certificate checks) and aligned `300s` proxy timeouts eliminate `HTTP 499` storm cascades during long prefill cutovers.

<figure class="kunling-figure" id="strata-dual-node-hot-standby-figure">
<div class="diagram-scroll-frame"><img src="figures/strata-dual-node-hot-standby.svg" alt="Dual-node hot-standby local LLM serving architecture routing OpenAI-compatible agent requests across Node-A Primary and Node-B A5000 Strata Standby with vision sidecar, strict CA TLS, 300s timeout alignment, and three-layer failover" loading="eager" decoding="async"></div>
<figcaption><strong>Figure — Dual-Node Hot-Standby Cutover &amp; Multimodal Vision Sidecar.</strong> Separating primary multi-GPU serving from single-GPU + 250 GiB DDR5 Strata standby keeps 262K agent sessions alive across maintenance or campus-route blips. <a href="figures/strata-dual-node-hot-standby.svg">Open full-size SVG →</a> · <a href="figures/strata-dual-node-hot-standby.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

Explore the live VRAM/DDR5/MTP budget calculator in the [Multi-System Glass-Box Lab](browser-rag/systems-lab.html).
