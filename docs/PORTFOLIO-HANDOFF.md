# Portfolio development handoff

A hiring manager should be able to choose a concrete problem and reach the evidence in one click from its card.

| Selected work | Reader question | Review check |
| --- | --- | --- |
| Agent Continue | Why did the browser task stop? | Identify the last confirmed step before describing recovery. |
| Financial RAG | Where did this number come from? | Trace the citation to the PDF. Scope results to the example. |
| Grass | Which records may the assistant use? | Explain how conversation permissions restrict retrieval. |
| OSEF | Which interval supports the prediction? | Keep original figures and the preprint version together. |

## Update the site

1. Edit [portfolio.json](../portfolio.json) for the introduction and selected work. Follow [portfolio.py](../portfolio.py) and [build.py](../build.py) to generated HTML. Check the order in [test_build.py](../test_build.py).
2. Start an engineering note with a reproducible symptom, show input and observed output, explain the fix and its limits. Check [project paths](../project_paths.py) and [the map](../atlas.py) together. Keep course exercises, reading lists and handbook navigation in their own repositories.
3. Preserve résumé and Featured URLs including fragments. Review [case studies](../resume_case_studies.py) before renaming pages. Credit team and individual contributions separately. Exclude customer records, internal hosts, credentials and private logs.
4. Keep Qingzhi as the single theme in [style.css](../style.css). Check keyboard focus, wrapping, card order and navigation at 390 and 1280 CSS pixels.

## Verify and release

Run from the repository root with dependencies installed.

~~~sh
npm test --prefix browser-rag
python -m unittest discover -p "test_*.py" -q
python build.py
python -m http.server 8000 --bind 127.0.0.1 --directory dist
~~~

Local review can omit public model assets. Follow [the Pages workflow](../.github/workflows/pages.yml) for asset preparation, public build and release manifest. Match the deployed commit to the intended main revision. Check the [homepage](https://1235357.github.io/), a case study, [notes](https://1235357.github.io/blog.html) and [map](https://1235357.github.io/atlas.html). For a regression, use git revert on the responsible commit and verify the replacement deployment. Preserve concurrent changes.
