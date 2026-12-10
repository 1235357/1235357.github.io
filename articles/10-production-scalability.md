---
title: "Scaling RAG for production"
aliases: [Production scalability, heterogeneous Ray Data ingestion, prefix caching]
category: technical-article
domain: financial-rag
status: draft
created: 2026-12-10
updated: 2026-12-10
source_type: implementation-and-primary-documentation
metadata_version: 1
tags: [nu-mscs, type/article, domain/financial-rag, ray, serving, caching]
---

# Scaling RAG for production

> **Scope guardrail:** Architectural patterns follow Anyscale's [Scale RAG for production guide](https://docs.anyscale.com/rag/production-scalability); cluster topology and latency formulas inside the companion scaling calculator represent analytical capacity models rather than audited benchmark throughput claims.

**Question.** Moving from a local PDF prototype to millions of documents and concurrent users flips the bottleneck from model capability to **systems throughput and tail latency**. Where does time actually go — and why do naive single-machine pipelines collapse at both ingestion and serving?

In production RAG, **ingestion bottlenecks on CPU parsing vs. GPU saturation**, while **online generation bottlenecks on Time to First Token (TTFT)** across repetitive long prefill prompts. Solving both cleanly requires separating heterogeneous ingestion actors, decoupling storage commits, routing requests to warm KV prefix caches, and caching defensively against stale qualifiers.

<div class="notebook-callout">
<span><strong>▶ Try this in the Jupyter RAG Notebook:</strong> Vary corpus documents, QPS, KV prefix hit rate, semantic cache hit rate, and FP8 quantization inside <code>In [8]</code>'s Anyscale scaling estimator.</span>
<a href="browser-rag/notebook.html#cell-eval">Open In [8] Eval &amp; Scaling Calculator →</a>
</div>

## Heterogeneous CPU-GPU ingestion pipelines

When a corpus scales from dozens of filings to millions of documents, putting PDF extraction, chunking, embedding inference, and vector DB writes inside a single loop leaves expensive GPUs idle waiting on single-threaded CPU parsing — and loses hours of GPU work whenever a trailing database insert times out.

<figure class="kunling-figure" id="heterogeneous-ingestion-ray-figure">
<div class="diagram-scroll-frame">
<img src="figures/10a-heterogeneous-ingestion-ray.svg" alt="Anyscale Ray Data heterogeneous ingestion diagram showing CPU parsing and UTF-16 chunking workers streaming batches into stateful GPU actor embedding workers, writing immutable Parquet snapshots to object storage before idempotent Vector DB bulk upsert." loading="lazy">
</div>
<figcaption>Figure 1 · Heterogeneous CPU/GPU Ray Data ingestion decoupled cleanly from vector storage via immutable Parquet checkpoints (<a href="https://docs.anyscale.com/rag/production-scalability">Anyscale Production Scalability</a>). <a href="figures/10a-heterogeneous-ingestion-ray.svg">Open full-size SVG →</a> · <a href="figures/10a-heterogeneous-ingestion-ray.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

Following Anyscale's **Ray Data heterogeneous ingestion architecture**:

<div class="gz-callout is-rule">
<p class="gz-callout-title">Architecture Law · Compute-Storage Decoupling</p>
<p>Never couple GPU embedding workers synchronously to live Vector DB upserts inside one loop. Stream CPU PDF parsing into stateful GPU actors, persist immutable <strong>Parquet</strong> checkpoints to object storage, and let an idempotent bulk writer commit index partitions.</p>
</div>

1. **Right-size CPU vs. GPU pools:** Run document decoding, OCR/layout parsing, and chunk splitting across horizontally scaled **CPU workers**, streaming batches continuously into a separate pool of **stateful GPU actor workers** (`batch_size` tuned to saturate VRAM). Stateful actors load model weights once per replica rather than paying model initialization overhead on every batch.
2. **Decouple compute from vector database writes:** Write finished `{chunk_id, text, metadata, embedding}` records to durable intermediate **object storage (`Parquet`)** rather than upserting live during the embedding job. A simpler, idempotent downstream loader ingests Parquet partitions into the Vector DB so transient index timeouts never force recomputing embeddings.
3. **Evaluate Vector DB selection criteria systematically:** Choose managed or self-hosted engines (`Pinecone`, `Weaviate`, `Milvus`, `Qdrant`, `Chroma`, `pgvector`) based on projected 12–24 month vector growth, recall-at-latency guarantees, metadata pre-filtering efficiency (essential for multi-tenant security trimming and fiscal-period isolation), and native **hybrid search (BM25/FTS + dense)** support.

## Prefix caching and multi-level cache design

In online serving, RAG prompts are disproportionately heavy during **prefill** (`system instructions + 5–10 retrieved passages + user question`), making TTFT — not decode throughput — the dominant latency tax.

<figure class="kunling-figure" id="serving-prefix-multilevel-cache-figure">
<div class="diagram-scroll-frame">
<img src="figures/10b-serving-prefix-multilevel-cache.svg" alt="Ray Serve LLM serving and caching architecture showing semantic/embedding cache lookup, PrefixCacheAffinityRouter steering matching static prompt prefixes to warm vLLM KV replicas with FP8 weights and speculative decoding, plus versioned cache invalidation." loading="lazy">
</div>
<figcaption>Figure 2 · Ray Serve KV prefix affinity routing, multi-level caching (Embedding / Semantic / Generation), and qualifier-safe invalidation. <a href="figures/10b-serving-prefix-multilevel-cache.svg">Open full-size SVG →</a> · <a href="figures/10b-serving-prefix-multilevel-cache.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

### Serve Optimization Stack (Ray Serve LLM + vLLM)

<div class="compare-pair">
<div class="compare-card is-positive">
<span class="compare-badge">Positive Example · Prefix-Aligned + Qualified Cache</span>
<p class="compare-title">Static prompt first + PrefixCacheAffinityRouter + period-keyed cache</p>
<p>Placing shared instructions and reusable context ahead of dynamic user timestamps keeps vLLM KV blocks warm across replicas, while hashing <code>(fiscalPeriod, corpusVersion)</code> stops cross-year cache leaks.</p>
</div>
<div class="compare-card is-negative">
<span class="compare-badge">Negative Example · Prefix-Busting + Cosine-Only Cache</span>
<p class="compare-title">Prepending live timestamps + serving any cosine &gt; 0.95 semantic hit</p>
<p>One changing timestamp byte invalidates the entire prompt prefix cache every request, while unkeyed vector similarity returns stale 2024 trends when asked for 2025.</p>
</div>
</div>

- **Prompt layout for automatic prefix caching:** Place **static instructions and recurring high-frequency reference chunks first**, leaving variable timestamps and the user's question at the **end**. Overlapping prompt prefixes reuse cached KV tensors directly and skip redundant prefill computation.
- **Stateful prefix-aware routing (`PrefixCacheAffinityRouter`):** Stateless round-robin load balancing destroys KV hit rates across multi-replica clusters. `PrefixCacheAffinityRouter` tracks cached prefixes per replica and routes incoming requests to the replica sharing the longest matching prefix.
- **Quantization &amp; n-gram speculative decoding:** Quantized checkpoints (`FP8` / `INT4`) halve KV/weight footprint per GPU; small-lookahead **n-gram speculative decoding (`2–4` tokens)** accelerates repetitive boilerplate outputs (JSON schema keys, citation scaffolds) under near-greedy decoding. Notice how [our local Qwen serving cutover note](qwen-serving-cutover.html) measures loaded memory (`262,144-token configured limit` vs. real TTFT) independently of static parameters.

### Multi-Level Caching &amp; Qualifier-Safe Invalidation

| Cache Layer | Cache Key / Index | Benefit | Critical Guardrail |
| --- | --- | --- | --- |
| **Embedding Cache** | Normalized query text + `corpus_version` | Skips query encoder GPU call on recurring questions | Include model &amp; tokenizer revision in key |
| **Semantic Cache** | Query vector (`cos > 0.95`) + metadata qualifiers | Bypasses full RAG pipeline on identical asks | **Must include dates, versions, &amp; tenant scope** (`2024` ≠ `2025`) |
| **KV Prefix Cache** | Token block prefix hash inside vLLM replica | Slashes long-context prefill TTFT cleanly | Requires sticky affinity routing across replicas |
| **Generation Cache** | Full rendered prompt hash (`prompt_spec + context + version`) | Zero LLM decode cost on repeat identical prompts | Purge via adaptive TTL, webhooks, or versioned keys |

> **Qualifier trap:** Never serve semantic cache hits by vector cosine alone (`> 0.95`). Two queries asking *"Top 10 trends in 2024?"* and *"Top 10 trends in 2025?"* score near `0.99` cosine while demanding distinct answers. Bind version keys (`corpus_version`), explicit fiscal/date qualifiers, and tenant scope directly into every cache lookup, evicting entries cleanly via event-driven CMS webhooks or version-bumped keys.

### Continuous Monitoring with the RAG Triad

Once scaled, log three continuous quality signals alongside P95/TTFT telemetry and automate regressions in CI/CD (e.g., pytest + DeepEval gold baselines):

- **Contextual relevance (Retriever):** Did retrieved chunks contain the evidence needed without burying it in noise?
- **Faithfulness (Generator):** Does the answer stay strictly grounded inside retrieved passages without hallucinating outside facts?
- **Answer relevance (End-to-End):** Did the final response answer the caller's actual question rather than drifting off-topic?

### Checkpoint Before Continuing

- Why does streaming CPU chunking into stateful GPU actors via Ray Data reduce ingestion wall time compared to coupled loops — and why write Parquet before Vector DB upsert?
- What prompt-ordering mistake prevents vLLM automatic prefix caching from triggering even with identical system instructions?
- Why can an unchecked semantic cache (`cosine > 0.95`) silently serve wrong-year answers unless qualifiers and corpus version keys are enforced?

<div class="gz-callout is-verify">
<p class="gz-callout-title">Unseen-Case Self-Check (Predict Before Inspecting)</p>
<p>A team deploys 4 vLLM replicas behind round-robin load balancing and places <code>Current timestamp: 2026-12-10T04:12:00Z</code> on line 1 of the system prompt. They notice Time to First Token (TTFT) stays nearly unchanged despite enabling vLLM Automatic Prefix Caching (APC).</p>
<p><strong>Question:</strong> Name both root causes killing KV prefix reuse here, and state the two fixes required in prompt ordering and request routing.</p>
</div>

<details class="chapter-note">
<summary>Check your prediction: APC prefix busting + stateless routing</summary>
<p>(1) Putting a per-second variable timestamp on line 1 busts the token prefix hash from token index <code>0</code> onward, preventing APC block matches; move dynamic variables and the user question to the <strong>end</strong> of the prompt. (2) Round-robin routing scatters identical follow-up requests to cold replicas; replace it with <code>PrefixCacheAffinityRouter</code> (routing by longest cached token prefix).</p>
</details>
