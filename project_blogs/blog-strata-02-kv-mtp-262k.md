---
title: "Heterogeneous Local LLM Ch. 02 — 262K Context Budgeting: DeltaNet, INT8 KV & 4-Token MTP"
category: "Systems & Serving"
domain: "long-context-kv-and-mtp"
status: "published"
created: "2026-12-11"
updated: "2026-12-11"
source_type: "multi-chapter-tutorial"
metadata_version: "2"
tags:
  - Strata
  - 262K Context
  - INT8 KV Cache
  - DeltaNet
  - MTP Speculative Decoding
  - Prefix Cache
---

# Heterogeneous Local LLM Ch. 02 — 262K Context Budgeting: DeltaNet, INT8 KV & 4-Token MTP

> **Interactive workbench:** Experiment with context length (`8K` to `262K`), INT8 vs FP16 KV memory, and 4-token MTP acceptance rate in the [Multi-System Glass-Box Lab](browser-rag/systems-lab.html).

Start with a second hardware wall that hits right after your MoE weights fit in memory: **long-context KV cache explosion and decode-latency drag.**

In a multi-turn coding agent session, your prompt quickly grows past `64K` tokens—repo tree, tool schemas, file diffs, and test logs. On a traditional full-attention Transformer with FP16 KV cache, `262,144` tokens can easily consume **`40–80+ GiB` of KV cache alone**, instantly blowing past a `24 GiB` GPU even if the model weights were free! Worse, even if the KV cache fits, single-token autoregressive decode is strictly memory-bandwidth-bound: every generated token has to stream gigabytes of active expert weights for just **one** output token.

Chapter 02 traces the **three exact mechanisms** running live on `Node-B A5000 Standby` that sustain `262,144`-token context and `56.3 / 44.4 tok/s` decode without collapsing VRAM: **(1) Hybrid Gated DeltaNet + sparse attention KV paging**, **(2) INT8 KV quantization (`32K` VRAM resident + `32 GiB` DDR5 prefix cache)**, and **(3) 4-token Multi-Token Prediction (`MTP`) speculative decoding**.

---

## 1. Hybrid DeltaNet + Two-Tier INT8 KV Paging + 4-Token MTP

Read **Figure 1** to trace how a `262K` prompt flows through fixed-state DeltaNet layers, tiered INT8 KV pages, and 4-token MTP verification:

<figure class="kunling-figure" id="strata-kv-mtp-figure">
<div class="diagram-scroll-frame"><img src="figures/strata-deltanet-kv-mtp-262k.svg" alt="Strata 262K context architecture combining fixed-size Gated DeltaNet recurrent state layers, sparse attention INT8 KV cache split between 32K VRAM resident pages and 32 GiB DDR5 conversation prefix cache, and 4-token Multi-Token Prediction speculative drafting achieving 71.4 to 74.1 percent acceptance" loading="eager" decoding="async"></div>
<figcaption><strong>Figure 1 — 262K Context Budgeting: DeltaNet State, Two-Tier INT8 KV, and 4-Token MTP Speculation.</strong> Combining fixed-size recurrent state with INT8 paged attention and 4-token speculative verification converts bandwidth-bound single-token decode into multi-token commits. <a href="figures/strata-deltanet-kv-mtp-262k.svg">Open full-size SVG →</a> · <a href="figures/strata-deltanet-kv-mtp-262k.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

### Exact Context & Speculation Flags on `Node-B A5000 Standby`

```bash
--max-context 262144 \
--kv int8 \
--kv-resident 32768 \
--conversation-cache-mib 32000 \
--conversation-cache-min-tokens 1024 \
--mtp ../model/mtp-rt --spec 4 --spec-min-p 0.5
```

Trace the exact memory and speed math behind each knob:

1. **Gated DeltaNet vs. Full Attention (`O(1)` vs. `O(L)` state):** In hybrid architectures (such as `Qwen3.8` / `Qwen4` where `30` of `40` layers use Gated DeltaNet linear recurrence and only `10` layers use full attention), `75%` of layers hold a **fixed-size recurrent state** that does *not* grow with sequence length `L`. Only the remaining sparse attention layers allocate growing KV pages.
2. **INT8 KV + `32K` VRAM Resident + `32 GiB` DDR5 Prefix Cache:** Quantizing KV tensors from FP16 to **`INT8`** cuts KV memory in half immediately. Keeping the hottest `32,768` KV tokens resident in VRAM while spilling older conversation prefix pages (`>= 1,024` tokens) into a `32 GiB` pinned host DDR5 prefix cache achieved **`99.47%` KV VRAM hit rate** across real multi-turn agent sessions—and avoided re-prefilling static system/tool prefixes!
3. **4-Token Multi-Token Prediction (`--spec 4 --spec-min-p 0.5`):** Instead of running a separate smaller draft model, MTP uses lightweight built-in draft heads (`IQ4_NL` / `Q8_0`) to propose `4` candidate tokens ahead and verifies all `4` in **one** target forward pass! On our live workload, MTP achieved **`74.1%` acceptance rate (non-thinking)** and **`71.4%` acceptance rate (thinking)**—amortizing the cost of streaming cold DDR5 experts across ~`3` committed tokens per pass!

---

## 2. Worked Trade-Off Table: Where Each Knob Pays Off (and Where It Hurts)

| Mechanism | Concrete Setting | Measured Gain on `Node-B` | Failure Mode / Ceiling to Watch |
| :--- | :--- | :--- | :--- |
| **INT8 KV quantization** | `--kv int8` | `2×` KV memory reduction vs. FP16 | Extreme needle-in-a-haystack precision at `1M` ctx still needs NIAH regression checks |
| **Two-tier KV + Prefix Cache** | `--kv-resident 32768` + `32 GiB` RAM | `99.47%` VRAM KV hit rate; instant multi-turn prefix reuse | If your harness mutates timestamps inside `messages[0]`, prefix cache hit rate drops to `0%`! |
| **4-Token MTP Speculation** | `--spec 4 --spec-min-p 0.5` | `74.1%` / `71.4%` acceptance -> `56.3` / `44.4 tok/s` | High-temperature creative sampling (`temp > 0.9`) drops acceptance rate; best on code/JSON/structured reasoning |
| **`parallel = 1` Long Prefill** | `160K` single-request prefill | `100%` NIAH accuracy verified | **Head-of-line blocking:** a single `160K` prefill stalls queued short requests for `~57s` unless chunked prefill or a dedicated primary node handles bursts |

---

## 3. Honest Boundary & Unseen Diagnostic Self-Check (`学习观`)

**Honest boundary:** `--conversation-cache-mib 32000` only accelerates multi-turn sessions when the client harness keeps the leading prompt bytes **byte-for-byte identical** across turns. Inserting a changing `"Current time: 14:22:07"` or shuffling tool definitions at the top of `messages[0]` invalidates the entire prefix cache every single turn—turning a `0.4s` cached turn back into a `25s` full prefill.

> **Unseen transfer check:** An agent developer turns on Strata's `32 GiB` conversation prefix cache and `4-token MTP`, but notices two regressions in production: (a) every turn still takes `18 seconds` to start generating (`0%` prefix cache hits), and (b) their assistant's JSON tool calls fail because `max_tokens = 128` gets completely consumed by `reasoning_content`, leaving `content = ""`.
> 1. What is the most likely client-side prompt bug causing `0%` prefix-cache hits?
> 2. Why did `max_tokens = 128` return an empty `content` string even though the model generated 128 tokens?
>
> *Check yourself:* (1) Mutating dynamic state (such as wall-clock timestamps, random request IDs, or unsorted MCP tool arrays) inside the leading system prompt invalidates the prefix hash; move dynamic `Runtime Context` to the *tail* of the conversation. (2) In thinking/reasoning models, `max_tokens` caps `reasoning_content + content` combined—setting a tiny `128`-token budget lets internal reasoning consume every token before the final answer begins.
