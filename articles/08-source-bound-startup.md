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

An operator restarts a financial search service after a corpus build. The new `chunks.jsonl` is on disk, while `manifest.json` still describes the previous bytes. On another machine the snapshot is consistent, and the operator has deliberately left statement lookup unconfigured. Which machine should start?

The installed Python package makes these distinct outcomes. Its startup factory loads a verified **lexical** corpus. Supplying both the local PDFs and their reviewed fiscal declarations additionally enables a statement-cell snapshot. A mixed corpus stops construction. A consistent corpus with both optional inputs omitted can serve lexical queries. [Pinned startup guide](https://github.com/1235357/nvidia-financial-rag/blob/b94c92f0fa4c98914e5a2907e5044a943bea134a/docs/verified-corpus-startup.md)

<div class="notebook-callout">
<span><strong>Preview the evidence model.</strong> The separate browser Notebook lets you inspect source identities in <code>In [1]</code> and retained passages in <code>In [5]</code>. Run the Python example below to exercise the actual package startup factory.</span>
<a href="browser-rag/notebook.html#cell-corpus">Open In [1] Pinned Corpus Explorer →</a>
</div>

## Decide what the service will serve

Read the diagram first as a sketch of the startup sequence. The core corpus consists of an exact source registry, a manifest, newline-delimited chunk records and a completed build receipt. The factory checks their identities and the relationships among them before returning an HTTP application. For example, the document and page named by a chunk must agree with the registered source and the manifest's page count. [Pinned corpus verification](https://github.com/1235357/nvidia-financial-rag/blob/b94c92f0fa4c98914e5a2907e5044a943bea134a/src/nvidia_rag/corpus.py)

<figure class="kunling-figure" id="source-bound-startup-figure">
<div class="diagram-scroll-frame">
<img src="figures/08-source-bound-startup.svg" alt="Sketch of local artifact inputs, hash checks and relationship validation leading to a ready application or an aborted startup." loading="eager" decoding="async">
</div>
<figcaption>Figure 1 · A schematic of verified inputs and the application boundary. In the package, the HTTP runner starts after the factory returns. The authenticated <code>/readyz</code> route reports that the application assembled. <a href="figures/08-source-bound-startup.svg">Open full-size SVG →</a> · <a href="figures/08-source-bound-startup.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

### System Functional Decomposition (Diagram Nodes 1-6)

<ol class="process">
  <li><strong>Check startup settings.</strong><span>Resolve the API credential, then require the two optional statement paths together when either is supplied.</span></li>
  <li><strong>Capture the input bytes.</strong><span>Resolve absolute local paths. Catch unfinished or failed builds using their marker files. Record the source registry, manifest, chunk file and build receipt hashes.</span></li>
  <li><strong>Read and validate the corpus.</strong><span>Verify hashes, expected counts, registered document identities and page references. Fit the in-memory lexical retriever on the requested registered scope.</span></li>
  <li><strong>Build the optional statement snapshot.</strong><span>Load the declared local PDFs in the same selected scope and bind their bytes to explicit reviewed fiscal periods.</span></li>
  <li><strong>Check again after assembly.</strong><span>Recheck the corpus closure and, if configured, the startup inputs for the statement snapshot. A changed input during assembly causes the factory to fail.</span></li>
  <li><strong>Hand the accepted app to the runner.</strong><span>The CLI invokes the server after the factory returns. The application uses its accepted in-memory snapshot for requests.</span></li>
</ol>

## Leaving a feature off differs from configuring it incorrectly

The optional paths are the directory holding the original PDFs and the file containing fiscal declarations. Omit both for lexical mode. Supply one by itself and the factory rejects the settings before reading the corpus. Supply both and the loader validates the declarations, registered PDF bytes and requested document scope. The declaration names the fiscal year and quarter explicitly, including a null quarter for an annual report. When the configuration selects no declared reports, statement startup fails. [Factory and CLI](https://github.com/1235357/nvidia-financial-rag/blob/b94c92f0fa4c98914e5a2907e5044a943bea134a/src/nvidia_rag/serving.py) · [Statement startup checks](https://github.com/1235357/nvidia-financial-rag/blob/b94c92f0fa4c98914e5a2907e5044a943bea134a/src/nvidia_rag/statement_startup.py)

<figure class="architecture-figure" aria-label="Installed corpus API startup and optional statement snapshot">
<div class="figure-heading"><span class="figure-status">INSTALLED CORPUS STARTUP</span><p>Follow the source registry and the completed corpus into the application. The optional branch adds the explicit fiscal declarations and original PDFs before the final input checks.</p></div>
<iframe src="figures/corpus-startup.archify.html?theme=light" title="Archify map of the installed corpus startup path" loading="lazy"></iframe>
<figcaption>Startup composition with pinned source references. The dashed path represents deliberately unconfigured statement selection. Original PDFs may record layout omissions in the accepted snapshot. Editable <a href="figures/corpus-startup.archify.json">JSON</a> · <a href="figures/corpus-startup.archify.html?theme=light">Open full-size →</a>.</figcaption>
</figure>

Both omitted, incomplete configuration and a failed byte check can therefore look different to an operator. Lexical mode produces an HTTP application. A partially configured or inconsistent startup raises an error before the runner receives an application. The exercise below lets you compare the outcomes using the package code.

## Multi-hop query decomposition over a pinned corpus

A stable snapshot makes it possible to compare what two requests saw. Consider a dashboard comparing last year's gross margin against this year's target. The first request can cite a table with the historical margin. The second still needs a passage stating the target. A matching historical passage cannot supply that missing fact.

An application orchestrator can ask the two questions separately, carry the relevant source and period for each, and check each requirement before comparing the two values. The installed lexical entry point takes one question per request. The orchestration below is a design sketch at the application layer. [Pinned query handler](https://github.com/1235357/nvidia-financial-rag/blob/b94c92f0fa4c98914e5a2907e5044a943bea134a/src/nvidia_rag/api.py#L203-L278)

<figure class="kunling-figure" id="multihop-decomposition-loop-figure">
<div class="diagram-scroll-frame">
<img src="figures/08b-multihop-decomposition-loop.svg" alt="Application design sketch showing two named evidence requirements, followed by a comparison when both are supported or an explicit missing-fact result." loading="eager" decoding="async">
</div>
<figcaption>Figure 2 · A caller-side decomposition sketch. Check each requested value against its own source and period before calculating the comparison. <a href="figures/08b-multihop-decomposition-loop.svg">Open full-size SVG →</a> · <a href="figures/08b-multihop-decomposition-loop.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

## Concrete Worked Trace: Fail-Fast Readiness Probe on Startup

Run this script from the pinned Python checkout. The repo's `Artifact` test helper creates a one-passage synthetic corpus with known bytes. In an isolated Python 3.11 or newer environment, install the checkout with `python -m pip install ".[api]" pytest`. Save the example as a Python script and run it from the checkout root. It calls the actual startup factory and uses FastAPI's in-process `TestClient`. All fixture writes go to a temporary directory. [Pinned checkout](https://github.com/1235357/nvidia-financial-rag/tree/b94c92f0fa4c98914e5a2907e5044a943bea134a) · [Synthetic corpus helper](https://github.com/1235357/nvidia-financial-rag/blob/b94c92f0fa4c98914e5a2907e5044a943bea134a/tests/test_corpus_recipe.py#L38-L79)

```python
from pathlib import Path
from secrets import token_urlsafe
from tempfile import TemporaryDirectory
import sys

from fastapi.testclient import TestClient
from nvidia_rag.serving import create_corpus_app

sys.path.insert(0, str(Path.cwd() / "tests"))
from test_corpus_recipe import Artifact


token = token_urlsafe(32)
headers = {"Authorization": f"Bearer {token}"}


def create(artifact, **statement_options):
    return create_corpus_app(
        {"NVIDIA_RAG_API_TOKEN": token},
        artifact_dir=artifact.directory,
        source_registry=artifact.registry,
        threshold=0.0,
        top_k=5,
        document_ids=None,
        **statement_options,
    )


def show_failure(label, artifact, **statement_options):
    try:
        create(artifact, **statement_options)
    except ValueError as error:
        print(f"{label}: {error}")
    else:
        raise AssertionError(f"Expected startup to refuse {label}")


with TemporaryDirectory() as directory:
    root = Path(directory)
    artifact = Artifact(root)
    with TestClient(create(artifact)) as client:
        ready = client.get("/readyz", headers=headers)
        lexical = client.post(
            "/v1/query", headers=headers, json={"question": "Revenue"}
        )
        statement = client.post(
            "/v1/statement-candidates", headers=headers,
            json={"question": "What was net income?"},
        )
        print("readiness:", ready.status_code, ready.json()["status"])
        print("lexical:", lexical.status_code, lexical.json()["citations"])
        print("statement:", statement.status_code, statement.json()["reason"])

    show_failure("one optional path", artifact, statement_source_dir=root)
    chunks = artifact.directory / "chunks.jsonl"
    chunks.write_bytes(chunks.read_bytes() + b"\n")
    show_failure("changed chunk bytes", artifact)
```

```text
readiness: 200 ready
lexical: 200 ['report p.1']
statement: 503 STATEMENT_INDEX_NOT_CONFIGURED
one optional path: statement_source_dir and statement_fiscal_declarations must be supplied together
changed chunk bytes: manifest chunks hash mismatch
```

Here, readiness means an application has been assembled. An unavailable optional route can coexist with that result. The invalid startup cases have no route response because the factory raises before returning. The public test suite also alters synthetic inputs during app assembly and verifies that the final recheck refuses the resulting snapshot. [Pinned startup tests](https://github.com/1235357/nvidia-financial-rag/blob/b94c92f0fa4c98914e5a2907e5044a943bea134a/tests/test_serving.py)

<figure class="kunling-figure" id="startup-readiness-probe-figure">
<div class="diagram-scroll-frame"><img src="figures/08c-startup-readiness-probe.svg" alt="Schematic of a vector service design with checksum checks, dimension checks, a canary query and a readiness route." loading="lazy" decoding="async"></div>
<figcaption>Figure 3 · A separate vector-service design sketch. The illustration's embedding dimensions and canary query are prospective checks. The observed Python example uses lexical retrieval and the package's authenticated <code>/readyz</code> marker. <a href="figures/08c-startup-readiness-probe.svg">Open full-size SVG →</a> · <a href="figures/08c-startup-readiness-probe.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

<details class="audit-drawer">
<summary>Package Entrypoint &amp; Source Acceptance Scope Notes</summary>
<div class="audit-drawer-body">
<p>The in-process script exercises the package's app factory and responses. The separate <a href="https://github.com/1235357/nvidia-financial-rag/actions/runs/38428973799">recorded package acceptance</a> ran the installed command on owned local fixture listeners at revision <code>9687491</code>. Those fixtures exercised the configured and unconfigured routes. A financial claim still needs review against its original report, period, row, and units.</p>
</div>
</details>

**Try another case.** A producer creates a fresh copy of the fixture and updates the chunk's page to 3. It also regenerates the manifests and receipts so every digest matches. The manifest still describes a two-page PDF. Which check should reject the snapshot?

<details class="chapter-note">
<summary>Check your prediction</summary>
<p>The corpus loader checks that a passage's page is within its referenced document. Matching byte hashes only show that the files agree with the recorded bytes. To replay the semantic check, make a fresh <code>Artifact</code>, set <code>artifact.records[0]["page_number"] = 3</code>, and call <code>artifact.sync()</code> before passing it to <code>show_failure</code>. The <a href="https://github.com/1235357/nvidia-financial-rag/blob/b94c92f0fa4c98914e5a2907e5044a943bea134a/tests/test_corpus_recipe.py#L87-L95">pinned fixture test</a> also checks this case.</p>
</details>
