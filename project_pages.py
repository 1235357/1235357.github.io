"""Dedicated canonical project brief pages (/projects/<slug>.html) for one-click resume deep links."""
from html import escape
from pathlib import Path

from project_paths import AGENT_CONTINUE_RELEASE, PROJECT_PATHS, WEFLOW_SEARCH_URL
from resume_case_studies import RESUME_CASE_STUDIES


BRAND_MARK_HTML = (
    '<span class="gz-brand-mark" aria-hidden="true">'
    '<span style="background:#002fa7"></span>'
    '<span style="background:#1d4996"></span>'
    '<span style="background:#334268"></span>'
    '<span style="background:#64708a"></span>'
    '</span>'
)

BRUSH_UNDERLINE_SVG = (
    '<svg class="brush-underline" viewBox="0 0 290 20" preserveAspectRatio="none" aria-hidden="true">'
    '<path d="M3 15Q131 -4 286 7 M46 16Q185 2 264 11"/></svg>'
)

PAPER_BOOT_SCRIPT = (
    "<script>(function(){try{if(localStorage.getItem('sunlit-paper-variant')==='forest'){"
    "document.documentElement.dataset.paper='forest';"
    "var m=document.querySelector('meta[name=\"theme-color\"]');"
    "if(m)m.setAttribute('content','#f8f9f5');"
    "}}catch(e){}})();</script>"
)

PAPER_VARIANT_BUTTON = (
    '<button type="button" class="paper-variant-btn" data-paper-toggle aria-pressed="false" '
    'title="Switch paper ink: Sunlit Klein / Forest Ink">'
    '<span class="paper-swatch" aria-hidden="true"></span>'
    '<span class="paper-label">Forest ink</span></button>'
)


def _format_brief_h1(title):
    words = title.split()
    if len(words) >= 3:
        head, tail = ' '.join(words[:-2]), ' '.join(words[-2:])
        return f'{escape(head)} <em class="brush-accent">{escape(tail)}{BRUSH_UNDERLINE_SVG}</em>'
    if len(words) == 2:
        return f'{escape(words[0])} <em class="brush-accent">{escape(words[1])}{BRUSH_UNDERLINE_SVG}</em>'
    return f'<em class="brush-accent">{escape(title)}{BRUSH_UNDERLINE_SVG}</em>'


def render_main_navigation(*, path_prefix='', home_page=False, current=''):
    """Render the same destinations in every portfolio header."""
    home = '' if home_page else f'{path_prefix}index.html'
    destinations = (
        ('projects', 'Projects', f'{home}#projects'),
        ('map', 'Project map', f'{path_prefix}atlas.html'),
        ('labs', 'Browser labs', f'{home}#demo'),
        ('notes', 'Engineering notes', f'{path_prefix}blog.html'),
    )
    links = []
    for key, label, href in destinations:
        current_attr = ' aria-current="true"' if key == current else ''
        links.append(f'<a href="{escape(href, quote=True)}"{current_attr}>{label}</a>')
    return f'<nav aria-label="Main navigation">{"".join(links)}{PAPER_VARIANT_BUTTON}</nav>'


ARROW_DIAG_SVG = (
    '<svg class="gz-arrow-svg" width="12" height="12" viewBox="0 0 12 12" fill="none" aria-hidden="true">'
    '<path d="M2.5 9.5L9.5 2.5M4.5 2.5H9.5V7.5" stroke="currentColor" stroke-width="1.6" '
    'stroke-linecap="square" stroke-linejoin="miter"/></svg>'
)


PROJECT_BRIEFS = (
    {
        'slug': 'financial-rag',
        'short_name': 'Financial RAG',
        'theme': 'lemon-green',
        'accent_bar': '#002fa7',
        'eyebrow': 'PART I · DOCUMENT RAG & LAB',
        'title': 'NVIDIA Financial RAG',
        'subtitle': 'A search for net income brings up two numbers on the same row. Which one belongs to the year ended January 31, 2025?',
        'role': 'Builder · Zhentong Ye',
        'period': 'Sept 2026 – Present',
        'metrics': (
            ('64 documents', '48 questions in the notebook evaluation', '#002fa7'),
            ('10 notes', 'From PDF extraction to answer checking', '#9e3b28'),
            ('SHA-256', 'Checks for changes to the model files', '#155e4a'),
            ('UTF-16 offsets', 'Where the passage starts and ends', '#7d5612'),
        ),
        'actions': (
            ('Worked example', '../browser-rag/index.html#source-exercise-title', True),
            ('PDF Lab', '../browser-rag/inspector.html', False),
            ('RAG Notebook', '../browser-rag/notebook.html', False),
            ('Archived run',
             '../07-operational-receipts.html#a-public-model-run-with-its-evidence-preserved', False),
            ('Python API', 'https://github.com/1235357/nvidia-financial-rag', False),
        ),
        'figure': {
            'stem': '01-rag-anyscale-architecture',
            'heading': 'How a search result leads back to a PDF page',
            'caption': 'This diagram separates indexing from search. It shows one way to add a model and a cutoff for weak matches. In the viewer, you can trace a match straight back to the PDF.',
            'requires_file': True,
        },
        'subsystems': (
            ('1', 'PDF Loader', 'browser-rag/pdf-source.mjs', 'SHA-256 ID + physical page records', 'Local-only; rejects bad streams'),
            ('2', 'UTF-16 Chunker', 'browser-rag/chunking.mjs', '<=512 UTF-16 windows with offsets', 'Protects offsets from whitespace'),
            ('3', 'BM25 Index', 'browser-rag/bm25-retrieval.mjs', 'Okapi BM25 (k1=1.5, b=0.75, Reciprocal Rank Fusion (RRF))', 'Lexical recall without WebGPU'),
            ('4', 'WebGPU Encoder', 'browser-rag/embedding-source.mjs', '113.6 MB pinned MiniLM 384-d vectors', 'Blocks silent CPU fallback'),
            ('5', 'Provenance Envelope', 'browser-rag/context-contract.mjs', 'Validates source/chunk/query IDs', 'Drops stale async replies'),
            ('6', 'Abstention Gate', 'generation-view.mjs', '1,745-token cap + UNVERIFIED flag', 'Separates format from truth'),
        ),
        'contract_snippet': (
            'Do the search results belong to this PDF?',
            'JS · browser-rag/context-contract.mjs',
            '''const INPUT_KEYS = [
  'source', 'chunkArtifact', 'embeddingArtifact', 'question',
  'queryResult', 'topK', 'queryDownloadTotal', 'queryMetadata',
];
export function assembleProvenanceContext(input) {
  if (!exact(input, INPUT_KEYS)) throw new ContextError('INVALID_CONTEXT_INPUT');
  const chunks = copyValidatedChunkArtifact(input.source, input.chunkArtifact);
  const projection = projectEmbeddingInput(chunks);
  return copyQueryResult(
    input.queryResult, projection, copyQueryPassages(input.embeddingArtifact, projection),
    input.topK, input.queryDownloadTotal, input.queryMetadata
  );
}''',
        ),
        'decisions': (
            (
                '01 · Find the row',
                'The search result includes the page number and the start and end of the matching passage.',
                'Open the highlight to see which row it covers.',
            ),
            (
                '02 · Read the heading',
                'A search for net income can find a row even if the date headings were cut off.',
                'Follow the figure up to the year, then check the unit above the table.',
            ),
            (
                '03 · Change the year',
                'An earlier year can point to the very same page. The amount should come from a different column.',
                'If the value stays the same, check which headings reached the model.',
            ),
        ),
        'extra_sections': (
            {
                'id': 'chapter-reading-map',
                'eyebrow': 'PART I · READING GUIDE',
                'title': 'Recommended reading order (10 Document RAG notes)',
                'items': (
                    ('01 · Two Lifecycles', '../01-two-lifecycles.html', 'Offline indexing vs. online verification.'),
                    ('04 · UTF-16 Ingestion', '../04-preserve-evidence-before-embedding.html', 'Offsets, pages, and atomic tables.'),
                    ('03 · Hybrid Ranking', '../03-ranking-is-not-confidence.html', 'BM25 + dense Reciprocal Rank Fusion (RRF) and year decoys.'),
                    ('05 · Citations', '../05-generation-is-not-verification.html', 'Edges-first context and claim audits.'),
                    ('06 · Evaluation', '../06-evaluation-labels-before-scores.html', 'RAG Triad rubrics and Ray judges.'),
                    ('09 · Structured SQL', '../09-structured-data-rag.html', 'Table math and SQL tool loops.'),
                    ('10 · Scalability', '../10-production-scalability.html', 'Ray ingestion and KV prefix caches.'),
                    ('02 · Service Contracts', '../02-contracts-before-services.html', 'Request IDs and REFUSE semantics.'),
                    ('07 · Browser Ops', '../07-operational-receipts.html', 'Worker cancellation and receipts.'),
                    ('08 · Source Startup', '../08-source-bound-startup.html', 'Digest checks before serving.'),
                ),
            },
        ),
        'boundary': 'I built the Python retrieval service and the browser PDF lab. I kept text generation optional so I could inspect the passages even when the model gave me no answer.',
    },
    {
        'slug': 'agent-continue',
        'short_name': 'Agent Continue',
        'theme': 'ikb',
        'accent_bar': '#002fa7',
        'eyebrow': 'Browser automation · Windows and Linux',
        'title': 'Agent Continue',
        'subtitle': 'The extension says “connected,” but your command never reaches Linux. Which connection should you check first?',
        'role': 'Creator & maintainer · Spartina-Technology GitHub organization project',
        'period': '2026 – Present',
        'metrics': (
            (AGENT_CONTINUE_RELEASE, 'Pre-write unknown guard · Gemini deadlock fix · 18 core + 8 desktop tools', '#002fa7'),
            ('Six checks', 'Final MCP rejection code after retry · Bridge, pairing & command checks', '#155e4a'),
            ('Guided setup', 'Read a file in the selected folder · Auto-update & log hygiene', '#9e3b28'),
            ('v6.3.0 scheduler', '8 chats, 3 at once, 1.2 s per origin', '#7d5612'),
        ),
        'actions': (
            ('Why a green light can mislead you', '../agent-continue-blog.html', True),
            ('The 404 that hid a 400', 'https://1235357.github.io/agent-delivery-handbook/notes/blog-ac-03-l1-l6-recovery.html#last-session-reply', False),
            ('Rollback note', '../blog-ac-04-rollback-evidence.html', False),
            ('Agent Continue Site', 'https://spartina-technology.github.io/agent-continue/', False),
            ('Connection guide', 'https://spartina-technology.github.io/agent-continue/#ac-steps-title', False),
            ('Release history', 'https://github.com/Spartina-Technology/agent-continue/releases', False),
            ('Privacy', 'https://spartina-technology.github.io/agent-continue/privacy.html', False),
        ),
        'figure': {
            'stem': 'agent-continue-system-architecture',
            'heading': 'Browser scheduling and Windows access',
            'caption': 'The browser can schedule chats on its own. Windows checks tool access separately. Only remote work needs SSH.',
            'requires_file': True,
        },
        'secondary_figure': {
            'stem': 'agent-continue-transport-recovery',
            'heading': 'When can the backup tunnel stand down?',
            'caption': 'Once the primary route recovers, the backup stays available for a cooldown. Check the task receipt before retrying.',
        },
        'subsystems': (
            ('1', 'MV3 Scheduler', 'background.js · content.js', 'Paired Deny+Allow & receipt token', 'Stops stray clicks & dup commits'),
            ('2', 'Reboot Probe', 'bridge-origin.mjs (39140..39150)', 'Splits /readyz 200 vs 401/403', 'Avoids blind post-boot reinstalls'),
            ('3', 'Workers Relay', 'worker-relay-client.mjs', 'OAuth 2.1 + 198.18.0.0/15 check', 'Prevents URL churn & TUN blocks'),
            ('4', 'Self-Test', 'streamable-http-server.mjs', 'Probes 401, echo, 404, 423 locks', 'Distinguishes a pause from a lost connection'),
            ('5', '26-Tool Host', 'windows-full-mcp.mjs · DPAPI', '18 core + 8 toggleable UIA tools', 'Isolates UI ops from headless core'),
            ('6', 'Revocation Gate', 'streamable-http-server.mjs · L6', 'Credential revocation & pause lock', 'Splits policy block from outage'),
        ),
        'contract_snippet': (
            'Fail-closed shared security gate',
            'JS · bridge/mcp-security.mjs',
            '''export const COMPUTER_USE_TOOLS = new Set([
  'desktop_screenshot', 'desktop_list_windows', 'desktop_focus_window',
  'desktop_ui_tree', 'desktop_mouse', 'desktop_keyboard', 'desktop_clipboard', 'desktop_browser_open',
]);
function syncPolicyFromDisk() {
  try {
    const parsed = JSON.parse(fs.readFileSync(policyFilePath, 'utf8'));
    paused = parsed.paused === true;
    computerUseEnabled = parsed.computerUseEnabled !== false;
  } catch {
    paused = true;              // Corrupt policy fails closed
    computerUseEnabled = false;
  }
}''',
        ),
        'decisions': (
            (
                '01 · Which checks ran?',
                'A local echo proves the bridge answered. Without a public endpoint, the POST /ext/self-test report can mark publicDiscovery.skipped as true.',
                'Check the relay separately when discovery was skipped.',
            ),
            (
                '02 · What needs an unlocked desktop?',
                'The bridge separates eight desktop tools from 18 that work without one.',
                'A file operation can run over SSH while the desktop is unavailable for mouse clicks.',
            ),
            (
                '03 · Which Allow button?',
                'Imagine a toolbar and a permission prompt both showing Allow. The extension looks for a visible Deny button beside Allow in the same prompt, and v6.8.4–v6.8.6 fixed Gemini approval deadlocks, no-composer TDZ crashes, pre-write unknown guards and final MCP rejection reporting after one session retry.',
                'The toolbar button alone fails that check, and retries preserve the real upstream rejection code.',
            ),
        ),
        'extra_sections': (),
        'boundary': 'I started Agent Continue and worked with coding agents on the Windows bridge and multi-chat scheduler. When several browsers share a computer, each sees only part of the workload. The bridge helps stagger retries when the computer runs low on memory.',
    },
    {
        'slug': 'weflow-harness',
        'short_name': 'WeFlow-Harness',
        'theme': 'safety-orange',
        'accent_bar': '#9e3b28',
        'eyebrow': 'PART II · MULTI-AGENT HARNESS & RBAC RAG',
        'title': 'WeFlow-Harness',
        'subtitle': 'If two people search for the same phrase, which conversations should each of them see?',
        'role': 'Agent retrieval, permissions and testing · Apache-2.0',
        'period': '2026 – Present',
        'metrics': (
            ('34 → 11 tools', 'Role-scoped pruning, 3-state vision circuit breaker & MCP 404 retry', '#9e3b28'),
            ('DAG + FTS5 + R42', 'Append-only ledger, unified 0600 asset router & 3/15/60 s poller backoff', '#002fa7'),
            ('Forge R42 proxy', 'Visual-first console (−80% text noise), 0 raw ports via /api/wb/ (493 FE + 1,521 BE)', '#155e4a'),
            ('10 notes', 'Part II with diagrams', '#7d5612'),
        ),
        'actions': (
            ('Search the cost sheet', WEFLOW_SEARCH_URL, True),
            ('Read Part II', '../blog-weflow-harness.html', False),
            ('Room recall note', '../blog-weflow-07-context-in-a-real-workflow.html', False),
            ('Durable draft note', '../blog-weflow-06-durable-draft.html', False),
            ('GitHub', 'https://github.com/1235357/weflow-harness', False),
            ('Systems Brief', 'heterogeneous-systems.html', False),
        ),
        'figure': {
            'stem': 'weflow-harness-architecture',
            'heading': 'From a chat message to a proposed action',
            'caption': 'Follow a question through the lab. Which conversations can the agent search? Which tools can it use? Change the role and compare the results.',
            'requires_file': True,
        },
        'subsystems': (
            ('1', 'Edge Adapters', 'weflow/edge_heartbeat.py', 'Pre-send paste-readback, 3/15/60 s poller backoff & healthy != ready', 'Stops misrouted sends & OS UI drift'),
            ('2', 'DAG + FTS5 + R42', 'weflow/power_context/ · asset_router_cb.py', 'Append-only ledger, unified 0600 asset router, 3-state vision CB & MCP 404 retry', 'Isolates dead vision/MCP endpoints without leaks'),
            ('3', 'Keyword search', 'weflow/rag/rbac_hybrid_rag.py', 'The SQL query restricts access before it limits results', 'Private matches cannot fill the available slots'),
            ('4', 'Hybrid search', 'weflow/rag/engine.py', 'Check up to 40 keyword matches against permitted IDs, then combine with vector results', 'Private matches stay out of the final ranking'),
            ('5', 'Pruner & AST Gate', 'context_cache.py · git_pool/', 'Role tool filter + static AST scan', 'Cuts tool errors & bad merges'),
            ('6', 'Browser lab', 'weflow_site/lab/', 'JavaScript compares words in permitted messages', 'Readers can check permissions with sample chats'),
        ),
        'contract_snippet': (
            'Role allowlist & monotonic provenance lock',
            'Python · weflow/rag/engine.py',
            '''PROVENANCE_RANK: dict[str, int] = {
    "ai_candidate": 1,
    "verified_system": 2,
    "user_fact": 3,
}
ALLOWED_DOMAINS_BY_ROLE: dict[str, tuple[str, ...]] = {
    "client":    ("public_client",),
    "welcoming": ("public_client", "welcoming_showcase"),
    "sales":     ("public_client", "welcoming_showcase", "private_company"),
    "dev":       ("public_client", "welcoming_showcase", "private_company", "internal_dev"),
}''',
        ),
        'decisions': (
            (
                '01 · Where does access get checked?',
                'WeFlow has two Python search paths. The keyword-only module restricts the query to permitted rooms. The hybrid module first gathers up to 40 keyword matches across all rooms.',
                'Both paths keep private results out. Only the second can lose an allowed result to that 40-match limit.',
            ),
            (
                '02 · What can cross the boundary?',
                'A room has to allow messages in both directions. The service also waits until it needs the desktop tools to load them.',
                'Stage 1 separates the room checks from the desktop connection.',
            ),
            (
                '03 · Why hide tools as well?',
                'The lab can hide tools that make changes. A direct call can still reach the tool’s handler.',
                'To check what a caller can actually do, inspect the handler as well as the list.',
            ),
        ),
        'extra_sections': (),
        'boundary': 'I worked on search permissions in WeFlow and built a browser demo and automated checks for Windows and Linux. The lab uses sample messages to show which sources the assistant can read.',
    },
    {
        'slug': 'osef-video-evidence',
        'short_name': 'OSEF (arXiv:2607.29401v3)',
        'theme': 'lemon',
        'accent_bar': '#7d5612',
        'eyebrow': 'PART VI · FIRST-AUTHOR ARXIV:2607.29401V3',
        'title': 'OSEF: One-Step Evidence Fusion for Cross-Video Scene Procedure Planning',
        'subtitle': 'Which video shows the right steps, and when do they happen? OSEF combines overlapping clips to answer both questions.',
        'social_preview': {
            'title': 'OSEF v3: Video Evidence for Procedure Planning',
            'description': 'A first-author research preprint on predicting an action sequence and locating its supporting video interval.',
            'image': 'osef-social-preview.png',
            'image_alt': 'OSEF v3 by Zhentong Ye with a diagram marking a supporting interval in a candidate video.',
        },
        'role': 'First author · Zhentong Ye et al.',
        'period': 'Sept 2025 – Present · arXiv v3',
        'metrics': (
            ('+2.40–6.79 pp', 'Joint success across four development groups', '#002fa7'),
            ('11 video sources', '25,750 eligible three-step videos', '#155e4a'),
            ('71.87% vs 8.01%', 'Plan vs. plan and clip on NIV with visual features zeroed', '#9e3b28'),
            ('Seven figures', 'Four in the paper and three in the supplement', '#7d5612'),
        ),
        'actions': (
            ('Read Part VI', '../blog-osef-video-evidence.html', True),
            ('Benchmark audit', '../blog-osef-02-benchmark-audit.html', False),
            ('Scoring study', '../blog-osef-03-reference-sensitivity.html', False),
            ('arXiv v3', 'https://arxiv.org/abs/2607.29401v3', False),
            ('arXiv v1', 'https://arxiv.org/abs/2607.29401v1', False),
        ),
        'figure': {
            'png': 'osef-paper-fig3-architecture-cm.png',
            'eyebrow': 'PAPER FIGURE 3 · ARCHITECTURE & COMPATIBLE-MASS',
            'heading': 'Token-global E2P adapter & Compatible-Mass decoding',
            'caption': 'Four-video setting (64 clip tokens, 544 spans). Panel (b) pools overlapping spans backing one plan (0.30 + 0.29 > 0.31). OSEF v3 (CC BY 4.0).',
            'requires_file': True,
            'archived': False,
        },
        'secondary_figure': {
            'png': 'osef-paper-fig2-benchmark-audit.png',
            'eyebrow': 'PAPER FIGURE 2 · BENCHMARK AUDIT',
            'heading': 'CVSPP inventory by source and label type',
            'caption': 'Counts 3-action windows per source; GUIDE is withheld after flagging 933/1,291 train–val pairs. OSEF v3 (CC BY 4.0).',
        },
        'decisions_heading': 'How the scoring rule changed the result',
        'subsystems': (
            ('1', 'Start–Goal Query', 'Redacted start/goal + video pool', 'Joint retrieval & planning input', 'Grounds plans in video over priors'),
            ('2', 'Interval Lattice', 'Multi-video temporal spans', 'Tracks overlapping spans + IoU', 'Retains runner-up supporting clips'),
            ('3', 'E2P Adapter', 'Per-interval plan conditioning', 'Predicts ordered steps per span', 'Splits conflicting spans in 1 video'),
            ('4', 'Compatible-Mass', 'Training-free overlap pooling', 'Sums mass over overlapping spans', '+2.40–6.79 pp on NIV/CrossTask/COIN'),
            ('5', 'CVSPP Audit', '11 sources (25,750 T=3 videos)', 'Splits 3 native vs. 8 converted', 'Excludes GUIDE from ranking'),
            ('6', 'Endpoint Check', 'Grid vs. direct NIV endpoints', 'Fixed predictions: +2.40 -> −3.10', 'Surfaces scoring-rule sensitivity'),
        ),
        'contract_snippet': (
            'Compatible-mass pooling & joint success',
            'Formulation · OSEF (arXiv:2607.29401v3)',
            '''compatible(h', h) = same_video(h', h) and IoU(interval[h'], interval[h]) >= tau_overlap
CM(h, plan | q) = sum_{h': compatible(h', h)} P(h' | q) * P(plan | h', q)
joint_success = (pred_video == ref_video) and (pred_plan == ref_plan) and (IoU(pred_span, ref_span) >= tau)
# Fixed NIV T=3 diagnostic: +2.40 pp (16-bin) vs. -3.10 pp (unsnapped endpoints)''',
        ),
        'decisions': (
            (
                '01 · What did this clip show?',
                'Two tasks can appear in the same long video. A single summary would give both clips the same context.',
                'The model receives each candidate clip separately.',
            ),
            (
                '02 · When do two scores add up?',
                'The clips must overlap in one video and support the same steps in the same order.',
                'We applied this rule to predictions from three datasets without retraining.',
            ),
            (
                '03 · What counts as a match?',
                'In the three-step NIV test, a correct plan also had to point to the right video and overlap the reference interval sufficiently to count as a joint success.',
                'With the reference interval mapped to 16 bins, pooling led by 2.40 percentage points. With the original normalized endpoints, it trailed by 3.10.',
            ),
        ),
        'extra_sections': (),
        'boundary': 'As first author of arXiv:2607.29401v3, I led the benchmark review and experiments on how to combine evidence from video clips. I also checked how the scoring rules affected the comparison by holding the predictions fixed and changing only the reference times.',
    },
    {
        'slug': 'zebra-techdocs',
        'short_name': 'Forge × Zebra & CS 496',
        'theme': 'ikb',
        'accent_bar': '#002fa7',
        'eyebrow': 'PART V · DOCS PRACTICUM & PRECONDITION GATE',
        'title': 'Northwestern Forge × Zebra & CS 496 Evidence Agent',
        'subtitle': 'A developer finds the right instructions for the wrong device. How can we catch that before an assistant recommends them?',
        'role': 'Practicum contributor (Forge) & author (CS 496)',
        'period': 'Fall 2026 (Dec 2026)',
        'metrics': (
            ('54 forum questions', 'Our team checked the questions against the manuals', '#002fa7'),
            ('9 findings', 'We verified each against a specific guide edition', '#9e3b28'),
            ('Chrome extension', 'Store listing: v1.2.0 Published · v1.2.1 in review · v1.2.2 on GitHub Release.', '#155e4a'),
            ('Separate CS 496 project', 'Device, software and memory checks', '#7d5612'),
        ),
        'actions': (
            ('Live Zebra Report Portal', 'https://zebra-techdocs-practicum.vercel.app/', True),
            ('Chrome Web Store Extension', 'https://chromewebstore.google.com/detail/techdocs-research-harness/fkjggallnfglobmgnmcjhhpbabpcdnbp', False),
            ('Read the Forge report hub', 'https://1235357.github.io/zebra-public-site-archive/', False),
            ('Extension source · v1.2.2', 'https://github.com/1235357/zebra-techdocs-research-harness/tree/fe727ea24f9ab8f4c9f41ae689818053da7bed73', False),
            ('Forum census · Dec 27', 'https://github.com/1235357/zebra-techdocs-practicum/blob/024eb780bfb0b76375216e38eea13fb7191aa0cb/research-platform/frontend/document-reader/corpus-census-summary.json', False),
            ('Read Part V', '../blog-zebra-techdocs.html', False),
            ('Versioned triage', '../blog-zebra-02-versioned-triage.html', False),
            ('Workflow', '../figures/forge-docs-workflow.html', False),
            ('Zebra GitHub', 'https://github.com/1235357/zebra-public-site-archive', False),
            ('CS 496 GitHub', 'https://github.com/1235357/cs496-evidence-agent', False),
        ),
        'figure': {
            'stem': 'forge-docs-workflow',
            'heading': 'How we checked the documentation',
            'caption': 'Our team grouped 54 questions from developers. A separate check found nine problems in the manuals. One question could lead us to several pages.',
            'requires_file': True,
        },
        'subsystems': (
            ('1', 'TechDocs Capture', 'zebra-public-site-archive', 'Pins vendor URLs & verbatim text', 'Anchors findings against doc drift'),
            ('2', '54-Case Harness', 'guidance-planner.js', 'Groups forum questions', 'Suggests what to check in the docs'),
            ('3', 'CS 496 Gate', 'version_role_review.py', 'Checks OS, SKU & role pre-rank', 'Filters incompatible instructions'),
            ('4', 'Case Bundle', 'case_workbench.py', 'COMPLETE.json (network=False)', 'Prevents partial or silent calls'),
            ('5', 'Handoff Bundle', 'forge-2026-exhibition', '2-page executive PDF, capture & workflow SVG', 'Freezes delivered artifacts'),
            ('6', 'Public Portal', 'zebra-techdocs-practicum.vercel.app', 'Links 9 findings to official docs', 'Lets readers check each passage'),
        ),
        'contract_snippet': (
            'What did the local check actually do?',
            'Python · cs496-evidence-agent/case_workbench.py',
            '''def write_bundle(directory, files, *, stage, status, input_identity):
    receipt = {
        "schema": "private-case-workbench/v1",
        "stage": stage, "status": status, "input": input_identity,
        "network_called": False, "model_inference_performed": False,
        "answer_approved": False, "publication_approved": False,
    }
    directory.mkdir(exist_ok=False)''',
        ),
        'decisions': (
            (
                '01 · Reconstruct the setup',
                'Start with the device and software version in the support question. The same menu can differ between releases.',
                'Our team delivered the portal and a two-page executive brief in December 2026.',
            ),
            (
                '02 · Save the passage',
                'Each finding links to a Zebra page. The archive keeps the wording our team reviewed.',
                'That lets a reviewer compare a proposed edit with the original instruction.',
            ),
            (
                '03 · Check the device before drafting',
                'My separate CS 496 prototype checks the device model, operating system and memory requirements before preparing a prompt.',
                'Even a perfect keyword match can refer to the wrong device.',
            ),
        ),
        'extra_sections': (
            {
                'id': 'cs496-precondition-gate',
                'eyebrow': 'CS 496 EXTENSION',
                'title': 'CS 496 Evidence-Oriented Documentation Agent',
                'items': (
                    (
                        'Typed Hardware & Version Preconditions',
                        'https://github.com/1235357/cs496-evidence-agent',
                        'Blocks mismatched device/SDK passages before LLM synthesis.',
                    ),
                ),
            },
        ),
        'boundary': 'I helped the Northwestern Forge team review forum questions and check proposed edits against the manuals. The team verified nine findings. Zebra decides which edits to publish. For my separate CS 496 project, I built an agent that checks the device and software version before drafting advice.',
    },
    {
        'slug': 'heterogeneous-systems',
        'short_name': 'Heterogeneous Systems',
        'theme': 'safety-orange',
        'accent_bar': '#155e4a',
        'eyebrow': 'PART IV · LOCAL MOE SERVING & OPS',
        'title': 'Heterogeneous Local LLM Serving & Multi-Agent Control Plane',
        'subtitle': 'How much of a large language model can fit on a 24 GiB GPU, and what has to stay in system memory?',
        'role': 'Open-source infrastructure contributor · Spartina-Technology GitHub organization project',
        'period': 'May 2026 – Present',
        'metrics': (
            ('262,144 tokens', 'Configured context limit', '#155e4a'),
            ('125B-A6B model', '24 GiB GPU, 250 GiB host, 8-bit cache', '#002fa7'),
            ('32,768 tokens', 'GPU cache setting', '#9e3b28'),
            ('208 GB 8-GPU switch', 'Frees 82 GiB in 8.5–17.2 s · 105 → 13.2 min (~8×) · protected 15 MiB / 0 PID', '#7d5612'),
        ),
        'actions': (
            ('WeFlow Brief', 'weflow-harness.html', True),
            ('Qwen cutover', '../qwen-serving-cutover.html', False),
            ('Admission lab', '../blog-strata-04-request-admission.html', False),
            ('Serving identity', '../blog-strata-06-serving-identity.html', False),
            ('Agent Continue', 'agent-continue.html', False),
            ('Spartina GitHub', 'https://github.com/Spartina-Technology', False),
        ),
        'figure': {
            'stem': 'heterogeneous-inference-control-plane',
            'heading': 'Which weights did worker B use for request r7?',
            'caption': 'In this example the worker name stays the same. Use the load number to tell the old weights from the new release.',
            'requires_file': True,
        },
        'secondary_figure': {
            'stem': 'heterogeneous-dynamic-gpu-switch',
            'heading': 'Dynamic 8-GPU mode switch and isolated GPU-lease mastering',
            'caption': 'Control-Plane Host toggles Multi-GPU Batch Host (208 GB VRAM across 6× RTX 3090 + 2× Tesla V100S) between duo_interactive and cinema_batch_8gpu, freeing 82 GiB in 8.5–17.2 s to pipeline a 12-shot 64 s 48 fps film from ~105 min to ~13.2 min (~8×), while isolated GPU-lease mastering peaks at 1,054.5 MiB and keeps protected GPUs at 15 MiB / 0 PID.',
            'requires_file': True,
        },
        'subsystems': (
            ('1', 'Routing Bus', '/v1/chat/completions gateway', 'Health-probed 3-tier failover', 'Hides cluster switches from clients'),
            ('2', '24 GiB MoE Tier', 'Tier 2 125B-A6B standby', 'VRAM hot cache + DDR5 + INT8 KV', 'Host holds the less active experts'),
            ('3', 'Continuity Tier', 'Tier 3 compact standby', 'Handles probes & short tool turns', 'Prevents stalls during reloads'),
            ('4', 'Worktree SOP', '5-layer isolated workflow', 'Disjoint files in git worktrees', 'Stops multi-agent merge clashes'),
            ('5', '0-Token Gates', 'Build, test, AST, secret scans', 'Requires exit-code 0 pre-review', 'Blocks broken diffs at zero token cost'),
            ('6', '8-GPU Mode Switch', 'Control-Plane ↔ Multi-GPU Batch Host', 'Frees 82 GiB (8.5–17.2 s); 1,054.5 MiB lease', 'Pipelines 64 s 48 fps film ~8×; protected GPUs stay 15 MiB / 0 PID'),
        ),
        'contract_snippet': (
            '3-tier failover & 0-token gate contract',
            'JSON · Heterogeneous Control Plane',
            '''{
  "routing_bus": "openai-compatible-v1",
  "configured_context_limit": 262144,
  "resident_kv_tokens": 32768,
  "tiers": [
    {"id": "tier1-primary",  "role": "high-throughput cluster endpoint"},
    {"id": "tier2-standby",  "role": "125B-A6B MoE (24 GiB VRAM + 250 GiB DDR5 + INT8 KV)"},
    {"id": "tier3-fallback", "role": "local quantized continuity pool"}
  ],
  "gate_contract": {"require_exit_code": 0, "checks": ["build", "tests", "ast", "secret_scan"]},
  "burst_media": {"mode": "on-demand", "release_allocations_on_exit": true}
}''',
        ),
        'decisions': (
            (
                '01 · What stays on the card?',
                'On our standby worker, the conversation could span up to 262,144 tokens. The GPU cache setting covered 32,768 of them.',
                'At eight bits per value, the raw cache takes half the space of a sixteen-bit copy. The rest of the card has to fit the weights and buffers.',
            ),
            (
                '02 · Which checks need a model?',
                'A build and a test run can tell us whether code compiles and passes its tests. Each checkout also gets a syntax tree check and a scan for secrets.',
                'A failing check stops the change before review.',
            ),
            (
                '03 · When does a media job need the 8-GPU batch pool?',
                'On our team’s 208 GB Multi-GPU Batch Host (6× RTX 3090 + 2× Tesla V100S), toggling duo_interactive to cinema_batch_8gpu frees 82 GiB in 8.5–17.2 s and pipelines a 12-shot 64 s 48 fps film from ~105 min serial to ~13.2 min (~8×).',
                'Isolated GPU-lease locking caps mastering VRAM at 1,054.5 MiB and keeps protected production GPUs at 15 MiB / 0 PID.',
            ),
        ),
        'extra_sections': (),
        'boundary': 'In the Spartina-Technology GitHub organization infrastructure project, I helped plan which weights to keep on a 24 GiB GPU. A long conversation also needs space, so I counted the cache separately. The worker’s GPU cache setting covers one eighth of its maximum context.',
    },
    {
        'slug': 'debate-engine',
        'short_name': 'DebateEngine & ReviewReceipt',
        'theme': 'lemon-green',
        'accent_bar': '#334268',
        'eyebrow': 'PART V · CRITIQUE & BLIND EVALUATION',
        'title': 'DebateEngine v0.2.0 & ReviewReceipt',
        'subtitle': 'Two reviewers pick different letters. See how they chose the same answer and follow the warning a vote can miss.',
        'role': 'Co-author (DebateEngine, with JerryshuaiwuDong) & builder (ReviewReceipt)',
        'period': '2026',
        'metrics': (
            ('PyPI v0.2.0', 'Python package and GitHub Action', '#155e4a'),
            ('Pydantic v2', 'Checks the structure of each claim', '#002fa7'),
            ('Minority report', 'Keeps objections with the verdict', '#9e3b28'),
            ('Two blind votes', 'Answer order changes between reviewers', '#7d5612'),
        ),
        'actions': (
            ('Follow a review', 'https://1235357.github.io/debate-engine/?v=1dbc5c8', True),
            ('Trace a missing warning', '../blog-debate-engine.html', False),
            ('ReviewReceipt Note', '../blog-reviewreceipt-blind.html', False),
            ('DebateEngine GitHub', 'https://github.com/1235357/debate-engine', False),
            ('ReviewReceipt App', 'https://scopecheck-zye.app.space/', False),
            ('ReviewReceipt GitHub', 'https://github.com/1235357/reviewreceipt-deepspace', False),
        ),
        'figure': {
            'stem': 'debate-engine-architecture',
            'heading': 'What the judge reads and what each voter saw',
            'caption': 'On the left, follow a comment into the review summary. On the right, match the letters on each ballot to the answers behind them.',
            'requires_file': True,
        },
        'subsystems': (
            ('1', 'Claim Schema', 'debate_engine/schemas/', 'Typed area, evidence, severity', 'Blocks unstructured prose drift'),
            ('2', 'Debate Loop', 'orchestration/debate.py', 'Propose -> critique -> revise', 'Records proposed revisions'),
            ('3', 'Anonymizer', 'orchestration/base.py', 'Replaces critic IDs with labels', 'Leaves style clues visible'),
            ('4', 'CIS & SARIF', 'output/sarif.py · metrics.py', 'Revision history and exported findings', 'Lists the retained findings'),
            ('5', '/blind Room', 'src/actions/blind.ts', 'Complementary order1 != order2', 'Records which answer occupied each position'),
            ('6', 'Ballot Receipt', 'submitBlindVote · syncReceipt', 'Locks A/B/tie until 2 ballots', 'Maps each vote back to its answer'),
        ),
        'contract_snippet': (
            'Order-masked /blind room & reveal contract',
            'TS · reviewreceipt-deepspace/src/actions/blind.ts',
            '''type Room = {
  ownerId: string; reviewer1: string; reviewer2: string;
  identity1: string; identity2: string;
  order1: string; order2: string;   // Guaranteed distinct: order1 !== order2
};
// Reviewers see masked Answer A/B until ballots.length === 2:
const canonical = x.choice === 'tie' ? null : (x.choice === 'A') === (order === '0') ? 1 : 2;''',
        ),
        'decisions': (
            (
                '01 · The one objection worth keeping',
                'One reviewer can spot a risk the others missed. The final record keeps the readable critiques under anonymous labels.',
                'The Conformity Impact Score estimates the share of changes that did not adopt a major or critical critique. To see whether a fix worked, rerun the failing example.',
            ),
            (
                '02 · Where the reviewer sees it',
                'The exporter turns the saved critique summary into a file that GitHub code scanning can read.',
                'An objection listed only in the minority report stays out of that file.',
            ),
            (
                '03 · What the two voters saw',
                'ReviewReceipt hides author names and switches the order for the second reviewer. It waits until both votes are in before revealing the answers.',
                'The React interface and Hono service keep each vote tied to its original answer.',
            ),
        ),
        'extra_sections': (
            {
                'id': 'reviewreceipt-blind',
                'eyebrow': 'BLIND EVALUATION',
                'title': 'ReviewReceipt (DeepSpace) · /blind Workspace',
                'items': (
                    (
                        'ReviewReceipt Web App',
                        'https://scopecheck-zye.app.space/',
                        'Order-masked side-by-side voting with ballot export.',
                    ),
                    (
                        'ReviewReceipt Source',
                        'https://github.com/1235357/reviewreceipt-deepspace',
                        'TypeScript, React, and Hono implementation.',
                    ),
                ),
            },
        ),
        'boundary': 'JerryshuaiwuDong and I built DebateEngine to track which reviewer suggestions made it into a revision. I built ReviewReceipt to ask a different question. If you hide the authors and swap the order of two answers, can two people choose different letters and agree?',
    },
)


def _render_figure_block(figure_info, *, output_dir, section_id):
    section = f'<section class="portfolio-section project-figure-section" id="{section_id}">'
    png_name = figure_info.get('png')
    if png_name and (output_dir / 'figures' / png_name).is_file():
        return (
            section +
            f'<div class="section-heading"><p class="eyebrow">{escape(figure_info.get("eyebrow", "ORIGINAL PAPER FIGURE"))}</p>'
            f'<h2>{escape(figure_info["heading"])}</h2></div>'
            '<figure class="kunling-figure">'
            '<div class="diagram-scroll-frame" tabindex="0" role="region" aria-label="Scrollable paper figure">'
            f'<img src="../figures/{escape(png_name)}" alt="{escape(figure_info["heading"], quote=True)}" loading="eager" decoding="async">'
            '</div>'
            f'<figcaption>{escape(figure_info["caption"])}</figcaption>'
            f'<div class="project-links showcase-asset-links"><a href="../figures/{escape(png_name)}" download="{escape(png_name)}">Download original paper figure (PNG) →</a></div>'
            '</figure></section>'
        )
    stem = figure_info.get('stem')
    if not stem:
        return ''
    svg_exists = (output_dir / 'figures' / f'{stem}.svg').is_file()
    drawio_exists = (output_dir / 'figures' / f'{stem}.drawio').is_file()
    if not svg_exists:
        return ''
    archive_label = 'archived ' if figure_info.get('archived') else ''
    dl_links = [
        f'<a href="../figures/{escape(stem)}.svg" download="{escape(stem)}.svg">Download {archive_label}portable SVG →</a>'
    ]
    if drawio_exists:
        dl_links.append(
            f'<a href="../figures/{escape(stem)}.drawio" download="{escape(stem)}.drawio">Download {archive_label}editable Draw.io XML →</a>'
        )
    return (
        section +
        f'<div class="section-heading"><p class="eyebrow">{escape(figure_info.get("eyebrow", "ARCHITECTURE AT A GLANCE"))}</p>'
        f'<h2>{escape(figure_info["heading"])}</h2></div>'
        '<figure class="kunling-figure">'
        '<div class="diagram-scroll-frame" tabindex="0" role="region" aria-label="Scrollable architecture diagram">'
        f'<img src="../figures/{escape(stem)}.svg" alt="{escape(figure_info["heading"], quote=True)}" loading="eager" decoding="async">'
        '</div>'
        f'<figcaption>{escape(figure_info["caption"])}</figcaption>'
        f'<div class="project-links showcase-asset-links">{"".join(dl_links)}</div>'
        '</figure></section>'
    )


def _render_subsystems_block(brief):
    rows = brief.get('subsystems', ())
    snippet = brief.get('contract_snippet')
    if not rows and not snippet:
        return ''
    table_html = ''
    if rows:
        body_rows = ''.join(
            '<tr>'
            f'<td><span class="step-badge">{escape(badge)}</span></td>'
            f'<td><strong>{escape(name)}</strong></td>'
            f'<td><code>{escape(boundary)}</code></td>'
            f'<td>{escape(contract)}</td>'
            f'<td>{escape(prevented)}</td>'
            '</tr>'
            for badge, name, boundary, contract, prevented in rows
        )
        table_html = (
            '<div class="subsystem-table-wrap" role="region" aria-label="System functional decomposition">'
            '<table class="subsystem-table">'
            '<thead><tr><th>Node</th><th>Component</th><th>Module / Boundary</th><th>I/O Contract</th><th>Failure Prevented</th></tr></thead>'
            f'<tbody>{body_rows}</tbody></table></div>'
        )
    snippet_html = ''
    if snippet:
        s_title, s_lang, s_code = snippet
        snippet_html = (
            '<div class="contract-snippet">'
            f'<div class="contract-snippet-head"><span>{escape(s_title)}</span><span class="contract-snippet-lang">{escape(s_lang)}</span></div>'
            f'<pre><code>{escape(s_code)}</code></pre>'
            '</div>'
        )
    return (
        '<section class="portfolio-section project-decomposition-section" aria-labelledby="subsystems-title">'
        '<div class="section-heading"><p class="eyebrow">SYSTEM DECOMPOSITION</p>'
        '<h2 id="subsystems-title">How the parts work together</h2></div>'
        f'{table_html}{snippet_html}</section>'
    )


def render_project_brief(brief, *, output_dir, public_release=False, stylesheet_href='../style.css',
                         demo_script_href='../portfolio-demo.mjs', has_rag_guide=False,
                         has_agent_continue_blog=False, available_blog_pages=None, all_briefs=PROJECT_BRIEFS):
    label = 'PERSONAL PORTFOLIO' if public_release else 'LOCAL REVIEW'
    license_link = ' · <a href="../SITE-LICENSE.txt">Site license</a>' if public_release else ''

    case_href = f'projects/{brief["slug"]}.html'
    standalone_hubs = {
        'projects/financial-rag.html': 'browser-rag/index.html',
        'projects/browser-rag-evidence-inspector.html': 'browser-rag/index.html',
        'projects/qwen-tool-call-controller.html': 'projects/heterogeneous-systems.html',
    }
    hub_href = standalone_hubs.get(case_href, case_href)
    reading_path = next((project for project in PROJECT_PATHS if project['hub_href'] == hub_href), None)
    reading_href = '../blog.html' if (output_dir / 'blog.html').is_file() else ''
    reading_label = 'Browse engineering notes →'
    if reading_path:
        for _, _, chapter_href, _ in reading_path['chapters']:
            if (output_dir / chapter_href).is_file():
                reading_href = '../' + chapter_href
                reading_label = f'Read the {reading_path["short"]} notes →'
                break

    # Keep action links strictly valid in partial synthetic builds.
    actions_html = []
    has_reading_entry = False
    for act_label, href, is_primary in brief['actions']:
        if not has_rag_guide and ('browser-rag/' in href or href in ('../journal.html', '../blog.html')):
            continue
        action_page = href.split('#', 1)[0]
        if action_page in ('../browser-rag/notebook.html', '../07-operational-receipts.html'):
            if not (output_dir / action_page.removeprefix('../')).is_file():
                continue
        if not has_agent_continue_blog and href == '../agent-continue-blog.html':
            continue
        if available_blog_pages is not None:
            rel_href = href.removeprefix('../')
            if (rel_href.startswith('blog-') or rel_href == 'agent-continue-blog.html') and rel_href not in available_blog_pages:
                continue
        if href.startswith('../figures/') and not (output_dir / href.removeprefix('../').split('?', 1)[0]).is_file():
            continue
        cls = ' class="primary-link"' if is_primary else ''
        entry = ' data-case-reading-entry' if (href == reading_href and not has_reading_entry) else ''
        has_reading_entry = has_reading_entry or bool(entry)
        suffix = ' <span>→</span>' if is_primary else ' →'
        actions_html.append(f'<a{cls}{entry} href="{escape(href, quote=True)}">{escape(act_label)}{suffix}</a>')
    reading_link = (
        f'<p class="case-path-link"><a data-case-reading-entry href="{escape(reading_href, quote=True)}">'
        f'{escape(reading_label)}</a></p>'
        if reading_href and not has_reading_entry else ''
    )

    stats_html = ''.join(
        f'<div class="gz-stat-cell" style="--stat-bar:{bar}">'
        f'<p class="gz-stat-value">{escape(val)}</p>'
        f'<p class="gz-stat-label">{escape(desc)}</p></div>'
        for val, desc, bar in brief['metrics']
    )

    figure = brief.get('figure')
    primary_fig = _render_figure_block(figure, output_dir=output_dir, section_id='project-figure') if figure else ''
    subsystems_html = _render_subsystems_block(brief)
    archived_fig = ''
    archived_subsystems = ''
    if figure and figure.get('archived'):
        archived_fig, primary_fig = primary_fig, ''
        archived_subsystems, subsystems_html = subsystems_html, ''
    secondary_fig = (
        _render_figure_block(brief['secondary_figure'], output_dir=output_dir, section_id='related-figure')
        if brief.get('secondary_figure') else ''
    )

    decisions_html = ''.join(
        '<article class="methodology-card project-decision-card">'
        f'<h3>{escape(head)}</h3>'
        f'<p>{escape(body)}</p>'
        f'<p class="methodology-practice">{escape(proof)}</p>'
        '</article>'
        for head, body, proof in brief['decisions']
    )

    sections = [('project-summary', 'Overview')]
    if primary_fig:
        sections.append(('project-figure', 'Paper figure' if figure.get('png') else 'Architecture'))
    if secondary_fig:
        sections.append(('related-figure', 'Related figure'))
    if subsystems_html:
        sections.append(('subsystems-title', 'System components'))
    sections.append(('decisions-title', 'Design decisions'))
    extra_html = ''
    for sec in brief.get('extra_sections', ()):
        items = []
        for item_title, item_href, item_desc in sec['items']:
            if item_href.startswith('../') and not has_rag_guide and (
                item_href.startswith('../0') or item_href.startswith('../browser-rag/')
            ):
                continue
            items.append(
                '<li class="archive-row">'
                f'<div class="archive-row-head"><h3><a href="{escape(item_href, quote=True)}">{escape(item_title)} →</a></h3></div>'
                f'<p class="archive-row-summary">{escape(item_desc)}</p>'
                '</li>'
            )
        if items:
            sections.append((sec['id'], sec['title']))
            extra_html += (
                f'<section id="{escape(sec["id"], quote=True)}" class="portfolio-section">'
                f'<div class="section-heading"><p class="eyebrow">{escape(sec["eyebrow"])}</p>'
                f'<h2>{escape(sec["title"])}</h2></div>'
                f'<ul class="archive-index">{"".join(items)}</ul></section>'
            )

    if archived_fig:
        sections.append(('project-figure', 'Archived figure'))
    if archived_subsystems:
        sections.append(('subsystems-title', 'System components'))
    sections.append(('project-scope', 'My role'))
    section_links = ''.join(
        f'<a href="#{escape(anchor, quote=True)}">{escape(label)}</a>' for anchor, label in sections
    )
    sibling_links = ''.join(
        f'<a href="{escape(other["slug"])}.html">{escape(other["short_name"])} →</a>'
        for other in all_briefs if other['slug'] != brief['slug']
    )

    social_metadata = ''
    if preview := brief.get('social_preview'):
        page_url = escape(f'https://1235357.github.io/projects/{brief["slug"]}.html', quote=True)
        image_url = escape(f'https://1235357.github.io/figures/{preview["image"]}', quote=True)
        social_title = escape(preview['title'], quote=True)
        social_description = escape(preview['description'], quote=True)
        image_alt = escape(preview['image_alt'], quote=True)
        social_metadata = f'''
<link rel="canonical" href="{page_url}">
<meta property="og:type" content="article">
<meta property="og:url" content="{page_url}">
<meta property="og:title" content="{social_title}">
<meta property="og:description" content="{social_description}">
<meta property="og:image" content="{image_url}">
<meta property="og:image:type" content="image/png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{image_alt}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{social_title}">
<meta name="twitter:description" content="{social_description}">
<meta name="twitter:image" content="{image_url}">
<meta name="twitter:image:alt" content="{image_alt}">'''

    return f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="color-scheme" content="light"><meta name="theme-color" content="#fbfaf8">
<title>{escape(brief["title"])} — Project Brief — Zhentong Ye</title>
<meta name="description" content="{escape(brief["subtitle"], quote=True)}">{social_metadata}
{PAPER_BOOT_SCRIPT}
<link rel="stylesheet" href="{escape(stylesheet_href, quote=True)}"></head>
<body class="portfolio-page project-brief-page">
<a class="skip-link" href="#main-content">Skip to content</a>
<header class="site-header portfolio-header">
<a class="wordmark" href="../index.html">{BRAND_MARK_HTML}<span class="wordmark-text">ZHENTONG YE <span>/ {label}</span></span></a>
{render_main_navigation(path_prefix='../', current='projects')}</header>
<main class="portfolio-main" id="main-content">
<section class="personal-hero showcase-hero project-brief-hero" aria-labelledby="brief-title">
<div class="project-brief-hero-copy">
<p class="brief-breadcrumb"><a href="../index.html#projects">Portfolio</a> / <span>Projects</span> / <span>{escape(brief["short_name"])}</span></p>
<p class="eyebrow">{escape(brief["eyebrow"])}</p>
<h1 id="brief-title">{_format_brief_h1(brief["title"])}</h1>
<p class="hero-intro">{escape(brief["subtitle"])}</p>
<p class="availability"><strong>{escape(brief["role"])}</strong> <span class="case-period">{escape(brief["period"])}</span></p>
<div class="hero-actions">{"".join(actions_html)}</div>
{reading_link}
</div>
</section>
<div class="case-reading-content">
<nav class="case-reading-nav" aria-label="On this case study">{section_links}</nav>
<section class="gz-stats" id="project-summary" aria-label="Key verified evidence">{stats_html}</section>
{primary_fig}
{secondary_fig}
{subsystems_html}
<section class="portfolio-section" aria-labelledby="decisions-title">
<div class="section-heading"><p class="eyebrow">DESIGN DECISIONS</p>
<h2 id="decisions-title">{escape(brief.get('decisions_heading', 'How the design works'))}</h2></div>
<div class="education-grid showcase-grid-3">{decisions_html}</div>
</section>
{extra_html}
{archived_fig}{archived_subsystems}<section class="portfolio-section" id="project-scope" aria-label="Scope and attribution">
<div class="section-heading"><h2>My role</h2></div>
<p class="course-bridge showcase-boundary">{escape(brief["boundary"])}</p>
</section>
<section class="portfolio-section project-brief-nav" aria-label="Explore other project briefs">
<div class="section-heading"><h2>Explore other projects</h2></div>
<p><a href="../index.html#projects">Project overview</a> · <a href="../blog.html">Engineering notes</a> · <a href="../atlas.html">Project map</a></p>
<details><summary>All project briefs</summary><div class="project-links">{sibling_links}</div></details>
</section>
</div>
</main>
<footer class="portfolio-footer">© 2026 Zhentong Ye · <a href="https://github.com/1235357/1235357.github.io">Website source</a> · <a href="https://www.linkedin.com/in/tony-zhentong-ye/">LinkedIn</a>{license_link}<span>Engineering notes.</span></footer>
<script type="module" src="{escape(demo_script_href, quote=True)}"></script></body></html>'''


ALL_BRIEF_NAV_LINKS = (
    {'slug': 'financial-rag', 'short_name': 'Financial RAG'},
    {'slug': 'agent-continue', 'short_name': 'Agent Continue'},
    {'slug': 'weflow-harness', 'short_name': 'WeFlow-Harness'},
    {'slug': 'osef-video-evidence', 'short_name': 'OSEF (arXiv:2607.29401v3)'},
    {'slug': 'zebra-techdocs', 'short_name': 'Forge × Zebra'},
    {'slug': 'heterogeneous-systems', 'short_name': 'Heterogeneous Systems'},
    {'slug': 'debate-engine', 'short_name': 'DebateEngine & ReviewReceipt'},
    {'slug': 'cs496-support-evidence-gate', 'short_name': 'CS 496 Evidence Gate'},
    {'slug': 'llava-gi', 'short_name': 'LLaVA-GI'},
    {'slug': 'newspulse-cs310', 'short_name': 'NewsPulse'},
    {'slug': 'spartina-studio', 'short_name': 'Spartina Studio'},
)


def write_project_pages(output_dir: Path, *, public_release=False, stylesheet_href='style.css',
                        demo_script_href='portfolio-demo.mjs', has_rag_guide=False,
                        has_agent_continue_blog=False, available_blog_pages=None) -> list[Path]:
    projects_dir = output_dir / 'projects'
    projects_dir.mkdir(exist_ok=True)
    written = []
    for brief in (*PROJECT_BRIEFS, *RESUME_CASE_STUDIES):
        target = projects_dir / f'{brief["slug"]}.html'
        html = render_project_brief(
            brief,
            output_dir=output_dir,
            public_release=public_release,
            stylesheet_href='../' + stylesheet_href,
            demo_script_href='../' + demo_script_href,
            has_rag_guide=has_rag_guide,
            has_agent_continue_blog=has_agent_continue_blog,
            available_blog_pages=available_blog_pages,
            all_briefs=ALL_BRIEF_NAV_LINKS,
        )
        target.write_text(html, encoding='utf-8')
        written.append(target)
    return written
