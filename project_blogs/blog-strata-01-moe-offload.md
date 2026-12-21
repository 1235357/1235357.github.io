---
title: "Strata: Where should the model weights live?"
category: "Systems & Serving"
domain: "heterogeneous-moe-serving"
status: "published"
created: "2026-12-11"
updated: "2026-12-21"
source_type: "multi-chapter-tutorial"
metadata_version: "2"
tags:
  - Strata
  - MoE Offload
  - Heterogeneous Inference
  - RTX A5000
  - DDR5
  - Qwen
---

<a id="heterogeneous-local-llm-ch-01-strata-moe-offload-on-24-gb-vram-250-gib-ddr5"></a>

# Strata offload: Where should the model weights live?

Would you buy more RAM for a workstation with a 24 GiB graphics card and 128 GiB of system memory? The model file is 163.3 GB. Before spending anything, I want to know how much of that file needs to stay in memory while the model writes a reply.

A mixture-of-experts (MoE) model chooses a few groups of weights, called experts, for each token. The next token can use a different group. That makes it tempting to count only the experts active right now. But where will the next group come from?

Try two estimates. First, budget enough memory to keep all the weights off disk after loading. Then check the smaller set of data that has to fit on the graphics card at the same time.

<a id="1-the-physics-of-moe-memory-why-only-active-hot-experts-need-vram"></a>

## Three memory tiers: GPU, host RAM, and disk {#1-visual-walkthrough-three-memory-tiers}

Follow one expert through Figure 1. It starts in a file on the SSD. The server can keep it in system RAM or give it a slot on the GPU if the model calls it often. Each extra slot takes space that the GPU could use to remember earlier tokens. That memory is called the key-value (KV) cache.

<figure class="kunling-figure" id="strata-moe-offload-figure">
<div class="diagram-scroll-frame"><img src="figures/strata-moe-vram-ddr5-offload.svg" alt="Illustrative offload layout with frequently used experts in GPU memory, other weights in host memory, and original model files on disk." loading="eager" decoding="async"></div>
<figcaption><strong>Figure 1 — MoE offload tiers.</strong> Hot experts stay in GPU VRAM while cold experts remain in host DDR5; the bottom strip separates static memory capacity from decode timing. <a href="figures/strata-moe-vram-ddr5-offload.svg">SVG →</a> · <a href="figures/strata-moe-vram-ddr5-offload.drawio">Draw.io →</a></figcaption>
</figure>

<a id="exact-production-strata-flags-observed-on-node-b-a5000-standby"></a>

## Check binary capacity before tuning offload {#2-capacity-math-bottleneck-table}

The file size uses decimal gigabytes. The memory figures use binary gibibytes. For this exercise, assume the weights occupy exactly as many bytes in memory as they do on disk.

<div class="math-formula"><code>163.3 GB × 10⁹ ÷ 2³⁰ ≈ 152.085 GiB</code></div>

We have 152 GiB in total. The weights alone put us about 87 MiB over budget. Now reserve another 16 GiB for the operating system, runtime and cache. Try the same calculation with 250 GiB of host memory.

```python
weights = 163.3 * 10**9 / 2**30
for host in (128, 250):
    free = host + 24 - weights - 16
    print(host, round(free, 2))
```

The smaller machine comes up 16.08 GiB short. The larger one has 105.92 GiB left in this estimate. Adding the two memory pools gives an optimistic upper bound. A GPU allocation can still fail even when the host has plenty of space.

## Can we afford another 64 experts on the GPU?

Open the [Systems Lab](browser-rag/systems-lab.html#sl-cell-strata). Keep the context at 262K and the cache at INT8. Start a fresh budget here. The simulator keeps 32K of that cache on the GPU and 16.62 GiB in host RAM. The host cache alone exceeds our earlier 16 GiB placeholder. Each expert slot costs 62 MiB.

| GPU allocation | 192 slots | 256 slots |
| --- | ---: | ---: |
| Base weights | 6,420 MiB | 6,420 MiB |
| Expert slots | 11,904 MiB | 15,872 MiB |
| Cache (32 × 74 MiB) | 2,368 MiB | 2,368 MiB |
| Runtime overhead | 880 MiB | 880 MiB |
| Total | 21,572 MiB | 25,540 MiB |

The lab gives the GPU 24,564 MiB. At 192 slots we have 2,992 MiB to spare. The extra 64 slots cost 3,968 MiB. We’re short by 976 MiB, even on the larger host. Try 240 slots. The slider moves in steps of 16. On paper, would even one more slot fit?

<a id="2-measured-throughput-comparison-hchart-exact-trade-offs"></a>

## What would I check on a slow machine?

Run the same prompt twice. Record the time to the first token separately from the time between later tokens. Watch the process serving the model during that second interval.

| What you see | What to check next |
| --- | --- |
| GPU allocation fails before the first token | Reduce the slot count while keeping the prompt fixed. |
| Disk reads continue during generation | Check which files the process reads and whether major page faults rise at the same time. |
| Disk stays quiet but tokens arrive slowly | Compare CPU activity, host memory bandwidth and transfers to the GPU. |
| A different prompt lowers the expert cache hit rate | Compare which experts the two prompts select. |

## Where Strata stores the weights {#3-applied-in-my-project}

At Spartina Technology, Yingda Yu and I worked on [Strata’s two-node setup](projects/heterogeneous-systems.html). The standby machine paired a 24 GiB RTX A5000 with 250 GiB of host DDR5. That pairing motivated the first estimate. The slot sizes and cache costs in the second calculation come from the browser simulator. To find out which layout generates tokens faster on the workstation, we’d have to time both runs.

At 240 slots the simulator uses 24,548 MiB. Only 16 MiB remain. Slot 241 would exceed the budget by 46 MiB. [Chapter 2](blog-strata-02-kv-mtp-262k.html) explores what happens when the conversation grows.

<a id="3-honest-boundary-unseen-diagnostic-self-check"></a>

## Will faster expert swapping fix a disk-bound model? {#4-quick-unseen-self-check}

A workstation finishes loading an MoE model, yet disk reads spike on every generation run while VRAM sits near 100%. Will swapping experts more aggressively fix decode speed?

<details>
<summary>Check yourself</summary>
<p>No. First confirm the disk reads belong to the inference process past initial load. Try a smaller model with the same prompt. If repeated reads and long pauses disappear together, investigate how much of the original model stayed in memory.</p>
</details>
