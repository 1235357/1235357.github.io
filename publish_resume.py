"""Publish a small résumé alongside stable case links. The book ships independently."""
import json
import hashlib
import re
from html import escape
from case_copy import CASES, revise
from diagram_archive import CASE_DRAWINGS, publish_drawings
from visual_resume import WORK, BOOK, PAPER_VARIANT_BUTTON, home, related, masthead
from project_paths import WEFLOW_SEARCH_URL

ALIASES = {
    'osef': 'projects/osef-video-evidence.html',
    'llava-gi': 'projects/llava-gi.html',
    'cs496-evidence-agent': 'projects/cs496-support-evidence-gate.html',
    'debate-engine': 'projects/debate-engine.html',
    'reviewreceipt-deepspace': 'projects/debate-engine.html#reviewreceipt-blind',
    'newspulse-cs310-demo': 'projects/newspulse-cs310.html',
    'universal-email-mcp': BOOK + '#part-3',
    'research-english-academic-paper-writing-guide': BOOK + '#part-6',
    'methodology': BOOK, 'methodology-title': BOOK,
    'project-demo': 'browser-rag/notebook.html',
    **{k: 'index.html#projects' for k in ('system-atlas', 'atlas-stage-title', 'atlas-relationships',
                                          'demo-title', 'projects-title', 'personal-title')},
    'background-title': 'index.html#background',
}


def bridge(dest, title):
    suffix = '' if '#' in dest else '+location.search+location.hash'
    return f'''<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="light">
<title>{title}</title><meta name="robots" content="noindex">
<link rel="canonical" href="{dest}">
<script>location.replace({json.dumps(dest)}{suffix})</script>
<noscript><meta http-equiv="refresh" content="0; url={dest}"></noscript>
</head><body><main><a href="{dest}">{title} →</a></main></body></html>'''


def case(text, work):
    assets = (
        '<link rel="stylesheet" href="../paper.css">'
        '<link rel="stylesheet" href="../case.css">'
        '<link rel="stylesheet" href="../peek.css">'
        '<script src="../sky-index.js" defer></script>'
        '<script src="../universe-graph.js" defer></script>'
        '<script src="../resume.js" defer></script>'
        '<script src="../case-cosmos.js" defer></script>'
    )
    text = text.replace('</head>', assets + '</head>', 1)
    text = re.sub(
        r'<header class="site-header portfolio-header">.*?</header>',
        lambda _: masthead('../'),
        text,
        count=1,
        flags=re.S,
    )
    siblings = related(work, '../') if work else '<a class="return" href="../index.html#projects">← Selected work</a>'
    text = re.sub(
        r'<section class="portfolio-section project-brief-nav".*?</section>',
        lambda _: siblings,
        text,
        flags=re.S,
    )
    if work:
        text = re.sub(r'<p class="case-path-link">.*?</p>', '', text, count=1, flags=re.S)
        extra_cta = ''
        if work.brief == 'spartina-studio':
            extra_cta = '<a href="https://studio.spartina.tech/customize">Open live 3D studio ↗</a>'
        elif work.brief == 'osef-video-evidence':
            extra_cta = '<a href="https://arxiv.org/abs/2607.29401v3">arXiv v3 ↗</a>'
        elif work.brief == 'zebra-techdocs':
            extra_cta = '<a href="https://1235357.github.io/zebra-public-site-archive/">Open the case register &amp; report ↗</a>'
        elif work.brief == 'weflow-harness':
            extra_cta = f'<a href="{WEFLOW_SEARCH_URL}">Search as a client or salesperson ↗</a>'
        actions = (
            f'<div class="hero-actions">'
            f'<a class="primary-link" href="../index.html#{work.key}">Interactive example →</a>'
            f'{extra_cta}'
            f'<a href="{work.note_url}">Read my notes ↗</a>'
            f'<details><summary>More links</summary><div>'
        )
        text = re.sub(
            r'<div class="hero-actions">(.*?)</div>',
            lambda m: actions + m[1] + '</div></details></div>',
            text,
            count=1,
            flags=re.S,
        )
        text = re.sub(r'<p class="hero-intro">.*?</p>', '', text, count=1, flags=re.S)
        text = re.sub(
            r'<p class="course-bridge showcase-boundary">.*?</p>',
            lambda _: f'<p class="course-bridge showcase-boundary">{escape(work.role)}</p>',
            text,
            count=1,
            flags=re.S,
        )
    text = re.sub(
        r'<a href="\.\./figures/([\w-]+)\.drawio"[^>]*>Download editable Draw\.io XML →</a>',
        r'<a href="../figures/\1.excalidraw" download="\1.excalidraw">Edit in Excalidraw ↓</a>',
        text,
    )
    return text.replace('<span>Engineering notes.</span>', '').replace('v6.7.0 Releases', 'Releases')


# A short path through each drawing for screens too narrow for a whole sequence.
DRAWING_PATHS = {
    'two-lifecycles': ('01-two-lifecycles#current-architecture', 'Split the report', 'Save the index', 'Search it for each question'),
    'browser-native': ('01-two-lifecycles#browser-architecture', 'Choose a PDF', 'Read each page', 'Build an index in the browser'),
    'browser-operation': ('02-contracts-before-services#browser-operation-contract', 'Start a search', 'Check the reply ID', 'Ignore late replies'),
    'corpus-startup': ('08-source-bound-startup#startup-check', 'Read the settings', 'Match the files to the index', 'Start accepting questions'),
    'structured-income-selection': ('06-evaluation-labels-before-scores#quarterly-source-selection', 'Choose a quarter', 'Match the row and column', 'Read the unit'),
    'table-cell-selection': ('07-operational-receipts#table-cell', 'Find the source table', 'Check the reporting period', 'Trace the value to its cell'),
    'reader-owned-rag': ('07-operational-receipts#reader-owned', 'Read the PDF', 'Find passages', 'Draft an answer in the browser'),
    'owned-generation': ('07-operational-receipts#cancel-in-flight', 'Start a draft', 'Cancel the request', 'Discard its late reply'),
    'osef-inference': ('blog-osef-video-evidence#osef-paper-fig3', 'Compare recordings', 'Locate the action', 'Check the predicted steps'),
    'llava-gi': ('blog-llava-gi#llava-gi-lora-pipeline-figure', 'Pair an image and a question', 'Generate an answer', 'Match it to the question'),
}


READABLE_SEQUENCES = {
    'owned-generation': (
        ('Start a draft', 'The browser gives this request its own worker.'),
        ('Follow the reply', 'The worker sends progress updates. Only one final result can end the request.'),
        ('Check the citations', 'Every cited passage must come from the original input.'),
        ('Cancel a request', 'The browser stops the worker. A late reply can no longer replace the text on screen.'),
    ),
    'table-cell-selection': (
        ('Keep the column headings', 'The same date appears twice. One column covers three months, the other six.'),
        ('Find all four numbers', 'A text search can find all four and still pick the wrong one.'),
        ('Choose the right period', 'Net income was $16,599 million for three months and $31,480 million for six.'),
        ('Leave an ambiguous cell blank', 'If two columns match, the report cannot support a single answer.'),
    ),
}


def drawing_surface(text, slug):
    chapter, *steps = DRAWING_PATHS[slug]
    page, anchor = chapter.split('#')
    items = ''.join(f'<li>{escape(step)}</li>' for step in steps)
    overview = f'<ol>{items}</ol>'
    if slug in READABLE_SEQUENCES:
        stages = []
        for n, (name, explanation) in enumerate(READABLE_SEQUENCES[slug], 1):
            opened = ' open' if n == 1 else ''
            stages.append(
                f'<details name="stage"{opened}><summary>{n} · {escape(name)}</summary>'
                f'<p>{escape(explanation)}</p></details>'
            )
        overview = ''.join(stages)
    guide = (
        f'<div class="compact-route no-print">{overview}'
        f'<a href="{BOOK}{page}.html#{anchor}">Read the illustrated steps ↗</a></div>'
    )
    files = (
        f'<div class="scene-files no-print"><a download href="{slug}.archify.excalidraw">'
        f'Edit in Excalidraw</a> · <a href="sources.html#{slug}">Archived diagrams</a></div>'
    )
    text = re.sub(r'(</h1>\s*</div>(?:\s*<p class="subtitle">.*?</p>)?)',
                  lambda match: match[0] + files, text, count=1, flags=re.S)
    return text.replace('</head>', '<link rel="stylesheet" href="../drawing.css"></head>', 1).replace(
        '<div class="header">', '<div class="header">' + guide, 1
    )


def reading_surface(text, filename, prefix):
    """Keep lab controls and runtime markup intact while aligning standalone pages."""
    variant_script = f'<script src="{prefix}paper-variant.js"></script>' if filename in {'index.html', 'inspector.html', 'notebook.html', 'systems-lab.html'} else ''
    sheets = variant_script + ''.join(f'<link rel="stylesheet" href="{prefix}{name}.css">' for name in ('paper', 'lab'))
    if '</head>' in text:
        text = text.replace('</head>', sheets + '</head>', 1)
    else:
        text = text.replace('<body ', sheets + '<body ', 1)
    if filename in {'index.html', 'agent-continue.html', 'privacy.html'}:
        text = re.sub(
            r'<header class="site-header.*?</header>',
            lambda _: masthead(prefix),
            text,
            count=1,
            flags=re.S,
        )
    elif filename in {'inspector.html', 'notebook.html', 'systems-lab.html'}:
        node, project, label = {
            'notebook.html': ('lab-notebook', 'financial-rag', 'Financial RAG'),
            'systems-lab.html': ('lab-systems', 'weflow-harness', 'WeFlow'),
            'inspector.html': ('lab-inspector', 'browser-rag-evidence-inspector', 'PDF viewer'),
        }[filename]

        def unify_lab_header(m):
            hdr = m.group(0)
            label_m = re.search(r'<span class="brand-name">(.*?)</span>', hdr, re.S)
            raw_name = label_m.group(1).strip() if label_m else ''
            if raw_name.startswith('Zhentong'):
                by_m = re.search(r'<span class="brand-byline">(.*?)</span>', hdr, re.S)
                lab_label = re.sub(r'^/\s*', '', by_m.group(1).strip()) if by_m else ''
            else:
                lab_label = raw_name
            byline = f'<span class="brand-byline">/ {lab_label}</span>' if lab_label else ''
            sig = (
                f'<a class="brand signature" href="{prefix}index.html" target="_top" '
                f'aria-label="Zhentong (Tony) Ye · Portfolio Home">'
                f'<img src="{prefix}assets/portrait/zhentong-ye.jpg" width="32" height="32" alt="">'
                f'<span class="brand-copy"><span class="brand-name">Zhentong <i>(Tony)</i> Ye</span>'
                f'{byline}</span></a>'
            )
            hdr = re.sub(r'^<header(?:\s+class="[^"]*")?>', '<header class="site-header lab-masthead">', hdr, count=1)
            hdr = re.sub(r'<a class="brand".*?</a>', lambda _: sig, hdr, count=1, flags=re.S)
            labs = (
                ('index.html', 'Reading guide'),
                ('notebook.html', 'RAG Notebook'),
                ('systems-lab.html', 'Systems Lab'),
                ('inspector.html', 'WebGPU PDF Lab'),
            )
            lab_links = ''.join(
                f'<a href="{href}" target="_top"' + (' aria-current="page"' if href == filename else '')
                + f'>{text}</a>' for href, text in labs
            )
            navigation = (
                '<nav class="lab-navigation" aria-label="Labs and notes">'
                f'{lab_links}<a href="{BOOK}" target="_top">Engineering notes</a>'
                f'{PAPER_VARIANT_BUTTON}</nav>'
            )
            return re.sub(r'<nav class="lab-navigation".*?</nav>', lambda _: navigation, hdr, count=1, flags=re.S)

        text = re.sub(r'<header(?:\s+class="site-header")?>.*?</header>', unify_lab_header, text, count=1, flags=re.S)

        # Only the visual portfolio adds the comparisons to project pages.
        # Bare project links stay valid in the independent reading-site build.
        if filename == 'systems-lab.html':
            brief = f'href="{prefix}projects/weflow-harness.html'
            text = text.replace(brief + '#decisions-title"', brief + '#sec-verified"')
            for slug in ('heterogeneous-systems', 'osef-video-evidence'):
                href = f'href="{prefix}projects/{slug}.html'
                text = text.replace(href + '"', href + '#sec-compare"')

        # Compact embeds hide the global header. Keep the return path inside
        # the workspace so the same three direct links remain in both views.
        routes = (
            '<nav class="lab-navigation lab-return" aria-label="Portfolio and project">'
            f'<a href="{prefix}index.html" target="_top">← Portfolio home</a>'
            f'<a href="{prefix}projects/{project}.html" target="_top">{label} project</a>'
            f'<a href="{prefix}index.html#sky-{node}" target="_top">Locate on map</a>'
            '</nav>'
        )
        text = re.sub(r'<main\b[^>]*>', lambda m: m[0] + routes, text, count=1)
    if filename == 'agent-continue.html':
        text = text.replace('PART III · AGENT CONTINUE v6.7.0', 'Agent Continue v6.7.0 / Windows and Linux')
    if filename in {'agent-continue.html', 'index.html', 'privacy.html'}:
        text = text.replace('<span>Engineering notes.</span>', '')
    return text


def compose(root, stage, guard_path):
    def install(source, name):
        guard_path(stage / name, root).write_bytes(guard_path(root / source, root).read_bytes())

    for name in (
        'newsreader-normal.woff2', 'newsreader-italic.woff2', 'Newsreader-OFL.txt',
        'paper.css', 'paper-variant.js', 'lab.css', 'drawing.css',
        'inter.woff2', 'Inter-OFL.txt',
        'resume.css', 'resume.js', 'case.css', 'case-cosmos.js', 'peek.css',
        'rough.js', 'rough-license.txt',
        'sky.js', 'sky.css', 'sky-index.js', 'universe-graph.js',
    ):
        install('showcase/' + name, name)
    for stem in ['orbit', *CASES, *(f'{slug}-flow' for slug in CASES)]:
        for ext in ('.svg', '.excalidraw'):
            install('showcase/' + stem + ext, stem + ext)
    install('LICENSE', 'SITE-LICENSE.txt')
    index = guard_path(stage / 'index.html', root)
    extra = ''.join(f'<a hidden id="{k}" data-legacy href="{dest}">{k}</a>' for k, dest in ALIASES.items())
    index.write_text(home().replace('</main>', extra + '</main>'), encoding='utf8')
    registry = guard_path(stage / 'gitbook-reader.json', root)
    units = json.loads(registry.read_text(encoding='utf8'))['units']
    redirects = {u['href']: BOOK + u['href'] for u in units}
    if not all(w.chapter + '.html' in redirects for w in WORK):
        raise ValueError('Each selection needs a chapter')
    registry.write_text(json.dumps({'moved': BOOK, 'urls': redirects}, indent=2), encoding='utf8')
    redirects.update({'blog.html': BOOK, 'journal.html': BOOK, 'atlas.html': 'index.html#projects'})
    by_file = {w.brief + '.html': w for w in WORK}
    versions = {
        p.name: hashlib.sha256(guard_path(p, root).read_bytes()).hexdigest()[:12]
        for p in (root / 'showcase').iterdir()
        if p.suffix in {'.svg', '.css', '.js', '.excalidraw'}
    }

    def version(m):
        name = m[2]
        return m[0] if name not in versions else m[1] + name + '?v=' + versions[name] + '"'

    for filename, dest in redirects.items():
        if not re.fullmatch(r'[\w-]+\.html', filename) or not (stage / filename).is_file():
            raise ValueError(filename)
        guard_path(stage / filename, root).write_text(
            bridge(dest, 'Selected work' if '#' in dest else 'Engineering notes'),
            encoding='utf8',
        )

    def new_link(m):
        previous, filename, extra = m.groups('')
        if filename not in redirects:
            return m[0]
        dest = redirects[filename]
        return 'href="' + (previous + dest if '#' in dest else dest + extra) + '"'

    publish_drawings(root, stage, guard_path, masthead)
    for path in stage.rglob('*.html'):
        if path.parent == stage and path.name in redirects:
            continue
        s = guard_path(path, root).read_text(encoding='utf8')
        if path.parent == stage / 'projects':
            work = by_file.get(path.name)
            s = revise(case(s, work), path.stem, work)
            if path.stem in CASE_DRAWINGS:
                start = '<summary>More links</summary><div>'
                target = CASE_DRAWINGS[path.stem]
                s = s.replace(start, start + f'<a href="../figures/sources.html#{target}">'
                              'Archived diagrams →</a>', 1)
        lab = path.parent == stage / 'browser-rag' and path.name in {
            'index.html', 'systems-lab.html', 'notebook.html', 'inspector.html',
        }
        explorer = path == stage / 'agent-continue.html' or (
            path.parent == stage / 'agent-continue' and path.name in {'index.html', 'privacy.html'}
        )
        if lab or explorer:
            s = reading_surface(s, path.name, '' if path.parent == stage else '../')
        archify = path.parent == stage / 'figures' and path.name.endswith('.archify.html')
        if archify:
            s = drawing_surface(s, path.name.removesuffix('.archify.html'))
        if path == stage / 'figures' / 'sources.html':
            if 'paper.css' in versions:
                s = s.replace('href="../paper.css"', f'href="../paper.css?v={versions["paper.css"]}"', 1)
            if 'paper-variant.js' in versions:
                s = s.replace('src="../paper-variant.js"', f'src="../paper-variant.js?v={versions["paper-variant.js"]}"', 1)
        if archify or path == index or path.parent == stage / 'projects' or lab or explorer:
            s = re.sub(r'((?:data-sketch|data-peek-thumb|src|href)="(?:\.\./)?)([\w.-]+)"', version, s)
        s = re.sub(r'href="((?:\.\./)*)([\w-]+\.html)([?#][^"]*)?"', new_link, s)
        path.write_text(s.replace('>Blog</a>', '>Engineering notes ↗</a>'), encoding='utf8')
