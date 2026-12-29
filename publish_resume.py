"""Publish a small résumé alongside stable case links. The book ships independently."""
import json
import hashlib
import re
from html import escape
from case_copy import CASES, revise
from diagram_archive import CASE_DRAWINGS, publish_drawings
from visual_resume import WORK, BOOK, PAPER_VARIANT_BUTTON, home, related, masthead
from project_paths import AGENT_CONTINUE_RELEASE, WEFLOW_SEARCH_URL

ALIASES = {
    'spartina-studio': 'projects/spartina-studio.html',
    'osef-video': 'projects/osef-video-evidence.html',
    'sky-spartina-studio': 'projects/spartina-studio.html',
    'sky-osef-video': 'projects/osef-video-evidence.html',
    'sky-osef-video-evidence': 'projects/osef-video-evidence.html',
    'sky-llava-gi': 'projects/llava-gi.html',
    'sky-newspulse-cs310': 'projects/newspulse-cs310.html',
    'sky-43': 'https://1235357.github.io/agent-delivery-handbook/notes/blog-osef-video-evidence.html',
    'sky-44': 'https://1235357.github.io/agent-delivery-handbook/notes/blog-osef-02-benchmark-audit.html',
    'sky-45': 'https://1235357.github.io/agent-delivery-handbook/notes/blog-osef-03-reference-sensitivity.html',
    'sky-46': 'https://1235357.github.io/agent-delivery-handbook/notes/blog-llava-gi.html',
    'sky-47': 'https://1235357.github.io/agent-delivery-handbook/notes/blog-llava-gi-02-question-through-inference.html',
    'sky-48': 'https://1235357.github.io/agent-delivery-handbook/notes/blog-newspulse-cs310.html',
    'sky-49': 'https://1235357.github.io/agent-delivery-handbook/notes/blog-newspulse-02-keep-the-run-together.html',
    'sky-50': 'https://1235357.github.io/agent-delivery-handbook/notes/blog-academic-writing-skill.html',
    'sky-51': 'https://1235357.github.io/agent-delivery-handbook/notes/blog-academic-writing-02-sentence-count.html',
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
        if work.brief == 'zebra-techdocs':
            extra_cta = '<a href="https://zebra-techdocs-practicum.vercel.app/">Open the live Zebra report ↗</a><a href="https://chromewebstore.google.com/detail/techdocs-research-harness/fkjggallnfglobmgnmcjhhpbabpcdnbp">Chrome Web Store ↗</a>'
        elif work.brief == 'weflow-harness':
            assets = ('<link rel="stylesheet" href="../grass.css">'
                      '<script defer src="../grass.js"></script>')
            text = text.replace('</head>', assets + '</head>', 1)
            extra_cta = (
                '<a href="#deployment-replay">Replay a dropped connection ↓</a>'
                f'<a href="{WEFLOW_SEARCH_URL}">Search as a client or salesperson ↗</a>'
            )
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
    return text.replace('<span>Engineering notes.</span>', '').replace(f'{AGENT_CONTINUE_RELEASE} Releases', 'Releases')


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
    'osef-inference': ('blog-osef-video-evidence#osef-paper-fig3', 'Compare recordings', 'Locate the sequence', 'Check the predicted steps'),
    'llava-gi': ('blog-llava-gi#llava-gi-lora-pipeline-figure', 'Pair an image and a question', 'Generate an answer', 'Match it to the question'),
}


READABLE_SEQUENCES = {
    'browser-operation': (
        ('Search in the first PDF', 'The browser tags each request with the document it belongs to. Search PDF A, then open PDF B.'),
        ('A reply arrives for A', 'The result still carries the identity of PDF A. The reader now shows B.'),
        ('Keep B on screen', 'The browser discards the late reply. A newer reply for B still has to match the active request.'),
    ),
    'two-lifecycles': (
        ('Prepare the report', 'The server reads the PDF and saves short passages along with their page numbers.'),
        ('Save a search index', 'It turns each passage into a list of numbers and saves those lists so the next question can reuse them.'),
        ('Ask a question', 'The server encodes the question, looks up nearby passages in the index and checks whether any score is high enough.'),
    ),
    'browser-native': (
        ('Open a PDF', 'The file goes to a reader in this tab. A page with only a scanned image may yield no text.'),
        ('Keep the page number', 'The browser breaks the text into passages. Each one keeps a reference to the page it came from.'),
        ('Search the passages', 'The browser builds the search index locally. A reader can jump back from a result to the source page.'),
    ),
    'llava-gi': (
        ('Keep the question with the image', 'Two rows can use the same frame. A question about the object and one about its location need different answers.'),
        ('Generate one response', 'The model receives the image and a text prompt. The words it produces belong to this particular request.'),
        ('Match the response to its row', 'Check the question ID before comparing the response with a reference. A matching image alone cannot identify the question.'),
    ),
    'osef-inference': (
        ('Start with the whole plan', 'A recipe describes several actions in order. Two recordings can contain some of the same actions.'),
        ('Find a likely stretch of video', 'Compare candidate segments against the ordered steps. A single familiar action may occur more than once.'),
        ('Check what the clip covers', 'A clip can have the right name and still start too late. Compare the predicted interval with the reference timestamps.'),
    ),
    'reader-owned-rag': (
        ('Read a local report', 'Choose a PDF that contains selectable text. Each passage retains a page number.'),
        ('Look at the first results', 'Does the top passage mention the right year and line item? A high similarity score can hide a mismatch.'),
        ('Read the draft against the page', 'If you enable local generation, compare each number in the draft with its row, column and unit in the PDF.'),
    ),
    'structured-income-selection': (
        ('Find the end date', 'Quarterly and year-to-date columns can end on the same day.'),
        ('Read the duration', 'Match the requested number of months before moving down the column to net income.'),
        ('Keep the unit', 'The number needs the scale printed above the table. A table in millions and a table in dollars give the same digits different meanings.'),
    ),
    'corpus-startup': (
        ('Which files belong together?', 'The settings name a group of source files and the index built from them.'),
        ('Check the version', 'If someone replaces a report but leaves an old index, search results can point back to the wrong text.'),
        ('Allow or stop startup', 'The server checks the declared inputs before serving queries. A mismatch calls for a matching set of files.'),
    ),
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


# Short introductions for readers opening an exported diagram directly. The
# underlying technical drawing and its revision history remain available.
FIGURE_GUIDES = {
    'two-lifecycles': ('When does the server read the report?', 'The Python service can answer many questions from one saved index. Follow the report through indexing, then follow a question through search.'),
    'browser-native': ('An early design for reading a PDF in the browser', 'This drawing records the original proposal. The PDF lab shows which steps run in the browser today.'),
    'browser-operation': ('Which reply belongs on screen?', 'Start a search in one PDF, then switch to another. The first search can finish last. Only the reply for the current document belongs on screen.'),
    'corpus-startup': ('When is the search index ready?', 'The server checks whether the index belongs to the files it was asked to serve. A mismatch stops startup.'),
    'owned-generation': ('What happens when you cancel a draft?', 'The worker may still have a reply in flight. Follow the request ID to see which draft the page can display.'),
    'reader-owned-rag': ('From one local PDF to a cited answer', 'Find the page where the browser reads the text. Then follow a passage through search and into the draft.'),
    'structured-income-selection': ('Which quarter does the number describe?', 'Two figures can share a date and cover different periods. Check the column heading before you use either figure.'),
    'table-cell-selection': ('One date, two income figures', 'A three-month total and a six-month total end on the same day. The row label alone cannot tell them apart.'),
    'osef-inference': ('Which clip supports the plan?', 'The model returns one segment for the whole sequence. Follow the evidence that overlapping clips contribute to that choice.'),
    'llava-gi': ('Which question did the model answer?', 'One frame can appear beside several questions. Follow a single image and question through the model, then match the reply to the original pair.'),
}


def diagram_navigation(text, slug, *, exported=True):
    """Keep a project return, its original note and a short path back home."""
    title, intro = FIGURE_GUIDES[slug] if exported else ('', '')
    if exported:
        nav = re.search(r'<nav class="sp-ecosystem-bar[^"]*"[^>]*>.*?</nav>', text, re.S)
        page, fragment = DRAWING_PATHS[slug][0].split('#')
        note = f'{BOOK}{page}.html#{fragment}'
    else:
        nav = re.search(r'<div class="standalone-primary">.*?</nav>\s*</div>', text, re.S)
        note = BOOK + ('blog-ac-03-l1-l6-recovery.html' if slug == 'agent-continue-architecture'
                       else 'blog-zebra-02-versioned-triage.html')
    if not nav:
        raise ValueError('Missing diagram header for ' + slug)
    project = re.search(r'href="(\.\./projects/[\w-]+\.html)"', nav[0])
    if not project:
        raise ValueError('Missing project return for ' + slug)
    lab = re.search(r'href="(\.\./browser-rag/(?:notebook|inspector)\.html)"', nav[0])
    action = ''
    if lab:
        label = 'PDF lab' if 'inspector' in lab[1] else 'Notebook'
        action = f'<a href="{lab[1]}" target="_top">{label}</a>'
    elif not exported:
        product = ('https://spartina-technology.github.io/agent-continue/' if slug == 'agent-continue-architecture'
                   else 'https://1235357.github.io/zebra-public-site-archive/')
        label = 'Product guide' if slug == 'agent-continue-architecture' else 'Case archive'
        action = f'<a href="{product}" target="_top">{label}</a>'
    bar = (
        '<nav class="portfolio-bar no-print" aria-label="Portfolio navigation">'
        '<a class="author" href="../index.html" target="_top" aria-label="Zhentong (Tony) Ye · Portfolio home">'
        '<img src="../assets/portrait/zhentong-ye.jpg" width="32" height="32" alt="">'
        '<span>Zhentong <i>(Tony)</i> Ye</span></a>'
        '<div class="scene-links">'
        f'<a href="{project[1]}" target="_top">← Project</a>'
        '<a href="../index.html#universe" target="_top">Map</a>'
        f'{action}<a href="{note}" target="_top">Read the note ↗</a>'
        '</div></nav>'
    )
    if not exported:
        return text.replace(nav[0], bar, 1)
    text = text.replace(nav[0], '', 1)
    text = re.sub(r'(<body\b[^>]*>)', lambda m: m[0] + bar, text, count=1)
    text = re.sub(r'<title>.*?</title>', lambda _: '<title>' + escape(title) + ' · Tony Ye</title>', text, count=1)
    text = re.sub(r'<p class="subtitle">.*?</p>', '', text, count=1, flags=re.S)
    heading = '<h1>' + escape(title) + '</h1>'
    text = re.sub(r'<h1>.*?</h1>', lambda _: heading, text, count=1, flags=re.S)
    return re.sub(
        r'</h1>\s*</div>', lambda m: m[0] + '<p class="subtitle">' + escape(intro) + '</p>', text, count=1)


def drawing_surface(text, slug):
    text = diagram_navigation(text, slug)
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
        '<label class="scene-zoom no-print"><input type="checkbox" aria-controls="original-scene">'
        '<span>Enlarge diagram for scrolling</span></label>'
    )
    text = re.sub(r'(</h1>\s*</div>(?:\s*<p class="subtitle">.*?</p>)?)',
                  lambda match: match[0] + guide + files, text, count=1, flags=re.S)
    text = text.replace('<div class="diagram-container"', '<div id="original-scene" class="diagram-container" tabindex="0" role="region" aria-label="Interactive diagram"', 1)
    return text.replace('</head>', '<link rel="stylesheet" href="../drawing.css"></head>', 1)


def reading_surface(text, filename, prefix):
    """Keep lab controls and runtime markup intact while aligning standalone pages."""
    variant_script = f'<script src="{prefix}paper-variant.js"></script>' if filename in {'index.html', 'inspector.html', 'notebook.html', 'systems-lab.html'} else ''
    sheets = variant_script + ''.join(f'<link rel="stylesheet" href="{prefix}{name}.css">' for name in ('paper', 'lab'))
    if '</head>' in text:
        text = text.replace('</head>', sheets + '</head>', 1)
    else:
        text = text.replace('<body ', sheets + '<body ', 1)
    if filename == 'index.html':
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
    if filename == 'index.html':
        text = text.replace('<span>Engineering notes.</span>', '')
    return text


def compose(root, stage, guard_path):
    def install(source, name):
        guard_path(stage / name, root).write_bytes(guard_path(root / source, root).read_bytes())

    for name in (
        'newsreader-normal.woff2', 'newsreader-italic.woff2', 'Newsreader-OFL.txt',
        'paper.css', 'paper-variant.js', 'lab.css', 'drawing.css',
        'inter.woff2', 'Inter-OFL.txt',
        'grass.css', 'grass.js', 'grass.svg', 'grass.excalidraw',
        'resume.css', 'resume.js', 'case.css', 'case-cosmos.js', 'peek.css',
        'rough.js', 'rough-license.txt',
        'sky.js', 'sky-dynamics.js', 'sky.css', 'sky-index.js', 'universe-graph.js',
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
        if lab:
            s = reading_surface(s, path.name, '../')
        archify = path.parent == stage / 'figures' and path.name.endswith('.archify.html')
        explorer = path.parent == stage / 'figures' and path.stem in {
            'agent-continue-architecture', 'forge-docs-workflow'
        }
        if explorer:
            s = diagram_navigation(s, path.stem, exported=False)
            s = s.replace('</head>', '<link rel="stylesheet" href="../drawing.css"></head>', 1)
        if archify:
            s = drawing_surface(s, path.name.removesuffix('.archify.html'))
        if path == stage / 'figures' / 'sources.html':
            if 'paper.css' in versions:
                s = s.replace('href="../paper.css"', f'href="../paper.css?v={versions["paper.css"]}"', 1)
            if 'paper-variant.js' in versions:
                s = s.replace('src="../paper-variant.js"', f'src="../paper-variant.js?v={versions["paper-variant.js"]}"', 1)
        if archify or explorer or path == index or path.parent == stage / 'projects' or lab:
            s = re.sub(r'((?:data-sketch|data-peek-thumb|src|href)="(?:\.\./)?)([\w.-]+)"', version, s)
        s = re.sub(r'href="((?:\.\./)*)([\w-]+\.html)([?#][^"]*)?"', new_link, s)
        path.write_text(s.replace('>Blog</a>', '>Engineering notes ↗</a>'), encoding='utf8')

    # Keep old application bookmarks usable without publishing the retired case or its assets.
    guard_path(stage / 'projects' / 'wku-ecommerce-agent.html', root).write_text(
        bridge('../index.html#projects', 'Selected work'), encoding='utf8',
    )
    # The deployment example now lives inside the one public Harness case.
    guard_path(stage / 'projects' / 'grass.html', root).write_text(
        bridge('weflow-harness.html#deployment-replay', 'WeFlow Harness · Deployment replay'),
        encoding='utf8',
    )
