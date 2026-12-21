"""Additive reading aids and 6-Part Embedded Learning Notes GitBook navigation."""
from html import escape

from project_paths import CROSS_PROBLEM_EDGES, GITBOOK_PARTS, PART_BY_PROJECT_ID, PROJECT_PATHS

try:
    from xuexiguan_web_data import XGR_UNIT_DATA, get_unit_reader_data
except ImportError:
    XGR_UNIT_DATA = {}

    def get_unit_reader_data(slug: str):
        return None

# Order is pedagogical, not the original publication numbering.
BEGINNER_PATH = (
    '01-two-lifecycles', '04-preserve-evidence-before-embedding',
    '03-ranking-is-not-confidence', '05-generation-is-not-verification',
    '06-evaluation-labels-before-scores',
)
CHAPTERS = {
    '01-two-lifecycles': ('Prepare once. Ask again.', 'Architecture',
        'Separate offline document indexing from per-question retrieval and verification.',
        (('offline-work-creates-a-reusable-representation', 'Document preparation'),
         ('the-actual-request-contract', 'One new question'))),
    '04-preserve-evidence-before-embedding': ('Keep the source attached.', 'Source evidence',
        'Trace a passage back to its exact page, UTF-16 span, date, row, and unit.',
        (('trace-one-document-through-the-actual-code', 'Follow the source'),
         ('walk-one-chunk-back-to-the-source', 'Inspect a chunk'))),
    '03-ranking-is-not-confidence': ('Read a ranking carefully.', 'Retrieval',
        'Compute cosine and BM25 scores and see why top-k rank does not guarantee factual fit.',
        (('first-understand-the-exact-calculation', 'Calculate a score'),
         ('top-k-is-a-ranking-budget-not-a-quality-guarantee', 'Understand Top K'))),
    '05-generation-is-not-verification': ('Inspect the answer draft.', 'Generation',
        'Trace selected evidence into prompts and separate schema validation from factual support.',
        (('read-the-prompt-as-a-contract-proposal', 'Read the prompt'),
         ('understand-what-the-validator-actually-rejects', 'Check the output'))),
    '06-evaluation-labels-before-scores': ('Decide what counts as correct.', 'Evaluation',
        'Define retrieval and faithfulness rubrics before aggregating scores.',
        (('work-a-retrieval-metric-by-hand', 'Work a small example'),
         ('a-financial-rubric-that-a-reviewer-can-actually-use', 'Check the claim'))),
    '07-operational-receipts': ('Follow a browser operation.', 'Browser lab',
        'Run lexical search and verify which artifacts survive query resets or PDF swaps.',
        (('the-readers-browser-owns-the-work', 'Follow the browser exercise'),
         ('explicit-epoch-cancellation-in-javascript', 'Replay a late result'))),
    '02-contracts-before-services': ('Read the service contract.', 'Python integration',
        'Trace request validation, retrieval, and typed REFUSE vs. transport error responses.',
        (('follow-one-http-request', 'Trace a request'),
         ('failure-is-part-of-the-interface', 'Interpret failures'))),
    '08-source-bound-startup': ('Start with explicit sources.', 'Python integration',
        'Verify corpus digests and config flags before a service accepts traffic.',
        (('decide-what-the-service-will-serve', 'Choose the inputs'),
         ('leaving-a-feature-off-differs-from-configuring-it-incorrectly', 'Check the configuration'))),
    '09-structured-data-rag': ('Integrate structured tables and tools.', 'Structured data & tools',
        'Route table math to SQL tools and catch values pulled from the wrong year.',
        (('the-limits-of-unstructured-chunk-similarity', 'Check the period'),
         ('deterministic-table-and-sql-tool-paths', 'Read the table trace'))),
    '10-production-scalability': ('Scale ingestion, prefix caching, and multi-level caches.', 'Production scalability',
        'Find the ingestion bottleneck and measure which serving stages a cache skips.',
        (('heterogeneous-cpu-gpu-ingestion-pipelines', 'CPU/GPU ingestion'),
         ('prefix-caching-and-multi-level-cache-design', 'Prefix & multi-level caching'))),
}

DOCS_TREE_GROUPS = (
    ('Overview & Labs', (
        ('RAG Field Guide', 'browser-rag/index.html', 'rag-guide'),
        ('Jupyter RAG Notebook', 'browser-rag/notebook.html', 'rag-notebook'),
        ('WebGPU PDF Lab', 'browser-rag/inspector.html', 'rag-lab'),
    )),
    ('Chapters 01–05 · Core Pipeline', (
        ('01 · Two Lifecycles', '01-two-lifecycles.html', '01-two-lifecycles'),
        ('02 · Service Contracts', '02-contracts-before-services.html', '02-contracts-before-services'),
        ('03 · Retrieval & Hybrid Search', '03-ranking-is-not-confidence.html', '03-ranking-is-not-confidence'),
        ('04 · Data Ingestion & Chunking', '04-preserve-evidence-before-embedding.html', '04-preserve-evidence-before-embedding'),
        ('05 · Generation & Citations', '05-generation-is-not-verification.html', '05-generation-is-not-verification'),
    )),
    ('Chapters 06–10 · Eval & Scale', (
        ('06 · Evaluation & Batch Ray', '06-evaluation-labels-before-scores.html', '06-evaluation-labels-before-scores'),
        ('07 · Browser Operational Lab', '07-operational-receipts.html', '07-operational-receipts'),
        ('08 · Source-Bound Startup', '08-source-bound-startup.html', '08-source-bound-startup'),
        ('09 · Structured Data & Tools', '09-structured-data-rag.html', '09-structured-data-rag'),
        ('10 · Production Scalability', '10-production-scalability.html', '10-production-scalability'),
    )),
)

EXAMPLE_THREADS = {
    '01-two-lifecycles': ('Index the filing once; each new year question runs its own query lifecycle.', 'Reusable passages still require per-question verification.'),
    '04-preserve-evidence-before-embedding': ('Keep the 240 value bound to its row, date, unit, and source page.', 'A raw number without table headers loses period meaning.'),
    '03-ranking-is-not-confidence': ('Rank prepared passages against the query with lexical and dense scores.', 'High similarity is a ranking score, not answer certainty.'),
    '05-generation-is-not-verification': ('Pass selected chunks into the prompt to produce a cited draft.', 'A valid citation locates text; it does not prove the year matches.'),
    '06-evaluation-labels-before-scores': ('Check the draft against the source row, period, and unit before scoring.', 'Validate the rubric on unseen financial questions beyond this small table.'),
}

READING_META = {
    '01-two-lifecycles': {
        'read_time': '9 min read',
        'notebook': ('browser-rag/notebook.html#first-search', 'Run the first search'),
    },
    '02-contracts-before-services': {
        'read_time': '8 min read',
        'prereq': ('10-production-scalability.html', 'Ch 10 · Production Scalability'),
        'notebook': ('browser-rag/notebook.html#cell-retrieval', 'Open In [4] Query Pipeline'),
        'takeaways': (
            'Bind every HTTP request to validation, timeouts, and request-ID scoping.',
            'Separate semantic REFUSE responses from transport or runtime failures.',
            'Surface missing dependencies directly instead of fabricating fallback prose.',
        ),
    },
    '03-ranking-is-not-confidence': {
        'read_time': '10 min read',
        'prereq': ('04-preserve-evidence-before-embedding.html', 'Ch 04 · Ingestion & Spans'),
        'notebook': ('browser-rag/notebook.html#cell-retrieval', 'Open In [4] Hybrid Retrieval'),
        'takeaways': (
            'Filter metadata before Top-K scoring so decoy fiscal years cannot outrank targets.',
            'Combine query rewrites/HyDE, BM25 + dense RRF, and cross-encoder reranking.',
            'Treat cosine rank as candidate order, never factual certainty.',
        ),
    },
    '04-preserve-evidence-before-embedding': {
        'read_time': '9 min read',
        'prereq': ('01-two-lifecycles.html', 'Ch 01 · Two Lifecycles'),
        'notebook': ('browser-rag/notebook.html#cell-chunking', 'Open In [2] UTF-16 Chunking'),
        'takeaways': (
            'Preserve UTF-16 offsets and avoid destructive normalization during PDF parsing.',
            'Keep table headers bound inside atomic chunks instead of splitting rows.',
            'Pair tight retrieval chunks with contextual parent metadata headers.',
        ),
    },
    '05-generation-is-not-verification': {
        'read_time': '10 min read',
        'prereq': ('03-ranking-is-not-confidence.html', 'Ch 03 · Retrieval & Rerank'),
        'notebook': ('browser-rag/notebook.html#cell-context', 'Open In [5] Context U-Curve'),
        'takeaways': (
            'Order evidence edges-first ([E1, E3, E5, E4, E2]) to counter lost-in-the-middle drops.',
            'Use strict JSON schemas and citation IDs as locators, not truth proofs.',
            'Run grounded claim self-checks before releasing generated drafts.',
        ),
    },
    '06-evaluation-labels-before-scores': {
        'read_time': '11 min read',
        'prereq': ('05-generation-is-not-verification.html', 'Ch 05 · Generation & Citations'),
        'notebook': ('browser-rag/notebook.html#cell-eval', 'Open In [8] RAG Eval & Quiz'),
        'takeaways': (
            'Measure retriever recall/NDCG separately from generator faithfulness.',
            'Bucket failures across the RAG Triad before tuning prompts.',
            'Run batch LLM judges offline in Ray Data pipelines.',
        ),
    },
    '07-operational-receipts': {
        'read_time': '9 min read',
        'prereq': ('02-contracts-before-services.html', 'Ch 02 · Service Contracts'),
        'notebook': ('browser-rag/inspector.html#lab-workspace', 'Open the Browser Inspector'),
        'takeaways': (
            'Match lexical hits directly to physical PDF pages in the bundled example.',
            'Keep parsed chunks intact when clearing or changing a question.',
            'Drop late worker replies using runtime, document, and operation IDs.',
        ),
    },
    '08-source-bound-startup': {
        'read_time': '7 min read',
        'prereq': ('07-operational-receipts.html', 'Ch 07 · Browser Operational Lab'),
        'notebook': ('browser-rag/notebook.html#cell-corpus', 'Open In [1] Corpus Snapshot'),
        'takeaways': (
            'Verify corpus digests and page bindings before booting the service.',
            'Separate disabled features from broken configuration paths.',
            'Catch one-byte corpus drift deterministically at startup.',
        ),
    },
    '09-structured-data-rag': {
        'read_time': '7 min read',
        'prereq': ('06-evaluation-labels-before-scores.html', 'Ch 06 · Evaluation & Batch Ray'),
        'notebook': ('browser-rag/notebook.html#cell-structured', 'Open In [6] Table Tool'),
        'takeaways': (
            'Compute ratios across all applicable rows rather than top-k fragments.',
            'Verify returned table ID, period, and units before accepting arithmetic.',
            'Guard database tool loops with explicit schema and read-only checks.',
        ),
    },
    '10-production-scalability': {
        'read_time': '8 min read',
        'prereq': ('09-structured-data-rag.html', 'Ch 09 · Structured Data & Tools'),
        'notebook': ('browser-rag/notebook.html#cell-eval', 'Open In [8] Ray Scaling Calc'),
        'takeaways': (
            'Identify whether PDF parsing, embedding, or writes bottleneck ingestion.',
            'Measure how prompt-prefix affinity and caches cut time-to-first-token.',
            'Separate /models health checks from queued generation latency.',
        ),
    },
}


PROJECT_BLOG_LINKS = tuple(
    (f'{project["short"]} · {label}' if len(project["chapters"]) > 1 else project["label"], href, key)
    for project in PROJECT_PATHS if project['id'] != 'rag'
    for key, label, href, _ in project['chapters']
)

_LAB_LINKS = {
    'rag': (
        ('RAG Field Guide', 'browser-rag/index.html', 'rag-guide'),
        ('Jupyter RAG Notebook', 'browser-rag/notebook.html', 'rag-notebook'),
        ('WebGPU PDF Lab', 'browser-rag/inspector.html', 'rag-lab'),
    ),
    'strata': (('Try the systems lab', 'browser-rag/systems-lab.html', 'systems-lab'),),
}

PILLAR_TREE = tuple(
    (
        project['id'], project['short'], project['color'],
        (_LAB_LINKS.get('rag', ()) if project['id'] == 'rag' else ())
        + tuple((label, href, key) for key, label, href, _ in project['chapters'])
        + (_LAB_LINKS.get(project['id'], ()) if project['id'] != 'rag' else ()),
    )
    for project in PROJECT_PATHS
)


PROJECT_BLOG_REFERENCES = {
    'qwen-serving-cutover': (
        ('projects/heterogeneous-systems.html', 'Heterogeneous Systems Brief'),
        ('projects/qwen-tool-call-controller.html', 'Qwen Tool-Call Case Study'),
    ),
    'agent-continue-blog': (
        ('agent-continue.html', 'Agent Continue v5.9.1 Showcase'),
        ('projects/agent-continue.html', 'Open Project Brief'),
    ),
    'blog-weflow-harness': (
        ('projects/weflow-harness.html', 'WeFlow-Harness Brief'),
        ('https://1235357.github.io/weflow-harness/', 'Launch Live 5-Stage Lab'),
    ),
    'blog-osef-video-evidence': (
        ('projects/osef-video-evidence.html', 'OSEF (arXiv v3) Brief'),
        ('https://arxiv.org/abs/2607.29401v3', 'Read arXiv:2607.29401v3'),
    ),
    'blog-zebra-techdocs': (
        ('projects/zebra-techdocs.html', 'Forge × Zebra Brief'),
        ('https://zebra-techdocs-practicum.vercel.app/', 'Open 4-Tab Live Portal'),
    ),
    'blog-cs496-evidence-agent': (
        ('projects/cs496-support-evidence-gate.html', 'CS 496 Brief'),
        ('https://github.com/1235357/cs496-evidence-agent', 'Inspect GitHub Repo'),
    ),
    'blog-debate-engine': (
        ('projects/debate-engine.html', 'DebateEngine Brief'),
        ('https://1235357.github.io/debate-engine/', 'Open Live Demo'),
    ),
    'blog-reviewreceipt-blind': (
        ('projects/debate-engine.html#reviewreceipt-blind', 'ReviewReceipt Overview'),
        ('https://scopecheck-zye.app.space/', 'Open /blind Web App'),
    ),
    'blog-llava-gi': (
        ('projects/llava-gi.html', 'LLaVA-GI Brief'),
        ('https://github.com/Lareina2441/LLaVA-GI', 'View Team Training Code'),
    ),
    'blog-universal-email-mcp': (
        ('agent-continue.html', 'MCP Ecosystem Overview'),
        ('https://github.com/Spartina-Technology/universal-email-mcp', 'Inspect GitHub Repo'),
    ),
    'blog-newspulse-cs310': (
        ('projects/newspulse-cs310.html', 'NewsPulse Brief'),
        ('https://github.com/1235357/newspulse-cs310-demo', 'Open Public Demo Repo'),
    ),
    'blog-academic-writing-skill': (
        ('blog.html#track-systems', 'Systems & Tools Hub'),
        ('https://github.com/1235357/research-english-academic-paper-writing-guide', 'Open the writing guide'),
    ),
    'blog-weflow-02-rbac-ledger': (
        ('blog-weflow-harness.html', 'Ch 01 · Harness boundaries'),
        ('projects/weflow-harness.html', 'WeFlow-Harness Brief'),
    ),
    'blog-weflow-03-mcp-pruner-ast': (
        ('blog-weflow-02-rbac-ledger.html', 'Ch 02 · Search and context access'),
        ('projects/weflow-harness.html', 'WeFlow-Harness Brief'),
    ),
    'blog-weflow-04-production-ops': (
        ('blog-weflow-03-mcp-pruner-ast.html', 'Ch 03 · Tool selection and merge checks'),
        ('projects/weflow-harness.html', 'WeFlow-Harness Brief'),
    ),
    'blog-weflow-06-durable-draft': (
        ('blog-weflow-05-evidence-and-completion.html', 'Ch 05 · Reconcile a delivery'),
        ('projects/weflow-harness.html', 'WeFlow-Harness Brief'),
    ),
    'blog-strata-01-moe-offload': (
        ('projects/heterogeneous-systems.html', 'Heterogeneous Systems Brief'),
        ('qwen-serving-cutover.html', 'Ch 03 · Dual-Node Cutover'),
    ),
    'blog-strata-02-kv-mtp-262k': (
        ('blog-strata-01-moe-offload.html', 'Ch 01 · Strata MoE Offload'),
        ('qwen-serving-cutover.html', 'Ch 03 · Dual-Node Cutover'),
    ),
    'blog-ac-02-security-relay': (
        ('agent-continue-blog.html', 'Ch 01 · 4-Layer Derivation'),
        ('agent-continue.html', 'Agent Continue v5.9.1 Showcase'),
    ),
    'blog-ac-03-l1-l6-recovery': (
        ('blog-ac-02-security-relay.html', 'Ch 02 · Where permission is checked'),
        ('agent-continue.html', 'Agent Continue v5.9.1 Showcase'),
    ),
    'blog-ac-04-rollback-evidence': (
        ('blog-ac-03-l1-l6-recovery.html', 'Ch 03 · Diagnose the recovery layer'),
        ('projects/agent-continue.html', 'Agent Continue Project Brief'),
    ),
    'blog-email-02-sha256-approval': (
        ('blog-universal-email-mcp.html', 'Ch 01 · 9+27 Dual Transport'),
        ('https://github.com/Spartina-Technology/universal-email-mcp', 'Inspect GitHub Repo'),
    ),
    'blog-email-03-oauth-cloud-deploy': (
        ('blog-email-02-sha256-approval.html', 'Ch 02 · Approval follows the draft'),
        ('https://github.com/Spartina-Technology/universal-email-mcp', 'Inspect GitHub Repo'),
    ),
}


def project_blog_aids(slug, *, available_blog_pages=None):
    """Provide GitBook Part context, embedded project links, and chapter pagination."""
    project = next((path for path in PROJECT_PATHS
                    if any(key == slug for key, _, _, _ in path['chapters'])), None)
    if not project:
        return '', ''
    part = PART_BY_PROJECT_ID.get(project['id'])
    references = PROJECT_BLOG_REFERENCES.get(slug)
    if not references:
        hub = (project['hub_href'], f'{project["short"]} project')
        references = hub, hub
    chapter_pages = {href for _, _, href, _ in project['chapters']}
    distinct_references = references[:1] if references[0][0] == references[1][0] else references
    relevant_links = ''.join(
        f'<a href="{escape(href, quote=True)}">{escape(label)}</a>'
        for href, label in distinct_references
        if (available_blog_pages is None or href not in chapter_pages or href in available_blog_pages)
    )
    part_badge = (
        f'<a class="reading-time-badge" href="blog.html#{escape(part["id"], quote=True)}">{escape(part["short"])}</a>'
        if part else ''
    )
    opening = (
        '<nav class="chapter-guide-meta project-article-links" aria-label="Related project">'
        f'{part_badge}{relevant_links}</nav>'
    ) if (part_badge or relevant_links) else ''
    all_articles = [
        item[2] for item in PROJECT_BLOG_LINKS
        if available_blog_pages is None or item[1] in available_blog_pages
    ]
    order = [key for key, _, _, _ in project['chapters'] if key in all_articles]
    labels = {item[2]: item[0] for item in PROJECT_BLOG_LINKS}
    hrefs = {item[2]: item[1] for item in PROJECT_BLOG_LINKS}
    idx = order.index(slug) if slug in order else -1
    prev_slug = order[idx - 1] if idx > 0 else 'blog'
    next_slug = order[idx + 1] if (0 <= idx < len(order) - 1) else 'blog'
    total_posts = len(CHAPTERS) + len(all_articles)
    prev_link = (
        f'<a href="{hrefs[prev_slug]}"><span>Previous Note</span>{escape(labels[prev_slug])}</a>'
        if prev_slug in hrefs else f'<a href="blog.html"><span>All {total_posts} Notes</span>6-Part Learning GitBook</a>'
    )
    next_link = (
        f'<a href="{hrefs[next_slug]}"><span>Next Note</span>{escape(labels[next_slug])}</a>'
        if next_slug in hrefs else '<a href="atlas.html"><span>Explore connections</span>Project map</a>'
    )
    ending = (
        f'<nav class="chapter-pagination" aria-label="Continue reading">{prev_link}{next_link}</nav>'
        f'<p class="reading-return"><a href="blog.html">6-Part Learning Notes ({total_posts})</a> · '
        '<a href="atlas.html">Project map</a> · '
        '<a href="index.html#projects">Portfolio</a></p>'
    )
    return opening, ending


def _resolve_doc_href(rel_path, path_prefix=''):
    if path_prefix == '../' and rel_path.startswith('browser-rag/'):
        return rel_path[len('browser-rag/'):]
    return path_prefix + rel_path


def render_docs_tree(*, current_key='', path_prefix='', has_notebook=True,
                     has_systems_lab=False, available_project_blogs=None):
    """Render the 6-Part Embedded Engineering Learning Notes GitBook sidebar."""
    blog_href = _resolve_doc_href('blog.html', path_prefix)
    atlas_href = _resolve_doc_href('atlas.html', path_prefix)
    utility_slot = (
        '<div class="docs-utility-slot">'
        f'<a class="docs-utility-link" href="{escape(blog_href, quote=True)}">Reading library</a>'
        f'<a class="docs-utility-link" href="{escape(atlas_href, quote=True)}">Project map</a>'
        '</div>'
    )

    matched_pillar = ''
    filtered_by_pid = {}
    for pid, plabel, pcolor, items in PILLAR_TREE:
        kept = []
        for label, rel_path, key in items:
            if key == 'rag-notebook' and not has_notebook:
                continue
            if key == 'systems-lab' and not has_systems_lab:
                continue
            if (pid != 'rag' and not rel_path.startswith('browser-rag/')
                    and available_project_blogs is not None and rel_path not in available_project_blogs):
                continue
            if key == current_key:
                matched_pillar = pid
            kept.append((label, rel_path, key))
        if kept:
            filtered_by_pid[pid] = (pid, plabel, pcolor, kept)

    def render_links(items):
        links = []
        for label, rel_path, key in items:
            href = _resolve_doc_href(rel_path, path_prefix)
            current = ' aria-current="page"' if key == current_key else ''
            links.append(
                f'<li><a href="{escape(href, quote=True)}"{current} data-doc-key="{escape(key, quote=True)}">'
                f'{escape(label)}</a></li>'
            )
        return ''.join(links)

    groups_html = []
    for part in GITBOOK_PARTS:
        part_pillars = []
        for pid in part['project_ids']:
            if pid not in filtered_by_pid:
                continue
            _, plabel, pcolor, kept = filtered_by_pid[pid]
            open_attr = ' open' if pid == matched_pillar else ''
            current_index = next((i for i, item in enumerate(kept) if item[2] == current_key), 0)
            start = max(0, min(current_index - 1, len(kept) - 3))
            first = kept
            more = []
            if len(kept) > 5:
                first = kept[start : start + 3]
                more = kept[:start] + kept[start + 3 :]
            more_links = (
                '<details class="docs-path-more">'
                f'<summary>More in {escape(plabel)} ({len(more)})</summary>'
                f'<ul>{render_links(more)}</ul></details>'
                if more else ''
            )
            chapter_count = sum(1 for _, rel, _ in kept if not rel.startswith('browser-rag/'))
            count_label = f'{chapter_count}' if chapter_count else f'{len(kept)}'
            part_pillars.append(
                f'<details class="docs-pillar" name="reading-project" data-pillar="{escape(pid, quote=True)}" '
                f'style="--pillar-color:{escape(pcolor, quote=True)}"{open_attr}>'
                f'<summary><span class="docs-pillar-dot" aria-hidden="true"></span>'
                f'<span class="docs-pillar-name">{escape(plabel)}</span>'
                f'<span class="docs-pillar-count" aria-hidden="true">{count_label}</span></summary>'
                f'<ul>{render_links(first)}</ul>{more_links}'
                '</details>'
            )
        if part_pillars:
            groups_html.append(
                f'<div class="docs-tree-group" data-gitbook-part="{escape(part["id"], quote=True)}">'
                f'<p class="docs-tree-title">{escape(part["short"])}</p>'
                f'{"".join(part_pillars)}</div>'
            )

    return (
        f'<nav class="docs-tree" aria-label="6-Part Engineering Learning Notes GitBook">'
        f'{utility_slot}'
        f'<div class="docs-tree-scroll" data-pillar-accordion>{"".join(groups_html)}</div>'
        '</nav>'
    )


def chapter_aids(slug, *, has_notebook=True):
    """Return an orientation panel and end navigation without changing authored text."""
    if slug not in CHAPTERS:
        return '', ''
    title, category, goal, stops = CHAPTERS[slug]
    extra_chain = (
        '09-structured-data-rag',
        '10-production-scalability',
        '02-contracts-before-services',
        '07-operational-receipts',
        '08-source-bound-startup',
    )
    if slug in BEGINNER_PATH:
        position = BEGINNER_PATH.index(slug)
        label = f'Part I · Step {position + 1} of {len(BEGINNER_PATH)}'
        next_slug = BEGINNER_PATH[position + 1] if position + 1 < len(BEGINNER_PATH) else extra_chain[0]
        previous = BEGINNER_PATH[position - 1] if position else None
    else:
        label = f'Part I · {category}'
        idx = extra_chain.index(slug)
        previous = ('06-evaluation-labels-before-scores' if idx == 0 else extra_chain[idx - 1])
        next_slug = (extra_chain[idx + 1] if idx + 1 < len(extra_chain) else '01-two-lifecycles')
    meta = READING_META.get(slug, {})
    read_time = meta.get('read_time', '')
    prereq = meta.get('prereq')
    prereq_html = (
        f'<span class="chapter-prereq">Prereq: <a href="{escape(prereq[0], quote=True)}">{escape(prereq[1])}</a></span>'
        if prereq else ''
    )
    read_badge = f'<span class="reading-time-badge">{escape(read_time)}</span>' if read_time else ''
    meta_bar = (
        f'<div class="chapter-guide-meta"><p class="reading-kicker">{escape(label)}</p>{read_badge}{prereq_html}</div>'
    )
    takeaways = meta.get('takeaways', ())
    takeaways_html = (
        '<ul class="chapter-tldr-list">' + ''.join(f'<li>{escape(item)}</li>' for item in takeaways) + '</ul>'
        if takeaways else ''
    )
    nb_meta = meta.get('notebook')
    nb_link = (
        f'<a class="chapter-guide-nb" href="{escape(nb_meta[0], quote=True)}">{escape(nb_meta[1])} →</a>'
        if (has_notebook and nb_meta) else ''
    )
    jumps = ''.join(f'<a href="#{escape(anchor)}">{escape(text)}</a>' for anchor, text in stops)
    opening = (f'<section class="chapter-guide" aria-label="Reading guide">'
               f'{meta_bar}<p>{escape(goal)}</p>{takeaways_html}'
               f'<nav aria-label="First reading stops"><span>First pass</span>{jumps}{nb_link}</nav></section>')
    previous_link = (f'<a href="{previous}.html"><span>Previous</span>{escape(CHAPTERS[previous][0])}</a>'
                     if previous else '<a href="browser-rag/index.html"><span>Start here</span>RAG reading guide</a>')
    ending = (f'<nav class="chapter-pagination" aria-label="Continue reading">{previous_link}'
              f'<a href="{next_slug}.html"><span>Continue</span>{escape(CHAPTERS[next_slug][0])}</a></nav>'
              '<p class="reading-return"><a href="browser-rag/index.html">Part I guide &amp; terms</a> · '
              '<a href="browser-rag/inspector.html">Open browser lab</a> · '
              '<a href="blog.html">All 6 GitBook parts</a></p>')
    return opening, ending


def guide_teaser():
    return ('<section class="guide-teaser" aria-label="Beginner RAG guide">'
            '<p class="reading-kicker">PART I · DOCUMENT RAG</p><h2>Start with the full picture.</h2>'
            '<p>Ten structured notes, an 8-cell visual Jupyter notebook, and a local WebGPU PDF lab.</p>'
            '<a class="reading-button" href="browser-rag/index.html">Open the RAG guide</a></section>')


def render_cross_project_links(slug, available_pages):
    titles = {key: (project['short'], title, page) for project in PROJECT_PATHS
              for key, title, page, _ in project['chapters']}
    links = []
    for _, _, question, first, second in CROSS_PROBLEM_EDGES:
        if slug not in (first, second):
            continue
        other = second if slug == first else first
        project, title, page = titles[other]
        if page in available_pages:
            title = title.split(' · ', 1)[-1]
            links.append(f'<li><a href="{escape(page, quote=True)}">{escape(project)} · {escape(title)}</a>'
                         f'<p>{escape(question)}.</p></li>')
    if not links:
        return ''
    return ('<nav class="related-engineering" aria-label="Apply the same check in another project">'
            '<p><strong>Apply the same check in another project</strong></p>'
            f'<ul>{"".join(links)}</ul></nav>')


def render_evidence_routes(available_pages, *, path_prefix='', heading='How projects choose evidence',
                           include_shortcuts=False):
    questions = (
        ('source-access', 'Which sources may the system use?', '#047857', (
            ('blog-weflow-09-project-hint-and-scope.html', '',
             'Grass · Project hint vs. room scope',
             'Compare keyword preference against strict room-scoped lookup.'),
            ('blog-weflow-07-context-in-a-real-workflow.html', '',
             'Forge & Grass · Recall a project decision',
             'Check which room may read a handoff and which revision is current.'),
            ('blog-weflow-02-rbac-ledger.html', 'weflow-rbac-prefilter-figure',
             'WeFlow-Harness · Pre-fusion role filter',
             'Switch caller roles and compare candidate counts before ranking.'),
        )),
        ('source-applicability', 'Does this evidence apply to the question?', '#002fa7', (
            ('03-ranking-is-not-confidence.html', '',
             'Financial RAG · Match the reporting period',
             'Compare lexical and dense ranks to spot wrong-year decoys.'),
            ('blog-zebra-techdocs.html', 'work-the-same-check-on-two-real-cases',
             'Forge × Zebra · Resolve a version mismatch',
             'Match a support report to the exact vendor edition before editing.'),
            ('blog-cs496-02-audit-the-receipt.html', '',
             'CS 496 Agent · Audit the support receipt',
             'Trace a claim back to its source span and device prerequisites.'),
        )),
        ('request-tracing', 'Which step lost the evidence?', '#c2410c', (
            ('blog-strata-05-context-to-generation.html', '',
             'Local LLM Systems · Trace across services',
             'Separate missing context, generation timeouts, and unsupported claims.'),
            ('blog-strata-06-serving-identity.html', '',
             'Local LLM Systems · Identify the replying model',
             'Attribute token usage to the fallback service that actually replied.'),
            ('blog-weflow-04-production-ops.html', 'show-a-successful-read-even-when-another-source-is-blocked',
             'Operator console · Keep independent reads',
             'Keep fast source reads alive when another backend stalls.'),
            ('blog-weflow-08-qualify-one-record.html', '',
             'Forge · Recover an empty screening batch',
             'Distinguish a scored zero from a missing model assessment.'),
        )),
        ('result-checks', 'What does the result actually establish?', '#4f46e5', (
            ('06-evaluation-labels-before-scores.html', '',
             'Financial RAG · Audit the eval label',
             'Catch a passing doc-relevance score that picked the wrong fiscal period.'),
            ('blog-zebra-03-rank-the-right-faq.html', '',
             'Zebra TechDocs · Catch a ranking regression',
             'Replay three DataWedge queries to spot a drop hidden by top-1 totals.'),
            ('blog-osef-video-evidence.html', 'follow-two-saved-predictions',
             'OSEF · Check a plan against a video',
             'Verify whether one reference supports plan, video, and interval together.'),
        )),
    )
    groups = []
    shortcuts = []
    for anchor_id, question, accent, rows in questions:
        routes = ''.join(
            f'<li><a href="{escape(path_prefix + page + ("#" + anchor if anchor else ""), quote=True)}">'
            f'{escape(label)}</a><p>{escape(description)}</p></li>'
            for page, anchor, label, description in rows if page in available_pages
        )
        if routes:
            groups.append(f'<div class="evidence-question" id="{anchor_id}" style="--evidence-accent:{accent}">'
                          f'<h3>{escape(question)}</h3><ul class="evidence-paths">{routes}</ul></div>')
            shortcuts.append(f'<a href="#{anchor_id}" style="--evidence-accent:{accent}">{escape(question)}</a>')
    if not groups:
        return ('', '') if include_shortcuts else ''
    track = (
        '<section class="journal-track evidence-routes" id="track-evidence" aria-labelledby="track-evidence-title">'
        f'<h2 id="track-evidence-title">{escape(heading)}</h2>'
        '<p>Compare access control, version gates, serving traces, and grounding across all 6 Parts. '
        f'<a href="{path_prefix}blog.html?topic=retrieval-evidence#blog-directory">Filter retrieval &amp; evidence notes</a>.</p>'
        f'<div class="evidence-questions">{"".join(groups)}</div></section>'
    )
    if not include_shortcuts:
        return track
    quick_links = f'<nav class="evidence-shortcuts" aria-label="Find a case by problem">{"".join(shortcuts)}</nav>'
    return quick_links, track


def render_guide(*, public_release=False, has_notebook=True, has_triad_figure=True, available_project_blogs=()):
    browser_scope = (
        'MiniLM retrieval + optional Qwen answer drafts in this public build.'
        if public_release else
        'MiniLM retrieval; Qwen generation is disabled in this local build.'
    )
    model_scope = (
        'Embedding and generation run only on click (uncached generator weights total ~816 MB). Treat generated answers as drafts until checked.'
        if public_release else
        'Embedding runs only on click and requires WebGPU. Qwen generation is disabled in this local build.'
    )
    cards = []
    for ordinal, slug in enumerate(BEGINNER_PATH, 1):
        title, category, goal, _ = CHAPTERS[slug]
        example, limit = EXAMPLE_THREADS[slug]
        cards.append(f'''<li><a class="path-card" href="../{slug}.html">
<span class="path-number" aria-hidden="true">0{ordinal}</span><div>
<p class="reading-kicker">{escape(category)} · Chapter {slug[:2]}</p>
<h3>{escape(title)}</h3><p>{escape(goal)}</p><span class="path-action">Read note</span>
<p class="path-example"><strong>Example:</strong> {escape(example)}</p><p class="path-limit"><strong>Check:</strong> {escape(limit)}</p>
</div></a></li>''')
    notebook_hero_card = (
        '<section class="rag-launch-card" aria-labelledby="rag-launch-title">'
        '<p class="reading-kicker">INTERACTIVE JUPYTER RAG LAB · ZERO DOWNLOADS</p>'
        '<h2 id="rag-launch-title">Run all 8 glass-box RAG stages live in your browser.</h2>'
        '<p>Step through <strong>64 multi-domain documents</strong>: table-safe UTF-16 chunking, 64-d vs 384-d vectors, Dense/BM25/Hybrid RRF, edges-first ordering, SQL tables, claim checks, and <strong>48-query eval</strong> with raw intermediate JSON.</p>'
        '<ol class="rag-launch-pills" aria-label="8 notebook pipeline cells">'
        '<li><span>In [1]</span> Corpus (64 Docs)</li><li><span>In [2]</span> UTF-16 Chunking</li>'
        '<li><span>In [3]</span> Vectors &amp; PCA</li><li><span>In [4]</span> Hybrid RRF</li>'
        '<li><span>In [5]</span> Context Order</li><li><span>In [6]</span> SQL Table Tool</li>'
        '<li><span>In [7]</span> Claim Check</li><li><span>In [8]</span> 48-Query Eval</li>'
        '</ol>'
        '<div class="reading-actions">'
        '<a class="reading-button" href="notebook.html">Launch 8-Cell Jupyter RAG Notebook (64 Docs) →</a>'
        '<a class="reading-button reading-button-secondary" href="notebook.html#nb-source-example">Search public project notes</a><a class="reading-button reading-button-secondary" href="inspector.html">Open Local PDF / WebGPU Lab →</a>'
        '</div>'
        '<p class="rag-launch-note">No model runs on this page; notebook cells execute instantly in JS and WebGPU weights download only on click.</p>'
        '</section>'
        if has_notebook else ''
    )
    notebook_hero_cta = ('<a class="reading-button" href="notebook.html">Launch 8-Cell Jupyter RAG Notebook →</a>'
                         if has_notebook else '<a class="reading-button" href="../01-two-lifecycles.html">Start Ch 01</a>')
    notebook_practice_cta = (' <a class="reading-action-link" href="notebook.html">Explore 8-cell Jupyter Notebook →</a>'
                             if has_notebook else '')
    evidence_track = render_evidence_routes(
        available_project_blogs, path_prefix='../', heading='Where else does retrieved evidence matter?',
    )
    evidence_jump = '<a href="#track-evidence">Compare real projects</a>' if evidence_track else ''
    notebook_summary_line = (' · 64-doc 8-cell notebook' if has_notebook else '')
    triad_figure = (
        '<figure class="kunling-figure" id="rag-vs-finetuning-longcontext-figure">'
        '<div class="diagram-scroll-frame">'
        '<img src="../figures/00-rag-vs-finetuning-longcontext.svg" '
        'alt="Decision triad comparing RAG Pipeline, Fine-Tuning LoRA, and Long-Context Prompting across knowledge update cost, latency, and citation auditability." loading="eager" decoding="async">'
        '</div>'
        '<figcaption>Architecture Triad · RAG vs. Fine-Tuning vs. Long-Context Prompting. '
        '<a href="../figures/00-rag-vs-finetuning-longcontext.svg">Open full-size SVG →</a> · '
        '<a href="../figures/00-rag-vs-finetuning-longcontext.drawio">Editable Draw.io XML →</a></figcaption>'
        '</figure>'
        if has_triad_figure else ''
    )
    return '''<section class="rag-guide-hero" aria-labelledby="guide-title">
<div class="rag-hero-copy"><p class="reading-kicker">PART I · DOCUMENT RAG FIELD GUIDE</p>
<h1 id="guide-title">From a document<br>to an answer<br><em>you can inspect.</em></h1>
<p class="rag-intro">Start here for Part I of the 6-Part Learning Notes GitBook: work one financial RAG example end to end, then compare how access scopes, product versions, and serving routes reuse the same verification loop.</p>
<div class="reading-actions">''' + notebook_hero_cta + '''<a class="reading-button reading-button-secondary" href="../01-two-lifecycles.html">Start Ch 01</a><a href="#reading-path">Five-step path</a>''' + evidence_jump + '''</div>
<p class="rag-meta">5 core notes · 5 deeper dives''' + notebook_summary_line + '''</p><p class="runtime-summary"><strong>Browser lab:</strong> ''' + browser_scope + '''<br><strong>Python repo:</strong> BGE evidence-only baseline; TF-IDF retrieval and optional table-cell lookup, not generated answers.</p></div>
<figure class="evidence-map" aria-labelledby="evidence-map-title">
<figcaption id="evidence-map-title">THE IDEA IN THREE STAGES</figcaption>
<ol><li><span class="map-number">01</span><div><strong>Your document</strong><p>Keep text bound to exact page offsets.</p><div class="map-paper" aria-hidden="true"><i></i><i></i><i></i><i></i></div></div></li>
<li><span class="map-number">02</span><div><strong>Retrieved passages</strong><p>Rank candidates for one query.</p><span class="map-tag">Source page + exact quote</span></div></li>
<li><span class="map-number">03</span><div><strong>An answer draft</strong><p>Verify the claim against its source.</p><span class="map-tag map-warning">Check period &amp; unit</span></div></li></ol>
<p class="map-caption">Concept map only. No model runs on this page.</p></figure></section>
''' + evidence_track + notebook_hero_card + '''

<section class="source-exercise" aria-labelledby="source-exercise-title"><div><p class="reading-kicker">WARM-UP CHECK</p><h2 id="source-exercise-title">The right row.<br>The right year.</h2><p>A question asks for Net income for the year ended January 31, 2025. Which value answers it, and what unit must you keep?</p><p class="example-label">Fictional teaching example from Chapter 04.</p></div><div><div class="reading-table" role="region" aria-label="Fictional Net income table" tabindex="0"><p class="table-hint">Dollars in millions · scroll horizontally if needed</p><table><thead><tr><th scope="col">Metric</th><th scope="col">Jan 31, 2025</th><th scope="col">Jan 31, 2024</th></tr></thead><tbody><tr><th scope="row">Net income</th><td>240</td><td>180</td></tr></tbody></table></div><details><summary>Check your reasoning</summary><p>The candidate is <strong>240 million dollars</strong>; 180 belongs to FY2024. Always bind row, date, and unit together when inspecting chunks.</p><a href="../04-preserve-evidence-before-embedding.html">Follow this example through chunking</a></details></div></section>
<section class="rag-guide-section" id="reading-path" aria-labelledby="path-title">
<div class="guide-section-heading"><p class="reading-kicker">01 / FIVE-STEP READING ORDER</p><h2 id="path-title">One question. Five distinctions.</h2>
<p>Follow this conceptual order on your first visit. Chapter numbers keep original order; these are reading steps, not the lab's operation stages.</p></div>
<ol class="reading-path">''' + ''.join(cards) + '''</ol></section>
<section class="rag-guide-section rag-practice" aria-labelledby="practice-title">
<div><p class="reading-kicker">02 / LIVE WORKSPACES</p><h2 id="practice-title">Inspect every step live.</h2>
<p>Run the 64-doc 8-cell Jupyter RAG Notebook with zero downloads, or parse a local PDF in the WebGPU lab.</p>
<div class="reading-actions"><a class="reading-button" href="inspector.html">Open the browser lab</a>''' + notebook_practice_cta + '''</div></div>
<ol class="practice-steps"><li><strong>Predict.</strong> Locate one answer sentence or compare BM25 vs. Dense ranks in the notebook.</li>
<li><strong>Inspect.</strong> Build chunks and compare exact UTF-16 spans against the original page.</li>
<li><strong>Verify.</strong> Check what survived extraction and what still requires period/unit validation.</li></ol>
<p class="practice-boundary">''' + model_scope + '''</p></section>
<section class="rag-guide-section" aria-labelledby="terms-title"><div class="guide-section-heading"><p class="reading-kicker">03 / CORE GLOSSARY</p><h2 id="terms-title">Key terms in plain language.</h2></div>
<dl class="rag-glossary"><div><dt>Chunk</dt><dd>A source-mapped passage traceable to its exact page and UTF-16 offset.</dd></div>
<div><dt>Embedding</dt><dd>Vector representation for ranking similarity—never a truth probability.</dd></div>
<div><dt>Retrieval</dt><dd>Filtering and ranking candidate passages for one query.</dd></div>
<div><dt>Context</dt><dd>Selected evidence passed to the prompt within a strict token budget.</dd></div>
<div><dt>Citation</dt><dd>Pointer to retained evidence; must still be checked for period and unit match.</dd></div>
<div><dt>Receipt</dt><dd>Recorded inputs, digests, and outcomes scoped to one execution.</dd></div></dl></section>
<section class="rag-guide-section" aria-labelledby="deeper-title"><div class="guide-section-heading"><p class="reading-kicker">04 / FOUR ANYSCALE RAG PILLARS</p><h2 id="deeper-title">Choose your architecture pillar.</h2></div>
''' + triad_figure + '''
<div class="deeper-paths">
<div><p class="reading-kicker">PILLAR 1 · QUALITY</p><h3>Ingestion, Hybrid Search &amp; Context</h3><p>Keep UTF-16 table spans intact, fuse BM25 + dense RRF, and order context edges-first.</p><a href="../04-preserve-evidence-before-embedding.html">Ch 04 · Data ingestion &amp; chunking</a><a href="../03-ranking-is-not-confidence.html">Ch 03 · Retrieval &amp; hybrid search</a><a href="../05-generation-is-not-verification.html">Ch 05 · Generation &amp; citations</a></div>
<div><p class="reading-kicker">PILLAR 2 · EVALUATION</p><h3>Labels Before Scores &amp; Batch Ray</h3><p>Separate retrieval recall/NDCG from faithfulness rubrics and run offline Ray judges.</p><a href="../06-evaluation-labels-before-scores.html">Ch 06 · Evaluation &amp; batch Ray</a>''' + ('<a href="notebook.html#cell-eval">Try In [8] Automated Eval →</a>' if has_notebook else '') + '''</div>
<div><p class="reading-kicker">PILLAR 3 · STRUCTURED DATA</p><h3>Tables, SQL Routing &amp; Schemas</h3><p>Route exact table arithmetic to deterministic SQL tools instead of chunk similarity.</p><a href="../09-structured-data-rag.html">Ch 09 · Structured data &amp; tools</a>''' + ('<a href="notebook.html#cell-structured">Try In [6] SQL Table Tool →</a>' if has_notebook else '') + '''</div>
<div><p class="reading-kicker">PILLAR 4 · PRODUCTION</p><h3>Ray Scaling, Caching &amp; Contracts</h3><p>Size CPU/GPU pipelines, KV prefix caches, HTTP error semantics, and digest-bound startup.</p><a href="../10-production-scalability.html">Ch 10 · Production scalability</a><a href="../02-contracts-before-services.html">Ch 02 · Service contracts</a><a href="../07-operational-receipts.html">Ch 07 · Browser operations</a><a href="../08-source-bound-startup.html">Ch 08 · Source-bound startup</a></div>
</div></section>
<section class="guide-evidence-note" aria-label="Scope and references"><h2>References &amp; full GitBook.</h2>
<p>Architecture workflows adapt <a href="https://docs.anyscale.com/rag">Anyscale’s RAG documentation</a> and <a href="https://www.anyscale.com/blog/rag-pipelines-how-to">production RAG pipeline guide</a> with editable Draw.io/SVG pairs across Ch 01–10. <a href="../blog.html">Return to the 6-Part Learning Notes GitBook →</a></p></section>'''


XGR_ENGINE_REPO = 'https://github.com/1235357/obsidian-xuexiguan-reader'
XGR_ENGINE_LABEL = 'Engine: obsidian-xuexiguan-reader v1.0.0'
XGR_PRACTICE_FIELDS = ('ask', 'check', 'retry', 'compare')


def _valid_xgr_practice(value):
    if not isinstance(value, dict):
        return None
    cleaned = {}
    for key in XGR_PRACTICE_FIELDS:
        item = value.get(key)
        if not isinstance(item, str) or not item.strip():
            return None
        cleaned[key] = item
    return cleaned


def _normalize_xgr_guide(value):
    if not isinstance(value, dict):
        return {'customer': '', 'pm': '', 'engineer': ''}
    return {
        'customer': str(value.get('customer') or '').strip(),
        'pm': str(value.get('pm') or '').strip(),
        'engineer': str(value.get('engineer') or '').strip(),
    }


def _normalize_xgr_concepts(value):
    if not value:
        return []
    normalized = []
    for entry in value:
        if isinstance(entry, dict):
            term = str(entry.get('term') or '').strip()
            definition = str(entry.get('definition') or '').strip()
        elif isinstance(entry, (tuple, list)) and len(entry) >= 2:
            term = str(entry[0] or '').strip()
            definition = str(entry[1] or '').strip()
        else:
            continue
        if term and definition:
            normalized.append({'term': term, 'definition': definition})
    return normalized


def build_gitbook_reader_manifest(available_pages, page_titles=None):
    """Build gitbook-reader.json payload across all available GitBook notes."""
    page_titles = page_titles or {}
    projects_by_id = {project['id']: project for project in PROJECT_PATHS}
    parts_out = []
    units_out = []
    concepts_out = []

    for part in GITBOOK_PARTS:
        part_unit_ids = []
        for pid in part['project_ids']:
            project = projects_by_id.get(pid)
            if not project:
                continue
            for slug, label, href, summary in project['chapters']:
                if href not in available_pages:
                    continue
                unit_title = (
                    label if pid == 'rag'
                    else (label if label.startswith(project['short']) else f'{project["short"]} · {label}')
                )
                raw_data = get_unit_reader_data(slug)
                if raw_data is None and slug in XGR_UNIT_DATA:
                    raw_data = XGR_UNIT_DATA.get(slug)
                raw_data = raw_data if isinstance(raw_data, dict) else {}
                practice = _valid_xgr_practice(raw_data.get('practice'))
                guide = _normalize_xgr_guide(raw_data.get('guide'))
                concepts = _normalize_xgr_concepts(raw_data.get('concepts'))
                unit_entry = {
                    'id': slug,
                    'title': unit_title,
                    'pageTitle': page_titles.get(slug, unit_title),
                    'href': href,
                    'partId': part['id'],
                    'partTitle': part['short'],
                    'projectId': pid,
                    'summary': summary,
                    'practice': practice,
                    'guide': guide,
                    'concepts': concepts,
                }
                units_out.append(unit_entry)
                part_unit_ids.append(slug)
                for item in concepts:
                    concepts_out.append({
                        'term': item['term'],
                        'definition': item['definition'],
                        'unitId': slug,
                        'unitTitle': unit_title,
                        'href': href,
                        'partId': part['id'],
                        'partTitle': part['short'],
                    })
        if part_unit_ids:
            parts_out.append({
                'id': part['id'],
                'numeral': part['numeral'],
                'short': part['short'],
                'title': part['title'],
                'color': part['color'],
                'unitIds': part_unit_ids,
            })

    return {
        'schema': 1,
        'title': '6-Part Engineering Learning Notes GitBook',
        'author': 'Zhentong (Tony) Ye',
        'engine': {
            'name': 'obsidian-xuexiguan-reader',
            'version': '1.0.0',
            'repo': XGR_ENGINE_REPO,
        },
        'parts': parts_out,
        'units': units_out,
        'concepts': concepts_out,
    }


def render_xgr_home_strip(available_pages):
    """Render the GitBook Home interactive reader launch strip on blog.html and journal.html."""
    start_href = (
        '01-two-lifecycles.html'
        if '01-two-lifecycles.html' in available_pages
        else next(iter(sorted(available_pages)), 'blog.html')
    )
    return (
        '<section class="xgr-home-strip" aria-label="Interactive GitBook reader">'
        '<div class="xgr-home-copy">'
        '<p class="reading-kicker">INTERACTIVE READER · 6 PARTS · 2-STEP CONDITION-SHIFT PRACTICE</p>'
        '<p class="xgr-home-lead">Read continuously, spotlight material types (<code>#d</code>–<code>#c</code>), '
        'open the 3-Lens Companion Guide, or test your reasoning with focus-isolated two-step practice.</p>'
        '</div>'
        '<div class="xgr-home-actions">'
        f'<a class="xgr-home-btn is-primary" href="{escape(start_href, quote=True)}">Start from Part I →</a>'
        f'<a class="xgr-home-btn" data-xgr-resume href="{escape(start_href, quote=True)}">Resume reading</a>'
        f'<a class="xgr-home-btn" data-xgr-practice-entry href="{escape(start_href, quote=True)}?practice=1">Try 2-Step Practice</a>'
        f'<a class="xgr-engine-badge" href="{XGR_ENGINE_REPO}" target="_blank" rel="noopener noreferrer">{XGR_ENGINE_LABEL}</a>'
        '</div>'
        '</section>'
    )


def render_xgr_reading_chrome(slug, reader_manifest):
    """Return static progressive reader bar + companion drawer + practice host, plus bottom CTA."""
    if not reader_manifest:
        return '', ''
    units = reader_manifest.get('units') or []
    idx = next((i for i, item in enumerate(units) if item['id'] == slug), -1)
    if idx < 0:
        return '', ''
    unit = units[idx]
    prev_unit = units[idx - 1] if idx > 0 else None
    next_unit = units[idx + 1] if idx + 1 < len(units) else None
    prev_href = prev_unit['href'] if prev_unit else ''
    next_href = next_unit['href'] if next_unit else ''

    units_by_id = {item['id']: item for item in units}
    optgroups = []
    for part in reader_manifest.get('parts') or []:
        options = []
        for uid in part['unitIds']:
            entry = units_by_id.get(uid)
            if not entry:
                continue
            selected = ' selected' if uid == slug else ''
            options.append(
                f'<option value="{escape(entry["href"], quote=True)}" '
                f'data-unit-id="{escape(uid, quote=True)}"{selected}>{escape(entry["title"])}</option>'
            )
        if options:
            optgroups.append(
                f'<optgroup label="{escape(part["short"], quote=True)}">{"".join(options)}</optgroup>'
            )

    prev_el = (
        f'<a class="xgr-btn xgr-nav-prev" href="{escape(prev_href, quote=True)}" '
        f'title="Previous: {escape(prev_unit["title"], quote=True)}">‹ Prev</a>'
        if prev_unit else '<span class="xgr-btn xgr-nav-prev is-disabled" aria-disabled="true">‹ Prev</span>'
    )
    next_el = (
        f'<a class="xgr-btn xgr-nav-next" href="{escape(next_href, quote=True)}" '
        f'title="Next: {escape(next_unit["title"], quote=True)}">Next ›</a>'
        if next_unit else '<span class="xgr-btn xgr-nav-next is-disabled" aria-disabled="true">Next ›</span>'
    )

    practice = unit.get('practice')
    practice_toggle_btn = (
        '<button type="button" class="xgr-btn xgr-btn-primary xgr-practice-toggle" '
        'data-xgr-practice-toggle aria-pressed="false" '
        'title="Open focus-isolated two-step condition-shift practice">Try 2-Step Practice · 试一题</button>'
        if practice else ''
    )

    bar_html = (
        f'<section class="xgr-web-bar" data-xgr-unit="{escape(slug, quote=True)}" '
        f'data-xgr-title="{escape(unit["title"], quote=True)}" '
        f'data-xgr-part="{escape(unit["partTitle"], quote=True)}" '
        f'data-xgr-prev="{escape(prev_href, quote=True)}" '
        f'data-xgr-next="{escape(next_href, quote=True)}" '
        'aria-label="Xuexiguan interactive reader controls">'
        '<div class="xgr-bar-row xgr-bar-primary">'
        f'{prev_el}'
        f'<select class="xgr-chapter-select" aria-label="Jump to note">{"".join(optgroups)}</select>'
        f'{next_el}'
        '<span class="xgr-bar-tools">'
        '<button type="button" class="xgr-btn xgr-reading-only" data-xgr-block-nav="-1" aria-label="Previous block" title="Jump to previous block">↑ Block</button>'
        '<button type="button" class="xgr-btn xgr-reading-only" data-xgr-block-nav="1" aria-label="Next block" title="Jump to next block">Block ↓</button>'
        '<button type="button" class="xgr-btn" data-xgr-font="-1" aria-label="Decrease reading font size" title="Decrease font size">A−</button>'
        '<button type="button" class="xgr-btn" data-xgr-font="1" aria-label="Increase reading font size" title="Increase font size">A+</button>'
        '<button type="button" class="xgr-btn xgr-reading-only" data-xgr-drawer="guide" aria-pressed="false" title="Toggle 3-Lens Companion Guide">3-Lens Guide</button>'
        '<button type="button" class="xgr-btn xgr-reading-only" data-xgr-drawer="concepts" aria-pressed="false" title="Search concepts across all 51 notes">Concepts</button>'
        f'{practice_toggle_btn}'
        '</span>'
        '</div>'
        '<div class="xgr-bar-row xgr-bar-spotlight xgr-reading-only" role="group" aria-label="Material spotlight">'
        '<button type="button" class="xgr-chip is-active" data-xgr-type-filter="all" aria-pressed="true">All</button>'
        '<button type="button" class="xgr-chip xgr-chip-d" data-xgr-type-filter="d" aria-pressed="false">#d Principle</button>'
        '<button type="button" class="xgr-chip xgr-chip-e" data-xgr-type-filter="e" aria-pressed="false">#e Project Case</button>'
        '<button type="button" class="xgr-chip xgr-chip-t" data-xgr-type-filter="t" aria-pressed="false">#t Compare</button>'
        '<button type="button" class="xgr-chip xgr-chip-v" data-xgr-type-filter="v" aria-pressed="false">#v Verify</button>'
        '<button type="button" class="xgr-chip xgr-chip-c" data-xgr-type-filter="c" aria-pressed="false">#c Scope</button>'
        '<label class="xgr-outline-toggle"><input type="checkbox" data-xgr-outline-only><span>Outline only</span></label>'
        '<button type="button" class="xgr-btn xgr-clear-btn" data-xgr-clear-spotlight hidden disabled>Clear</button>'
        '</div>'
        '</section>'
    )

    guide = unit.get('guide') or {}
    customer_text = guide.get('customer') or unit.get('summary') or ''
    pm_text = guide.get('pm') or 'Track acceptance criteria and failure-mode boundaries before tuning.'
    engineer_text = guide.get('engineer') or 'Verify the exact runtime invariant and receipt boundary before trusting output.'
    concepts = unit.get('concepts') or []
    concept_dl_items = ''.join(
        f'<div class="xgr-unit-concept" data-xgr-unit-concept '
        f'data-term="{escape(item["term"], quote=True)}" '
        f'data-def="{escape(item["definition"], quote=True)}">'
        f'<dt>{escape(item["term"])}</dt><dd>{escape(item["definition"])}</dd></div>'
        for item in concepts
    )
    chapter_concepts_block = (
        '<div class="xgr-chapter-concepts">'
        '<p class="xgr-drawer-subhead">Key Concepts in This Note</p>'
        f'<dl>{concept_dl_items}</dl></div>'
        if concept_dl_items else ''
    )
    initial_concept_cards = ''.join(
        '<div class="xgr-concept-card">'
        f'<a class="xgr-concept-term" href="{escape(unit["href"], quote=True)}">{escape(item["term"])}</a>'
        f'<p class="xgr-concept-def">{escape(item["definition"])}</p>'
        f'<span class="xgr-concept-source">{escape(unit["partTitle"])} · {escape(unit["title"])}</span>'
        '</div>'
        for item in concepts
    ) or '<p class="xgr-empty">Type a term to search concepts across all 51 notes.</p>'

    drawer_html = (
        '<aside class="xgr-web-drawer" hidden aria-label="Companion guide and concepts">'
        '<div class="xgr-drawer-head">'
        '<strong class="xgr-drawer-heading" data-xgr-drawer-title>3-Lens Companion Guide</strong>'
        '<button type="button" class="xgr-btn xgr-drawer-close" data-xgr-drawer-close aria-label="Close companion drawer">Close ×</button>'
        '</div>'
        '<div class="xgr-drawer-panel" data-xgr-panel="guide">'
        '<div class="xgr-lens-grid">'
        '<div class="xgr-lens-card xgr-lens-customer">'
        '<p class="xgr-lens-kicker">LENS 1 · BUSINESS / CUSTOMER IMPACT</p>'
        f'<p>{escape(customer_text)}</p></div>'
        '<div class="xgr-lens-card xgr-lens-pm">'
        '<p class="xgr-lens-kicker">LENS 2 · PRODUCT MANAGER &amp; ACCEPTANCE METRIC</p>'
        f'<p>{escape(pm_text)}</p></div>'
        '<div class="xgr-lens-card xgr-lens-engineer">'
        '<p class="xgr-lens-kicker">LENS 3 · SOFTWARE ENGINEER INVARIANT &amp; FAILURE MODE</p>'
        f'<p>{escape(engineer_text)}</p></div>'
        '</div>'
        f'{chapter_concepts_block}'
        f'<p class="xgr-drawer-engine"><a href="{XGR_ENGINE_REPO}" target="_blank" rel="noopener noreferrer">{XGR_ENGINE_LABEL}</a></p>'
        '</div>'
        '<div class="xgr-drawer-panel" data-xgr-panel="concepts" hidden>'
        '<label class="xgr-concept-search-label" for="xgr-concept-search-input">Search concepts across all 51 notes</label>'
        '<input id="xgr-concept-search-input" class="xgr-concept-search" type="search" '
        'data-xgr-concept-input placeholder="Search concepts across all 51 notes..." '
        'aria-label="Search concepts across all 51 notes">'
        f'<div class="xgr-concept-results" data-xgr-concept-results role="region" aria-live="polite">{initial_concept_cards}</div>'
        '</div>'
        '</aside>'
    )

    practice_html = ''
    bottom_cta_html = ''
    if practice:
        practice_html = (
            '<section class="xgr-web-practice" hidden data-xgr-practice '
            f'data-xgr-ask="{escape(practice["ask"], quote=True)}" '
            f'data-xgr-check="{escape(practice["check"], quote=True)}" '
            f'data-xgr-retry="{escape(practice["retry"], quote=True)}" '
            f'data-xgr-compare="{escape(practice["compare"], quote=True)}" '
            'aria-label="Two-step condition-shift practice"></section>'
        )
        bottom_cta_html = (
            '<div class="xgr-practice-cta-wrap">'
            '<div class="xgr-practice-cta-copy">'
            '<p class="reading-kicker">TWO-STEP CONDITION-SHIFT PRACTICE · 试一题</p>'
            '<p>Commit your first judgment, inspect the check, then re-evaluate when a boundary condition shifts. Local tab memory only—no scores.</p>'
            '</div>'
            '<button type="button" class="xgr-btn xgr-btn-primary" data-xgr-practice-open>Open 2-step condition-shift practice</button>'
            '</div>'
        )

    return bar_html + drawer_html + practice_html, bottom_cta_html
