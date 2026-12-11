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

You ask a question about PDF A, realize it is the wrong document, and switch to PDF B. A result can still arrive from work started on A. If a tab accepts whichever result arrives last, an apparently precise citation can point to a page from the wrong document. In this chapter you can first inspect which artifacts the browser actually accepts, then replay a late result against the same operation controller the browser uses.

## The reader's browser owns the work

Open the [Browser Inspector](browser-rag/inspector.html). Use the synthetic sample to keep the source and the expected path reproducible.

1. Click **Try sample financial PDF**. The browser parses the sample and exposes its source pages. A parsed PDF alone is not an embedding index.
2. Click **Build source-linked chunks** and wait for **Chunked; not embedded**. Type `FY2025 total revenue vs FY2024` in **Question text**, then click **Lexical BM25 preview (no WebGPU)**. Open **Retrieved sources** and inspect the first candidate's page and text. In the bundled sample, the top match is on physical page 2. Its highest rank means the scorer placed it first for these terms.
3. Click **Clear question**. Query results disappear and the source and chunks are still available. Re-enter the same question and run the lexical preview again. Now click **Clear source**. The source, its chunks and the dependent query results are cleared together.

<figure class="kunling-figure" id="browser-execution-lifecycle-figure">
<div class="diagram-scroll-frame">
<img src="figures/07-browser-execution-lifecycle.svg" alt="A local or sample PDF is parsed and held by the Inspector session. The reader selects lexical or dense retrieval. Results must match the active operation." loading="eager" decoding="async">
</div>
<figcaption>The diagram follows the accepted source into two explicitly selected retrieval paths. Each asynchronous operation has its own ownership checks. <a href="figures/07-browser-execution-lifecycle.svg">Open full-size SVG</a> · <a href="figures/07-browser-execution-lifecycle.drawio">Editable Draw.io source</a></figcaption>
</figure>

### System Functional Decomposition (Diagram Nodes 1-6)

A local file and the bundled demo PDF enter the same session. PDF.js extracts the page data, and a separate reader action builds source-linked chunks. From the chunks, the reader can ask for a lexical preview or explicitly prepare and run the WebGPU encoder for dense retrieval. The session commits accepted artifacts at each stage, so the retrieval method and the current source stay visible even when later work is interrupted. Read the [Inspector markup](https://github.com/1235357/1235357.github.io/blob/3ec288e96b5f89b68b89db1059f417c8b41656a8/browser-rag/inspector.html) and the [PDF session](https://github.com/1235357/1235357.github.io/blob/3ec288e96b5f89b68b89db1059f417c8b41656a8/browser-rag/pdf-session.mjs).

<figure class="architecture-figure" aria-label="Reader-owned browser RAG responsibilities">
<iframe src="figures/reader-owned-rag.archify.html?theme=light" title="Interactive map of browser RAG responsibilities" loading="lazy"></iframe>
<figcaption>Open the parser, retrieval and generation nodes to see where each artifact comes from. Data flows through the session. The standalone Python API has its own integration contract. <a href="figures/reader-owned-rag.archify.html?theme=light">Open full-size</a> · <a href="figures/reader-owned-rag.archify.json">Editable JSON</a></figcaption>
</figure>

## Explicit epoch cancellation in JavaScript

A document epoch identifies one source revision. An operation ID distinguishes separate attempts on that revision. A runtime ID distinguishes worker incarnations. The controller also checks the operation type, protocol version, event sequence, stage and payload before it accepts an event. When the source changes, the session revokes the pending attempt before it signals its abort handler. This ordering matters because subscriptions and abort listeners can run while the state transition is underway. [Operation controller](https://github.com/1235357/1235357.github.io/blob/3ec288e96b5f89b68b89db1059f417c8b41656a8/browser-rag/protocol.mjs)

Save this fixture as `replay-owner.mjs` in a checkout root and run `node replay-owner.mjs`. It injects two synthetic messages into the real controller. It needs neither a PDF nor an encoder.

```js
import { createController } from './browser-rag/protocol.mjs';

const controller = createController('runtime-a');
const a = controller.begin('ingest');
controller.replaceDocument();
const b = controller.begin('ingest');

function indexed(identity) {
  return {
    ...identity, kind: 'result', stage: 'index', seq: 1,
    payload: { data: { indexedPages: 2 } },
  };
}

console.log(a.documentEpoch, b.documentEpoch);
console.log(controller.accept(indexed(a)));
console.log(controller.accept(indexed(b)));
console.log(controller.snapshot().terminal.operationId);
```

The epochs are `0 1`. A returns `{ accepted: false, reason: 'identity-mismatch' }`, B returns `{ accepted: true }`, and the terminal operation is `op-2`. Send B's terminal event again after those lines. It returns `no-active-operation` because the accepted terminal event already closed the attempt. [Protocol regression cases](https://github.com/1235357/1235357.github.io/blob/3ec288e96b5f89b68b89db1059f417c8b41656a8/browser-rag/tests/protocol.test.mjs)

<figure class="architecture-figure" aria-label="Live Browser Inspector">
<iframe src="browser-rag/inspector.html" title="Browser Inspector with source, retrieval and computation notebook" loading="lazy"></iframe>
<figcaption>Repeat the first exercise here or <a href="browser-rag/inspector.html">open the Inspector full-size</a>. The host's build profile controls which model actions are available.</figcaption>
</figure>

## An enterprise caller needs failure semantics

A browser can stop a worker immediately with `terminate()`. The worker may have no chance to send a final message. The Inspector therefore assigns cancellation to the session that owns the attempt. A caller can distinguish cancellation, a failed computation, and a completed result. A later retrieval can reuse artifacts that the cancelled attempt did not own. [Worker termination](https://developer.mozilla.org/en-US/docs/Web/API/Worker/terminate) · [PDF session](https://github.com/1235357/1235357.github.io/blob/3ec288e96b5f89b68b89db1059f417c8b41656a8/browser-rag/pdf-session.mjs)

<figure class="architecture-figure" aria-label="Generation attempt ownership and cancellation sequence">
<iframe src="figures/owned-generation.archify.html?theme=light" title="Interactive sequence from generation request to accepted output or cancellation" loading="lazy"></iframe>
<figcaption>Trace a generation attempt from launch to the output gate. The figure depicts responsibilities in the implementation. <a href="figures/owned-generation.archify.html?theme=light">Open full-size</a> · <a href="figures/owned-generation.archify.json">Editable JSON</a></figcaption>
</figure>

The same question arises in a continuously running service. A timed-out inference request can leave work queued or still running. In the [Strata request-admission case](blog-strata-04-request-admission.html), the first step is to find which layer accepted the request and whether the upstream recorded a completion. In the browser, check the active source and operation before accepting an artifact. Across a service boundary, correlate observations from the gateway and worker by request identity. Each layer can establish the status it observed.

## A public model run with its evidence preserved

[Archived public browser run `d75`](05-generation-is-not-verification.html#recorded-run-d75-schema-passed-support-unestablished) retained the request's source context, model output and validation result. The output passed its schema check. The proposed figures still needed independent verification against the filing's headers, periods and units. The result of the execution check tells you what the browser ran and accepted. The result of inspecting a source column tells you whether the claim is supported.

<figure class="architecture-figure" aria-label="Selecting the correct table cell">
<iframe src="figures/table-cell-selection.archify.html?theme=light" title="Interactive sequence of source-cell extraction and explicit field selection" loading="lazy"></iframe>
<figcaption>The illustrated PyMuPDF experiments used row and column geometry plus explicit metric, period, date and unit selection. The Inspector's separate explicit-field lookup starts from its own PDF.js records. <a href="https://github.com/1235357/nvidia-financial-rag/tree/main/acceptance">Python experiment files</a> · <a href="figures/table-cell-selection.archify.html?theme=light">Open full-size</a> · <a href="figures/table-cell-selection.archify.json">Editable JSON</a></figcaption>
</figure>

<figure class="kunling-figure" id="browser-wasm-memory-budget-figure">
<div class="diagram-scroll-frame"><img src="figures/07b-browser-wasm-memory-budget.svg" alt="The teaching Notebook can use a bundled corpus and local scoring. The Inspector's dense path explicitly prepares a WebGPU model." loading="lazy" decoding="async"></div>
<figcaption>Use the Notebook's bundled corpus to see score calculations. Use the Inspector to trace results back to a chosen PDF. <a href="figures/07b-browser-wasm-memory-budget.svg">Open full-size SVG</a> · <a href="figures/07b-browser-wasm-memory-budget.drawio">Editable Draw.io source</a></figcaption>
</figure>

**Try a new case.** The reader stays on PDF A, cancels an embedding attempt, and immediately starts embedding A again. Both attempts belong to the same document epoch. Predict which check rejects the first attempt's late result. Then modify the replay to call `controller.cancel()` in place of `controller.replaceDocument()` and run it again.

<details class="chapter-note">
<summary>Check your prediction</summary>
<p>The two epochs now match. The new attempt owns a different operation ID, so the old result still returns <code>identity-mismatch</code>. The session can retain source chunks while it discards the cancelled attempt's partial embeddings.</p>
</details>
