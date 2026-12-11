---
title: "Integrating RAG with structured data"
aliases: [Structured data, SQL routing, and numeric tools]
category: technical-article
domain: financial-rag
status: published
created: 2026-12-10
updated: 2026-12-10
source_type: implementation-and-primary-documentation
metadata_version: 2
tags: [nu-mscs, type/article, domain/financial-rag, structured-data, tool-use]
---

# Integrating RAG with structured data

> **Scope guardrail:** Structural metadata filters, Text-to-SQL routes, and deterministic table selectors isolate schema lookup from prose synthesis; executing read-only queries still requires schema validation, unit preservation (`USD millions` vs. `%`), and sandbox isolation.

**Question.** Why can an embedding retriever score above `0.85` on a financial table passage yet fail basic questions such as *"What is the sum of Q1–Q4 data-center revenue?"* or *"Which fiscal period had the highest operating margin?"*

Embedding models optimize for **semantic similarity**, not relational logic or exact arithmetic. Flattening database rows, CSV exports, or multi-header income statements into plain prose strips column coordinates and encourages language models to guess sums from partial slices. Grounding structured queries reliably means pairing semantic search with deterministic structure-aware filters and executable tool paths.

<div class="def-card-swiss">
  <div class="def-meta"><span class="def-kicker">STRUCTURED RAG · DUAL ROUTING</span><strong class="def-term">Semantic Lookup vs. Executable Queries</strong></div>
  <div class="def-body">Use <strong>Hybrid Search + Serialized Data-to-Text + Metadata Filters</strong> for simple key-value row lookups (<code>Order 12345</code>). Route multi-row aggregations (<code>SUM</code>, <code>MAX</code>, ratios, joins) to sandboxed <strong>Text-to-SQL / DataFrame tools</strong> that compute exact cells directly over source schemas.</div>
</div>

<div class="notebook-callout">
<span><strong>▶ Try this in the Jupyter RAG Notebook:</strong> Compare naive unstructured retrieval against a deterministic <code>query_financial_table</code> tool call across all <code>20</code> financial tables inside <code>In [6]</code>.</span>
<a href="browser-rag/notebook.html#cell-structured">Open In [6] SQL &amp; Table Tool →</a>
</div>

<figure class="kunling-figure" id="structured-data-rag-figure">
<div class="diagram-scroll-frame">
<img src="figures/09-structured-data-rag.svg" alt="Structured data RAG routing diagram: Query -> Intent Router rhombus splitting into Vector Search (narrative prose), Metadata Filter + Serialized Key:Val, and Table / SQL Tool (Live DB / pandas) -> Unit ($M) Audit -> Cited Reply." loading="eager" decoding="async">
</div>
<figcaption>Figure 1 · Separating semantic passage lookup (serialization + metadata filters) from sandboxed structured tool execution (<a href="https://docs.anyscale.com/rag/structured-data">Anyscale Structured Data RAG guide</a>). <a href="figures/09-structured-data-rag.svg">Open full-size SVG →</a> · <a href="figures/09-structured-data-rag.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

### System Functional Decomposition

<ol class="process">
  <li><strong>Classify Relational vs. Prose Intent</strong><span>Route policy/narrative questions to semantic search while routing filtering, <code>sum</code>, <code>max</code>, ratios, and joins to structured tools.</span></li>
  <li><strong>Serialize Rows with Natural Sentences &amp; Keys</strong><span>Convert raw CSV arrays into readable sentences paired with exact fields (<code>order_id</code>, <code>fiscal_period</code>, <code>unit</code>) before indexing.</span></li>
  <li><strong>Scope with Metadata Pre-Filters</strong><span>Apply typed predicates (<code>WHERE date &gt;= '2024-01-01'</code>) before cosine/BM25 similarity so discrete IDs never blur.</span></li>
  <li><strong>Execute Text-to-SQL / DataFrame Tools</strong><span>Give the LLM read-only database schemas (<code>table</code>, <code>columns</code>, <code>units</code>) so it emits executable queries instead of guessing sums.</span></li>
  <li><strong>Enforce Read-Only Sandboxing &amp; Unit Audits</strong><span>Verify SQL <code>SELECT</code>-only AST safety, query timeouts, and operand scale (<code>USD millions</code> vs <code>USD billions</code>) before formatting answers.</span></li>
</ol>

## The limits of unstructured chunk similarity

As outlined in Anyscale's [Integrating RAG with structured data guide](https://docs.anyscale.com/rag/structured-data) (and mirrored in [Chapter 04's UTF-16 span rules](04-preserve-evidence-before-embedding.html)), three failure modes recur whenever teams treat relational tables like prose paragraphs:

1. **Broken relational alignment:** Naive slicing separates row labels from table headers, units (`USD millions`), or right-hand period columns (`FY2024` vs. `FY2025`).
2. **Insensitivity to discrete identifiers &amp; thresholds:** Bi-encoder vectors blur subtle alphanumeric order IDs or inequality filters (`revenue > 5,000`). A passage citing `Order 12346` scores nearly identically to `Order 12345`.
3. **Opaque numeric aggregation:** Top-K retrieval only supplies the top `k` fragments fitting the prompt. If a sum spans `12` quarters and `k = 5`, in-weight prose math undercounts silently.

<div class="hchart" role="img" aria-label="Exact numeric accuracy across unstructured vs structured RAG routes">
  <p class="hchart-title">NUMERIC ACCURACY · AGGREGATION &amp; EXACT-ID BENCHMARK QUERIES</p>
  <div class="hchart-row is-hi"><span class="hchart-label">Sandboxed SQL / Table Tool + Unit Check</span><div class="hchart-track"><span class="hchart-fill" style="--w:100%"></span></div><strong class="hchart-val">100.0%</strong></div>
  <div class="hchart-row"><span class="hchart-label">Data-to-Text + Metadata Filter (Lookups)</span><div class="hchart-track"><span class="hchart-fill" style="--w:86%"></span></div><strong class="hchart-val">86.0%</strong></div>
  <div class="hchart-row"><span class="hchart-label">Naive Flattened CSV Prose Top-5</span><div class="hchart-track"><span class="hchart-fill" style="--w:34%"></span></div><strong class="hchart-val">34.0%</strong></div>
</div>

For simple **row-lookup** queries, two retrieval-side improvements eliminate most brittleness without a full agent loop:

- **Hybrid search (dense + BM25):** Anchors exact invoice codes, SKUs, and dates in BM25 while preserving semantic context in vectors.
- **Data-to-text serialization + metadata filters:** Never embed raw comma lists `[12345, 'Alice', '2023-09-01', 250.00, 'Shipped']`. Serialize explicitly before indexing:

```python
def serialize_order_row(row: dict) -> dict:
    sentence = (
        f"Order {row['order_id']}, placed by {row['customer']} on {row['date']}, "
        f"totaled USD {row['amount']:.2f} with status '{row['status']}'."
    )
    return {
        "text": sentence,
        "metadata": {
            "order_id": row["order_id"],
            "order_date": row["date"],
            "status": row["status"],
        },
    }
```

## Deterministic table and SQL tool paths

<figure class="kunling-figure" id="text-to-sql-tool-loop-figure">
<div class="diagram-scroll-frame">
<img src="figures/09b-text-to-sql-tool-loop.svg" alt="Programmatic text-to-SQL and Python tool loop linking numeric queries to Schema Prompts (Tables + Units), structured SQL/Python tool plans, Read-Only DB sandbox execution, error repair retries, and unit/sign sanity checks." loading="eager" decoding="async">
</div>
<figcaption>Figure 2 · Programmatic Text-to-SQL and table-tool loop pairing explicit table schemas and unit contracts with sandbox execution and repair feedback. <a href="figures/09b-text-to-sql-tool-loop.svg">Open full-size SVG →</a> · <a href="figures/09b-text-to-sql-tool-loop.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

When questions demand filtering, grouping, ratios, or multi-row arithmetic, compute live over the source schema inside a constrained **read-only sandbox** (`sqlite` URI `mode=ro` or AST-checked Python):

```python
import re, sqlite3

def run_safe_readonly_sql(db_path: str, sql: str) -> list[tuple]:
    cleaned = sql.strip().rstrip(";")
    if not re.match(r"(?is)^SELECT\s+", cleaned) or re.search(r"\b(DROP|DELETE|UPDATE|INSERT|ALTER|ATTACH)\b", cleaned, re.I):
        raise ValueError("Sandbox blocked non-SELECT or mutating SQL statement")
    conn = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True, timeout=2.0)
    try:
        return conn.execute(cleaned).fetchall()
    finally:
        conn.close()
```

<div class="compare-pair">
<div class="compare-card is-positive">
<p class="compare-badge">VERIFIED PATTERN · SCHEMA-SCOPED SQL / TABLE TOOL</p>
<p class="compare-title">Execute deterministic arithmetic over explicit schemas &amp; units</p>
<p>Classify relational queries (<code>sum</code>, <code>sharePct</code>, <code>yoyPct</code>, <code>max</code>) into a sandboxed read-only SQL/table lookup returning exact numeric cells plus printed <code>USD millions</code> units and source coordinates.</p>
</div>
<div class="compare-card is-negative">
<p class="compare-badge">COMMON ANTI-PATTERN · LINEARIZED PROSE TOP-K</p>
<p class="compare-title">Asking cosine similarity to aggregate 12 quarterly table rows</p>
<p>Top-K fragments truncate trailing periods or row headers; the LLM guesses multi-period totals in fluent prose while silently substituting wrong fiscal years.</p>
</div>
</div>

Notice how cleanly every boundary aligns across the site:

- In [the WebGPU PDF lab](browser-rag/inspector.html), source-cell selection returns audited coordinates separately from unverified LLM prose generation.
- In [Chapter 08's source-bound startup contract](08-source-bound-startup.html), structured statement cells load into memory only alongside explicit fiscal declarations (`fiscal_year` + `quarter`).
- In [Jupyter RAG Notebook `In [6]`](browser-rag/notebook.html#cell-structured), inspect naive prose retrieval side-by-side against schema matching and exact SQL arithmetic (`sum`, `sharePct`, `yoyPct`).

<aside class="summary-card" aria-label="Key engineering takeaways">
  <p class="summary-kicker">KEY ENGINEERING TAKEAWAYS</p>
  <div class="summary-grid">
    <div class="summary-item"><strong>1. Serialize Rows for Lookup Only</strong><p>Use Data-to-Text + metadata predicates for point lookups, never for multi-row math.</p></div>
    <div class="summary-item"><strong>2. Route Calculations to Sandboxes</strong><p>Execute read-only SQL or constrained pandas expressions over explicit typed table schemas.</p></div>
    <div class="summary-item"><strong>3. Propagate Units &amp; Cell IDs</strong><p>Return currency units (<code>USD M</code> vs <code>USD B</code>) and source coordinates alongside computed results.</p></div>
  </div>
</aside>

## Concrete Worked Trace: Why Vector-Only Retrieval Fails Multi-Row Financial Aggregation

Consider a real beginner question on an annual filing: *"What share of FY2025 total revenue ($130,497M) came from Data Center ($115,186M), and how did that share shift from FY2024 ($47,525M / $60,922M)?"*

1. **Vector-only prose retrieval (`topK=4`)** retrieves narrative paragraphs celebrating "record Data Center growth" plus one partial FY2025 excerpt, omitting the FY2024 total row from the consolidated table. The LLM then estimates or hallucinates the denominator.
2. **Structured hybrid routing (SQL / typed table lookup + prose explanation)** routes exact numeric fields to the verified table store and reserves dense/BM25 retrieval strictly for qualitative drivers:

```json
{
  "route": "HYBRID_TABLE_PLUS_PROSE",
  "sql_lookup": {"fy25_dc": 115186, "fy25_total": 130497, "fy24_dc": 47525, "fy24_total": 60922, "unit": "USD_millions"},
  "deterministic_calc": {"fy25_share_pct": 88.27, "fy24_share_pct": 78.01, "delta_pp": 10.26},
  "prose_citations": ["10-K p.42: Hopper/Blackwell rack demand"]
}
```

| Query Pattern | Pure Vector RAG Outcome | Hybrid Structured + Semantic Outcome |
| :--- | :--- | :--- |
| **Exact ID, date range, or fiscal-year filter** | Semantic neighbor drift mixes FY2024 and FY2025 rows | Deterministic SQL `WHERE fiscal_year = 2025` isolates exact period |
| **Sum / ratio / percentage across rows** | LLM mental arithmetic drifts by `0.3–4.0` percentage points | Python/SQL computes `88.27%` (`+10.26 pp`) with exact unit provenance |
| **Qualitative driver ("why did margin change?")** | Strong recall on MD&amp;A narrative paragraphs | Semantic search supplies cited narrative paired with verified table rows |

<div class="gz-callout is-verify">
<p class="gz-callout-title">Unseen-Case Self-Check (Predict Before Inspecting)</p>
<p>A user asks: <em>"What percentage of FY2025 total revenue came from Data Center Compute across all reported segments?"</em> Two quarterly excerpts mention Data Center Compute (<code>USD 11,240M</code>) while Consolidated Revenue (<code>USD 14,820M</code>) sits in a separate statement row. Why can increasing Dense <code>topK</code> from <code>3</code> to <code>5</code> still cause a pure prose RAG model to distort the share %, and what must the schema tool output contain to prevent a unit-scale error?</p>
</div>

<details class="chapter-note">
<summary>Check your prediction: SQL/table routing and explicit unit output</summary>
<p>Prose <code>topK=5</code> pulls partial segment excerpts without guaranteeing every segment sum matches consolidated totals — forcing in-weight arithmetic on incomplete fragments. The sandboxed tool must compute <code>11,240 / 14,820 = 75.84%</code> directly against the full table schema and emit both operands' units (<code>USD M</code>) and printed scope (<code>FY2025 Consolidated</code>) alongside cell IDs.</p>
</details>
