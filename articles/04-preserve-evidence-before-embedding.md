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

The sample PDF prints **In millions** above two years of Net income. After the Inspector cuts the page into passages, the passage containing both amounts starts with only ` millions)`. The complete heading is in the preceding passage. Both amounts survived the cut, but the passage lost the full unit and table title that explain them.

You can reproduce this before running an embedding model. It uses the Inspector’s built-in Horizon Photonics sample, a synthetic document with selectable text.

<a id="trace-one-document-through-the-actual-code"></a>

## Find the missing heading in the Inspector

1. Open the [PDF Inspector](browser-rag/inspector.html). Select **Try sample financial PDF** and then **Build source-linked chunks**.
2. Expand **Follow the evidence, step by step**. Under **Passages**, choose **#2 · p1 · [448, 960)** in **Current chunk**. It starts with ` millions)`. It also contains the column labels FY2025 and FY2024, the row label **Net income**, and the amounts `$5,310` and `$3,020`.
3. In **Exact source/presentation mapping**, find **item 8 · [63, 73)**. It maps to `[0, 10)` in this chunk, including the leading space. Choose **#1 · p1 · [0, 512)** to see the complete table title. Under **Source pages**, select physical page 1 and open item 8 to see the full parser record.

| Evidence on physical page 1 | Source item | What chunk #2 preserves |
| --- | --- | --- |
| Consolidated income statement title and unit | 8 | The suffix ` millions)` |
| FY2025 and FY2024 | 12 and 14 | Both column labels |
| Net income | 54 | The complete row label |
| `$5,310` and `$3,020` | 56 and 58 | Both amounts, with exact span mappings |

The exercise uses the PDF parser and chunker. The original source table provides the column order and full unit. A span in the passage tells you where to look for that evidence.

<figure class="kunling-figure" id="utf16-span-chunking-figure">
<div class="diagram-scroll-frame">
<img src="figures/04-utf16-span-chunking.svg" alt="The diagram follows PDF text through a UTF-16 boundary check to a source-linked chunk, then shows possible downstream embedding." loading="eager" decoding="async">
</div>
<figcaption><strong>Figure 1 — From PDF text to a source-linked passage.</strong> The exercise ends at the chunk stage. The diagram sketches the boundary guard. In the current Inspector the window end retreats when a cut would split a pair. <a href="figures/04-utf16-span-chunking.svg">Full-size SVG</a> · <a href="figures/04-utf16-span-chunking.drawio">Editable Draw.io source</a></figcaption>
</figure>

<a id="the-browser-variant-uses-a-different-explicit-chunking-contract"></a>

## Read the three offset spaces

The Inspector joins nonempty PDF.js text items in parser order using inserted newlines. Its default windows contain up to **512 UTF-16 code units**, with up to **64** units of overlap. JavaScript uses UTF-16 units as its string indices. A supplementary character can take two units. The chunker moves a window boundary when it would split a valid pair.

For the title fragment, `[448, 960)` locates the whole window on the joined page, `[63, 73)` locates the fragment inside source item 8, and `[0, 10)` locates that fragment inside the passage. Each range includes its start and excludes its end. An inserted newline has a position inside the passage and is marked as presentation. The source offsets refer to PDF.js strings.

For a separate comparison, try **Fixed**, **Sentence**, and **Section / Table-Aware** in [Notebook In [2]](browser-rag/notebook.html#cell-chunking). This teaching cell works on prepared page text. Its **Contextual Headers** option adds a derived prefix, which you can compare with the original slice in the intermediate JSON. A table boundary in the prepared text can help keep a heading and row together. The PDF example shows why the heading first has to survive extraction.

<figure class="kunling-figure" id="chunking-strategies-comparison-figure">
<div class="diagram-scroll-frame">
<img src="figures/04b-chunking-strategies-comparison.svg" alt="A comparison of arbitrary cuts, paragraph and topic splits, parent expansion, and slices that retain table headings." loading="eager" decoding="async">
</div>
<figcaption><strong>Figure 2 — Choose a cut that retains the qualifier.</strong> The diagram compares design patterns. The Inspector uses UTF-16 windows. The Notebook's strategy switch works on prepared text. <a href="figures/04b-chunking-strategies-comparison.svg">Full-size SVG</a> · <a href="figures/04b-chunking-strategies-comparison.drawio">Editable Draw.io source</a></figcaption>
</figure>

<a id="system-functional-decomposition-diagram-nodes-1-6"></a>

## Preserve the table relationship during ingestion

Return to the mismatch you observed. A reader can recover the heading by opening the original page. A pipeline can keep the relationship available by storing the table title, unit, column headings and row together or by retaining a reliable link between them. Use the page and source positions to let a reviewer check the serialization against the original. On a scanned page, first check the recovered reading order and column alignment.

Anyscale’s ingestion guide describes native extraction, layout-aware OCR, structured table output and storing structural metadata alongside text. These are choices for an ingestion pipeline. The sample in this exercise comes from PDF.js text items on a selectable-text page. [Anyscale data ingestion strategies](https://docs.anyscale.com/rag/quality-improvement/data-ingestion-strategies)

<figure class="kunling-figure" id="ocr-table-dual-index-figure">
<div class="diagram-scroll-frame">
<img src="figures/04d-ocr-table-dual-index.svg" alt="A proposed pipeline sends extracted text to a retrieval index and structured rows and headers to a second store after layout checks." loading="eager" decoding="async">
</div>
<figcaption><strong>Figure 3 — Preserve the row and heading in separate representations.</strong> The OCR tools, review gate, and paired stores illustrate a deployment design. The figure’s row count is an example configuration. <a href="figures/04d-ocr-table-dual-index.svg">Full-size SVG</a> · <a href="figures/04d-ocr-table-dual-index.drawio">Editable Draw.io source</a></figcaption>
</figure>

<a id="small-to-big-parent-child-retrieval"></a>

### Retrieve a row and open its parent table

A short passage containing **Net income** can be useful for search. The surrounding table makes the result useful for reading. In a parent-child design, the searchable passage has a link to its parent section. After retrieval, the reader can expand the hit to recover the unit and date headers. That works when the parent retained them during ingestion.

<figure class="kunling-figure" id="metadata-enrichment-parent-child-figure">
<div class="diagram-scroll-frame">
<img src="figures/04c-metadata-enrichment-parent-child.svg" alt="Short passages are indexed for retrieval and linked to larger parent records retaining date, unit and heading." loading="eager" decoding="async">
</div>
<figcaption><strong>Figure 4 — Expand a short hit to its parent.</strong> The token counts illustrate one choice of window sizes. The sample Inspector's result comes from a fixed UTF-16 window. <a href="figures/04c-metadata-enrichment-parent-child.svg">Full-size SVG</a> · <a href="figures/04c-metadata-enrichment-parent-child.drawio">Editable Draw.io source</a></figcaption>
</figure>

## Walk one chunk back to the source

Read the title, unit and year column together before using the amount. On this sample page, `$5,310` belongs to FY2025 Net income and `$3,020` to FY2024 Net income. A source span shows where the words came from. A review still has to establish what those words and cells mean together.

<figure class="kunling-figure">
<div class="diagram-scroll-frame">
<img src="figures/04-evidence-to-calculation.svg" alt="Retrieved passages lead to candidates. A separate proposed path reviews explicit source rows before lookup or calculation." loading="lazy" decoding="async">
</div>
<figcaption><strong>Figure 5 — Review before calculation.</strong> Solid arrows show the retrieval path. The dashed arrows describe a proposed review and calculation layer. The Inspector supplies source-linked candidates for that review.</figcaption>
</figure>

## Your learning task

A passage returns `Revenue | 240 | 180`. In the same file, another passage shows `FY2025 | FY2024`, but its title and unit are outside the window. What would you inspect before answering “What was FY2025 revenue in dollars?” What evidence would you keep together when you index the table again?

<details>
<summary>Check your reasoning</summary>
<p>Open the source table and check that the heading belongs to the same Revenue row. Check the company and reporting scope, the FY2025 column, and the scale printed for the table. A value of <code>240</code> is only a candidate until you establish that relationship. If the scale is USD thousands, the answer is <code>$240,000</code>. If the scale is absent, leave the unit unresolved. Reindex the row alongside its period and unit, with source references for the row and heading.</p>
</details>
