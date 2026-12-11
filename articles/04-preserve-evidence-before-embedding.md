---
title: "Preserve evidence before embedding"
aliases: [Source-linked chunking, layout-aware OCR, and dual-index preservation]
category: technical-article
domain: financial-rag
status: published
created: 2026-10-04
updated: 2026-12-10
source_type: implementation-and-test-review
metadata_version: 2
tags: [nu-mscs, type/article, domain/financial-rag, ingestion, chunking, ocr]
---

# Preserve evidence before embedding

> **Scope guardrail:** Retraining or swapping an embedding model cannot repair text whose table columns, period headers, or UTF-16 character offsets were corrupted during document extraction and slicing.

**Question.** Why can an embedding retriever score `0.87` on an income-statement passage yet hand the generator isolated digits like `240` without telling it which fiscal year or column unit (`USD millions`) they belong to?

Consider this fictional teaching excerpt `(In millions, except per share data)`:

| Printed row | Year ended January 31, 2025 | Year ended January 31, 2024 |
| --- | --- | --- |
| Net income | 240 | 180 |
| Basic earnings per share | 0.80 | 0.60 |

The requested Net income candidate is `240` in millions. `180` has the right row but the wrong date; `0.80` has a different metric and a per-share unit. Slicing arbitrarily every 300–500 tokens cleanly severs header columns from data rows or splits multi-byte characters down the middle of UTF-16 surrogate pairs.

<div class="def-card-swiss">
  <div class="def-meta"><span class="def-kicker">INGESTION FOUNDATION · PROVENANCE SPANS</span><strong class="def-term">Structure-Aware Extraction + Span Integrity</strong></div>
  <div class="def-body">Preserving evidence means three guarantees before computing a single vector: <strong>(1)</strong> reading-order OCR or native PDF extraction preserving tables, <strong>(2)</strong> repeating headers across serialized row chunks alongside queryable metadata, and <strong>(3)</strong> never breaking UTF-16 surrogate pairs or discarding <code>[start, end)</code> source spans.</div>
</div>

<div class="notebook-callout">
<span><strong>▶ Try this in the Jupyter RAG Notebook:</strong> Switch between Fixed slicing, Sentence boundaries, and Section/Table-Aware atomic chunking live in <code>In [2]</code> and watch Contextual Headers prepend document metadata.</span>
<a href="browser-rag/notebook.html#cell-chunking">Open In [2] Chunking Visualizer →</a>
</div>

## Trace one document through the actual code

Read the diagram first before examining the offset math. Every chunk keeps its link back to PDF page indices and safe UTF-16 character boundaries before vectors ever enter the index:

<figure class="kunling-figure" id="utf16-span-chunking-figure">
<div class="diagram-scroll-frame">
<img src="figures/04-utf16-span-chunking.svg" alt="UTF-16 span-safe chunking pipeline: Filings cloud -> PDF.js Pages 1..N -> Surrogate Guard (insidePair?) -> dual-tone amber Chunk Tuple [start, end) -> Vector Store with locked character offsets." loading="lazy">
</div>
<figcaption>Figure 1 · Ingestion pipeline preserving exact UTF-16 [start, end) character offsets without breaking surrogate pairs. <a href="figures/04-utf16-span-chunking.svg">Open full-size SVG →</a> · <a href="figures/04-utf16-span-chunking.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

### System Functional Decomposition (Diagram Nodes 1-6)

<ol class="process">
  <li><strong>Choose Native Text vs. Layout OCR</strong><span>Read embedded PDF text natively when clean; invoke deskewing, binarization, and layout-aware OCR (<code>PaddleOCR-VL</code> / <code>DeepSeek-OCR</code>) only on scanned or multi-column pages.</span></li>
  <li><strong>Recover Table Headers &amp; Key-Values</strong><span>Export Markdown or CSV tables, serialize rows cleanly (<code>Metric: Net income | FY2025: 240</code>), and quarantine pages with high character error rates.</span></li>
  <li><strong>Preserve Structure &amp; Dual Indexes</strong><span>Store both flattened text for dense embedding and structured rows/headers + coordinates (<code>page, table_id, bbox</code>) in metadata.</span></li>
  <li><strong>Chunk on Semantic &amp; Table Boundaries</strong><span>Repeat column headers across row batches (at most 10 rows per chunk) and guard UTF-16 surrogate pairs during overlap slicing.</span></li>
  <li><strong>Enrich with Parent-Child Context</strong><span>Index small child sentences (<code>128</code> tokens) for sharp retrieval similarity while returning full parent blocks (<code>512</code> tokens) to the LLM.</span></li>
  <li><strong>Separate Mechanical Extraction from Answer Acceptance</strong><span>Keep byte-level candidate extraction explicitly distinct from downstream verification and calculation steps.</span></li>
</ol>

Notice how Anyscale's [Data ingestion quality strategies](https://docs.anyscale.com/rag/quality-improvement/data-ingestion-strategies) separate **native extraction / OCR**, **layout schema gating**, and **dual-index storage**:

<figure class="kunling-figure" id="ocr-table-dual-index-figure">
<div class="diagram-scroll-frame">
<img src="figures/04d-ocr-table-dual-index.svg" alt="Layout-aware OCR and dual-index pipeline: Scanned PDF -> Native Text or Deskew Prep -> PaddleOCR/VLM -> Schema & Confidence Gate routing low-confidence pages to HITL Re-Scan while persisting clean tables into both Vector Index and Structured Metadata DB." loading="lazy">
</div>
<figcaption>Figure 2 · Mitigating poor OCR and schema drift using deskew preprocessing, layout-aware OCR, confidence gates, and dual-index storage. <a href="figures/04d-ocr-table-dual-index.svg">Open full-size SVG →</a> · <a href="figures/04d-ocr-table-dual-index.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

Notice why serializing raw OCR or CSV strings with explicit headers prevents silent corruption during retrieval and reading:

- **Never emit bare rows:** Converting `[12345, 'Net income', 240, 180]` to `Net income 240 180` loses units and years. Serialize explicitly: `"Table: Consolidated Income Statement | Units: USD millions | Metric: Net income | FY2025: 240 | FY2024: 180"`.
- **Keep headers repeating on large tables:** If a multi-page financial statement has 45 rows, repeat the exact column header line atop every 10-row chunk window instead of trusting page boundaries.

<figure class="kunling-figure" id="chunking-strategies-comparison-figure">
<div class="diagram-scroll-frame">
<img src="figures/04b-chunking-strategies-comparison.svg" alt="Five-row comparison of chunking strategies showing Fixed-Size slicing severing unit headers while Table-Aware and Parent-Child preserve exact cells, context, and USD million units." loading="lazy">
</div>
<figcaption>Figure 3 · Comparing Fixed, Recursive, Semantic, Parent-Child, and Table-Aware chunking strategies on financial tables. <a href="figures/04b-chunking-strategies-comparison.svg">Open full-size SVG →</a> · <a href="figures/04b-chunking-strategies-comparison.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

## Walk one chunk back to the source

When a retrieved chunk contains `240`, how does a reader or auditor inspect its provenance on the original statement? In the conceptual design below, retrieved candidates only authorize calculation or release after passing through an explicit **source-review** boundary — never directly from raw top-k fragments:

<figure>
<img src="figures/04-evidence-to-calculation.svg" alt="Document retrieval produces candidates. A separate proposed source-review path accepts explicit rows before reviewed-value lookup or calculation." style="display:block;width:100%;min-width:640px;height:auto">
<figcaption>Solid arrows show the document-retrieval path. Dashed arrows describe a proposed independently reviewed values layer and calculation boundary. The implemented mechanical source-cell selectors below return candidates; they do not complete this diagram's review-and-calculation path. This is a conceptual design, not a deployed verified-values service.</figcaption>
</figure>

### Small-to-Big Parent-Child retrieval

One of the cleanest patterns for balancing tight vector similarity against rich surrounding headers is **Parent-Child chunking**. You index compact child sentences (`~128` tokens) so query vectors match sharply without topic dilution, store a `parent_id` pointing to the surrounding section or full Markdown table (`~512` tokens + metadata), and expand back to the parent block before prompt assembly:

<figure class="kunling-figure" id="metadata-enrichment-parent-child-figure">
<div class="diagram-scroll-frame">
<img src="figures/04c-metadata-enrichment-parent-child.svg" alt="Parent-child retrieval architecture indexing tight child sentence vectors linked via parent_id into a Parent Doc Store holding full financial tables and headers, returning expanded amber contexts to the LLM." loading="lazy">
</div>
<figcaption>Figure 4 · Small-to-big Parent-Child retrieval: search crisp child chunks, synthesize over enriched parent tables and section headers. <a href="figures/04c-metadata-enrichment-parent-child.svg">Open full-size SVG →</a> · <a href="figures/04c-metadata-enrichment-parent-child.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

```python
def serialize_table_windows(headers: list[str], rows: list[list[str]], table_id: str, period: str, batch_size: int = 10):
    header_line = " | ".join(headers)
    divider = " | ".join("---" for _ in headers)
    chunks = []
    for start in range(0, len(rows), batch_size):
        window_rows = rows[start : start + batch_size]
        markdown_block = "\n".join([header_line, divider, *(" | ".join(r) for r in window_rows)])
        chunks.append({
            "chunk_id": f"{table_id}_r{start}_{start + len(window_rows)}",
            "metadata": {"table_id": table_id, "fiscal_period": period, "row_start": start},
            "text": f"[Table: {table_id} | Scope: {period}]\n{markdown_block}",
        })
    return chunks
```

## The browser variant uses a different, explicit chunking contract

Inside the browser-only lab (`browser-rag/chunking.mjs`), JavaScript strings are sequences of **16-bit UTF-16 code units**. Characters outside the Basic Multilingual Plane (emojis, rare mathematical symbols) span **two** UTF-16 code units (`0xD800..0xDBFF` followed by `0xDC00..0xDFFF`). If a sliding-window cut lands on a low surrogate inside that pair, slice indices corrupt characters and shift downstream citation spans. The pure browser chunker advances the boundary past the low surrogate whenever `insidePair` is true, and emits **Chunked; not embedded** span records mapping every character back to its original PDF.js item:

```javascript
export function safeSliceEnd(text, targetEnd) {
  let end = Math.min(text.length, targetEnd);
  if (end > 0 && end < text.length) {
    const prev = text.charCodeAt(end - 1);
    const next = text.charCodeAt(end);
    const insidePair = prev >= 0xd800 && prev <= 0xdbff && next >= 0xdc00 && next <= 0xdfff;
    if (insidePair) end += 1;
  }
  return end;
}
```

<div class="compare-pair">
  <div class="compare-card is-positive">
    <p class="compare-badge">VERIFIED PATTERN · HEADER-LOCKED + UTF-16 SAFE</p>
    <p class="compare-title">Repeat table headers across row windows and guard UTF-16 surrogates</p>
    <p>Every serialized chunk retains column headers, units, fiscal year metadata, and exact item-relative <code>[start, end)</code> spans back to source pages.</p>
  </div>
  <div class="compare-card is-negative">
    <p class="compare-badge">COMMON ANTI-PATTERN · BLIND 512-CHAR SLICING</p>
    <p class="compare-title">Chopping flat extracted PDF strings at fixed byte counts without metadata</p>
    <p>Strips headers off financial tables, breaks multi-byte UTF-16 surrogates, and turns <code>240</code> into an orphan digit detached from its fiscal column.</p>
  </div>
</div>

<aside class="summary-card" aria-label="Key engineering takeaways">
  <p class="summary-kicker">KEY ENGINEERING TAKEAWAYS</p>
  <div class="summary-grid">
    <div class="summary-item"><strong>1. Garbage Extraction Kills Retrieval</strong><p>Use layout-aware OCR on scans and validate schemas before indexing a single vector.</p></div>
    <div class="summary-item"><strong>2. Never Slice Table Rows Orphaned</strong><p>Prepend table headers + units on every window and link child hits to full parent tables.</p></div>
    <div class="summary-item"><strong>3. Protect UTF-16 Span Offsets</strong><p>Preserve raw item spans and step past surrogate pairs before computing window overlaps.</p></div>
  </div>
</aside>

## Your learning task

**Predict before opening the feedback.** A new synthetic page has item 0, `Revenue`, followed by item 1, ` 240` with one leading space. Set the browser window maximum to 9 UTF-16 units and overlap to 2. Write the joined text, each window's offsets and total output length. In the second window, which part has an original source span? Does its exact `240` authorize a dated, unit-qualified financial answer?

<details>
<summary>Check the new window and the missing financial relationships</summary>

<p>The joined page is <code>Revenue\n\u0020240</code>, length 12. Here <code>\n</code> denotes one authored newline and <code>\u0020</code> one original space, rather than literal escape letters.</p>

<table>
<thead><tr><th>Window Range</th><th>Joined Text</th><th>Item-Relative Source Span Mapping</th></tr></thead>
<tbody>
<tr><td><code>[0, 9)</code></td><td><code>Revenue\n\u0020</code></td><td>Item 0 <code>[0, 7)</code> maps to chunk <code>[0, 7)</code>; authored newline has no ID at chunk <code>[7, 8)</code>; item 1 <code>[0, 1)</code> maps to chunk <code>[8, 9)</code>.</td></tr>
<tr><td><code>[7, 12)</code></td><td><code>\n\u0020240</code></td><td>Authored newline maps to chunk <code>[0, 1)</code>; item 1 <code>[0, 4)</code> maps to chunk <code>[1, 5)</code>.</td></tr>
</tbody>
</table>

<p>The total output is 14 UTF-16 units: 9 + 5. The overlap repeats both the authored newline and the original space. The newline has no original source-span ID in either window. Exact item-relative spans identify the source text, but these two items contain no dated column or unit heading. They therefore cannot establish which fiscal value <code>240</code> represents.</p>
<p>The pure chunking module was run against this authored source record to check these windows and fragments. No PDF parser, encoder or generator ran for this example. Once feedback has been read, this case is a worked example; a reader's own prediction on a different page and configuration is still needed to assess understanding.</p>

</details>
