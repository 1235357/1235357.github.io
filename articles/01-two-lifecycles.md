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

A reader asks, “What was NVIDIA's annual revenue in FY2025?” The search returns three passages: the right number, a note about that number, and a similarly titled table for the previous year. If the draft cites the wrong table, where do you start looking?

Start with what was already stored before anyone asked the question. Did the index preserve each table’s fiscal period, page, rows, and units? Then inspect the request. Which passages did it retrieve, and which made it into the prompt? Those two checks tell you whether the failure starts with the evidence already on disk or with how the question used it.

The project separates these jobs. **Preparing documents** happens when the collection changes. It produces searchable passages with pointers back to their sources. **Answering a question** searches that prepared collection and returns candidate evidence. To establish an audited number, a reader still has to check the original table’s row, column, period, and units.

<details class="audit-drawer">
  <summary>Current runtime profile, October 4 refusal baseline &amp; generation policy</summary>
  <div class="audit-drawer-body">
    <p><strong>Current answer status:</strong> Generation is <strong>OFF</strong> in the default local profile: <code>/v1/query</code> returns candidate evidence, not a generated revenue answer. In the saved baseline configuration recorded on <code>2026-10-04</code>, a strict grounding threshold enforces <strong>REFUSE</strong> when period evidence is incomplete — yielding <strong>no answer released</strong> rather than synthesizing unverified totals. See <a href="#a-real-failure-at-the-generation-boundary">a real failure at the generation boundary</a> for how enabling generation without period alignment still produces plausible-sounding errors.</p>
  </div>
</details>

<div class="notebook-callout">
<span><strong>Follow an actual search.</strong> In the notebook, run the source example about starting the service without the required fiscal declarations. Look at the first passage in Retrieval, then open its source. Next, lower the Context token budget and see which passages disappear while the retrieval result stays the same.</span>
<a href="browser-rag/notebook.html#first-search">Open the guided search →</a>
</div>

## Choosing RAG vs. fine-tuning vs. long context

Before writing an ingestion pipeline, decide whether your workload actually needs RAG. Following Anyscale's [RAG selection framework](https://docs.anyscale.com/rag/basics), three strategies trade off knowledge freshness, inference cost, and auditability in distinct ways:

<figure class="kunling-figure" id="rag-vs-finetuning-figure">
<div class="diagram-scroll-frame">
<img src="figures/00-rag-vs-finetuning-longcontext.svg" alt="Decision diagram comparing RAG pipelines (live updates, zero weight retraining, audited spans), fine-tuning (weight updates for style and jargon, stale after training cutoff), and long-context prompting (quadratic prefill cost and lost-in-the-middle risk)." loading="eager" decoding="async">
</div>
<figcaption>Figure 1 · Architecture selection across RAG, fine-tuning, and long-context prompting. <a href="figures/00-rag-vs-finetuning-longcontext.svg">Open full-size SVG →</a> · <a href="figures/00-rag-vs-finetuning-longcontext.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

| Strategy | Best Suited For | Weakness on Financial / Live Data | Cost Profile |
| --- | --- | --- | --- |
| **RAG Pipeline** | Mutable policies, SEC filings, source-cited answers | Requires careful chunking and metadata gates | High build once; cheap top-k prefill per query |
| **Fine-Tuning (LoRA/SFT)** | Domain terminology, output tone, embedding alignment | Static weight cutoff; retrain needed on every new filing | GPU training run + still needs RAG for live facts |
| **Long Context Prompting** | Ad-hoc inspection of one or two small documents | Quadratic attention prefill and middle-context drop | Linear/quadratic prompt token bill on every query |

<div class="hchart" role="img" aria-label="Illustrative prompt of 500 tokens with two passages, or 2,640 tokens with the whole source">
  <p class="hchart-title">A worked example of prompt size</p>
  <div class="hchart-row is-hi"><span class="hchart-label">Two selected passages</span><div class="hchart-track"><span class="hchart-fill" style="--w:18.94%"></span></div><strong class="hchart-val">500 tokens</strong></div>
  <div class="hchart-row"><span class="hchart-label">The whole source</span><div class="hchart-track"><span class="hchart-fill" style="--w:100%"></span></div><strong class="hchart-val">2,640 tokens</strong></div>
</div>

In this example the question and instructions need 140 tokens. Two passages at 180 tokens each bring the prompt to 500. Inserting the 2,500-token source would bring it to 2,640. The shorter prompt saves input space when its passages contain the answer. The full source can help when the required evidence is split across places the search misses.

**Try another case.** A company posts a revised statement. Which work would you repeat before serving another question, and which work belongs to every question?

<details class="chapter-note">
  <summary>Check yourself</summary>
  <p>Prepare a new snapshot when the source changes. Keep the revised statement’s location and period attached to its passages, then use the snapshot to answer each new question. If the figure is missing from the returned passages, check whether the new snapshot contains it before you change the ranking rules.</p>
</details>

## Offline work creates a reusable representation

Follow the top lane from one filing to saved passages, then start again on the lower lane with one question. The shared index is where the paths meet. The paths run at different times, so you can ask which evidence was already present when a request arrived.

<figure class="kunling-figure" id="rag-anyscale-architecture-figure">
<div class="diagram-scroll-frame">
<img src="figures/01-rag-anyscale-architecture.svg" alt="Two-phase Anyscale RAG architecture diagram separating offline build time (filings cloud, stacked pages, stacked chunks, sloped embedding model, shared vector DB) from the five-step online request path ending in a threshold gate, cited answer, or safe refusal." loading="eager" decoding="async">
</div>
<figcaption>Figure 2 · Two-phase Anyscale RAG blueprint separating offline indexing from the guarded online request path (<a href="https://docs.anyscale.com/rag/basics">Anyscale RAG Basics</a>). <a href="figures/01-rag-anyscale-architecture.svg">Open full-size SVG →</a> · <a href="figures/01-rag-anyscale-architecture.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

### System Functional Decomposition (Diagram Nodes 1-6)

<ol class="process">
  <li><strong>Load &amp; Parse Raw Sources</strong><span>Extract per-page UTF-16 text streams without collapsing multi-column whitespace or dropping page numbers.</span></li>
  <li><strong>Split Structure-Aware Chunks</strong><span>Group paragraphs and intact table rows into overlapping passages paired with exact <code>[start, end)</code> offsets.</span></li>
  <li><strong>Encode &amp; Freeze Snapshot</strong><span>Embed passages with a pinned model revision and seal the output index behind a SHA-256 manifest digest.</span></li>
  <li><strong>Embed Incoming Query Online</strong><span>Convert one normalized question vector online using the exact same encoder identity recorded in the snapshot.</span></li>
  <li><strong>Rank Top-K &amp; Apply Gate</strong><span>Retrieve top-k <code>(text, source)</code> tuples, enforce a minimum relevance floor, and branch to safe refusal when support is weak.</span></li>
  <li><strong>Generate Grounded Reply (Opt-In)</strong><span>Pass only approved evidence chunks into a low-temperature prompt that cites chunk IDs instead of guessing missing totals.</span></li>
</ol>

<figure class="kunling-figure" id="online-vs-offline-lifecycles-figure">
<div class="diagram-scroll-frame">
<img src="figures/01b-online-vs-offline-lifecycles.svg" alt="Lifecycle boundary diagram comparing offline SHA-256 versioned snapshot builds against bounded-latency online queries reading the immutable snapshot without reparsing PDFs." loading="eager" decoding="async">
</div>
<figcaption>Figure 3 · Follow the upper lane when a filing changes. For a new question, start at the lower left and follow the arrow from the same saved index into ranking. <a href="figures/01b-online-vs-offline-lifecycles.svg">Open full-size SVG →</a> · <a href="figures/01b-online-vs-offline-lifecycles.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

In this small Python model, document preparation builds the tuple of chunks once. Two different calls to `query_online` can rank the same tuple with different questions. The shortened digest is a teaching label for the text, and the supplied encoder stands in for a real embedding model. The production startup chapter shows how the released package checks the files it opens.

```python
import hashlib
from dataclasses import dataclass

@dataclass(frozen=True)
class IndexSnapshot:
    index_id: str
    encoder_name: str
    chunks: tuple[dict, ...]

def build_offline_snapshot(pages: list[str], encoder, doc_id: str) -> IndexSnapshot:
    chunks = []
    for page_no, text in enumerate(pages, start=1):
        snippet = text.strip()
        if snippet:
            chunks.append({"doc_id": doc_id, "page": page_no, "text": snippet, "vec": encoder(snippet)})
    digest = hashlib.sha256("|".join(c["text"] for c in chunks).encode("utf-8")).hexdigest()[:12]
    return IndexSnapshot(index_id=f"{doc_id}-{digest}", encoder_name="bge-small-en-v1.5", chunks=tuple(chunks))

def query_online(snapshot: IndexSnapshot, question: str, encoder, threshold: float = 0.78, k: int = 3) -> dict:
    q_vec = encoder(question)
    scored = sorted(
        ((sum(a * b for a, b in zip(q_vec, c["vec"])), c) for c in snapshot.chunks),
        key=lambda item: item[0],
        reverse=True,
    )
    accepted = [item for item in scored[:k] if item[0] >= threshold]
    if not accepted:
        return {"mode": "REFUSE", "answer": None, "evidence": [item[1] for item in scored[:1]]}
    return {"mode": "EVIDENCE_ONLY", "answer": None, "evidence": [item[1] for item in accepted]}
```

## The actual request contract

In the Python model, the sample threshold decides whether the tool can return evidence. A response can still have `answer: None`. Anyscale's retrieval and generation overview separates those steps in the same way. Keeping retrieval (`Steps 1–3`) inspectable separately from synthesis (`Steps 4–5`) lets callers examine exact source passages before invoking any LLM.

<figure class="kunling-figure" id="anyscale-quickstart-e2e-figure">
<div class="diagram-scroll-frame">
<img src="figures/01c-anyscale-quickstart-e2e.svg" alt="Anyscale 5-step RAG blueprint: Query -> Embedding Model -> Vector DB top-k tuple stack -> Prompt Template -> Ray Serve LLM -> Cited Response." loading="eager" decoding="async">
</div>
<figcaption>Figure 4 · End-to-end 5-step Anyscale RAG flow; steps 1 through 3 remain inspectable even when step 4 generation is switched off. <a href="figures/01c-anyscale-quickstart-e2e.svg">Open full-size SVG →</a> · <a href="figures/01c-anyscale-quickstart-e2e.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

<figure class="architecture-figure" id="current-architecture" aria-label="Current Python-hosted retrieval architecture">
<div class="figure-heading"><span class="figure-status">01 / CURRENT IMPLEMENTATION</span><h3>Build once. Inspect each request.</h3><p>Offline: chunks → passage encoder → index. Online: query encoding → ranking → evidence/context. The reusable index also feeds ranking.</p></div>
<iframe src="figures/two-lifecycles.archify.html?theme=light" title="Interactive current retrieval architecture — generation is off" loading="lazy"></iframe>
<figcaption>Figure 5 · Interactive Archify view, not a RAG runtime. Click a node for authored inputs/outputs; zoom for detail. <a href="figures/two-lifecycles.archify.html?theme=light">Open full-size →</a> · <a href="figures/two-lifecycles.archify.json">Editable JSON</a> · <a href="figures/two-lifecycles.drawio">Download Draw.io XML</a> · <a href="figures/two-lifecycles.puml">PlantUML source</a>. Boxes are responsibilities, not deployed microservices; default generation remains OFF.</figcaption>
</figure>

## A real failure at the generation boundary

Suppose your retrieval index holds both FY2024 and FY2025 income statement summaries. A reader asks *"What was NVIDIA's annual revenue in FY2025?"*, and the retriever ranks an adjacent quarterly passage or prior-year table higher because its opening sentences share more vocabulary with the question. If you wire generation straight onto top-1 cosine output without period filtering and verification, the LLM fluently copies a valid printed number belonging to the wrong three-month column.

<div class="compare-pair">
  <div class="compare-card is-positive">
    <p class="compare-badge">VERIFIED PATTERN · HASH-LOCKED SNAPSHOT + EVIDENCE GATE</p>
    <p class="compare-title">Freeze build artifacts separately and inspect top-k spans first</p>
    <p>Pin chunk SHA-256 and encoder identity during offline ingestion, log retrieved tuples with scores online, and return structured <code>REFUSE</code> when fiscal qualifiers are absent.</p>
  </div>
  <div class="compare-card is-negative">
    <p class="compare-badge">COMMON ANTI-PATTERN · INLINE PARSE + BLIND LLM FALLBACK</p>
    <p class="compare-title">Re-chunk PDFs per request and let the LLM fill missing context from weights</p>
    <p>Mixing PDF extraction into online latency masks index drift and lets parametric weights invent plausible numbers whenever retrieval misses the target fiscal row.</p>
  </div>
</div>

## Client-owned browser execution

In the embedded lab below, your own browser runs the same two-phase discipline locally: parse bytes (`Extracted; not indexed`), chunk with UTF-16 spans, run either explicit zero-WebGPU BM25 lexical search or WebGPU embeddings, and inspect assembled context before any optional generation.

<figure class="architecture-figure" id="browser-architecture" aria-label="October 9 planned browser-native topology, preserved history">
<div class="figure-heading"><span class="figure-status planned">02 / BROWSER WORKER TOPOLOGY</span><h3>The reader's device owns the computation.</h3><p>Separates main-thread interaction, PDF parsing, and model computation. Read the full worker epoch contract in <a href="07-operational-receipts.html#the-readers-browser-owns-the-work">Chapter 07</a>.</p></div>
<iframe src="figures/browser-native.archify.html?theme=light" title="Historical October 9 planned browser-native topology" loading="lazy"></iframe>
<figcaption>Figure 6 · Browser worker topology rendered in Porcelain light palette. <a href="figures/browser-native.archify.html?theme=light">Open full-size →</a> · <a href="figures/browser-native.archify.json">Editable JSON</a> · <a href="07-operational-receipts.html#the-readers-browser-owns-the-work">Current responsibilities →</a>. Local PDF selection and the opt-in synthetic demo excerpt (not an official SEC filing) enter the same pipeline; the parser-to-compute arrow represents logical lineage through PDF.js's main-thread proxy.</figcaption>
</figure>

<figure class="architecture-figure" id="browser-source-lab" aria-label="Current embedded browser lab, capabilities selected by build profile">
<div class="figure-heading"><span class="figure-status">03 / EMBEDDED LAB · TRY SAMPLE OR LOCAL PDF</span><h3>Choose bytes. Ask. Inspect the source.</h3></div>
<iframe src="browser-rag/inspector.html" title="Browser RAG lab — sourced candidates, explicit generation and separate lookup" loading="lazy"></iframe>
<details class="chapter-note"><summary>How to use this lab and interpret its result</summary><p>Parse your own local PDF or click <strong>Try sample financial PDF</strong> (synthetic Horizon Photonics Corp. excerpt — not an official SEC filing), build chunks, test pure-JS Lexical BM25 preview without WebGPU or run MiniLM passage embeddings, retrieve your question, and assemble its complete provenance context.</p></details><figcaption>Each pipeline action commits its own accepted artifact (Extracted; not indexed, then chunked, then embedded); context is not an answer. <a href="browser-rag/inspector.html">Open the lab full-size →</a> · <a href="07-operational-receipts.html">Current execution contracts →</a>.</figcaption>
</figure>

<aside class="summary-card" aria-label="Key engineering takeaways">
  <p class="summary-kicker">KEY ENGINEERING TAKEAWAYS</p>
  <div class="summary-grid">
    <div class="summary-item"><strong>1. Two Lifecycles Never Share Work</strong><p>Ingestion runs only when files change; online serving reads an immutable hash-pinned index snapshot.</p></div>
    <div class="summary-item"><strong>2. RAG Wins on Mutable Facts</strong><p>Use fine-tuning for style/embeddings and RAG for audited, changing documents without retraining weights.</p></div>
    <div class="summary-item"><strong>3. Retrieval != Answer Release</strong><p>Always expose scored chunks and safe refusal paths separately from optional LLM prose synthesis.</p></div>
  </div>
</aside>

<div class="gz-callout is-verify">
<p class="gz-callout-title">Unseen-Case Self-Check (Predict Before Inspecting)</p>
<p>Suppose your offline pipeline upgrades its embedding model from <code>bge-small-en-v1.5</code> to <code>bge-large-en-v1.5</code> and writes new passage vectors, while your online API container restarts with the previous config pointing at <code>bge-small-en-v1.5</code> for queries. Even though the database query succeeds with <code>200 OK</code>, why will top-k scores collapse — and which snapshot field prevents silent corruption?</p>
</div>

<details class="chapter-note">
<summary>Check your prediction: cross-encoder space mismatch</summary>
<p>Vectors from <code>bge-large</code> (1024-d) and <code>bge-small</code> (384-d) live in incompatible geometric spaces (and even same-dimension models have unaligned axes). Cosine similarity silently returns garbage unless startup asserts <code>snapshot.encoder_name == runtime.encoder_name</code> (plus exact dimension and SHA-256 weight lock) before accepting requests.</p>
</details>

## Beyond Financial PDFs: Five Production RAG Regimes

The two-lifecycle split introduced here—offline representation preparation vs. per-question verification—scales far beyond single-filing financial Q&A. Across this portfolio's six engineering pillars, the exact same discipline recurs across **five distinct production RAG regimes**:

| RAG Regime | Primary Store & Boundary | Key Guard Before LLM Inference | Deep-Dive & Lab |
| :--- | :--- | :--- | :--- |
| **1. Client-Side Browser Evidence RAG** | PDF.js + pure-JS BM25 + optional WebGPU MiniLM | Exact UTF-16 character offsets + pinned SHA-256 model bytes | [Browser Inspector](browser-rag/inspector.html) · [Jupyter Notebook](browser-rag/notebook.html) |
| **2. 4-Tier SQL RBAC Hybrid RAG** | SQLite WAL + FTS5 + `bge-m3` | Role-scoped lexical reference and dense candidates. The hybrid text branch filters shared FTS candidates before fusion. | [WeFlow Ch. 02](blog-weflow-02-rbac-ledger.html) · [Glass-Box Lab](browser-rag/systems-lab.html) |
| **3. 4-Scope Lossless Context Ledger** | Append-only SQLite turns + linked summaries | Symmetric two-way privacy matrix + monotonic `PROVENANCE_RANK` lock | [WeFlow Ch. 02](blog-weflow-02-rbac-ledger.html) |
| **4. Precondition-Gated Technical Docs** | Live HTML SHA-256 archive + SKU/OS spans | 3-valued `MISSING / FAILED / MET` gate runs at `0` tokens before retrieval | [CS 496 Agent](blog-cs496-evidence-agent.html) · [Zebra TechDocs](blog-zebra-techdocs.html) |
| **5. Anyscale Ray Distributed & SQL RAG** | Heterogeneous CPU/GPU pipelines + typed SQL | Prefix-cache-stable prompt routing + deterministic table arithmetic | [Ch. 09](09-structured-data-rag.html) · [Ch. 10](10-production-scalability.html) |
