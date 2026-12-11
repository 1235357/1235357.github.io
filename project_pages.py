"""Dedicated canonical project brief pages (/projects/<slug>.html) for one-click resume deep links."""
from html import escape
from pathlib import Path

from project_paths import PROJECT_PATHS
from resume_case_studies import RESUME_CASE_STUDIES


BRAND_MARK_HTML = (
    '<span class="gz-brand-mark" aria-hidden="true">'
    '<span style="background:#002fa7"></span>'
    '<span style="background:#ff6b35"></span>'
    '<span style="background:#c5e803"></span>'
    '<span style="background:#ffd500"></span>'
    '</span>'
)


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
    return f'<nav aria-label="Main navigation">{"".join(links)}</nav>'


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
        'eyebrow': 'RETRIEVAL · BROWSER LAB · 10-CHAPTER FIELD GUIDE',
        'title': 'NVIDIA Financial RAG',
        'subtitle': (
            'How can you check a figure quoted from an annual report? I built a browser tool that takes you from a search result '
            'to the exact page and passage in your PDF. The file stays on your device.'
        ),
        'role': 'AI-assisted engineering project · Zhentong Ye',
        'period': 'September 2026 – Present',
        'metrics': (
            ('64 documents', 'Seven subject areas, including 15 synthetic filings, for 48 evaluation queries', '#002fa7'),
            ('14 project notes', 'Separate search collection with links to public sources', '#ff6b35'),
            ('14 project-note queries', 'Hybrid reranking put the expected note first in each built-in check', '#4a6400'),
            ('UTF-16 Spans', 'Exact character-offset provenance preserved through chunking', '#c59b00'),
        ),
        'actions': (
            ('Start with the worked example', '../browser-rag/index.html#source-exercise-title', True),
            ('Search the 14 project notes', '../browser-rag/notebook.html?collection=project_sources#cell-retrieval', False),
            ('Inspect the 14 project-note checks', 'https://github.com/1235357/1235357.github.io/blob/a114cc9a86a340cbae92164f1776e46aab3e8c22/browser-rag/tests/notebook-engine.test.mjs#L78-L101', False),
            ('Try your own PDF', '../browser-rag/inspector.html', False),
            ('Open the interactive notebook', '../browser-rag/notebook.html', False),
            ('Read the five-step guide', '../browser-rag/index.html#reading-path', False),
            ('Inspect an archived model run',
             '../07-operational-receipts.html#a-public-model-run-with-its-evidence-preserved', False),
            ('Python API source', 'https://github.com/1235357/nvidia-financial-rag', False),
        ),
        'figure': {
            'stem': '01-rag-anyscale-architecture',
            'heading': 'Two lifecycles: offline index preparation vs. per-query evidence verification',
            'caption': (
                'Read the diagram first: Panel A prepares source-bound PDF spans once offline; Panel B enforces '
                'per-question retrieval, prompt-budget accounting, and an explicit refusal/abstention gate before releasing any answer.'
            ),
            'requires_file': True,
        },
        'subsystems': (
            ('1', 'Offline & Local PDF Loader', 'browser-rag/pdf-source.mjs',
             'Selected PDF <= 32 MiB -> SHA-256 identity + physicalPageNumber & pageLabel records',
             'Refuses malformed streams and keeps all document bytes local without upload'),
            ('2', 'UTF-16 Source Chunking', 'browser-rag/chunking.mjs',
             '<= 512 UTF-16 code-unit windows preserving exact startUtf16 / endUtf16 spans',
             'Separates synthetic presentation spacing from source character offsets'),
            ('3', 'Okapi BM25 Lexical Index', 'browser-rag/bm25-retrieval.mjs',
             'rankBm25Candidates() (k1=1.5, b=0.75, RRF k=60) + per-term TF/IDF breakdown',
             'Provides inspectable lexical recall on every browser without WebGPU fallback'),
            ('4', 'WebGPU Dense Encoder', 'browser-rag/embedding-source.mjs · .worker.mjs',
             '113.6 MB pinned MiniLM L2-normalized 384-d passage matrix in CacheStorage',
             'Rejects silent CPU downgrades and pins runtime byte counts before inference'),
            ('5', 'Provenance Context Contract', 'browser-rag/context-contract.mjs',
             'assembleProvenanceContext() verifies chunk, queryResult & receipt alignment',
             'Stops stale queries or mismatched document artifacts before prompt assembly'),
            ('6', 'Abstention & Qwen Draft Gate', 'generation-view.mjs · release-manifest.py',
             'Bounded 1,745-token prompt, citation verifier, and UNVERIFIED draft banner',
             'Separates valid JSON citation formatting from adjudicated financial truth'),
        ),
        'contract_snippet': (
            'Provenance consistency & lexical RRF boundary',
            'JavaScript · browser-rag/context-contract.mjs & bm25-retrieval.mjs',
            '''// Shared context envelope requires exact-key provenance match before assembly
const INPUT_KEYS = [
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
                '01 · Separate Offline Preparation from Query Verification',
                'Mixing document ingestion with online query execution hides parsing defects behind model fluency. '
                'Splitting the two lifecycles ensures every chunk retains exact page numbers and UTF-16 character spans before an embedding model ever runs.',
                'Verified in Chapters 01 & 04 plus live PDF.js chunk inspection in browser-rag/inspector.html.',
            ),
            (
                '02 · Check which revenue figure the top result supports',
                'In Chapter 03, the search asks for both segment revenue and company-wide revenue. '
                'Reranking put the Data Center Compute row first in the synthetic Horizon Photonics filing.',
                'That row shows $3,560 million for Q1 FY2026 and $2,410 million for Q1 FY2025. '
                'A separate paragraph gives the company totals of $4,480 million and $3,180 million for those quarters.',
            ),
            (
                '03 · Explicit Failure Contracts & Pinned Same-Origin Assets',
                'Every public model and ONNX runtime file is verified by exact byte length and SHA-256 hash before release; '
                'semantic refusals remain distinct from dependency or transport failures.',
                'Checked by the release manifest and the repository’s browser and Python contract suites.',
            ),
        ),
        'extra_sections': (
            {
                'id': 'chapter-reading-map',
                'eyebrow': 'READING PATH',
                'title': 'Direct links to the 10-chapter field guide',
                'items': (
                    ('01 · Two Lifecycles', '../01-two-lifecycles.html', 'What is prepared once vs. verified per question.'),
                    ('04 · Preserve Evidence Before Embedding', '../04-preserve-evidence-before-embedding.html', 'Surviving PDF text, page bounds, and table columns.'),
                    ('03 · Ranking Is Not Confidence', '../03-ranking-is-not-confidence.html', 'Why top-k similarity still misses exact fiscal facts.'),
                    ('05 · Generation Is Not Verification', '../05-generation-is-not-verification.html', 'What reaches the prompt and what a citation proves.'),
                    ('06 · Evaluation Labels Before Scores', '../06-evaluation-labels-before-scores.html', 'Human adjudication before aggregate metrics.'),
                    ('09 · Structured Data & SQL', '../09-structured-data-rag.html', 'Route exact arithmetic and fiscal table queries safely.'),
                    ('10 · Production Scalability', '../10-production-scalability.html', 'Ray CPU/GPU pipelines, KV prefix affinity, and caches.'),
                    ('02 · Contracts Before Services', '../02-contracts-before-services.html', 'Request-scoped ownership and failure semantics.'),
                    ('07 · Operational Receipts', '../07-operational-receipts.html', 'Browser execution ownership and verification receipts.'),
                    ('08 · Source-Bound Startup', '../08-source-bound-startup.html', 'Load pinned snapshots and guard service startup.'),
                ),
            },
        ),
        'boundary': (
            'Honest scope boundary: The public browser lab runs strictly on the reader device with pinned same-origin weights. '
            'Native answer drafts and source-cell candidates remain unadjudicated; no held-out financial accuracy leaderboard claim is made here.'
        ),
    },
    {
        'slug': 'agent-continue',
        'short_name': 'Agent Continue',
        'theme': 'ikb',
        'accent_bar': '#002fa7',
        'eyebrow': 'AGENTIC RUNTIME · MV3 EXTENSION · WINDOWS–LINUX MCP BRIDGE',
        'title': 'Agent Continue v5.9.1',
        'subtitle': (
            'I built a browser extension that schedules follow-up requests and connects to tools on Windows and Linux. '
            'When an upgrade failed in a test, the Windows bridge restored both the working version and its rollback target.'
        ),
        'role': 'Creator & maintainer · Spartina Technology',
        'period': '2026 – Present',
        'metrics': (
            ('26 Tools (18+8)', '18 core PowerShell/file/PTY/SSH + 8 toggleable Computer Use UIA tools', '#002fa7'),
            ('L1–L6 Matrix', 'Readiness, pairing, execution, and revocation checks', '#047857'),
            ('Workers Default', 'Persistent Cloudflare Workers OAuth 2.1 + OpenAI Tunnel + TUN Fake-IP check', '#ff6b35'),
            ('Gemini Guard', 'Paired visible Deny+Allow sibling validation across gem-banner consent cards', '#ffd500'),
        ),
        'actions': (
            ('Read 5-Stage Engineering Blog', '../agent-continue-blog.html', True),
            ('Trace a failed upgrade', '../blog-ac-04-rollback-evidence.html', False),
            ('Open 6-Layer Interactive Explorer', '../agent-continue.html', False),
            ('Download v5.9.1 Releases', 'https://github.com/Spartina-Technology/agent-continue/releases', False),
            ('Privacy & Security Model', '../agent-continue/privacy.html', False),
        ),
        'figure': {
            'stem': 'agent-continue-system-architecture',
            'heading': '6-layer execution boundary: browser MV3 to private GPU workstations',
            'caption': (
                'Read the diagram first: Windows acts as the sole public-egress host via OpenAI Tunnel stdio or OAuth 2.1 HTTPS relay, '
                'while Windows OpenSSH Agent Forwarding reaches private Linux compute nodes without exposing SSH keys or internal ports.'
            ),
            'requires_file': True,
        },
        'secondary_figure': {
            'stem': 'agent-continue-transport-recovery',
            'heading': 'Dual transport parity, Workers default & L1–L6 reboot-resilient recovery',
            'caption': (
                'The local HTTP handler and managed stdio entry point evaluate shared tool-policy rules. '
                'The HTTP self-test checks loopback behavior and reports the results by layer.'
            ),
        },
        'subsystems': (
            ('1', 'MV3 Scheduler & Gemini Guard', 'background.js · editor-commit.js · content.js · adapter.js',
             'Paired Deny+Allow gem-banner guard, receiptBoundaryToken & highRiskActionOptionPattern',
             'Stops silent outer-bar auto-clicks, duplicate prompt commits & unapproved merges'),
            ('2', 'L2/L4 Targeted Reboot Probe', 'bridge-origin.mjs · connect.js (39140..39150)',
             'Separates /readyz 200 vs /ext/status 401/403 (re-pair) & L3 tunnel heals cleanly',
             'Eliminates blind full-reinstall fallbacks after Windows logon or port collisions'),
            ('3', 'Workers Relay & TUN Diagnostics', 'worker-relay-client.mjs · public-endpoint.mjs',
             'Default cloudflare-worker OAuth 2.1 relay, 198.18.0.0/15 Fake-IP & Error 1033 probes',
             'Prevents ephemeral URL loss across reboots and diagnoses Clash/VPN TUN blocks cleanly'),
            ('4', 'HTTP self-test', 'bridge/streamable-http-server.mjs · /ext/self-test',
             'Checks live echo and status, rejected requests, session handling, and pause behavior',
             'Records outcomes from the Windows bridge, including the result of each probe'),
            ('5', '26-Tool Host (18+8) & DPAPI', 'windows-full-mcp.mjs · one-click-engine.mjs',
             '18 core shell/file/PTY/SSH + 8 toggleable Computer Use UIA tools; DPAPI ProtectedData',
             'Separates toggleable UI tools from headless core workflows while protecting secrets'),
            ('6', 'Revocation and pause', 'bridge/streamable-http-server.mjs · L6_revocation',
             'Checks how the bridge treats revoked credentials and paused operations',
             'Separates an intentional policy denial from a transport or session outage'),
        ),
        'contract_snippet': (
            'Fail-closed shared security gate across HTTP relay and OpenAI Tunnel stdio',
            'JavaScript · agent-continue/bridge/mcp-security.mjs',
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
    paused = true;              // Corrupt or unreadable policy fails closed
    computerUseEnabled = false;
  }
}''',
        ),
        'decisions': (
            (
                '01 · Separate readiness, pairing, and revocation',
                'A single online badge hides whether failures sit in L1 browser permissions, L2 Windows Task Scheduler, L3 tunnel/relay, or L4 pairing/OAuth. '
                'The Windows HTTP self-test runs diagnostic probes for authorization, session handling, tool execution, and paused operations.',
                'The v5.9.1 source and local test fixtures document the specific responses. The chapter traces what the probes can establish.',
            ),
            (
                '02 · Diagnose a failed connection after restart',
                'The bridge uses a persistent Cloudflare Worker address by default. The connection screen checks whether '
                'the bridge responds and whether it recognizes the browser. These checks help users decide when to pair again.',
                'In the chapter example, the local service returned HTTP 200 while the browser’s pairing check returned HTTP 403.',
            ),
            (
                '03 · Paired-Button Gemini Consent Guard & Honest Channel Prompts',
                'Gemini remy-confirmation-card and gem-banner UIs risk outer toolbar collisions unless checked with visible paired Deny+Allow controls. '
                'Separating OpenAI Tunnel from Gemini/Claude OAuth onboarding removes false "Needs OpenAI Key" warnings and aligns EN/ZH guidance.',
                'Backed by deterministic DOM consent tests alongside highRiskActionOptionPattern deny precedence.',
            ),
        ),
        'extra_sections': (),
        'boundary': (
            'Operational boundary: All 8 toggleable Computer Use UIA/screen tools require an unlocked interactive Windows session; '
            'the 18 core PowerShell, file, PTY, and OpenSSH tools continue headlessly. Extension storage never persists API keys or Operator PINs.'
        ),
    },
    {
        'slug': 'weflow-harness',
        'short_name': 'WeFlow-Harness',
        'theme': 'safety-orange',
        'accent_bar': '#ff6b35',
        'eyebrow': 'MULTI-AGENT HARNESS · ROLE-SCOPED RETRIEVAL · APACHE-2.0',
        'title': 'WeFlow-Harness',
        'subtitle': (
            'I built tests and a browser lab to check which documents the team’s assistant could show each user. '
            'In a local test, the same search returned only the public FAQ for the customer role and added an internal note for sales.'
        ),
        'role': 'Contributor & open-source showcase/verification builder · Apache-2.0 (foundation by Yingda Yu & contributors)',
        'period': '2026 – Present',
        'metrics': (
            ('34 MCP Tools', 'JSON-RPC tool registry and a separate candidate filter', '#ff6b35'),
            ('4-Tier RBAC', 'Role-scoped lexical reference and filtering before hybrid rank fusion', '#002fa7'),
            ('5-Stage Lab', 'Browser exercises for comparing scope, search, and tool selection', '#047857'),
            ('2 sample records', 'One public FAQ and one internal note in the role test', '#ffd500'),
        ),
        'actions': (
            ('Launch Live 5-Stage Browser Lab', 'https://1235357.github.io/weflow-harness/', True),
            ('Read Engineering Deep-Dive Blog', '../blog-weflow-harness.html', False),
            ('Follow a project question through Forge and Grass', '../blog-weflow-07-context-in-a-real-workflow.html', False),
            ('Replay a staged draft', '../blog-weflow-06-durable-draft.html', False),
            ('Read the companion guide on the WeFlow site', 'https://1235357.github.io/weflow-harness/guide/index.html', False),
            ('View GitHub Repository', 'https://github.com/1235357/weflow-harness', False),
            ('Systems Case Study', 'heterogeneous-systems.html', False),
        ),
        'figure': {
            'stem': 'weflow-harness-architecture',
            'heading': '3-tier runtime: Edge adapters, scope matrix, and role-scoped retrieval',
            'caption': (
                'Read the diagram first: zero-import edge adapters pass the symmetric two-way scope matrix and lossless context ledger '
                'into SQLite text and vector retrieval, hybrid rank fusion, tool filtering, and the five-stage browser lab.'
            ),
            'requires_file': True,
        },
        'subsystems': (
            ('1', 'Zero-Import Edge Adapters', 'weflow/edge_heartbeat.py · weflow/wechat/',
             'Typed envelopes + PEP 562 lazy import keeping cold startup < 85 sys.modules',
             'Isolates desktop client updates and UI quirks from orchestrator state'),
            ('2', 'Two-Way Scope Matrix & Ledger', 'weflow/power_context/ · LosslessContextLedger',
             'Symmetric inbound + outbound allowlist enforcing enterprise/private isolation',
             'Blocks private chat context from leaking into enterprise queries and vice versa'),
            ('3', 'Role scopes in retrieval', 'weflow/rag/rbac_hybrid_rag.py and weflow/rag/engine.py',
             'The lexical reference filters by domain in SQL. The hybrid store filters candidates before rank fusion.',
             'Lets the reader inspect where each route applies the role filter'),
            ('4', 'Hybrid RRF & Provenance Lock', 'weflow/rag/engine.py (PROVENANCE_RANK)',
             'BM25 + dense RRF (k=60), monotonic overwrite lock, 0-token abstention gate',
             'Stops lower-rank AI drafts from overwriting verified human user_fact entries'),
            ('5', 'Candidate tools and merge checks', 'weflow/orchestration/context_cache.py · weflow/git_pool/',
             'Restricts candidate names for a read-only context, and checks static call sites during integration',
             'Makes candidate visibility and code compatibility separately testable'),
            ('6', '5-Stage Parity Browser Lab', 'weflow_site/ (Scope -> RBAC -> Ledger -> Pruner -> Growth)',
             'Zero-dependency ES modules reproducing Python gate vectors in browser',
             'Enables static interactive auditing across all fail-closed boundaries'),
        ),
        'contract_snippet': (
            'Role-to-domain mapping and provenance rank for fact updates',
            'Python · weflow/rag/engine.py & weflow/mcp_server.py',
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
                '01 · Scope candidates before rank fusion',
                'The SQLite lexical reference applies the role filter before limiting the ordered results. '
                'The hybrid store scores vectors only for eligible rows and filters up to 40 matches from a shared text index before combining the rankings. '
                'That shared limit can leave eligible text matches out of the hybrid results.',
                'The two public retrieval implementations show the filter order. The Stage 2 browser exercise illustrates scoped results.',
            ),
            (
                '02 · Symmetric Two-Way Scope Matrix & Zero-Import Edge Decoupling',
                'Desktop automation adapters are fragile across OS updates; coupling them to agent reasoning creates runaway messaging risks. '
                'Enforcing inbound AND outbound allowlists with zero core imports keeps messaging fail-closed by default.',
                'Tested across dual-OS GitHub Actions CI (ubuntu-latest + windows-latest) and browser lab Stage 1.',
            ),
            (
                '03 · Check tool choices and code changes separately',
                'The assistant filters the proposed tools when a task requires read-only access. '
                'A separate check looks for Python calls that a change in another file would break.',
                'Stage 4 of the browser lab illustrates tool selection. In a merge test, the checker caught a call '
                'with two arguments after a change on another branch made a third argument mandatory.',
            ),
        ),
        'extra_sections': (),
        'boundary': (
            'Attribution & scope boundary: Architectural foundation authored by Yingda Yu & Spartina Technology contributors; '
            'Zhentong Ye contributed verification-harness engineering, collision-free architecture compilation, dual-OS CI, and the live 5-stage showcase under Apache-2.0.'
        ),
    },
    {
        'slug': 'osef-video-evidence',
        'short_name': 'OSEF (arXiv:2607.29401v3)',
        'theme': 'lemon',
        'accent_bar': '#ca8a04',
        'eyebrow': 'FIRST-AUTHOR RESEARCH · ARXIV:2607.29401V3 · VIDEO EVIDENCE GROUNDING',
        'title': 'OSEF: One-Step Evidence Fusion for Cross-Video Scene Procedure Planning',
        'subtitle': (
            'I studied how to predict a sequence of actions and locate it in the right video. '
            'Pooling evidence from overlapping clips for the same sequence improved joint success by 2.40–6.79 percentage points '
            'in four matched comparisons on development data.'
        ),
        'social_preview': {
            'title': 'OSEF v3: Video Evidence for Procedure Planning',
            'description': 'A first-author research preprint on predicting an action sequence and locating its supporting video interval.',
            'image': 'osef-social-preview.png',
            'image_alt': 'OSEF v3 by Zhentong Ye with a diagram marking a supporting interval in a candidate video.',
        },
        'role': 'First author · Zhentong Ye et al. (arXiv:2607.29401v3)',
        'period': 'September 2025 – Present · arXiv v3 (November 28, 2026)',
        'metrics': (
            ('+2.40–6.79 pp', 'Joint-success gain at IoU 0.5 in four matched development comparisons without retraining', '#002fa7'),
            ('11 sources', '25,750 eligible videos at the three-action setting', '#4a6400'),
            ('71.87% vs 8.01%', 'NIV T=3 query-only plan accuracy vs joint success (grounding gap)', '#ff6b35'),
            ('7 original figures', 'Four from the main paper and three from the supplement', '#c59b00'),
        ),
        'actions': (
            ("Read Author's Guided Paper Walkthrough", '../blog-osef-video-evidence.html', True),
            ('Read the benchmark audit', '../blog-osef-02-benchmark-audit.html', False),
            ('Read the scoring-rule study', '../blog-osef-03-reference-sensitivity.html', False),
            ('Read arXiv Preprint (v3)', 'https://arxiv.org/abs/2607.29401v3', False),
            ('July 2026 Archive (v1)', 'https://arxiv.org/abs/2607.29401v1', False),
        ),
        'figure': {
            'png': 'osef-paper-fig3-architecture-cm.png',
            'eyebrow': 'ORIGINAL PAPER FIGURE 3 · ARCHITECTURE & COMPATIBLE-MASS DECODING',
            'heading': 'Token-global E2P adapter & Compatible-Mass decoding (arXiv v3)',
            'caption': (
                'The illustrated four-video setting uses 64 clip tokens and 544 interval conditions. '
                'Panel (b) shows two overlapping intervals supporting the same complete plan (0.30 + 0.29 > 0.31). Figure from OSEF v3 by Zhentong Ye and co-authors (CC BY 4.0).'
            ),
            'requires_file': True,
            'archived': False,
        },
        'secondary_figure': {
            'png': 'osef-paper-fig2-benchmark-audit.png',
            'eyebrow': 'ORIGINAL PAPER FIGURE 2 · BENCHMARK AUDIT',
            'heading': 'Benchmark inventory by source and label type',
            'caption': (
                'Counts recordings and three-action windows by label source. The paper withholds GUIDE from ranking after finding that '
                '933 of 1,291 validation query–plan pairs occur in training. Figure from OSEF v3 by Zhentong Ye and co-authors (CC BY 4.0).'
            ),
        },
        'decisions_heading': 'Method, evaluation, and reference sensitivity',
        'subsystems': (
            ('1', 'Start & Goal State Query', 'Starting + goal descriptions + candidate video set',
             'Conditions retrieval and planning jointly across a multi-video candidate pool',
             'Grounds action sequence predictions in candidate visual timelines rather than pure language priors'),
            ('2', 'Candidate Video Interval Lattice', 'Multi-video temporal interval candidates',
             'Retains multiple candidate intervals per video alongside overlap IoU compatibility',
             'Keeps runner-up intervals alive when same-video spans support identical action plans'),
            ('3', 'Evidence-to-Plan Adapter', 'Per-interval action-sequence conditioning',
             'Conditions complete ordered action-sequence predictions individually on each interval',
             'Distinguishes conflicting action sequences supported by different spans in the same video'),
            ('4', 'Compatible-Mass Decoding', 'arXiv v3 overlap probability pooling',
             'Pools mass across overlapping same-video spans predicting the same plan (+2.40 to +6.79 pp without retraining on matched dev comparisons across NIV, CrossTask & COIN)',
             'Lets several eligible intervals contribute before the model chooses one'),
            ('5', 'Benchmark Inventory and Evaluation', 'Table 3 separates historical video–plan scores from joint success',
             'Historical analysis covers 14 settings across nine planner families. Eight converted settings are diagnostic.',
             'The four matched joint comparisons use native NIV, CrossTask, and COIN development cohorts.'),
            ('6', 'Fixed-Prediction NIV Diagnostic', '16-bin intervals vs. original endpoints (predictions fixed)',
             'The joint-success gain shifts from +2.40 to −3.10 percentage points when only the scoring reference changes',
             'Surfaces temporal endpoint alignment sensitivity under strict single-reference joint evaluation'),
        ),
        'contract_snippet': (
            'Compatible-mass interval pooling & single-reference joint evaluation criterion',
            'Formulation · OSEF (arXiv:2607.29401v3)',
            '''# Compatible-mass decoding pools mass across sufficiently overlapping same-video spans:
compatible(h', h) = same_video(h', h) and IoU(interval[h'], interval[h]) >= tau_overlap
P_compat(plan | q) = sum_{h' in compat(plan)} P_adapter(plan, interval[h'] | q)
# Strict single-reference joint success (one reference item must match all 3 predicates):
joint_success = (pred_video == ref_video) and (pred_plan == ref_plan) and (IoU(pred_span, ref_span) >= tau)
# 3-action NIV diagnostic (fixed predictions): +2.40 pp on 16-bin vs. -3.10 pp on original endpoints''',
        ),
        'decisions': (
            (
                'Condition the action plan on each interval',
                'The evidence-to-plan adapter conditions action-sequence prediction on each candidate video interval.',
                'Two intervals from the same video can support different action sequences.',
            ),
            (
                'Pool evidence for the same complete plan',
                'Compatible-mass decoding pools probability mass from sufficiently overlapping intervals in the same video '
                'when they support the same complete action sequence.',
                'Across four matched development-data comparisons on NIV, CrossTask, and COIN, mean joint success '
                'improved by 2.40–6.79 percentage points without retraining.',
            ),
            (
                'Evaluate against a single reference',
                'Joint success requires that the predicted video and complete action sequence match the same reference '
                'and that the predicted interval meets the overlap threshold for that reference.',
                'In the three-action NIV diagnostic, changing the temporal reference from 16-bin intervals to '
                'the original annotation endpoints turned a +2.40-point gain into a −3.10-point change. '
                'The predictions and reference examples stayed fixed.',
            ),
        ),
        'extra_sections': (),
        'boundary': (
            'Scientific honesty boundary: Zhentong Ye is the first author of arXiv:2607.29401v3. External real-video diagnostics '
            '(5 matched visual banks on 103 original NIV videos, DaRA natural opposite-order warehouse pairs, and EventKitchen CLIP ViT-L/14 retrieval) '
            'are retained explicitly as development diagnostics separate from the 11-source main tables—including negative and mixed outcomes and temporal-reference sensitivity.'
        ),
    },
    {
        'slug': 'zebra-techdocs',
        'short_name': 'Forge × Zebra & CS 496',
        'theme': 'ikb',
        'accent_bar': '#002fa7',
        'eyebrow': 'PRACTICUM DELIVERY · VERSION-AWARE DOCUMENTATION VERIFICATION',
        'title': 'Northwestern Forge × Zebra & CS 496 Evidence Agent',
        'subtitle': (
            'Which support questions point to gaps in the documentation? I helped our team review 54 forum cases '
            'and publish nine findings from a separate audit of Zebra’s guides. My CS 496 prototype checks whether a guide applies to a device.'
        ),
        'role': 'Team contributor (Northwestern The Forge Practicum) & prototype author (CS 496)',
        'period': 'Fall 2026 (Delivered December 2026)',
        'metrics': (
            ('54 Forum Cases', 'Retrospective reviews of public developer questions', '#002fa7'),
            ('9 Live Findings', 'Human-verified source-linked discrepancies on techdocs.zebra.com', '#047857'),
            ('4-Tab Portal', 'Plain-English public Vercel portal + 4-page executive PDF report', '#ff6b35'),
            ('Typed Gate', 'CS 496 enforces OS/hardware preconditions before any LLM call', '#ffd500'),
        ),
        'actions': (
            ('Open Live Practicum Portal', 'https://zebra-techdocs-practicum.vercel.app/', True),
            ('Read Practicum Deep-Dive Blog', '../blog-zebra-techdocs.html', False),
            ('Compare the same field across two documentation editions', '../blog-zebra-02-versioned-triage.html', False),
            ('Interactive Workflow Diagram', '../figures/forge-docs-workflow.html', False),
            ('Zebra Public Archive GitHub', 'https://github.com/1235357/zebra-public-site-archive', False),
            ('CS 496 Evidence Agent GitHub', 'https://github.com/1235357/cs496-evidence-agent', False),
        ),
        'figure': {
            'stem': 'forge-docs-workflow',
            'heading': 'Documentation verification pipeline: source capture to human-adjudicated findings',
            'caption': (
                'Read the diagram first: versioned TechDocs capture feeds 54 retrospective forum cases alongside 9 separate live-audit findings, '
                'CS 496 hardware/version preconditions, and an immutable workbench bundle — keeping cross-model leaderboard claims excluded.'
            ),
            'requires_file': True,
        },
        'subsystems': (
            ('1', 'Live TechDocs Source Capture', 'zebra-public-site-archive (techdocs.zebra.com)',
             'Links to public vendor pages and source excerpts for human review',
             'Separates the recorded finding from later changes to the vendor page'),
            ('2', '54 Retrospective Forum Cases', 'Browser verification harness · guidance-planner.js',
             'Retrospective review of 54 public forum developer questions alongside 9 separate live TechDocs audit findings',
             'Identifies recurring device-version discrepancies without conflating forum review with synthetic leaderboards'),
            ('3', 'CS 496 Precondition Resolver', 'cs496-evidence-agent/version_role_review.py',
             'Inspects target OS, model family & role constraints prior to passage ranking',
             'Blocks cross-version hallucination before any configured LLM endpoint runs'),
            ('4', 'Exclusive Workbench Bundle', 'cs496-evidence-agent/case_workbench.py',
             'Writes immutable COMPLETE.json receipt with network_called=False on inspect',
             'Separates local case review from unapproved publication or silent model calls'),
            ('5', 'Exhibition Handoff Artifacts', 'DELIVERY.md · forge-2026-exhibition release',
             'Pins 4-page executive PDF (e9eb3a0c...), 56s screen capture & Draw.io SVG',
             'Separates frozen exhibition handoff artifacts from ongoing lab iterations'),
            ('6', '4-Tab Plain-English Portal', 'zebra-techdocs-practicum.vercel.app',
             'Presents 9 human-verified live findings linked straight to official Zebra pages',
             'Withholds fabricated leaderboard numbers when model evaluation remains open'),
        ),
        'contract_snippet': (
            'Fail-closed local workbench inspection receipt before review handoff',
            'Python · cs496-evidence-agent/case_workbench.py',
            '''def write_bundle(directory, files, *, stage, status, input_identity):
    # Written last into exclusive directory; partial bundles emit no COMPLETE.json
    receipt = {
        "schema": "private-case-workbench/v1",
        "stage": stage,                       # "inspect" | "review"
        "status": status,
        "input": input_identity,
        "network_called": False,
        "model_inference_performed": False,
        "answer_approved": False,
        "publication_approved": False,
    }
    directory.mkdir(exist_ok=False)''',
        ),
        'decisions': (
            (
                '01 · Browser-Native Verification Against Live Technical Docs',
                'Static doc snapshots drift rapidly across enterprise device OS releases. '
                'We reviewed 54 retrospective public forum cases to derive checks for technical writers. In a separate live audit of current TechDocs pages, we verified nine source-linked findings.',
                'Delivered December 2026 as a 4-tab plain-English Vercel portal and 4-page executive PDF.',
            ),
            (
                '02 · Separate Human-Verified Findings from Unadjudicated Model Scores',
                'Publishing synthetic leaderboard percentages invites false confidence in safety-critical enterprise setup flows. '
                'Every finding links directly to exact public documentation pages while explicitly withholding cross-model score claims.',
                'Audited in zebra-public-site-archive and interactive workflow explorer.',
            ),
            (
                '03 · Enforce Typed Preconditions Before Calling Any LLM (CS 496)',
                'Hardware and SDK docs fail silently when answers mix incompatible Android/OS/model versions. '
                'The CS 496 documentation agent resolves version and device preconditions deterministically before assembling retrieval context.',
                'Implemented in Python inside 1235357/cs496-evidence-agent.',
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
                        'Rejects mismatched device/SDK version citations before LLM synthesis rather than relying on prompt instructions alone.',
                    ),
                ),
            },
        ),
        'boundary': (
            'Honest boundary: Team practicum delivery at Northwestern The Forge (Fall 2026). All cited findings use public Zebra Technologies documentation; '
            'no private corporate telemetry or comparative commercial model leaderboard claim is published.'
        ),
    },
    {
        'slug': 'heterogeneous-systems',
        'short_name': 'Heterogeneous Systems',
        'theme': 'safety-orange',
        'accent_bar': '#047857',
        'eyebrow': 'SYSTEMS ENGINEERING CASE STUDY · LOCAL MOE INFERENCE & MULTI-AGENT OPS',
        'title': 'Heterogeneous Local LLM Serving & Multi-Agent Control Plane',
        'subtitle': (
            'I helped the team check whether a model server could accept a chat while busy. '
            'In one test, a long request occupied the only slot. The server returned its model list in about 35 ms while short chat requests timed out.'
        ),
        'role': 'Technical Co-Lead & Infrastructure Contributor · Spartina Technology (co-developed with Founder & Architect Yingda Yu)',
        'period': 'May 2026 – Present',
        'metrics': (
            ('262,144 Tokens', 'Configured context limit of the local standby tier', '#047857'),
            ('125B-A6B MoE', 'Hot expert VRAM slots + pinned DDR5 RAM experts + INT8 KV cache', '#002fa7'),
            ('On-Demand', 'Media worker starts for jobs and is designed to release allocations afterward', '#ff6b35'),
            ('0-Token Gates', '5-layer SOP accepts only exit-code 0 scripts & AST merge checks', '#ffd500'),
        ),
        'actions': (
            ('Explore WeFlow-Harness Brief', 'weflow-harness.html', True),
            ('Read the Qwen cutover note', '../qwen-serving-cutover.html', False),
            ('Work the single-slot timing exercise', '../blog-strata-04-request-admission.html', False),
            ('Follow a retrieved passage to the model', '../blog-strata-05-context-to-generation.html', False),
            ('Read the dated model-service receipt', '../blog-strata-06-serving-identity.html', False),
            ('Explore Agent Continue Brief', 'agent-continue.html', False),
            ('Spartina Technology on GitHub', 'https://github.com/Spartina-Technology', False),
        ),
        'figure': {
            'stem': 'heterogeneous-inference-control-plane',
            'heading': 'Heterogeneous MoE memory tiering, 3-tier failover & 5-layer objective gates',
            'caption': (
                'Read the diagram first: the OpenAI-compatible routing bus fans out downward into Tier 2 125B-A6B MoE (single 24 GB GPU with 250 GiB DDR5, '
                '262,144-token configured limit), Tier 3 local continuity, and on-demand media worker pools before script gates check candidate worktrees.'
            ),
            'requires_file': True,
        },
        'subsystems': (
            ('1', 'OpenAI-Compatible Routing Bus', 'Unified /v1/chat/completions failover gateway',
             'Routes agent requests across three isolated tiers with health checks',
             'Simplifies endpoint switching during cluster maintenance windows'),
            ('2', '24 GB GPU + 250 GiB DDR5 MoE Pool', 'Tier 2 125B-A6B sparse MoE standby engine',
             'GPU hot expert cache + DDR5 pinned weights + INT8 KV cache (262,144-token configured limit)',
             'Allows single-workstation MoE loading under strict GPU VRAM budgets'),
            ('3', 'Local Continuity Pool (Tier 3)', 'Quantized compact standby lane',
             'Handles health probes and bounded tool turns while Tier 1 or Tier 2 reloads',
             'Maintains orchestrator responsiveness across upstream restarts'),
            ('4', '5-Layer Isolated Worktree SOP', 'Architect -> Worker -> Gate -> Reviewer -> Owner',
             'Assigns disjoint files inside isolated worktrees under explicit acceptance specs',
             'Prevents multi-agent merge corruption and speculative unverified claims'),
            ('5', '0-Token Objective Gate Queue', 'Deterministic compiler, test, AST & secret scanners',
             'Accepts candidate worktrees strictly on exit-code 0 in tested checks before human review',
             'Rejects broken builds and missing evidence without spending LLM tokens on validation'),
            ('6', 'On-Demand Burst Media Worker', 'Diffusion & vision subprocess worker',
             'Starts when media jobs arrive and is designed to release allocations upon exit',
             'Avoids keeping heavy vision pipelines resident during text-only intervals'),
        ),
        'contract_snippet': (
            'Sanitized 3-tier failover policy and deterministic 0-token acceptance gate',
            'JSON Contract · Heterogeneous Control Plane',
            '''{
  "routing_bus": "openai-compatible-v1",
  "configured_context_limit": 262144,
  "tiers": [
    {"id": "tier1-primary",  "role": "high-throughput cluster endpoint"},
    {"id": "tier2-standby",  "role": "125B-A6B MoE (24 GB VRAM cache + 250 GiB DDR5 pinned + INT8 KV)"},
    {"id": "tier3-fallback", "role": "local quantized continuity pool"}
  ],
  "gate_contract": {"require_exit_code": 0, "checks": ["build", "tests", "ast", "secret_scan"]},
  "burst_media": {"mode": "on-demand", "release_allocations_on_exit": true}
}''',
        ),
        'decisions': (
            (
                '01 · Heterogeneous MoE Offloading on a Single 24 GB GPU',
                'The local runtime caches frequently used experts on the GPU, pins the complementary expert weights in DDR5 RAM, and uses an INT8 KV cache. '
                'The 262,144-token window is the configured limit for this build.',
                'The engine reported Flash Next while the catalog still listed a Qwen4 compatibility name. Earlier short probes recorded decode throughput. Full-window performance and failover interruption require separate tests.',
            ),
            (
                '02 · 0-Token Objective Script Gates Instead of Self-Reported Model Success',
                'LLM workers routinely declare tasks finished while builds fail, tests break, or secrets leak. '
                'The 5-layer SOP gates every worktree branch on deterministic exit-code 0 compile, unit-test, AST signature, and secret scans before an independent reviewer inspects the diff.',
                'Scripted checks reject missing evidence in the tested cases and feed observed failures into operating rules.',
            ),
            (
                '03 · On-Demand Media Jobs Alongside LLM Serving',
                'Keeping diffusion and vision pipelines resident wastes multi-GPU memory during text-heavy hours. '
                'The design starts the media worker for diffusion or vision jobs and releases its allocations on worker exit. Idle footprint depends on the observed runtime and other workloads.',
                'Co-developed with Founder & Architect Yingda Yu across the Spartina production control plane.',
            ),
        ),
        'extra_sections': (),
        'boundary': (
            'Attribution & privacy boundary: Co-developed at Spartina Technology with Founder & Architect Yingda Yu (who authored core platform services and product workflows). '
            'This public brief documents sanitized systems architecture only — zero internal hosts, network topology, credentials, or client data are disclosed.'
        ),
    },
    {
        'slug': 'debate-engine',
        'short_name': 'DebateEngine & ReviewReceipt',
        'theme': 'lemon-green',
        'accent_bar': '#4f46e5',
        'eyebrow': 'EVALUATION SYSTEMS · STRUCTURED CRITIQUE & BLIND HUMAN REVIEW',
        'title': 'DebateEngine v0.2.0 & ReviewReceipt',
        'subtitle': (
            'I built two tools to make disagreements easier to inspect. DebateEngine can preserve a dissenting critique alongside the final verdict. '
            'ReviewReceipt hides who wrote each answer and shows the answers in opposite orders to two reviewers.'
        ),
        'role': 'Author & builder · Open-source Python package, GitHub Action & React/Hono web app',
        'period': '2026',
        'metrics': (
            ('PyPI v0.2.0', 'Installable Python package + drop-in GitHub Action with SARIF', '#047857'),
            ('Pydantic v2', 'Strict typed claim/risk schemas reject unstructured prose drift', '#002fa7'),
            ('Minority Kept', 'Dissenting critiques survive synthesis alongside consensus verdicts', '#ff6b35'),
            ('Blind /blind', 'Complementary candidate order and a two-ballot reveal gate', '#ffd500'),
        ),
        'actions': (
            ('Open DebateEngine Live Demo', 'https://1235357.github.io/debate-engine/', True),
            ('Read DebateEngine Blog', '../blog-debate-engine.html', False),
            ('Read ReviewReceipt Blind-Review Blog', '../blog-reviewreceipt-blind.html', False),
            ('DebateEngine on GitHub', 'https://github.com/1235357/debate-engine', False),
            ('Open ReviewReceipt Web App', 'https://scopecheck-zye.app.space/', False),
            ('ReviewReceipt on GitHub', 'https://github.com/1235357/reviewreceipt-deepspace', False),
        ),
        'figure': {
            'stem': 'debate-engine-architecture',
            'heading': 'Adversarial structured critique paired with order-masked blind evaluation',
            'caption': (
                'The left lane follows structured critiques into synthesis and SARIF export. '
                'The right lane follows a separate ReviewReceipt ballot through review and reveal.'
            ),
            'requires_file': True,
        },
        'subsystems': (
            ('1', 'Pydantic v2 Task & Claim Schema', 'debate_engine/schemas/ (config · critique · consensus)',
             'Enforces TaskType, target_area, evidence, and severity enums on every round',
             'Rejects unstructured prose critiques before synthesis or SARIF formatting runs'),
            ('2', 'Multi-Round Debate', 'debate_engine/orchestration/debate.py (DebateOrchestrator)',
             'Collects proposals, peer critiques, and revisions for a judge to synthesize',
             'Uses structured critique fields across rounds'),
            ('3', 'Critic Labels and Disagreement', 'orchestration/base.py (anonymize_critiques)',
             'Replaces critic labels before peer review and retains the adversarial role flag',
             'The judge can record disagreements and minority opinions'),
            ('4', 'Evaluation and SARIF Export', 'debate_engine/output/sarif.py · eval/metrics.py',
             'Measures serious critique uptake among meaningful revisions with CIS',
             'Exports selected summary critiques as code-scanning records'),
            ('5', 'Order-Masked /blind Room', 'reviewreceipt-deepspace/src/actions/blind.ts',
             'Assigns complementary order1 != order2 display masks per registered reviewer',
             'Shows the candidates in opposite positions for the two reviewers'),
            ('6', 'Locked Ballot & Canonical Receipt', 'src/actions/blind.ts (submitBlindVote · syncBlindReceipt)',
             'Records an A/B/tie choice and rationale before the reveal',
             'Exports the ballots and their original-to-displayed candidate mapping'),
        ),
        'contract_snippet': (
            'Position-masked /blind room permutation and locked ballot reveal contract',
            'TypeScript · reviewreceipt-deepspace/src/actions/blind.ts',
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
                '01 · Keep a concrete disagreement visible',
                'The judge can keep a minority opinion with the conclusion. For a concern such as a duplicate export, '
                'the recorded critique gives a reviewer a specific behavior to test.',
                'The DebateEngine lesson traces a reproducible example through the v0.2.0 scoring and export functions.',
            ),
            (
                '02 · Schema-First Critique Directly Inside Pull-Request CI',
                'Free-form markdown review comments cannot gate merges deterministically. '
                'Exporting structured findings as standard SARIF lets engineering teams surface high-severity risks inside native GitHub Code Scanning.',
                'Demonstrated in the live DebateEngine interactive walkthrough and GitHub Action.',
            ),
            (
                '03 · Counterbalancing candidate order in human review',
                'Candidate labels and position can influence a reviewer’s choice. '
                'ReviewReceipt masks identity during review, uses opposite order for the two reviewers, and exports the completed ballots.',
                'Deployed publicly at scopecheck-zye.app.space with React + Hono.',
            ),
        ),
        'extra_sections': (
            {
                'id': 'reviewreceipt-blind',
                'eyebrow': 'BLIND HUMAN EVALUATION',
                'title': 'ReviewReceipt (DeepSpace) · /blind Workspace',
                'items': (
                    (
                        'Try ReviewReceipt Web App',
                        'https://scopecheck-zye.app.space/',
                        'Side-by-side candidate comparison with complementary order and an export of recorded ballots.',
                    ),
                    (
                        'ReviewReceipt Source Code',
                        'https://github.com/1235357/reviewreceipt-deepspace',
                        'TypeScript, React, and Hono implementation of blinded evaluation and ballot receipts.',
                    ),
                ),
            },
        ),
        'boundary': (
            'Evaluation boundary: Automated multi-agent critique highlights candidate failure modes and missing evidence, '
            'but does not replace domain-expert sign-off or held-out ground-truth benchmarks.'
        ),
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
            '<thead><tr><th>Node</th><th>Subsystem Component</th><th>Module / Boundary</th><th>I/O Contract</th><th>Failure Mode Prevented</th></tr></thead>'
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
        '<div class="section-heading"><p class="eyebrow">SYSTEM FUNCTIONAL DECOMPOSITION</p>'
        '<h2 id="subsystems-title">Subsystem modules, boundaries &amp; wire contracts</h2></div>'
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
        'projects/agent-continue.html': 'agent-continue.html',
    }
    hub_href = standalone_hubs.get(case_href, case_href)
    reading_path = next((project for project in PROJECT_PATHS if project['hub_href'] == hub_href), None)
    reading_href = '../blog.html' if (output_dir / 'blog.html').is_file() else ''
    reading_label = 'Browse the engineering articles'
    if reading_path:
        for _, _, chapter_href, _ in reading_path['chapters']:
            if (output_dir / chapter_href).is_file():
                reading_href = '../' + chapter_href
                reading_label = f'Read the {reading_path["short"]} articles'
                break

    # Keep action links strictly valid in partial synthetic builds (e.g., FreshBuildTest without browser-rag or blog)
    # The first click from a resume should explain this case, even for private work.
    primary_target = {
        'wku-ecommerce-agent': ('See the inventory audit', '#decisions-title'),
        'wku-overseas-lead-qualification': ('See the provider comparison', '#decisions-title'),
        'artisk-agent-product': ('See how the views share a case', '#decisions-title'),
        'qwen-tool-call-controller': ('Compare the two task sets', '#project-summary'),
        'heterogeneous-systems': ('Trace the timeout', '../blog-strata-04-request-admission.html'),
        'weflow-harness': ('Compare the two roles', '../blog-weflow-02-rbac-ledger.html'),
        'agent-continue': ('Trace a failed upgrade', '../blog-ac-04-rollback-evidence.html'),
    }.get(brief['slug'])
    if primary_target and primary_target[1].startswith('../') and not (output_dir / primary_target[1][3:]).is_file():
        primary_target = ('See the design decisions', '#decisions-title')
    actions = list(brief['actions'])
    if primary_target:
        actions = [(*primary_target, True)] + [
            (label, href, False) for label, href, _ in actions if href != primary_target[1]
        ]
    primary_html = ''
    actions_html = []
    has_reading_entry = False
    for act_label, href, is_primary in actions:
        if not has_rag_guide and ('browser-rag/' in href or href in ('../journal.html', '../blog.html')):
            continue
        action_page = href.split('#', 1)[0].split('?', 1)[0]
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
        entry = ' data-case-reading-entry' if href == reading_href else ''
        has_reading_entry = has_reading_entry or bool(entry)
        suffix = ' <span>→</span>' if is_primary else ' →'
        link = f'<a{cls}{entry} href="{escape(href, quote=True)}">{escape(act_label)}{suffix}</a>'
        if is_primary:
            primary_html = link
        else:
            actions_html.append(link)
    if not primary_html:
        primary_html = '<a class="primary-link" href="#decisions-title">See the design decisions <span>→</span></a>'
    if reading_href and not has_reading_entry:
        actions_html.append(f'<a data-case-reading-entry href="{escape(reading_href, quote=True)}">{escape(reading_label)} →</a>')
    resources = (
        '<details class="case-resources"><summary>More links</summary>'
        f'<div class="project-links">{"".join(actions_html)}</div></details>'
        if actions_html else ''
    )

    stats_html = ''.join(
        f'<div class="gz-stat-cell" style="--stat-bar:{"#047857" if bar == "#1f5b42" else bar}">'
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
        + ('<a href="../03-ranking-is-not-confidence.html#ranking-vs-threshold-figure">Compare the ranked passages →</a>'
           if brief['slug'] == 'financial-rag' and head.startswith('02') and has_rag_guide else '')
        + '</article>'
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
    sections.append(('project-scope', 'Scope and evidence'))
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
<meta name="color-scheme" content="light"><meta name="theme-color" content="#fafaf8">
<title>{escape(brief["title"])} — Project Brief — Zhentong Ye</title>
<meta name="description" content="{escape(brief["subtitle"], quote=True)}">{social_metadata}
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
<h1 id="brief-title">{escape(brief["title"])}</h1>
<p class="hero-intro">{escape(brief["subtitle"])}</p>
<p class="availability"><strong>{escape(brief["role"])}</strong> · {escape(brief["period"])}</p>
<div class="hero-actions">{primary_html}{resources}</div>
</div>
</section>
<div class="case-reading-content">
<nav class="case-reading-nav" aria-label="On this case study">{section_links}</nav>
<section class="gz-stats" id="project-summary" aria-label="Key verified evidence">{stats_html}</section>
{primary_fig}
{secondary_fig}
{subsystems_html}
<section class="portfolio-section" aria-labelledby="decisions-title">
<div class="section-heading"><p class="eyebrow">ENGINEERING DECISIONS &amp; EVIDENCE</p>
<h2 id="decisions-title">{escape(brief.get('decisions_heading', 'Key design choices and failure modes prevented'))}</h2></div>
<div class="education-grid showcase-grid-3">{decisions_html}</div>
</section>
{extra_html}
{archived_fig}{archived_subsystems}<section class="portfolio-section" id="project-scope" aria-label="Scope and attribution">
<p class="course-bridge showcase-boundary">{escape(brief["boundary"])}</p>
</section>
<section class="portfolio-section project-brief-nav" aria-label="Explore other project briefs">
<div class="section-heading"><h2>Explore other projects</h2></div>
<p><a href="../index.html#projects">Project overview</a> · <a href="../atlas.html">Project map</a></p>
<details><summary>All project briefs</summary><div class="project-links">{sibling_links}</div></details>
</section>
</div>
</main>
<footer class="portfolio-footer">© 2026 Zhentong Ye · <a href="https://github.com/1235357/1235357.github.io">Website source</a> · <a href="https://www.linkedin.com/in/tony-zhentong-ye/">LinkedIn</a>{license_link}<span>Learning in public. Building with evidence.</span></footer>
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
