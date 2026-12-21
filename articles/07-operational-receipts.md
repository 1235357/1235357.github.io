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

You query PDF A, switch to PDF B, and two seconds later a background thread posts a late result from PDF A. If the interface simply displays whichever message arrives last, PDF B’s screen silently fills with citations from PDF A.

Every asynchronous RAG runtime — whether a browser **Web Worker** (a background JavaScript thread that keeps the page responsive) or a distributed backend — needs an explicit **execution contract**: fence every callback behind an immutable `(runtimeId, documentEpoch, operationId)` tuple and revoke ownership before launching replacement work.

## The reader's browser owns the work

Instead of uploading user PDFs to a hidden server, the [Browser Inspector](browser-rag/inspector.html) commits each artifact locally on explicit clicks (`Parse` → `Chunk` → **BM25** keyword search or **WebGPU** in-browser GPU embeddings → `Retrieve`).

Follow Figure 1 left-to-right to see why stage boundaries matter for everyday usability. Parsing and chunking belong to the loaded PDF, while search results belong to the current question. Clearing a question keeps parsed pages and chunks ready for the next query; clearing or swapping the PDF invalidates every downstream artifact together so nothing from the old document can leak forward.

<figure class="kunling-figure" id="browser-execution-lifecycle-figure">
<div class="diagram-scroll-frame">
<img src="figures/07-browser-execution-lifecycle.svg" alt="A local or sample PDF is parsed and held by the Inspector session. The reader selects lexical or dense retrieval. Results must match the active operation." loading="eager" decoding="async">
</div>
<figcaption>Figure 1 · Client-owned RAG lifecycle: parse bytes into chunks once, branch explicitly into pure-JS BM25 or WebGPU MiniLM retrieval, and gate every worker callback against the active document epoch. <a href="figures/07-browser-execution-lifecycle.svg">Open full-size SVG →</a> · <a href="figures/07-browser-execution-lifecycle.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

<a id="system-functional-decomposition-diagram-nodes-1-6"></a>

Figure 2 maps who owns which piece of state inside the browser tab. The session controller sits at the center so PDF.js parsing workers and compute workers never mutate UI state directly; every worker result passes back through the session’s identity gate first.

<figure class="architecture-figure" aria-label="Reader-owned browser RAG responsibilities">
<iframe src="figures/reader-owned-rag.archify.html?theme=light" title="Interactive map of browser RAG responsibilities" loading="lazy"></iframe>
<figcaption>Figure 2 · Interactive responsibility map: trace how the PDF session mediates between PDF.js parsing, chunking, compute workers, and UI state without cross-worker mutation. <a href="figures/reader-owned-rag.archify.html?theme=light">Open full-size →</a> · <a href="figures/reader-owned-rag.archify.json">Editable JSON</a></figcaption>
</figure>

## Explicit epoch cancellation in JavaScript

Why do we need *three* IDs instead of one boolean `isCancelled` flag? Because a single boolean cannot distinguish a stale result from an earlier PDF (`documentEpoch`), a cancelled retry on the same PDF (`operationId`), or a restarted worker instance (`runtimeId`). Whenever the user swaps documents or cancels, the controller revokes the active tuple *before* triggering abort handlers:

| User Action | Identity Change | Retained Artifacts | Late Worker Result |
| --- | --- | --- | --- |
| **Clear question** | Same `documentEpoch` | Source PDF, chunks, embeddings | Query state reset; source intact |
| **Cancel attempt** | New `operationId` on retry | Prior committed stages (e.g., chunks) | Rejected (`identity-mismatch`) |
| **Replace / clear PDF** | `documentEpoch += 1` | None (fresh session) | Rejected (`identity-mismatch`) |
| **Duplicate terminal** | Active op already closed | Committed result unchanged | Rejected (`no-active-operation`) |

You can replay that exact PDF-swap race locally in 14 lines of JavaScript using `node` against `browser-rag/protocol.mjs` — no PDF file or model download required:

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

Try the stage retention behavior yourself in the live Inspector below: click **Try sample financial PDF**, then **Build source-linked chunks**, then run **Lexical BM25 preview** on `FY2025 total revenue vs FY2024` (top hit: page 2). Click **Clear question** and verify your chunks survive; then click **Clear source** and watch the entire document epoch reset cleanly.

<figure class="architecture-figure" aria-label="Live Browser Inspector">
<iframe src="browser-rag/inspector.html" title="Browser Inspector with source, retrieval and computation notebook" loading="lazy"></iframe>
<figcaption>Figure 3 · Live Inspector: run <strong>Try sample financial PDF</strong> → <strong>Build source-linked chunks</strong> → <strong>Lexical BM25 preview</strong> on <code>FY2025 total revenue vs FY2024</code> (top hit: page 2), then compare <strong>Clear question</strong> vs. <strong>Clear source</strong>. <a href="browser-rag/inspector.html">Open full-size →</a></figcaption>
</figure>

## An enterprise caller needs failure semantics

Killing a stuck worker is subtly tricky: calling `worker.terminate()` halts execution immediately without sending a final callback ([MDN](https://developer.mozilla.org/en-US/docs/Web/API/Worker/terminate)). If you wait for the worker to confirm its own cancellation, the UI hangs forever. As Figure 4 traces, the owning session must record `cancelled` vs. `error` vs. `accepted` itself — the exact client-side counterpart to server-side `X-Request-ID` timeout correlation ([Strata request admission](blog-strata-04-request-admission.html)).

<figure class="architecture-figure" aria-label="Generation attempt ownership and cancellation sequence">
<iframe src="figures/owned-generation.archify.html?theme=light" title="Interactive sequence from generation request to accepted output or cancellation" loading="lazy"></iframe>
<figcaption>Figure 4 · Generation ownership sequence: trace a request from session launch through worker execution to either output-gate acceptance or session-owned cancellation. <a href="figures/owned-generation.archify.html?theme=light">Open full-size →</a> · <a href="figures/owned-generation.archify.json">Editable JSON</a></figcaption>
</figure>

## A public model run with its evidence preserved

An operational receipt records *what actually ran* without overclaiming factual correctness. [Archived run `d75`](05-generation-is-not-verification.html#recorded-run-d75-schema-passed-support-unestablished) kept its exact prompt, token counts, output, and inspection receipt intact — showing that execution passed while leaving table column alignment open for source review.

Figure 5 shows why structured source-cell selection stays on a separate track from free-form text generation: binding metric, period, date, and unit directly to table geometry keeps financial lookups auditable even when no LLM runs.

<figure class="architecture-figure" aria-label="Selecting the correct table cell">
<iframe src="figures/table-cell-selection.archify.html?theme=light" title="Interactive sequence of source-cell extraction and explicit field selection" loading="lazy"></iframe>
<figcaption>Figure 5 · Explicit source-cell path: bind metric, period, date, and unit directly to extracted table geometry independently of free-form LLM drafts (<a href="https://github.com/1235357/nvidia-financial-rag/tree/main/acceptance">Python experiment files</a>). <a href="figures/table-cell-selection.archify.html?theme=light">Open full-size →</a> · <a href="figures/table-cell-selection.archify.json">Editable JSON</a></figcaption>
</figure>

Finally, Figure 6 clarifies the compute and memory split between the two browser tools (**WASM**, WebAssembly, and **WebGPU** run locally inside browser memory limits). The teaching Notebook runs entirely in lightweight JavaScript on a bundled 64-document corpus with zero weight downloads; the Inspector keeps pinned WebGPU embedding and generation weights opt-in so nothing heavy downloads until you explicitly click.

<figure class="kunling-figure" id="browser-wasm-memory-budget-figure">
<div class="diagram-scroll-frame"><img src="figures/07b-browser-wasm-memory-budget.svg" alt="The teaching Notebook can use a bundled corpus and local scoring. The Inspector's dense path explicitly prepares a WebGPU model." loading="eager" decoding="async"></div>
<figcaption>Figure 6 · Browser compute split: the Notebook scores a bundled corpus in pure JS with zero downloads, whereas the Inspector loads pinned WebGPU models only on explicit click. <a href="figures/07b-browser-wasm-memory-budget.svg">Open full-size SVG →</a> · <a href="figures/07b-browser-wasm-memory-budget.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

## What if the previous PDF finishes loading late? {#applied-in-my-project}

In the [Browser Inspector](browser-rag/inspector.html), `protocol.mjs` and `pdf-session.mjs` stamp every operation with its runtime, document epoch, and turn number so a late result from an older PDF cannot overwrite the current screen ([protocol.test.mjs](https://github.com/1235357/1235357.github.io/blob/3ec288e96b5f89b68b89db1059f417c8b41656a8/browser-rag/tests/protocol.test.mjs)). That browser-side receipt pattern mirrors the request-scoped API contracts in [NVIDIA Financial RAG](projects/financial-rag.html).

The Inspector reads text via PDF.js and logs state transitions locally in the browser; for physical page-coordinate geometry with PyMuPDF, inspect the separate Python repository.

<div class="gz-callout is-verify">
<p class="gz-callout-title">What if you cancel and restart on the same PDF?</p>
<p>A reader stays on PDF A, clicks <strong>Cancel</strong> during embedding, and immediately restarts embedding on PDF A. Both attempts share <code>documentEpoch === 0</code>. Which identity check rejects a late message from the cancelled attempt, and what committed artifacts survive?</p>
</div>

<details class="chapter-note">
<summary>Check yourself</summary>
<p>Even with identical <code>documentEpoch</code>, the new attempt carries an incremented <code>operationId</code> (<code>op-2</code> vs. <code>op-1</code>), so the controller still rejects the late callback with <code>identity-mismatch</code>. Source pages and chunks committed before embedding stay intact while partial embeddings are discarded.</p>
</details>
