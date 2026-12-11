---
title: "A RAG answer needs an execution contract"
aliases: [Client-owned browser RAG, WebGPU worker epochs, and opt-in BM25 preview]
category: technical-article
domain: financial-rag
status: published
created: 2026-10-11
updated: 2026-12-10
source_type: implementation-and-official-documentation-review
metadata_version: 2
tags: [nu-mscs, type/article, domain/financial-rag, observability, browser-rag, software-design]
---

# A RAG answer needs an execution contract

> **Scope guardrail:** Running PDF parsing, UTF-16 chunking, lexical BM25, or WebGPU embeddings directly inside the reader's browser eliminates server-upload blind spots; it still requires strict worker lifecycle ownership, pinned model hashes, and explicit separation between WebGPU dense vectors and opt-in lexical modes.

**Question.** Why should a browser-based RAG runtime freeze an epoch token on every user click and refuse to run CPU fallbacks silently when WebGPU fails?

Inside a single browser tab, asynchronous pipelines run across PDF.js workers, IndexedDB caches, WebGPU shader kernels, and optional Qwen generation workers. Without explicit state ownership:

- clicking **Cancel** or switching PDFs leaves an in-flight embedding job alive that overwrites the new session seconds later;
- falling back silently from failed WebGPU embeddings to approximate keyword heuristics disguises a GPU hardware failure as semantic vector search; and
- failing upstream model asset verification (`~816 MB` weights) leaves stale UI buttons claiming readiness.

<div class="def-card-swiss">
  <div class="def-meta"><span class="def-kicker">BROWSER RUNTIME · CLIENT OWNERSHIP</span><strong class="def-term">Isolated Workers + Epoch Guard</strong></div>
  <div class="def-body">Each browser session is guarded by a single active operation epoch, verified asset SHA-256 checksums, explicit user triggers between <strong>WebGPU Dense Search</strong> and opt-in <strong>Pure-JS Okapi BM25</strong>, and a clean failure boundary that never discards inspected evidence on upstream errors.</div>
</div>

<div class="notebook-callout">
<span><strong>▶ Try this directly in the WebGPU PDF Lab or Jupyter Notebook:</strong> Load the built-in synthetic demo PDF in zero seconds without uploading files, then test pure-JS BM25 preview alongside WebGPU dense vectors.</span>
<a href="browser-rag/inspector.html">Open WebGPU PDF Lab →</a>
</div>

## The reader's browser owns the work

Read the diagram first before examining worker code or live Archify views. Every action in the reader's tab progresses strictly through explicit stage commits (`PDF parsed` → `UTF-16 chunks` → `IndexedDB` → explicit `WebGPU` OR opt-in `BM25` → `Epoch lock`):

<figure class="kunling-figure" id="browser-execution-lifecycle-figure">
<div class="diagram-scroll-frame">
<img src="figures/07-browser-execution-lifecycle.svg" alt="Browser RAG lifecycle diagram showing Local/Demo PDF -> PDF.js Worker (UTF-16 Spans) -> IndexedDB Store -> parallel WebGPU MiniLM dense vectors and opt-in Pure-JS BM25 -> Epoch UI Lock blocking stale callbacks." loading="eager" decoding="async">
</div>
<figcaption>Figure 1 · Browser RAG runtime separating PDF.js span extraction, opt-in BM25 preview, WebGPU dense embeddings, and epoch-locked UI commits. <a href="figures/07-browser-execution-lifecycle.svg">Open full-size SVG →</a> · <a href="figures/07-browser-execution-lifecycle.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

### System Functional Decomposition (Diagram Nodes 1-6)

<ol class="process">
  <li><strong>Parse Local or Synthetic Bytes</strong><span>Read local PDF files or the built-in synthetic Horizon Photonics demo PDF cleanly inside PDF.js without external uploads.</span></li>
  <li><strong>Commit UTF-16 Span Chunks</strong><span>Build overlapping chunks on exact UTF-16 boundaries and persist accepted records inside browser memory / IndexedDB.</span></li>
  <li><strong>Verify Asset SHA-256 Digest</strong><span>Validate pinned ONNX/WebGPU weights and tokenizer manifests byte-for-byte before initializing compute kernels.</span></li>
  <li><strong>Branch Explicitly: WebGPU vs. BM25</strong><span>Keep dense WebGPU embeddings strictly fail-closed; offer Pure-JS Okapi BM25 only via its own explicit opt-in trigger.</span></li>
  <li><strong>Enforce Monotonic Operation Epoch</strong><span>Increment an epoch ID on Cancel or file switch so stalled background promises drop silently without mutating UI state.</span></li>
  <li><strong>Preserve Evidence Across Failures</strong><span>Keep inspectable source chunks visible even if optional native Qwen generation aborts or hits GPU memory limits.</span></li>
</ol>

<figure class="architecture-figure" aria-label="Current reader-owned browser RAG responsibilities">
<div class="figure-heading"><span class="figure-status">IMPLEMENTED RESPONSIBILITIES / VERIFIED SOURCE</span><h3>One owned source. Separate computation and answer gates.</h3><p>Follow the selected PDF through parser records, retrieval, context, Qwen and raw-output inspection. The explicit-field lookup and static preparation have separate contracts.</p></div>
<iframe src="figures/reader-owned-rag.archify.html?theme=light" title="Archify overview of implemented reader-owned RAG responsibilities" loading="lazy"></iframe>
<figcaption>Current source architecture, aligned with the verified browser-rag source tree. Arrows summarize owned relationships, including session-mediated data flow; they do not connect workers directly or establish native financial acceptance. Editable <a href="figures/reader-owned-rag.archify.json">JSON</a> · <a href="figures/reader-owned-rag.archify.html?theme=light">Open full-size →</a>. The Python API is a separate integration surface and is not called by this lab.</figcaption>
</figure>

## Explicit epoch cancellation in JavaScript

Notice how tiny and deterministic a monotonic operation guard is inside `browser-rag/`. Any new action or cancellation advances `activeEpoch`, immediately invalidating late results from stale workers:

```javascript
let activeEpoch = 0;

export function runScopedAction(label, workFn, commitFn) {
  const myEpoch = ++activeEpoch;
  const controller = new AbortController();
  return workFn(controller.signal).then((payload) => {
    if (myEpoch !== activeEpoch || controller.signal.aborted) {
      return { committed: false, reason: `stale epoch ${myEpoch} != ${activeEpoch}` };
    }
    commitFn(payload);
    return { committed: true, epoch: myEpoch, label };
  });
}
```

<figure class="architecture-figure" aria-label="Interactive reader-owned RAG computation lab">
<div class="figure-heading"><span class="figure-status">BROWSER COMPUTATION LAB / SOURCE-OWNED SESSION</span><h3>Question → outcome → computation notebook</h3></div>
<iframe src="browser-rag/inspector.html" title="Question, answer and expandable RAG computation notebook" loading="lazy"></iframe>
<details class="chapter-note"><summary>How to use this lab and interpret its result</summary><p>Select a small local PDF or click <strong>Try sample financial PDF</strong>, build chunks, run <strong>Lexical BM25 preview</strong> without WebGPU or explicitly encode passages, retrieve a question and inspect its context. The public build enables native generation and a separately labeled explicit-field Net income lookup after parsing.</p></details><figcaption>Figure 1 · The actual inspector. Model actions are explicit; a first Qwen run prepares approximately 816 MB of verified assets. A generated draft still needs source review. <a href="browser-rag/inspector.html">Open full-size →</a>. This iframe uses the build profile selected by its host.</figcaption>
</figure>

## An enterprise caller needs failure semantics

Whether a request originates inside a browser tab or hits an HTTP gateway, callers rely on unambiguous separation between **semantic refusal**, **cancelled attempt**, and **runtime error**. If WebGPU device initialization fails on a headless browser or older laptop, the UI fails loudly and points the user to either inspect verified WebGPU logs or invoke the explicitly labeled Pure-JS BM25 preview (`bm25-retrieval.mjs`) — never masking the hardware refusal silently.

<figure class="architecture-figure" aria-label="Generation attempt ownership and cancellation sequence">
<div class="figure-heading"><span class="figure-status">CODE-SOURCED CONTRACT / VERIFIED CORE</span><h3>One attempt owns its messages and output</h3><p>Launch, execute, inspect and revoke across the session, worker transport, fresh worker, native runtime and output gate.</p></div>
<iframe src="figures/owned-generation.archify.html?theme=light" title="Archify sequence of owned financial generation" loading="lazy"></iframe>
<figcaption>Figure 2 · Original Archify figure traced to seven committed source files. Deterministic showcase validation and strict artifact provenance pass; browser visual review is separate from Archify's external browser gate. This is a code-sourced contract illustration, not repository-provenance or runtime acceptance. <a href="figures/owned-generation.archify.html?theme=light">Open full-size →</a> · <a href="figures/owned-generation.archify.json">Editable JSON</a>.</figcaption>
</figure>

## A public model run with its evidence preserved

Notice the companion boundary below: PyMuPDF/Python server-side table selectors and client-side PDF.js lookups follow separate explicit contracts so raw table geometry never silently leaks unverified answers into prose generation:

<figure class="architecture-figure" aria-label="Source-bound Net income cells and explicit field selection">
<div class="figure-heading"><span class="figure-status">EXECUTED LOCAL EXPERIMENT / ARTIFACT DIGEST AUDIT</span><h3>Bind the column before selecting the value</h3><p>The bounded Python experiment separates raw lexical coverage, source-cell geometry and exact metric/period/date/unit selection. The Net income sidecar explicitly leaves Revenue uncovered.</p></div>
<iframe src="figures/table-cell-selection.archify.html?theme=light" title="Archify sequence of source cells and explicit field selection" loading="lazy"></iframe>
<figcaption>Figure 3 · Original Archify illustration of the two executed Python increments. Its creation-stage audit bound local scripts and immutable receipts by SHA-256; the source was uncommitted at that delivery, so native Archify repository-source verification was unsupported. The experiment scripts are now published in <a href="https://github.com/1235357/nvidia-financial-rag/tree/main/acceptance">the published API acceptance suite</a>. The separate browser PDF.js lookup is implemented below; these PyMuPDF cells are not fed into browser retrieval or generation. <a href="figures/table-cell-selection.archify.html?theme=light">Open full-size →</a> · <a href="figures/table-cell-selection.archify.json">Editable JSON</a>.</figcaption>
</figure>

<div class="compare-pair">
  <div class="compare-card is-positive">
    <p class="compare-badge">VERIFIED PATTERN · EPOCH GUARD + EXPLICIT OPT-IN</p>
    <p class="compare-title">Cancel stale workers via epoch ID and keep BM25 explicitly separated</p>
    <p>Every async run validates its active epoch before writing DOM state; WebGPU stays fail-closed while zero-GPU browsers can explicitly opt into labeled BM25 preview.</p>
  </div>
  <div class="compare-card is-negative">
    <p class="compare-badge">COMMON ANTI-PATTERN · SILENT CPU FALLBACK</p>
    <p class="compare-title">Silently swapping failed GPU embeddings with lexical keywords in the background</p>
    <p>Masks WebGPU shader or byte-hash failures so engineers misattribute ranking regressions to model quality instead of runtime configuration.</p>
  </div>
</div>

<details class="audit-drawer">
  <summary>Implementation Provenance, Byte-Digest Audits &amp; Historical Browser Acceptance Receipts</summary>
  <div class="audit-drawer-body">
    <p>Static asset verification checks ONNX weights, tokenizer files, and worker scripts against pinned SHA-256 checksums in local acceptance suites (including exact MiniLM tokenizer/model verification and optional ~816 MB Qwen asset staging inside the public HTTPS build). Headless test runs without GPU hardware report explicit WebGPU initialization refusal without executing silent CPU embedding fallbacks.</p>
  </div>
</details>

<figure class="kunling-figure" id="browser-wasm-memory-budget-figure">
<div class="diagram-scroll-frame"><img src="figures/07b-browser-wasm-memory-budget.svg" alt="Browser RAG memory budget contrasting zero-download 64-document instant retrieval against opt-in 384-d local ONNX WebGPU execution with graceful fallback" loading="eager" decoding="async"></div>
<figcaption><strong>Figure 4 — Browser RAG Memory Budget: <code>64</code>-Doc Instant Retrieval vs. Opt-In <code>384-d</code> ONNX.</strong> Keeping initial page load instant while offering side-by-side rank comparison when a visitor opts into local neural embeddings. <a href="figures/07b-browser-wasm-memory-budget.svg">Open full-size SVG →</a> · <a href="figures/07b-browser-wasm-memory-budget.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

<aside class="summary-card" aria-label="Key engineering takeaways">
  <p class="summary-kicker">KEY ENGINEERING TAKEAWAYS</p>
  <div class="summary-grid">
    <div class="summary-item"><strong>1. One Active Epoch Per Session</strong><p>Stamp every worker call with a monotonic counter so late resolves never corrupt newer PDF state.</p></div>
    <div class="summary-item"><strong>2. Zero Silent Mode Fallback</strong><p>Keep WebGPU dense indexing and Pure-JS BM25 visibly separated on explicit UI buttons.</p></div>
    <div class="summary-item"><strong>3. Fail With Evidence Intact</strong><p>Preserve parsed chunks and retrieved provenance even when optional generation refuses or faults.</p></div>
  </div>
</aside>

<div class="gz-callout is-verify">
<p class="gz-callout-title">Unseen-Case Self-Check (Predict Before Inspecting)</p>
<p>A user clicks <strong>Embed with MiniLM</strong> on a 40-page PDF, realizes it was the wrong year, and immediately loads a 2-page PDF and clicks <strong>Clear / Cancel</strong>. Ten seconds later, the WebGPU worker finishes encoding page 40 of the first PDF. Without an epoch check, what corrupts in the UI — and how does <code>myEpoch !== activeEpoch</code> handle it?</p>
</div>

<details class="chapter-note">
<summary>Check your prediction: stale write quarantine via epoch guard</summary>
<p>Without epoch checking, the late WebGPU callback writes 40-page vectors from the cancelled PDF directly into the empty/new 2-page session, silently cross-contaminating subsequent retrieval hits. Comparing <code>myEpoch !== activeEpoch</code> drops the late payload immediately before touching IndexedDB or DOM state.</p>
</details>
