---
title: "Preserve evidence before embedding"
aliases: [Source-linked chunking, layout-aware OCR, and dual-index preservation]
category: technical-article
domain: financial-rag
status: published
created: 2026-10-04
updated: 2026-12-11
source_type: implementation-and-test-review
metadata_version: 2
tags: [nu-mscs, type/article, domain/financial-rag, ingestion, chunking, ocr]
---

# Preserve evidence before embedding

A financial PDF prints **In millions** above a two-year Net income table. Naive fixed-window chunking slices right through that header: chunk `#2` keeps `$5,310` and `$3,020`, yet opens with the orphan fragment ` millions)`. The numbers survived, but the scale and table title that make them auditable were severed before a single vector was computed.

Ingestion must therefore preserve **exact source coordinates** and **table structure** before embedding — because no retriever or prompt can restore metadata that chunking threw away.

<a id="trace-one-document-through-the-actual-code"></a>

## Visual walkthrough: spans, strategies, and dual stores

Four ingestion decisions protect table evidence before embedding: UTF-16 spans, chunk boundaries, dual stores, and parent-child links.

<figure class="kunling-figure" id="utf16-span-chunking-figure">
<div class="diagram-scroll-frame">
<img src="figures/04-utf16-span-chunking.svg" alt="The diagram follows PDF text through a UTF-16 boundary check to a source-linked chunk, then shows possible downstream embedding." loading="eager" decoding="async">
</div>
<figcaption>Figure 1 · UTF-16 span preservation: extract raw PDF items, guard window cuts so UTF-16 surrogate pairs never split, and attach page + character offsets to every chunk before optional embedding. <a href="figures/04-utf16-span-chunking.svg">Full-size SVG →</a> · <a href="figures/04-utf16-span-chunking.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

<a id="the-browser-variant-uses-a-different-explicit-chunking-contract"></a>

### Three offset spaces on one real cut

The Inspector joins PDF.js items with newlines into windows of **512 UTF-16 code units** (`64`-unit overlap), backing off whenever a cut would split a surrogate pair. On the bundled Horizon Photonics sample, chunk `#2` spans joined-page offsets `[448, 960)` while its decapitated title fragment maps cleanly across three coordinate spaces:

| Evidence on Physical Page 1 | PDF.js Item | Joined-Page / Item Offset | Chunk `#2` Preservation |
| --- | --- | --- | --- |
| Table title &amp; scale (`In millions`) | Item 8 | Item `[63, 73)` → Chunk `[0, 10)` | Only suffix ` millions)` survives; full title sits in `#1 [0, 512)` |
| Column headers (`FY2025`, `FY2024`) | Items 12, 14 | Mapped spans in `[448, 960)` | Both year headers preserved |
| Row label (`Net income`) | Item 54 | Mapped span in `[448, 960)` | Full row label preserved |
| Values (`$5,310`, `$3,020`) | Items 56, 58 | Mapped spans in `[448, 960)` | Both values preserved with exact source offsets |

<figure class="kunling-figure" id="chunking-strategies-comparison-figure">
<div class="diagram-scroll-frame">
<img src="figures/04b-chunking-strategies-comparison.svg" alt="A comparison of arbitrary cuts, paragraph and topic splits, parent expansion, and slices that retain table headings." loading="eager" decoding="async">
</div>
<figcaption>Figure 2 · Chunking strategies compared: arbitrary fixed cuts decapitate headers, sentence/semantic splits follow prose, and section/table-aware splits keep table titles, units, and rows atomic. <a href="figures/04b-chunking-strategies-comparison.svg">Full-size SVG →</a> · <a href="figures/04b-chunking-strategies-comparison.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

<a id="system-functional-decomposition-diagram-nodes-1-6"></a>

### Keep tables intact: dual stores and parent-child links

On complex or scanned filings, pair **dual indexing** (text index + structured table store) with **parent-child links** — search small child chunks, then expand to the parent table carrying full dates and units ([Anyscale ingestion](https://docs.anyscale.com/rag/quality-improvement/data-ingestion-strategies)).

<figure class="kunling-figure" id="ocr-table-dual-index-figure">
<div class="diagram-scroll-frame">
<img src="figures/04d-ocr-table-dual-index.svg" alt="A proposed pipeline sends extracted text to a retrieval index and structured rows and headers to a second store after layout checks." loading="eager" decoding="async">
</div>
<figcaption>Figure 3 · Dual-index ingestion: route narrative text to the retrieval index and validated table rows + column headers to a structured store so multi-column numbers never flatten into ambiguous prose. <a href="figures/04d-ocr-table-dual-index.svg">Full-size SVG →</a> · <a href="figures/04d-ocr-table-dual-index.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

<a id="small-to-big-parent-child-retrieval"></a>

<figure class="kunling-figure" id="metadata-enrichment-parent-child-figure">
<div class="diagram-scroll-frame">
<img src="figures/04c-metadata-enrichment-parent-child.svg" alt="Short passages are indexed for retrieval and linked to larger parent records retaining date, unit and heading." loading="eager" decoding="async">
</div>
<figcaption>Figure 4 · Parent-child retrieval: index concise child chunks for high-precision matching, then dereference each hit to its parent table block to recover unit, issuer, and fiscal period headers. <a href="figures/04c-metadata-enrichment-parent-child.svg">Full-size SVG →</a> · <a href="figures/04c-metadata-enrichment-parent-child.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

## Walk one chunk back to the source

Offsets point back to exact source strings; review still confirms that `$5,310` aligns with `FY2025` Net income and `$3,020` with `FY2024` under `In millions` before any calculation uses them.

<figure class="kunling-figure">
<div class="diagram-scroll-frame">
<img src="figures/04-evidence-to-calculation.svg" alt="Retrieved passages lead to candidates. A separate proposed path reviews explicit source rows before lookup or calculation." loading="eager" decoding="async">
</div>
<figcaption>Figure 5 · Evidence-to-calculation boundary: solid arrows trace implemented extraction and source-linked retrieval; dashed arrows mark the separate review gate required before arithmetic consumes a cell value.</figcaption>
</figure>

## Find the original words behind a search result {#applied-in-my-project}

In the [PDF Inspector](browser-rag/inspector.html), run **Try sample financial PDF** → **Build source-linked chunks** and open `#2 · p1 · [448, 960)` to see which characters came from item 8 `[63, 73)` live. In [Notebook In [2]](browser-rag/notebook.html#cell-chunking), compare **Fixed**, **Sentence**, and **Section / Table-Aware** chunking with **Contextual Headers** alongside [NVIDIA Financial RAG](projects/financial-rag.html).

In the Inspector, open a PDF with selectable text. Each chunk spans 512 UTF-16 units and shares 64 with its neighbor. The OCR and two-store designs show how to extend this experiment. See [Anyscale Ingestion Strategies](https://docs.anyscale.com/rag/quality-improvement/data-ingestion-strategies).

<div class="gz-callout is-verify">
<p class="gz-callout-title">Unseen-Case Self-Check</p>
<p>A chunk returns <code>Revenue | 240 | 180</code>, while a neighboring chunk prints <code>FY2025 | FY2024</code> without the table title or currency scale. What must you verify before answering “What was FY2025 revenue in dollars?” and how should re-indexing fix it?</p>
</div>

<details class="chapter-note">
<summary>Check yourself</summary>
<p>Open the source page to verify the issuer, confirm <code>240</code> sits under <code>FY2025</code> for that exact row, and read the table’s printed scale (e.g., USD thousands makes it <code>$240,000</code>; if scale is missing, leave the unit unresolved). Re-index with table-aware chunking or parent-child links so row values stay bound to their title, period headers, and scale.</p>
</details>
