"""Local static build. No network, publication or credential access."""
from pathlib import Path
from html import escape
from html.parser import HTMLParser
from urllib.parse import urlsplit, unquote
from datetime import datetime, timezone
import stat
import shutil
import tempfile
import uuid
import re
import markdown
import json
import hashlib
import browser_release_assets as release
from portfolio import render_home
from agent_continue_pages import render_agent_continue_showcase, render_agent_continue_home, render_agent_continue_privacy
from project_pages import BRAND_MARK_HTML, write_project_pages
from readable_architecture import render_reading_map, render_calculation_reading
from visual_architecture import render_owned_graph
from visual_flows import render_flow, calculation_spec
from visual_exports import write_exports
from visual_lifecycle import render_lifecycle
from visual_sequences import render_sequence
from rag_reading import CHAPTERS, PROJECT_BLOG_LINKS, chapter_aids, guide_teaser, project_blog_aids, render_docs_tree, render_guide
from atlas import render_atlas_page, render_atlas_stage

ROOT = Path(__file__).resolve().parent
FILE_BLOCK_BYTES = 1024 * 1024
PUBLIC_SITE_MAX_BYTES = 1_000_000_000


def render_page(title, content, *, section='SERIES', outline='', public_release=False, has_portfolio=False,
                stylesheet_href='style.css', path_prefix='', has_rag_guide=False, page_class='',
                demo_script_href='', has_agent_continue=False,
                back_href=None, back_label='Series index →',
                active_nav='', breadcrumb_items=None, docs_tree_html='', canonical_href=''):
    desktop_outline_block = (
        f'<aside class="reading-toc" aria-label="On this page"><p class="docs-outline-heading">On this page</p>'
        f'<nav aria-label="Article sections">{outline}</nav></aside>'
        if outline else ''
    )
    if outline or docs_tree_html:
        mobile_summary = 'On this page' if outline else 'Reading paths'
        mobile_nav = f'<nav aria-label="Article sections (mobile)">{outline}</nav>' if outline else ''
        mobile_series = (
            f'<details class="mobile-series-drawer"><summary>Browse all reading paths</summary>{docs_tree_html}</details>'
            if (outline and docs_tree_html) else docs_tree_html
        )
        mobile_outline = f'<details class="mobile-outline"><summary>{mobile_summary}</summary>{mobile_nav}{mobile_series}</details>'
        if outline and '</h1>' in content:
            content = content.replace('</h1>', '</h1>' + mobile_outline, 1)
        else:
            content = mobile_outline + content
    # Wide authored figures (archify and Kunling 2-panel diagrams) are main-grid stages, not 780px text-column children.
    # Keep the prose before/after each stage in normal article columns.
    parts = re.split(r'(<figure\b[^>]*\bclass="(?:[^"]*\b)?(?:architecture-figure|kunling-figure)(?:\b[^"]*)?"[^>]*>.*?</figure>)',
                     content, flags=re.DOTALL)
    figure_pattern = re.compile(r'^<figure\b[^>]*\bclass="(?:[^"]*\b)?(?:architecture-figure|kunling-figure)(?:\b[^"]*)?"')
    article_layout = ''.join(
        part if figure_pattern.match(part)
        else f'<article>{part}</article>' for part in parts if part.strip()
    )
    breadcrumb_html = ''
    if breadcrumb_items:
        crumbs = []
        for label, href in breadcrumb_items:
            if href is not None:
                crumbs.append(f'<a href="{escape(href, quote=True)}">{escape(label)}</a>')
            else:
                crumbs.append(f'<span aria-current="page">{escape(label)}</span>')
        sep = '<span class="breadcrumb-sep" aria-hidden="true">/</span>'
        breadcrumb_html = f'<nav class="reading-breadcrumb" aria-label="Breadcrumb">{sep.join(crumbs)}</nav>'
    publication_label = 'Documentation · browser lab' if public_release else 'Local draft · not published'
    series_url = path_prefix + ('blog.html' if has_portfolio else 'index.html')
    resolved_back = back_href if back_href is not None else series_url
    series_link = f'<a href="{escape(resolved_back, quote=True)}">{escape(back_label)}</a>' if (section != 'SERIES' or back_href is not None) else ''
    def nav_current(key):
        if key == 'blog' and active_nav in ('blog', 'journal'):
            return ' aria-current="page"'
        if key == 'rag-lab' and active_nav in ('rag-lab', 'rag-guide'):
            return ' aria-current="page"'
        return ' aria-current="page"' if active_nav == key else ''
    notebook_nav_href = f'{path_prefix}browser-rag/notebook.html' if has_rag_guide else f'{path_prefix}index.html#demo'
    reading_navigation = (
        f'<nav aria-label="Main navigation"><a href="{path_prefix}index.html#projects"{nav_current("work")}>Projects</a>'
        + f'<a href="{path_prefix}atlas.html"{nav_current("atlas")}>Mind-Map Atlas</a>'
        + f'<a href="{notebook_nav_href}"{nav_current("rag-lab")}>Notebook RAG Lab</a>'
        + f'<a href="{series_url}"{nav_current("blog")}>Engineering Blogs</a>'
        + (f'<a href="{path_prefix}agent-continue.html"{nav_current("agent-continue")}>Agent Continue</a>' if has_agent_continue else '')
        + '</nav>'
        if has_portfolio else
        f'<nav aria-label="Main navigation"><a href="{path_prefix}index.html">Engineering Blogs</a></nav>'
    )
    footer_html = (
        '© 2026 Zhentong Ye · '
        '<a href="https://github.com/1235357/1235357.github.io">Source</a> · '
        f'<a href="{path_prefix}SITE-LICENSE.txt">Site license</a> · '
        'Native drafts and source-cell candidates remain unadjudicated.'
        if public_release else
        'Implementation evidence ≠ financial accuracy ≠ personal mastery.'
    )
    resolved_script = ''
    if demo_script_href:
        resolved_script = demo_script_href if (not path_prefix or demo_script_href.startswith(path_prefix)) else path_prefix + demo_script_href
    script_tag = f'<script type="module" src="{escape(resolved_script, quote=True)}"></script>' if resolved_script else ''
    canonical_tag = f'<link rel="canonical" href="{escape(canonical_href, quote=True)}">' if canonical_href else ''
    return f'''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="light">
<meta name="theme-color" content="#fafaf8">
{canonical_tag}<title>{escape(title)} — Zhentong Ye</title><link rel="stylesheet" href="{escape(stylesheet_href, quote=True)}">
<body class="reading-page {escape(page_class, quote=True)}" data-reading-section="{escape(section, quote=True)}"><a class="skip-link" href="#main-content">Skip to content</a>
<header class="site-header"><a class="wordmark" href="{path_prefix}index.html">{BRAND_MARK_HTML}<span class="wordmark-text">ZHENTONG YE <span>/ ENGINEERING NOTES</span></span></a>
{reading_navigation}</header>
<main id="main-content" tabindex="-1"><aside class="reading-sidebar"><div class="docs-aside-head"><p>Reading paths</p>
{series_link if not docs_tree_html or section == 'AGENT CONTINUE' else ''}</div>{docs_tree_html}</aside>{breadcrumb_html}{article_layout}{desktop_outline_block}</main>
<footer>{publication_label} · {footer_html}</footer>{script_tag}</body></html>'''


class PageReferences(HTMLParser):
    """Literal HTML dependencies only; not a JS/WASM module-graph validator."""
    def __init__(self):
        super().__init__()
        self.targets = []
        self.ids = set()

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        if attributes.get('id'):
            self.ids.add(attributes['id'])
        for key in ('href', 'src'):
            if attributes.get(key):
                self.targets.append(attributes[key])


def guard_path(path, root):
    """Refuse escapes and Windows junctions before traversing or moving paths."""
    path = path.absolute()
    if not path.is_relative_to(root) or not path.resolve().is_relative_to(root):
        raise ValueError(f'Path escapes build root: {path}')
    current = path
    while True:
        if current.exists() or current.is_symlink():
            details = current.lstat()
            reparse = getattr(details, 'st_file_attributes', 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT
            if current.is_symlink() or reparse:
                raise ValueError(f'Build path is a link or reparse point: {current}')
        if current == root:
            break
        current = current.parent
    return path


def file_fingerprint(path):
    """Return actual stream length and SHA-256 without retaining file contents."""
    count = 0
    digest = hashlib.sha256()
    with path.open('rb') as source:
        while block := source.read(FILE_BLOCK_BYTES):
            count += len(block)
            digest.update(block)
    return count, digest.hexdigest()


def copy_verified_asset(source, destination, expected_bytes, expected_sha256, root, label):
    """Verify the chunks written to a new private-stage asset; caller owns cleanup."""
    if (type(expected_bytes) is not int or expected_bytes <= 0
            or not isinstance(expected_sha256, str)
            or re.fullmatch(r'[0-9a-fA-F]{64}', expected_sha256) is None):
        raise ValueError(f'Asset metadata is invalid: {label}')
    source = guard_path(source, root)
    destination = guard_path(destination, root)
    if not source.is_file():
        raise ValueError(f'Asset missing or not a file: {label}')
    if (source.resolve() == destination.resolve()
            or (destination.exists() and source.samefile(destination))):
        raise ValueError(f'Asset source and destination are the same file: {label}')
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination = guard_path(destination, root)
    count = 0
    digest = hashlib.sha256()
    with source.open('rb') as reader, destination.open('xb') as writer:
        while block := reader.read(FILE_BLOCK_BYTES):
            if count + len(block) > expected_bytes:
                raise ValueError(f'Asset bytes mismatch: {label}')
            if writer.write(block) != len(block):
                raise OSError(f'Asset write was incomplete: {label}')
            count += len(block)
            digest.update(block)
        if count != expected_bytes:
            raise ValueError(f'Asset bytes mismatch: {label}')
        if digest.hexdigest() != expected_sha256.lower():
            raise ValueError(f'Asset hash mismatch: {label}')
    return count, digest.hexdigest()


def manifest(directory, root):
    directory = guard_path(directory, root)
    entries = {}
    for path in directory.rglob('*'):
        guard_path(path, root)
        entries[str(path.relative_to(directory))] = file_fingerprint(path) if path.is_file() else None
    return entries


def validate_local_references(output):
    pages = {}
    for path in output.rglob('*.html'):
        parsed = PageReferences()
        parsed.feed(path.read_text(encoding='utf-8'))
        pages[path.resolve()] = parsed
    for path, page in pages.items():
        for reference in page.targets:
            url = urlsplit(reference)
            if url.scheme or url.netloc:
                continue  # External availability has its own live acceptance gate.
            if url.path.startswith('/'):
                target = (output / unquote(url.path).lstrip('/')).resolve()
            else:
                target = (path.parent / unquote(url.path)).resolve() if url.path else path
            if not target.is_relative_to(output) or not target.is_file():
                raise ValueError(f'Missing or escaping local reference in {path.name}: {reference}')
            if url.fragment and target in pages and unquote(url.fragment) not in pages[target].ids:
                raise ValueError(f'Missing HTML fragment in {path.name}: {reference}')


def render_site(root, output, *, public_release=False):
    profile_path = root / 'portfolio.json'
    has_portfolio = profile_path.is_file()
    copy_browser_assets(root, output, public_release=public_release)
    copy_typography_assets(root, output)
    figure_output = output / 'figures'
    figure_output.mkdir()
    for figure in guard_path(root / 'figures', root).iterdir():
        guard_path(figure, root)
        archify_notice = figure.name in {
            'ARCHIFY-LICENSE.txt', 'ARCHIFY-THIRD-PARTY-NOTICES.txt',
            'JetBrainsMono-OFL.txt',
        }
        archify_output = figure.name.endswith(('.archify.html', '.archify.json'))
        interactive_figure = figure.name in {
            'agent-continue-architecture.html',
            'forge-docs-workflow.html',
        }
        if figure.is_file() and (figure.suffix in {'.drawio', '.puml', '.svg', '.png'}
                                 or archify_output or archify_notice or interactive_figure):
            shutil.copyfile(figure, figure_output / figure.name)
    style_text = guard_path(root / 'style.css', root).read_text(encoding='utf-8')
    style_version = hashlib.sha256(style_text.encode('utf-8')).hexdigest()[:16]
    stylesheet_href = f'style.css?v={style_version}'
    demo_script_href = ''
    if has_portfolio and (root / 'portfolio-demo.mjs').is_file():
        demo_script = guard_path(root / 'portfolio-demo.mjs', root)
        script_version = hashlib.sha256(demo_script.read_text(encoding='utf-8').encode('utf-8')).hexdigest()[:16]
        demo_script_href = f'portfolio-demo.mjs?v={script_version}'
    has_agent_continue = has_portfolio
    has_rag_notebook = (output / 'browser-rag' / 'notebook.html').is_file()
    has_systems_lab = (output / 'browser-rag' / 'systems-lab.html').is_file()
    blog_source = root / 'agent-continue-blog.md'
    has_agent_continue_blog = has_portfolio and blog_source.is_file()
    project_blogs_dir = root / 'project_blogs'
    project_blog_sources = (
        sorted(guard_path(project_blogs_dir, root).glob('*.md'))
        if (has_portfolio and project_blogs_dir.is_dir()) else []
    )
    available_blog_pages = set()
    if has_agent_continue_blog:
        available_blog_pages.add('agent-continue-blog.html')
    if has_portfolio and (root / 'articles' / 'qwen-serving-cutover.md').is_file():
        available_blog_pages.add('qwen-serving-cutover.html')
    for pb_source in project_blog_sources:
        available_blog_pages.add(pb_source.stem + '.html')

    links = []
    links_by_stem = {}
    has_rag_guide = (all((root / 'articles' / (slug + '.md')).is_file() for slug in CHAPTERS)
                     and (output / 'browser-rag' / 'inspector.html').is_file())
    reader_questions = {
        '01-two-lifecycles': 'What can be prepared once, and what must happen for each question?',
        '02-contracts-before-services': 'Who owns a request, its result and its failure?',
        '03-ranking-is-not-confidence': 'Why can a high-scoring passage still miss the requested fact?',
        '04-preserve-evidence-before-embedding': 'How do text, page positions and table columns survive ingestion?',
        '05-generation-is-not-verification': 'What reaches the model, and what does a citation actually prove?',
        '06-evaluation-labels-before-scores': 'Which judgments are needed before a quality score means anything?',
        '07-operational-receipts': 'How does the reader-owned lab keep each computation inspectable?',
        '08-source-bound-startup': 'How does an installed package become a service with explicit source boundaries?',
        '09-structured-data-rag': 'When must semantic chunks yield to schemas, metadata filters, and deterministic table or SQL tools?',
        '10-production-scalability': 'How do Ray CPU/GPU pipelines, KV prefix caching, and versioned multi-level caches scale RAG cleanly?',
        'qwen-serving-cutover': 'How do you verify the loaded model and latency during a local inference cutover?',
    }
    for source in sorted(guard_path(root / 'articles', root).glob('*.md')):
        guard_path(source, root)
        raw = source.read_text(encoding='utf-8')
        if raw.startswith('---\n'):
            parts = raw.split('---\n', 2)
            if len(parts) != 3:
                raise ValueError(f'Unclosed front matter in {source.name}')
            raw = parts[2]
        title = next((line[2:] for line in raw.splitlines() if line.startswith('# ')), None)
        if title is None:
            raise ValueError(f'Missing title heading in {source.name}')
        renderer = markdown.Markdown(extensions=['fenced_code', 'tables', 'toc'],
                                     extension_configs={'toc': {'toc_depth': '2-3'}})
        def readable_figure(match):
            name = match.group(1)
            specification = json.loads(guard_path(root / 'figures' / (name + '.archify.json'), root).read_text(encoding='utf-8'))
            reading = render_reading_map(specification, name)
            if name == 'reader-owned-rag':
                reading = render_owned_graph(specification) + '<details class="architecture-overview"><summary>Read the accessible relationship list</summary>' + reading + '</details>'
            if name in ('two-lifecycles','corpus-startup','structured-income-selection','browser-native'):
                reading = render_flow(specification, name) + '<details class="architecture-overview"><summary>Read the accessible relationship list</summary>' + reading + '</details>'
            if name == 'browser-operation':
                reading = render_lifecycle(specification) + '<details class="architecture-overview"><summary>Read the accessible relationship list</summary>' + reading + '</details>'
            if name in ('owned-generation','table-cell-selection'):
                reading = render_sequence(specification, name) + '<details class="architecture-overview"><summary>Read the accessible relationship list</summary>' + reading + '</details>'
            if name in ('reader-owned-rag','two-lifecycles','corpus-startup','browser-operation','structured-income-selection','browser-native','owned-generation','table-cell-selection'):
                reading += write_exports(reading, name, specification, figure_output, style_text)
            full = match.group(0).replace('?theme=light', '?theme=light&amp;embed=1')
            return reading + '<details class="architecture-overview"><summary>Open the complete interactive diagram</summary>' + full + '</details>'
        raw = re.sub(r'<iframe src="figures/([a-z0-9-]+)\.archify\.html\?theme=light"[^>]*></iframe>', readable_figure, raw)
        calculation_image = re.search(r'<img src="figures/04-evidence-to-calculation.svg"[^>]*>', raw)
        if calculation_image:
            source_flow = guard_path(root / 'figures/04-evidence-to-calculation.puml', root).read_text(encoding='utf-8')
            specification = calculation_spec(source_flow)
            reading = render_flow(specification, 'evidence-calculation') + '<details class="architecture-overview"><summary>Read the accessible relationship list</summary>' + render_calculation_reading(source_flow, 'evidence-calculation') + '</details>'
            reading += write_exports(reading, 'evidence-calculation', specification, figure_output, style_text)
            original = calculation_image.group(0).replace('min-width:640px;', '')
            raw = raw.replace(calculation_image.group(0), reading + '<details class="architecture-overview"><summary>Open the complete conceptual diagram</summary>' + original + '<a href="figures/04-evidence-to-calculation.svg">Open original SVG</a></details>')
        html = renderer.convert(raw)
        if has_rag_guide and source.stem in CHAPTERS:
            opening, ending = chapter_aids(source.stem, has_notebook=has_rag_notebook)
            html = html.replace('</h1>', '</h1>' + opening, 1) + ending
            # Tables keep all cells and can be reached and scrolled by keyboard.
            html = html.replace('<table>', '<div class="reading-table" role="region" aria-label="Scrollable data table" tabindex="0"><p class="table-hint">Table · scroll horizontally if needed</p><table>')
            html = html.replace('</table>', '</table></div>')
        elif has_portfolio and source.stem == 'qwen-serving-cutover':
            opening, ending = project_blog_aids(source.stem, available_blog_pages=available_blog_pages)
            html = html.replace('</h1>', '</h1>' + opening, 1) + ending
            html = html.replace('<table>', '<div class="reading-table" role="region" aria-label="Scrollable data table" tabindex="0"><p class="table-hint">Table · scroll horizontally if needed</p><table>')
            html = html.replace('</table>', '</table></div>')
        name = source.stem + '.html'
        article_docs_tree = (
            render_docs_tree(
                current_key=source.stem,
                path_prefix='',
                has_notebook=has_rag_notebook,
                has_systems_lab=has_systems_lab,
                available_project_blogs=(available_blog_pages if has_portfolio else None),
            )
            if has_rag_guide else ''
        )
        article_crumbs = (
            [('Home', 'index.html'), ('Blog', 'blog.html'), (title, None)]
            if has_portfolio else None
        )
        (output / name).write_text(render_page(title, html, section=source.stem.split('-', 1)[0],
                                              outline=renderer.toc, public_release=public_release,
                                              has_portfolio=has_portfolio, has_rag_guide=has_rag_guide,
                                              stylesheet_href=stylesheet_href, demo_script_href=demo_script_href,
                                              has_agent_continue=has_agent_continue,
                                              active_nav=('blog' if has_portfolio else ''),
                                              breadcrumb_items=article_crumbs,
                                              docs_tree_html=article_docs_tree), encoding='utf-8')
        question = reader_questions.get(source.stem)
        description = f'<p class="series-summary">{escape(question)}</p>' if question else ''
        item_html = f'<li><a href="{escape(name)}">{escape(title)}</a>{description}</li>'
        links.append(item_html)
        links_by_stem[source.stem] = item_html
    featured = ''
    if (output / '07-operational-receipts.html').is_file():
        featured = '''<section class="featured-project" aria-label="Financial RAG project">
<p class="project-kicker">PROJECT / FINANCIAL RAG</p>
<h2>Ask a document. Inspect the evidence.</h2>
<p>Follow an NVIDIA document workflow from source pages to retrieval, model execution and an answer gate. Explore the browser lab and the engineering decisions behind a separately packaged Python API.</p>
<div class="project-variants">
<div><h3>Browser lab</h3><p>Choose your own local PDF. Inspect chunks, tokens, vectors and exact source spans. Native answer generation is enabled in the private local acceptance entry.</p><a href="browser-rag/inspector.html">Open the lab →</a></div>
<div><h3>Service contract</h3><p>Authenticated Python queries preserve request IDs and distinguish semantic refusals from dependency failures. Review the status contract and its installed-package checks.</p><a href="07-operational-receipts.html#an-enterprise-caller-needs-failure-semantics">Read the API decisions →</a></div>
</div>
<a href="07-operational-receipts.html">Read the execution-contract chapter →</a>
<p class="project-boundary">Local implementation and acceptance evidence. Financial accuracy, scale measurements and public release remain separate gates.</p>
</section>'''
        if public_release:
            featured = featured.replace('Native answer generation is enabled in the private local acceptance entry.',
                'Native generation and explicit Net income source-cell lookup are available through reader actions.')
            featured = featured.replace('Local implementation and acceptance evidence. Financial accuracy, scale measurements and public release remain separate gates.',
                'Reader-device browser lab and exposed development evidence. Native drafts and source-cell candidates remain unadjudicated; no held-out accuracy or broad-device performance claim.')
    reading_path = ''
    if all((output / name).is_file() for name in (
        '01-two-lifecycles.html', '04-preserve-evidence-before-embedding.html',
        '03-ranking-is-not-confidence.html', '05-generation-is-not-verification.html',
        '06-evaluation-labels-before-scores.html', '08-source-bound-startup.html',
        'browser-rag/inspector.html',
    )):
        reading_path = (
        '<p>New to retrieval-augmented generation (RAG)? Follow this reading path: '
        '<a href="01-two-lifecycles.html">two lifecycles</a> → '
        '<a href="04-preserve-evidence-before-embedding.html">preserve source evidence</a> → '
        '<a href="03-ranking-is-not-confidence.html">rank passages</a> → '
        '<a href="05-generation-is-not-verification.html">generate a draft</a> → '
        '<a href="06-evaluation-labels-before-scores.html">evaluate the result</a>.</p>'
        '<p>To try the workflow, <a href="browser-rag/inspector.html">open the browser lab</a>. '
        'To integrate an existing Python application, start with '
        '<a href="08-source-bound-startup.html">service startup</a>. '
        'The chapters below are also available by question.</p>')
    blog_teaser = (
        '<section class="guide-teaser blog-crosslink" aria-label="Agent Continue engineering blog">'
        '<p class="reading-kicker">SYSTEM DEEP-DIVE · AGENT CONTINUE V5.9.1</p>'
        '<h2>Windows–Linux MCP Bridge &amp; 6-Layer Diagnostics</h2>'
        '<p>Follow the 5-stage engineering walkthrough: L1–L6 health probes, bounded <code>POST /ext/self-test</code>, '
        'default Cloudflare Workers OAuth relay, gem-banner consent guards, DPAPI secrets, and <code>mcp-security.mjs</code> parity across all 26 (18+8) tools.</p>'
        '<a class="reading-button" href="agent-continue-blog.html">Read the Agent Continue blog</a></section>'
        if has_agent_continue_blog else ''
    )
    systems_teaser = (
        '<section class="guide-teaser blog-crosslink" aria-label="Architecture briefs">'
        '<p class="reading-kicker">ARCHITECTURE BRIEFS · ONE-CLICK PROJECT SPECS</p>'
        '<h2>WeFlow-Harness, Heterogeneous MoE Serving &amp; Verification Systems</h2>'
        '<p>Inspect concise architecture briefs with code-generated Draw.io diagrams for '
        '<a href="projects/weflow-harness.html">WeFlow-Harness v6.5.0</a>, '
        '<a href="projects/heterogeneous-systems.html">Heterogeneous Local Inference &amp; Multi-Agent Control Plane</a>, '
        '<a href="projects/osef-video-evidence.html">OSEF (arXiv:2607.29401v3)</a>, and '
        '<a href="projects/zebra-techdocs.html">Northwestern Forge × Zebra</a>.</p>'
        '<a class="reading-button" href="projects/heterogeneous-systems.html">Read the systems case study</a></section>'
        if has_portfolio else ''
    )
    notebook_card = (
        '<div class="journal-lab-card"><h3>Interactive 8-Cell Jupyter RAG Notebook</h3>'
        '<p>Step live through a 64-document multi-domain reference corpus: table-safe chunking, 64-d vs 384-d vector embeddings, Dense vs BM25 vs Hybrid RRF rank shifts, anti-lost-in-the-middle prompt ordering, SQL table lookups, claim checks, and 48-case batch eval sizing.</p>'
        '<a class="reading-button" href="browser-rag/notebook.html">Launch Jupyter RAG Notebook →</a></div>'
        if has_rag_notebook else ''
    )
    has_triad_figure = (output / 'figures' / '00-rag-vs-finetuning-longcontext.svg').is_file()
    triad_journal_figure = (
        '<figure class="kunling-figure" id="rag-vs-finetuning-longcontext-figure">'
        '<div class="diagram-scroll-frame">'
        '<img src="figures/00-rag-vs-finetuning-longcontext.svg" '
        'alt="Decision triad comparing RAG Pipeline, Fine-Tuning LoRA, and Long-Context Prompting across update frequency, latency, and auditability." loading="eager" decoding="async">'
        '</div>'
        '<figcaption>Overview · Choosing between RAG, Fine-Tuning (LoRA), and Long-Context Prompting across Anyscale pillars. '
        '<a href="figures/00-rag-vs-finetuning-longcontext.svg">Open full-size SVG →</a> · '
        '<a href="figures/00-rag-vs-finetuning-longcontext.drawio">Editable Draw.io XML →</a></figcaption>'
        '</figure>'
        if has_triad_figure else ''
    )
    labs_track = (
        '<section class="journal-track" id="track-labs" aria-labelledby="track-labs-title">'
        '<p class="reading-kicker">TRACK 02 · INTERACTIVE LABS</p>'
        '<h2 id="track-labs-title">Inspect computations directly in the browser</h2>'
        + (guide_teaser() if has_rag_guide else '')
        + notebook_card
        + featured
        + '</section>'
    ) if (featured or notebook_card or has_rag_guide) else ''

    catalog_entries = []
    if has_portfolio:
        rag_catalog_specs = (
            ('01-two-lifecycles', 'Ch 01 · Two Lifecycles', '#002fa7', 'Separate offline ingestion & SHA-256 artifacts from per-query retrieval and verification.'),
            ('02-contracts-before-services', 'Ch 02 · Service Contracts', '#002fa7', 'Bind HTTP request IDs, timeouts, and REFUSE vs transport-error semantics.'),
            ('03-ranking-is-not-confidence', 'Ch 03 · Ranking & Thresholds', '#002fa7', 'Pair query rewrite/HyDE, BM25+Dense RRF, cross-encoder reranking, and metadata gates.'),
            ('04-preserve-evidence-before-embedding', 'Ch 04 · Ingestion & UTF-16', '#002fa7', 'Retain UTF-16 spans and atomic Markdown tables across parent-child chunks.'),
            ('05-generation-is-not-verification', 'Ch 05 · Generation & Self-Check', '#002fa7', 'Counter lost-in-the-middle context drops and verify generated citations against chunks.'),
            ('06-evaluation-labels-before-scores', 'Ch 06 · Evaluation & Batch Ray', '#002fa7', 'Isolate 4 RAG Triad failure buckets before tuning prompts; run Ray offline judges.'),
            ('07-operational-receipts', 'Ch 07 · Browser Operational Lab', '#002fa7', 'Keep parsing, vector checks, cancellation, and artifacts explicit on the client device.'),
            ('08-source-bound-startup', 'Ch 08 · Source-Bound Startup', '#002fa7', 'Load pinned immutable snapshots and distinguish disabled modes from bad config.'),
            ('09-structured-data-rag', 'Ch 09 · Structured Data & SQL', '#002fa7', 'Route exact arithmetic, shares, and fiscal joins to sandboxed SQL & table tools.'),
            ('10-production-scalability', 'Ch 10 · Production Scalability', '#002fa7', 'Split Ray CPU/GPU ingestion, KV prefix routing, and qualifier-safe multi-level caches.'),
        )
        for slug, kicker, bar, summary in rag_catalog_specs:
            if slug in links_by_stem:
                catalog_entries.append((f'{slug}.html', 'rag-series', kicker, kicker.split(' · ', 1)[1], summary, bar, f'ch01-10 rag {slug} {summary}'))
        project_catalog_specs = (
            ('blog-weflow-harness.html', 'agents-mcp', 'WeFlow · Ch 01 · v6.5.0', 'WeFlow-Harness v6.5.0: 8-Stage Harness & Edge/Hub Isolation',
             'Enforce 4-tier SQLite RBAC pre-filters, symmetric scope ledgers, 0-token gates, and AST cross-file merge gates.', '#ff6b35'),
            ('blog-weflow-02-rbac-ledger.html', 'agents-mcp', 'WeFlow · Ch 02 · RBAC & Ledger', 'WeFlow-Harness: Who may see a matching document?',
             'Follow the role filter in the lexical query and see how the ledger treats changes to evidence.', '#ff6b35'),
            ('blog-weflow-03-mcp-pruner-ast.html', 'agents-mcp', 'WeFlow · Ch 03 · Pruner & AST', 'WeFlow-Harness: 34→11 RoleToolPruner & AST Merge Gates',
             'Compact role-scoped MCP tool schemas for KV prefix stability and enforce cross-file AST symbol gates.', '#ff6b35'),
            ('blog-weflow-04-production-ops.html', 'agents-mcp', 'WeFlow · Chapter 4', 'When a worker goes quiet, who owns the job?',
             'Trace one reassigned task through the public lease check. Then compare it with how a web release goes live.', '#ff6b35'),
            ('blog-strata-01-moe-offload.html', 'eval-systems', 'Strata LLM · Ch 01 · MoE Offload', 'Where should the model weights live?',
             'Follow the same generation request across device memory, host memory, and storage.', '#4a6400'),
            ('blog-strata-02-kv-mtp-262k.html', 'eval-systems', 'Strata · Chapter 2', 'How much memory does a longer prompt need?',
             'Calculate cache memory for two prompt lengths, then verify a four-token draft step by step.', '#4a6400'),
            ('qwen-serving-cutover.html', 'eval-systems', 'Strata LLM · Ch 03 · Cutover', 'Heterogeneous LLM Cutover: Dual-Node Standby & Tool-Call Contracts',
             'Compare dual-node hot-standby cutover telemetry, compatibility aliases, and strict JSON tool validation.', '#4a6400'),
            ('agent-continue-blog.html', 'agents-mcp', 'Agent Continue · Ch 01 · v5.9.1', 'Agent Continue v5.9.1: 4-Layer Windows–Linux Workflow Derivation',
             '6-layer probes, bounded /ext/self-test, 18 core + 8 UIA tools, Workers relay default, DPAPI & mcp-security.mjs parity.', '#4f46e5'),
            ('blog-ac-02-security-relay.html', 'agents-mcp', 'Agent Continue · Ch 02 · Security', 'Agent Continue: MV3 Gemini Consent Guard & 26-Tool Unified Gate',
             'Paired Deny+Allow gem-banner validation, Workers OAuth 2.1 relay defaults, and 198.18.0.0/15 TUN diagnostics.', '#4f46e5'),
            ('blog-ac-03-l1-l6-recovery.html', 'agents-mcp', 'Agent Continue · Ch 03 · L1–L6', 'Agent Continue: L1–L6 Reboot Recovery Ladder & <5s /ext/self-test',
             'Targeted /readyz vs /ext/status recovery, live 401/404/423 round-trip probes, and clean token revocation.', '#4f46e5'),
            ('blog-universal-email-mcp.html', 'agents-mcp', 'Email MCP · Ch 01 · Dual Transport', 'Universal Email MCP: 9 Local Stdio + 27 Cloud Streamable HTTP Tools',
             'Provider-agnostic Gmail & IMAP/SMTP MCP server with unified search, drafting, and bounded MIME reads.', '#0e6b82'),
            ('blog-email-02-sha256-approval.html', 'agents-mcp', 'Email MCP · Ch 02 · Tamper Gate', 'Universal Email MCP: 3-Gate Approval & SHA-256 Draft Binding',
             'Fail-closed 403 DRAFT_HASH_MISMATCH protection binding every outbound email send to SHA-256(to|subject|body).', '#0e6b82'),
            ('blog-email-03-oauth-cloud-deploy.html', 'agents-mcp', 'Email MCP · Ch 03 · OAuth & CI', 'Universal Email MCP: OAuth 2.1 PKCE S256 & Isolated Postgres CI',
             'Per-tenant OAuth 2.1 PKCE isolation, preview/prod Postgres separation, and 323/323 deterministic Vitest CI.', '#0e6b82'),
            ('blog-osef-video-evidence.html', 'multimodal-vision', 'Multimodal · arXiv v3', 'OSEF: Compatible-Mass Video Evidence Fusion',
             'Pool compatible overlapping intervals without retraining (+2.40 to +6.79 pp; NIV -3.10 pp diagnostic).', '#7a5f00'),
            ('blog-llava-gi.html', 'multimodal-vision', 'Multimodal · Medical VQA', 'LLaVA-GI: What counts as a held-out question?',
             'Join saved answers to exact prompts, then check whether train and validation share image IDs.', '#0e6b82'),
            ('blog-zebra-techdocs.html', 'eval-systems', 'Evaluation · Practicum', 'Northwestern Forge × Zebra: Can the docs resolve the operator’s question?',
             'Trace one case to the vendor’s source and distinguish the forum review from the separate live audit.', '#002fa7'),
            ('blog-cs496-evidence-agent.html', 'eval-systems', 'Evaluation · CS 496', 'CS 496 Evidence Agent: Does the evidence apply to this device?',
             'Check model and OS preconditions before assembling evidence, and inspect the resulting local receipt.', '#002fa7'),
            ('blog-debate-engine.html', 'eval-systems', 'Evaluation · v0.2.0', 'DebateEngine: How do you count adopted critiques?',
             'Read the conformity calculation and see what a structured critique can record.', '#4f46e5'),
            ('blog-reviewreceipt-blind.html', 'eval-systems', 'Evaluation · Blind Review', 'ReviewReceipt: How do you compare choices shown in opposite orders?',
             'Follow the display order, map each vote to the same candidate, and review the exported ballot record.', '#4f46e5'),
            ('blog-newspulse-cs310.html', 'eval-systems', 'Evaluation · Serverless', 'NewsPulse CS 310: What did the model know that day?',
             'Follow the cutoff and date alignment when turning article sentiment into a next-trading-day prediction.', '#ff6b35'),
            ('blog-academic-writing-skill.html', 'agents-mcp', 'Writing · Research practice', 'What can a paper-title check actually tell you?',
             'Run the project’s title checker, then trace a broader scientific claim back to its evidence.', '#4a6400'),
        )
        for href, cat, kicker, headline, summary, bar in project_catalog_specs:
            if (href == 'qwen-serving-cutover.html' and 'qwen-serving-cutover' in links_by_stem) or href in available_blog_pages:
                catalog_entries.append((href, cat, kicker, headline, summary, bar, f'{cat} {kicker} {headline} {summary}'))

    blog_catalog_section = ''
    if catalog_entries:
        cat_counts = {
            'all': len(catalog_entries),
            'rag-series': sum(1 for item in catalog_entries if item[1] == 'rag-series'),
            'agents-mcp': sum(1 for item in catalog_entries if item[1] == 'agents-mcp'),
            'eval-systems': sum(1 for item in catalog_entries if item[1] == 'eval-systems'),
            'multimodal-vision': sum(1 for item in catalog_entries if item[1] == 'multimodal-vision'),
        }
        pills_html = (
            f'<button type="button" class="blog-filter-pill" data-filter="all" aria-pressed="true">All <span class="blog-filter-count">({cat_counts["all"]})</span></button>'
            f'<button type="button" class="blog-filter-pill" data-filter="rag-series" aria-pressed="false">RAG Series <span class="blog-filter-count">({cat_counts["rag-series"]})</span></button>'
            f'<button type="button" class="blog-filter-pill" data-filter="agents-mcp" aria-pressed="false">Agents &amp; MCP <span class="blog-filter-count">({cat_counts["agents-mcp"]})</span></button>'
            f'<button type="button" class="blog-filter-pill" data-filter="eval-systems" aria-pressed="false">Evaluation &amp; Systems <span class="blog-filter-count">({cat_counts["eval-systems"]})</span></button>'
            f'<button type="button" class="blog-filter-pill" data-filter="multimodal-vision" aria-pressed="false">Multimodal &amp; Vision <span class="blog-filter-count">({cat_counts["multimodal-vision"]})</span></button>'
        )
        cards_html = ''.join(
            f'<article class="blog-post-card" data-blog-category="{escape(cat, quote=True)}" '
            f'data-blog-search="{escape(search_blob, quote=True)}" style="--post-bar:{escape(bar, quote=True)}">'
            f'<p class="blog-post-kicker">{escape(kicker)}</p>'
            f'<h3><a href="{escape(href, quote=True)}">{escape(headline)}</a></h3>'
            f'<p class="blog-post-summary">{escape(summary)}</p>'
            f'<div class="blog-post-meta"><a href="{escape(href, quote=True)}">Read article →</a></div>'
            '</article>'
            for href, cat, kicker, headline, summary, bar, search_blob in catalog_entries
        )
        blog_catalog_section = (
            '<section class="journal-track" id="blog-directory" aria-labelledby="blog-directory-title">'
            '<h2 id="blog-directory-title">Find an article</h2>'
            '<search class="blog-controls" aria-label="Filter and search engineering blogs">'
            '<div class="blog-search-wrap">'
            f'<label for="blog-search-input">Search ({len(catalog_entries)} posts)</label>'
            '<input id="blog-search-input" class="blog-search-input" type="search" '
            'placeholder="Filter by topic, tool, paper, or subsystem (e.g. RBAC, OSEF, KV cache, SARIF)…">'
            '</div>'
            f'<div class="blog-filter-pills" role="group" aria-label="Filter by topic">{pills_html}</div>'
            f'<p id="blog-filter-status" class="blog-filter-status" role="status" aria-live="polite">Showing {len(catalog_entries)} of {len(catalog_entries)} engineering blogs.</p>'
            '</search>'
            f'<div class="blog-catalog-grid">{cards_html}</div>'
            '<p id="blog-empty-state" class="blog-empty" hidden>No matching engineering blogs found. Clear the filter or choose “All” above.</p>'
            '</section>'
        )

    if blog_catalog_section:
        curriculum_track = (
            '<section class="journal-track" id="track-curriculum" aria-labelledby="track-curriculum-title">'
            '<p class="reading-kicker">READING PATH · RAG VS FINE-TUNING VS LONG CONTEXT</p>'
            '<h2 id="track-curriculum-title">Start with the architecture triad</h2>'
            + reading_path
            + triad_journal_figure
            + '</section>'
        ) if (reading_path or triad_journal_figure) else ''
        systems_track = (
            '<section class="journal-track" id="track-systems" aria-labelledby="track-systems-title">'
            '<p class="reading-kicker">ARCHITECTURE BRIEFS · ONE-CLICK PROJECT SPECS</p>'
            '<h2 id="track-systems-title">Inspect concise 1-page project specifications</h2>'
            + systems_teaser
            + '</section>'
        ) if systems_teaser else ''
    else:
        curriculum_track = '<h2>Choose a question to explore</h2>' + reading_path + '<ol class="series-list">' + ''.join(links) + '</ol>'
        systems_track = ''

    all_atlas_pages = ({f'{stem}.html' for stem in links_by_stem} | available_blog_pages) if has_portfolio else None
    atlas_hub_section = (
        f'<section class="journal-track" id="track-atlas" aria-label="Dynamic Mind-Map Atlas">'
        + render_atlas_stage(
            path_prefix='',
            current_key='blog',
            available_pages=all_atlas_pages,
            has_systems_lab=has_systems_lab,
            compact=True,
        )
        + '</section>'
    ) if has_portfolio else ''

    reading_routes = (
        ('Retrieval and evidence', 'Follow one question from source text to a cited result.', '#002fa7', '01-two-lifecycles.html'),
        ('Agent workflows', 'Trace a task as tools, context and permissions change.', '#c2410c', 'blog-weflow-harness.html'),
        ('Model serving', 'See what happens when a long prompt delays the next request.', '#4a6400', 'qwen-serving-cutover.html'),
        ('Agent Continue', 'Follow a reconnect from the browser to the local bridge.', '#4f46e5', 'agent-continue-blog.html'),
        ('Email tools', 'Follow a message from provider search to a reviewable draft.', '#0e6b82', 'blog-universal-email-mcp.html'),
        ('Video and evaluation', 'Read the OSEF paper figures to see how an action plan gets its evidence.', '#7a5f00', 'blog-osef-video-evidence.html'),
    )
    visible_urls = {entry[0] for entry in catalog_entries}
    routes = ''.join(
        f'<li style="--route-accent:{color}"><a href="{escape(href, quote=True)}">'
        f'<strong>{escape(label)}</strong><span>{escape(description)}</span></a></li>'
        for label, description, color, href in reading_routes if href in visible_urls
    )

    example_routes = (
        ('03-ranking-is-not-confidence.html', 'Find the right financial evidence', 'Filtering by period, row, and unit helps you check whether the passage answers the question.'),
        ('blog-weflow-02-rbac-ledger.html', 'Search within a worker’s permission', 'Follow what different callers can retrieve when the same query crosses a role boundary.'),
        ('blog-cs496-evidence-agent.html', 'Check device compatibility before drafting', 'Filter support evidence by the operating system, firmware, and requested operation.'),
        ('blog-osef-video-evidence.html', 'Match a plan to a video and time window', 'See how a video evidence task evaluates the selected recording, interval, and actions together.'),
    )
    evidence_paths = ''.join(
        f'<li><a href="{href}">{escape(label)}</a><p>{escape(description)}</p></li>'
        for href, label, description in example_routes if href in visible_urls
    )
    evidence_track = (
        '<section class="journal-track" id="track-evidence" aria-labelledby="track-evidence-title">'
        '<h2 id="track-evidence-title">How projects choose evidence</h2>'
        '<p>Relevance helps a system find candidates. The project determines what makes a candidate usable.</p>'
        f'<ul class="evidence-paths">{evidence_paths}</ul></section>'
        if evidence_paths else ''
    )
    intro = (
        '<h1>Engineering notes</h1>'
        '<p class="journal-lead">Follow a real engineering problem from the first symptom to a test you can try. Start with one project, then look up related work as you need it.</p>'
        f'<ul class="reading-routes" aria-label="Start with a project">{routes}</ul>'
        '<nav class="journal-track-nav" aria-label="Explore the library">'
        + ('<a href="#blog-directory">Search articles</a>' if blog_catalog_section else '')
        + ('<a href="#track-atlas">Explore the project map</a>' if atlas_hub_section else '')
        + ('<a href="#track-evidence">Compare evidence tasks</a>' if evidence_track else '')
        + ('<a href="#track-labs">Try a browser lab</a>' if labs_track else '')
        + '</nav>'
        + evidence_track + blog_catalog_section + atlas_hub_section + curriculum_track + labs_track + systems_track
    )
    if has_portfolio:
        profile = json.loads(guard_path(profile_path, root).read_text(encoding='utf-8'))
        copy_portrait_assets(root, output)
        demo_script = guard_path(root / 'portfolio-demo.mjs', root)
        script_version = hashlib.sha256(demo_script.read_text(encoding='utf-8').encode('utf-8')).hexdigest()[:16]
        demo_ref = demo_script_href or f'portfolio-demo.mjs?v={script_version}'
        (output / 'index.html').write_text(render_home(profile, public_release=public_release,
            stylesheet_href=stylesheet_href,
            demo_script_href=demo_ref, has_rag_guide=has_rag_guide,
            has_agent_continue_blog=has_agent_continue_blog,
            has_rag_notebook=has_rag_notebook,
            has_systems_lab=has_systems_lab,
            available_blog_pages=available_blog_pages), encoding='utf-8')
        (output / 'atlas.html').write_text(render_atlas_page(
            public_release=public_release,
            stylesheet_href=stylesheet_href,
            demo_script_href=demo_ref,
            has_rag_guide=has_rag_guide,
            has_rag_notebook=has_rag_notebook,
            has_systems_lab=has_systems_lab,
            available_pages=all_atlas_pages,
        ), encoding='utf-8')
        shutil.copyfile(demo_script, output / 'portfolio-demo.mjs')
        has_arch_figure = (output / 'figures' / 'agent-continue-architecture.html').is_file()
        (output / 'agent-continue.html').write_text(
            render_agent_continue_showcase(
                public_release=public_release, stylesheet_href=stylesheet_href,
                demo_script_href=demo_ref, has_rag_guide=has_rag_guide, has_arch_figure=has_arch_figure,
                has_agent_continue_blog=has_agent_continue_blog,
            ), encoding='utf-8')
        ac_dir = output / 'agent-continue'
        ac_dir.mkdir(exist_ok=True)
        (ac_dir / 'index.html').write_text(
            render_agent_continue_home(
                public_release=public_release, stylesheet_href='../' + stylesheet_href,
                demo_script_href='../' + demo_ref, has_rag_guide=has_rag_guide,
                has_agent_continue_blog=has_agent_continue_blog,
            ), encoding='utf-8')
        (ac_dir / 'privacy.html').write_text(
            render_agent_continue_privacy(
                public_release=public_release, stylesheet_href='../' + stylesheet_href,
                demo_script_href='../' + demo_ref, has_rag_guide=has_rag_guide,
            ), encoding='utf-8')
        project_docs_tree = (
            lambda key: render_docs_tree(
                current_key=key, path_prefix='', has_notebook=has_rag_notebook,
                has_systems_lab=has_systems_lab,
                available_project_blogs=available_blog_pages,
            ) if has_rag_guide else ''
        )
        if has_agent_continue_blog:
            guard_path(blog_source, root)
            blog_raw = blog_source.read_text(encoding='utf-8')
            if blog_raw.startswith('---\n'):
                blog_parts = blog_raw.split('---\n', 2)
                if len(blog_parts) != 3:
                    raise ValueError(f'Unclosed front matter in {blog_source.name}')
                blog_raw = blog_parts[2]
            blog_title = next((line[2:] for line in blog_raw.splitlines() if line.startswith('# ')), 'Agent Continue Engineering Blog')
            blog_md = markdown.Markdown(extensions=['fenced_code', 'tables', 'toc'],
                                        extension_configs={'toc': {'toc_depth': '2-3'}})
            blog_html = blog_md.convert(blog_raw)
            opening, ending = project_blog_aids('agent-continue-blog', available_blog_pages=available_blog_pages)
            blog_html = blog_html.replace('</h1>', '</h1>' + opening, 1) + ending
            blog_html = blog_html.replace('<table>', '<div class="reading-table" role="region" aria-label="Scrollable comparison table" tabindex="0"><p class="table-hint">Table · scroll horizontally if needed</p><table>')
            blog_html = blog_html.replace('</table>', '</table></div>')
            (output / 'agent-continue-blog.html').write_text(
                render_page(
                    blog_title, blog_html, section='AGENT CONTINUE', outline=blog_md.toc,
                    public_release=public_release, has_portfolio=True, has_rag_guide=has_rag_guide,
                    stylesheet_href=stylesheet_href, demo_script_href=demo_ref,
                    has_agent_continue=has_agent_continue,
                    back_href='agent-continue.html', back_label='Agent Continue showcase →',
                    active_nav='agent-continue',
                    breadcrumb_items=[('Home', 'index.html'), ('Agent Continue', 'agent-continue.html'), ('Engineering Blog', None)],
                    docs_tree_html=project_docs_tree('agent-continue-blog'),
                ), encoding='utf-8')
        project_crumb_labels = {key: label for label, _, key in PROJECT_BLOG_LINKS}
        for pb_source in project_blog_sources:
            pb_raw = pb_source.read_text(encoding='utf-8')
            if pb_raw.startswith('---\n'):
                pb_parts = pb_raw.split('---\n', 2)
                if len(pb_parts) != 3:
                    raise ValueError(f'Unclosed front matter in {pb_source.name}')
                pb_raw = pb_parts[2]
            pb_title = next((line[2:] for line in pb_raw.splitlines() if line.startswith('# ')), pb_source.stem)
            pb_crumb = project_crumb_labels.get(pb_source.stem, pb_title)
            pb_md = markdown.Markdown(extensions=['fenced_code', 'tables', 'toc'],
                                      extension_configs={'toc': {'toc_depth': '2-3'}})
            pb_html = pb_md.convert(pb_raw)
            opening, ending = project_blog_aids(pb_source.stem, available_blog_pages=available_blog_pages)
            pb_html = pb_html.replace('</h1>', '</h1>' + opening, 1) + ending
            pb_html = pb_html.replace('<table>', '<div class="reading-table" role="region" aria-label="Scrollable data table" tabindex="0"><p class="table-hint">Table · scroll horizontally if needed</p><table>')
            pb_html = pb_html.replace('</table>', '</table></div>')
            (output / f'{pb_source.stem}.html').write_text(
                render_page(
                    pb_title, pb_html, section='DEEP DIVE', outline=pb_md.toc,
                    public_release=public_release, has_portfolio=True, has_rag_guide=has_rag_guide,
                    stylesheet_href=stylesheet_href, demo_script_href=demo_ref,
                    has_agent_continue=has_agent_continue,
                    back_href='blog.html', back_label='Series index →',
                    active_nav='blog',
                    breadcrumb_items=[('Home', 'index.html'), ('Blog', 'blog.html'), (pb_crumb, None)],
                    docs_tree_html=project_docs_tree(pb_source.stem),
                ), encoding='utf-8')
        blog_docs_tree = (
            render_docs_tree(
                current_key='blog', path_prefix='', has_notebook=has_rag_notebook,
                has_systems_lab=has_systems_lab,
                available_project_blogs=available_blog_pages,
            )
            if has_rag_guide else ''
        )
        blog_hub_html = render_page('Engineering blog', intro,
            public_release=public_release, has_portfolio=True, has_rag_guide=has_rag_guide,
            stylesheet_href=stylesheet_href, demo_script_href=demo_ref,
            has_agent_continue=has_agent_continue, active_nav='blog',
            breadcrumb_items=[('Home', 'index.html'), ('Blog', None)],
            docs_tree_html=blog_docs_tree, canonical_href='https://1235357.github.io/blog.html' if public_release else '')
        (output / 'blog.html').write_text(blog_hub_html, encoding='utf-8')
        journal_hub_html = render_page('Engineering blog', intro,
            public_release=public_release, has_portfolio=True, has_rag_guide=has_rag_guide,
            stylesheet_href=stylesheet_href, demo_script_href=demo_ref,
            has_agent_continue=has_agent_continue, active_nav='blog',
            breadcrumb_items=[('Home', 'index.html'), ('Blog', None)],
            docs_tree_html=blog_docs_tree, canonical_href='https://1235357.github.io/blog.html' if public_release else 'blog.html')
        (output / 'journal.html').write_text(journal_hub_html, encoding='utf-8')
        write_project_pages(
            output,
            public_release=public_release,
            stylesheet_href=stylesheet_href,
            demo_script_href=demo_ref,
            has_rag_guide=has_rag_guide,
            has_agent_continue_blog=has_agent_continue_blog,
            available_blog_pages=available_blog_pages,
        )
    else:
        (output / 'index.html').write_text(render_page('Engineering notes', intro, public_release=public_release,
            stylesheet_href=stylesheet_href), encoding='utf-8')
    if has_rag_guide:
        guide_script = ('../' + demo_ref) if (has_portfolio and demo_ref) else ''
        guide_docs_tree = render_docs_tree(
            current_key='rag-guide', path_prefix='../', has_notebook=has_rag_notebook,
            has_systems_lab=has_systems_lab,
            available_project_blogs=(available_blog_pages if has_portfolio else None),
        )
        guide_crumbs = (
            [('Home', '../index.html'), ('Blog', '../blog.html'), ('RAG Field Guide', None)]
            if has_portfolio else None
        )
        (output / 'browser-rag' / 'index.html').write_text(render_page(
            'A field guide to retrieval-augmented generation',
            render_guide(public_release=public_release, has_notebook=has_rag_notebook, has_triad_figure=has_triad_figure),
            section='RAG',
            public_release=public_release, has_portfolio=has_portfolio, has_rag_guide=True,
            stylesheet_href='../' + stylesheet_href, path_prefix='../', page_class='rag-index-page',
            demo_script_href=guide_script, has_agent_continue=has_agent_continue,
            active_nav=('rag-guide' if has_portfolio else ''),
            breadcrumb_items=guide_crumbs, docs_tree_html=guide_docs_tree), encoding='utf-8')
        inspector = output / 'browser-rag' / 'inspector.html'
        inspector_html = inspector.read_text(encoding='utf-8')
        notebook_nav = '<a href="notebook.html" target="_top">Jupyter Notebook</a>' if has_rag_notebook else ''
        blog_nav = '<a href="../blog.html" target="_top">Blog</a>' if has_portfolio else ''
        inspector_html = inspector_html.replace(
            '<nav class="lab-navigation" aria-label="Project navigation">',
            '<nav class="lab-navigation" aria-label="Project navigation"><a href="index.html" target="_top">Reading guide</a>' + notebook_nav + blog_nav, 1)
        inspector.write_text(inspector_html, encoding='utf-8')
    (output / 'style.css').write_text(guard_path(root / 'style.css', root).read_text(encoding='utf-8'), encoding='utf-8')
    return len({f'{stem}.html' for stem in links_by_stem} | available_blog_pages)


def copy_portrait_assets(root, output):
    """Publish only the reviewed portrait and notice, never an asset directory."""
    from site_portrait_assets import PORTRAIT_FILES
    for name, pin in PORTRAIT_FILES.items():
        copy_verified_asset(root / 'assets' / 'portrait' / name,
                            output / 'assets' / 'portrait' / name,
                            pin['bytes'], pin['sha256'], root, f'Portrait: {name}')


def copy_typography_assets(root, output):
    """Copy only the named font and OFL notice; synthetic sites may omit them."""
    from site_typography_assets import TYPOGRAPHY_FILES
    source = guard_path(root / 'assets' / 'typography', root)
    if not source.exists():
        return
    for name, pin in TYPOGRAPHY_FILES.items():
        copy_verified_asset(source / name, output / 'assets' / 'typography' / name,
                            pin['bytes'], pin['sha256'], root, f'UI typography: {name}')


def copy_browser_assets(root, output, *, public_release=False):
    """Named runtime modules and pinned parser resources; not a general npm copy."""
    browser = guard_path(root / 'browser-rag', root)
    if not browser.exists():
        return
    # Pure-controller-only sites do not yet have a runtime entry point.
    if not (browser / 'inspector.html').exists():
        if public_release:
            raise ValueError('Public browser inspector is missing')
        return
    registry = json.loads(guard_path(browser / 'pdf-assets.json', root).read_text(encoding='utf-8'))
    package = guard_path(browser / 'node_modules' / 'pdfjs-dist', root)
    installed = json.loads(guard_path(package / 'package.json', root).read_text(encoding='utf-8'))
    if installed.get('version') != registry.get('version') or registry.get('version') != '6.4.299':
        raise ValueError('PDF.js package version mismatch')
    expected_modules = {'build/pdf.mjs', 'build/pdf.worker.mjs'}
    if set(registry.get('moduleHashes', {})) != expected_modules:
        raise ValueError('PDF.js module hash registry is incomplete')
    target = output / 'browser-rag'
    target.mkdir()

    def copy(source, destination):
        guard_path(source, root)
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, destination)

    for name in ('inspector.html', 'inspector.css', 'lab-presentation.js', 'pdf-entry.mjs', 'notebook-navigation.mjs', 'pdf-app.mjs', 'pdf-session.mjs', 'status-projection.mjs', 'record-pane-lifecycle.mjs', 'query-inspection-binding.mjs',
                 'pdf-source.mjs', 'protocol.mjs', 'runtime-failure-contract.mjs', 'item-window.mjs', 'chunking.mjs',
                 'compute-source.mjs', 'compute.worker.mjs', 'embedding-contract.mjs',
                 'embedding-runtime.mjs', 'embedding-source.mjs', 'embedding.worker.mjs',
                 'retrieval.mjs', 'retrieval-inspection.mjs', 'retrieval-inspection-view.mjs',
                 'bm25-retrieval.mjs', 'sample-financial-pdf.mjs',
                 'query-source.mjs', 'query.worker.mjs', 'worker-console.mjs',
                 'context-contract.mjs', 'context-view.mjs', 'generation-view.mjs', 'bounded-text-view.mjs', 'complete-record-disclosure.mjs',
                 'pdf-assets.json'):
        copy(browser / name, target / name)
    # A newly deployed entry selects its matching presentation and CSS bodies.
    inspector_entry = target / 'inspector.html'
    inspector_markup = inspector_entry.read_text(encoding='utf-8')
    presentation_reference = 'src="lab-presentation.js"'
    if public_release and inspector_markup.count(presentation_reference) != 1:
        raise ValueError('Public inspector presentation reference differs from template')
    if inspector_markup.count(presentation_reference) == 1:
        presentation_body = (target / 'lab-presentation.js').read_bytes().replace(b'\r\n', b'\n')
        presentation_version = hashlib.sha256(presentation_body).hexdigest()[:16]
        inspector_markup = inspector_markup.replace(presentation_reference,
            f'src="lab-presentation.js?v={presentation_version}"')
    css_reference = 'href="inspector.css"'
    if public_release and inspector_markup.count(css_reference) != 1:
        raise ValueError('Public inspector stylesheet reference differs from template')
    if inspector_markup.count(css_reference) == 1:
        css_body = (target / 'inspector.css').read_bytes().replace(b'\r\n', b'\n')
        css_version = hashlib.sha256(css_body).hexdigest()[:16]
        inspector_markup = inspector_markup.replace(css_reference,
            f'href="inspector.css?v={css_version}"')
    inspector_entry.write_text(inspector_markup, encoding='utf-8')
    for name, expected_hash in registry['moduleHashes'].items():
        source = guard_path(package / name, root)
        copy_verified_asset(source, target / 'vendor' / name, source.stat().st_size,
                            expected_hash, root, f'PDF.js module: {name}')
    copy(package / 'LICENSE', target / 'vendor' / 'LICENSE')
    # Only runtime-resource suffixes and their license notices in these named
    # package directories. Never ship the npm tree, logs, fixtures or .env files.
    groups = {'cmaps': {'.bcmap'}, 'standard_fonts': {'.pfb', '.ttf'},
              'wasm': {'.wasm', '.js'}, 'iccs': {'.icc'}}
    for directory, suffixes in groups.items():
        source_dir = guard_path(package / directory, root)
        if not source_dir.exists():
            continue
        for source in source_dir.iterdir():
            guard_path(source, root)
            if source.is_file() and (source.suffix in suffixes or source.name.startswith('LICENSE')):
                copy(source, target / 'vendor' / directory / source.name)
    copy_embedding_assets(browser, target, root)
    if (guard_path(browser / 'verified-stream.mjs', root).exists()
            or guard_path(browser / 'verified-cache.mjs', root).exists()):
        copy_stream_assets(browser, target, root)
    if (guard_path(browser / 'notebook.html', root)).is_file():
        for name in ('notebook.html', 'notebook.css', 'notebook-corpus.mjs', 'notebook-engine.mjs', 'notebook-app.mjs'):
            copy(browser / name, target / name)
        notebook_entry = target / 'notebook.html'
        notebook_markup = notebook_entry.read_text(encoding='utf-8')
        nb_css_ref = 'href="notebook.css"'
        if notebook_markup.count(nb_css_ref) == 1:
            nb_css_body = (target / 'notebook.css').read_bytes().replace(b'\r\n', b'\n')
            nb_css_version = hashlib.sha256(nb_css_body).hexdigest()[:16]
            notebook_markup = notebook_markup.replace(nb_css_ref, f'href="notebook.css?v={nb_css_version}"')
        nb_pres_ref = 'src="lab-presentation.js"'
        if notebook_markup.count(nb_pres_ref) == 1:
            nb_pres_body = (target / 'lab-presentation.js').read_bytes().replace(b'\r\n', b'\n')
            nb_pres_version = hashlib.sha256(nb_pres_body).hexdigest()[:16]
            notebook_markup = notebook_markup.replace(nb_pres_ref, f'src="lab-presentation.js?v={nb_pres_version}"')
        notebook_entry.write_text(notebook_markup, encoding='utf-8')
    if (guard_path(browser / 'systems-lab.html', root)).is_file():
        for name in ('systems-lab.html', 'systems-lab.css', 'systems-lab.mjs'):
            if (guard_path(browser / name, root)).is_file():
                copy(browser / name, target / name)
        sl_entry = target / 'systems-lab.html'
        sl_markup = sl_entry.read_text(encoding='utf-8')
        sl_css_ref = 'href="systems-lab.css"'
        if sl_markup.count(sl_css_ref) == 1 and (target / 'systems-lab.css').is_file():
            sl_css_body = (target / 'systems-lab.css').read_bytes().replace(b'\r\n', b'\n')
            sl_css_version = hashlib.sha256(sl_css_body).hexdigest()[:16]
            sl_markup = sl_markup.replace(sl_css_ref, f'href="systems-lab.css?v={sl_css_version}"')
        sl_entry.write_text(sl_markup, encoding='utf-8')
    if public_release:
        copy_public_generation_assets(browser, target, root)


def copy_public_generation_assets(browser, target, root):
    """Explicit production closure; diagnostics/receipts never choose assets."""
    for name in release.PUBLIC_MODULES:
        source = guard_path(browser / name, root)
        destination = guard_path(target / name, root)
        shutil.copyfile(source, destination)
    entry = target / 'inspector.html'
    markup = entry.read_text(encoding='utf-8')
    ordinary = '<script type="module" src="pdf-entry.mjs"></script>'
    if markup.count(ordinary) != 1:
        raise ValueError('Public inspector entry differs from the reviewed template')
    markup = markup.replace(ordinary, '<script type="module" src="pdf-public-entry.mjs"></script>')
    markup = markup.replace('LOCAL DRAFT · CONTEXT NOT GENERATED', 'BROWSER LAB · CONTEXT NOT GENERATED')
    markup = markup.replace('<p class="eyebrow">PAIRED QWEN / EXPLICIT ACTION</p>',
        '<p class="eyebrow">PAIRED QWEN / EXPLICIT ACTION</p><p class="hint">'
        '<a href="notices/QWEN-MODEL-CARD.txt" target="_blank" rel="noopener noreferrer" '
        'aria-label="Pinned conversion model card (opens in a new tab)">Pinned conversion model card</a> · '
        '<a href="notices/QWEN-LICENSE.txt" target="_blank" rel="noopener noreferrer" '
        'aria-label="Upstream model license (opens in a new tab)">Upstream model license</a> · '
        '<a href="notices/QWEN-ATTRIBUTION.txt" target="_blank" rel="noopener noreferrer" '
        'aria-label="Source attribution (opens in a new tab)">Source attribution</a></p>')
    entry.write_text(markup, encoding='utf-8')
    registry_path = guard_path(browser / 'acceptance/generator-probe-assets.json', root)
    with registry_path.open('rb') as registry_stream:
        registry_bytes = registry_stream.read(32769)
    if len(registry_bytes) > 32768:
        raise ValueError('Public generator registry exceeds its byte limit')
    registry = json.loads(registry_bytes)
    if type(registry) is not dict or type(registry.get('schemaVersion')) is not int or registry != release.qwen_registry():
        raise ValueError('Public generator registry differs from fixed pins')
    # The two profiles share exactly one paired runtime; do not duplicate it.
    for name, pin in release.RUNTIME_FILES.items():
        actual = file_fingerprint(guard_path(target / 'vendor/transformers' / name, root))
        if actual != (pin['bytes'], pin['sha256']):
            raise ValueError(f'Shared public runtime differs from pins: {name}')
    cache = browser / '.model-cache' / release.QWEN_REVISION
    for name, pin in release.QWEN_MODEL_FILES.items():
        copy_verified_asset(cache / name, target / 'models' / release.QWEN_REVISION / release.QWEN_MODEL_ID / name,
                            pin['bytes'], pin['sha256'], root, f'Qwen model: {name}')
    for name, pin in release.QWEN_NOTICE_FILES.items():
        copy_verified_asset(cache / pin['cacheName'], target / 'notices' / name,
                            pin['bytes'], pin['sha256'], root, f'Qwen notice: {name}')
    sources = '\n'.join(f'{name}: {pin["url"]}' for name, pin in release.QWEN_NOTICE_FILES.items())
    (target / 'notices/QWEN-ATTRIBUTION.txt').write_text(
        f'Qwen2.5-0.5B-Instruct ONNX q4\nConversion: {release.QWEN_MODEL_ID} @ {release.QWEN_REVISION}\n'
        'Base model: Qwen/Qwen2.5-0.5B-Instruct. Upstream Apache-2.0 license included unchanged.\n'
        'The conversion model card is preserved separately; it identifies its base model.\n' + sources + '\n', encoding='utf-8')
    (target / 'acceptance').mkdir()
    (target / 'acceptance/generator-probe-assets.json').write_bytes(registry_bytes)
    shutil.copyfile(guard_path(root / 'LICENSE', root), target.parent / 'SITE-LICENSE.txt')


def copy_stream_assets(browser, target, root):
    """Deliver the optional cache, verifier and pinned same-origin hash graph."""
    browser = guard_path(browser, root)
    target = guard_path(target, root)
    verifier = guard_path(browser / 'verified-stream.mjs', root)
    if not verifier.is_file():
        raise ValueError('Stream verifier is missing or not a file')
    cache = guard_path(browser / 'verified-cache.mjs', root)
    cache_destination = None
    if cache.exists():
        if not cache.is_file():
            raise ValueError('Cache module is not a file')
        cache_destination = guard_path(target / 'verified-cache.mjs', root)
    registry_path = guard_path(browser / 'noble-assets.json', root)
    registry_bytes = registry_path.read_bytes()
    registry = json.loads(registry_bytes)
    identity = {'schemaVersion': 1, 'package': '@noble/hashes', 'version': '2.4.0'}
    if not isinstance(registry, dict) or set(registry) != set(identity) | {'files'}:
        raise ValueError('Stream registry keys are incomplete or unexpected')
    if type(registry['schemaVersion']) is not int or any(
            registry[key] != value for key, value in identity.items()):
        raise ValueError('Stream registry identity or version mismatch')
    vendor = browser / 'vendor' / 'noble-hashes'
    # Registry metadata contains pins only: it cannot choose source paths.
    sources = {
        'sha2.js': vendor / 'sha2.js',
        '_md.js': vendor / '_md.js',
        '_u64.js': vendor / '_u64.js',
        'utils.js': vendor / 'utils.js',
        'LICENSE': vendor / 'LICENSE',
    }
    files = registry['files']
    if not isinstance(files, dict) or set(files) != set(sources):
        raise ValueError('Stream files registry keys are incomplete or unexpected')
    for name, source in sources.items():
        entry = files[name]
        if (not isinstance(entry, dict) or set(entry) != {'bytes', 'sha256'}
                or type(entry['bytes']) is not int or entry['bytes'] <= 0
                or not isinstance(entry['sha256'], str)
                or re.fullmatch(r'[0-9a-f]{64}', entry['sha256']) is None):
            raise ValueError(f'Stream asset metadata is invalid: {name}')
        copy_verified_asset(source, target / 'vendor' / 'noble-hashes' / name,
                            entry['bytes'], entry['sha256'], root,
                            f'Stream asset: {name}')
    destination = guard_path(target / 'verified-stream.mjs', root)
    shutil.copyfile(verifier, destination)
    guard_path(target / 'noble-assets.json', root).write_bytes(registry_bytes)
    if cache_destination is not None:
        shutil.copyfile(cache, cache_destination)


def copy_embedding_assets(browser, target, root):
    """Verify and deliver only the pinned same-origin embedding asset allowlist."""
    registry_path = guard_path(browser / 'embedding-assets.json', root)
    if not registry_path.exists():
        return  # Keep synthetic PDF-only builds independent of model assets.
    registry_bytes = registry_path.read_bytes()
    registry = json.loads(registry_bytes)
    identity = {
        'schemaVersion': 1,
        'modelId': 'Xenova/all-MiniLM-L6-v2',
        'revision': '751bff37182d3f1213fa05d7196b954e230abad9',
        'libraryVersion': '3.8.1',
        'ortVersion': '1.22.0-dev.20250409-89f8206ba4',
    }
    if not isinstance(registry, dict) or set(registry) != set(identity) | {
            'modelFiles', 'runtimeFiles', 'noticeFiles'}:
        raise ValueError('Embedding registry keys are incomplete or unexpected')
    if type(registry['schemaVersion']) is not int or any(
            registry[key] != value for key, value in identity.items()):
        raise ValueError('Embedding registry identity or version mismatch')
    transformers = browser / 'node_modules' / '@huggingface' / 'transformers'
    for package, version in ((transformers, identity['libraryVersion']),
                             (browser / 'node_modules' / 'onnxruntime-web', identity['ortVersion'])):
        installed = json.loads(guard_path(package / 'package.json', root).read_bytes())
        if not isinstance(installed, dict) or installed.get('version') != version:
            raise ValueError(f'Embedding package version mismatch: {package.name}')
    models = browser / '.model-cache' / identity['revision']
    model_names = ('config.json', 'tokenizer.json', 'tokenizer_config.json',
                   'special_tokens_map.json', 'onnx/model.onnx')
    runtime_names = ('transformers.min.js', 'ort-wasm-simd-threaded.jsep.mjs',
                     'ort-wasm-simd-threaded.jsep.wasm')
    # Source locations are authored here, never accepted from registry metadata.
    notice_sources = {
        'TRANSFORMERS-LICENSE.txt': transformers / 'LICENSE',
        'JINJA-LICENSE.txt': browser / 'node_modules' / '@huggingface' / 'jinja' / 'LICENSE',
        'FLATBUFFERS-LICENSE.txt': browser / 'node_modules' / 'flatbuffers' / 'LICENSE',
        'LONG-LICENSE.txt': browser / 'node_modules' / 'long' / 'LICENSE',
        'PLATFORM-LICENSE.txt': browser / 'node_modules' / 'platform' / 'LICENSE',
        'PROTOBUFJS-LICENSE.txt': browser / 'node_modules' / 'protobufjs' / 'LICENSE',
        'MODEL-CARD.txt': models / 'README.md',
        'ONNXRUNTIME-LICENSE.txt': browser / 'notices' / 'ONNXRUNTIME-LICENSE.txt',
        'ONNXRUNTIME-ThirdPartyNotices.txt': browser / 'notices' / 'ONNXRUNTIME-ThirdPartyNotices.txt',
        'ATTRIBUTION.txt': browser / 'notices' / 'ATTRIBUTION.txt',
    }
    groups = (
        ('modelFiles', {name: models / name for name in model_names},
         target / 'models' / identity['revision'] / identity['modelId']),
        ('runtimeFiles', {name: transformers / 'dist' / name for name in runtime_names},
         target / 'vendor' / 'transformers'),
        ('noticeFiles', notice_sources, target / 'notices'),
    )
    for group, sources, destination in groups:
        metadata = registry[group]
        if not isinstance(metadata, dict) or set(metadata) != set(sources):
            raise ValueError(f'Embedding {group} registry keys are incomplete or unexpected')
        for name, source in sources.items():
            entry = metadata[name]
            if (not isinstance(entry, dict) or set(entry) != {'bytes', 'sha256'}
                    or type(entry['bytes']) is not int or entry['bytes'] <= 0
                    or not isinstance(entry['sha256'], str)
                    or re.fullmatch(r'[0-9a-fA-F]{64}', entry['sha256']) is None):
                raise ValueError(f'Embedding asset metadata is invalid: {group}/{name}')
            source = guard_path(source, root)
            if not source.is_file():
                raise ValueError(f'Embedding asset missing: {group}/{name}')
            copy_verified_asset(source, destination / name, entry['bytes'], entry['sha256'],
                                root, f'Embedding asset: {group}/{name}')
    (target / 'embedding-assets.json').write_bytes(registry_bytes)


def build(*, public_release=False):
    if type(public_release) is not bool:
        raise ValueError('Invalid public build profile')
    root = ROOT.absolute()
    if root == root.parent or root != root.resolve():
        raise ValueError(f'Build root must be an explicit real directory: {root}')
    guard_path(root, root)
    output = guard_path(root / 'dist', root)
    recovery_root = guard_path(root / '.build-recovery', root)
    stage = Path(tempfile.mkdtemp(prefix='.dist-stage-', dir=root))
    stage_identity = (stage.stat().st_dev, stage.stat().st_ino)
    recovery = None
    try:
        count = render_site(root, stage, public_release=True) if public_release else render_site(root, stage)
        if public_release:
            (stage / '.nojekyll').write_bytes(b'')
            if sum(value[0] for value in manifest(stage, root).values() if value is not None) >= PUBLIC_SITE_MAX_BYTES:
                raise ValueError('Public site reaches the 1 GB artifact budget')
        validate_local_references(stage)
        if output.exists():
            if not output.is_dir():
                raise ValueError(f'Build output is not a directory: {output}')
            if manifest(stage, root) == manifest(output, root):
                print(f'Unchanged: {count} article(s) and index in {output}')
                return {'status': 'unchanged', 'output_path': output, 'recovery_path': None}
            recovery_root.mkdir(exist_ok=True)
            stamp = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')
            recovery = guard_path(recovery_root / f'{stamp}-{uuid.uuid4().hex}', root)
            if recovery.exists():
                raise FileExistsError(f'Recovery collision: {recovery}')
            output.rename(recovery)
        try:
            stage.rename(output)
        except OSError as promotion_error:
            if recovery is not None:
                try:
                    recovery.rename(output)
                except OSError as rollback_error:
                    raise OSError(f'Promotion failed; restore also failed. Previous output retained at '
                                  f'{recovery}; promotion: {promotion_error}; restore: {rollback_error}') from rollback_error
            raise
        print(f'Built {count} article(s) and index in {output}')
        if recovery is not None:
            print(f'Previous output retained at {recovery}')
        return {'status': 'built', 'output_path': output, 'recovery_path': recovery}
    finally:
        # Only remove this invocation's disposable staging directory, never dist.
        if stage.exists():
            guard_path(stage, root)
            if stage.parent != root or not stage.name.startswith('.dist-stage-'):
                raise ValueError(f'Refusing unexpected stage cleanup: {stage}')
            if (stage.stat().st_dev, stage.stat().st_ino) != stage_identity:
                raise ValueError(f'Refusing replaced stage cleanup: {stage}')
            for path in stage.rglob('*'):
                guard_path(path, root)  # Refuse links/junctions without reading file contents.
            shutil.rmtree(stage)


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--public', action='store_true', help='Build the explicit same-origin public generation/lookup profile')
    arguments = parser.parse_args()
    build(public_release=arguments.public)
