---
title: "One financial question, two software lifecycles"
aliases: [RAG lifecycles and source inspection]
category: technical-article
domain: financial-rag
status: published
created: 2026-10-07
updated: 2026-12-10
source_type: implementation-and-primary-documentation
metadata_version: 2
tags: [nu-mscs, type/article, domain/financial-rag, architecture, learning]
---

# One financial question, two software lifecycles

A reader asks, “What was NVIDIA's annual revenue in FY2025?” Retrieval returns three passages: the right number, a footnote, and a nearly identical prior-year table. When a draft cites the wrong table, you have two completely separate places to inspect.

First check **offline document preparation**: when the filing was turned into searchable passages on disk, did the parser keep each table’s fiscal period, page number, row label, and unit intact? Next check **online query serving**: given that prepared index, which passages did this single question retrieve and pass forward? Separating those two lifecycles stops indexing bugs from looking like prompt bugs.

<div class="notebook-callout">
<span><strong>Try it live:</strong> Run the guided search in the Notebook, inspect the top passage and its source page, then lower the context budget to see retrieval stay identical while the packed prompt shrinks.</span>
<a href="browser-rag/notebook.html#first-search">Open the guided search →</a>
</div>

## Choosing RAG vs. fine-tuning vs. long context

Before building a **Retrieval-Augmented Generation (RAG)** pipeline — a system that looks up relevant source passages before answering instead of relying on memorized model weights — check whether your problem actually needs retrieval rather than weight updates or raw long-context prompting ([Anyscale RAG Basics](https://docs.anyscale.com/rag/basics)).

Read the decision diagram below from left to right. The left column shows RAG keeping documents outside the model so a new quarterly filing requires re-indexing only the changed pages; the middle column shows **fine-tuning** (updating model weights with adapters such as **LoRA**, Low-Rank Adaptation), which adapts style or terminology yet freezes knowledge at the training cutoff; the right column shows **long-context prompting**, which pastes entire documents into every request and pays for every token again on every turn.

<figure class="kunling-figure" id="rag-vs-finetuning-figure">
<div class="diagram-scroll-frame">
<img src="figures/00-rag-vs-finetuning-longcontext.svg" alt="Decision diagram comparing RAG pipelines (live updates, zero weight retraining, audited spans), fine-tuning (weight updates for style and jargon, stale after training cutoff), and long-context prompting (quadratic prefill cost and lost-in-the-middle risk)." loading="eager" decoding="async">
</div>
<figcaption>Figure 1 · Compare update freshness, citation auditability, and per-query token cost left-to-right across RAG, fine-tuning, and long context. Choose RAG whenever facts change faster than weights can retrain. <a href="figures/00-rag-vs-finetuning-longcontext.svg">Open full-size SVG →</a> · <a href="figures/00-rag-vs-finetuning-longcontext.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

| Strategy | Best For | Failure Mode on Live Filings | Cost Profile |
| --- | --- | --- | --- |
| **RAG Pipeline** | Mutable policies, SEC filings, audited citations | Broken chunks or missing period filters | Build once; small top-k prefill per query |
| **Fine-Tuning (LoRA)** | Jargon, output format, embedding alignment | Static cutoff; stale on every new filing | GPU training run + still needs RAG for live facts |
| **Long Context** | Ad-hoc inspection of 1–2 short documents | Quadratic prefill cost + middle-context drops | Full document token bill on every query |

Why not skip indexing and paste the whole filing into the prompt? Look at the token bill for **prefill** — the upfront step where the language model reads all input tokens before producing the first output word:

<div class="hchart" role="img" aria-label="Illustrative prompt of 500 tokens with two passages, or 2,640 tokens with the whole source">
  <p class="hchart-title">Worked prompt budget: 140-token question + evidence</p>
  <div class="hchart-row is-hi"><span class="hchart-label">Two 180-token passages</span><div class="hchart-track"><span class="hchart-fill" style="--w:18.94%"></span></div><strong class="hchart-val">500 tokens</strong></div>
  <div class="hchart-row"><span class="hchart-label">Full 2,500-token filing</span><div class="hchart-track"><span class="hchart-fill" style="--w:100%"></span></div><strong class="hchart-val">2,640 tokens</strong></div>
</div>

Two 180-token passages plus a 140-token instruction take `500` tokens — 5.3× smaller than sending a `2,500`-token filing on every question. Retrieval saves prefill cost and reduces distracting text whenever the answer lives inside **top-k** (the small fixed number of highest-ranked passages kept for a query). Full-document reads still make sense when you genuinely need a full-document synthesis across every page of one short file.

## Offline work creates a reusable representation

Follow the top lane from one filing to saved passages, then start again on the lower lane with one question. Both lanes meet only at the frozen index snapshot.

In Figure 2, notice why the two lanes do not share a single request loop. The top lane runs only when source filings arrive or change: it extracts text, cuts chunks, runs an **embedding model** (a neural network that turns text into numeric vectors so similar meanings sit near each other), and writes a **vector store**. The bottom lane runs on every incoming question: it embeds the question, fetches the closest top-k passages, and passes them through a threshold gate before any language model writes a word.

<figure class="kunling-figure" id="rag-anyscale-architecture-figure">
<div class="diagram-scroll-frame">
<img src="figures/01-rag-anyscale-architecture.svg" alt="Two-phase Anyscale RAG architecture diagram separating offline build time (filings cloud, stacked pages, stacked chunks, sloped embedding model, shared vector DB) from the five-step online request path ending in a threshold gate, cited answer, or safe refusal." loading="eager" decoding="async">
</div>
<figcaption>Figure 2 · Two-phase RAG architecture: the top lane parses, chunks, and embeds filings once into a vector store; the bottom lane encodes one query, ranks top-k candidates, routes weak scores to REFUSE, and optionally drafts a cited reply (<a href="https://docs.anyscale.com/rag/basics">Anyscale RAG Basics</a>). <a href="figures/01-rag-anyscale-architecture.svg">Open full-size SVG →</a> · <a href="figures/01-rag-anyscale-architecture.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

### Six steps from raw PDF to gated passages {#system-functional-decomposition-diagram-nodes-1-6}

<ol class="process">
  <li><strong>Parse Sources</strong><span>Extract per-page text in <strong>UTF-16</strong> code units (JavaScript’s native 16-bit character offsets) without losing page numbers or table layout.</span></li>
  <li><strong>Chunk with Spans</strong><span>Split paragraphs and intact table rows while recording exact <code>[start, end)</code> character offsets back to the page.</span></li>
  <li><strong>Freeze Snapshot</strong><span>Embed passages with one pinned encoder and seal the index under a <strong>SHA-256</strong> cryptographic hash fingerprint.</span></li>
  <li><strong>Encode Query</strong><span>Embed the incoming question using the exact encoder recorded in the snapshot.</span></li>
  <li><strong>Rank &amp; Gate</strong><span>Score top-k <code>(text, source)</code> tuples and branch to <code>REFUSE</code> when support falls below threshold.</span></li>
  <li><strong>Synthesize (Opt-In)</strong><span>Feed only approved passages into a constrained prompt that cites chunk IDs.</span></li>
</ol>

Figure 3 zooms in on the boundary between those two lanes. If you re-parse PDFs inside the online API, a minor parser upgrade or stray file edit silently shifts chunk boundaries between two identical queries. Freezing an immutable, hash-stamped snapshot offline lets the online service answer with bounded latency while knowing the exact document revision behind every citation.

<figure class="kunling-figure" id="online-vs-offline-lifecycles-figure">
<div class="diagram-scroll-frame">
<img src="figures/01b-online-vs-offline-lifecycles.svg" alt="Lifecycle boundary diagram comparing offline SHA-256 versioned snapshot builds against bounded-latency online queries reading the immutable snapshot without reparsing PDFs." loading="eager" decoding="async">
</div>
<figcaption>Figure 3 · Snapshot boundary: the upper lane runs only when filings change and writes an immutable SHA-256 snapshot; the lower lane serves bounded-latency queries by reading that snapshot without reparsing PDFs. <a href="figures/01b-online-vs-offline-lifecycles.svg">Open full-size SVG →</a> · <a href="figures/01b-online-vs-offline-lifecycles.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

This minimal Python sketch makes that boundary concrete. `build_offline_snapshot` encodes pages once and stamps both a content digest and `encoder_name`; `query_online` scores the frozen tuple and explicitly returns `EVIDENCE_ONLY` or `REFUSE` with `answer: None` whenever no language model is enabled:

```python
import hashlib
from dataclasses import dataclass

@dataclass(frozen=True)
class IndexSnapshot:
    index_id: str
    encoder_name: str
    chunks: tuple[dict, ...]

def build_offline_snapshot(pages: list[str], encoder, doc_id: str) -> IndexSnapshot:
    chunks = [
        {"doc_id": doc_id, "page": i, "text": s, "vec": encoder(s)}
        for i, p in enumerate(pages, 1) if (s := p.strip())
    ]
    digest = hashlib.sha256("|".join(c["text"] for c in chunks).encode()).hexdigest()[:12]
    return IndexSnapshot(f"{doc_id}-{digest}", "bge-small-en-v1.5", tuple(chunks))

def query_online(snap: IndexSnapshot, q: str, encoder, threshold: float = 0.78, k: int = 3) -> dict:
    qv = encoder(q)
    ranked = sorted(((sum(a * b for a, b in zip(qv, c["vec"])), c) for c in snap.chunks), key=lambda x: x[0], reverse=True)
    kept = [c for s, c in ranked[:k] if s >= threshold]
    return {"mode": "EVIDENCE_ONLY" if kept else "REFUSE", "answer": None, "evidence": kept or [ranked[0][1]]}
```

## The actual request contract

Look at the five-step online path in Figure 4. Steps 1–3 embed the query, look up candidate vectors, and pack the top-k `(text, source)` tuples. Steps 4–5 hand those passages to a prompt template and an LLM (**Large Language Model**). Keeping steps 1–3 inspectable on their own means you can audit which passages were found — and whether they cover the right year — even when generation is turned off.

<figure class="kunling-figure" id="anyscale-quickstart-e2e-figure">
<div class="diagram-scroll-frame">
<img src="figures/01c-anyscale-quickstart-e2e.svg" alt="Anyscale 5-step RAG blueprint: Query → Embedding Model → Vector DB top-k tuple stack → Prompt Template → Ray Serve LLM → Cited Response." loading="eager" decoding="async">
</div>
<figcaption>Figure 4 · Five-step online path: query embedding, vector lookup, and top-k tuple assembly (steps 1–3) produce inspectable evidence before the prompt template and language model (steps 4–5) ever run. <a href="figures/01c-anyscale-quickstart-e2e.svg">Open full-size SVG →</a> · <a href="figures/01c-anyscale-quickstart-e2e.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

**Current answer status:** Generation is <strong>OFF</strong> in the default local profile: `/v1/query` returns candidate evidence, not a generated revenue answer. In the saved baseline configuration recorded on `2026-10-04`, a strict grounding threshold enforces <strong>REFUSE</strong> when period evidence is incomplete — yielding <strong>no answer released</strong> rather than guessing totals (see <a href="#a-real-failure-at-the-generation-boundary">a real failure at the generation boundary</a> below).

Click any node in Figure 5 to trace how the implemented Python retrieval path keeps offline indexing (`chunks → passage encoder → index`) completely separate from online request handling (`query encoding → ranking → evidence/context`).

<figure class="architecture-figure" id="current-architecture" aria-label="Current Python-hosted retrieval architecture">
<div class="figure-heading"><span class="figure-status">01 / CURRENT IMPLEMENTATION</span><h3>Build once. Inspect each request.</h3><p>Offline: chunks → passage encoder → index. Online: query encoding → ranking → evidence/context.</p></div>
<iframe src="figures/two-lifecycles.archify.html?theme=light" title="Interactive current retrieval architecture — generation is off" loading="lazy"></iframe>
<figcaption>Figure 5 · Interactive responsibility map: click any node to compare offline build inputs against online retrieval outputs while default generation stays OFF. <a href="figures/two-lifecycles.archify.html?theme=light">Open full-size →</a> · <a href="figures/two-lifecycles.archify.json">Editable JSON</a> · <a href="figures/two-lifecycles.drawio">Download Draw.io XML</a> · <a href="figures/two-lifecycles.puml">PlantUML source</a>.</figcaption>
</figure>

## A real failure at the generation boundary

Why keep generation opt-in until retrieval passes inspection? When an index holds both FY2024 and FY2025 tables, keyword or vector overlap can rank a quarterly or prior-year passage first. Wiring generation directly to top-1 similarity lets the model fluently copy a real printed number from the wrong reporting column — producing an answer that looks grounded and even includes a real citation, yet answers the wrong year.

<div class="compare-pair">
  <div class="compare-card is-positive">
    <p class="compare-badge">Separated build &amp; query</p>
    <p class="compare-title">Freeze build artifacts separately and inspect top-k spans first</p>
    <p>Pin chunk SHA-256 and encoder identity offline, log scored tuples online, and return structured <code>REFUSE</code> when fiscal qualifiers are missing.</p>
  </div>
  <div class="compare-card is-negative">
    <p class="compare-badge">Mixed runtime &amp; blind fallback</p>
    <p class="compare-title">Re-chunk PDFs per request and let LLM weights fill missing facts</p>
    <p>Mixing parsing into online requests hides index drift and lets memorized weights invent numbers whenever retrieval misses the target row.</p>
  </div>
</div>

## Why can I see the PDF but still get no search results? {#applied-in-my-project}

In [NVIDIA Financial RAG](projects/financial-rag.html), I separated offline passage preparation (checked against a manifest file list) from online `/v1/query` serving, which defaults to evidence-only retrieval. The [Browser Inspector](browser-rag/inspector.html) and [Notebook](browser-rag/notebook.html) enforce the same visible checkpoints locally: loading a PDF stops at `Extracted; not indexed`, then you explicitly build UTF-16 chunks, and only then run **BM25** (keyword matching) or **WebGPU** (in-browser GPU) embeddings. Seeing text on screen never means the search index has been built yet.

Figure 6 shows why the browser lab splits work across three execution contexts instead of doing everything on the UI thread: the main thread handles clicks and renders state, a PDF worker parses raw bytes, and a compute worker runs chunking and embeddings so heavy math cannot freeze the page.

<figure class="architecture-figure" id="browser-architecture" aria-label="October 9 planned browser-native topology, preserved history">
<div class="figure-heading"><span class="figure-status planned">02 / BROWSER WORKER TOPOLOGY</span><h3>The reader's device owns the computation.</h3><p>Separates main-thread UI, PDF parsing, and compute workers; see epoch rules in <a href="07-operational-receipts.html#the-readers-browser-owns-the-work">Chapter 07</a>.</p></div>
<iframe src="figures/browser-native.archify.html?theme=light" title="Historical October 9 planned browser-native topology" loading="lazy"></iframe>
<figcaption>Figure 6 · Client-side worker split: local PDFs and the opt-in synthetic demo enter the same PDF.js parser and compute worker via main-thread proxying. <a href="figures/browser-native.archify.html?theme=light">Open full-size →</a> · <a href="figures/browser-native.archify.json">Editable JSON</a> · <a href="07-operational-receipts.html#the-readers-browser-owns-the-work">Worker contracts →</a>.</figcaption>
</figure>

Try the two-stage handoff right here: click **Try sample financial PDF** (the fictional Horizon Photonics report) or choose a local PDF from your computer, notice the status stops at `Extracted; not indexed`, then click **Build source-linked chunks** before running a search. Once you find a number, click the result to check its row and year against the original page text.

<figure class="architecture-figure" id="browser-source-lab" aria-label="Current embedded browser lab, capabilities selected by build profile">
<div class="figure-heading"><span class="figure-status">03 / EMBEDDED LAB · TRY SAMPLE OR LOCAL PDF</span><h3>Choose bytes. Ask. Inspect the source.</h3></div>
<iframe src="browser-rag/inspector.html" title="Browser RAG lab — sourced candidates, explicit generation and separate lookup" loading="lazy"></iframe>
<figcaption>Each click commits one explicit artifact (Extracted; not indexed, then chunked, then embedded) before retrieval or optional generation. <a href="browser-rag/inspector.html">Open full-size →</a> · <a href="07-operational-receipts.html">Execution contracts →</a>.</figcaption>
</figure>

That same offline-build / online-guard boundary carries across five different retrieval architectures in this portfolio — from browser PDFs to SQLite **WAL/FTS5** (Write-Ahead Logging and Full-Text Search) ledgers and distributed **Ray Data** pipelines:

| Regime | Store | Pre-LLM Guard | Deep-Dive |
| :--- | :--- | :--- | :--- |
| **Browser Evidence RAG** | PDF.js + BM25 / WebGPU MiniLM | UTF-16 offsets + SHA-256 model lock | [Notebook](browser-rag/notebook.html) |
| **SQL RBAC Hybrid** | SQLite WAL + FTS5 + `bge-m3` | Role pre-filter before rank fusion | [WeFlow Ch. 02](blog-weflow-02-rbac-ledger.html) |
| **Lossless Ledger** | Append-only SQLite turns | Privacy matrix + provenance rank | [WeFlow Ch. 02](blog-weflow-02-rbac-ledger.html) |
| **Precondition Docs** | Live HTML SHA-256 archive | 3-valued `MISSING/FAILED/MET` gate | [CS 496](blog-cs496-evidence-agent.html) · [Zebra](blog-zebra-techdocs.html) |
| **Ray &amp; SQL RAG** | Ray Data + typed SQL | Prefix routing + deterministic math | [Ch. 09](09-structured-data-rag.html) · [Ch. 10](10-production-scalability.html) |

The two-lifecycle design follows [Anyscale RAG Basics](https://docs.anyscale.com/rag/basics).

<div class="gz-callout is-verify">
<p class="gz-callout-title">Try a different failure: mismatched encoders</p>
<p>Offline ingestion upgrades from <code>bge-small-en-v1.5</code> (384-d) to <code>bge-large-en-v1.5</code> (1024-d) and writes new vectors, while the online API restarts still configured for <code>bge-small-en-v1.5</code>. Why do top-k rankings collapse even if the vector store returns <code>200 OK</code>, and what snapshot check blocks this?</p>
</div>

<details class="chapter-note">
<summary>Check yourself</summary>
<p>Vectors from different encoders occupy incompatible geometric spaces (different dimensions or unaligned axes), turning dot products into noise. Assert <code>snapshot.encoder_name == runtime.encoder_name</code>, vector dimension, and weight SHA-256 at service startup before accepting queries.</p>
</details>
