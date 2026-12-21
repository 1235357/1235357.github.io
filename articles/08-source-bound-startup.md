---
title: "From installation to a source-bound service"
aliases: [Startup hash closure, pinned snapshots, and multi-hop decomposition]
category: technical-article
domain: financial-rag
status: published
created: 2026-10-13
updated: 2026-12-11
source_type: implementation-and-official-documentation-review
metadata_version: 2
tags: [nu-mscs, type/article, domain/financial-rag, api, packaging, software-design, provenance]
---

# From installation to a source-bound service

After an overnight corpus rebuild, Server A boots with a fresh `chunks.jsonl` sitting next to yesterday’s `manifest.json`. Server B boots with a consistent lexical snapshot and deliberately omits optional statement-table paths. Server A must refuse to start before opening a port; Server B should start cleanly and return `503` only if someone calls the unconfigured statement route.

A source-bound RAG service enforces **fail-fast startup closure**: verify every file’s **SHA-256** byte fingerprint, cross-file references, and optional-feature settings *before* handing an HTTP application to the server runner.

<div class="notebook-callout">
<span><strong>Inspect source snapshots:</strong> Browse pinned source IDs and digests in <code>In [1]</code> before running the Python startup factory trace below.</span>
<a href="browser-rag/notebook.html#cell-corpus">Open In [1] Pinned Corpus Explorer →</a>
</div>

## Decide what the service will serve

Before answering a single query, the startup factory validates four coupled files together: `source_registry` (which documents are allowed), `manifest.json` (expected file hashes and chunk counts), `chunks.jsonl` (the chunked passages), and the build receipt. Notice in Figure 1 that byte hashes alone are not enough — the loader also checks semantic invariants, such as confirming that every chunk’s `page_number` actually exists inside its registered PDF, and re-checks the inputs at the end to catch **TOCTOU** (**Time-of-Check to Time-of-Use** — a race where someone edits a file on disk after verification starts but before loading finishes).

<figure class="kunling-figure" id="source-bound-startup-figure">
<div class="diagram-scroll-frame">
<img src="figures/08-source-bound-startup.svg" alt="Sketch of local artifact inputs, hash checks and relationship validation leading to a ready application or an aborted startup." loading="eager" decoding="async">
</div>
<figcaption>Figure 1 · Source-bound startup gate: verify settings, lock file hashes, validate document-to-page references, recheck inputs after assembly, and only then expose the authenticated /readyz route. <a href="figures/08-source-bound-startup.svg">Open full-size SVG →</a> · <a href="figures/08-source-bound-startup.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

<a id="system-functional-decomposition-diagram-nodes-1-6"></a>

### Startup verification sequence

<ol class="process">
  <li><strong>Validate configuration</strong><span>Resolve the API bearer token and require both optional statement paths together whenever either is set.</span></li>
  <li><strong>Reject partial builds</strong><span>Refuse directories with unfinished-build markers and hash the registry, manifest, chunks, and receipt.</span></li>
  <li><strong>Verify corpus closure</strong><span>Check digests, chunk counts, registered document IDs, and page bounds, then fit the lexical index.</span></li>
  <li><strong>Bind optional PDFs</strong><span>If configured, load local PDFs and bind their bytes to reviewed fiscal-year and quarter declarations.</span></li>
  <li><strong>Recheck TOCTOU drift</strong><span>Re-verify input closure after assembly so a mid-startup file edit aborts instead of serving mixed state.</span></li>
  <li><strong>Serve immutable app</strong><span>Hand the verified in-memory snapshot to the HTTP runner; <code>/readyz</code> (the load-balancer readiness probe) confirms assembly succeeded.</span></li>
</ol>

## Leaving a feature off differs from configuring it incorrectly

Silently ignoring a half-configured feature is a classic deployment trap: an operator sets `statement_source_dir`, forgets `statement_fiscal_declarations`, and assumes the statement index is live until an incident happens. Our startup factory treats the two optional paths as an all-or-nothing pair — supplying neither deliberately selects lexical-only mode, while supplying only one or pointing at drifted bytes aborts startup before the socket opens:

| Startup Configuration | Factory Result | Runtime Route Behavior |
| --- | --- | --- |
| **Consistent corpus, both optional paths omitted** | Starts cleanly (`200 ready`) | `/v1/query` → `200`; `/v1/statement-candidates` → `503 STATEMENT_INDEX_NOT_CONFIGURED` |
| **Only one optional statement path supplied** | Aborts (`ValueError`) | No HTTP server created — partial config never silently degrades |
| **1-byte edit in `chunks.jsonl`** | Aborts (`manifest chunks hash mismatch`) | Refuses stale/tampered index at boot |
| **Valid hashes, chunk `page_number` &gt; PDF pages** | Aborts (semantic bounds error) | Cryptographic match alone cannot bypass structural integrity |

Follow Figure 2 from left to right to compare the solid required lexical path against the dashed optional statement branch. When both optional inputs are absent, the dashed branch stays cleanly bypassed without throwing an error; once either optional input is present, both must validate end to end.

<figure class="architecture-figure" aria-label="Installed corpus API startup and optional statement snapshot">
<div class="figure-heading"><span class="figure-status">INSTALLED CORPUS STARTUP</span><p>Trace the required lexical corpus (solid) versus the deliberately unconfigured statement branch (dashed).</p></div>
<iframe src="figures/corpus-startup.archify.html?theme=light" title="Archify map of the installed corpus startup path" loading="lazy"></iframe>
<figcaption>Figure 2 · Interactive startup topology: follow required registry and corpus verification into the ready app, with optional fiscal declarations and PDFs gated as an all-or-nothing pair. <a href="figures/corpus-startup.archify.json">Editable JSON</a> · <a href="figures/corpus-startup.archify.html?theme=light">Open full-size →</a>.</figcaption>
</figure>

### Minimal fail-fast startup trace

You can exercise all three outcomes — clean lexical-only boot, partial optional config rejection, and 1-byte drift detection — in one short local script against `create_corpus_app`:

```python
from pathlib import Path
from secrets import token_urlsafe
from tempfile import TemporaryDirectory
import sys
from fastapi.testclient import TestClient
from nvidia_rag.serving import create_corpus_app

sys.path.insert(0, str(Path.cwd() / "tests"))
from test_corpus_recipe import Artifact

tok = token_urlsafe(32)
hdrs = {"Authorization": f"Bearer {tok}"}
mk = lambda a, **kw: create_corpus_app(
    {"NVIDIA_RAG_API_TOKEN": tok}, artifact_dir=a.directory,
    source_registry=a.registry, threshold=0.0, top_k=5, document_ids=None, **kw,
)

with TemporaryDirectory() as d:
    art = Artifact(Path(d))
    with TestClient(mk(art)) as c:
        print("ready:", c.get("/readyz", headers=hdrs).json()["status"])
        print("lexical:", c.post("/v1/query", headers=hdrs, json={"question": "Revenue"}).json()["citations"])
        print("statement:", c.post("/v1/statement-candidates", headers=hdrs, json={"question": "Net income?"}).json()["reason"])
    for label, fn in (("one path", lambda: mk(art, statement_source_dir=Path(d))),
                      ("1-byte drift", lambda: (art.directory / "chunks.jsonl").write_bytes((art.directory / "chunks.jsonl").read_bytes() + b"\n") or mk(art))):
        try: fn()
        except ValueError as e: print(f"{label}: {e}")
```

```text
ready: ready
lexical: ['report p.1']
statement: STATEMENT_INDEX_NOT_CONFIGURED
one path: statement_source_dir and statement_fiscal_declarations must be supplied together
1-byte drift: manifest chunks hash mismatch
```

## Multi-hop decomposition & readiness probes over pinned snapshots

Why does pinning one immutable snapshot matter even more for **multi-hop queries** (questions that split into two or more dependent lookups, such as comparing last year’s operating margin against this year’s target)? If a live corpus refreshes halfway between sub-query 1 and sub-query 2, the comparison quietly mixes two different revisions. Figure 3 shows how pinning a snapshot keeps both sub-queries on the same corpus version and returns an explicit missing-fact result whenever either branch lacks support.

<figure class="kunling-figure" id="multihop-decomposition-loop-figure">
<div class="diagram-scroll-frame">
<img src="figures/08b-multihop-decomposition-loop.svg" alt="Application design sketch showing two named evidence requirements, followed by a comparison when both are supported or an explicit missing-fact result." loading="eager" decoding="async">
</div>
<figcaption>Figure 3 · Multi-hop orchestration sketch: decompose compound questions into independent single-fact lookups against one frozen snapshot, verifying each fact’s source and period before computing the comparison. <a href="figures/08b-multihop-decomposition-loop.svg">Open full-size SVG →</a> · <a href="figures/08b-multihop-decomposition-loop.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

When you move from the local lexical index to a dense production vector service, extend the exact same startup gate (Figure 4): verify artifact checksums, confirm embedding dimensions match the loaded encoder, and run one lightweight **canary query** (a known smoke-test lookup) before flipping `/readyz` green.

<figure class="kunling-figure" id="startup-readiness-probe-figure">
<div class="diagram-scroll-frame"><img src="figures/08c-startup-readiness-probe.svg" alt="Schematic of a vector service design with checksum checks, dimension checks, a canary query and a readiness route." loading="eager" decoding="async"></div>
<figcaption>Figure 4 · Readiness probe blueprint: extend lexical checksum checks with vector-dimension validation and a canary query before flipping /readyz green on dense production deployments. <a href="figures/08c-startup-readiness-probe.svg">Open full-size SVG →</a> · <a href="figures/08c-startup-readiness-probe.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

## What happens if a file changes before startup? {#applied-in-my-project}

In [NVIDIA Financial RAG](projects/financial-rag.html), the startup factory verifies corpus files against their manifest in two passes — catching both stale builds and mid-startup edits before exposing `/v1/query` (which runs keyword retrieval at commit `b94c92f`, verified in acceptance run `9687491`). To preview pinned corpus records interactively without Python, browse [Notebook In [1]](browser-rag/notebook.html#cell-corpus). Figures 3 and 4 illustrate how downstream callers can layer multi-hop lookup or dense canary probes onto the same fail-fast startup contract.

**Inspect the code:** [serving.py](https://github.com/1235357/nvidia-financial-rag/blob/b94c92f0fa4c98914e5a2907e5044a943bea134a/src/nvidia_rag/serving.py) · [corpus.py](https://github.com/1235357/nvidia-financial-rag/blob/b94c92f0fa4c98914e5a2907e5044a943bea134a/src/nvidia_rag/corpus.py) · [test_serving.py](https://github.com/1235357/nvidia-financial-rag/blob/b94c92f0fa4c98914e5a2907e5044a943bea134a/tests/test_serving.py) · [acceptance #38428973799](https://github.com/1235357/nvidia-financial-rag/actions/runs/38428973799).

<div class="gz-callout is-verify">
<p class="gz-callout-title">What if all SHA-256 hashes match, but a page number is impossible?</p>
<p>A producer edits a chunk’s <code>page_number</code> to <code>3</code> on a two-page PDF and regenerates every SHA-256 hash in the manifest and receipt so all byte digests match. Should startup succeed or fail, and why?</p>
</div>

<details class="chapter-note">
<summary>Check yourself</summary>
<p>Startup still fails: matching SHA-256 digests prove only file-to-manifest byte agreement, not semantic validity. The corpus loader separately asserts every chunk’s <code>page_number</code> lies within its registered document’s page count (verified in <a href="https://github.com/1235357/nvidia-financial-rag/blob/b94c92f0fa4c98914e5a2907e5044a943bea134a/tests/test_corpus_recipe.py#L87-L95">test_corpus_recipe.py</a>).</p>
</details>
