---
title: "Scaling RAG for production"
aliases: [Production scalability, heterogeneous Ray Data ingestion, prefix caching, and vector DBs]
category: technical-article
domain: financial-rag
status: published
created: 2026-12-10
updated: 2026-12-11
source_type: implementation-and-primary-documentation
metadata_version: 2
tags: [nu-mscs, type/article, domain/financial-rag, ray, serving, caching]
---

# Scaling RAG for production

A GPU embedder sits 40% idle waiting for CPU PDF parsing, while an online language-model replica stalls short chat requests behind one massive prompt **prefill** (processing all input tokens before the first output token appears). Adding more GPUs to the wrong stage burns budget without raising ingestion throughput or fixing user wait times.

Scaling RAG comes down to two measurements: find the slowest stage in **heterogeneous ingestion** (`chunks/s`), and separate **caching speedups** from **queue contention** during online serving — tracking **TTFT** (**Time-to-First-Token**, how long a caller waits before streaming begins) alongside request timeouts.

## Heterogeneous CPU-GPU ingestion pipelines

In a streaming pipeline, steady-state throughput is capped by its slowest stage. Suppose CPU parsing emits `120 chunks/s`, GPU embedding handles `200 chunks/s`, and the vector store absorbs `160 chunks/s`. Overall throughput is pinned at **`min(120, 200, 160) = 120 chunks/s`**. Buying a second GPU leaves throughput stuck at `120`; scaling CPU parsing up to `180` simply hands the bottleneck to the vector sink (`160`).

Follow Figure 1 left-to-right to see why production pipelines split CPU parsing, GPU embedding, and vector writes into separate stages with a **Parquet** (compact columnar file) checkpoint in between. If a vector database hiccups halfway through a 10-million-chunk load, restarting from Parquet replays only the database upsert without re-running expensive GPU embeddings.

<figure class="kunling-figure" id="heterogeneous-ingestion-ray-figure">
<div class="diagram-scroll-frame">
<img src="figures/10a-heterogeneous-ingestion-ray.svg" alt="The ingestion diagram separates CPU page extraction and chunking from GPU embedding, then stages embeddings in Parquet before loading the vector index." loading="eager" decoding="async">
</div>
<figcaption>Figure 1 · Heterogeneous Ray Data pipeline: decouple CPU PDF extraction and chunking from stateful GPU embedding actors (ActorPoolStrategy), persist versioned Parquet checkpoints, and bulk-load the vector store so sink retries never re-run GPUs. <a href="figures/10a-heterogeneous-ingestion-ray.svg">Open full-size SVG →</a> · <a href="figures/10a-heterogeneous-ingestion-ray.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

- **CPU stage:** Extract pages and build source-linked chunks on cheap CPU workers scaled independently of GPU count.
- **Stateful GPU stage:** Run Ray Data `map_batches` with `ActorPoolStrategy` (long-lived worker processes that keep the embedding model loaded in GPU memory across batches instead of reloading weights on every task) ([Ray Data stateful transforms](https://github.com/ray-project/ray/blob/master/doc/source/data/transforming-data.md#statefulclass-based-transforms)).
- **Versioned Parquet sink:** Checkpoint `(chunk_id, metadata, vector, encoder_rev)` to Parquet before vector-store upsert so retries are safe and repeatable.

## Prefix caching and multi-level cache design

Online RAG queries repeat work at three different layers, shown top-to-bottom in Figure 2. **L1** caches exact normalized query vectors so repeated phrases skip re-embedding; **L2** caches complete answers only when exact qualifiers match; **L3** caches shared prompt-prefix **KV blocks** (**Key-Value** attention states stored inside GPU memory so vLLM skips recomputing attention over repeated system instructions and shared filings) ([vLLM Automatic Prefix Caching](https://github.com/vllm-project/vllm/blob/main/docs/design/prefix_caching.md)).

To make L3 prefix caching work, always place static instructions and shared filing context *before* the user-specific question so the prompt prefix stays byte-identical across turns.

<figure class="kunling-figure" id="serving-prefix-multilevel-cache-figure">
<div class="diagram-scroll-frame">
<img src="figures/10b-serving-prefix-multilevel-cache.svg" alt="An exact query embedding cache, a qualifier-checked response cache and a serving replica prefix cache reuse different data at different stages." loading="eager" decoding="async">
</div>
<figcaption>Figure 2 · Three-tier serving cache: L1 exact query-embedding cache skips re-encoding, L2 qualifier-keyed answer cache skips retrieval and LLM generation when entity, period, and version match, and L3 replica KV prefix cache skips shared prefill compute. <a href="figures/10b-serving-prefix-multilevel-cache.svg">Open full-size SVG →</a> · <a href="figures/10b-serving-prefix-multilevel-cache.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

| Cache Tier | Work Skipped on Hit | Mandatory Invalidation / Safety Key |
| --- | --- | --- |
| **L1 · Query Embedding** | Re-encoding normalized query text | Exact query string + `encoder_rev`; RBAC/period filters still run online |
| **L2 · Scoped Answer** | Retrieval + LLM generation | `(entity, fiscal_period, corpus_version, caller_scope)` — never cosine-only! |
| **L3 · Prompt Prefix KV** | Prefill attention on shared prefix blocks | Matching token block hashes + affinity routing to a warm, unblocked replica |

Why is a similarity-only L2 cache dangerous in financial RAG? Changing one digit from `FY2025` to `FY2024` keeps cosine similarity above `0.97` — an unkeyed semantic cache silently hands back the wrong year’s answer:

<div class="compare-pair">
<div class="compare-card is-positive">
<p class="compare-badge">Safe scoped cache hit</p>
<p class="compare-title">Identical question, period, and corpus version</p>
<p>Same entity, FY2025 qualifier, snapshot hash, and tenant permissions → L2 answer cache can safely short-circuit retrieval and generation.</p>
</div>
<div class="compare-card is-negative">
<p class="compare-badge">Unsafe similarity-only hit</p>
<p class="compare-title">Only the fiscal year changed (FY2025 → FY2024)</p>
<p>Embedding similarity is &gt; 0.97, yet the period key mismatches → must force a cache miss and retrieve from the FY2024 source.</p>
</div>
</div>

### Modeled TTFT math (Notebook Cell [8])

In [Notebook Cell [8]](browser-rag/notebook.html#cell-eval), `estimateProductionScaling` models TTFT from a `680 ms` baseline, a `1.3×` **FP8** (8-bit floating-point quantization) speedup, `20%` semantic cache hits (`1 − 0.35 × 0.20 = 0.93`), and prefix reuse (`1 − 0.66 × hit_rate`). Raising prefix hit rate from `0%` to `75%` cuts modeled TTFT from **`486 ms`** to **`round(680 × 0.505 / 1.3 × 0.93) = 246 ms`**:

```js
import assert from 'node:assert/strict';
import { estimateProductionScaling } from './browser-rag/notebook-engine.mjs';

const base = { corpusDocs: 5000, qps: 25, semanticCacheHitRate: 0.2, quantization: 'FP8' };
const ttftMs = [0, 0.75].map(prefixCacheHitRate =>
  estimateProductionScaling({ ...base, prefixCacheHitRate }).optimizedTtftMs
);
assert.deepEqual(ttftMs, [486, 246]);
```

## Speculative decoding, vector store selection & canary gates

Prefix caching speeds up **input prefill**, whereas **n-gram speculative decoding** speeds up **output generation**. Because grounded RAG answers frequently copy table names, metric labels, and dates verbatim from the retrieved context, an n-gram matcher proposes multi-token spans straight from the prompt so the target model verifies several tokens in a single forward pass ([llama.cpp speculative docs](https://github.com/ggml-org/llama.cpp/blob/master/docs/speculative.md)).

Figure 3 pairs that decode path (top) with vector-store selection criteria (bottom): never judge a vector store on unfiltered toy recall — benchmark *filtered* recall and latency under live document updates and deletes.

<figure class="kunling-figure" id="ngram-speculative-vectordb-figure">
<div class="diagram-scroll-frame">
<img src="figures/10c-ngram-speculative-and-vectordb-matrix.svg" alt="The upper panel traces proposed tokens through target-model verification. The lower panel lists candidate stores and selection dimensions." loading="eager" decoding="async">
</div>
<figcaption>Figure 3 · Decode speedup and storage selection: the top panel verifies prompt-matched n-gram drafts in one forward pass; the bottom matrix compares vector stores across filtered recall, metadata updates, and scale. <a href="figures/10c-ngram-speculative-and-vectordb-matrix.svg">Open full-size SVG →</a> · <a href="figures/10c-ngram-speculative-and-vectordb-matrix.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

Before rolling out a new embedding model, chunker, or prompt template to 100% of users, run a **canary rollout** (Figure 4): mirror or route a small slice of traffic to the candidate stack and require *both* retrieval recall and answer groundedness to hold before promoting — otherwise roll back automatically.

<figure class="kunling-figure" id="canary-eval-observability-figure">
<div class="diagram-scroll-frame"><img src="figures/10d-canary-eval-and-observability.svg" alt="A sample canary plan sends a portion of traffic to a candidate and uses separate retrieval and answer evaluations before promotion." loading="eager" decoding="async"></div>
<figcaption>Figure 4 · Staged canary rollout: mirror or split a slice of traffic to the candidate index or prompt and require both retrieval recall and groundedness metrics to hold before promotion or auto-rollback. <a href="figures/10d-canary-eval-and-observability.svg">Open full-size SVG →</a> · <a href="figures/10d-canary-eval-and-observability.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

## Why did chat time out while the model list loaded in 35 ms? {#applied-in-my-project}

In a single-node [Heterogeneous Systems](projects/heterogeneous-systems.html) serving trace ([Strata request admission](blog-strata-04-request-admission.html), Nov 8, 2026), a `236,798`-token prefill completed `OK` on a partially offloaded slot while `/v1/models` still replied in `~35 ms` — yet concurrent short chat requests timed out waiting in the queue. A fast metadata probe confirms only that the HTTP process is alive, never that a compute slot is free.

Note the scope of each number: `486 ms` and `246 ms` in [Notebook Cell [8]](browser-rag/notebook.html#cell-eval) come from a formula (not a live cluster benchmark), while the Strata trace captured one long request occupying a single slot (measuring contention directly requires repeating the same short query with the slot idle versus busy). For the memory math behind long prefills, see [Strata KV memory math](blog-strata-02-kv-mtp-262k.html) alongside [NVIDIA Financial RAG](projects/financial-rag.html); the serving patterns draw on Ray Data, vLLM, and llama.cpp.

<div class="gz-callout is-verify">
<p class="gz-callout-title">Diagnose three production bottlenecks at once</p>
<p>CPU parsing runs at <code>150 chunks/s</code>, GPU embedding at <code>110 chunks/s</code>, and sink writes at <code>180 chunks/s</code>; the team doubles parser CPUs. Separately, a query matches an L2 cached answer’s entity and fiscal year after a new filing version lands, and a short chat request times out while <code>/v1/models</code> stays fast. Diagnose all three.</p>
</div>

<details class="chapter-note">
<summary>Check yourself</summary>
<p>1) Steady-state ingest stays pinned at <code>110 chunks/s</code> because GPU embedding is the bottleneck — inspect pre-embedder queue depth and scale GPU actors instead. 2) Force an L2 cache miss because <code>corpus_version</code> changed. 3) Log arrival, admission, first-token, and deadline timestamps separately — a fast <code>/v1/models</code> probe proves liveness, not free prefill slots.</p>
</details>
