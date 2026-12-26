# Zhentong (Tony) Ye · Selected work

[Open the portfolio](https://1235357.github.io/) · [Explore the map](https://1235357.github.io/#universe) · [Read the engineering notes](https://1235357.github.io/agent-delivery-handbook/notes/)

A command stops. A search returns the wrong date. A number looks plausible, but comes from last year’s report. The six projects on my homepage let you change one condition and see how the answer changes.

| Project | What to look for |
| --- | --- |
| [Agent Continue](https://1235357.github.io/projects/agent-continue.html) | A bridge can answer while a command is paused. Compare the sample report with the [scheduler and bridge guide](https://spartina-technology.github.io/agent-continue/). |
| [WeFlow-Harness](https://1235357.github.io/projects/weflow-harness.html) | [Switch chats](https://1235357.github.io/weflow-harness/lab/index.html?stage=chats#stage-switcher) to see which notes the assistant can read. Then follow a public notice that a [Python search missed](https://1235357.github.io/projects/weflow-harness.html#sec-verified). |
| [Spartina Studio](https://1235357.github.io/projects/spartina-studio.html) | Rotate a phone case in the [customizer](https://studio.spartina.tech/customize). Our preview work covered lighting, controls and the raised camera rim in PRs #97–99. |
| [Financial RAG](https://1235357.github.io/projects/financial-rag.html) | Trace a figure back to its year and denominator in the [PDF inspector](https://1235357.github.io/browser-rag/inspector.html). |
| [OSEF](https://1235357.github.io/projects/osef-video-evidence.html) | Compare two ways of scoring the same video clip against the [preprint](https://arxiv.org/abs/2607.29401v3). |
| [Forge × Zebra](https://1235357.github.io/projects/zebra-techdocs.html) | Our team reviewed 54 cases. The [archive](https://1235357.github.io/zebra-public-site-archive/) also lists three historical references and a separate set of nine documentation findings. See the [writer extension](https://1235357.github.io/zebra-public-site-archive/extension.html) for the checks that followed. |

## How the two sites fit together

The project pages use examples you can try locally. The [handbook](https://github.com/1235357/agent-delivery-handbook) owns the 51 chapters, previews and backlinks. The [map](https://1235357.github.io/#universe) connects those chapters to projects, browser labs and education. Older résumé links still open their original case pages.

## Interactive Browser Labs

- **Systems Lab (`browser-rag/systems-lab.html`)**: Instant zero-download cells for SQL RBAC filtering, MoE/KV VRAM sizing, SHA-256 draft locks, and OSEF interval pooling.
- **8-Cell Jupyter RAG Notebook (`browser-rag/notebook.html`)**: 64-document, 48-query interactive RAG pipeline (UTF-16 chunking, 64-d vs 384-d vectors, Dense/BM25/Hybrid RRF, SQL tables, claim checks).
- **Local PDF / WebGPU Inspector (`browser-rag/inspector.html`)**: Client-side PDF.js 6.4.299 parsing, BM25 lexical recall, and optional WebGPU MiniLM / Qwen2.5-0.5B inference with pinned SHA-256 assets—zero document upload.

## Checking for upstream changes

Run `python scripts/check-project-sources.py` with GitHub CLI before a release. It compares eight public repositories with the commits used for these case studies and links to each new diff. Exit code 1 means a project changed. Exit code 2 means a source could not be checked. Review the actual behavior, the demo, the captions and the editable diagrams before changing a reference. A team's new feature may be outside the work described here.

## Local Build & Verification

Requires Python 3.13+ and Node.js 24+:

```powershell
python -m pip install -r requirements.txt
npm ci --prefix browser-rag
python build.py
python -m http.server 8765 --directory dist --bind 127.0.0.1
```

To build the full public release profile with pinned WebGPU model assets:

```powershell
python scripts/materialize-browser-assets.py
python build.py --public
python scripts/release-manifest.py
```

Run contract and unit tests:

```powershell
python -B -X utf8 -m unittest discover -p "test_*.py" -q
npm test --prefix browser-rag
python build.py
```

Run the final build after the test suite. Compatibility tests exercise the original compiler and can replace `dist/` with its intermediate output. For a release, run the public build and manifest commands last.

## Structure & Licensing

Edit the homepage in `visual_resume.py` and case studies in `case_copy.py`. The public build composes them in `publish_resume.py`. The original article compiler preserves old links and lab dependencies. Publish chapter changes from the handbook, run `python refresh_sky.py PATH_TO_HANDBOOK` here, then review both generated indexes under `showcase/`.

Keep editable Excalidraw scenes beside their SVG exports. Check the [editorial handoff](docs/PORTFOLIO-HANDOFF.md) and [release guide](docs/public-release-guide.md) before publishing. The map uses MIT-licensed Rough.js. The display font is [Newsreader](https://github.com/productiontype/Newsreader) under the [SIL Open Font License](showcase/Newsreader-OFL.txt). Body text uses Atkinson Hyperlegible Next.

- **License:** Original site code, notes, and authored figures are [MIT licensed](LICENSE). Third-party runtimes, fonts, Archify viewers, and model weights retain their respective notices under `assets/`, `figures/`, and `browser-rag/notices/`.
