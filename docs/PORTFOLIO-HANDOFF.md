# Portfolio & 6-Part GitBook Development Handoff

Every portfolio project lives inside one of the six Parts of the **Embedded Engineering Learning Notes GitBook** (`blog.html`) so visitors can jump seamlessly between project briefs, engineering notes, and live browser labs.

| Selected work | GitBook Part | Reader check |
| --- | --- | --- |
| Agent Continue v5.9.1 | Part III · Tunnels & MCP Bridges | Isolate the exact failing layer (L1–L6) via `/ext/self-test`. |
| NVIDIA Financial RAG | Part I · Document RAG | Trace citations back to exact PDF pages and UTF-16 spans. |
| WeFlow-Harness | Part II · Context & Harnesses | Verify pre-fusion SQL role filters and two-way scope ledgers. |
| OSEF (arXiv v3) | Part VI · Multimodal & Craft | Check compatible-mass pooling and endpoint scoring on original figures. |

## Update the site

1. **Homepage & briefs**: Edit [portfolio.json](../portfolio.json), [project_pages.py](../project_pages.py), or [resume_case_studies.py](../resume_case_studies.py). Keep copy concise (`Problem → Mechanism → Verified Outcome`) with one honest Scope & attribution line per brief.
2. **6-Part Learning Notes GitBook**: Register new notes in [project_paths.py](../project_paths.py) (`GITBOOK_PARTS` and `PROJECT_PATHS`) so the embedded GitBook hub (`blog.html`), sidebar tree ([rag_reading.py](../rag_reading.py)), and Project Map ([atlas.py](../atlas.py)) stay synchronized automatically.
3. **URL & privacy invariants**: Preserve all résumé deep-link URLs and anchors (`projects/*.html`, `#cs496-precondition-gate`, `#reviewreceipt-blind`). Keep sibling teaching repos separate and exclude internal IPs, hostnames, credentials, and private client data.
4. **Theme invariant**: Preserve Qingzhi ("晴纸") Sunlit Paper (`#fafaf8` / `#ffffff` / `#002fa7`) in [style.css](../style.css) and verify layouts at 390px and 1280px.

## Build & verify

```powershell
python build.py
python -B -X utf8 -m unittest test_layout test_methodology test_agent_continue_showcase test_project_pages test_rag_reading test_build -q
npm test --prefix browser-rag
python -m http.server 8765 --bind 127.0.0.1 --directory dist
```

Local builds can omit public model weights; GitHub Actions ([pages.yml](../.github/workflows/pages.yml)) runs `materialize-browser-assets.py`, `build.py --public`, and `scripts/release-manifest.py` before deployment.
