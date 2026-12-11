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

The Strata service host has a 24 GiB RTX A5000. A model file that is several times larger raises two questions: where can the weights fit, and which ones must the system read quickly to generate the next token? Treat those as separate checks before comparing inference engines.

> Capacity tells you whether the model can load. A decode trace tells you whether its working set can stay close to the processor.

<a id="1-the-physics-of-moe-memory-why-only-active-hot-experts-need-vram"></a>

## Follow one token through the memory tiers

A mixture-of-experts model routes a token to a subset of its expert blocks. Inactive experts still need storage for use by later tokens. If a small set of experts is repeatedly active, placing that set on the GPU can reduce transfers or CPU work. The savings depend on the observed routing pattern and the runtime's placement strategy.

Read the top row from device memory to host memory and storage. Then match each measurement below to what could slow generation.

<figure class="kunling-figure" id="strata-moe-offload-figure">
<div class="diagram-scroll-frame"><img src="figures/strata-moe-vram-ddr5-offload.svg" alt="Illustrative offload layout with frequently used experts in GPU memory, other weights in host memory, and original model files on disk." loading="eager" decoding="async"></div>
<figcaption><strong>Figure 1.</strong> A planning sketch for distributing weights and runtime state across memory tiers. The bottom row separates a capacity check from a timed decode. <a href="figures/strata-moe-vram-ddr5-offload.svg">Open full-size SVG</a> · <a href="figures/strata-moe-vram-ddr5-offload.drawio">Editable Draw.io source</a></figcaption>
</figure>

<a id="exact-production-strata-flags-observed-on-node-b-a5000-standby"></a>

### Check capacity before tuning expert placement

Suppose a hypothetical quantized file occupies **163.3 GB** on disk. Converting decimal bytes to binary units gives 163.3 × 10⁹ ÷ 2³⁰ ≈ **152.1 GiB**. A GPU with 24 GiB and a host with 128 GiB have 152 GiB of nominal capacity across both pools. If this example needs all its file bytes resident, that sum already leaves no headroom for the operating system, intermediate tensors, or attention state. File size alone does not predict actual resident memory, and each tier has its own usable capacity.

<a id="2-measured-throughput-comparison-hchart-exact-trade-offs"></a>

## Find the bottleneck before reporting tokens per second

| Observation during a controlled decode | What it helps distinguish |
| --- | --- |
| GPU memory is nearly full before the first token | Weights, attention state, and workspace may already exhaust the available device budget. |
| Disk reads and major faults rise during decode | Check whether file-backed weights are being fetched during generation. Compare to the initial load and rule out unrelated I/O. |
| Disk stays quiet but generation slows | Look at host-memory pressure, CPU work, and device transfers before changing expert placement. |
| A new prompt changes which experts are selected | One prompt’s hit rate does not characterize a different workload or concurrency level. |

A fair engine comparison pins the model and quantization, input and output lengths, batch and concurrency, cache state, and hardware. Record prefill time and steady decode separately. The [systems lab](browser-rag/systems-lab.html#sl-cell-strata) lets you change modeled residency inputs in the browser. Its throughput bars come from a formula, so they illustrate sensitivity to assumptions.

<a id="3-honest-boundary-unseen-diagnostic-self-check"></a>

## Try a different workstation

A workstation completes model loading but begins reading from disk on each generation run. Its device memory is close to full. Would making the expert placement logic swap weights more often resolve the problem?

<details>
<summary>Check yourself</summary>
<p>Start by confirming the disk reads come from the model process and persist beyond initial load. Faster swaps do not create capacity. If the trace confirms that the working set repeatedly falls out of available memory, reduce the working set or change the memory budget before tuning how frequently weights move.</p>
</details>

[Continue to the long-context memory budget](blog-strata-02-kv-mtp-262k.html)
