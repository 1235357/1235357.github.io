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

A Mixture-of-Experts (MoE) file can be 6× larger than a 24 GiB GPU, yet each token activates only a few experts. Loading succeeds, but decode stalls whenever weights spill to NVMe or thrash PCIe.

Separate **capacity** (weights + KV fit in VRAM + RAM) from **locality** (frequently routed experts stay pinned on GPU).

<a id="1-the-physics-of-moe-memory-why-only-active-hot-experts-need-vram"></a>

## 1. Visual Walkthrough: Three Memory Tiers

Read left to right: hot experts and KV state live in 24 GiB VRAM, cold experts sit in host DDR5, and NVMe holds cold shards.

<figure class="kunling-figure" id="strata-moe-offload-figure">
<div class="diagram-scroll-frame"><img src="figures/strata-moe-vram-ddr5-offload.svg" alt="Illustrative offload layout with frequently used experts in GPU memory, other weights in host memory, and original model files on disk." loading="eager" decoding="async"></div>
<figcaption><strong>Figure 1 — MoE Offload Tiers.</strong> Hot experts stay in VRAM while cold experts sit in DDR5; bottom row separates static capacity from decode timing. <a href="figures/strata-moe-vram-ddr5-offload.svg">SVG →</a> · <a href="figures/strata-moe-vram-ddr5-offload.drawio">Draw.io →</a></figcaption>
</figure>

<a id="exact-production-strata-flags-observed-on-node-b-a5000-standby"></a>

## 2. Capacity Math & Bottleneck Table

Convert decimal disk sizes (`GB`) to binary memory (`GiB`) before budgeting OS, workspace, and KV headroom:

<div class="math-formula"><code>163.3 GB × 10⁹ ÷ 2³⁰ ≈ 152.1 GiB &gt; 24 GiB VRAM + 128 GiB RAM (0 GiB headroom)</code></div>

<a id="2-measured-throughput-comparison-hchart-exact-trade-offs"></a>

| Decode Telemetry | Root Bottleneck |
| :--- | :--- |
| VRAM full before token 1 | Weights + workspace + KV exhaust GPU pool |
| Disk reads & major faults spike | Evicted shards re-reading from NVMe |
| Quiet disk, slow decode | DDR5 bandwidth, CPU work, or PCIe copies |
| Hit rate drops on new prompt | Routing distribution shifted; re-pin benchmark |

## Where Strata stores the weights {#3-applied-in-my-project}

In **Heterogeneous Strata Serving**, a 24 GiB RTX A5000 standby pairs with 250 GiB DDR5 so hot experts stay on GPU and cold experts stay off disk. Test residency interactively in the [Systems Lab](browser-rag/systems-lab.html#sl-cell-strata), then read [Ch. 02 · KV & MTP](blog-strata-02-kv-mtp-262k.html) or the [Systems Brief](projects/heterogeneous-systems.html).

*Scope & attribution:* Joint serving work with Yingda Yu at Spartina Technology; the 163.3 GB example and browser lab bars are formulaic illustrations, not measured engine benchmarks.

<a id="3-honest-boundary-unseen-diagnostic-self-check"></a>

## Check yourself {#4-quick-unseen-self-check}

A workstation finishes loading an MoE model, yet disk reads spike on every generation run while VRAM sits near 100%. Will swapping experts more aggressively fix decode speed?

<details>
<summary>Check yourself</summary>
<p>No. First confirm the disk reads belong to the inference process past initial load. Faster swapping cannot create missing RAM/VRAM capacity; shrink the working set (lower context/KV or smaller quant) or add memory before tuning swap policy.</p>
</details>
