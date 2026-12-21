---
title: "Strata: Where should the model weights live?"
category: "Systems & Serving"
domain: "heterogeneous-moe-serving"
status: "published"
created: "2026-12-11"
updated: "2026-12-11"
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

You finish loading a `163.3 GB` language model on a workstation with a 24 GiB graphics card and 128 GiB of system memory. Startup prints no error, yet the moment you send a prompt the solid-state drive light pins solid and tokens crawl out one at a time.

Why did the model fit on disk and load without crashing, yet stall during generation? Modern Mixture-of-Experts (MoE) models pack dozens of specialized sub-networks ("experts") into one giant file while activating only a small slice of them for each token. If total model weights plus the prompt's key-value (KV) attention cache exceed combined graphics memory (VRAM) and host RAM (DDR5), the operating system evicts cold weight shards back to NVMe disk and reloads them across the bus on every step.

To debug that stall, separate **capacity** (whether weights, workspace, and KV fit inside VRAM + RAM with zero disk paging) from **locality** (whether the experts routed most often stay pinned on the GPU instead of crossing PCIe from host RAM).

<a id="1-the-physics-of-moe-memory-why-only-active-hot-experts-need-vram"></a>

## Three memory tiers: GPU, host RAM, and disk {#1-visual-walkthrough-three-memory-tiers}

Read Figure 1 from left to right. Frequently routed "hot" experts and the active KV attention cache sit in 24 GiB GPU VRAM for fast reads; rarely used "cold" experts stay resident in host DDR5 RAM; the NVMe drive holds the source shards at rest and should go completely quiet once loading completes. The bottom strip separates that static residency check from per-token decode timing.

<figure class="kunling-figure" id="strata-moe-offload-figure">
<div class="diagram-scroll-frame"><img src="figures/strata-moe-vram-ddr5-offload.svg" alt="Illustrative offload layout with frequently used experts in GPU memory, other weights in host memory, and original model files on disk." loading="eager" decoding="async"></div>
<figcaption><strong>Figure 1 — MoE offload tiers.</strong> Hot experts stay in GPU VRAM while cold experts remain in host DDR5; the bottom strip separates static memory capacity from decode timing. <a href="figures/strata-moe-vram-ddr5-offload.svg">SVG →</a> · <a href="figures/strata-moe-vram-ddr5-offload.drawio">Draw.io →</a></figcaption>
</figure>

<a id="exact-production-strata-flags-observed-on-node-b-a5000-standby"></a>

## Check binary capacity before tuning offload {#2-capacity-math-bottleneck-table}

Before touching a single swap flag, convert decimal file sizes (`GB`, powers of 10) into binary memory (`GiB`, powers of 2) and leave headroom for the operating system, runtime workspace, and KV cache:

<div class="math-formula"><code>163.3 GB × 10⁹ ÷ 2³⁰ ≈ 152.1 GiB &gt; 24 GiB VRAM + 128 GiB RAM (0 GiB headroom)</code></div>

You can verify whether a host has real headroom with four lines of Python before booting a server:

```python
def headroom_gib(file_gb: float, vram_gib: float, ram_gib: float, overhead_gib: float = 16.0) -> float:
    weights_gib = file_gb * 1e9 / (1024 ** 3)
    return round((vram_gib + ram_gib) - (weights_gib + overhead_gib), 2)

# 128 GiB host -> -16.08 GiB (spills to NVMe); 250 GiB DDR5 host -> +105.92 GiB
```

Once capacity clears zero, match what your telemetry shows to the actual bottleneck:

<a id="2-measured-throughput-comparison-hchart-exact-trade-offs"></a>

| Decode Telemetry | Root Bottleneck |
| :--- | :--- |
| VRAM full before token 1 | Weights + workspace + KV exhaust GPU pool |
| Disk reads & major faults spike | Evicted shards re-reading from NVMe |
| Quiet disk, slow decode | DDR5 bandwidth, CPU work, or PCIe copies |
| Hit rate drops on new prompt | Routing distribution shifted; re-pin benchmark |

## Where Strata stores the weights {#3-applied-in-my-project}

In the **Heterogeneous Strata Serving** deployment built with Yingda Yu at Spartina Technology, pairing a 24 GiB RTX A5000 standby card with 250 GiB of host DDR5 keeps hot experts on the GPU and cold experts off disk. The `163.3 GB` calculation above and the interactive sliders in the [Systems Lab](browser-rag/systems-lab.html#sl-cell-strata) are formulaic illustrations rather than measured engine benchmarks. Next, [Chapter 2](blog-strata-02-kv-mtp-262k.html) budgets how prompt length eats into that GPU headroom, and the [Systems Brief](projects/heterogeneous-systems.html) summarizes the full two-node setup.

<a id="3-honest-boundary-unseen-diagnostic-self-check"></a>

## Will faster expert swapping fix a disk-bound model? {#4-quick-unseen-self-check}

A workstation finishes loading an MoE model, yet disk reads spike on every generation run while VRAM sits near 100%. Will swapping experts more aggressively fix decode speed?

<details>
<summary>Check yourself</summary>
<p>No. First confirm the disk reads belong to the inference process past initial load. Faster swapping cannot create missing RAM/VRAM capacity; shrink the working set (lower context/KV or smaller quant) or add memory before tuning swap policy.</p>
</details>
