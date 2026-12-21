# Zhentong (Tony) Ye — Portfolio & 6-Part Engineering Learning Notes GitBook

Personal GitHub Pages portfolio for Zhentong (Tony) Ye (Northwestern University MSCS), combining selected AI systems, first-author multimodal research, live browser labs, and an embedded **6-Part Engineering Learning Notes GitBook (Default Edition)** built on the single Qingzhi ("晴纸") Sunlit Paper light theme.

- **Portfolio:** [1235357.github.io](https://1235357.github.io/)
- **Embedded 6-Part GitBook:** [Engineering Learning Notes](https://1235357.github.io/blog.html)
- **Interactive Project Map:** [System Atlas](https://1235357.github.io/atlas.html)
- **Live Browser Labs:** [Systems Lab](https://1235357.github.io/browser-rag/systems-lab.html) · [8-Cell RAG Notebook](https://1235357.github.io/browser-rag/notebook.html) · [WebGPU PDF Inspector](https://1235357.github.io/browser-rag/inspector.html)

## Embedded 6-Part Engineering Learning Notes GitBook

Every technical note, research walkthrough, and project brief lives inside one of six structured Learning Parts (51 total notes). Reading pages embed our Sunlit Paper web port of [`obsidian-xuexiguan-reader v1.0.0`](https://github.com/1235357/obsidian-xuexiguan-reader) (`gitbook-reader.json`, 5-type `#d`–`#c` material spotlight, 3-Lens Companion Guide, book-wide concept search, local `Resume reading` progress, and focus-isolated two-step condition-shift practice with zero auto-grading scores).

| Part | Topic | Notes & Labs | Embedded Projects |
| --- | --- | --- | --- |
| **Part I** | Document RAG & Evidence Grounding | 10 notes + 2 labs | [NVIDIA Financial RAG](https://1235357.github.io/projects/financial-rag.html), [Browser RAG Inspector](https://1235357.github.io/projects/browser-rag-evidence-inspector.html) |
| **Part II** | Scoped Context, RBAC & Multi-Agent Harnesses | 10 notes + 5-stage lab | [WeFlow-Harness](https://1235357.github.io/projects/weflow-harness.html) |
| **Part III** | OS Tunnels, MCP Security & Desktop/Browser Bridges | 7 notes | [Agent Continue v5.9.1](https://1235357.github.io/projects/agent-continue.html), [Universal Email MCP](https://github.com/Spartina-Technology/universal-email-mcp) |
| **Part IV** | Local LLM Serving, VRAM Math & Request Queues | 6 notes + Systems Lab | [Heterogeneous Strata Serving](https://1235357.github.io/projects/heterogeneous-systems.html), [Qwen2.5-3B Tool-Call Controller](https://1235357.github.io/projects/qwen-tool-call-controller.html) |
| **Part V** | Precondition Gates, Multi-Agent Critique & Blind Evaluation | 9 notes | [Forge × Zebra](https://1235357.github.io/projects/zebra-techdocs.html), [CS 496 Agent](https://1235357.github.io/projects/cs496-support-evidence-gate.html), [DebateEngine](https://1235357.github.io/projects/debate-engine.html), [ReviewReceipt](https://1235357.github.io/projects/debate-engine.html#reviewreceipt-blind) |
| **Part VI** | Multimodal Grounding, Walk-Forward Backtests & Scientific Craft | 9 notes | [OSEF arXiv v3](https://1235357.github.io/projects/osef-video-evidence.html), [LLaVA-GI](https://1235357.github.io/projects/llava-gi.html), [NewsPulse CS 310](https://1235357.github.io/projects/newspulse-cs310.html), [Academic Writing Skill](https://github.com/1235357/research-english-academic-paper-writing-guide) |

## Interactive Browser Labs

- **Systems Lab (`browser-rag/systems-lab.html`)**: Instant zero-download cells for SQL RBAC filtering, MoE/KV VRAM sizing, SHA-256 draft locks, and OSEF interval pooling.
- **8-Cell Jupyter RAG Notebook (`browser-rag/notebook.html`)**: 64-document, 48-query glass-box RAG pipeline (UTF-16 chunking, 64-d vs 384-d vectors, Dense/BM25/Hybrid RRF, SQL tables, claim checks).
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
```

## Structure & Licensing

- `portfolio.json`, `portfolio.py`, `project_pages.py`, `resume_case_studies.py`: Homepage, 7 canonical project briefs, and 8 résumé case studies.
- `project_paths.py`, `rag_reading.py`, `atlas.py`, `build.py`: 6-Part Embedded Learning Notes GitBook (`GITBOOK_PARTS`), sidebar tree, System Atlas, and static site compiler.
- `articles/`, `project_blogs/`, `agent-continue-blog.md`, `figures/`: 51 authored notes and editable Draw.io/SVG/PNG figures.
- Maintainer workflow: see [docs/PORTFOLIO-HANDOFF.md](docs/PORTFOLIO-HANDOFF.md) and [docs/public-release-guide.md](docs/public-release-guide.md).
- **License:** Original site code, notes, and authored figures are [MIT licensed](LICENSE). Third-party runtimes, fonts, Archify viewers, and model weights retain their respective notices under `assets/`, `figures/`, and `browser-rag/notices/`.
