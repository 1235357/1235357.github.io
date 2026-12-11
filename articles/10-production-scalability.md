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

A GPU embedder can sit idle while the ingestion pipeline parses PDFs. A serving replica can keep a short request waiting while it processes a long prompt. Each symptom calls for a different measurement. Start by locating the wait, then decide which computation you can move, repeat safely, or reuse.

This chapter works through a fixed ingestion example, a reproducible Notebook simulation, and one historical Strata incident. During ingestion, count completed chunks per second. During serving, measure time to first token (TTFT) and record timeouts separately. Before returning a cached answer, check which evidence and permissions made that answer valid.

## Heterogeneous CPU-GPU ingestion pipelines

Suppose a CPU pool produces 120 chunks per second, one GPU embedding pool can encode 200 chunks per second, and the sink can accept 160 chunks per second. In this teaching example, a fully overlapped pipeline can sustain at most **min(120, 200, 160) = 120 chunks per second**. Increasing the embedding pool alone leaves that upper bound at 120. If parsing rises to 180, the sink caps this example at 160. This simple bound assumes steady input and comparable units. Measure queue depth and stage throughput to locate the actual bottleneck.

<figure class="kunling-figure" id="heterogeneous-ingestion-ray-figure">
<div class="diagram-scroll-frame">
<img src="figures/10a-heterogeneous-ingestion-ray.svg" alt="The ingestion diagram separates CPU page extraction and chunking from GPU embedding, then stages embeddings in Parquet before loading the vector index." loading="eager" decoding="async">
</div>
<figcaption><strong>Figure 1.</strong> Trace chunks from the CPU pool to GPU embedding, then through a persisted Parquet artifact to the vector store. The arrows show a proposed data flow. <a href="figures/10a-heterogeneous-ingestion-ray.svg">Open full-size SVG →</a> · <a href="figures/10a-heterogeneous-ingestion-ray.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

### System Functional Decomposition

1. **Prepare chunks on CPU.** Keep each chunk tied to its original document and source spans. Record parse failures and count emitted chunks before comparing runs.
2. **Embed batches on GPU.** Ray Data accepts a callable class in `map_batches`. The worker can initialize the embedding model once and reuse it across batches. `ActorPoolStrategy` controls that class-based worker pool. Size the batches using measured throughput and memory. [Ray Data guide to class-based transforms](https://github.com/ray-project/ray/blob/master/doc/source/data/transforming-data.md#statefulclass-based-transforms)
3. **Persist a versioned Parquet artifact.** Save chunk IDs, source metadata, and embedding configuration before loading the index. A sink retry can replay that artifact. Stable IDs and explicit handling of removed records determine whether replay leaves the index in the intended state.

## Prefix caching and multi-level cache design

During prefill, a model computes attention state for the input prompt. vLLM can reuse cached key-value (KV) blocks for matching full token blocks, identified by their tokens, the parent block hash, and relevant extra identifiers. Put stable instructions first when the prompt format allows it. Treat changed source text, tokenizer configuration, or authorization as reasons to recheck the corresponding reuse assumptions. [vLLM automatic prefix caching design](https://github.com/vllm-project/vllm/blob/main/docs/design/prefix_caching.md)

<figure class="kunling-figure" id="serving-prefix-multilevel-cache-figure">
<div class="diagram-scroll-frame">
<img src="figures/10b-serving-prefix-multilevel-cache.svg" alt="An exact query embedding cache, a qualifier-checked response cache and a serving replica prefix cache reuse different data at different stages." loading="eager" decoding="async">
</div>
<figcaption><strong>Figure 2.</strong> Follow the three cache lookups and ask what each can skip. The similarity cutoff and routing labels are design examples. Actual cache warmth and response eligibility have to be checked at request time. <a href="figures/10b-serving-prefix-multilevel-cache.svg">Open full-size SVG →</a> · <a href="figures/10b-serving-prefix-multilevel-cache.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

| Reuse target | What a hit can skip | Condition to check |
| --- | --- | --- |
| Exact query embedding | Encoding the normalized query again | The text and embedding configuration match. Retrieval still applies the current access and evidence filters. |
| Cached answer | Some or all of the retrieval and generation path | The answer is valid for this entity, fiscal period, dataset version and authorized scope. Reject unresolved or mismatched qualifiers before scoring similarity. |
| Prompt prefix KV | Recomputing a shared portion of prefill | The relevant full token blocks are warm and available to an eligible serving replica. Record queue delay separately from prefill. |

A cache-aware router such as the `PrefixCacheAffinityRouter` named in the diagram can prefer a warm replica. Compare that option with the queue at the time of admission. For answer caches, a time-to-live limits age. Version and authorization checks handle changes that make an answer ineligible before its expiry.

<div class="compare-pair">
<div class="compare-card is-positive">
<p class="compare-title">The question is unchanged</p>
<p>A repeated request for the same fiscal year and source version can check a scoped cached answer before retrieving again.</p>
</div>
<div class="compare-card is-negative">
<p class="compare-title">Only the year has changed</p>
<p>The words can still look nearly identical. The cached answer now misses on fiscal period, so retrieval must resolve the new period.</p>
</div>
</div>

### Run the Notebook estimator with one changed input

Open the [Production Scaling Estimator in Notebook Cell [8]](browser-rag/notebook.html#cell-eval). Set 5,000 documents, 25 requests per second, 20% semantic hit rate, and FP8. Change only the prefix hit setting from 0% to 75%. The formula gives **486 ms** and **246 ms**. They represent modeled TTFT under the selected assumptions. Cell [5] separately visualizes how much of a constructed prompt sits in the reusable portion. [Inspect context packing in Cell [5]](browser-rag/notebook.html#cell-context)

The following Node.js check exercises the same function as the Notebook.

```js
import assert from 'node:assert/strict';
import { estimateProductionScaling } from './browser-rag/notebook-engine.mjs';

const fixed = { corpusDocs: 5000, qps: 25, semanticCacheHitRate: 0.2, quantization: 'FP8' };
const modeledTtftMs = [0, 0.75].map(prefixCacheHitRate =>
  estimateProductionScaling({ ...fixed, prefixCacheHitRate }).optimizedTtftMs
);
assert.deepEqual(modeledTtftMs, [486, 246]);
console.log(modeledTtftMs);
```

Save the snippet at the checkout root as an `.mjs` file and run it with `node`. The estimator assumes a 680 ms baseline, an FP8 factor of 1.3, a prefill multiplier of `1 − 0.66 × prefix hit rate`, and a semantic multiplier of `1 − 0.35 × 0.20`. At 75% prefix hits those inputs yield `round(680 × 0.505 ÷ 1.3 × 0.93) = 246 ms`. To time a live system, send the same prompts under a controlled warm and cold workload and retain arrival, admission, first-token, and timeout observations.

## N-gram speculative decoding & selecting a production vector DB

N-gram speculative decoding proposes candidate output tokens from matching prompt or generated text. The target model verifies the candidates. If this optimization is relevant to your workload, measure accepted tokens per proposal and end-to-end latency with the same model, sampling settings and request mix. Prefix caching concerns input prefill. Speculative decoding concerns generation after prefill. [llama.cpp speculative decoding and n-gram implementations](https://github.com/ggml-org/llama.cpp/blob/master/docs/speculative.md)

<figure class="kunling-figure" id="ngram-speculative-vectordb-figure">
<div class="diagram-scroll-frame">
<img src="figures/10c-ngram-speculative-and-vectordb-matrix.svg" alt="The upper panel traces proposed tokens through target-model verification. The lower panel lists candidate stores and selection dimensions." loading="eager" decoding="async">
</div>
<figcaption><strong>Figure 3.</strong> The decoding sketch shows a fixed draft length for illustration. Read the store matrix as a starting list for testing one workload under the same filters, corpus and load. <a href="figures/10c-ngram-speculative-and-vectordb-matrix.svg">Open full-size SVG →</a> · <a href="figures/10c-ngram-speculative-and-vectordb-matrix.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

Compare candidate vector stores by filtered recall and latency on the same records and queries. Test whether each honors entity, period and tenant filters and can replace or remove entries during an index change. Include peak index build time, ingest throughput and recovery operations if they affect the choice.

<figure class="kunling-figure" id="canary-eval-observability-figure">
<div class="diagram-scroll-frame"><img src="figures/10d-canary-eval-and-observability.svg" alt="A sample canary plan sends a portion of traffic to a candidate and uses separate retrieval and answer evaluations before promotion." loading="eager" decoding="async"></div>
<figcaption><strong>Figure 4.</strong> A sample canary checks staged index and prompt changes through distinct retrieval and answer metrics. The traffic fraction, case count, and thresholds in the original illustration are example settings. Choose them for the workload and agree on a rollback condition before running the canary. <a href="figures/10d-canary-eval-and-observability.svg">Open full-size SVG →</a> · <a href="figures/10d-canary-eval-and-observability.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

### Apply the checks to a new case

In this fictional exercise, a parser supplies 150 chunks per second, the embedder handles 110, and the sink accepts 180. The team doubles parser throughput. Meanwhile, a question matches a cached answer in entity and fiscal year, but the source has advanced to a new version. Which ingestion stage should the team measure next? Can the answer cache return its old result? If a short chat request also times out, which timestamps or outcomes would help diagnose that symptom?

<details class="chapter-note">
<summary>Check your decisions</summary>
<p>The steady-state upper bound stays at 110 chunks per second. Check the queue before embedding and measure embedding throughput first. Treat the source version mismatch as an answer-cache miss and retrieve from the current version. For the chat request, record arrival, admission if observed, the first token if observed, and the deadline outcome. The model-list probe has its own timing.</p>
</details>

## Real Single-Node Scaling: Heterogeneous MoE Offload & Prefix-Cache Discipline

The Strata chapter records a November 8, 2026 run on one partially offloaded generation slot. Its 236,798-token input completed and returned `OK`. During the long prefill, the model-list probe responded in about 35 ms while the tested short chat requests timed out. The retained records describe request completion and contention on that configuration. A matched idle/busy first-token trace would be necessary to isolate the wait. The Notebook above has its own assumptions and reports modeled values. [Read the Strata request admission walkthrough and its screened measurement fields](blog-strata-04-request-admission.html)

Continue with the [local serving project brief](projects/heterogeneous-systems.html) for the project scope, or [Strata’s context-memory exercise](blog-strata-02-kv-mtp-262k.html) to calculate a separate resource budget.
