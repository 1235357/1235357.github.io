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

A request with a short prompt fits on the GPU. A much longer one arrives with the same model weights, but it leaves less room to generate. What grew? Start with the state that attention keeps for earlier tokens. Then ask which parts of the request a prefix cache or speculative decoding could make faster.

> Budget memory, time to the first token, and generation speed separately. Each can improve without the others.

<a id="1-hybrid-deltanet-two-tier-int8-kv-paging-4-token-mtp"></a>

## Trace three mechanisms through a long request

The top row budgets cache for two example prompt lengths. The bottom row follows a four-token draft through verification. The calculation uses assumed model dimensions and excludes runtime buffers.

<figure class="kunling-figure" id="strata-kv-mtp-figure">
<div class="diagram-scroll-frame"><img src="figures/strata-deltanet-kv-mtp-262k.svg" alt="Illustrative design combining recurrent and attention state, two memory tiers, and candidate-token verification." loading="eager" decoding="async"></div>
<figcaption><strong>Figure 1.</strong> Follow the longer prompt to the state it allocates, then follow the draft tokens into verification. The worked examples are specified below. <a href="figures/strata-deltanet-kv-mtp-262k.svg">Open full-size SVG</a> · <a href="figures/strata-deltanet-kv-mtp-262k.drawio">Editable Draw.io source</a></figcaption>
</figure>

<a id="exact-context-speculation-flags-on-node-b-a5000-standby"></a>

### Calculate a cache budget by hand

For one request with a full-history key and value cache, estimated payload bytes equal **attention layers × tokens × KV heads × head width × 2 tensors × bytes per element**. Assume 16 attention layers, eight KV heads, and a head width of 128 elements. At 32,768 tokens, that is 1 GiB if each cache value occupies one byte, or 2 GiB if it occupies two. At 262,144 tokens, the same calculation gives 8 GiB or 16 GiB. These are teaching inputs, excluding metadata, quantization scales, and workspace. Use the actual model and runtime to estimate those costs.

Recurrent layers maintain a state whose size can stay fixed as the sequence grows. Only apply the full-history calculation to layers that maintain that cache. Paying for an attention cache is also different from reusing an earlier request’s prefix. The former affects allocated bytes, while the latter can avoid recomputing tokens that the runtime recognizes as unchanged.

<a id="2-worked-trade-off-table-where-each-knob-pays-off-and-where-it-hurts"></a>

## Measure the effect that each setting can change

| Mechanism | What it changes | What to measure |
| --- | --- | --- |
| Lower-precision KV | Bytes per cache value | Actual allocated memory, then accuracy on a long-context test set. |
| Prefix reuse | Amount of prompt that must be recomputed | Reused tokens and time to first token, compared on cold and warm requests. |
| Speculative decoding | How many consecutive candidate tokens can be accepted per round | Accepted-prefix lengths and total wall-clock cost, including draft and verification work. |
| Longer prefill | Amount of input that must be processed before generation | Time to first token and queue delays on a shared endpoint. |

For a four-token illustrative draft, suppose the verifier accepts the first two positions and rejects the third. The accepted prefix contains **two** draft tokens, even if the fourth would look plausible in isolation. A four-token proposal therefore says nothing on its own about how many tokens commit or how fast they arrive. The [systems lab](browser-rag/systems-lab.html#sl-cell-strata) exposes a modeled acceptance input. Use it to examine the assumptions, then collect a matched trace for a real comparison.

<a id="3-honest-boundary-unseen-diagnostic-self-check"></a>

## Try a cache miss on a second turn

Two requests have identical conversation history except for a changing timestamp near the start. Their time to first token looks like a cold request. Separately, a four-token proposal frequently fails at its first position. What do you check in each case?

<details>
<summary>Check yourself</summary>
<p>Inspect the serialized prefix and the runtime’s measured reused-token count. A timestamp early in the serialized prompt can shorten the matching prefix. For speculation, record the length of the accepted prefix and the combined draft and verification times. Frequent first-position failures can add work without adding accepted draft tokens.</p>
</details>

[Revisit the model-weight budget](blog-strata-01-moe-offload.html)
