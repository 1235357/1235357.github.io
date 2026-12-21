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

Your local model answers a two-page question cleanly without touching disk, then crashes out of GPU memory the moment someone pastes a `262,000`-token log bundle. The model weights did not grow by a single byte—what exploded is the **key-value (KV) attention cache**, the scratchpad that stores past attention states for every token in the prompt.

Keeping long prompts inside a 24 GiB graphics card means budgeting three independent levers instead of treating "long-context speed" as one setting: **KV precision** (memory footprint), **prefix reuse** (time to first token, or TTFT), and **multi-token prediction (MTP)** speculative decoding (output speed per step).

<a id="1-hybrid-deltanet-two-tier-int8-kv-paging-4-token-mtp"></a>

## Fixed recurrent state, growing attention cache, and draft verification {#1-visual-walkthrough-hybrid-state-int8-kv-4-token-mtp}

Hybrid architectures cut that linear memory bill by replacing some attention layers with fixed-size recurrent layers such as DeltaNet. Read the top row of Figure 1 to see the split: recurrent state stays constant regardless of prompt length, while full-attention layers still scale linearly from `32K` to `262K` tokens and benefit from 8-bit integer (INT8) KV quantization and two-tier paging. The bottom row traces 4-token MTP: a lightweight head drafts four candidate tokens in parallel, and the target model verifies them in one forward pass, committing only the unbroken matching prefix.

<figure class="kunling-figure" id="strata-kv-mtp-figure">
<div class="diagram-scroll-frame"><img src="figures/strata-deltanet-kv-mtp-262k.svg" alt="Illustrative design combining recurrent and attention state, two memory tiers, and candidate-token verification." loading="eager" decoding="async"></div>
<figcaption><strong>Figure 1 — Hybrid state, two-tier KV cache, and 4-token MTP.</strong> The top row budgets 32K vs. 262K attention cache; the bottom row shows prefix-only acceptance across four draft tokens. <a href="figures/strata-deltanet-kv-mtp-262k.svg">SVG →</a> · <a href="figures/strata-deltanet-kv-mtp-262k.drawio">Draw.io →</a></figcaption>
</figure>

<a id="exact-context-speculation-flags-on-node-b-a5000-standby"></a>

## Budget the attention cache and verify every speedup knob {#2-kv-cache-math-knob-trade-offs}

For full-attention layers only (`16` layers, `8` KV heads, `128` width = `32,768` elements per token across keys and values), the raw KV payload scales directly with precision and sequence length:

<div class="math-formula"><code>KV = L_attn × Tokens × H_kv × D_head × 2 × Bytes → 32K: 1 GiB (INT8) / 2 GiB (FP16) · 262K: 8 GiB / 16 GiB</code></div>

You can check that arithmetic—and the prefix-only acceptance rule for MTP—locally in six lines of Python:

```python
def kv_gib(tokens: int, bytes_per_elem: int, layers: int = 16, heads: int = 8, dim: int = 128) -> float:
    return (layers * tokens * heads * dim * 2 * bytes_per_elem) / (1024 ** 3)

def accepted_prefix(matches: list[bool]) -> int:
    return matches.index(False) if False in matches else len(matches)

# kv_gib(262_144, 1) == 8.0 GiB (INT8) vs 16.0 GiB (FP16); accepted_prefix([True, True, False, True]) == 2
```

Because MTP commits strictly by prefix, draft tokens 1–2 passing and token 3 failing commits only **2 tokens** even if token 4 happens to match on its own. Track each knob against the metric it actually moves:

<a id="2-worked-trade-off-table-where-each-knob-pays-off-and-where-it-hurts"></a>

| Knob | What It Changes | Metric to Verify |
| :--- | :--- | :--- |
| **INT8 KV** | Halves bytes/element | Allocated VRAM + long-context accuracy |
| **Prefix Cache** | Skips unchanged prompt tokens | Reused tokens + cold vs. warm TTFT |
| **4-Token MTP** | Consecutive tokens committed/step | Accepted-prefix length + total wall time |
| **Long Prefill** | Input compute before token 1 | TTFT + concurrent queue wait |

## How Strata budgets memory for longer prompts {#3-applied-in-my-project}

In the **Heterogeneous Strata Serving** work with Yingda Yu at Spartina Technology, isolating KV growth to the full-attention layers (while recurrent DeltaNet state stays flat) leaves enough room in 24 GiB VRAM for `262k` prompts alongside hot experts. The 16-layer calculation above and the sliders in the [Systems Lab](browser-rag/systems-lab.html#sl-cell-strata) are teaching formulas that omit quantization scales and runtime workspace. For weight placement across VRAM and DDR5, see [Chapter 1](blog-strata-01-moe-offload.html); for verifying loaded checkpoints and mixed-traffic queues during a cutover, continue to [Chapter 3](qwen-serving-cutover.html).

<a id="3-honest-boundary-unseen-diagnostic-self-check"></a>

## Why did turn two lose its warm prefix cache? {#4-quick-unseen-self-check}

Two chat turns share identical history except for a changing UTC timestamp on line 1, yet turn 2 pays full cold TTFT. Separately, 4-token MTP fails frequently at position 1. What do you inspect first?

<details>
<summary>Check yourself</summary>
<p>Inspect serialized prompt bytes and reused-token counts: a changing line-1 timestamp invalidates prefix matching from token 1 onward. For MTP, track accepted-prefix length and combined draft-plus-verify time — frequent position-1 rejects add overhead without committing extra tokens.</p>
</details>
