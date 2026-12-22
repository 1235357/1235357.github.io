# Zhentong (Tony) Ye — Selected work

The [portfolio](https://1235357.github.io/) opens on four interactive work samples. Each planet leads to a project. The asteroids link to chapters in my [engineering notes](https://1235357.github.io/agent-delivery-handbook/notes/).

Edit the four examples in `visual_resume.py` and the 15 résumé destinations in `case_copy.py`. Keep each editable Excalidraw drawing and its SVG export together under `showcase/`. The map uses the bundled MIT-licensed Rough.js for repeatable strokes. Change its speed via `clockRate` in `showcase/sky.js`. Regenerate chapter connections with `python refresh_sky.py PATH_TO_HANDBOOK`. Test the final output with `python -B -m unittest test_visual_resume`. [Editorial decisions](docs/visual-resume/edition-2/README.md) cover attribution and link behavior.

The landing page and project sheets share `showcase/paper.css`. The display face is [Newsreader](https://github.com/productiontype/Newsreader), supplied by `@fontsource-variable/newsreader` 5.3.1 in normal and italic Latin subsets, with its [SIL Open Font License](showcase/Newsreader-OFL.txt). Body text uses the bundled Atkinson Hyperlegible Next. The four home examples use illustrative inputs. The Agent Continue retry changes the example locally and leaves Linux untested.

Start with the [editorial handoff](docs/PORTFOLIO-HANDOFF.md) before changing the site.

- **Portfolio:** [1235357.github.io](https://1235357.github.io/)
- **Engineering Notes:** [Engineering notes](https://1235357.github.io/agent-delivery-handbook/notes/)
- **Interactive Project Map:** [Selected work](https://1235357.github.io/#projects)
- **Live Browser Labs:** [Systems Lab](https://1235357.github.io/browser-rag/systems-lab.html) · [8-Cell RAG Notebook](https://1235357.github.io/browser-rag/notebook.html) · [WebGPU PDF Inspector](https://1235357.github.io/browser-rag/inspector.html)

## Engineering Notes

The book opens with a personal observation. Linked phrases reveal a short preview and the right rail shows the outline, backlinks and outgoing links. Chapters are now maintained in [the independent reading repository](https://github.com/1235357/agent-delivery-handbook/tree/main/notes).

| Part | Topic | Notes & Labs | Embedded Projects |
| --- | --- | --- | --- |
| **Part I** | Document RAG & Evidence Grounding | 10 notes + 2 labs | [NVIDIA Financial RAG](https://1235357.github.io/projects/financial-rag.html), [Browser RAG Inspector](https://1235357.github.io/projects/browser-rag-evidence-inspector.html) |
| **Part II** | Scoped Context, RBAC & Multi-Agent Harnesses | 10 notes + 5-stage lab | [WeFlow-Harness](https://1235357.github.io/projects/weflow-harness.html) |
| **Part III** | OS Tunnels, MCP Security & Desktop/Browser Bridges | 7 notes | [Agent Continue](https://1235357.github.io/projects/agent-continue.html), [Universal Email MCP](https://github.com/Spartina-Technology/universal-email-mcp) |
| **Part IV** | Local LLM Serving, VRAM Math & Request Queues | 6 notes + Systems Lab | [Heterogeneous Strata Serving](https://1235357.github.io/projects/heterogeneous-systems.html), [Qwen2.5-3B Tool-Call Controller](https://1235357.github.io/projects/qwen-tool-call-controller.html) |
| **Part V** | Precondition Gates, Multi-Agent Critique & Blind Evaluation | 9 notes | [Forge × Zebra](https://1235357.github.io/projects/zebra-techdocs.html), [CS 496 Agent](https://1235357.github.io/projects/cs496-support-evidence-gate.html), [DebateEngine](https://1235357.github.io/projects/debate-engine.html), [ReviewReceipt](https://1235357.github.io/projects/debate-engine.html#reviewreceipt-blind) |
| **Part VI** | Multimodal Grounding, Walk-Forward Backtests & Scientific Craft | 9 notes | [OSEF arXiv v3](https://1235357.github.io/projects/osef-video-evidence.html), [LLaVA-GI](https://1235357.github.io/projects/llava-gi.html), [NewsPulse CS 310](https://1235357.github.io/projects/newspulse-cs310.html), [Academic Writing Skill](https://github.com/1235357/research-english-academic-paper-writing-guide) |

## Interactive Browser Labs

- **Systems Lab (`browser-rag/systems-lab.html`)**: Instant zero-download cells for SQL RBAC filtering, MoE/KV VRAM sizing, SHA-256 draft locks, and OSEF interval pooling.
- **8-Cell Jupyter RAG Notebook (`browser-rag/notebook.html`)**: 64-document, 48-query interactive RAG pipeline (UTF-16 chunking, 64-d vs 384-d vectors, Dense/BM25/Hybrid RRF, SQL tables, claim checks).
- **Local PDF / WebGPU Inspector (`browser-rag/inspector.html`)**: Client-side PDF.js 6.4.299 parsing, BM25 lexical recall, and optional WebGPU MiniLM / Qwen2.5-0.5B inference with pinned SHA-256 assets—zero document upload.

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

- `visual_resume.py`, `publish_resume.py`, `showcase/` own the delivered portfolio. The older article compiler below supplies compatibility routes and lab dependencies. The live chapter source is in the handbook.

- `portfolio.json`, `portfolio.py`, `project_pages.py`, `resume_case_studies.py`: Homepage, 7 canonical project briefs, and 8 résumé case studies.
- `project_paths.py`, `rag_reading.py`, `atlas.py`, `build.py`: Topic index (`GITBOOK_PARTS`), sidebar tree, interactive project map, and static site compiler.
- `articles/`, `project_blogs/`, `agent-continue-blog.md`, `figures/`: 51 authored notes and editable Draw.io/SVG/PNG figures.
- Maintainer workflow: see [docs/PORTFOLIO-HANDOFF.md](docs/PORTFOLIO-HANDOFF.md) and [docs/public-release-guide.md](docs/public-release-guide.md).
- **License:** Original site code, notes, and authored figures are [MIT licensed](LICENSE). Third-party runtimes, fonts, Archify viewers, and model weights retain their respective notices under `assets/`, `figures/`, and `browser-rag/notices/`.
