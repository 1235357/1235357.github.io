---
title: "Heterogeneous Local LLM Ch. 01 — Strata MoE Offload on 24 GB VRAM + 250 GiB DDR5"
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

# Heterogeneous Local LLM Ch. 01 — Strata MoE Offload on 24 GB VRAM + 250 GiB DDR5

> **Interactive workbench:** Adjust VRAM budget, hot-expert residency, DDR5 bandwidth, and MTP acceptance live in the [Multi-System Glass-Box Lab](browser-rag/systems-lab.html).

Start with a hardware puzzle that makes most engineers assume a `125B`-class model is impossible on a single workstation GPU.

Suppose your standby inference node (`Node-B A5000 Standby`) has **one `24 GiB` RTX A5000 GPU** and **`250 GiB` of 8-channel host DDR5 RAM**, and you want to serve a **`125B-A6B` Mixture-of-Experts (`Qwen3.8-Flash-Next UD-Q5_K_XL`, `163.3 GB` on disk)**—or a `35B-A3B` MoE—without cloud API latency or campus VPN dropouts.

If you naively load a `163 GB` model onto a `24 GB` GPU using standard layer-split offloading, two disasters happen immediately:
1. **PCIe / disk paging cliff:** Once weights spill past locked host RAM onto a spinning SATA disk (`ROTA = 1`), decode throughput collapses below `2 tok/s` as every token waits on disk seeks.
2. **Static layer split wastes VRAM on cold experts:** Even when weights fit in DDR5 RAM, statically assigning whole transformer layers to CPU forces *all* experts in those layers onto CPU—leaving popular hot experts crawling over DDR5 bandwidth (`~69.1 tok/s` on `Qwen4-35B-A3B` in `llama.cpp` vs. **`228.6 tok/s`** when hot experts stay pinned in VRAM!).

By switching to **Strata's dynamic expert-residency heterogeneous engine** on `Node-B A5000 Standby`, we serve `125B-A6B` `UD-Q5_K_XL` continuously at **`56.3 tok/s` (non-thinking) / `44.4 tok/s` (thinking)** with **`0.0 MB` disk reads during decode** and **`22,229 MiB / 24,564 MiB` steady VRAM**.

---

## 1. The Physics of MoE Memory: Why Only Active & Hot Experts Need VRAM

In a sparse Mixture-of-Experts model, every token activates only a tiny fraction of total parameters (`~6B` active out of `125B` total, or `~3B` out of `35B`), and real coding/agent prompts exhibit **extreme Zipfian expert skew**: a small subset of experts handles the majority of routing hits over any conversation window.

Read **Figure 1** to see how Strata partitions the `163.3 GB` model cleanly across **24 GiB VRAM** and **250 GiB pinned DDR5 RAM**:

<figure class="kunling-figure" id="strata-moe-offload-figure">
<div class="diagram-scroll-frame"><img src="figures/strata-moe-vram-ddr5-offload.svg" alt="Strata heterogeneous MoE memory map splitting a 163.3 GB 125B-A6B model across 24 GiB RTX A5000 VRAM holding attention layers, 3514 adaptive hot experts, and 32K INT8 KV cache versus 250 GiB pinned DDR5 RAM holding 88.87 GiB cold experts, 54.4 GB PLE embeddings, and 32 GiB prefix cache with zero SATA disk paging" loading="eager" decoding="async"></div>
<figcaption><strong>Figure 1 — Heterogeneous MoE Memory Partitioning (24 GiB VRAM + 250 GiB Pinned DDR5 RAM).</strong> Keeping attention weights, hot experts, and active KV in VRAM while pinning cold experts and Per-Layer Embeddings (PLE) in host DDR5 eliminates disk I/O completely. <a href="figures/strata-moe-vram-ddr5-offload.svg">Open full-size SVG →</a> · <a href="figures/strata-moe-vram-ddr5-offload.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

### Exact Production Strata Flags Observed on `Node-B A5000 Standby`

```bash
strata --serve \
  --model Qwen3.8-Flash-Next-UD-Q5_K_XL.gguf \
  --ple-io ram \
  --expert-profile ./data/expert-profile.bin \
  --expert-cache auto --resident-experts \
  --adapt-every 2 --adapt-swaps 192 --adapt-decay 0.92 \
  --vram-reserve-mib 2048
```

Trace what every single flag does in hardware terms:

1. **`--ple-io ram` (`54.4 GB` Per-Layer Embeddings in Host RAM):** PLE lookup tables are accessed sparsely by token ID (tiny bandwidth per token, huge capacity footprint). Pinning them in host DDR5 frees `54+ GB` immediately with zero GPU stall.
2. **`--resident-experts --adapt-every 2 --adapt-swaps 192 --adapt-decay 0.92`:** Strata profiles expert hit frequencies with exponential decay (`0.92`) and swaps up to `192` newly hot experts into the **`3,514`-slot VRAM hot-expert pool** every `2` decode steps, while the remaining `88.87 GiB` of cold experts execute on multi-core Xeon AMX / DDR5 without touching disk.
3. **`--vram-reserve-mib 2048` + `LimitMEMLOCK=infinity`:** Reserves `2 GiB` of VRAM headroom for CUDA workspace spikes (`22,229 / 24,564 MiB` steady usage) and locks host RAM pages so the Linux kernel never pages cold experts back to SATA (`0.0 MB` decode disk reads!).

---

## 2. Measured Throughput Comparison (`hchart` + Exact Trade-Offs)

<div class="hchart" role="region" aria-label="Measured decode throughput comparison">
  <div class="hchart-row"><span class="hchart-label">Strata · Qwen4-35B-A3B (24GB + DDR5)</span><span class="hchart-bar-wrap"><span class="hchart-bar" style="width:100%;background:#002fa7"></span></span><span class="hchart-val">228.6 tok/s</span></div>
  <div class="hchart-row"><span class="hchart-label">llama.cpp · Qwen4-35B-A3B (static split)</span><span class="hchart-bar-wrap"><span class="hchart-bar" style="width:30.2%;background:#737370"></span></span><span class="hchart-val">69.1 tok/s</span></div>
  <div class="hchart-row"><span class="hchart-label">Strata · 125B-A6B Q5_K_XL (non-think)</span><span class="hchart-bar-wrap"><span class="hchart-bar" style="width:24.6%;background:#ff6b35"></span></span><span class="hchart-val">56.3 tok/s</span></div>
  <div class="hchart-row"><span class="hchart-label">Strata · 125B-A6B Q5_K_XL (thinking)</span><span class="hchart-bar-wrap"><span class="hchart-bar" style="width:19.4%;background:#4a6400"></span></span><span class="hchart-val">44.4 tok/s</span></div>
</div>

| Memory Tier | Bytes Pinned | Access Pattern | Why This Tier Fits |
| :--- | :---: | :--- | :--- |
| **RTX A5000 VRAM (`24 GiB`)** | `22.2 GiB` active (`2 GiB` reserve) | Dense attention, `3,514` hot experts, `32K` resident KV | `~768 GB/s` HBM/GDDR6 bandwidth keeps hot-path matrix multiplies fast |
| **8-Channel Host DDR5 (`250 GiB`)** | `88.9 GiB` cold experts + `54.4 GB` PLE + `32 GiB` prefix cache | Sparse cold-expert AMX matmul + KV page streaming | High capacity (`250 GiB`), zero disk seeks, `~200+ GB/s` aggregate memory bandwidth |
| **SATA Storage (`ROTA = 1`)** | `163.3 GB` cold GGUF shards (startup load only) | **`0.0 MB` read during steady decode** | Spinning disk only loads shards once at boot; never touched on the token path |

---

## 3. Honest Boundary & Unseen Diagnostic Self-Check (`学习观`)

**Honest boundary:** Heterogeneous DDR5 offloading excels at **low-concurrency (`batch = 1–2`) interactive agent sessions** where one user needs a `125B`-class model on a single `24 GB` GPU. Under heavy concurrent batching (`batch = 16+`), different requests activate different experts simultaneously, eroding Zipfian hot-expert locality and saturating host DDR5 bandwidth.

> **Unseen transfer check:** A developer copies these exact Strata flags onto a workstation with `1× 24 GB GPU`, `128 GiB DDR5 RAM`, and a `163 GB` GGUF model on an NVMe SSD, without setting `LimitMEMLOCK=infinity`. During generation, decode speed drops from `50 tok/s` to `3.1 tok/s` and `iostat` shows constant `1.8 GB/s` disk reads.
> 1. What physical bottleneck caused the `16×` collapse?
> 2. Can raising `--adapt-swaps` from `192` to `512` fix it? Why or why not?
>
> *Check yourself:* (1) `163 GB` model + KV/prefix cache exceeds `128 GiB` host RAM, forcing the OS to page cold experts from SSD on every decode step! (2) **No** — `--adapt-swaps` only moves experts between VRAM and RAM; it cannot create missing host RAM capacity. You must either use a smaller quant (`Q4_K_M`) that fits strictly inside `128 GiB` RAM + `24 GiB` VRAM or add host DDR5 so steady decode disk I/O returns to `0.0 MB`.
