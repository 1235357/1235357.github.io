---
title: "Integrating RAG with structured data"
aliases: [Structured data, SQL routing, and numeric tools]
category: technical-article
domain: financial-rag
status: draft
created: 2026-12-10
updated: 2026-12-10
source_type: implementation-and-primary-documentation
metadata_version: 1
tags: [nu-mscs, type/article, domain/financial-rag, structured-data, tool-use]
---

# Integrating RAG with structured data

> **Scope guardrail:** Structural metadata, Text-to-SQL routes, and deterministic table selectors isolate schema lookup from unstructured text synthesis; executing read-only queries still requires schema validation, unit preservation, and sandbox isolation.

**Question.** Why can an embedding retriever score above `0.85` on a financial table passage yet fail basic questions such as *"What is the sum of Q1–Q4 data-center revenue?"* or *"Which fiscal period had the highest operating margin?"*

Embedding models optimize for **semantic similarity**, not relational logic or exact arithmetic. Flattening database rows, CSV exports, or multi-header income statements into plain prose strips column coordinates and encourages language models to guess sums from partial slices. Grounding structured queries reliably means pairing semantic search with deterministic structure-aware filters and executable tool paths.

<div class="notebook-callout">
<span><strong>▶ Try this in the Jupyter RAG Notebook:</strong> Compare naive unstructured retrieval against a deterministic <code>query_financial_table</code> tool call in <code>In [6]</code>.</span>
<a href="browser-rag/notebook.html#cell-structured">Open In [6] SQL &amp; Table Tool →</a>
</div>

<figure class="kunling-figure" id="structured-data-rag-figure">
<div class="diagram-scroll-frame">
<img src="figures/09-structured-data-rag.svg" alt="Anyscale-inspired architecture diagram branching user queries across two tracks: semantic document search via metadata pre-filtering and serialization on the top path, and a deterministic Text-to-SQL or DataFrame tool execution path behind a sandbox gate on the bottom path." loading="lazy">
</div>
<figcaption>Figure 1 · Separating semantic passage lookup (serialization + metadata filters) from sandboxed structured tool execution (<a href="https://docs.anyscale.com/rag/structured-data">Anyscale Structured Data RAG guide</a>). <a href="figures/09-structured-data-rag.svg">Open full-size SVG →</a> · <a href="figures/09-structured-data-rag.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

### System Functional Decomposition

| Stage | Responsibility | Input → Output | Failure Prevented |
| --- | --- | --- | --- |
| **1. Query Classifier** | Route factual lookup vs. relational/math intent | Question + schema hints → Semantic / Tool / Hybrid route | Sending sums, sorting, or SQL joins to prose top-K |
| **2. Structure-Aware Prep** | Serialize CSV/SQL rows cleanly with typed metadata | Raw record → sentence + `{docId, fiscalPeriod, unit}` | Losing column headers or cross-filtering wrong years |
| **3. Metadata Pre-Filter** | Scope dense/BM25 pool before scoring | Query qualifiers (`FY2025`, ID) → narrowed chunk set | Cross-period decoy hits beating exact targets on cosine |
| **4. Text-to-SQL / DataFrame** | Translate natural language into executable query | Question + table schema → constrained SQL / pandas expr | Hallucinated mental arithmetic inside prose decoding |
| **5. Sandbox &amp; Cell Audit** | Execute read-only code and retain cell coordinates | AST / SQL check → computed value + source cell locator | Arbitrary code execution or silent unit mismatch |

## The limits of unstructured chunk similarity

As outlined in Anyscale's [Integrating RAG with structured data guide](https://docs.anyscale.com/rag/structured-data) (and mirrored in [Chapter 04's UTF-16 span rules](04-preserve-evidence-before-embedding.html)), three failure modes recur whenever teams treat relational tables like prose paragraphs:

1. **Broken relational alignment:** Naive fixed-character slicing splits row labels away from table headers, units (`$ in millions`), or right-hand period columns (`FY2024` vs. `FY2025`). Even intact chunks force attention across linearized tokens rather than column schemas.
2. **Insensitivity to exact identifiers and thresholds:** Bi-encoder vectors blur subtle alphanumeric part numbers, CUSIPs, invoice IDs, or inequality constraints (`revenue > 5,000`). A passage citing `Order 12346` scores nearly identically to `Order 12345`.
3. **Opaque numeric aggregation:** Top-K retrieval only supplies the top `k` fragments that fit the context window. If an aggregation spans `12` quarterly records and `k = 5`, an LLM forced to answer from retrieved chunks will undercount while sounding confident.

For simple single-row lookups where a full relational agent is unnecessary, two **retrieval-side improvements** address much of the brittleness before changing the query stack:

- **Hybrid search (dense + lexical):** Pair vector similarity with BM25/keyword scoring (explored in [Chapter 03](03-ranking-is-not-confidence.html)) so rare identifiers, dates, and exact SKUs anchor exact matches instead of drifting semantically.
- **Data-to-text serialization + metadata filters:** Convert structured rows into explicit natural-language sentences paired with strongly typed metadata before indexing. For example, raw row `[12345, 'Alice', '2023-09-01', 250.00, 'Shipped']` serializes into `"Order 12345, placed by Alice on 2023-09-01, totaled $250.00 with status 'Shipped'"`, while keeping `order_id`, `order_date`, and `status` in structured metadata for exact pre-filtering.

## Deterministic table and SQL tool paths

<figure class="kunling-figure" id="text-to-sql-tool-loop-figure">
<div class="diagram-scroll-frame">
<img src="figures/09b-text-to-sql-tool-loop.svg" alt="Programmatic text-to-SQL and Python tool loop linking numeric queries to Schema Prompts (Tables + Units), structured SQL/Python tool plans, Read-Only DB sandbox execution, error repair retries, and unit/sign sanity checks." loading="lazy">
</div>
<figcaption>Figure 2 · Programmatic Text-to-SQL and table-tool loop pairing explicit table schemas and unit contracts with sandbox execution and repair feedback. <a href="figures/09b-text-to-sql-tool-loop.svg">Open full-size SVG →</a> · <a href="figures/09b-text-to-sql-tool-loop.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

<div class="compare-pair">
<div class="compare-card is-positive">
<span class="compare-badge">Positive Example · Schema-Scoped SQL / Table Tool</span>
<p class="compare-title">Execute deterministic arithmetic over explicit schemas &amp; units</p>
<p>Classify relational queries (<code>sum</code>, <code>sharePct</code>, <code>yoyPct</code>, <code>max</code>) into a sandboxed read-only SQL/table lookup returning exact numeric cells plus printed <code>$M</code> units and source coordinates.</p>
</div>
<div class="compare-card is-negative">
<span class="compare-badge">Negative Example · Linearized Prose Top-K</span>
<p class="compare-title">Asking cosine similarity to aggregate 12 quarterly table rows</p>
<p>Top-K fragments truncate trailing periods or row headers; the LLM guesses multi-period totals in fluent prose while silently substituting wrong fiscal years.</p>
</div>
</div>

When a question requires filtering, grouping, maxima/minima, ratios, or multi-row arithmetic, compute the answer **live over the source schema** instead of matching pre-serialized prose:

1. **Text-to-SQL:** Expose exact read-only schema definitions (`table_name`, column names, types, units, and sample enums) to the reasoning step so the model emits a structured SQL query executed directly against the database.
2. **DataFrame agents:** For local CSV/Parquet files, inspect schema summaries (`df.dtypes`, column headings) and execute deterministic expressions (`df.loc[df['fiscal_period'] == 'FY2025', 'revenue'].sum()`) rather than sampling raw slices into the prompt.
3. **Scoped programmatic tools (`ReAct` + sandboxing):** Wrap table lookup, Python calculation, and period verification behind typed tool interfaces with explicit read-only permissions, query timeouts, allowlisted functions, and unit checks (`$M` vs. `$B`). Never evaluate model-generated code directly on an unsandboxed host process.

Notice how our own project separates these boundaries cleanly:

- In [the WebGPU PDF lab](browser-rag/inspector.html), source-cell selection returns audited coordinates cleanly apart from unverified LLM prose generation.
- In [Chapter 08's source-bound startup contract](08-source-bound-startup.html), structured PDF statement cells load into an immutable memory snapshot only when accompanied by explicit fiscal-period declarations (`fiscal_year` + `quarter`).
- In [Jupyter RAG Notebook `In [6]`](browser-rag/notebook.html#cell-structured), every query executes both paths side by side: naive prose retrieval vs. deterministic schema matching, SQL predicate synthesis, exact arithmetic (`sum`, `sharePct`, `yoyPct`), and explicit unit attribution.

### Checkpoint Before Continuing

- Which class of questions should skip prose Top-K entirely and invoke a deterministic schema tool instead?
- Why must metadata pre-filters run **before** similarity ranking when querying across multiple fiscal years?
- How does sandboxed `Text-to-SQL` execution still fail if column units (`$ in millions` vs. `% margin`) are omitted from the schema description?

<div class="gz-callout is-verify">
<p class="gz-callout-title">Unseen-Case Self-Check (Predict Before Inspecting)</p>
<p>A user asks: <em>"What percentage of FY2025 total revenue came from Data Center Compute across all reported segments?"</em> Two quarterly excerpts mention Data Center Compute (<code>$11,240M</code>) while Consolidated Revenue (<code>$14,820M</code>) sits in a separate statement row.</p>
<p><strong>Question:</strong> Why can increasing Dense <code>topK</code> from <code>3</code> to <code>5</code> still cause a pure prose RAG model to output a distorted share %, and what must the schema tool output contain to prevent a unit-scale error?</p>
</div>

<details class="chapter-note">
<summary>Check your prediction: SQL/table routing and explicit unit output</summary>
<p>Prose <code>topK=5</code> pulls partial segment excerpts without guaranteeing every segment sum matches consolidated totals — forcing in-weight arithmetic on incomplete fragments. The sandboxed tool must compute <code>11,240 / 14,820 = 75.84%</code> directly against the full table schema and emit both operands' units (<code>$M</code>) and printed scope (<code>FY2025 Consolidated</code>) alongside cell IDs.</p>
</details>
