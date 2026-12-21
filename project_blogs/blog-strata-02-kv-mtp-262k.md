---
title: "Strata: How much memory does a longer prompt need?"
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

<a id="heterogeneous-local-llm-ch-02-262k-context-budgeting-deltanet-int8-kv-4-token-mtp"></a>

# Strata context: How much memory does a longer prompt need?

Identical model weights serve a short prompt cleanly yet exhaust GPU memory at `262k` tokens. Weights stay constant — the **key-value (KV) attention cache** grows linearly with sequence length.

Budget three knobs independently: **KV precision** (VRAM), **prefix reuse** (TTFT), and **speculative MTP** (decode speed).

<a id="1-hybrid-deltanet-two-tier-int8-kv-paging-4-token-mtp"></a>

## 1. Visual Walkthrough: Hybrid State, INT8 KV & 4-Token MTP

Top row contrasts fixed-size DeltaNet recurrent state with linear attention KV growth; bottom row traces 4 speculative draft tokens through verification.

<figure class="kunling-figure" id="strata-kv-mtp-figure">
<div class="diagram-scroll-frame"><img src="figures/strata-deltanet-kv-mtp-262k.svg" alt="Illustrative design combining recurrent and attention state, two memory tiers, and candidate-token verification." loading="eager" decoding="async"></div>
<figcaption><strong>Figure 1 — Hybrid State, Two-Tier KV &amp; MTP.</strong> Top row budgets 32K vs. 262K attention cache; bottom row shows prefix-only acceptance of 4 draft tokens. <a href="figures/strata-deltanet-kv-mtp-262k.svg">SVG →</a> · <a href="figures/strata-deltanet-kv-mtp-262k.drawio">Draw.io →</a></figcaption>
</figure>

<a id="exact-context-speculation-flags-on-node-b-a5000-standby"></a>

## 2. KV Cache Math & Knob Trade-Offs

For full-attention layers only (`16` layers, `8` KV heads, `128` width = `32,768` elements/token), raw KV payload bytes are:

<div class="math-formula"><code>KV = L_attn × Tokens × H_kv × D_head × 2 × Bytes → 32K: 1 GiB (INT8) / 2 GiB (FP16) · 262K: 8 GiB / 16 GiB</code></div>

<a id="2-worked-trade-off-table-where-each-knob-pays-off-and-where-it-hurts"></a>

| Knob | What It Changes | Metric to Verify |
| :--- | :--- | :--- |
| **INT8 KV** | Halves bytes/element | Allocated VRAM + long-context accuracy |
| **Prefix Cache** | Skips unchanged prompt tokens | Reused tokens + cold vs. warm TTFT |
| **4-Token MTP** | Consecutive tokens committed/step | Accepted-prefix length + total wall time |
| **Long Prefill** | Input compute before token 1 | TTFT + concurrent queue wait |

MTP commits strictly by **prefix**: if draft tokens 1–2 pass and token 3 fails, only **2 tokens** commit even if token 4 looks right alone.

## How Strata budgets memory for longer prompts {#3-applied-in-my-project}

In **Heterogeneous Strata Serving**, applying KV math only to attention layers (leaving recurrent DeltaNet state fixed) fits `262k` prompts alongside hot experts in 24 GiB VRAM. Explore knobs in the [Systems Lab](browser-rag/systems-lab.html#sl-cell-strata), revisit [Ch. 01 · MoE Offload](blog-strata-01-moe-offload.html), or continue to [Ch. 03 · Cutover](qwen-serving-cutover.html).

*Scope & attribution:* Joint serving work with Yingda Yu at Spartina Technology; the 16-layer KV math and lab sliders are teaching formulas excluding scales and runtime workspace.

<a id="3-honest-boundary-unseen-diagnostic-self-check"></a>

## Check yourself {#4-quick-unseen-self-check}

Two turns share identical history except for a changing UTC timestamp on line 1, yet turn 2 has cold TTFT. Separately, 4-token MTP fails often at position 1. What do you check?

<details>
<summary>Check yourself</summary>
<p>Inspect serialized prompt bytes and reused-token counts: a changing line-1 timestamp invalidates prefix matching from token 1 onward. For MTP, track accepted-prefix length and combined draft-plus-verify time — frequent position-1 rejects add overhead without committing extra tokens.</p>
</details>
