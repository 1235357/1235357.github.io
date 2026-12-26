"""Make historical diagrams reachable after moving the articles to the handbook."""
from html import escape
import json
from xml.etree import ElementTree as ET

from editable_diagrams import interactive_scene
from visual_resume import BRUSH_UNDERLINE_SVG, PAPER_BOOT_SCRIPT


CASE_DRAWINGS = {
    'financial-rag': 'two-lifecycles',
    'browser-rag-evidence-inspector': 'reader-owned-rag',
    'llava-gi': 'llava-gi',
    'osef-video-evidence': 'osef-inference',
}

# A drawing may outlive the release it describes. Explain which question it
# answers without treating an older design or an example as a current result.
_CAPTIONS = {
    'two-lifecycles': ('Preparing a report and answering a question',
        'This Python service prepares the index once. The browser sends a new search for each question.'),
    'corpus-startup': ('Before the service accepts a request',
        'Follow the checks that connect a saved index to the documents it describes.'),
    'evidence-calculation': ('From a report to a calculation',
        'Solid arrows follow the document path. Dashed arrows mark proposed review and calculation steps.'),
    'structured-income-selection': ('Selecting a quarter',
        'Trace the reporting period, row and unit back to a source cell.'),
    'table-cell-selection': ('When two columns share a date',
        'Follow four candidate cells. A three-month total and a six-month total can end on the same date.'),
    'browser-native': ('An early browser design',
        'The October 7 design was a proposal. See the October 11 snapshot for the later division of work.'),
    'reader-owned-rag': ('Who owns the document in the browser?',
        'The October 11 snapshot follows a local document from selection to retrieval and a possible draft.'),
    'browser-operation': ('Which reply can update the page?',
        'The controller compares the reply with the active request. A late reply can arrive after cancellation.'),
    'owned-generation': ('Stopping a draft',
        'Follow the worker through cancellation and the checks a draft must pass before display.'),
    'llava-gi': ('LLaVA-GI image questions',
        'The team pipeline pairs each answer with its question. The diagram describes the public training configuration.'),
    'osef-inference': ('OSEF’s earlier video and plan score',
        'The planner sees all candidate clips. The earlier FULL-SR score checked the video and the ordered steps. The joint score in OSEF v3 also checks how much the selected segment overlaps the reference.'),
}


def _pairs(directory, prefix):
    for source in sorted(directory.glob('*.excalidraw')):
        svg = source.with_suffix('.svg')
        if not svg.is_file() or '-panel-' in source.stem:
            continue
        labels = (''.join(n.itertext()).strip() for n in ET.parse(svg).findall('.//{*}text'))
        title = next((line for line in labels if len(line) > 16), None)
        name = source.stem.replace('-', ' ')
        if prefix:
            title = 'Project map' if source.stem == 'orbit' else name.capitalize()
        yield (f'<li><a href="{prefix}{svg.name}">{escape(title or name)}</a> · '
               f'<a download href="{prefix}{source.name}">Excalidraw</a></li>')


def publish_drawings(root, stage, guard_path, masthead):
    directory = stage / 'figures'

    def file(name):
        return guard_path(directory / name, root)

    sections = []
    for name, (heading, caption) in _CAPTIONS.items():
        links = []
        original = file(name + '.archify.html')
        if original.is_file():
            spec = json.loads(file(name + '.archify.json').read_text(encoding='utf8'))
            data = interactive_scene(original.read_text(encoding='utf8'), name, spec)
            file(name + '.archify.excalidraw').write_bytes(data)
            links.append(f'<a href="{name}.archify.html">Interactive diagram</a> · '
                         f'<a download href="{name}.archify.excalidraw">Excalidraw</a> · '
                         f'<a download href="{name}.archify.json">Archify JSON</a>')
        manifest = file(name + '-exports.json')
        if manifest.is_file():
            rows = json.loads(manifest.read_text(encoding='utf8'))
            for i, row in enumerate(rows, 1):
                links.append(f'<a href="{row["file"]}">Panel {i} SVG</a> · '
                             f'<a download href="{row["editable_file"]}">Excalidraw</a>')
            links.append(f'<a href="{manifest.name}">Versions and checksums</a>')
        if not links:
            raise ValueError(f'Missing drawing for {name}')
        sections.append(f'<section id="{name}"><h2>{escape(heading)}</h2>'
                        f'<p>{escape(caption)}</p><ul><li>' + '</li><li>'.join(links)
                        + '</li></ul></section>')
    for folder, prefix, title in ((stage, '../', 'Project sketches and map'),
                                  (directory, '', 'Earlier technical figures')):
        items = list(_pairs(folder, prefix))
        sections.append(f'<details><summary>{title} ({len(items)})</summary>'
                        '<p>These drawings retain their original release labels. '
                        'See the project pages for the current scope.</p><ul>'
                        + ''.join(items) + '</ul></details>')
    page = f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="light">
<meta name="theme-color" content="#fbfaf8">
<title>Archived diagrams · Zhentong Ye</title>
{PAPER_BOOT_SCRIPT}
<link rel="stylesheet" href="../paper.css">
<script defer src="../paper-variant.js"></script>
<style>
*{{box-sizing:border-box}}
body{{margin:0;background:var(--sheet);color:var(--ink);font:400 1rem/1.6 var(--font-reading)}}
main{{max-width:52rem;margin:clamp(1.6rem,4vw,2.8rem) auto 4rem;padding:0 clamp(1rem,3vw,2rem);overflow-wrap:anywhere}}
h1,h2,summary{{font:540 1.5rem/1.18 var(--book);letter-spacing:-.028em;margin:0;color:var(--ink)}}
h1{{font-size:clamp(2.1rem,5.2vw,3rem);letter-spacing:-.04em;margin-bottom:.85rem}}
main>p,section>p,details>p{{font:400 1.05rem/1.68 var(--serif-prose);color:var(--body);margin:.55rem 0 .85rem;max-width:66ch}}
section,details{{border-top:1px solid var(--line);padding:1.45rem 0}}
section:target{{border-color:var(--blue)}}
summary{{cursor:pointer}}ul{{padding-left:1.25rem;margin:.5rem 0 0}}li{{margin-block:.5rem;color:var(--body)}}
main a{{color:var(--blue);text-underline-offset:.2em;text-decoration-color:color-mix(in srgb,currentColor 45%,transparent)}}
main a:hover{{text-decoration-color:currentColor}}
</style></head><body>{masthead('../')}<main>
<h1>Archived <em class="brush-accent">diagrams{BRUSH_UNDERLINE_SVG}</em></h1>
<p>Each drawing describes the version shown. Open the interactive view for the full route
or choose a panel for one step. Download the Excalidraw file to edit the labels, boxes and arrows.</p>
<p><a href="#two-lifecycles">Financial reports</a> · <a href="#reader-owned-rag">Browser lab</a> ·
<a href="#llava-gi">LLaVA-GI</a> · <a href="#osef-inference">OSEF</a></p>
{''.join(sections)}</main></body></html>'''
    file('sources.html').write_text(page, encoding='utf8')
