# Zhentong (Tony) Ye · AI agents

[Open the portfolio](https://1235357.github.io/) · [Explore the map](https://1235357.github.io/#universe) · [Read the engineering notes](https://1235357.github.io/agent-delivery-handbook/notes/)

I build AI agents. In one test, every tool ran and the answer was still wrong. The agent charged a per-item cost only once. [Change the order from one copy to three](https://1235357.github.io/projects/qwen-tool-call-controller.html#printing-cost) to see why a one-copy check missed it.

[![In the teaching example, three books bring in $36. Deducting $5 once leaves $31. Deducting $5 for each book leaves $21.](figures/qwen-controller-handle-vs-order-bug.svg)](https://1235357.github.io/projects/qwen-tool-call-controller.html#printing-cost)

From the repository root with Python 3.13 and the [build dependencies](requirements.txt) installed, run the page test.

~~~sh
python -B -m unittest test_visual_resume.Delivery.test_printing_example_is_distinct_from_the_graded_runs
~~~

Expect one passing test. It checks all three order sizes in the rendered page. [Read the trace](https://1235357.github.io/agent-delivery-handbook/notes/qwen-serving-cutover.html#cost-breakdown) for the difference between the illustration and the model evaluation.

## Six decisions to try

| Project | Try it |
| --- | --- |
| [Agent Continue](https://1235357.github.io/projects/agent-continue.html) | A browser says it is connected. Follow one command through the [scheduler and bridge](https://spartina-technology.github.io/agent-continue/) to see why it still waits. |
| [WeFlow-Harness](https://1235357.github.io/projects/weflow-harness.html) | [Switch chats](https://1235357.github.io/weflow-harness/lab/index.html?stage=chats#stage-switcher). Watch what happens when private hits fill the list before the program checks access. |
| [Qwen Tool Controller](https://1235357.github.io/projects/qwen-tool-call-controller.html#sec-compare) | The Python controller and tools passed seven original cases, including a required refusal. Three of ten new cases failed despite successful tool calls. |
| [Financial RAG](https://1235357.github.io/projects/financial-rag.html) | Follow a figure from a [financial table](https://1235357.github.io/browser-rag/notebook.html#cell-structured) to the year and the three rows that determine its share. |
| [DebateEngine](https://1235357.github.io/projects/debate-engine.html) | [Let two reviewers reply](https://1235357.github.io/debate-engine/?reply=neither#replay) but leave both critiques unreadable. What reaches the judge? |
| [Forge × Zebra](https://1235357.github.io/projects/zebra-techdocs.html) | The team reviewed 54 forum cases. Follow a separate [documentation review](https://1235357.github.io/zebra-public-site-archive/) from a scanner instruction to a proposed edit. |

## Follow a decision

The [map](https://1235357.github.io/#universe) connects the featured projects to other work on agent systems. The [handbook](https://github.com/1235357/agent-delivery-handbook) has 51 chapters, including earlier work that is now off the map. Older résumé links still open their original cases.

The [browser notebook](https://1235357.github.io/browser-rag/notebook.html#value-check) lets you change one value in a permission table. The search still finds the right table. A second check catches the wrong answer. The notebook uses sample documents and a small deterministic encoder. The [PDF inspector](https://1235357.github.io/browser-rag/inspector.html) has a separate search path for your own documents. The [systems lab](https://1235357.github.io/browser-rag/systems-lab.html) traces access rules and approval decisions. [Add one memory slot](https://1235357.github.io/browser-rag/systems-lab.html#sl-cell-strata) to see why the speed estimate disappears at 241.

## Checking for upstream changes

Run `python scripts/check-project-sources.py` with GitHub CLI before a release. It compares the public repositories listed in the script with the commits reviewed for these case studies and links to each new diff. Exit code 1 means a project changed. Exit code 2 means a source could not be checked. Review the actual behavior, the demo, the captions and the editable diagrams before changing a reference. A team's new feature may be outside the work described here.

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
