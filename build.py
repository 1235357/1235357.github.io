"""Local static build. No network, publication or credential access."""
from pathlib import Path
from html import escape
from html.parser import HTMLParser
from urllib.parse import urlsplit, unquote
from datetime import date, datetime, timezone
from itertools import zip_longest
import stat
import shutil
import tempfile
import time
import uuid
import re
import markdown
import json
import hashlib
import browser_release_assets as release
from portfolio import render_home
from agent_continue_pages import render_agent_continue_showcase, render_agent_continue_home, render_agent_continue_privacy
from project_pages import BRAND_MARK_HTML, render_main_navigation, write_project_pages
from readable_architecture import render_reading_map, render_calculation_reading
from visual_architecture import render_owned_graph
from visual_flows import render_flow, calculation_spec
from visual_exports import write_exports
from visual_lifecycle import render_lifecycle
from visual_sequences import render_sequence
from rag_reading import (
    render_cross_project_links, render_evidence_routes, CHAPTERS, PROJECT_BLOG_LINKS,
    chapter_aids, guide_teaser, project_blog_aids, render_docs_tree, render_guide,
    build_gitbook_reader_manifest, render_xgr_home_strip, render_xgr_reading_chrome,
)
from atlas import render_atlas_page, render_atlas_stage, render_project_picker
from project_paths import CHAPTER_SEARCH_TERMS, GITBOOK_PARTS, PART_BY_PROJECT_ID, PROJECT_PATHS, RETRIEVAL_APPLICATIONS

ROOT = Path(__file__).resolve().parent
FILE_BLOCK_BYTES = 1024 * 1024
PUBLIC_SITE_MAX_BYTES = 1_000_000_000


def wrap_reading_tables(html, *, aria_label='Scrollable data table'):
    """Wrap only plain markdown <table>...</table> blocks so classed tables stay tag-balanced."""
    return re.sub(
        r'<table>(.*?)</table>',
        lambda m: (
            f'<div class="reading-table" role="region" aria-label="{aria_label}" tabindex="0">'
            f'<p class="table-hint">Table · scroll horizontally if needed</p>'
            f'<table>{m.group(1)}</table></div>'
        ),
        html,
        flags=re.DOTALL,
    )


def render_page(title, content, *, section='SERIES', outline='', public_release=False, has_portfolio=False,
                stylesheet_href='style.css', path_prefix='', page_class='', demo_script_href='',
                back_href=None, back_label='Series index →',
                active_nav='', breadcrumb_items=None, docs_tree_html='', canonical_href=''):
    desktop_outline_block = (
        f'<aside class="reading-toc" aria-label="On this page"><p class="docs-outline-heading">On this page</p>'
        f'<nav aria-label="Article sections">{outline}</nav></aside>'
        if outline else ''
    )
    if outline or docs_tree_html:
        mobile_outline = (
            '<details class="mobile-outline"><summary>On this page'
            '<span class="mobile-outline-location" data-reading-location hidden></span></summary>'
            f'<nav aria-label="Article sections (mobile)">{outline}</nav></details>'
            if outline else ''
        )
        mobile_tree = docs_tree_html.replace('name="reading-project"', 'name="mobile-reading-project"')
        mobile_projects = (
            f'<details class="mobile-project-nav"><summary>Project chapters</summary>{mobile_tree}</details>'
            if mobile_tree else ''
        )
        mobile_reading_nav = f'<div class="mobile-reading-nav">{mobile_outline}{mobile_projects}</div>'
        if '</h1>' in content:
            content = content.replace('</h1>', '</h1>' + mobile_reading_nav, 1)
        else:
            content = mobile_reading_nav + content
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
    reading_navigation = (
        render_main_navigation(path_prefix=path_prefix, current=active_nav)
        if has_portfolio else f'<nav aria-label="Main navigation"><a href="{series_url}">Engineering Blogs</a></nav>'
    )
    footer_html = (
        '© 2026 Zhentong Ye · '
        '<a href="https://github.com/1235357/1235357.github.io">Source</a> · '
        f'<a href="{path_prefix}SITE-LICENSE.txt">Site license</a> · '
        'Engineering notes'
        if public_release else
        'Local preview · Engineering notes'
    )
    resolved_script = ''
    if demo_script_href:
        resolved_script = demo_script_href if (not path_prefix or demo_script_href.startswith(path_prefix)) else path_prefix + demo_script_href
    script_tag = f'<script type="module" src="{escape(resolved_script, quote=True)}"></script>' if resolved_script else ''
    canonical_tag = f'<link rel="canonical" href="{escape(canonical_href, quote=True)}">' if canonical_href else ''
    return f'''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="light">
<meta name="theme-color" content="#fbfaf8">
{canonical_tag}<title>{escape(title)} — Zhentong Ye</title><link rel="stylesheet" href="{escape(stylesheet_href, quote=True)}">
<body class="reading-page {escape(page_class, quote=True)}" data-reading-section="{escape(section, quote=True)}"><a class="skip-link" href="#main-content">Skip to content</a>
<header class="site-header"><a class="wordmark" href="{path_prefix}index.html">{BRAND_MARK_HTML}<span class="wordmark-text">ZHENTONG YE <span>/ ENGINEERING NOTES</span></span></a>
{reading_navigation}</header>
<main id="main-content" tabindex="-1"><aside class="reading-sidebar"><div class="docs-aside-head"><p>Topics</p>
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


def validate_no_escaped_html_links(output):
    """Reject literal escaped anchor tags in emitted HTML prose (outside pre/code/script/style)."""
    ignore = re.compile(r'<(pre|code|script|style)\b[^>]*>.*?</\1>', re.IGNORECASE | re.DOTALL)
    escaped_anchor = re.compile(r'&lt;a\b|&lt;/a&gt;', re.IGNORECASE)
    for path in sorted(output.rglob('*.html')):
        stripped = ignore.sub('', path.read_text(encoding='utf-8'))
        match = escaped_anchor.search(stripped)
        if match:
            raise ValueError(f'Escaped HTML link found in {path.relative_to(output)}: {match.group(0)}')


def read_article_source(source):
    raw = source.read_text(encoding='utf-8')
    if not raw.startswith('---\n'):
        return raw, None, None, ()
    end = raw.find('\n---\n', 3)
    if end == -1:
        raise ValueError(f'Unclosed front matter in {source.name}')
    header, body = raw[4:end], raw[end + 5:]
    dates = {}
    for match in re.finditer(
        r"""^(?P<key>created|updated):[ \t]*(?P<quote>['"]?)(?P<date>[0-9]{4}-[0-9]{2}-[0-9]{2})(?P=quote)[ \t]*$""",
        header, re.MULTILINE,
    ):
        try:
            dates[match['key']] = date.fromisoformat(match['date'])
        except ValueError:
            continue
    # This site uses plain one-line items in the front matter's top-level tags list.
    tags_block = re.search(r'^tags:[ \t]*\n((?:[ \t]+-[ \t]+[^\n]+\n?)+)', header, re.MULTILINE)
    tags = tuple(re.findall(r'^[ \t]+-[ \t]+(.+)$', tags_block[1], re.MULTILINE)) if tags_block else ()
    return body, dates.get('created'), dates.get('updated'), tags


def render_site(root, output, *, public_release=False):
    profile_path = root / 'portfolio.json'
    has_portfolio = profile_path.is_file()
    copy_browser_assets(root, output, public_release=public_release)
    copy_typography_assets(root, output)
    tokens_src = root / 'tokens' / 'sunlit-paper.json'
    if tokens_src.is_file():
        tokens_dst = output / 'tokens' / 'sunlit-paper.json'
        tokens_dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(guard_path(tokens_src, root), guard_path(tokens_dst, root))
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
        if figure.is_file() and (figure.suffix in {'.drawio', '.puml', '.svg', '.png', '.excalidraw'}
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
    has_rag_notebook = (output / 'browser-rag' / 'notebook.html').is_file()
    has_systems_lab = (output / 'browser-rag' / 'systems-lab.html').is_file()
    blog_source = root / 'agent-continue-blog.md'
    has_agent_continue_blog = has_portfolio and blog_source.is_file()
    agent_blog = read_article_source(guard_path(blog_source, root)) if has_agent_continue_blog else None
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
    article_dates = {}
    latest_dates = {}
    article_tags = {}
    published_articles = available_blog_pages | {
        f'{source.stem}.html' for source in (root / 'articles').glob('*.md')
    }
    reader_manifest = build_gitbook_reader_manifest(published_articles) if has_portfolio else None
    page_titles = {}
    project_blog_content = {}
    if agent_blog:
        _, created, updated, article_tags[blog_source.stem] = agent_blog
        if created:
            article_dates[blog_source.stem] = created
        if updated or created:
            latest_dates[blog_source.stem] = updated or created
    for source in project_blog_sources:
        article, created, updated, article_tags[source.stem] = read_article_source(guard_path(source, root))
        project_blog_content[source.stem] = article
        if created:
            article_dates[source.stem] = created
        if updated or created:
            latest_dates[source.stem] = updated or created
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
        '09-structured-data-rag': 'What should you check when a table calculation returns a result for the wrong year?',
        '10-production-scalability': 'Which stage limits ingestion, and what work does a cache actually let the service skip?',
        'qwen-serving-cutover': 'How do you verify the loaded model and latency during a local inference cutover?',
    }
    for source in sorted(guard_path(root / 'articles', root).glob('*.md')):
        guard_path(source, root)
        raw, created, updated, article_tags[source.stem] = read_article_source(source)
        if created:
            article_dates[source.stem] = created
        if updated or created:
            latest_dates[source.stem] = updated or created
        title = next((line[2:] for line in raw.splitlines() if line.startswith('# ')), None)
        if title is None:
            raise ValueError(f'Missing title heading in {source.name}')
        page_titles[source.stem] = title
        renderer = markdown.Markdown(extensions=['fenced_code', 'tables', 'attr_list', 'toc'],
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
            related = render_cross_project_links(source.stem, published_articles)
            xgr_top, xgr_cta = render_xgr_reading_chrome(source.stem, reader_manifest) if has_portfolio else ('', '')
            # Tables keep all cells and can be reached and scrolled by keyboard.
            html = wrap_reading_tables(html, aria_label='Scrollable data table')
            html = html.replace('</h1>', '</h1>' + opening + xgr_top, 1) + xgr_cta + related + ending
        elif has_portfolio and source.stem == 'qwen-serving-cutover':
            opening, ending = project_blog_aids(source.stem, available_blog_pages=available_blog_pages)
            xgr_top, xgr_cta = render_xgr_reading_chrome(source.stem, reader_manifest)
            html = wrap_reading_tables(html, aria_label='Scrollable data table')
            html = html.replace('</h1>', '</h1>' + opening + xgr_top, 1) + xgr_cta + ending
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
                                              has_portfolio=has_portfolio,
                                              stylesheet_href=stylesheet_href, demo_script_href=demo_script_href,
                                              active_nav='notes',
                                              breadcrumb_items=article_crumbs,
                                              docs_tree_html=article_docs_tree), encoding='utf-8')
        question = reader_questions.get(source.stem)
        description = f'<p class="series-summary">{escape(question)}</p>' if question else ''
        item_html = f'<li><a href="{escape(name)}">{escape(title)}</a>{description}</li>'
        links.append(item_html)
        links_by_stem[source.stem] = item_html
    featured = ''
    if (output / '07-operational-receipts.html').is_file():
        lab_blurb = (
            'Load a local PDF to trace chunks, vectors, source spans, optional Qwen drafts, and table-cell lookups.'
            if public_release else
            'Load a local PDF to trace chunks, tokens, vectors, and exact UTF-16 source spans.'
        )
        featured = f'''<section class="featured-project" aria-label="Financial RAG project">
<p class="project-kicker">PART I · FINANCIAL RAG</p>
<h2>Ask a document. Inspect the evidence.</h2>
<p>Trace a financial query from PDF spans through retrieval to an explicit refusal gate, alongside a standalone Python API contract.</p>
<div class="project-variants">
<div><h3>Browser lab</h3><p>{lab_blurb}</p><a href="browser-rag/inspector.html">Open the lab →</a></div>
<div><h3>Service contract</h3><p>Authenticated Python queries bind request IDs and separate semantic refusals from transport errors.</p><a href="07-operational-receipts.html#an-enterprise-caller-needs-failure-semantics">Read the API decisions →</a></div>
</div>
<a href="07-operational-receipts.html">Read the execution-contract chapter →</a>
</section>'''
    reading_path = ''
    if all((output / name).is_file() for name in (
        '01-two-lifecycles.html', '04-preserve-evidence-before-embedding.html',
        '03-ranking-is-not-confidence.html', '05-generation-is-not-verification.html',
        '06-evaluation-labels-before-scores.html', '08-source-bound-startup.html',
        'browser-rag/inspector.html',
    )):
        reading_path = (
        '<p>New to RAG? Follow Part I: '
        '<a href="01-two-lifecycles.html">two lifecycles</a> → '
        '<a href="04-preserve-evidence-before-embedding.html">source spans</a> → '
        '<a href="03-ranking-is-not-confidence.html">ranking</a> → '
        '<a href="05-generation-is-not-verification.html">generation</a> → '
        '<a href="06-evaluation-labels-before-scores.html">evaluation</a>, then try the '
        '<a href="browser-rag/inspector.html">browser lab</a> or '
        '<a href="08-source-bound-startup.html">service startup</a>.</p>')
    systems_teaser = (
        '<section class="guide-teaser blog-crosslink" aria-label="Architecture briefs">'
        '<p class="reading-kicker">PROJECT BRIEFS</p>'
        '<h2>System diagrams</h2>'
        '<p>Inspect subsystem contracts and Draw.io/SVG diagrams for '
        '<a href="projects/financial-rag.html">Financial RAG</a>, '
        '<a href="projects/weflow-harness.html">WeFlow-Harness</a>, '
        '<a href="projects/agent-continue.html">Agent Continue</a>, '
        '<a href="projects/heterogeneous-systems.html">Heterogeneous Strata Serving</a>, '
        '<a href="projects/zebra-techdocs.html">Forge × Zebra</a>, '
        '<a href="projects/debate-engine.html">DebateEngine</a>, and '
        '<a href="projects/osef-video-evidence.html">OSEF v3</a>.</p>'
        '<a class="reading-button" href="projects/heterogeneous-systems.html">Read the systems case study</a></section>'
        if has_portfolio else ''
    )
    notebook_card = (
        '<div class="journal-lab-card"><h3>Interactive 8-Cell Jupyter RAG Notebook</h3>'
        '<p>Run 64 documents through table-safe chunking, 64-d vs 384-d vectors, Hybrid RRF, SQL tables, claim checks, and 48-query eval.</p>'
        '<a class="reading-button" href="browser-rag/notebook.html">Launch Jupyter RAG Notebook →</a></div>'
        if has_rag_notebook else ''
    )
    has_triad_figure = (output / 'figures' / '00-rag-vs-finetuning-longcontext.svg').is_file()
    labs_track = (
        '<section class="journal-track" id="track-labs" aria-labelledby="track-labs-title">'
        '<p class="reading-kicker">LIVE BROWSER LABS</p>'
        '<h2 id="track-labs-title">Browser experiments</h2>'
        + (
            '<ul><li><a href="browser-rag/systems-lab.html">Systems lab</a> '
            '— RBAC search, MoE VRAM math, SHA-256 draft locks, and OSEF pooling.</li>'
            '<li><a href="browser-rag/notebook.html">8-Cell RAG notebook</a> '
            '— chunking, Hybrid RRF, SQL tables, and 48-query evaluation.</li>'
            '<li><a href="browser-rag/notebook.html?collection=project_sources#cell-retrieval">'
            'Project-notes retrieval sandbox</a> — search notes linked straight to code and sources.</li></ul>'
            if has_systems_lab and has_rag_notebook else notebook_card
        )
        + (
            '<details class="architecture-overview"><summary>Open the Financial RAG lab and service paths</summary>'
            + featured + '</details>' if featured else ''
        )
        + '</section>'
    ) if (featured or notebook_card or has_rag_guide) else ''

    all_atlas_pages = {f'{stem}.html' for stem in links_by_stem} | available_blog_pages
    projects_by_id = {project['id']: project for project in PROJECT_PATHS}
    has_inspector = (output / 'browser-rag' / 'inspector.html').is_file()

    def _valid_part_href(href):
        if href.startswith(('http://', 'https://')):
            return True
        target = href.split('#', 1)[0]
        if target.startswith('projects/'):
            return has_portfolio
        if target == 'browser-rag/notebook.html':
            return has_rag_notebook
        if target == 'browser-rag/inspector.html':
            return has_inspector
        if target == 'browser-rag/systems-lab.html':
            return has_systems_lab
        if target.startswith('figures/'):
            return (output / target).is_file()
        return target in all_atlas_pages

    gitbook_cards = []
    if has_portfolio:
        for part in GITBOOK_PARTS:
            part_chapters = [
                (project['short'], slug, label, href, summary)
                for pid in part['project_ids']
                if pid in projects_by_id
                for project in (projects_by_id[pid],)
                for slug, label, href, summary in project['chapters']
                if href in all_atlas_pages
            ]
            if not part_chapters:
                continue
            proj_links = [
                f'<a href="{escape(href, quote=True)}">{escape(name)}</a>'
                for name, href in part['projects'] if _valid_part_href(href)
            ]
            lab_links = [
                f'<a href="{escape(href, quote=True)}">{escape(name)}</a>'
                for name, href in part['labs'] if _valid_part_href(href)
            ]
            note_count = len(part_chapters)
            lab_tag = f' + {len(lab_links)} lab{"s" if len(lab_links) != 1 else ""}' if lab_links else ''
            start_href = part_chapters[0][3]
            start_label = part_chapters[0][2]
            chapter_items = ''.join(
                f'<li><a href="{escape(href, quote=True)}">{escape(label)} →</a>'
                f'<span>{escape(summary)}</span></li>'
                for _, _, label, href, summary in part_chapters
            )
            embedded_line = (
                f'<p class="blog-post-summary"><strong>Projects:</strong> {" · ".join(proj_links)}'
                + (f' · <strong>Labs:</strong> {" · ".join(lab_links)}' if lab_links else '')
                + '</p>'
            ) if (proj_links or lab_links) else ''
            gitbook_cards.append(
                f'<section class="journal-pillar" id="{escape(part["id"], quote=True)}" '
                f'style="border-top-color:{escape(part["color"], quote=True)}">'
                f'<p class="reading-kicker">{escape(part["numeral"].upper())} · {note_count} NOTES{escape(lab_tag.upper())}</p>'
                f'<h3><a href="{escape(start_href, quote=True)}">{escape(part["title"])}</a></h3>'
                f'<p class="blog-post-summary">{escape(part["summary"])}</p>'
                f'{embedded_line}'
                f'<details class="docs-path-more"><summary>Browse {note_count} articles</summary>'
                f'<ul class="atlas-card-list">{chapter_items}</ul></details>'
                '</section>'
            )
    gitbook_parts_section = (
        '<section class="journal-track" id="gitbook-parts" aria-labelledby="gitbook-parts-title">'
        '<p class="reading-kicker">BROWSE BY TOPIC</p>'
        '<h2 id="gitbook-parts-title">What are you working on?</h2>'
        '<p>Choose a topic to open its first article.</p>'
        f'<div class="journal-pillar-grid">{"".join(gitbook_cards)}</div>'
        '</section>'
    ) if gitbook_cards else ''

    catalog_by_project = [
        [
            (href, project['catalog_category'],
             (f'{PART_BY_PROJECT_ID[project["id"]]["numeral"]} · {project["short"]}'
              if project['id'] in PART_BY_PROJECT_ID else project['short']),
             label, summary, project['color'],
             ' '.join((project['label'], label, summary, slug, CHAPTER_SEARCH_TERMS.get(slug, ''),
                       PART_BY_PROJECT_ID[project['id']]['title'] if project['id'] in PART_BY_PROJECT_ID else '',
                       *article_tags.get(slug, ()))),
             project['id'], article_dates.get(slug), slug in RETRIEVAL_APPLICATIONS
             or project['catalog_category'] == 'rag-series')
            for slug, label, href, summary in project['chapters']
            if href in all_atlas_pages
        ]
        for project in PROJECT_PATHS
    ] if has_portfolio else []
    # Show an entry from every project before returning to each project's next chapter.
    catalog_entries = [card for round_cards in zip_longest(*catalog_by_project)
                       for card in round_cards if card is not None]

    blog_catalog_section = ''
    if catalog_entries:
        cat_counts = {
            'all': len(catalog_entries),
            'retrieval-evidence': sum(item[-1] for item in catalog_entries),
            'rag-series': sum(1 for item in catalog_entries if item[1] == 'rag-series'),
            'agents-mcp': sum(1 for item in catalog_entries if item[1] == 'agents-mcp'),
            'eval-systems': sum(1 for item in catalog_entries if item[1] == 'eval-systems'),
            'multimodal-vision': sum(1 for item in catalog_entries if item[1] == 'multimodal-vision'),
        }
        pills_html = (
            f'<button type="button" class="blog-filter-pill" data-filter="all" aria-pressed="true">All <span class="blog-filter-count">({cat_counts["all"]})</span></button>'
            f'<button type="button" class="blog-filter-pill" data-filter="retrieval-evidence" aria-pressed="false">Retrieval &amp; evidence <span class="blog-filter-count">({cat_counts["retrieval-evidence"]})</span></button>'
            f'<button type="button" class="blog-filter-pill" data-filter="rag-series" aria-pressed="false">Document RAG <span class="blog-filter-count">({cat_counts["rag-series"]})</span></button>'
            f'<button type="button" class="blog-filter-pill" data-filter="agents-mcp" aria-pressed="false">Agents &amp; MCP <span class="blog-filter-count">({cat_counts["agents-mcp"]})</span></button>'
            f'<button type="button" class="blog-filter-pill" data-filter="eval-systems" aria-pressed="false">Evaluation &amp; Systems <span class="blog-filter-count">({cat_counts["eval-systems"]})</span></button>'
            f'<button type="button" class="blog-filter-pill" data-filter="multimodal-vision" aria-pressed="false">Multimodal &amp; Vision <span class="blog-filter-count">({cat_counts["multimodal-vision"]})</span></button>'
        )
        cards_html = ''.join(
            f'<article class="blog-post-card" data-blog-category="{escape(cat, quote=True)}" '
            f'data-blog-project="{escape(project_id, quote=True)}" '
            + ('data-blog-retrieval="true" ' if retrieval else '')
            + f'data-blog-search="{escape(search_blob, quote=True)}" style="--post-bar:{escape(bar, quote=True)}">'
            f'<p class="blog-post-kicker">{escape(kicker)}</p>'
            f'<h3><a href="{escape(href, quote=True)}">{escape(headline)}</a></h3>'
            f'<p class="blog-post-summary">{escape(summary)}</p>'
            f'<div class="blog-post-meta"><a href="{escape(href, quote=True)}">Read note →</a>'
            + (f'<time datetime="{created.isoformat()}">Written {created:%b} {created.day}, {created.year}</time>'
               if created else '')
            + '</div></article>'
            for href, cat, kicker, headline, summary, bar, search_blob, project_id, created, retrieval in catalog_entries
        )
        blog_catalog_section = (
            '<section class="journal-track" id="blog-directory" aria-labelledby="blog-directory-title">'
            '<h2 id="blog-directory-title">Search all notes</h2>'
            '<search class="blog-controls" aria-label="Filter and search engineering notes">'
            '<div class="blog-search-wrap">'
            f'<label for="blog-search-input">Search ({len(catalog_entries)} notes)</label>'
            '<input id="blog-search-input" class="blog-search-input" type="search" '
            'placeholder="Try: scoped recall, token accounting, OSEF, or VRAM">'
            '</div>'
            f'<div class="blog-filter-pills" role="group" aria-label="Filter by topic">{pills_html}</div>'
            f'<p id="blog-filter-status" class="blog-filter-status" role="status" aria-live="polite">Showing {len(catalog_entries)} of {len(catalog_entries)} engineering notes.</p>'
            '</search>'
            f'<div class="blog-catalog-grid">{cards_html}</div>'
            '<p id="blog-empty-state" class="blog-empty" hidden>No matching notes found. Clear the filter or choose “All” above.</p>'
            '</section>'
        )

    if blog_catalog_section:
        curriculum_track = (
            '<section class="journal-track" id="track-curriculum" aria-labelledby="track-curriculum-title">'
            '<h2 id="track-curriculum-title">Part I · Document RAG Field Guide</h2>'
            '<p>Work one financial question end to end across span indexing, retrieval, citations, and evaluation.</p>'
            '<a href="browser-rag/index.html#reading-path">Open the five-step reading path →</a>'
            + ('<p id="rag-vs-finetuning-longcontext-figure"><a href="browser-rag/index.html#rag-vs-finetuning-longcontext-figure">'
               'Compare RAG, fine-tuning, and long-context prompting →</a></p>' if has_triad_figure and has_rag_guide else '')
            + '</section>'
        ) if has_rag_guide else ''
        systems_track = (
            '<section class="journal-track" id="track-systems" aria-labelledby="track-systems-title">'
            '<p class="reading-kicker">PROJECT BRIEFS</p>'
            '<h2 id="track-systems-title">Project summaries</h2>'
            + systems_teaser
            + '</section>'
        ) if systems_teaser else ''
    else:
        curriculum_track = '<h2>Choose a question to explore</h2>' + reading_path + '<ol class="series-list">' + ''.join(links) + '</ol>'
        systems_track = ''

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

    project_picker = render_project_picker(all_atlas_pages, latest_dates) if has_portfolio else ''
    evidence_shortcuts, evidence_track = render_evidence_routes(
        all_atlas_pages, heading='Compare the same engineering problem across projects', include_shortcuts=True,
    ) if has_portfolio else ('', '')
    project_track = (
        '<section class="journal-track" id="track-projects" aria-labelledby="track-projects-title">'
        '<h2 id="track-projects-title">Projects</h2>'
        '<p>Start at chapter one or open the latest engineering note.</p>'
        f'{project_picker}</section>'
    ) if project_picker else ''
    xgr_home_strip = render_xgr_home_strip(all_atlas_pages) if (has_portfolio and gitbook_parts_section) else ''
    intro = (
        '<h1>Engineering notes</h1>'
        '<p class="journal-lead">How do you check a citation, recover a lost conversation or tell why a model ran out of memory?</p>'
        + '<nav class="journal-track-nav" aria-label="Explore the library">'
        + ('<a href="#gitbook-parts">Topics</a>' if gitbook_parts_section else '')
        + ('<a href="#track-projects">By project</a>' if project_track else '')
        + ('<a href="#blog-directory">Search all notes</a>' if blog_catalog_section else '')
        + ('<a href="#track-atlas">Project map</a>' if atlas_hub_section else '')
        + ('<a href="#track-labs">Browser labs</a>' if labs_track else '')
        + '</nav>'
        + evidence_shortcuts + xgr_home_strip + gitbook_parts_section + project_track + blog_catalog_section
        + evidence_track + atlas_hub_section + curriculum_track + labs_track + systems_track
    )
    if has_portfolio:
        profile = json.loads(guard_path(profile_path, root).read_text(encoding='utf-8'))
        copy_portrait_assets(root, output)
        demo_script = guard_path(root / 'portfolio-demo.mjs', root)
        script_version = hashlib.sha256(demo_script.read_text(encoding='utf-8').encode('utf-8')).hexdigest()[:16]
        demo_ref = demo_script_href or f'portfolio-demo.mjs?v={script_version}'
        (output / 'index.html').write_text(render_home(profile, public_release=public_release,
            stylesheet_href=stylesheet_href,
            demo_script_href=demo_ref,
            has_agent_continue_blog=has_agent_continue_blog,
            has_systems_lab=has_systems_lab,
            available_blog_pages=available_blog_pages), encoding='utf-8')
        (output / 'atlas.html').write_text(render_atlas_page(
            public_release=public_release,
            stylesheet_href=stylesheet_href,
            demo_script_href=demo_ref,
            has_systems_lab=has_systems_lab,
            available_pages=all_atlas_pages,
        ), encoding='utf-8')
        shutil.copyfile(demo_script, output / 'portfolio-demo.mjs')
        has_arch_figure = (output / 'figures' / 'agent-continue-architecture.html').is_file()
        (output / 'agent-continue.html').write_text(
            render_agent_continue_showcase(
                public_release=public_release, stylesheet_href=stylesheet_href,
                demo_script_href=demo_ref, has_arch_figure=has_arch_figure,
                has_agent_continue_blog=has_agent_continue_blog,
            ), encoding='utf-8')
        ac_dir = output / 'agent-continue'
        ac_dir.mkdir(exist_ok=True)
        (ac_dir / 'index.html').write_text(
            render_agent_continue_home(
                public_release=public_release, stylesheet_href='../' + stylesheet_href,
                demo_script_href='../' + demo_ref,
                has_agent_continue_blog=has_agent_continue_blog,
            ), encoding='utf-8')
        (ac_dir / 'privacy.html').write_text(
            render_agent_continue_privacy(
                public_release=public_release, stylesheet_href='../' + stylesheet_href,
                demo_script_href='../' + demo_ref,
            ), encoding='utf-8')
        project_docs_tree = (
            lambda key: render_docs_tree(
                current_key=key, path_prefix='', has_notebook=has_rag_notebook,
                has_systems_lab=has_systems_lab,
                available_project_blogs=available_blog_pages,
            ) if has_rag_guide else ''
        )
        if has_agent_continue_blog:
            blog_raw, _, _, _ = agent_blog
            blog_title = next((line[2:] for line in blog_raw.splitlines() if line.startswith('# ')), 'Agent Continue Engineering Blog')
            page_titles['agent-continue-blog'] = blog_title
            blog_md = markdown.Markdown(extensions=['fenced_code', 'tables', 'toc'],
                                        extension_configs={'toc': {'toc_depth': '2-3'}})
            blog_html = blog_md.convert(blog_raw)
            opening, ending = project_blog_aids('agent-continue-blog', available_blog_pages=available_blog_pages)
            xgr_top, xgr_cta = render_xgr_reading_chrome('agent-continue-blog', reader_manifest)
            blog_html = wrap_reading_tables(blog_html, aria_label='Scrollable comparison table')
            blog_html = blog_html.replace('</h1>', '</h1>' + opening + xgr_top, 1) + xgr_cta + ending
            (output / 'agent-continue-blog.html').write_text(
                render_page(
                    blog_title, blog_html, section='AGENT CONTINUE', outline=blog_md.toc,
                    public_release=public_release, has_portfolio=True,
                    stylesheet_href=stylesheet_href, demo_script_href=demo_ref,
                    back_href='projects/agent-continue.html', back_label='Agent Continue project →',
                    active_nav='notes',
                    breadcrumb_items=[('Home', 'index.html'), ('Agent Continue', 'projects/agent-continue.html'), ('Engineering Blog', None)],
                    docs_tree_html=project_docs_tree('agent-continue-blog'),
                ), encoding='utf-8')
        project_crumb_labels = {key: label for label, _, key in PROJECT_BLOG_LINKS}
        for pb_source in project_blog_sources:
            pb_raw = project_blog_content[pb_source.stem]
            pb_title = next((line[2:] for line in pb_raw.splitlines() if line.startswith('# ')), pb_source.stem)
            page_titles[pb_source.stem] = pb_title
            pb_crumb = project_crumb_labels.get(pb_source.stem, pb_title)
            pb_md = markdown.Markdown(extensions=['fenced_code', 'tables', 'attr_list', 'toc'],
                                      extension_configs={'toc': {'toc_depth': '2-3'}})
            pb_html = pb_md.convert(pb_raw)
            opening, ending = project_blog_aids(pb_source.stem, available_blog_pages=available_blog_pages)
            related = render_cross_project_links(pb_source.stem, published_articles)
            xgr_top, xgr_cta = render_xgr_reading_chrome(pb_source.stem, reader_manifest)
            pb_html = wrap_reading_tables(pb_html, aria_label='Scrollable data table')
            pb_html = pb_html.replace('</h1>', '</h1>' + opening + xgr_top, 1) + xgr_cta + related + ending
            (output / f'{pb_source.stem}.html').write_text(
                render_page(
                    pb_title, pb_html, section='DEEP DIVE', outline=pb_md.toc,
                    public_release=public_release, has_portfolio=True,
                    stylesheet_href=stylesheet_href, demo_script_href=demo_ref,
                    back_href='blog.html', back_label='Series index →',
                    active_nav='notes',
                    breadcrumb_items=[('Home', 'index.html'), ('Blog', 'blog.html'), (pb_crumb, None)],
                    docs_tree_html=project_docs_tree(pb_source.stem),
                ), encoding='utf-8')
        if reader_manifest:
            for unit in reader_manifest['units']:
                if unit['id'] in page_titles:
                    unit['pageTitle'] = page_titles[unit['id']]
            (output / 'gitbook-reader.json').write_text(
                json.dumps(reader_manifest, ensure_ascii=False, indent=2) + '\n',
                encoding='utf-8',
            )
        blog_docs_tree = (
            render_docs_tree(
                current_key='blog', path_prefix='', has_notebook=has_rag_notebook,
                has_systems_lab=has_systems_lab,
                available_project_blogs=available_blog_pages,
            )
            if has_rag_guide else ''
        )
        blog_hub_html = render_page('Engineering notes', intro,
            public_release=public_release, has_portfolio=True,
            stylesheet_href=stylesheet_href, demo_script_href=demo_ref,
            active_nav='notes',
            breadcrumb_items=[('Home', 'index.html'), ('Engineering Notes', None)],
            docs_tree_html=blog_docs_tree, canonical_href='https://1235357.github.io/blog.html' if public_release else '')
        (output / 'blog.html').write_text(blog_hub_html, encoding='utf-8')
        journal_hub_html = render_page('Engineering notes', intro,
            public_release=public_release, has_portfolio=True,
            stylesheet_href=stylesheet_href, demo_script_href=demo_ref,
            active_nav='notes',
            breadcrumb_items=[('Home', 'index.html'), ('Engineering Notes', None)],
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
            render_guide(public_release=public_release, has_notebook=has_rag_notebook,
                         has_triad_figure=has_triad_figure, available_project_blogs=all_atlas_pages),
            section='RAG',
            public_release=public_release, has_portfolio=has_portfolio,
            stylesheet_href='../' + stylesheet_href, path_prefix='../', page_class='rag-index-page',
            demo_script_href=guide_script, active_nav='labs',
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
        for name in ('notebook.html', 'notebook.css', 'notebook-corpus.mjs', 'notebook-expectations.mjs', 'notebook-engine.mjs', 'notebook-app.mjs'):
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
        # The interactive result list and its renderer must be deployed together.
        for attr, name in [('href', 'systems-lab.css'), ('src', 'systems-lab.mjs')]:
            ref = f'{attr}="{name}"'
            if sl_markup.count(ref) == 1 and (target / name).is_file():
                body = (target / name).read_bytes().replace(b'\r\n', b'\n')
                version = hashlib.sha256(body).hexdigest()[:16]
                sl_markup = sl_markup.replace(ref, f'{attr}="{name}?v={version}"')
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


def _move_tree(source, destination, root):
    """A short-lived Win32 handle may outlive a freshly written build."""
    delays = iter((0.05, 0.1, 0.2, 0.4))
    while True:
        guard_path(source, root)
        guard_path(destination, root)
        if destination.exists():
            raise FileExistsError(f'Will not replace an existing directory: {destination}')
        try:
            source.rename(destination)
            return
        except PermissionError as error:
            if getattr(error, 'winerror', None) not in (5, 32, 33):
                raise
            delay = next(delays, None)
            if delay is None:
                raise
            time.sleep(delay)


def build(*, public_release=False, visual_resume=False):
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
        if visual_resume or (public_release and (root / 'showcase').is_dir()):
            from publish_resume import compose
            compose(root, stage, guard_path)
        if public_release:
            (stage / '.nojekyll').write_bytes(b'')
            if sum(value[0] for value in manifest(stage, root).values() if value is not None) >= PUBLIC_SITE_MAX_BYTES:
                raise ValueError('Public site reaches the 1 GB artifact budget')
        validate_local_references(stage)
        validate_no_escaped_html_links(stage)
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
            _move_tree(output, recovery, root)
        try:
            _move_tree(stage, output, root)
        except OSError as promotion_error:
            if recovery is not None:
                try:
                    _move_tree(recovery, output, root)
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
    build(public_release=arguments.public, visual_resume=True)
