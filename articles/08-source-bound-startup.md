---
title: "From installation to a source-bound service"
aliases: [Startup hash closure, pinned snapshots, and multi-hop decomposition]
category: technical-article
domain: financial-rag
status: published
created: 2026-10-13
updated: 2026-12-10
source_type: implementation-and-official-documentation-review
metadata_version: 2
tags: [nu-mscs, type/article, domain/financial-rag, api, packaging, software-design, provenance]
---

# From installation to a source-bound service

> **Scope guardrail:** Verifying SHA-256 artifact closure before binding an HTTP port prevents half-upgraded or tampered corpus indexes from ever serving live queries; optional features (such as structured statement selection) stay explicitly disabled when omitted rather than guessing defaults.

**Question.** Why does a service launcher refuse to listen on its TCP port whenever even one chunk file's SHA-256 differs from its manifest — and how do you safely serve **multi-hop queries** across that pinned corpus?

A packaged RAG service rarely fails completely at import time; instead it starts cleanly and serves silently stale vectors, dangling chunk IDs, or half-enabled config flags. By gating startup on **cryptographic hash closure** (`Manifest -> Chunks -> Optional Statement Snapshot -> /readyz`), **leaving a feature off cleanly differs from misconfiguring it**, and compound multi-hop questions decompose safely over verified snapshots.

<div class="def-card-swiss">
  <div class="def-meta"><span class="def-kicker">DEPLOYMENT HYGIENE · SOURCE CLOSURE</span><strong class="def-term">Fail-Closed Startup Closure</strong></div>
  <div class="def-body">Before accepting a single HTTP request, startup computes SHA-256 digests across the manifest, index shards, encoder config, and optional statement catalog. Any dangling link or checksum drift aborts launch rather than serving unverified context.</div>
</div>

<div class="notebook-callout">
<span><strong>▶ Try this in the Jupyter RAG Notebook:</strong> Switch across corpus snapshots and watch versioned document sets drive retrieval and context packing cleanly inside <code>In [1]</code> &amp; <code>In [5]</code>.</span>
<a href="browser-rag/notebook.html#cell-corpus">Open In [1] Pinned Corpus Explorer →</a>
</div>

## Decide what the service will serve

Read the diagram first to see how `Manifest & Chunks`, `Byte Match SHA-256`, and `Integrity Gate` establish the immutable `Corpus Registry` before `/readyz` turns green:

<figure class="kunling-figure" id="source-bound-startup-figure">
<div class="diagram-scroll-frame">
<img src="figures/08-source-bound-startup.svg" alt="Source-bound startup pipeline: Artifact Inputs (Manifest & Chunks) -> Byte Match (Pinned SHA-256) -> No Links Dangling? rhombus -> Corpus Registry -> Bind /readyz, with dashed fail-closed Abort Startup branch on mismatch." loading="eager" decoding="async">
</div>
<figcaption>Figure 1 · Fail-closed startup closure verifying SHA-256 checksums and link integrity before binding /readyz. <a href="figures/08-source-bound-startup.svg">Open full-size SVG →</a> · <a href="figures/08-source-bound-startup.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

### System Functional Decomposition (Diagram Nodes 1-6)

<ol class="process">
  <li><strong>Resolve Installed Artifact Roots</strong><span>Locate pinned manifest JSON, passage index, and encoder metadata relative to the immutable release directory.</span></li>
  <li><strong>Verify SHA-256 Byte Closure</strong><span>Hash every referenced shard on startup so stale caches or interrupted builds cannot load silently.</span></li>
  <li><strong>Check Cross-Reference Links</strong><span>Confirm every passage <code>doc_id</code> and parent table ID resolves inside the active registry with zero dangling links.</span></li>
  <li><strong>Validate Optional Subsystems Explicitly</strong><span>Separate "cleanly omitted" optional features (both flags absent → OFF) from broken partial paths (one flag present → Abort).</span></li>
  <li><strong>Bind <code>/readyz</code> Only After Gate Pass</strong><span>Expose live HTTP listeners strictly once immutable read-only stores are verified in memory.</span></li>
  <li><strong>Decompose Multi-Hop Queries Safely</strong><span>Split compound questions across independent source-pinned sub-queries and refuse if any hop lacks grounded evidence.</span></li>
</ol>

## Leaving a feature off differs from configuring it incorrectly

Notice a critical boundary highlighted inside the interactive Archify startup graph below: if an operator provides **neither** the optional statement index nor its lookup flag, that capability stays cleanly **disabled** (`OFF`) while core retrieval still serves. However, supplying a path that fails hash verification **aborts startup immediately** — never silently degrading a configured capability into "disabled":

<figure class="architecture-figure" aria-label="Installed corpus API startup and optional statement snapshot">
<div class="figure-heading"><span class="figure-status">INSTALLED CORPUS STARTUP / VERIFIED CONTRACT</span><p>Follow accepted settings through verified passage data, the optional statement snapshot and a final input check. The dashed branch leaves statement selection unconfigured.</p></div>
<iframe src="figures/corpus-startup.archify.html?theme=light" title="Archify map of the installed corpus startup path" loading="lazy"></iframe>
<figcaption>Startup composition, with each component linked to its pinned source. Only accepted inputs advance; a failed startup check prevents listening. Original PDFs can produce retained layout omissions without invalidating startup. Editable <a href="figures/corpus-startup.archify.json">JSON</a> · <a href="figures/corpus-startup.archify.html?theme=light">Open full-size →</a>. This diagram explains the installed corpus launcher; it does not depict a GPU model run.</figcaption>
</figure>

```python
import hashlib, json
from pathlib import Path

def verify_corpus_closure(manifest_path: Path) -> dict:
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    root = manifest_path.parent
    for entry in manifest["artifacts"]:
        target = root / entry["path"]
        if not target.is_file():
            raise RuntimeError(f"Startup aborted: missing artifact {entry['path']}")
        actual = hashlib.sha256(target.read_bytes()).hexdigest()
        if actual != entry["sha256"]:
            raise RuntimeError(f"Startup aborted: SHA-256 drift on {entry['path']}")
    # Optional statement snapshot: both absent -> disabled cleanly; partial -> error
    has_stmt = bool(manifest.get("statement_snapshot"))
    has_flag = bool(manifest.get("enable_statement_route"))
    if has_stmt != has_flag:
        raise RuntimeError("Startup aborted: partial statement configuration (provide both or neither)")
    return {"ready": True, "statement_enabled": has_stmt}
```

## Multi-hop query decomposition over a pinned corpus

Once a verified source-bound corpus is online, readers frequently ask compound questions that single-chunk retrieval cannot answer in one shot — such as *"Compare Q4 FY25 Data Center growth against our FY26 capex guidance"* (`Hop 1`: revenue history; `Hop 2`: forward capex guidance).

Using **query decomposition**, an orchestrator splits the multi-hop query into smaller, independent sub-queries (`q1`, `q2`), queries the pinned corpus for each hop separately, and synthesizes an answer **only if every required hop retrieves grounded evidence**:

<figure class="kunling-figure" id="multihop-decomposition-loop-figure">
<div class="diagram-scroll-frame">
<img src="figures/08b-multihop-decomposition-loop.svg" alt="Multi-hop reasoning loop: Multi-Hop Question -> Query Decomposer -> parallel Sub-Query q1 and Sub-Query q2 -> Pinned Corpus -> All Hops Found? rhombus branching to Synthesized Cited Reply or Missing-Hop Refusal." loading="eager" decoding="async">
</div>
<figcaption>Figure 2 · Query decomposition loop checking each sub-hop independently against a pinned index before synthesis. <a href="figures/08b-multihop-decomposition-loop.svg">Open full-size SVG →</a> · <a href="figures/08b-multihop-decomposition-loop.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

```python
def run_multihop_rag(question: str, decomposer, retriever) -> dict:
    sub_queries = decomposer(question)  # e.g. ["Q4 FY25 Data Center growth", "FY26 capex guidance"]
    hop_evidence = {sq: retriever(sq) for sq in sub_queries}
    missing = [sq for sq, hits in hop_evidence.items() if not hits or hits[0]["score"] < 0.78]
    if missing:
        return {"mode": "REFUSE", "missing_hops": missing, "evidence": hop_evidence}
    return {"mode": "READY_FOR_SYNTHESIS", "missing_hops": [], "evidence": hop_evidence}
```

<div class="compare-pair">
  <div class="compare-card is-positive">
    <p class="compare-badge">VERIFIED PATTERN · HASH CLOSURE + HOP AUDIT</p>
    <p class="compare-title">Verify full SHA-256 closure at boot and refuse incomplete multi-hop chains</p>
    <p>Prevents mixed-version shard lookups at runtime and ensures multi-hop synthesis only proceeds when every decomposed sub-query clears the evidence floor.</p>
  </div>
  <div class="compare-card is-negative">
    <p class="compare-badge">COMMON ANTI-PATTERN · SILENT FEATURE DISABLE</p>
    <p class="compare-title">Dropping broken config flags silently and synthesizing from partial single-hop hits</p>
    <p>Turns mistyped paths into invisible missing capabilities and lets models hallucinate missing Hop 2 figures from outdated Hop 1 chunks.</p>
  </div>
</div>

<details class="audit-drawer">
  <summary>Package Entrypoint &amp; Source Acceptance Scope Notes</summary>
  <div class="audit-drawer-body">
    <p>Startup acceptance tests distinguish cleanly between valid unconfigured optional snapshots (both config fields absent) and tampered artifacts (corrupted digests abort listener startup prior to binding HTTP ports). Retained OCR/layout warnings recorded during PDF build remain logged inside manifest diagnostics without masking startup parity.</p>
  </div>
</details>

<aside class="summary-card" aria-label="Key engineering takeaways">
  <p class="summary-kicker">KEY ENGINEERING TAKEAWAYS</p>
  <div class="summary-grid">
    <div class="summary-item"><strong>1. Abort Early on Digest Drift</strong><p>Verify every shard and manifest hash before exposing <code>/readyz</code>.</p></div>
    <div class="summary-item"><strong>2. Off != Broken Configuration</strong><p>Require symmetric opt-in flags so partial/mistyped paths never degrade silently.</p></div>
    <div class="summary-item"><strong>3. Audit Every Hop in Multi-Hop RAG</strong><p>Decompose compound questions and abstain explicitly whenever any sub-query lacks support.</p></div>
  </div>
</aside>

## Concrete Worked Trace: Fail-Fast Readiness Probe on Startup

Suppose a deployment container boots with a freshly rebuilt `384`-dimension MiniLM chunk index (`index_manifest.json`), but an outdated environment variable still points the online query encoder to a `768`-dimension checkpoint. Without source-bound startup checks, the server binds port `8000`, passes a naive `GET /health -> 200` liveness check, and only crashes (or worse, truncates vectors silently) when the first real user query arrives.

With source-bound startup, boot executes four deterministic checks *before* flipping `/ready` to `200`:

```json
{
  "step1_manifest_sha256": "matched (64 docs, 1,240 chunks)",
  "step2_embedding_dim": "FAIL (index=384 vs query_encoder=768)",
  "step3_canary_query": "SKIPPED (halted at step2)",
  "startup_decision": "EXIT_NON_ZERO (refuse live traffic)"
}
```

<figure class="kunling-figure" id="startup-readiness-probe-figure">
<div class="diagram-scroll-frame"><img src="figures/08c-startup-readiness-probe.svg" alt="Source-bound startup pipeline verifying manifest checksum, 384-d embedding dimension parity, and golden canary citation before exposing HTTP 200 readiness" loading="eager" decoding="async"></div>
<figcaption><strong>Figure 3 — Source-Bound Startup &amp; Fail-Fast Readiness Probe.</strong> Verifying manifest checksums, vector dimensions, and a golden canary citation before opening traffic eliminates silent index-encoder drift. <a href="figures/08c-startup-readiness-probe.svg">Open full-size SVG →</a> · <a href="figures/08c-startup-readiness-probe.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

| Startup Verification Gate | Failure Caught at Boot | Consequence If Skipped |
| :--- | :--- | :--- |
| **Manifest &amp; File Checksum** | Truncated index upload or half-written disk snapshot | Intermittent runtime `KeyError` or silent missing filings |
| **Dimension &amp; Metric Parity** | `384-d` index paired with `768-d` or unnormalized query model | Shape crash on first request or garbage cosine rankings |
| **Golden Canary Citation** | Empty BM25 table or broken tokenizer config after upgrade | Live users receive 100% abstentions despite `HTTP 200` health |

<div class="gz-callout is-verify">
<p class="gz-callout-title">Unseen-Case Self-Check (Predict Before Inspecting)</p>
<p>Suppose <code>q1</code> (<em>"FY25 gross margin"</em>) retrieves an exact passage with cosine <code>0.88</code>, while <code>q2</code> (<em>"FY26 gross margin target"</em>) hits nothing above <code>0.54</code> because management gave no quantitative target. Under naive Top-K merge vs. per-hop verification, what does the generator risk emitting?</p>
</div>

<details class="chapter-note">
<summary>Check your prediction: hop-by-hop abstention</summary>
<p>Naive chunk merging fills the prompt with strong <code>q1</code> FY25 passages alone, tempting an unconstrained LLM to extrapolate or copy FY25's gross margin as a "FY26 target." Per-hop gating detects <code>missing_hops=["FY26 gross margin target"]</code> and refuses the second comparison cleanly while citing verified FY25 figures.</p>
</details>
