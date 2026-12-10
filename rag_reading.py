"""Additive reading aids for the existing RAG notes. No runtime or model work."""
from html import escape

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
        'Inspect what each operation produced, who owns it, and what happens when the question changes.',
        (('the-readers-browser-owns-the-work', 'Find the responsibilities'),
         ('a-public-model-run-with-its-evidence-preserved', 'Read a dated run'))),
    '02-contracts-before-services': ('Read the service contract.', 'Python integration',
        'Follow a request through validation, retrieval, and the response a caller can interpret.',
        (('follow-one-http-request', 'Trace a request'),
         ('failure-is-part-of-the-interface', 'Interpret failures'))),
    '08-source-bound-startup': ('Start with explicit sources.', 'Python integration',
        'Follow the prepared inputs and checks that determine what a running service can serve.',
        (('decide-what-the-service-will-serve', 'Choose the inputs'),
         ('leaving-a-feature-off-differs-from-configuring-it-incorrectly', 'Check the configuration'))),
    '09-structured-data-rag': ('Integrate structured tables and tools.', 'Structured data & tools',
        'Separate unstructured semantic lookup from deterministic SQL/table execution and numeric synthesis.',
        (('the-limits-of-unstructured-chunk-similarity', 'Unstructured limits'),
         ('deterministic-table-and-sql-tool-paths', 'Tool & SQL paths'))),
    '10-production-scalability': ('Scale ingestion, prefix caching, and multi-level caches.', 'Production scalability',
        'Split CPU preprocessing from GPU embedding actors, align prompts for KV prefix caching, and guard semantic cache keys.',
        (('heterogeneous-cpu-gpu-ingestion-pipelines', 'CPU/GPU ingestion'),
         ('prefix-caching-and-multi-level-cache-design', 'Prefix & multi-level caching'))),
}

DOCS_TREE_GROUPS = (
    ('Overview & Labs', (
        ('RAG Field Guide', 'browser-rag/index.html', 'rag-guide'),
        ('Jupyter RAG Notebook', 'browser-rag/notebook.html', 'rag-notebook'),
        ('WebGPU PDF Lab', 'browser-rag/inspector.html', 'rag-lab'),
        ('01 · RAG Basics & Lifecycles', '01-two-lifecycles.html', '01-two-lifecycles'),
    )),
    ('Quality Improvement', (
        ('04 · Data Ingestion & Chunking', '04-preserve-evidence-before-embedding.html', '04-preserve-evidence-before-embedding'),
        ('03 · Retrieval & Hybrid Search', '03-ranking-is-not-confidence.html', '03-ranking-is-not-confidence'),
        ('05 · Generation & Citations', '05-generation-is-not-verification.html', '05-generation-is-not-verification'),
    )),
    ('Structured Data & Eval', (
        ('09 · Structured Data & Tools', '09-structured-data-rag.html', '09-structured-data-rag'),
        ('06 · Evaluation & Batch Ray', '06-evaluation-labels-before-scores.html', '06-evaluation-labels-before-scores'),
    )),
    ('Production & Service', (
        ('10 · Production Scalability', '10-production-scalability.html', '10-production-scalability'),
        ('02 · Service Contracts', '02-contracts-before-services.html', '02-contracts-before-services'),
        ('07 · Browser Operational Lab', '07-operational-receipts.html', '07-operational-receipts'),
        ('08 · Source-Bound Startup', '08-source-bound-startup.html', '08-source-bound-startup'),
    )),
)

EXAMPLE_THREADS = {
    '01-two-lifecycles': ('Prepare the report once; a question about the other year needs its own query computation.', 'Reusable passages do not supply a permanently correct answer.'),
    '04-preserve-evidence-before-embedding': ('Extract the table and keep the 240 value connected to its row, date, unit, and source page.', 'A retained number alone does not preserve the table relationship.'),
    '03-ranking-is-not-confidence': ('Compare a question with prepared passage representations to obtain ranked candidates.', 'A high similarity score is not a probability that the period and amount are correct.'),
    '05-generation-is-not-verification': ('Assemble the question and selected evidence into a prompt for an answer draft.', 'A valid citation can identify evidence without proving that the draft uses the right year.'),
    '06-evaluation-labels-before-scores': ('Compare the draft with the source row, period, and unit, then record the judgment.', 'This exposed teaching example cannot establish accuracy on unseen financial questions.'),
}

READING_META = {
    '01-two-lifecycles': {
        'read_time': '9 min read',
        'prereq': ('browser-rag/index.html', 'RAG Field Guide'),
        'notebook': ('browser-rag/notebook.html#cell-corpus', 'Open In [1] Corpus Explorer'),
        'takeaways': (
            'Split offline ingestion and embedding from online query retrieval and generation.',
            'Freeze SHA-256 document IDs and cache weights so follow-up questions reuse artifacts.',
            'Recognize when RAG wins cleanly over fine-tuning or brute-force long context.',
        ),
    },
    '02-contracts-before-services': {
        'read_time': '8 min read',
        'prereq': ('01-two-lifecycles.html', 'Ch 01 · Two Lifecycles'),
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
            'Score across the RAG Triad and isolate 4 failure buckets [A..D] before tuning prompts.',
            'Run offline batch judges in Ray Data pipelines rather than blocking online requests.',
        ),
    },
    '07-operational-receipts': {
        'read_time': '9 min read',
        'prereq': ('06-evaluation-labels-before-scores.html', 'Ch 06 · Evaluation & Batch Ray'),
        'notebook': ('browser-rag/notebook.html#cell-vectors', 'Open In [3] Vector Inspector'),
        'takeaways': (
            'Execute parsing, chunking, and WebGPU embeddings locally inside dedicated browser workers.',
            'Keep asynchronous job ownership and cancellation scoped cleanly to single UI actions.',
            'Pin exact runtime/model bytes and inspect every failure boundary on the device.',
        ),
    },
    '08-source-bound-startup': {
        'read_time': '7 min read',
        'prereq': ('02-contracts-before-services.html', 'Ch 02 · Service Contracts'),
        'notebook': ('browser-rag/notebook.html#cell-corpus', 'Open In [1] Corpus Snapshot'),
        'takeaways': (
            'Make startup load immutable, explicitly scoped document snapshots before serving traffic.',
            'Differentiate disabled optional features cleanly from misconfigured runtime states.',
            'Keep fiscal period keys and structured statement cells explicit at initialization time.',
        ),
    },
    '09-structured-data-rag': {
        'read_time': '7 min read',
        'prereq': ('04-preserve-evidence-before-embedding.html', 'Ch 04 · Ingestion & Spans'),
        'notebook': ('browser-rag/notebook.html#cell-structured', 'Open In [6] SQL & Table Tool'),
        'takeaways': (
            'Route exact arithmetic, sums, shares, and joins to sandboxed SQL/table tools instead of prose chunks.',
            'Serialize rows with typed metadata filters so dense/BM25 lookups respect fiscal periods.',
            'Enforce read-only SQL schemas, query timeouts, and unit consistency before returning numbers.',
        ),
    },
    '10-production-scalability': {
        'read_time': '8 min read',
        'prereq': ('06-evaluation-labels-before-scores.html', 'Ch 06 · Evaluation & Batch Ray'),
        'notebook': ('browser-rag/notebook.html#cell-eval', 'Open In [8] Ray Scaling Calc'),
        'takeaways': (
            'Separate CPU PDF parsing workers from stateful GPU embedding actors via Ray Data.',
            'Decouple embedding inference from Vector DB indexing using immutable Parquet checkpoints.',
            'Place static prompt prefixes first with PrefixCacheAffinityRouter and qualifier-keyed caches.',
        ),
    },
}


def _resolve_doc_href(rel_path, path_prefix=''):
    if path_prefix == '../' and rel_path.startswith('browser-rag/'):
        return rel_path[len('browser-rag/'):]
    return path_prefix + rel_path


def render_docs_tree(*, current_key='', path_prefix='', has_notebook=True):
    """Render the Anyscale-inspired 4-section RAG documentation tree for side/mobile rails."""
    groups_html = []
    for group_title, items in DOCS_TREE_GROUPS:
        links = []
        for label, rel_path, key in items:
            if key == 'rag-notebook' and not has_notebook:
                continue
            href = _resolve_doc_href(rel_path, path_prefix)
            current = ' aria-current="page"' if key == current_key else ''
            links.append(f'<li><a href="{escape(href, quote=True)}"{current}>{escape(label)}</a></li>')
        groups_html.append(
            f'<div class="docs-tree-group"><p class="docs-tree-title">{escape(group_title)}</p>'
            f'<ul>{"".join(links)}</ul></div>'
        )
    cta_html = (
        f'<a class="docs-cta-pill" href="{escape(_resolve_doc_href("browser-rag/notebook.html", path_prefix), quote=True)}">Try RAG Notebook →</a>'
        if has_notebook else ''
    )
    return f'<nav class="docs-tree" aria-label="RAG documentation">{cta_html}{"".join(groups_html)}</nav>'


def chapter_aids(slug, *, has_notebook=True):
    """Return an orientation panel and end navigation without changing authored text."""
    if slug not in CHAPTERS:
        return '', ''
    title, category, goal, stops = CHAPTERS[slug]
    extra_chain = (
        '07-operational-receipts',
        '09-structured-data-rag',
        '10-production-scalability',
        '02-contracts-before-services',
        '08-source-bound-startup',
    )
    if slug in BEGINNER_PATH:
        position = BEGINNER_PATH.index(slug)
        label = f'Foundations · Step {position + 1} of {len(BEGINNER_PATH)}'
        next_slug = BEGINNER_PATH[position + 1] if position + 1 < len(BEGINNER_PATH) else '07-operational-receipts'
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


def render_guide(*, public_release=False, has_notebook=True, has_triad_figure=True):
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
<p class="path-example"><strong>Follow the example:</strong> {escape(example)}</p><p class="path-limit"><strong>Keep in mind:</strong> {escape(limit)}</p>
</div></a></li>''')
    notebook_hero_cta = ('<a class="reading-button reading-button-secondary" href="notebook.html">Interactive RAG Notebook</a>'
                         if has_notebook else '')
    notebook_practice_cta = (' <a class="reading-action-link" href="notebook.html">Explore 8-cell Jupyter Notebook →</a>'
                             if has_notebook else '')
    notebook_summary_line = (' · Interactive 8-cell notebook' if has_notebook else '')
    triad_figure = (
        '<figure class="kunling-figure" id="rag-vs-finetuning-longcontext-figure">'
        '<div class="diagram-scroll-frame">'
        '<img src="../figures/00-rag-vs-finetuning-longcontext.svg" '
        'alt="Decision triad comparing RAG Pipeline, Fine-Tuning LoRA, and Long-Context Prompting across knowledge update cost, latency, and citation auditability." loading="lazy">'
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
<p class="rag-intro">Learn retrieval-augmented generation (RAG) across Anyscale’s 4 engineering pillars: follow a document through preparation, retrieval, structured tools, generation verification, evaluation, and production scaling.</p>
<div class="reading-actions"><a class="reading-button" href="../01-two-lifecycles.html">Start the first lesson</a>''' + notebook_hero_cta + '''<a href="#reading-path">See the five-step path</a></div>
<p class="rag-meta">5 foundation lessons · 5 deeper dives''' + notebook_summary_line + ''' · No setup to read</p><p class="runtime-summary"><strong>Browser lab:</strong> ''' + browser_scope + '''<br><strong>Separate Python paths:</strong> BGE evidence-only baseline; installed TF-IDF retrieval and optional source-cell selection, not generated answers.</p></div>
<figure class="evidence-map" aria-labelledby="evidence-map-title">
<figcaption id="evidence-map-title">THE IDEA IN THREE STAGES</figcaption>
<ol><li><span class="map-number">01</span><div><strong>Your document</strong><p>Keep the text connected to its page.</p><div class="map-paper" aria-hidden="true"><i></i><i></i><i></i><i></i></div></div></li>
<li><span class="map-number">02</span><div><strong>Retrieved passages</strong><p>Find candidates for one question.</p><span class="map-tag">Source page + exact quote</span></div></li>
<li><span class="map-number">03</span><div><strong>An answer draft</strong><p>Check the claim against its source.</p><span class="map-tag map-warning">Still needs verification</span></div></li></ol>
<p class="map-caption">Concept map only. No model runs on this page.</p></figure></section>

<section class="source-exercise" aria-labelledby="source-exercise-title"><div><p class="reading-kicker">TRY THE IDEA BEFORE THE CODE</p><h2 id="source-exercise-title">The right row.<br>The right year.</h2><p>A question asks for Net income for the year ended January 31, 2025. Which value answers it, and what unit must you keep?</p><p class="example-label">Fictional teaching example from Chapter 04. These are not NVIDIA figures or model output.</p></div><div><div class="reading-table" role="region" aria-label="Fictional Net income table" tabindex="0"><p class="table-hint">Dollars in millions · scroll horizontally if needed</p><table><thead><tr><th scope="col">Metric</th><th scope="col">Jan 31, 2025</th><th scope="col">Jan 31, 2024</th></tr></thead><tbody><tr><th scope="row">Net income</th><td>240</td><td>180</td></tr></tbody></table></div><details><summary>Check your reasoning</summary><p>The candidate is <strong>240 million dollars (currency code unspecified)</strong>. The value 180 belongs to the previous year. A passage can mention the right metric while carrying the wrong period. Keep the row, date, and unit together when you inspect the source.</p><a href="../04-preserve-evidence-before-embedding.html">Follow this example through chunking</a></details></div></section>
<section class="rag-guide-section" id="reading-path" aria-labelledby="path-title">
<div class="guide-section-heading"><p class="reading-kicker">01 / BUILD THE MENTAL MODEL</p><h2 id="path-title">One question. Five useful distinctions.</h2>
<p>Read in this order on your first visit. The chapter numbers preserve the original series; the steps follow the path from source to evaluation. These are reading steps, not the lab's operation stages.</p></div>
<ol class="reading-path">''' + ''.join(cards) + '''</ol></section>
<section class="rag-guide-section rag-practice" aria-labelledby="practice-title">
<div><p class="reading-kicker">02 / TRY BOTH INTERACTIVE WORKSPACES</p><h2 id="practice-title">Start small.<br>Inspect every calculation.</h2>
<p>Step through the preloaded 20-document 8-cell Jupyter RAG Notebook with zero downloads, or parse a local PDF and verify UTF-16 spans directly in the WebGPU lab.</p>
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
<div><p class="reading-kicker">PILLAR 2 · STRUCTURED DATA &amp; TOOLS</p><h3>Tables, SQL Routing &amp; Schemas</h3><p>Recognize when vector similarity fails exact numeric lookups and pair RAG with deterministic table/SQL tools.</p><a href="../09-structured-data-rag.html">Ch 09 · Structured data &amp; tools</a>''' + ('<a href="notebook.html#cell-structured">Try In [6] SQL Table Tool →</a>' if has_notebook else '') + '''</div>
<div><p class="reading-kicker">PILLAR 3 · EVALUATION &amp; BATCH RAY</p><h3>Labels Before Scores &amp; Batch Judges</h3><p>Compute retrieval recall/NDCG alongside faithfulness rubrics and understand online vs batch Ray Data evaluators.</p><a href="../06-evaluation-labels-before-scores.html">Ch 06 · Evaluation &amp; batch Ray</a>''' + ('<a href="notebook.html#cell-eval">Try In [8] Automated Eval →</a>' if has_notebook else '') + '''</div>
<div><p class="reading-kicker">PILLAR 4 · PRODUCTION &amp; CONTRACTS</p><h3>Ray Scaling, Caching &amp; Contracts</h3><p>Design heterogeneous CPU/GPU pipelines, KV prefix affinity, HTTP error boundaries, and source-bound startup.</p><a href="../10-production-scalability.html">Ch 10 · Production scalability</a><a href="../02-contracts-before-services.html">Ch 02 · Service contracts</a><a href="../07-operational-receipts.html">Ch 07 · Browser operations</a><a href="../08-source-bound-startup.html">Ch 08 · Source-bound startup</a></div>
</div></section>
<section class="guide-evidence-note" aria-label="How to read the evidence"><h2>Keep the evidence in view.</h2>
<p>The notes distinguish fictional teaching examples, controlled tests, and dated model runs. These support different claims. The Python service and browser lab use different runtimes; neither a test count nor a generated citation establishes financial accuracy.</p>
<p>Diagram workflows and lifecycle boundaries draw directly on <a href="https://docs.anyscale.com/rag">Anyscale’s RAG architecture documentation</a> and the <a href="https://www.anyscale.com/blog/rag-pipelines-how-to">production RAG pipeline guide</a>, with editable Draw.io and static SVG source pairs embedded across Chapters 01–10.</p>
<p>All ten curriculum chapters, technical details, and archived historical observations remain available. <a href="../journal.html">Browse the complete journal</a>.</p></section>'''
