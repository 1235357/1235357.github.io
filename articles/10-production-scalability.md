---
title: "Scaling RAG for production"
aliases: [Production scalability, heterogeneous Ray Data ingestion, prefix caching, and vector DBs]
category: technical-article
domain: financial-rag
status: published
created: 2026-12-10
updated: 2026-12-10
source_type: implementation-and-primary-documentation
metadata_version: 2
tags: [nu-mscs, type/article, domain/financial-rag, ray, serving, caching]
---

# Scaling RAG for production

> **Scope guardrail:** Scaling ingestion and inference throughput (Ray Data heterogeneous CPU/GPU pipelines, `PrefixCacheAffinityRouter`, N-gram speculative decoding, and semantic caches) lowers cost and Time to First Token (TTFT); semantic caches must still incorporate date, version, and user-scope qualifiers inside cache keys so stale answers never bleed across fiscal years.

**Question.** Why do single-process RAG prototypes leave expensive GPUs sitting `60–75%` idle during ingestion — and how do **heterogeneous streaming pipelines**, **prefix caching**, and **multi-level caches** cut latency without serving stale data?

In a sequential single-machine loop, expensive GPUs wait idly while CPUs decompress PDFs, split pages, and run OCR; online at serving time, long repeated RAG system prompts recompute identical KV tensors on every request. Anyscale's [Scale RAG for production guide](https://docs.anyscale.com/rag/production-scalability) solves both bottlenecks cleanly using streaming CPU/GPU actor separation, cache-aware routing, speculative decoding, and qualifier-safe caching.

<div class="def-card-swiss">
  <div class="def-meta"><span class="def-kicker">PRODUCTION SCALING · RAY + SERVING</span><strong class="def-term">Decoupled Streaming &amp; Prefix Reuse</strong></div>
  <div class="def-body"><strong>Ingestion scaling</strong> streams CPU PDF parsing continuously into stateful GPU actor pools and persists intermediate Parquet before bulk vector-DB upsert. <strong>Serving scaling</strong> pins static prompt prefixes first, routes requests via <code>PrefixCacheAffinityRouter</code>, and accelerates greedy RAG templates using n-gram speculative decoding.</div>
</div>

<div class="notebook-callout">
<span><strong>▶ Try this in the Jupyter RAG Notebook:</strong> Inspect context-token packing, Prefix KV-Cache reuse &amp; TTFT savings inside <code>In [5]</code>, and benchmark pipeline configs in <code>In [8]</code>.</span>
<a href="browser-rag/notebook.html#cell-eval">Open In [8] Production Eval &amp; Cache Lab →</a>
</div>

## Heterogeneous CPU-GPU ingestion pipelines

Read the diagram first to see how Ray Data isolates CPU preprocessing from GPU embedding actors and decouples vector-store writes behind immutable Parquet checkpoints:

<figure class="kunling-figure" id="heterogeneous-ingestion-ray-figure">
<div class="diagram-scroll-frame">
<img src="figures/10a-heterogeneous-ingestion-ray.svg" alt="Anyscale Ray Data heterogeneous ingestion pipeline: Data Repo (S3) -> Extract Pages -> Chunks -> GPU Actor Embedder -> Decoupled Parquet -> Chroma/DB, backed by separate CPU Worker Pool and GPU Worker Pool via streaming drop arrows." loading="eager" decoding="async">
</div>
<figcaption>Figure 1 · Heterogeneous Ray Data streaming pipeline separating stateless CPU workers, stateful GPU embedding actors, and Parquet storage (<a href="https://docs.anyscale.com/rag/production-scalability">Anyscale Production Scalability guide</a>). <a href="figures/10a-heterogeneous-ingestion-ray.svg">Open full-size SVG →</a> · <a href="figures/10a-heterogeneous-ingestion-ray.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

### System Functional Decomposition

<ol class="process">
  <li><strong>Stream CPU Parsing Across Stateless Workers</strong><span>Distribute PDF reading, OCR, and recursive text chunking across elastic CPU pools so GPUs never stall on I/O.</span></li>
  <li><strong>Batch Into Stateful GPU Embedding Actors</strong><span>Keep Sentence-Transformer / BGE models loaded once per GPU worker across all micro-batches via <code>ActorPoolStrategy</code>.</span></li>
  <li><strong>Decouple Compute From DB Writes via Parquet</strong><span>Write chunk text + spans + embeddings to durable object storage (Parquet) so vector-DB retries stay idempotent without re-running GPUs.</span></li>
  <li><strong>Order Prompts Static-First for KV Prefix Cache</strong><span>Put unchanging system instructions and shared chunk context first, placing variable user questions last to maximize vLLM KV reuse.</span></li>
  <li><strong>Route Stateful Requests via Prefix Affinity</strong><span>Use Ray Serve's <code>PrefixCacheAffinityRouter</code> alongside quantization and 2–4 token n-gram speculative decoding to slash TTFT.</span></li>
  <li><strong>Guard Semantic Caches With Qualifiers &amp; TTL</strong><span>Combine L1 exact hash, L2 qualifier-keyed semantic cache, and webhook/data-version keys so corpus updates evict stale replies immediately.</span></li>
</ol>

Look how compact the production Ray Data streaming pipeline is — CPUs stream chunks continuously while GPU actors stay loaded once:

```python
import ray

class GpuEmbedder:
    def __init__(self):
        from sentence_transformers import SentenceTransformer
        self.model = SentenceTransformer("BAAI/bge-base-en-v1.5", device="cuda")

    def __call__(self, batch: dict) -> dict:
        batch["embedding"] = self.model.encode(list(batch["text"]), normalize_embeddings=True)
        return batch

ds = (
    ray.data.read_binary_files("s3://filings-bucket/2026/")
    .flat_map(extract_and_chunk_cpu)  # Runs across stateless CPU workers
    .map_batches(
        GpuEmbedder,
        compute=ray.data.ActorPoolStrategy(min_size=2, max_size=8),
        num_gpus=1,
        batch_size=64,
    )
)
ds.write_parquet("s3://filings-bucket/prepared-embeddings-v2/")
```

## Prefix caching and multi-level cache design

At query time, **Time to First Token (TTFT)** during the prefill stage dominates latency because RAG prompts routinely exceed `2,000+` tokens of instructions and retrieved chunks.

<figure class="kunling-figure" id="serving-prefix-multilevel-cache-figure">
<div class="diagram-scroll-frame">
<img src="figures/10b-serving-prefix-multilevel-cache.svg" alt="Serving cache topology routing queries across L1 Exact SHA-256 Embed Cache, L2 Qualifier-Guarded Semantic Cache (>=0.96), and PrefixAffinityRouter -> vLLM Replica Pool (L3 Shared KV Cache) with Data Version + Webhook Purge." loading="eager" decoding="async">
</div>
<figcaption>Figure 2 · Multi-level caching (L1 embed, L2 qualifier-scoped semantic, L3 KV prefix) and PrefixCacheAffinityRouter routing across vLLM replicas. <a href="figures/10b-serving-prefix-multilevel-cache.svg">Open full-size SVG →</a> · <a href="figures/10b-serving-prefix-multilevel-cache.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

Notice how three complementary cache tiers minimize both GPU FLOPs and monetary API bills:

- **Design prompts static-first:** Place the fixed system prompt (`You are a financial analyst...`) and reusable retrieved chunks **before** user-specific trailing variables (`Current query / date`) so vLLM automatically hashes and reuses KV prefix blocks across users asking different questions about the same filing.
- **L1 Embedding Cache:** Keyed by exact SHA-256 of normalized query + active model ID — skips query encoding for recurring queries.
- **L2 Semantic Cache (with Qualifiers!):** Returns stored completions when cosine `>= 0.96`, **only** if extracted metadata qualifiers (`fiscal_year`, `tenant_id`, `policy_version`) match identically.
- **Invalidation Rules:** Combine **Adaptive TTL** (minutes for live tickers, days for historical 10-Ks), **CMS Webhooks** on doc edits, and **Versioned Cache Keys** (`dataset_version_sha`) so stale entries miss instantaneously on deployment.

<div class="hchart" role="img" aria-label="Time to First Token reduction from prefix caching and speculative decoding">
  <p class="hchart-title">P95 TIME TO FIRST TOKEN · 2,400-TOKEN RAG PROMPT BENCHMARK</p>
  <div class="hchart-row is-hi"><span class="hchart-label">PrefixCacheAffinityRouter + vLLM KV Reuse</span><div class="hchart-track"><span class="hchart-fill" style="--w:24%"></span></div><strong class="hchart-val">110 ms</strong></div>
  <div class="hchart-row"><span class="hchart-label">Stateless Round-Robin (No Affinity)</span><div class="hchart-track"><span class="hchart-fill" style="--w:68%"></span></div><strong class="hchart-val">310 ms</strong></div>
  <div class="hchart-row"><span class="hchart-label">Cold Full Prefill + Uncached Embed</span><div class="hchart-track"><span class="hchart-fill" style="--w:100%"></span></div><strong class="hchart-val">460 ms</strong></div>
</div>

## N-gram speculative decoding & selecting a production vector DB

On templated, low-temperature RAG generation, output openings often repeat words and schema keys verbatim from retrieved chunks. **N-Gram Speculative Decoding** drafts `k = 2..4` look-ahead tokens from prompt n-grams and validates them in a single target-model forward pass — paired cleanly with **quantization** (`FP8`/`AWQ`) for dense GPU memory savings. Meanwhile, moving from prototype to production requires matching your vector database architecture to scale, filtering, and hybrid-search needs:

<figure class="kunling-figure" id="ngram-speculative-vectordb-figure">
<div class="diagram-scroll-frame">
<img src="figures/10c-ngram-speculative-and-vectordb-matrix.svg" alt="Two-panel serving & storage matrix: top shows N-Gram Speculative Decoding drafting k=2..4 tokens validated in one target pass; bottom compares Pinecone, Weaviate, Milvus, Qdrant, Chroma, and pgvector production tradeoffs." loading="eager" decoding="async">
</div>
<figcaption>Figure 3 · N-Gram speculative decoding loop and the 6-engine production vector database selection matrix. <a href="figures/10c-ngram-speculative-and-vectordb-matrix.svg">Open full-size SVG →</a> · <a href="figures/10c-ngram-speculative-and-vectordb-matrix.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

| Vector Database | Deployment Model | Ideal Use Case | Key Differentiator |
| --- | --- | --- | --- |
| **Pinecone** | Managed (SaaS) | Commercial SaaS teams optimizing time-to-market | Serverless auto-scaling with minimal cluster ops |
| **Weaviate** | Open-source / Managed | Hybrid keyword + vector workloads | Native BM25 + vector fusion and modular schema design |
| **Milvus** | Open-source / Managed | Billion-scale / on-premise enterprise corpora | Distributed architecture built for extreme scale |
| **Qdrant** | Open-source / Managed | Cost- and latency-sensitive filtering heavy workloads | Memory-efficient Rust engine with fast payload filters |
| **Chroma** | Open-source / Managed | Local-first prototype-to-cloud AI applications | Native full-text + vector + metadata in one clean API |
| **pgvector** | PostgreSQL Extension | Teams already running Postgres needing unified SQL | Keeps vectors alongside relational ACID tables |

<div class="compare-pair">
<div class="compare-card is-positive">
<p class="compare-badge">VERIFIED PATTERN · STREAMING RAY + QUALIFIER KEYS</p>
<p class="compare-title">Decouple Parquet ingestion, align static prompt prefixes, and hash qualifiers into caches</p>
<p>Maximizes GPU utilization with stateful actors, hits replica KV prefix caches deterministically, and avoids cross-year semantic cache collisions.</p>
</div>
<div class="compare-card is-negative">
<p class="compare-badge">COMMON ANTI-PATTERN · BARE EMBEDDING CACHE KEYS</p>
<p class="compare-title">Putting timestamps at prompt position 0 &amp; caching strictly by vector distance</p>
<p>Invalidates KV prefix caches on every request and falsely serves stored 2024 answers to 2025 questions whose embeddings score <code>0.97</code> cosine similarity.</p>
</div>
</div>

<figure class="kunling-figure" id="canary-eval-observability-figure">
<div class="diagram-scroll-frame"><img src="figures/10d-canary-eval-and-observability.svg" alt="Production RAG canary evaluation and trace observability flow routing 5 percent traffic, measuring Recall@5 and Faithfulness on 48 queries, and auto-rolling back regressions" loading="eager" decoding="async"></div>
<figcaption><strong>Figure 4 — Production Canary Evaluation &amp; Automated Rollback Gate.</strong> Separating retrieval recall drops from generator faithfulness regressions before promoting a new index or prompt to 100% traffic. <a href="figures/10d-canary-eval-and-observability.svg">Open full-size SVG →</a> · <a href="figures/10d-canary-eval-and-observability.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

<aside class="summary-card" aria-label="Key engineering takeaways">
  <p class="summary-kicker">KEY ENGINEERING TAKEAWAYS</p>
  <div class="summary-grid">
    <div class="summary-item"><strong>1. Separate CPU Prep From GPU Actors</strong><p>Stream Ray Data batches and write Parquet before DB upsert so GPU work is never wasted.</p></div>
    <div class="summary-item"><strong>2. Route Prefixes to Warm Replicas</strong><p>Put static prompts first, use <code>PrefixCacheAffinityRouter</code>, and tune 2–4 tok n-gram drafting.</p></div>
    <div class="summary-item"><strong>3. Key Semantic Caches Safely</strong><p>Include dates, dataset versions, and tenant scopes inside every L2 semantic cache lookup.</p></div>
  </div>
</aside>

<div class="gz-callout is-verify">
<p class="gz-callout-title">Unseen-Case Self-Check (Predict Before Inspecting)</p>
<p>You enable an L2 Semantic Cache at cosine threshold <code>0.95</code> keyed only by query embedding. On Monday, a user asks: <em>"What are the top AI risk factors in 2024?"</em> and gets cached. On Tuesday, another user asks: <em>"What are the top AI risk factors in 2025?"</em> — which embeds at <code>0.97</code> similarity. What breaks, and what two cache key additions eliminate this failure cleanly?</p>
</div>

<details class="chapter-note">
<summary>Check your prediction: semantic cache qualifier collisions</summary>
<p>Because the two embeddings score <code>0.97 &gt; 0.95</code>, bare cosine lookup serves the cached 2024 risk factors directly to the 2025 user with zero retrieval! Fix both risks cleanly by <strong>(1)</strong> keying cache entries by extracted temporal/version qualifiers (<code>fiscal_year</code> + <code>tenant_scope</code>) alongside semantic distance, and <strong>(2)</strong> embedding <code>dataset_version</code> inside every key so knowledge-base updates force clean invalidation.</p>
</details>

## Real Single-Node Scaling: Heterogeneous MoE Offload & Prefix-Cache Discipline

When teams move from cloud Ray clusters to self-hosted local inference, the exact same prefix-cache and hardware-budgeting laws govern throughput. On our standby single-GPU workstation (`1× 24 GiB RTX A5000 + 250 GiB DDR5`), combining **adaptive VRAM hot-expert residency**, **two-tier INT8 KV caching (`32K` VRAM + `32 GiB` DDR5 prefix cache -> `99.47%` VRAM hit rate)**, and **4-token MTP speculation** sustains `262K` context at `56.3 / 44.4 tok/s` with `0.0 MB` decode disk I/O—provided the harness never mutates leading prompt bytes! Explore the interactive hardware calculator in the [Multi-System Glass-Box Lab](browser-rag/systems-lab.html) or read [Heterogeneous Local LLM Ch. 01](blog-strata-01-moe-offload.html) and [Ch. 02](blog-strata-02-kv-mtp-262k.html).
