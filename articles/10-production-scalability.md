---
title: "Scaling RAG for production"
aliases: [Production scalability, heterogeneous Ray Data ingestion, prefix caching, and vector DBs]
category: technical-article
domain: financial-rag
status: published
created: 2026-12-10
updated: 2026-12-26
source_type: implementation-and-primary-documentation
metadata_version: 2
tags: [nu-mscs, type/article, domain/financial-rag, ray, serving, caching]
---

# Scaling RAG for production

A reader asks an assistant for net income over three months. The report opens at the right page. The reader changes the period to six months and asks again. Which part of the first request can the assistant safely reuse?

The search index can point to the same page. A model may still have the beginning of that page in memory. Yet the answer has to change. The two amounts sit side by side under different headings.

The [duration comparison](browser-rag/notebook.html?reuse=duration#answer-reuse) keeps the words “What was NVIDIA’s net income?” fixed. It changes a separate field from three months to six. The two text vectors match exactly. The lookup needs a different column.

## Preparing a report once for many readers {#heterogeneous-cpu-gpu-ingestion-pipelines}

Before the first question arrives, a team can split each report into passages, encode each passage as a vector and store the vectors in a search index. How long does it take for a new filing to become searchable?

Consider a steady stream of reports. Suppose a central processing unit (CPU) can extract 120 passages a second, a graphics processing unit (GPU) can encode 200 and a database can store 160. Every passage passes through all three stages. The slowest stage limits the sustained rate to **at most 120 passages per second**.

At that rate, 80 of the GPU’s 200 available passages per second go unused. The 40% describes spare capacity in this example. Measuring how long the device actually sits idle would require timing its work. A second GPU would share the same 120 incoming passages. Raise extraction to 180 and the database sets a new limit of 160.

In Figure 1, a database write fails after the GPU finishes a batch. A complete copy of that batch in a Parquet file lets the loader read the vectors back from disk. To avoid duplicate records after a partial write, it also needs to recognize the entries that succeeded.

<figure class="kunling-figure" id="heterogeneous-ingestion-ray-figure">
<div class="diagram-scroll-frame">
<img src="figures/10a-heterogeneous-ingestion-ray.svg" alt="The ingestion diagram separates CPU page extraction and chunking from GPU embedding, then stages embeddings in Parquet before loading the vector index." loading="eager" decoding="async">
</div>
<figcaption>Figure 1 · This Ray Data design saves the encoded batch before loading the database. A retry can reuse a complete batch if it still matches the passage and encoder versions. <a href="figures/10a-heterogeneous-ingestion-ray.svg">Open full-size SVG →</a> · <a href="figures/10a-heterogeneous-ingestion-ray.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

1. **Extract the text.** CPU workers preserve each passage’s report and page so readers can trace a result to its source.
2. **Encode the passages.** A [stateful Ray Data worker](https://github.com/ray-project/ray/blob/master/doc/source/data/transforming-data.md#statefulclass-based-transforms) can load the model once and use it to turn successive batches of passages into vectors.
3. **Store the vectors.** Keep a passage identifier, source revision and encoder revision with each vector. Those fields distinguish a second attempt at the same write from an update to the underlying report.

## What a second request can reuse {#prefix-caching-and-multi-level-cache-design}

A cache saves the result of earlier work. The key tells the service which result to look up. Suppose that key contains only the company, fiscal quarter, report version and reader’s permissions. Both questions from the opening would retrieve the same reply.

In [NVIDIA’s quarterly filing](https://www.sec.gov/Archives/edgar/data/1045810/000104581024000264/nvda-20240728.htm), net income for the three months ended July 28, 2024 was **$16,599 million**. The [same row](05-generation-is-not-verification.html) gives **$31,480 million** for six months. Reusing the first reply would return the wrong value with a convincing citation.

The model can still reuse some work. When the instructions and report precede the question, the prompt may start with the same tokens. [vLLM’s prefix cache](https://github.com/vllm-project/vllm/blob/main/docs/design/prefix_caching.md) stores key and value (KV) states for complete blocks. A worker that still has those states can skip reading the matching opening again. Earlier tokens, model settings and cache isolation also affect whether a block matches.

<figure class="kunling-figure" id="serving-prefix-multilevel-cache-figure">
<div class="diagram-scroll-frame">
<img src="figures/10b-serving-prefix-multilevel-cache.svg" alt="An exact query embedding cache, a qualifier-checked response cache and a serving replica prefix cache reuse different data at different stages." loading="eager" decoding="async">
</div>
<figcaption>Figure 2. A vector, a finished reply and the opening of a prompt each save different work. The 0.96 threshold in this design can suggest a reply to inspect. The notebook decides whether to reuse it by checking the request fields. <a href="figures/10b-serving-prefix-multilevel-cache.svg">Open full-size SVG →</a> · <a href="figures/10b-serving-prefix-multilevel-cache.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

| Saved result | Work the service can skip | What must match in this design |
| --- | --- | --- |
| **L1 · Question vector** | Encoding the input | Exact encoder input, preprocessing and encoder version. Include the index version when weights depend on collection frequencies. Apply access and period filters at search time. |
| **L2 · Finished reply** | Searching and drafting | The full question in context, company, metric, fiscal period, end date, duration, unit and scale. Match source, model, prompt and policy versions and the reader’s permission scope. Recheck access before returning the reply. |
| **L3 · Prompt prefix** | Reading earlier tokens | Matching full blocks from the start, a compatible model configuration and the same cache isolation settings. The worker must still have the states in memory. |

The following comparison separates three sources of evidence. The public filing supplies the printed amounts. A generated statement tests the Python selector. The browser demonstrates a reuse decision by comparing two requests.

A [test fixture for the Python selector](https://github.com/1235357/nvidia-financial-rag/blob/b94c92f0fa4c98914e5a2907e5044a943bea134a/tests/test_structured_income.py#L23-L47) contains invented figures. It gives net income of 2,860 million for three months and 6,525 million for six. Keep three months and change the measure to revenue. The result becomes 4,111 million. Ask for net income in billions and the [selector](https://github.com/1235357/nvidia-financial-rag/blob/b94c92f0fa4c98914e5a2907e5044a943bea134a/src/nvidia_rag/structured_income.py#L595-L612) returns `unsupported`. Reusing a previous reply would hide that limit.

The [browser comparison](browser-rag/notebook.html?reuse=report#answer-reuse) takes its full question from a [Python test](https://github.com/1235357/nvidia-financial-rag/blob/b94c92f0fa4c98914e5a2907e5044a943bea134a/tests/test_serving.py#L20-L21). It asks for three months of net income ending July 28, 2024 in the fiscal 2025 Q2 report. The second request names fiscal 2024 Q2. The end date stays fixed. The example library has just one generated report, for fiscal 2025.

The [JavaScript comparison](https://github.com/1235357/1235357.github.io/blob/main/browser-rag/notebook-engine.mjs) first checks current access. It then checks that each required field is present and looks for a difference. It encounters the changed report before comparing the wording. The page runs this comparison locally. It stores no replies and makes no request to the Python service.

<div class="compare-pair">
<div class="compare-card is-positive">
<p class="compare-badge">Repeated request</p>
<p class="compare-title">The three-month question returns unchanged</p>
<p>The saved answer remains eligible if the context, source and reply settings still match and the reader still has access.</p>
</div>
<div class="compare-card is-negative">
<p class="compare-badge">Changed request</p>
<p class="compare-title">The requested report changes from FY2025 to FY2024</p>
<p>The browser marks a cache miss because the report changed. The old amount cannot answer the new request.</p>
</div>
</div>

A cache miss tells the service to look for fresh evidence. What happens next depends on the collection. With only the fiscal 2025 report available, the [Python selection rule](https://github.com/1235357/nvidia-financial-rag/blob/b94c92f0fa4c98914e5a2907e5044a943bea134a/src/nvidia_rag/structured_income.py#L585-L594) would decline the fiscal 2024 request with `REPORT_UNAVAILABLE`. The browser does not establish which reports a running service actually has.

### Why the same questions can receive different scores

The similarity score itself can move while the questions stay fixed. In the notebook’s [64-dimensional demonstration](https://github.com/1235357/1235357.github.io/blob/8c65b74ee1849a00cf496c39638653c40522e2e0/browser-rag/notebook-engine.mjs#L602-L649), a term receives less weight when it appears in more of the indexed passages. That dependence matters even when the service wants to reuse only a question vector.

Start with two short documents containing “FY2025 Data Center revenue” and “FY2024 Data Center revenue.” Use the same two strings as queries. Their cosine similarity is **0.656**. Add one document containing only “Data Center revenue” and rebuild the index. The score falls to **0.605**. Each shared word now occurs in three of three documents, while each fiscal year occurs in just one.

With the [1,207-passage default index at revision 8c65b74](https://github.com/1235357/1235357.github.io/blob/8c65b74ee1849a00cf496c39638653c40522e2e0/browser-rag/notebook-engine.mjs#L757-L800), the same pair scores **0.934**. Run this Node.js example as an `.mjs` file at the root of that checkout. It leaves query rewriting on. It multiplies the matching coordinates of two unit-length vectors and adds them to obtain the cosine.

```js
import {
  chunkDocuments, buildVectorIndex, runRetrievalPipeline
} from './browser-rag/notebook-engine.mjs';

const questions = ['FY2025 Data Center revenue', 'FY2024 Data Center revenue'];

function similarity(passages, pair = questions, places = 3) {
  const index = buildVectorIndex(passages);
  const [a, b] = pair.map(q => runRetrievalPipeline(index, q).queryVector);
  return a.reduce((sum, x, i) => sum + x * b[i], 0).toFixed(places);
}

function sample(texts) {
  return chunkDocuments(texts.map((text, i) => ({
    id: 'sample' + i, pages: [{ pageNumber: 1, text }]
  }))).chunks;
}

console.log(similarity(sample(questions)));
console.log(similarity(sample([...questions, 'Data Center revenue'])));
const passages = chunkDocuments().chunks;
console.log(similarity(passages));

const full = 'According to NVIDIA fiscal 2025 Q2 report, what was net income ' +
  'for the three months ended July 28, 2024, in millions of dollars?';
console.log(passages.length, similarity(passages, [full, full.replace('2025', '2024')], 6));
```

The last line uses the full report question. At `8c65b74` it prints `1207 0.961184`. The two requests clear the illustrative threshold of 0.96 even though they identify different reports. The [current comparison](browser-rag/notebook.html?reuse=report#answer-reuse) shows the score for the index the reader has built. Rebuilding it can move the score across 0.96. The changed report still requires a new lookup.

### How long might the first token take? {#modeled-ttft-math-notebook-cell-8}

The [estimator in cell 8](browser-rag/notebook.html#cell-eval) accepts cache hit rates as assumptions. It estimates **time to first token** (TTFT), the interval between sending the question and receiving the start of a reply. It never inspects the two questions above.

The [calculation](https://github.com/1235357/1235357.github.io/blob/8c65b74ee1849a00cf496c39638653c40522e2e0/browser-rag/notebook-engine.mjs#L2374-L2412) starts at 680 milliseconds. It assumes a 1.3× speedup for 8-bit floating point (FP8). It also assumes that 20% of requests can reuse a reply. That reuse rate contributes a factor of `1 − 0.35 × 0.20 = 0.93`. With prefix hits at 75%, the extra factor is `1 − 0.66 × 0.75 = 0.505`.

At 25 requests per second, changing only the prefix hit rate from 0% to 75% lowers the estimate from **486 ms** to **246 ms**. Now raise demand to 150 requests per second while keeping 75% prefix hits. The estimated time remains 246 ms. The formula increases the number of model copies running in parallel from one to six. The estimate holds the delay constant by assigning more capacity as demand rises. It leaves out the time a request may spend waiting for a free worker. Each pair below lists milliseconds followed by the number of replicas.

```js
import assert from 'node:assert/strict';
import { estimateProductionScaling } from './browser-rag/notebook-engine.mjs';

function estimate(qps, prefixCacheHitRate) {
  const result = estimateProductionScaling({
    corpusDocs: 5000, quantization: 'FP8', semanticCacheHitRate: 0.2,
    qps, prefixCacheHitRate
  });
  return [result.optimizedTtftMs, result.gpuServingReplicas];
}

assert.deepEqual(estimate(25, 0), [486, 2]);
assert.deepEqual(estimate(25, 0.75), [246, 1]);
assert.deepEqual(estimate(150, 0.75), [246, 6]);
```

## Measuring the effect of a change {#speculative-decoding-vector-store-selection-canary-gates}

Suppose “three months” occurred earlier in a document and the next words were “ended July 28.” When the phrase appears again, an [n-gram draft in llama.cpp](https://github.com/ggml-org/llama.cpp/blob/master/docs/speculative.md) can propose the continuation. The model checks the proposed tokens. The amount of work saved depends on how many the model accepts.

There is a separate question about the page the model received. To compare search databases, hold the queries and access filters fixed. Replace a filing and measure whether search finds the revised page, whether it still returns the old one and how long the lookup takes.

<figure class="kunling-figure" id="ngram-speculative-vectordb-figure">
<div class="diagram-scroll-frame">
<img src="figures/10c-ngram-speculative-and-vectordb-matrix.svg" alt="The upper panel traces proposed tokens through target-model verification. The lower panel lists candidate stores and selection dimensions." loading="eager" decoding="async">
</div>
<figcaption>Figure 3 · The upper panel sketches how the model can check a draft. The lower panel lists databases that could supply the passages. The design gives no measured speedup for this workload. <a href="figures/10c-ngram-speculative-and-vectordb-matrix.svg">Open full-size SVG →</a> · <a href="figures/10c-ngram-speculative-and-vectordb-matrix.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

Figure 4 proposes a small trial before a wider release. Route 5% of requests to the changed system and compare it with the existing version. A search can find the correct page among its first five results and still supply a number from the wrong column. Check whether the reply uses the requested duration as well.

<figure class="kunling-figure" id="canary-eval-observability-figure">
<div class="diagram-scroll-frame"><img src="figures/10d-canary-eval-and-observability.svg" alt="A sample canary plan sends a portion of traffic to a candidate and uses separate retrieval and answer evaluations before promotion." loading="eager" decoding="async"></div>
<figcaption>Figure 4. The 5% trial is a proposed rollout. The notebook’s 48 local questions contain no live traffic. A team would still need to measure delays and review the replies readers received. <a href="figures/10d-canary-eval-and-observability.svg">Open full-size SVG →</a> · <a href="figures/10d-canary-eval-and-observability.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

## Why did chat time out while the model list loaded in 35 ms? {#applied-in-my-project}

The November 8, 2026 [Heterogeneous Systems](projects/heterogeneous-systems.html) trace recorded a long request that processed 236,798 input tokens and returned `OK`. The model list at `/v1/models` returned in about 35 ms. Short chats timed out. The [admission record](blog-strata-04-request-admission.html) lacks the start time for each chat. A request could have expired in the queue or after a worker began reading it.

The [notebook estimates](browser-rag/notebook.html#cell-eval) have no term for that queue. To separate the effects, hold the prompt and cache state fixed, then compare an idle worker with a busy one. To isolate prefix reuse, keep the worker idle and repeat the same prompt before and after its opening enters the cache. Record arrival, worker start, first token and deadline for each request. Count timeouts separately.

A fast response to the model list and a correct lookup in [chapter 6](06-evaluation-labels-before-scores.html) each answer a narrower question. To assess the reader’s experience, trace one request from arrival through selection of the correct column to the reply delivered before its deadline.

[Strata’s memory calculation](blog-strata-02-kv-mtp-262k.html) explains how much space the saved states take. [NVIDIA Financial RAG](projects/financial-rag.html) supplies the statement example.

<div class="gz-callout is-verify">
<p class="gz-callout-title">When the slowest stage changes</p>
<p>In a second example, parsing can handle 150 passages per second, encoding 110 and storage 180. Doubling the parser capacity leaves encoding at 110. This time the GPU limits how fast the index can grow.</p>
</div>

<details class="chapter-note">
<summary>Which measurement belongs to which delay?</summary>
<p>Count indexed passages per second during preparation. For a reader, measure the wait until the first token and count requests that expire. Check the selected row and column before treating a quick reply as a successful one.</p>
</details>
