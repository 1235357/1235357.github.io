---
title: "Strata: How much memory does a longer prompt need?"
category: "Systems & Serving"
domain: "long-context-kv-and-mtp"
status: "published"
created: "2026-12-11"
updated: "2026-12-21"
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

You paste a long log into a chat and ask which request failed. Then you ask for the line number. Why might you wait almost as long for the second answer when you added only a few words?

The server has already processed the log once. Whether it can reuse that work depends on what it kept in memory and how much of the next request matches the first one. Start with the memory bill.

<a id="1-hybrid-deltanet-two-tier-int8-kv-paging-4-token-mtp"></a>

## Fixed recurrent state, growing attention cache, and draft verification {#1-visual-walkthrough-hybrid-state-int8-kv-4-token-mtp}

As the model reads a token, a full-attention layer saves two arrays, a key and a value. Later tokens use them to look back at the log. Together those arrays form the KV cache. Twice as many tokens means twice as much raw cache for these layers.

A recurrent layer such as DeltaNet updates a fixed-size state as it reads. In the top row of Figure 1, follow the part that grows. Save the bottom row for when the model starts writing.

<figure class="kunling-figure" id="strata-kv-mtp-figure">
<div class="diagram-scroll-frame"><img src="figures/strata-deltanet-kv-mtp-262k.svg" alt="Illustrative design combining recurrent and attention state, two memory tiers, and candidate-token verification." loading="eager" decoding="async"></div>
<figcaption><strong>Figure 1 — Hybrid state, two-tier KV cache, and 4-token MTP.</strong> The top row budgets 32K vs. 262K attention cache; the bottom row shows prefix-only acceptance across four draft tokens. <a href="figures/strata-deltanet-kv-mtp-262k.svg">SVG →</a> · <a href="figures/strata-deltanet-kv-mtp-262k.drawio">Draw.io →</a></figcaption>
</figure>

<a id="exact-context-speculation-flags-on-node-b-a5000-standby"></a>

## Budget the attention cache and verify every speedup knob {#2-kv-cache-math-knob-trade-offs}

Imagine one sequence with 16 full-attention layers. Each layer has 8 groups of keys and values (KV heads), each 128 numbers wide. Counting both arrays gives 16 × 8 × 128 × 2 = 32,768 numbers per token. At one byte each, that’s 32 KiB. At two bytes, it’s 64 KiB.

<div class="math-formula"><code>32,768 tokens × 32 KiB per token = 1 GiB</code></div>

Try an eightfold increase in length. The last line also tests a draft reply where the third word goes wrong.

```python
def kv_gib(tokens: int, bytes_per_elem: int, layers: int = 16, heads: int = 8, dim: int = 128) -> float:
    return (layers * tokens * heads * dim * 2 * bytes_per_elem) / (1024 ** 3)

def accepted_prefix(matches: list[bool]) -> int:
    return matches.index(False) if False in matches else len(matches)

for n in (32_768, 262_144):
    print(n, kv_gib(n, 1), kv_gib(n, 2))
print(accepted_prefix([True, True, False, True]))
```

The two rows give 1 and 2 GiB for the short input, then 8 and 16 GiB for the long one. Those figures count raw INT8 and FP16 arrays. A running server also needs space for bookkeeping, quantization scales and temporary work.

## Why the fourth guess can be right and still get discarded

Suppose a draft proposes four tokens in a simplified example, “request 42 failed yesterday”. The verifier agrees with “request 42” but expects “succeeded”. The guess “yesterday” was made after “failed”. Once that context changes, the verifier has to reconsider what comes next. The function prints 2, the number of consecutive draft tokens accepted. It leaves out any correction supplied by the verifier.

Now separate the time spent reading the log from the time spent generating the answer.

<a id="2-worked-trade-off-table-where-each-knob-pays-off-and-where-it-hurts"></a>

| Knob | What It Changes | Metric to Verify |
| :--- | :--- | :--- |
| **INT8 KV** | Halves bytes/element | Allocated VRAM + long-context accuracy |
| **Prefix reuse** | Skips unchanged prompt tokens | Reused tokens + cold vs. warm time to first token (TTFT) |
| **Multi-token prediction (MTP)** | Consecutive tokens committed/step | Accepted-prefix length + total wall time |
| **Long Prefill** | Input compute before token 1 | TTFT + concurrent queue wait |

## How Strata budgets memory for longer prompts {#3-applied-in-my-project}

For the [Strata setup](projects/heterogeneous-systems.html) I worked on with Yingda Yu at Spartina Technology, the question was how to share a 24 GiB GPU between experts and the cache. The [Systems Lab](browser-rag/systems-lab.html#sl-cell-strata) lets you explore that trade-off with a separate set of assumptions.

Choose 192 expert slots and INT8. Move the context slider from 32K to 262K. The GPU cache stays at 2,368 MiB because the lab assigns only the first 32K to the GPU. The other 230 units cost 230 × 74 MiB, or 16.62 GiB of host memory. The lab uses 74 MiB per K, so its numbers differ from the 16-layer example above.

If you’re trying to reproduce this on a workstation, check the actual cache allocation and whether the request finished. A configured limit alone tells you neither. [Chapter 1](blog-strata-01-moe-offload.html) covers weight placement. [Chapter 3](qwen-serving-cutover.html) follows a request through a server change.

<a id="3-honest-boundary-unseen-diagnostic-self-check"></a>

## Why did turn two lose its warm prefix cache? {#4-quick-unseen-self-check}

Two chat turns share identical history except for a changing UTC timestamp on line 1, yet turn 2 pays full cold TTFT. Separately, 4-token MTP fails frequently at position 1. What do you inspect first?

<details>
<summary>Check yourself</summary>
<p>Inspect serialized prompt bytes and reused-token counts: the first changed token ends the shared prefix in an exact-prefix cache. Try moving the timestamp after the unchanged log and compare time to first token (TTFT) on two otherwise identical runs. For MTP, track accepted-prefix length and combined draft-plus-verify time — frequent position-1 rejects add overhead without committing extra tokens.</p>
</details>
