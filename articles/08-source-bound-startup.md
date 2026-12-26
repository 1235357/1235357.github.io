---
title: "From installation to a source-bound service"
aliases: [Startup hash closure, pinned snapshots, and multi-hop decomposition]
category: technical-article
domain: financial-rag
status: published
created: 2026-10-13
updated: 2026-12-26
source_type: implementation-and-official-documentation-review
metadata_version: 2
tags: [nu-mscs, type/article, domain/financial-rag, api, packaging, software-design, provenance]
---

# From installation to a source-bound service

Imagine a corrected report arriving under the name `Q2-report.pdf`. A reader opens the search result and sees yesterday’s revenue. The link still leads to page 4, where the number has changed.

The keyword service can start successfully in this situation. It builds its index from previously extracted text. The optional statement service also opens selected PDFs at startup. That difference determines which edits the two services can see.

Keep page 4 open beside the search result. After each restart, look for the first moment the number on the screen matches the one on the page.

<div class="notebook-callout">
<span><strong>Saved records.</strong> Cell 1 shows the documents available to the browser notebook. The Python example below uses a separate test collection.</span>
<a href="browser-rag/notebook.html#cell-corpus">Open In [1] Pinned Corpus Explorer →</a>
</div>

## Decide what the service will serve

At startup, the keyword service checks four files. The first names the reports. The other three describe a completed extraction.

- The registry at `source_registry` gives each report an identifier, filename, source address and SHA-256 fingerprint. A fingerprint is a value computed from the bytes of a file.
- `manifest.json` repeats each report’s identity, records the page and passage counts and stores the fingerprint of the passage file.
- `chunks.jsonl` contains the saved passages. Each entry includes the report identifier and the page from which the text came.
- `build-receipt.json` records a completed build, the observed counts and fingerprints of the other three files.

The loader can compare the PDF fingerprint written in the registry with the one written in the manifest. Both may still describe yesterday’s report. To notice a replacement, something must read the PDF now on disk.

<figure class="kunling-figure" id="source-bound-startup-figure">
<div class="diagram-scroll-frame">
<img src="figures/08-source-bound-startup.svg" alt="Sketch of local artifact inputs, hash checks and relationship validation leading to a ready application or an aborted startup." loading="eager" decoding="async">
</div>
<figcaption>Figure 1 · The manifest and passage file take part in two checks. Their fingerprints must agree with the saved records and each passage must refer to a page within the recorded range. <a href="figures/08-source-bound-startup.svg">Open full-size SVG →</a> · <a href="figures/08-source-bound-startup.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

<a id="system-functional-decomposition-diagram-nodes-1-6"></a>

### Startup verification sequence

<ol class="process">
  <li><strong>Read the settings</strong><span>Check the access token and confirm that the operator supplied both statement options or neither.</span></li>
  <li><strong>Check for an unfinished build</strong><span>Stop on a pending or failed build marker. Record a fresh fingerprint for each of the four files.</span></li>
  <li><strong>Build the keyword index</strong><span>Compare the saved fingerprints, confirm document and page references and count the passages before indexing them.</span></li>
  <li><strong>Read the selected PDFs when requested</strong><span>Check the fiscal declarations against the registry. For each selected, declared report, check the actual PDF and extract the table cells.</span></li>
  <li><strong>Check for changes</strong><span>After constructing the application, compare the inputs again. A difference still visible at this point stops startup.</span></li>
  <li><strong>Open the listening port</strong><span>The installed command starts the server. An authenticated request to <code>/readyz</code> checks whether the in-memory application is ready.</span></li>
</ol>

## Leaving a feature off differs from configuring it incorrectly

An operator points `statement_source_dir` at a folder of reports. Without `statement_fiscal_declarations`, the application has no reviewed list of which reports to use for which periods. It stops before loading the corpus. Omitting both settings is a valid way to run keyword search on its own.

The first two rows below use the same synthetic PDF with a newline added after extraction. The printed table stays the same. Only the file’s bytes change.

| Change before restart | What the application reads | Result |
| --- | --- | --- |
| Edited PDF, neither option set | Four saved files | Keyword search starts. A valid statement request returns `503 STATEMENT_INDEX_NOT_CONFIGURED`. |
| Edited PDF, both options set | Four saved files, fiscal declarations and selected PDF | Startup stops with `statement source PDF identity mismatch`. |
| Only the directory supplied | Settings | The missing companion path stops startup. |
| Extra newline in `chunks.jsonl` | Passage bytes and manifest | The loader reports `manifest chunks hash mismatch`. |
| A passage claims page 3 of a two-page report, with matching fingerprints | Passage fields and recorded page count | The loader reports `chunk page exceeds document page bound`. |

The final two cases fail at different points. A newline changes the bytes even when it adds no text to the index. A page outside the recorded range can survive every fingerprint check.

<figure class="architecture-figure" aria-label="Installed corpus API startup and optional statement snapshot">
<div class="figure-heading"><span class="figure-status">INSTALLED CORPUS STARTUP</span><p>The dashed path reads the selected statements. With neither option set, the solid path goes straight from the keyword index to application setup.</p></div>
<iframe src="figures/corpus-startup.archify.html?theme=light" title="Archify map of the installed corpus startup path" loading="lazy"></iframe>
<figcaption>Figure 2 · Both paths recheck the inputs they used. The service then answers requests from memory. <a href="figures/corpus-startup.archify.json">Editable JSON</a> · <a href="figures/corpus-startup.archify.html?theme=light">Open full-size →</a>.</figcaption>
</figure>

### Minimal fail-fast startup trace

This example uses the [startup factory wrapper](https://github.com/1235357/nvidia-financial-rag/blob/b94c92f0fa4c98914e5a2907e5044a943bea134a/tests/test_serving.py#L35-L38) and the [generated corpus](https://github.com/1235357/nvidia-financial-rag/blob/b94c92f0fa4c98914e5a2907e5044a943bea134a/tests/test_corpus_recipe.py#L37-L84) at revision `b94c92f`. From the checkout root, run the script in a Python environment with the package’s `api` and `dev` extras installed. The test client works in memory.

The first restart supplies only the directory. The second adds a single byte to the passage file. For the third, `sync()` rewrites the passages and refreshes the fingerprints after assigning page 3 to a two-page report.

```python
from pathlib import Path
from tempfile import TemporaryDirectory
import sys

sys.path.insert(0, str(Path.cwd() / "src"))
sys.path.insert(0, str(Path.cwd() / "tests"))
from fastapi.testclient import TestClient
from test_corpus_recipe import Artifact
from test_serving import HEADERS, QUESTION, create


def expect_stop(label, corpus, **options):
    try:
        create(corpus, **options)
    except ValueError as error:
        print(label, error)
    else:
        raise AssertionError(f"{label} unexpectedly started")


with TemporaryDirectory() as directory:
    root = Path(directory).resolve()
    corpus = Artifact(root)
    with TestClient(create(corpus)) as client:
        print("ready:", client.get("/readyz", headers=HEADERS).json()["status"])
        found = client.post("/v1/query", headers=HEADERS,
                            json={"question": "Revenue"})
        print("lexical:", found.status_code, found.json()["citations"])
        rows = client.post("/v1/statement-candidates", headers=HEADERS,
                           json={"question": QUESTION})
        print("statement:", rows.status_code, rows.json()["reason"])

    expect_stop("one path:", corpus, statement_source_dir=root)
    chunks = corpus.directory / "chunks.jsonl"
    chunks.write_bytes(chunks.read_bytes() + b"\n")
    expect_stop("1-byte drift:", corpus)

    corpus.records[0]["page_number"] = 3
    corpus.sync()
    expect_stop("page bound:", corpus)
```

```text
ready: ready
lexical: 200 ['report p.1']
statement: 503 STATEMENT_INDEX_NOT_CONFIGURED
one path: statement_source_dir and statement_fiscal_declarations must be supplied together
1-byte drift: manifest chunks hash mismatch
page bound: chunk page exceeds document page bound
```

The keyword request returned a citation from the saved passages. That tells us where the old text came from. To check the revised amount, open the replacement PDF and compare the table on page 4 with that passage.

## Multi-hop decomposition & readiness probes over pinned snapshots

Suppose a reader wants to compare last year’s operating margin with this year’s target. The first lookup finds the past figure. Before the second lookup starts, someone publishes a revised target. Without a fixed set of reports, the two lookups could use different revisions.

Figure 3 proposes keeping both lookups on one version. That solves the revision problem. The application still has to check whether the selected version contains both facts. If the target is missing, the reader needs to know which part of the comparison remains open.

<figure class="kunling-figure" id="multihop-decomposition-loop-figure">
<div class="diagram-scroll-frame">
<img src="figures/08b-multihop-decomposition-loop.svg" alt="Application design sketch showing two named evidence requirements, followed by a comparison when both are supported or an explicit missing-fact result." loading="eager" decoding="async">
</div>
<figcaption>Figure 3 · The proposed comparison requires a source and period for both facts. The missing-target path leaves the comparison unresolved. <a href="figures/08b-multihop-decomposition-loop.svg">Open full-size SVG →</a> · <a href="figures/08b-multihop-decomposition-loop.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

A vector index stores lists of numbers produced by an encoder. In the proposed design below, the loader checks that those lists have the dimensions the active encoder expects. It then searches for a known passage and checks the first citation. A successful test covers that particular example.

<figure class="kunling-figure" id="startup-readiness-probe-figure">
<div class="diagram-scroll-frame"><img src="figures/08c-startup-readiness-probe.svg" alt="Schematic of a vector service design with checksum checks, dimension checks, a canary query and a readiness route." loading="eager" decoding="async"></div>
<figcaption>Figure 4 · The proposed vector service checks a known result before reporting readiness at <code>/ready</code>. The installed keyword service uses <code>/readyz</code>. <a href="figures/08c-startup-readiness-probe.svg">Open full-size SVG →</a> · <a href="figures/08c-startup-readiness-probe.drawio">Editable Draw.io XML →</a></figcaption>
</figure>

## What happens if a file changes before startup? {#applied-in-my-project}

In [NVIDIA Financial RAG](projects/financial-rag.html), a successful keyword restart shows that the four saved files passed their checks. For the corrected report on page 4, an operator still needs to review the replacement, update the registry, rebuild the passages and link the citation to the same revision. The [browser notebook’s first cell](browser-rag/notebook.html#cell-corpus) offers a view of saved records.

The pinned [startup sequence](https://github.com/1235357/nvidia-financial-rag/blob/b94c92f0fa4c98914e5a2907e5044a943bea134a/src/nvidia_rag/serving.py) calls the [corpus loader](https://github.com/1235357/nvidia-financial-rag/blob/b94c92f0fa4c98914e5a2907e5044a943bea134a/src/nvidia_rag/corpus.py) before deciding whether to run the [statement loader](https://github.com/1235357/nvidia-financial-rag/blob/b94c92f0fa4c98914e5a2907e5044a943bea134a/src/nvidia_rag/statement_startup.py#L221-L255). The [startup tests](https://github.com/1235357/nvidia-financial-rag/blob/b94c92f0fa4c98914e5a2907e5044a943bea134a/tests/test_serving.py) cover both branches.

The [record at b94c92f](https://github.com/1235357/nvidia-financial-rag/blob/b94c92f0fa4c98914e5a2907e5044a943bea134a/docs/acceptance/enterprise-startup-release-20261013.json#L1-L19) identifies `9687491` as the code revision tested by [run 38428973799](https://github.com/1235357/nvidia-financial-rag/actions/runs/38428973799). Those checks used synthetic inputs. They leave open the accuracy of a financial answer.

<div class="gz-callout is-verify">
<p class="gz-callout-title">The page that passed the fingerprint check</p>
<p>In the last restart, the loader can reproduce every saved fingerprint. The manifest says there are two pages. The passage still says page 3. The page check catches that contradiction.</p>
</div>

<details class="chapter-note">
<summary>Two tests behind the page check</summary>
<p>The <a href="https://github.com/1235357/nvidia-financial-rag/blob/b94c92f0fa4c98914e5a2907e5044a943bea134a/tests/test_corpus_recipe.py#L87-L95">first test</a> loads a consistent corpus. The <a href="https://github.com/1235357/nvidia-financial-rag/blob/b94c92f0fa4c98914e5a2907e5044a943bea134a/tests/test_corpus_recipe.py#L98-L104">next test</a> supplies invalid page numbers, refreshes the saved records and checks that the loader still refuses them.</p>
</details>
