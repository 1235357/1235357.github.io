"""Additive reading aids for the existing RAG notes. No runtime or model work."""
from html import escape

from project_paths import CROSS_PROBLEM_EDGES, PROJECT_PATHS

# Order is pedagogical, not the original publication numbering.
BEGINNER_PATH = (
    '01-two-lifecycles', '04-preserve-evidence-before-embedding',
    '03-ranking-is-not-confidence', '05-generation-is-not-verification',
    '06-evaluation-labels-before-scores',
)
CHAPTERS = {
    '01-two-lifecycles': ('Prepare once. Ask again.', 'Architecture',
        'Separate reusable document preparation from the work each new question needs.',
        (('offline-work-creates-a-reusable-representation', 'Document preparation'),
         ('the-actual-request-contract', 'One new question'))),
    '04-preserve-evidence-before-embedding': ('Keep the source attached.', 'Source evidence',
        'Follow a passage back to its page, then check the date, row, and unit around it.',
        (('trace-one-document-through-the-actual-code', 'Follow the source'),
         ('walk-one-chunk-back-to-the-source', 'Inspect a chunk'))),
    '03-ranking-is-not-confidence': ('Read a ranking carefully.', 'Retrieval',
        'Work through a similarity score and identify what it cannot tell you about an answer.',
        (('first-understand-the-exact-calculation', 'Calculate a score'),
         ('top-k-is-a-ranking-budget-not-a-quality-guarantee', 'Understand Top K'))),
    '05-generation-is-not-verification': ('Inspect the answer draft.', 'Generation',
        'Trace evidence into a prompt and distinguish output checks from factual support.',
        (('read-the-prompt-as-a-contract-proposal', 'Read the prompt'),
         ('understand-what-the-validator-actually-rejects', 'Check the output'))),
    '06-evaluation-labels-before-scores': ('Decide what counts as correct.', 'Evaluation',
        'Choose what to judge before computing a metric, then check the financial claim against its source.',
        (('work-a-retrieval-metric-by-hand', 'Work a small example'),
         ('a-financial-rubric-that-a-reviewer-can-actually-use', 'Check the claim'))),
    '07-operational-receipts': ('Follow a browser operation.', 'Browser lab',
        'Run a lexical search, then see which artifacts survive when you clear a question or replace its PDF.',
        (('the-readers-browser-owns-the-work', 'Follow the browser exercise'),
         ('explicit-epoch-cancellation-in-javascript', 'Replay a late result'))),
    '02-contracts-before-services': ('Read the service contract.', 'Python integration',
        'Follow a request through validation, retrieval, and the response a caller can interpret.',
        (('follow-one-http-request', 'Trace a request'),
         ('failure-is-part-of-the-interface', 'Interpret failures'))),
    '08-source-bound-startup': ('Start with explicit sources.', 'Python integration',
        'Follow the prepared inputs and checks that determine what a running service can serve.',
        (('decide-what-the-service-will-serve', 'Choose the inputs'),
         ('leaving-a-feature-off-differs-from-configuring-it-incorrectly', 'Check the configuration'))),
    '09-structured-data-rag': ('Integrate structured tables and tools.', 'Structured data & tools',
        'Recompute a share from all table rows and catch a result drawn from the wrong fiscal year.',
        (('the-limits-of-unstructured-chunk-similarity', 'Check the period'),
         ('deterministic-table-and-sql-tool-paths', 'Read the table trace'))),
    '10-production-scalability': ('Scale ingestion, prefix caching, and multi-level caches.', 'Production scalability',
        'Estimate the throughput of an ingest pipeline and test which serving work a cache can skip.',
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
    '01-two-lifecycles': ('Prepare the report once; a question about the other year needs its own query computation.', 'Reusable passages do not supply a permanently correct answer.'),
    '04-preserve-evidence-before-embedding': ('Trace the Net income row back to the sample PDF and find the heading split across two passages.', 'Both amounts can survive a split even when the unit is cut off.'),
    '03-ranking-is-not-confidence': ('Compare a question with prepared passage representations to obtain ranked candidates.', 'A high similarity score is not a probability that the period and amount are correct.'),
    '05-generation-is-not-verification': ('Assemble the question and selected evidence into a prompt for an answer draft.', 'A valid citation can identify evidence without proving that the draft uses the right year.'),
    '06-evaluation-labels-before-scores': ('Compare the draft with the source row, period, and unit, then record the judgment.', 'This exposed teaching example cannot establish accuracy on unseen financial questions.'),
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
            'Bind every HTTP request to explicit validation, timeouts, and request-ID scoping.',
            'Distinguish semantic abstentions (REFUSE) from transport or runtime outages.',
            'Never hide missing upstream dependencies behind fabricated fallback prose.',
        ),
    },
    '03-ranking-is-not-confidence': {
        'read_time': '10 min read',
        'prereq': ('04-preserve-evidence-before-embedding.html', 'Ch 04 · Ingestion & Spans'),
        'notebook': ('browser-rag/notebook.html#cell-retrieval', 'Open In [4] Hybrid Retrieval'),
        'takeaways': (
            'Apply metadata filters before Top-K scoring so decoy fiscal years never outrank targets.',
            'Combine query transformation (rewrite/HyDE), BM25 + dense RRF, and cross-encoder reranking.',
            'Never equate high cosine similarity rank with factual answer certainty.',
        ),
    },
    '04-preserve-evidence-before-embedding': {
        'read_time': '9 min read',
        'prereq': ('01-two-lifecycles.html', 'Ch 01 · Two Lifecycles'),
        'notebook': ('browser-rag/notebook.html#cell-chunking', 'Open In [2] UTF-16 Chunking'),
        'takeaways': (
            'Preserve UTF-16 source spans and disable destructive normalization during PDF parse.',
            'Keep Markdown/SEC table headers bound inside atomic chunks instead of slicing rows in half.',
            'Pair small child retrieval chunks with rich parent/contextual metadata headers.',
        ),
    },
    '05-generation-is-not-verification': {
        'read_time': '10 min read',
        'prereq': ('03-ranking-is-not-confidence.html', 'Ch 03 · Retrieval & Rerank'),
        'notebook': ('browser-rag/notebook.html#cell-context', 'Open In [5] Context U-Curve'),
        'takeaways': (
            'Reorder selected chunks edges-first ([E1, E3, E5, E4, E2]) to counter lost-in-the-middle drops.',
            'Treat strict schema JSON + citation IDs as claim locators, never truth verification.',
            'Run grounded self-checks before exposing generated drafts to downstream readers.',
        ),
    },
    '06-evaluation-labels-before-scores': {
        'read_time': '11 min read',
        'prereq': ('05-generation-is-not-verification.html', 'Ch 05 · Generation & Citations'),
        'notebook': ('browser-rag/notebook.html#cell-eval', 'Open In [8] RAG Eval & Quiz'),
        'takeaways': (
            'Evaluate Retriever (Context Relevance/Recall/NDCG) independently of Generator faithfulness.',
            'Score across the RAG Triad (20 eval cases) and isolate 4 failure buckets [A..D] before tuning prompts.',
            'Run offline batch judges in Ray Data pipelines rather than blocking online requests.',
        ),
    },
    '07-operational-receipts': {
        'read_time': '9 min read',
        'prereq': ('02-contracts-before-services.html', 'Ch 02 · Service Contracts'),
        'notebook': ('browser-rag/inspector.html#lab-workspace', 'Open the Browser Inspector'),
        'takeaways': (
            'Compare a lexical hit with its page in the bundled example PDF.',
            'Explain why clearing a question retains the source and chunks.',
            'Use runtime, document and operation identities to reject late worker messages.',
        ),
    },
    '08-source-bound-startup': {
        'read_time': '7 min read',
        'prereq': ('07-operational-receipts.html', 'Ch 07 · Browser Operational Lab'),
        'notebook': ('browser-rag/notebook.html#cell-corpus', 'Open In [1] Corpus Snapshot'),
        'takeaways': (
            'Check corpus digests and page references before creating the service.',
            'Ask the lexical and statement endpoints what each can serve.',
            'Replay missing configuration and a one-byte corpus change against the factory.',
        ),
    },
    '09-structured-data-rag': {
        'read_time': '7 min read',
        'prereq': ('06-evaluation-labels-before-scores.html', 'Ch 06 · Evaluation & Batch Ray'),
        'notebook': ('browser-rag/notebook.html#cell-structured', 'Open In [6] Table Tool'),
        'takeaways': (
            'Use the complete set of applicable rows when calculating a share.',
            'Read the returned table ID, period and units before accepting a calculation.',
            'Recognize which checks a separate database integration would need.',
        ),
    },
    '10-production-scalability': {
        'read_time': '8 min read',
        'prereq': ('09-structured-data-rag.html', 'Ch 09 · Structured Data & Tools'),
        'notebook': ('browser-rag/notebook.html#cell-eval', 'Open In [8] Ray Scaling Calc'),
        'takeaways': (
            'Calculate whether parsing, embedding or writing limits ingestion.',
            'Change one Notebook input and calculate the expected effect.',
            'Distinguish a model-list response from first-token latency under load.',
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
    """Provide project references and neighboring chapters for an article."""
    project = next((path for path in PROJECT_PATHS
                    if any(key == slug for key, _, _, _ in path['chapters'])), None)
    if not project:
        return '', ''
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
    opening = (
        '<nav class="chapter-guide-meta project-article-links" aria-label="Related project">'
        f'{relevant_links}</nav>'
    ) if relevant_links else ''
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
        f'<a href="{hrefs[prev_slug]}"><span>Previous Deep-Dive</span>{escape(labels[prev_slug])}</a>'
        if prev_slug in hrefs else f'<a href="blog.html"><span>All {total_posts} Chapters</span>Engineering Blog Hub</a>'
    )
    next_link = (
        f'<a href="{hrefs[next_slug]}"><span>Next Deep-Dive</span>{escape(labels[next_slug])}</a>'
        if next_slug in hrefs else '<a href="atlas.html"><span>Explore related work</span>Project map</a>'
    )
    ending = (
        f'<nav class="chapter-pagination" aria-label="Continue reading">{prev_link}{next_link}</nav>'
        f'<p class="reading-return"><a href="blog.html">Browse all {total_posts} chapters</a> · '
        '<a href="atlas.html">Open Mind-Map Atlas</a> · '
        '<a href="index.html#projects">Back to portfolio</a></p>'
    )
    return opening, ending


def _resolve_doc_href(rel_path, path_prefix=''):
    if path_prefix == '../' and rel_path.startswith('browser-rag/'):
        return rel_path[len('browser-rag/'):]
    return path_prefix + rel_path


def render_docs_tree(*, current_key='', path_prefix='', has_notebook=True,
                     has_systems_lab=False, available_project_blogs=None):
    """Render an overview or the reading path for the current chapter."""
    blog_href = _resolve_doc_href('blog.html', path_prefix)
    atlas_href = _resolve_doc_href('atlas.html', path_prefix)
    utility_slot = (
        '<div class="docs-utility-slot">'
        f'<a class="docs-utility-link" href="{escape(blog_href, quote=True)}">Reading library</a>'
        f'<a class="docs-utility-link" href="{escape(atlas_href, quote=True)}">Project map</a>'
        '</div>'
    )

    pillars_html = []
    matched_pillar = ''
    filtered_pillars = []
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
            filtered_pillars.append((pid, plabel, pcolor, kept))

    for pid, plabel, pcolor, kept in filtered_pillars:
        open_attr = ' open' if pid == matched_pillar else ''
        current_index = next((i for i, item in enumerate(kept) if item[2] == current_key), 0)
        start = max(0, min(current_index - 1, len(kept) - 3))
        first = kept
        more = []
        if len(kept) > 5:
            first = kept[start : start + 3]
            more = kept[:start] + kept[start + 3 :]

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

        more_links = (
            '<details class="docs-path-more">'
            f'<summary>More in {escape(plabel)} ({len(more)})</summary>'
            f'<ul>{render_links(more)}</ul></details>'
            if more else ''
        )
        chapter_count = sum(1 for _, rel, _ in kept if not rel.startswith('browser-rag/'))
        count_label = f'{chapter_count}' if chapter_count else f'{len(kept)}'
        pillars_html.append(
            f'<details class="docs-pillar" name="reading-project" data-pillar="{escape(pid, quote=True)}" '
            f'style="--pillar-color:{escape(pcolor, quote=True)}"{open_attr}>'
            f'<summary><span class="docs-pillar-dot" aria-hidden="true"></span>'
            f'<span class="docs-pillar-name">{escape(plabel)}</span>'
            f'<span class="docs-pillar-count" aria-hidden="true">{count_label}</span></summary>'
            f'<ul>{render_links(first)}</ul>{more_links}'
            '</details>'
        )

    return (
        f'<nav class="docs-tree" aria-label="Engineering reading paths">'
        f'{utility_slot}'
        f'<div class="docs-tree-scroll" data-pillar-accordion>{"".join(pillars_html)}</div>'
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
        label = f'Foundations · Step {position + 1} of {len(BEGINNER_PATH)}'
        next_slug = BEGINNER_PATH[position + 1] if position + 1 < len(BEGINNER_PATH) else extra_chain[0]
        previous = BEGINNER_PATH[position - 1] if position else None
    else:
        label = category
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
              '<p class="reading-return"><a href="browser-rag/index.html">All paths and key terms</a> · '
              '<a href="browser-rag/inspector.html">Open the browser lab</a></p>')
    return opening, ending


def guide_teaser():
    return ('<section class="guide-teaser" aria-label="Beginner RAG guide">'
            '<p class="reading-kicker">NEW TO RAG?</p><h2>Start with the whole picture.</h2>'
            '<p>Ten structured chapters, an 8-cell visual Jupyter notebook, and a client-side WebGPU PDF lab.</p>'
            '<a class="reading-button" href="browser-rag/index.html">Explore the reading guide</a></section>')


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
             'Grass · Prefer one project or restrict the room',
             'Run the same phrase in two lookup modes. Inspect the matched words and see which passage is eligible to support the answer.'),
            ('blog-weflow-07-context-in-a-real-workflow.html', '',
             'Forge and Grass · Recall a project decision',
             'Ask the same question in two rooms. Check which room may read the handoff and which revision gives the current decision.'),
            ('blog-weflow-02-rbac-ledger.html', 'weflow-rbac-prefilter-figure',
             'WeFlow-Harness · Filter by the caller',
             'Change the caller in the browser exercise and compare candidate counts before and after ranking.'),
        )),
        ('source-applicability', 'Does this evidence apply to the question?', '#002fa7', (
            ('03-ranking-is-not-confidence.html', '',
             'Financial RAG · Find the right reporting period',
             'Compare lexical and semantic ranking, then check whether a top result answers the requested period.'),
            ('blog-zebra-techdocs.html', 'work-the-same-check-on-two-real-cases',
             'Forge × Zebra TechDocs · Resolve a version mismatch',
             'Compare a support report with the vendor guide for the exact product and version before editing the documentation.'),
            ('blog-cs496-02-audit-the-receipt.html', '',
             'CS 496 Evidence Agent · Check what the receipt verifies',
             'Follow a support claim back to the passage and the device prerequisites needed to apply it.'),
        )),
        ('request-tracing', 'Which step lost the evidence?', '#c2410c', (
            ('blog-strata-05-context-to-generation.html', '',
             'Local LLM Systems · Follow the answer across services',
             'Inspect which candidate IDs and passages reached generation. Reproduce missing evidence, a model timeout and an unsupported answer separately.'),
            ('blog-strata-06-serving-identity.html', '',
             'Local LLM Systems · Identify the service that replied',
             'Follow a fallback response into the usage ledger and attribute token counts to the service that did the work.'),
            ('blog-weflow-04-production-ops.html', 'show-a-successful-read-even-when-another-source-is-blocked',
             'Operator console · Keep independent results',
             'Replay a real integration fault where one slow source held back an independent result.'),
            ('blog-weflow-08-qualify-one-record.html', '',
             'Forge · Recover an incomplete lead assessment',
             'Compare a truncated batch with per-company calls. Separate a score of zero from an absent assessment.'),
        )),
        ('result-checks', 'What does the result actually establish?', '#4f46e5', (
            ('06-evaluation-labels-before-scores.html', '',
             'Financial RAG · Audit the evaluation label',
             'Inspect a result where document relevance passed even though the chosen table period was wrong.'),
            ('blog-zebra-03-rank-the-right-faq.html', '',
             'Zebra TechDocs · Inspect a ranking regression',
             'Compare three archived DataWedge queries and see the regression that an unchanged top-1 total hid.'),
            ('blog-osef-video-evidence.html', 'follow-two-saved-predictions',
             'OSEF · Check a plan against a video',
             'Use a figure from the paper to check if one reference supports the action sequence, source video and interval together.'),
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
        '<p>Compare document search, scoped recall, version checks, model serving, and video evidence. '
        f'<a href="{path_prefix}blog.html?topic=retrieval-evidence#blog-directory">Browse retrieval and evidence articles</a>.</p>'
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
        'Embedding and generation are optional, explicit actions. They require compatible browser hardware and can involve large downloads. The uncached generator assets total about 816 MB. Treat any generated answer as an unverified draft.'
        if public_release else
        'Embedding is an optional, explicit action that downloads model assets and requires compatible browser hardware. Qwen generation is disabled in this local build. The public profile enables a separate generation stage; it is not part of this source-check exercise.'
    )
    cards = []
    for ordinal, slug in enumerate(BEGINNER_PATH, 1):
        title, category, goal, _ = CHAPTERS[slug]
        example, limit = EXAMPLE_THREADS[slug]
        cards.append(f'''<li><a class="path-card" href="../{slug}.html">
<span class="path-number" aria-hidden="true">0{ordinal}</span><div>
<p class="reading-kicker">{escape(category)} · Chapter {slug[:2]}</p>
<h3>{escape(title)}</h3><p>{escape(goal)}</p><span class="path-action">Read the lesson</span>
<p class="path-example"><strong>Try this.</strong> {escape(example)}</p><p class="path-limit">{escape(limit)}</p>
</div></a></li>''')
    notebook_hero_card = (
        '<section class="rag-launch-card" aria-labelledby="rag-launch-title">'
        '<p class="reading-kicker">INTERACTIVE JUPYTER RAG LAB · ZERO DOWNLOADS</p>'
        '<h2 id="rag-launch-title">Run all 8 glass-box RAG stages live in your browser.</h2>'
        '<p>Step through <strong>64 multi-domain documents</strong>, table-safe UTF-16 chunking, 64-d vs 384-d vectors, Dense/BM25/Hybrid RRF fusion, context ordering, SQL tables, claim checks, and a <strong>48-query evaluation harness</strong> — with Shift+Enter cell execution and raw intermediate JSON.</p>'
        '<ol class="rag-launch-pills" aria-label="8 notebook pipeline cells">'
        '<li><span>In [1]</span> Corpus (64 Docs)</li><li><span>In [2]</span> UTF-16 Chunking</li>'
        '<li><span>In [3]</span> Vectors &amp; PCA</li><li><span>In [4]</span> Hybrid RRF</li>'
        '<li><span>In [5]</span> Context Order</li><li><span>In [6]</span> SQL Table Tool</li>'
        '<li><span>In [7]</span> Claim Check</li><li><span>In [8]</span> 48-Query Eval</li>'
        '</ol>'
        '<div class="reading-actions">'
        '<a class="reading-button" href="notebook.html">Launch 8-Cell Jupyter RAG Notebook (64 Docs) →</a>'
        '<a class="reading-button reading-button-secondary" href="notebook.html#nb-source-example">Try public project notes</a><a class="reading-button reading-button-secondary" href="inspector.html">Open Local PDF / WebGPU Inspector →</a>'
        '</div>'
        '<p class="rag-launch-note">Static field guide page — no model runs on this page. Launching the notebook runs instant deterministic JS cells locally; optional WebGPU models download only on explicit click inside the lab.</p>'
        '</section>'
        if has_notebook else ''
    )
    notebook_hero_cta = ('<a class="reading-button" href="notebook.html">Launch 8-Cell Jupyter RAG Notebook →</a>'
                         if has_notebook else '<a class="reading-button" href="../01-two-lifecycles.html">Start the first lesson</a>')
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
        '<figcaption>Architecture Triad · Choosing between RAG, Fine-Tuning, and Long-Context Prompting. '
        '<a href="../figures/00-rag-vs-finetuning-longcontext.svg">Open full-size SVG →</a> · '
        '<a href="../figures/00-rag-vs-finetuning-longcontext.drawio">Editable Draw.io XML →</a></figcaption>'
        '</figure>'
        if has_triad_figure else ''
    )
    return '''<section class="rag-guide-hero" aria-labelledby="guide-title">
<div class="rag-hero-copy"><p class="reading-kicker">THE RAG FIELD GUIDE / ZHENTONG YE</p>
<h1 id="guide-title">From a document<br>to an answer<br><em>you can inspect.</em></h1>
<p class="rag-intro">Follow the financial lab for a worked example of document RAG. The projects below show how the same idea changes when evidence must respect a chat scope, match a product version or reach a separate model service.</p>
<div class="reading-actions">''' + notebook_hero_cta + '''<a class="reading-button reading-button-secondary" href="../01-two-lifecycles.html">Start the first lesson</a><a href="#reading-path">See the five-step path</a>''' + evidence_jump + '''</div>
<p class="rag-meta">5 foundation lessons · 5 deeper dives''' + notebook_summary_line + ''' · No setup to read</p><p class="runtime-summary"><strong>Browser lab:</strong> ''' + browser_scope + '''<br><strong>Separate Python paths:</strong> BGE evidence-only baseline; installed TF-IDF retrieval and optional source-cell selection, not generated answers.</p></div>
<figure class="evidence-map" aria-labelledby="evidence-map-title">
<figcaption id="evidence-map-title">THE IDEA IN THREE STAGES</figcaption>
<ol><li><span class="map-number">01</span><div><strong>Your document</strong><p>Keep the text connected to its page.</p><div class="map-paper" aria-hidden="true"><i></i><i></i><i></i><i></i></div></div></li>
<li><span class="map-number">02</span><div><strong>Retrieved passages</strong><p>Find candidates for one question.</p><span class="map-tag">Source page + exact quote</span></div></li>
<li><span class="map-number">03</span><div><strong>An answer draft</strong><p>Check the claim against its source.</p><span class="map-tag map-warning">Still needs verification</span></div></li></ol>
<p class="map-caption">Concept map only. No model runs on this page.</p></figure></section>
''' + evidence_track + notebook_hero_card + '''

<section class="source-exercise" id="source-exercise-title" aria-labelledby="source-exercise-heading">
<div><p class="reading-kicker">TRY THE IDEA BEFORE THE CODE</p>
<h2 id="source-exercise-heading">The right row.<br>The right year.</h2>
<p>How much net income did the company report for the year ended January 31, 2025? Include the unit in your answer.</p>
<p class="example-label">Fictional teaching example. The figures were written for this guide.</p></div>
<div>
<div class="reading-table" role="region" aria-label="Fictional Net income table" tabindex="0">
<p class="table-hint">Dollars in millions · scroll horizontally if needed</p>
<table><thead><tr><th scope="col">Metric</th><th scope="col">Jan 31, 2025</th><th scope="col">Jan 31, 2024</th></tr></thead>
<tbody><tr><th scope="row">Net income</th><td>240</td><td>180</td></tr></tbody></table></div>
<details><summary>Check your reasoning</summary>
<p>Net income was <strong>240 million dollars</strong>. The 2025 column gives 240, and the heading supplies the unit. The 2024 column gives 180. The table leaves the currency code unspecified.</p></details>
<h3>What if the unit is missing?</h3>
<p>In a different table, a passage shows <code>Revenue | 240 | 180</code>. Can you report FY2025 revenue in dollars? What would you check first?</p>
<p><a href="../04-preserve-evidence-before-embedding.html#your-learning-task">Inspect both passages in Chapter 04</a></p>
<details><summary>Check the revenue question</summary>
<p>Find the original table. Check that 240 falls under FY2025 in the Revenue row and look for the currency and scale. If the heading says USD thousands, the amount is <strong>$240,000</strong>. Without the unit, leave the dollar amount unresolved.</p></details>
</div></section>
<section class="rag-guide-section" id="reading-path" aria-labelledby="path-title">
<div class="guide-section-heading"><p class="reading-kicker">01 / BUILD THE MENTAL MODEL</p><h2 id="path-title">Five checks for a financial answer</h2>
<p>Read in this order on your first visit. The chapter numbers preserve the original series; the steps follow the path from source to evaluation. These are reading steps, not the lab's operation stages.</p></div>
<ol class="reading-path">''' + ''.join(cards) + '''</ol></section>
<section class="rag-guide-section rag-practice" aria-labelledby="practice-title">
<div><p class="reading-kicker">02 / TRY BOTH INTERACTIVE WORKSPACES</p><h2 id="practice-title">Start small.<br>Inspect every calculation.</h2>
<p>Step through the preloaded 64-document, 48-query 8-cell Jupyter RAG Notebook with zero downloads, or parse a local PDF and verify UTF-16 spans directly in the WebGPU lab.</p>
<div class="reading-actions"><a class="reading-button" href="inspector.html">Open the browser lab</a>''' + notebook_practice_cta + '''</div></div>
<ol class="practice-steps"><li><strong>Predict.</strong> Find one answer-bearing sentence in the PDF or compare chunking and BM25 vs Dense retrieval in the 8-cell notebook.</li>
<li><strong>Inspect.</strong> Select the PDF in the lab and build chunks. Compare one chunk with the original sentence and page.</li>
<li><strong>Explain.</strong> What survived the extraction? What would you still need to check before accepting an answer?</li></ol>
<p class="practice-boundary">''' + model_scope + '''</p></section>
<section class="rag-guide-section" aria-labelledby="terms-title"><div class="guide-section-heading"><p class="reading-kicker">03 / A FEW WORDS TO KEEP NEARBY</p><h2 id="terms-title">The terms, in plain language.</h2></div>
<dl class="rag-glossary"><div><dt>Chunk</dt><dd>A passage prepared from a document. Its source mapping lets you trace it back to the original text.</dd></div>
<div><dt>Embedding</dt><dd>A numerical representation used to compare a question with passages. Similarity does not establish truth.</dd></div>
<div><dt>Retrieval</dt><dd>Selecting and ranking candidate passages for a question.</dd></div>
<div><dt>Context</dt><dd>The selected evidence assembled for the model. Missing or unsuitable evidence can limit the answer.</dd></div>
<div><dt>Citation</dt><dd>A reference to retained evidence. Check whether that evidence supports the particular claim.</dd></div>
<div><dt>Receipt</dt><dd>A record of an operation's inputs, settings, and outcome. Read its stated scope before drawing conclusions.</dd></div></dl></section>
<section class="rag-guide-section" aria-labelledby="deeper-title"><div class="guide-section-heading"><p class="reading-kicker">04 / FOUR ANYSCALE RAG PILLARS</p><h2 id="deeper-title">Choose your architecture pillar.</h2></div>
''' + triad_figure + '''
<div class="deeper-paths">
<div><p class="reading-kicker">PILLAR 1 · QUALITY IMPROVEMENT</p><h3>Ingestion, Hybrid Search &amp; Context</h3><p>Keep UTF-16 table provenance intact, pair BM25 + dense RRF, and reorder evidence to resist lost-in-the-middle drops.</p><a href="../04-preserve-evidence-before-embedding.html">Ch 04 · Data ingestion &amp; chunking</a><a href="../03-ranking-is-not-confidence.html">Ch 03 · Retrieval &amp; hybrid search</a><a href="../05-generation-is-not-verification.html">Ch 05 · Generation &amp; citations</a></div>
<div><p class="reading-kicker">PILLAR 2 · EVALUATION &amp; BATCH RAY</p><h3>Labels Before Scores &amp; Batch Judges</h3><p>Compute retrieval recall/NDCG alongside faithfulness rubrics and understand online vs batch Ray Data evaluators.</p><a href="../06-evaluation-labels-before-scores.html">Ch 06 · Evaluation &amp; batch Ray</a>''' + ('<a href="notebook.html#cell-eval">Try In [8] Automated Eval →</a>' if has_notebook else '') + '''</div>
<div><p class="reading-kicker">PILLAR 3 · STRUCTURED DATA &amp; TOOLS</p><h3>Tables, SQL Routing &amp; Schemas</h3><p>Recognize when vector similarity fails exact numeric lookups and pair RAG with deterministic table/SQL tools.</p><a href="../09-structured-data-rag.html">Ch 09 · Structured data &amp; tools</a>''' + ('<a href="notebook.html#cell-structured">Try In [6] SQL Table Tool →</a>' if has_notebook else '') + '''</div>
<div><p class="reading-kicker">PILLAR 4 · PRODUCTION &amp; CONTRACTS</p><h3>Ray Scaling, Caching &amp; Contracts</h3><p>Design heterogeneous CPU/GPU pipelines, KV prefix affinity, HTTP error boundaries, and source-bound startup.</p><a href="../10-production-scalability.html">Ch 10 · Production scalability</a><a href="../02-contracts-before-services.html">Ch 02 · Service contracts</a><a href="../07-operational-receipts.html">Ch 07 · Browser operations</a><a href="../08-source-bound-startup.html">Ch 08 · Source-bound startup</a></div>
</div></section>
<section class="guide-evidence-note" aria-label="How to read the evidence"><h2>Keep the evidence in view.</h2>
<p>The notes distinguish fictional teaching examples, controlled tests, and dated model runs. These support different claims. The Python service and browser lab use different runtimes; neither a test count nor a generated citation establishes financial accuracy.</p>
<p>Diagram workflows and lifecycle boundaries draw directly on <a href="https://docs.anyscale.com/rag">Anyscale’s RAG architecture documentation</a> and the <a href="https://www.anyscale.com/blog/rag-pipelines-how-to">production RAG pipeline guide</a>, with editable Draw.io and static SVG source pairs embedded across Chapters 01–10.</p>
<p>Find the curriculum, project chapters and archived observations in the reading library. <a href="../blog.html">Browse the complete blog</a>.</p></section>'''
