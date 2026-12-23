"""Short project introductions and diagram captions, keyed by public résumé slug."""
from html import escape
import re


# Title, responsibility, what is visible in the drawing.
CASES = {
    'agent-continue': (
        'Following a command from browser to Linux',
        'Developers running multi-step AI tasks from a browser often see a green "connected" badge even when a command never reaches their Linux machine. As creator and maintainer at Spartina Technology, I built a Manifest V3 browser extension, a Windows bridge over OpenSSH, and a six-layer self-test (L1–L6) that separates local bridge health, key pairing, pause locks, and remote execution. Running the self-test returns distinct HTTP 403, 423, and skipped-probe statuses so users pinpoint the exact failing hop instead of reinstalling blindly.',
        'Windows rejects the browser’s key before anything reaches Linux, so pairing on Windows is the first place to check.'),
    'artisk-agent-product': (
        'One case history for four specialists',
        'When a customer case moved between specialists at Artisk, switching screens forced teams to re-read notes and ask customers to repeat themselves. During my summer software engineering internship at Artisk Inc., I built four React/TypeScript specialist views that carry structured case state across handoffs and modeled a 180-node, 571-edge concept graph behind recommendations. My teammates and I wrote 41 architecture and citation tests that block unsupported claims before they reach a user.',
        'Each specialist sees the same case through a different view. My teammates and I wrote 41 checks for the app’s structure and citations.'),
    'browser-rag-evidence-inspector': (
        'Keeping search highlights on the right PDF',
        'When a reader switches PDFs while a local search is still running, a late async reply can paint highlights onto the wrong document. For my Northwestern CS 381 individual project, I split status projection, record-pane lifetime, and query bindings into three modules and tagged every document and search with its own ID. Eight ownership regression tests and a native Windows Chromium smoke check confirm that stale results drop silently while the active file stays clean.',
        'A reader switches to file B while the search in A is still running. The old result arrives too late to change the screen.'),
    'cs496-support-evidence-gate': (
        'Checking a device before suggesting a fix',
        'Support assistants often surface fluent troubleshooting steps written for a different hardware model or OS release, sending technicians down dead ends. Independently of our Forge team practicum, I built this Northwestern CS 496 Python prototype to evaluate product, OS, and memory preconditions with three-valued logic before any prompt reaches a model. Missing specs trigger a targeted follow-up question, incompatible versions halt pre-generation, and every run writes an offline JSON receipt with network calls disabled.',
        'If the version is missing, the assistant asks for it. If the guide covers a different version, the assistant stops.'),
    'debate-engine': (
        'Does the order of two answers change a review?',
        'Single-pass LLM judges often miss edge-case objections or silently favor whichever answer appears first on the page. With co-author JerryshuaiwuDong, I built DebateEngine (PyPI v0.2.0) to structure multi-agent critiques with Pydantic schemas, preserve minority dissent, and export SARIF alerts; I independently built ReviewReceipt in React, TypeScript, and Hono to hide authors and swap display order across raters. Locked two-ballot reveals and Critique Implementation Score checks verify whether revisions address real objections and whether human preferences survive order flips.',
        'The reviewer sees the answers in both orders, with the authors hidden. I match each vote to the original answer before comparing them.'),
    'financial-rag': (
        'Finding the number behind a financial answer',
        'Financial tables place multiple fiscal years on the same row, so keyword search can return a real figure from the wrong period with no easy way to verify it. I built a Python retrieval API and a browser-native WebGPU PDF lab that preserve exact page numbers and UTF-16 character offsets while keeping answer generation optional behind a refusal gate. Opening any citation jumps directly to the highlighted table row in the PDF, backed by a 64-document, 48-query notebook evaluation.',
        'In this sample report, both years share a row. The column heading tells us which number to use.'),
    'heterogeneous-systems': (
        'Running a large model on a 24 GB graphics card',
        'Teams running sparse 125B-parameter MoE models on a single 24 GB GPU face out-of-memory crashes and stalled agent loops whenever long contexts or burst media jobs compete for VRAM. Alongside Yingda Yu at Spartina Technology, I mapped hot experts into 24 GB VRAM with cold weights in 250 GiB DDR5 and INT8 KV caching, routed clients across a three-tier OpenAI-compatible failover bus, and gated agent worktrees behind deterministic scripts. Zero-token build, test, AST, and secret checks verify every change before review while holding a 262K standby context limit.',
        'Keeping rarely used parts in system memory leaves more room on the GPU for the current conversation.'),
    'llava-gi': (
        'Finding repeated images in a medical dataset',
        'Medical visual question answering datasets often pair several questions with the same clinical image, so splitting by question alone lets memorized frames leak into validation scores. As a research collaborator at Wenzhou-Kean University, I prepared Kvasir-VQA image–question pairs, audited train/validation splits for duplicate endoscopy frames, and ran memory-bounded PyTorch PEFT LoRA evaluations on LLaVA-13B alongside teammate Lareina2441, who hosts the public repo and weights. Reproducible ROUGE-1 and CIDEr scripts compare adapted outputs against the base model while keeping non-clinical metric limits explicit.',
        'A new question can reuse a familiar frame. Splitting the data by question alone can hide that overlap.'),
    'newspulse-cs310': (
        'Testing a forecast with yesterday’s news',
        'Market sentiment demos routinely look impressive only because normalization or model fitting peeks at future trading days. For our Northwestern CS 310 team project, I wrote the Python walk-forward backtest that fits strictly on prior dates before scoring decision-date headlines, built the stage-validated CLI, and published a standalone static fixture demo so anyone can test the flow without our team AWS stack. Benchmarking every run against an always-up baseline exposes real directional lift and catches temporal leakage immediately.',
        'At each cutoff the model sees only earlier data. I move the cutoff forward one trading day at a time.'),
    'osef-video-evidence': (
        'OSEF finds the video clips behind an action plan',
        'Procedure-planning models often predict a plausible sequence of steps while failing to locate the actual video interval that proves those steps happened. As first author of arXiv:2607.29401v3, I led the 11-source CVSPP benchmark audit (withholding the leaky GUIDE split) and designed token-global per-interval conditioning with training-free Compatible-Mass pooling across overlapping clips. The method raised joint plan-and-interval success by 2.40–6.79 percentage points across four dev cohorts, while fixed-prediction endpoint diagnostics exposed how 16-bin rounding alone swings NIV comparisons from +2.40 to −3.10 points.',
        'The prediction stays put. Moving the reference interval changes how much of the predicted clip counts as a match.'),
    'qwen-tool-call-controller': (
        'Helping Qwen choose and call a tool',
        'Small local language models frequently emit malformed JSON or invent unavailable tools when asked to call APIs directly. For my solo Northwestern CS 461 project, I kept Qwen2.5-3B-Instruct frozen and built a Python controller that validates tool schemas, enforces structured refusals for missing tools, and records tool results before returning control. Pass rate on the seven-task fixed suite rose from 0 / 7 to 7 / 7, and a ten-task extension set surfaced three planning errors where syntactically valid calls still picked the wrong tool.',
        'With the controller, Qwen passed all seven original tests and seven of ten new ones. Even a well-formed request can name the wrong tool.'),
    'spartina-studio': (
        'Inspecting a custom 3D phone case before ordering',
        'Online shoppers inspecting a flat 2D back view of a custom phone case could not judge raised camera-rim lips, curved rigid or TPU edges, or glare across viewing angles before ordering. Collaborating alongside Yingda Yu and the Spartina Technology team on the multi-brand storefront platform, I contributed 3D PBR lighting, soft contact shadows, parametric empty-case camera-opening mold details, smooth rotation transitions, an editorial empty-card fallback, and select hardening across PRs #97, #98, and #99. Separate viewer-vs-mold regression checks protect both rendering polish and camera-cutout geometry on the live studio at studio.spartina.tech/customize.',
        'Replacing a flat back view with a 3D PBR viewer and parametric camera-rim mold lets shoppers inspect rims and glare, verified by separate viewer and mold checks.'),
    'weflow-harness': (
        'Who can see a private chat in WeFlow?',
        'When an AI assistant searches across personal and team chat rooms, ranking private messages first and filtering them later risks leaking restricted context into work replies. Building on WeFlow by Yingda Yu and Spartina contributors (Apache-2.0), I engineered role-scoped SQL pre-filtering, symmetric inbound/outbound scope checks, a role-based MCP tool pruner, AST merge gates, and a five-stage interactive browser lab. Dual-OS Windows/Linux CI suites and the live lab let anyone switch roles and verify that unauthorized rooms disappear before hybrid RRF ranking ever runs.',
        'With access to the packaging chat, the assistant sees Thursday’s proposed shipping date. The training message stays private.'),
    'wku-ecommerce-agent': (
        'Planning stock for unusually busy days',
        'Retail teams sharing one catalog across customer support, inventory planning, and copywriting run into silent reorder mistakes when repeated product codes or stockout zero-sales days distort demand models. As AI Technical Lead at Wenzhou-Kean University, I defined the shared catalog search interface, audited nine product codes shared across channels before modeling, and designed a P50 / P80 / P90 walk-forward backtest that flags stockouts and promotions separately. Checking whether observed demand falls at or below each dated quantile forecast verifies calibration without hindsight bias.',
        'A well-calibrated 90th percentile forecast should cover demand about nine times in ten. The dots illustrate that target.'),
    'wku-overseas-lead-qualification': (
        'Which sales leads deserve a second look?',
        'Export sales teams comparing buyer leads across five data providers waste hours when a promising importer gets buried by stale email addresses or inflated contact counts. As Agent Engineer at Wenzhou-Kean University, I designed a weighted proof-of-concept scorecard separating product fit, buyer identity, and contact quality, and built the review dashboard, CSV templates, and CRM field mappings demonstrated to stakeholders by the project founder. Every exported lead retains its source link and holds drafted outreach for human sign-off before anything is sent.',
        'A good product match can come with an outdated email address. The scorecard keeps those checks separate.'),
    'zebra-techdocs': (
        'Finding the right Zebra guide for a scanner',
        'Enterprise developers troubleshooting Zebra scanners often land on instructions written for a different DataWedge release or device SKU, burning hours on settings that do not exist on their hardware. With my Northwestern Forge practicum team (delivered Dec 2026), I reviewed 54 developer forum questions, verified nine separate findings against live Zebra TechDocs pages, and published the public handoff portal; I later built an independent CS 496 Python prototype to block version mismatches before prompting. Every finding links directly to its captured official vendor passage so engineers can verify exact wording and edition boundaries.',
        'The newer guide adds a text recognition setting. That kind of version mismatch later inspired my separate CS 496 prototype.'),
}


def revise(text, slug, work):
    title, role, caption = CASES[slug]
    title, role, caption = map(escape, (title, role or work.role, caption))
    if work:
        # Identify the project even when the title leads with a specific question.
        text = re.sub(r'<p class="brief-breadcrumb">.*?</p>',
                      lambda _:f'<p class="brief-breadcrumb"><a href="../index.html#{work.key}">{work.title}</a> / {work.subject}</p>',
                      text, count=1, flags=re.S)
    text = re.sub(r'<title>.*?</title>', f'<title>{title} · Zhentong Ye</title>', text, count=1)
    text = re.sub(r'(<h1[^>]*>).*?</h1>', lambda m: m[1]+title+'</h1>', text, count=1, flags=re.S)
    text = re.sub(r'<p class="(?:hero-intro|case-path-link)">.*?</p>', '', text, flags=re.S)
    text = re.sub(r'(<p class="course-bridge showcase-boundary">).*?</p>',
                  lambda m:m[1]+role+'</p>', text, count=1, flags=re.S)
    text = text.replace('Practicum contributor (Forge) &amp; author (CS 496)', 'Northwestern Forge contributor · CS 496 prototype author')
    text = text.replace('Builder · Zhentong Ye','Independent project')
    if not work:
        if slug in {'artisk-agent-product','qwen-tool-call-controller','wku-ecommerce-agent','wku-overseas-lead-qualification'}:
            # Cross-project links belong below the work, not on the main button.
            link = re.search(r'<div class="hero-actions">(.*?)</div>',text,re.S)
            if link:
                dest = re.search('href="([^"]+)"',link[1])[1]
                label = {
                    'artisk-agent-product': 'Related project · Search a financial report',
                    'qwen-tool-call-controller': 'Related project · Running a large model locally',
                    'wku-ecommerce-agent': 'Related project · Checking sales leads',
                    'wku-overseas-lead-qualification': 'Related project · 3D product customization',
                }[slug]
                text = text.replace(link[0], '').replace('<a class="return"',
                    f'<a class="related-case" href="{dest}">{label} →</a><a class="return"',1)
        def more_links(m):
            actions = re.findall('<a .*?</a>', m[1], re.S)
            if not actions:
                return m[0]
            if slug == 'heterogeneous-systems':
                actions.insert(0,'<a href="../blog-strata-01-moe-offload.html">Where the model fits →</a>')
            if slug == 'osef-video-evidence':
                actions.sort(key=lambda a:'arxiv.org/abs/2607.29401v3' not in a)
            first = re.sub(r' class="primary-link"', '', actions.pop(0))
            first = re.sub(r'\s*<span>→</span>', ' →', first)
            first = first.replace('<a ', '<a class="primary-link" ', 1)
            first = re.sub('Read Part [IVX]+', 'Read my notes', first)
            extra = '<details><summary>More links</summary><div>'+''.join(actions)+'</div></details>' if actions else ''
            return '<div class="hero-actions">'+first+extra+'</div>'
        text = re.sub(r'<div class="hero-actions">(.*?)</div>',more_links,text,count=1,flags=re.S)
    # Show every observation and the denominator without horizontal scrolling.
    compact = ''
    if slug in {'qwen-tool-call-controller', 'wku-ecommerce-agent'}:
        tests = slug == 'qwen-tool-call-controller'
        samples = [('Direct prompt', 0, 7), ('With controller', 7, 7), ('New tasks', 7, 10)] if tests else [
            ('Demand within forecast', 9, 10)]
        label = 'Tests passed' if tests else 'Illustrative target'
        compact = f'<div class="phone-score"><strong>{label}</strong>'
        for stage, passed, total in samples:
            marks = ''.join('<i class="ok"></i>' if i < passed else '<i></i>' for i in range(total))
            compact += (f'<div><span>{stage}</span><b>{passed} / {total}</b></div>'
                        f'<div class="dots" aria-hidden="true">{marks}</div>')
        compact += '<small>' + ('A cross marks a failed test.' if tests else
                                'The cross marks a day when demand exceeds the forecast.') + '</small></div>'
    drawing = f'''<figure class="sketch">
    <div class="sketch-scroll" role="region" aria-label="Project drawing" tabindex="0">
      <a href="../{slug}.svg" aria-label="Open the full drawing"><img src="../{slug}.svg" alt="{caption}"></a>
    </div>
    {compact}
    <figcaption>{caption} <a download href="../{slug}.excalidraw">Edit in Excalidraw ↓</a></figcaption>
    </figure>'''
    text = re.sub(r'<nav class="case-reading-nav".*?</nav>',lambda _:drawing,text,count=1,flags=re.S)
    text = re.sub(r'<section class="gz-stats" id="project-summary"[^>]*>|<section id="project-summary" class="gz-stats"[^>]*>',
                  lambda m:'<details class="background"><summary>How it works</summary>'+m[0],text,count=1)
    if '<details class="background">' not in text:
        raise ValueError('Missing overview for '+slug)
    return re.sub(r'(?=<nav class="pair"|<a class="related-case"|<a class="return")','</details>',text,count=1)
