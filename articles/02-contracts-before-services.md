---
title: "Contracts before services"
aliases: [HTTP schemas, failure envelopes, and commit epochs]
category: technical-article
domain: financial-rag
status: published
created: 2026-10-08
updated: 2026-12-10
source_type: implementation-and-primary-documentation
metadata_version: 2
tags: [nu-mscs, type/article, domain/financial-rag, software-design, api]
---

# Contracts before services

> **Scope guardrail:** Request schemas, status codes, and epoch guards guarantee structured interface boundaries between caller, server, and browser worker; they do not by themselves establish factual correctness of retrieved financial amounts.

**Question.** Why does a production RAG endpoint fail more safely by returning HTTP `422` or `503` than by wrapping a missing dependency inside a `200 OK` *"Sorry, I couldn't find anything"* chat reply?

Callers — whether automated test suites, UI tabs, or downstream financial agents — treat HTTP `200` as a valid domain result. If schema typos (`topK` instead of `top_k`) are silently ignored, or if an unready vector index is disguised behind an empty refusal answer, callers cannot tell a **missing answer in the documents** (`REFUSE`) apart from a **broken service dependency** (`503`). Defining the input/output contract before writing FastAPI handlers makes every failure explicit, inspectable, and recoverable.

<div class="def-card-swiss">
  <div class="def-meta"><span class="def-kicker">INTERFACE DESIGN · CONTRACT FIRST</span><strong class="def-term">Refusal vs. Runtime Failure</strong></div>
  <div class="def-body">A <strong>semantic refusal</strong> (<code>200 OK</code>, <code>mode="REFUSE"</code>) means the pipeline ran cleanly against a verified index and withheld an answer for lack of evidence. A <strong>runtime failure</strong> (<code>401/422/503/504</code>) means auth, schema validation, index readiness, or upstream inference failed and must never be disguised as document evidence.</div>
</div>

<div class="notebook-callout">
<span><strong>▶ Try this in the Jupyter RAG Notebook:</strong> Inspect structured retrieval vs. refusal gates live inside <code>In [4]</code> and <code>In [7]</code>.</span>
<a href="browser-rag/notebook.html#cell-retrieval">Open In [4] Query Pipeline →</a>
</div>

## Follow one HTTP request

Read the diagram first to trace a single `POST /v1/query` or `POST /v1/statement` request from authentication and schema validation through retrieval thresholding and explicit error envelopes:

<figure class="kunling-figure" id="contract-api-flow-figure">
<div class="diagram-scroll-frame">
<img src="figures/02-contract-api-flow.svg" alt="FastAPI contract boundary diagram showing client POST /v1/* passing step 1 Bearer auth and Pydantic extra='forbid' validation (401/422 on reject), step 2 route switch (/query or /statement), step 3 Evidence Service with >= 0.78 threshold (503/504 keeps evidence), and step 4 cited 200 OK JSON." loading="eager" decoding="async">
</div>
<figcaption>Figure 1 · Typed FastAPI contract boundary separating schema/auth rejection (401/422), runtime outage (503/504), and cited 200 OK responses. <a href="figures/02-contract-api-flow.svg">Open full-size SVG →</a> · <a href="figures/02-contract-api-flow.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

### System Functional Decomposition (Diagram Nodes 1-6)

<ol class="process">
  <li><strong>Authenticate Caller Token</strong><span>Verify Bearer credentials using constant-time digest comparison before allocating retriever or model work.</span></li>
  <li><strong>Reject Unknown Schema Fields</strong><span>Validate payloads with strict <code>extra="forbid"</code> rules so misspelled client keys fail immediately with HTTP <code>422</code>.</span></li>
  <li><strong>Route by Contract Intent</strong><span>Dispatch narrative RAG probes to <code>/v1/query</code> and deterministic statement cell lookups to <code>/v1/statement</code>.</span></li>
  <li><strong>Execute Bounded Retrieval</strong><span>Enforce similarity floor (<code>&gt;= 0.78</code>) and explicit request timeouts while tagging log events with <code>request_id</code>.</span></li>
  <li><strong>Distinguish Error Envelopes</strong><span>Map unready stores or upstream timeouts to <code>503</code>/<code>504</code> without fabricating empty fallback prose.</span></li>
  <li><strong>Return Audited Response Envelope</strong><span>Return typed <code>evidence</code> spans alongside <code>mode</code> (<code>REFUSE</code> vs <code>CITED</code>) so callers inspect provenance directly.</span></li>
</ol>

## Strict Pydantic & FastAPI request implementation

Notice how small the contract code is when boundaries are explicit. Rejecting extra keys (`extra="forbid"`) prevents silent typo bugs, while typed error classes ensure an upstream model timeout returns `503`/`504` rather than mutating into a fake `"no evidence found"` message:

```python
from fastapi import FastAPI, HTTPException, Header, Request
from pydantic import BaseModel, ConfigDict, Field
import uuid

class QueryRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    question: str = Field(min_length=3, max_length=600)
    top_k: int = Field(default=5, ge=1, le=20)
    fiscal_period: str | None = Field(default=None, pattern=r"^FY\d{4}(?:Q[1-4])?$")

class EvidenceItem(BaseModel):
    chunk_id: str
    score: float
    page: int
    text: str

class QueryResponse(BaseModel):
    request_id: str
    mode: str  # "REFUSE" | "EVIDENCE_ONLY" | "CITED"
    answer: str | None
    evidence: list[EvidenceItem]

app = FastAPI()

@app.post("/v1/query", response_model=QueryResponse)
def post_query(payload: QueryRequest, authorization: str | None = Header(default=None)):
    req_id = f"req_{uuid.uuid4().hex[:10]}"
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail={"code": "unauthorized", "request_id": req_id})
    # Service lookup & strict separation between runtime outage (503) and sparse evidence (200 + REFUSE)
    hits = search_verified_index(payload.question, top_k=payload.top_k, period=payload.fiscal_period)
    if hits is None:
        raise HTTPException(status_code=503, detail={"code": "index_not_ready", "request_id": req_id})
    if not hits or hits[0].score < 0.78:
        return QueryResponse(request_id=req_id, mode="REFUSE", answer=None, evidence=hits[:1])
    return QueryResponse(request_id=req_id, mode="EVIDENCE_ONLY", answer=None, evidence=hits)
```

## Failure is part of the interface

Every HTTP status code tells the caller *which layer broke* and whether retrying can help. Conflating transport errors with retrieval refusals destroys observability:

| HTTP Status | Meaning in RAG Contract | Retriable? | What Caller Must Show |
| --- | --- | --- | --- |
| **`200` (`mode="CITED"`)** | Evidence passed floor &amp; period gates | No | Cited answer + clickable UTF-16 source spans |
| **`200` (`mode="REFUSE"`)** | Retrieval ran cleanly; support missing | Prompt change | Honest abstention + strongest candidate excerpt |
| **`401 / 403`** | Missing or mismatched Bearer credential | Re-auth | Credential error; never start PDF/GPU work |
| **`422 Unprocessable`** | Unknown JSON field or out-of-range `top_k` | Fix payload | Exact Pydantic field validation error |
| **`503 / 504`** | Vector snapshot unloaded or worker timed out | With backoff | Runtime outage notice; preserve any partial hits |

### Browser work has a commit boundary too

The exact same principle applies inside the single-browser lab (`browser-rag/pdf-app.mjs` + `operation-controller.mjs`). When a user selects a new PDF, builds chunks, or hits Cancel mid-embedding, an old background worker message must **never** overwrite newer UI state. Each operation receives a monotonic commit epoch; finishing computation is only permitted to write DOM state if the controller confirms the attempt was not cancelled or superseded.

<figure class="architecture-figure" id="browser-operation-contract" aria-label="Pure operation lifecycle contract, not an executed browser RAG pipeline">
<div class="figure-heading"><span class="figure-status">03 / TESTED CONTROLLER · CONTRACT ILLUSTRATION</span><h3>Finishing work is not permission to commit.</h3><p>One active operation. Validate before writing. Reject stale messages without changing state. Cancellation closes the commit boundary before replacement.</p></div>
<iframe src="figures/browser-operation.archify.html?theme=light" title="Operation lifecycle contract — controller only" loading="lazy"></iframe>
<figcaption>Figure 2 · Archify contract illustration, not repository-provenance validation or PDF/model execution. The validation gate and rejection boxes explain control flow; they are not additional stored states. A recorded terminal may be result, error or cancellation. <a href="figures/browser-operation.archify.html?theme=light">Open full-size →</a> · <a href="figures/browser-operation.archify.json">Editable JSON</a>.</figcaption>
</figure>

<div class="compare-pair">
  <div class="compare-card is-positive">
    <p class="compare-badge">VERIFIED PATTERN · EXPLICIT CONTRACTS &amp; EPOCHS</p>
    <p class="compare-title">Strict <code>extra="forbid"</code> schemas + monotonic worker commit epochs</p>
    <p>Fail loudly on client typos with <code>422</code>, separate <code>503</code> service outages from semantic <code>REFUSE</code>, and gate async browser writes on the active operation token.</p>
  </div>
  <div class="compare-card is-negative">
    <p class="compare-badge">COMMON ANTI-PATTERN · CATCH-ALL 200 FALLBACK</p>
    <p class="compare-title">Catching exceptions into chat prose and ignoring late worker callbacks</p>
    <p>Hiding broken vector stores behind <code>"I don't know"</code> strings hides production incidents, while unguarded worker callbacks corrupt newer sessions after cancellation.</p>
  </div>
</div>

<details class="audit-drawer">
  <summary>Implementation Provenance &amp; Socket/Contract Acceptance Notes</summary>
  <div class="audit-drawer-body">
    <p>Contract tests distinguish <code>TestClient</code> ASGI schema checks from live socket bindings (health probe readiness, serialized worker exceptions, and bounded request durations). Optional dependency extras (such as statement selection) declare explicit startup readiness errors rather than failing implicitly halfway through a user request.</p>
  </div>
</details>

<aside class="summary-card" aria-label="Key engineering takeaways">
  <p class="summary-kicker">KEY ENGINEERING TAKEAWAYS</p>
  <div class="summary-grid">
    <div class="summary-item"><strong>1. Schema Errors Fail At Entry</strong><p>Pydantic <code>extra="forbid"</code> catches renamed fields with 422 before embeddings run.</p></div>
    <div class="summary-item"><strong>2. Errors Are Structured Data</strong><p>Keep <code>REFUSE</code> (missing evidence) distinct from <code>503/504</code> dependency or timeout failures.</p></div>
    <div class="summary-item"><strong>3. Epoch Locks Browser State</strong><p>Finishing background computation never confers write permission after cancellation.</p></div>
  </div>
</aside>

## Concrete Worked Trace: Validating an Untrusted Query Payload Before Retrieval

Before examining service boundaries, trace what happens when a cold-start client sends two payloads to `POST /query`—one valid and one containing a silent key typo (`"max_results": 8` instead of `"top_k": 8`):

```json
// Payload A (Valid contract -> accepted)
{"question": "What was FY2025 Data Center revenue?", "top_k": 5, "corpus_version": "fy25-10k-v1"}

// Payload B (Unknown field typo -> fail-closed HTTP 422 before retrieval starts)
{"question": "What was FY2025 Data Center revenue?", "max_results": 8, "corpus_version": "fy25-10k-v1"}
```

Without `extra="forbid"`, Payload B silently falls back to `top_k=3`, drops two critical footnote chunks, and returns a confident HTTP `200` answer that looks healthy in logs while silently under-retrieving evidence. With a typed fail-closed contract, Payload B aborts at the entry boundary in `< 1 ms` with an explicit field-level error (`extra_forbidden: max_results`), keeping retrieval metrics clean and debuggable.

<figure class="kunling-figure" id="contract-failure-modes-figure">
<div class="diagram-scroll-frame"><img src="figures/02b-contract-failure-modes.svg" alt="Typed contract boundary comparing raw request validation, immutable chunk span evidence records, corpus version pinning, and fail-closed HTTP 422 rejection" loading="eager" decoding="async"></div>
<figcaption><strong>Figure 2 — Fail-Closed Contract Boundary Before Service Wiring.</strong> Rejecting unknown fields, out-of-range <code>top_k</code> values, and mismatched corpus versions at entry prevents silent recall degradation downstream. <a href="figures/02b-contract-failure-modes.svg">Open full-size SVG →</a> · <a href="figures/02b-contract-failure-modes.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

| Contract Failure Scenario | Loose Dict / Permissive API Behavior | Fail-Closed Typed Contract Behavior |
| :--- | :--- | :--- |
| **Typo in query key (`max_results`)** | Silently ignored; defaults to `top_k=3` and hides recall loss | Rejects immediately with `422 extra_forbidden` before touching index |
| **Index / Embedder version mismatch** | Computes cosine scores across incompatible vector spaces | Halts startup/query on `model_sha256` mismatch |
| **Missing source span offset** | Returns floating text quote impossible to verify in source PDF | Rejects record unless `(doc_id, page, start_utf16, end_utf16)` is present |

<div class="gz-callout is-verify">
<p class="gz-callout-title">Unseen-Case Self-Check (Predict Before Inspecting)</p>
<p>A frontend caller updates its query JSON to send <code>{"question": "FY25 revenue", "max_results": 8}</code> instead of <code>top_k</code>. Under permissive schema parsing vs. strict <code>extra="forbid"</code>, what happens to recall — and why does strict rejection catch the regression on day one?</p>
</div>

<details class="chapter-note">
<summary>Check your prediction: silent default vs. 422 contract guard</summary>
<p>With permissive Pydantic defaults (<code>extra="ignore"</code>), <code>max_results: 8</code> is silently dropped and every request falls back to default <code>top_k=5</code>, degrading recall without error logs. With <code>extra="forbid"</code>, the very first CI or browser call fails immediately with HTTP <code>422 Unprocessable Entity</code> pointing to <code>max_results</code>.</p>
</details>
