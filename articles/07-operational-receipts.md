---
title: "A RAG answer needs an execution contract"
aliases: [Client-owned browser RAG, WebGPU worker epochs, and opt-in BM25 preview]
category: technical-article
domain: financial-rag
status: published
created: 2026-10-11
updated: 2026-12-11
source_type: implementation-and-official-documentation-review
metadata_version: 2
tags: [nu-mscs, type/article, domain/financial-rag, observability, browser-rag, software-design]
---

# A RAG answer needs an execution contract

You query PDF A, switch to PDF B, and seconds later a worker posts a late result from PDF A. Accepting whichever message arrives last silently binds PDF B’s UI to citations from PDF A.

Every asynchronous RAG runtime therefore fences callbacks behind an immutable `(runtimeId, documentEpoch, operationId)` tuple and revokes ownership before starting replacement work.

## The reader's browser owns the work

The [Browser Inspector](browser-rag/inspector.html) commits explicit local stages (`Parse` → `Chunk` → `BM25` or `WebGPU Embed` → `Retrieve`). Clearing a question keeps parsed pages and chunks; clearing the source wipes dependent state together.

<figure class="kunling-figure" id="browser-execution-lifecycle-figure">
<div class="diagram-scroll-frame">
<img src="figures/07-browser-execution-lifecycle.svg" alt="A local or sample PDF is parsed and held by the Inspector session. The reader selects lexical or dense retrieval. Results must match the active operation." loading="eager" decoding="async">
</div>
<figcaption>Figure 1 · Client-owned RAG lifecycle: parse bytes into chunks once, branch explicitly into pure-JS BM25 or WebGPU MiniLM retrieval, and gate every worker callback against the active document epoch. <a href="figures/07-browser-execution-lifecycle.svg">Open full-size SVG →</a> · <a href="figures/07-browser-execution-lifecycle.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

<a id="system-functional-decomposition-diagram-nodes-1-6"></a>

<figure class="architecture-figure" aria-label="Reader-owned browser RAG responsibilities">
<iframe src="figures/reader-owned-rag.archify.html?theme=light" title="Interactive map of browser RAG responsibilities" loading="lazy"></iframe>
<figcaption>Figure 2 · Interactive responsibility map: trace how the PDF session mediates between PDF.js parsing, chunking, compute workers, and UI state without cross-worker mutation. <a href="figures/reader-owned-rag.archify.html?theme=light">Open full-size →</a> · <a href="figures/reader-owned-rag.archify.json">Editable JSON</a></figcaption>
</figure>

## Explicit epoch cancellation in JavaScript

Three monotonic IDs reject stale callbacks: `runtimeId` (worker instance), `documentEpoch` (source revision), and `operationId` (single attempt). Source changes revoke the active attempt *before* firing abort handlers.

| User Action | Identity Change | Retained Artifacts | Late Worker Result |
| --- | --- | --- | --- |
| **Clear question** | Same `documentEpoch` | Source PDF, chunks, embeddings | Query state reset; source intact |
| **Cancel attempt** | New `operationId` on retry | Prior committed stages (e.g., chunks) | Rejected (`identity-mismatch`) |
| **Replace / clear PDF** | `documentEpoch += 1` | None (fresh session) | Rejected (`identity-mismatch`) |
| **Duplicate terminal** | Active op already closed | Committed result unchanged | Rejected (`no-active-operation`) |

Replay this exact race in 14 lines against `browser-rag/protocol.mjs` with `node` — no PDF or model needed:

```js
import { createController } from './browser-rag/protocol.mjs';

const ctrl = createController('runtime-a');
const opA = ctrl.begin('ingest');   // documentEpoch: 0, operationId: 'op-1'
ctrl.replaceDocument();             // increments documentEpoch -> 1, revokes op-1
const opB = ctrl.begin('ingest');   // documentEpoch: 1, operationId: 'op-2'

const done = id => ({ ...id, kind: 'result', stage: 'index', seq: 1, payload: { data: { indexedPages: 2 } } });
console.log(ctrl.accept(done(opA))); // { accepted: false, reason: 'identity-mismatch' }
console.log(ctrl.accept(done(opB))); // { accepted: true }
console.log(ctrl.accept(done(opB))); // { accepted: false, reason: 'no-active-operation' }
```

<figure class="architecture-figure" aria-label="Live Browser Inspector">
<iframe src="browser-rag/inspector.html" title="Browser Inspector with source, retrieval and computation notebook" loading="lazy"></iframe>
<figcaption>Figure 3 · Live Inspector: run <strong>Try sample financial PDF</strong> → <strong>Build source-linked chunks</strong> → <strong>Lexical BM25 preview</strong> on <code>FY2025 total revenue vs FY2024</code> (top hit: page 2), then compare <strong>Clear question</strong> vs. <strong>Clear source</strong>. <a href="browser-rag/inspector.html">Open full-size →</a></figcaption>
</figure>

## An enterprise caller needs failure semantics

`worker.terminate()` halts execution without a final message ([MDN](https://developer.mozilla.org/en-US/docs/Web/API/Worker/terminate)), so the owning session records cancellation vs. error vs. completion — matching request-ID correlation across server timeouts ([Strata admission](blog-strata-04-request-admission.html)).

<figure class="architecture-figure" aria-label="Generation attempt ownership and cancellation sequence">
<iframe src="figures/owned-generation.archify.html?theme=light" title="Interactive sequence from generation request to accepted output or cancellation" loading="lazy"></iframe>
<figcaption>Figure 4 · Generation ownership sequence: trace a request from session launch through worker execution to either output-gate acceptance or session-owned cancellation. <a href="figures/owned-generation.archify.html?theme=light">Open full-size →</a> · <a href="figures/owned-generation.archify.json">Editable JSON</a></figcaption>
</figure>

## A public model run with its evidence preserved

[Archived run `d75`](05-generation-is-not-verification.html#recorded-run-d75-schema-passed-support-unestablished) kept prompt, output, and receipt intact — proving execution passed while leaving column alignment open. Explicit source-cell selection keeps table geometry auditable separately from prose generation.

<figure class="architecture-figure" aria-label="Selecting the correct table cell">
<iframe src="figures/table-cell-selection.archify.html?theme=light" title="Interactive sequence of source-cell extraction and explicit field selection" loading="lazy"></iframe>
<figcaption>Figure 5 · Explicit source-cell path: bind metric, period, date, and unit directly to extracted table geometry independently of free-form LLM drafts (<a href="https://github.com/1235357/nvidia-financial-rag/tree/main/acceptance">Python experiment files</a>). <a href="figures/table-cell-selection.archify.html?theme=light">Open full-size →</a> · <a href="figures/table-cell-selection.archify.json">Editable JSON</a></figcaption>
</figure>

<figure class="kunling-figure" id="browser-wasm-memory-budget-figure">
<div class="diagram-scroll-frame"><img src="figures/07b-browser-wasm-memory-budget.svg" alt="The teaching Notebook can use a bundled corpus and local scoring. The Inspector's dense path explicitly prepares a WebGPU model." loading="eager" decoding="async"></div>
<figcaption>Figure 6 · Browser compute split: the Notebook scores a bundled corpus in pure JS with zero downloads, whereas the Inspector loads pinned WebGPU models only on explicit click. <a href="figures/07b-browser-wasm-memory-budget.svg">Open full-size SVG →</a> · <a href="figures/07b-browser-wasm-memory-budget.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

## What if the previous PDF finishes loading late? {#applied-in-my-project}

In the [Browser Inspector](browser-rag/inspector.html), `protocol.mjs` and `pdf-session.mjs` give each operation a turn number so an old result cannot overwrite the current one ([protocol.test.mjs](https://github.com/1235357/1235357.github.io/blob/3ec288e96b5f89b68b89db1059f417c8b41656a8/browser-rag/tests/protocol.test.mjs)), mirroring request-scoped receipts in [NVIDIA Financial RAG](projects/financial-rag.html) and the [Notebook](browser-rag/notebook.html).

The Inspector reads PDF.js records. The local logs show which files the controller used and how its state changed. To explore page coordinates with PyMuPDF, use the separate Python project.

<div class="gz-callout is-verify">
<p class="gz-callout-title">Unseen-Case Self-Check</p>
<p>A reader stays on PDF A, clicks <strong>Cancel</strong> during embedding, and immediately restarts embedding on PDF A. Both attempts share <code>documentEpoch === 0</code>. Which identity check rejects a late message from the cancelled attempt, and what committed artifacts survive?</p>
</div>

<details class="chapter-note">
<summary>Check yourself</summary>
<p>Even with identical <code>documentEpoch</code>, the new attempt carries a incremented <code>operationId</code> (<code>op-2</code> vs. <code>op-1</code>), so the controller still rejects the late callback with <code>identity-mismatch</code>. Source pages and chunks committed before embedding stay intact while partial embeddings are discarded.</p>
</details>
