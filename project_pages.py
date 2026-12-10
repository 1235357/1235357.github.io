"""Dedicated canonical project brief pages (/projects/<slug>.html) for one-click resume deep links."""
from html import escape
from pathlib import Path

from resume_case_studies import RESUME_CASE_STUDIES


BRAND_MARK_HTML = (
    '<span class="gz-brand-mark" aria-hidden="true">'
    '<span style="background:#002fa7"></span>'
    '<span style="background:#ff6b35"></span>'
    '<span style="background:#c5e803"></span>'
    '<span style="background:#ffd500"></span>'
    '</span>'
)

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
        'accent_bar': '#1f5b42',
        'eyebrow': 'RETRIEVAL · BROWSER LAB · 8-CHAPTER FIELD GUIDE',
        'title': 'NVIDIA Financial RAG',
        'subtitle': (
            'Dual-lifecycle retrieval and evidence-inspection system: run PDF.js parsing, pure-JS Lexical BM25, '
            'and optional WebGPU MiniLM/Qwen execution locally on the reader device, paired with a separately packaged Python service contract.'
        ),
        'role': 'AI-assisted engineering project · Zhentong Ye',
        'period': 'September 2026 – Present',
        'metrics': (
            ('Browser-Native', 'Client-side PDF.js + Lexical BM25 + optional WebGPU', '#1f5b42'),
            ('8 Chapters', 'Decision-by-decision field guide with Kunling Draw.io figures', '#ff6b35'),
            ('3,176 Tests', 'Automated browser-rag & build/release boundary contracts', '#002fa7'),
            ('UTF-16 Spans', 'Exact character-offset provenance preserved through chunking', '#ffd500'),
        ),
        'actions': (
            ('Open Browser RAG Lab', '../browser-rag/inspector.html', True),
            ('Start Reading Guide', '../browser-rag/index.html', False),
            ('All 8 Chapters', '../journal.html', False),
            ('Python API Source', 'https://github.com/1235357/nvidia-financial-rag', False),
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
        'decisions': (
            (
                '01 · Separate Offline Preparation from Query Verification',
                'Mixing document ingestion with online query execution hides parsing defects behind model fluency. '
                'Splitting the two lifecycles ensures every chunk retains exact page numbers and UTF-16 character spans before an embedding model ever runs.',
                'Verified in Chapters 01 & 04 plus live PDF.js chunk inspection in browser-rag/inspector.html.',
            ),
            (
                '02 · Ranking Order Is Not Confidence',
                'Cosine similarity always returns a top-k list even when the requested fiscal year or line item is absent. '
                'Combining Lexical BM25 inspection with calibrated abstention rules separates relevant passages from high-scoring near-misses.',
                'Demonstrated interactively via the Lexical BM25 term-breakdown panel and Chapter 03 threshold diagram.',
            ),
            (
                '03 · Explicit Failure Contracts & Pinned Same-Origin Assets',
                'Every public model and ONNX runtime file is verified by exact byte length and SHA-256 hash before release; '
                'semantic refusals remain distinct from dependency or transport failures.',
                'Enforced by scripts/release-manifest.py and 3,176 automated Node + Python build contracts.',
            ),
        ),
        'extra_sections': (
            {
                'id': 'chapter-reading-map',
                'eyebrow': 'READING PATH',
                'title': 'Direct links to the 8-chapter field guide',
                'items': (
                    ('01 · Two Lifecycles', '../01-two-lifecycles.html', 'What is prepared once vs. verified per question.'),
                    ('02 · Contracts Before Services', '../02-contracts-before-services.html', 'Request-scoped ownership and failure semantics.'),
                    ('03 · Ranking Is Not Confidence', '../03-ranking-is-not-confidence.html', 'Why top-k similarity still misses exact fiscal facts.'),
                    ('04 · Preserve Evidence Before Embedding', '../04-preserve-evidence-before-embedding.html', 'Surviving PDF text, page bounds, and table columns.'),
                    ('05 · Generation Is Not Verification', '../05-generation-is-not-verification.html', 'What reaches the prompt and what a citation proves.'),
                    ('06 · Evaluation Labels Before Scores', '../06-evaluation-labels-before-scores.html', 'Human adjudication before aggregate metrics.'),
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
        'title': 'Agent Continue v5.6.0',
        'subtitle': (
            'Cross-browser Manifest V3 multi-turn scheduler for ChatGPT, Your Dot, Gemini, and Claude, paired with a reboot-resilient '
            '26-tool Windows and OpenSSH MCP control plane that keeps private Linux GPU workstations completely off the public internet.'
        ),
        'role': 'Creator & maintainer · Spartina Technology',
        'period': '2026 – Present',
        'metrics': (
            ('26 MCP Tools', '19 core PowerShell/file/PTY/SSH + 7 opt-in UIA desktop tools', '#002fa7'),
            ('3 Browsers', 'Unified Chrome, Edge & Firefox MV3 bundle with EN/ZH UI', '#1f5b42'),
            ('Loopback Only', '127.0.0.1:39140..39150 control plane + DPAPI & Operator PIN', '#ff6b35'),
            ('Auto-Heal', 'Windows Task Scheduler logon recovery + disconnect probing', '#ffd500'),
        ),
        'actions': (
            ('Read 5-Stage Engineering Blog', '../agent-continue-blog.html', True),
            ('Open 6-Layer Interactive Explorer', '../agent-continue.html', False),
            ('Download v5.6.0 Releases', 'https://github.com/Spartina-Technology/agent-continue/releases', False),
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
            'heading': 'Dual transport parity & reboot-resilient recovery lifecycle',
            'caption': (
                'Both OpenAI Tunnel stdio and Cloudflare Workers / Tailscale OAuth 2.1 relays pass through the exact same '
                'mcp-security.mjs Kill Switch, consent allowlist, and redacted audit.jsonl gate.'
            ),
        },
        'decisions': (
            (
                '01 · Shared Security Parity Across HTTP Relay and Stdio Transport',
                'Early bridge prototypes enforced consent checks only on the HTTPS relay while leaving stdio wrappers permissive. '
                'Extracting mcp-security.mjs guarantees identical Kill Switch, path/shell blocklists, and redacted audit logs on every transport.',
                'Shipped in v5.6.0 with automated stdio security parity checks and DPAPI secret storage.',
            ),
            (
                '02 · Single-Egress Boundary with OpenSSH Agent Forwarding',
                'Exposing Linux GPU servers directly to cloud webhooks widens attack surface and breaks behind university/corporate NAT. '
                'Keeping Windows as the sole egress broker with loopback-only control and named SSH hosts isolates private compute completely.',
                'Verified across interactive 6-layer explorer and Windows logon reboot recovery tests.',
            ),
            (
                '03 · Zero-Friction Onboarding with Automatic Port Fallback',
                'On fresh Windows workstations, port 39140 can conflict with local tools and users miss manual daemon setup. '
                'A single Win+R bootstrap installs the Task Scheduler supervisor with deterministic 39140..39150 fallback and extension health probing.',
                'Documented end to end in the 5-stage engineering blog and Chrome Web Store pure package.',
            ),
        ),
        'extra_sections': (),
        'boundary': (
            'Operational boundary: Desktop UIA and screenshot tools (7 optional tools) require an unlocked interactive Windows session; '
            'background PowerShell and OpenSSH tools continue headlessly. Extension storage never persists API keys or Operator PINs.'
        ),
    },
    {
        'slug': 'weflow-harness',
        'short_name': 'WeFlow-Harness',
        'theme': 'safety-orange',
        'accent_bar': '#ff6b35',
        'eyebrow': 'MULTI-AGENT HARNESS · FAIL-CLOSED SQL RBAC RAG · APACHE-2.0',
        'title': 'WeFlow-Harness v6.3.0',
        'subtitle': (
            'Decoupled 3-tier multi-agent runtime and verification harness separating desktop adapters, symmetric two-way scope ledgers, '
            '4-tier fail-closed SQL RBAC hybrid retrieval, and a 34-tool JSON-RPC 2.0 MCP server with AST merge gates.'
        ),
        'role': 'Contributor & open-source showcase/verification builder · Apache-2.0 (foundation by Yingda Yu & contributors)',
        'period': '2026 – Present',
        'metrics': (
            ('34 MCP Tools', 'JSON-RPC 2.0 server with RoleToolPruner least-privilege projection', '#ff6b35'),
            ('4-Tier RBAC', 'SQL-level role filtering applied strictly before BM25/Dense RRF', '#002fa7'),
            ('5-Stage Lab', 'Zero-dependency ES module browser lab with Python test parity', '#1f5b42'),
            ('6-Chapter Guide', 'Published showcase docs & collision-free Draw.io architecture SVGs', '#ffd500'),
        ),
        'actions': (
            ('Launch Live 5-Stage Browser Lab', 'https://1235357.github.io/weflow-harness/', True),
            ('Read 6-Chapter Field Guide', 'https://1235357.github.io/weflow-harness/guide/index.html', False),
            ('View GitHub Repository', 'https://github.com/1235357/weflow-harness', False),
            ('Systems Case Study', 'heterogeneous-systems.html', False),
        ),
        'figure': {
            'stem': 'weflow-harness-architecture',
            'heading': '3-tier decoupled runtime: Edge adapters, Scope Matrix & SQL-level RBAC RAG',
            'caption': (
                'Read the diagram first: Panel A isolates untrusted desktop events behind a symmetric two-way scope matrix and lossless context ledger; '
                'Panel B enforces SQL-level RBAC before BM25+Dense RRF (k=60) scoring and prunes MCP tools per role.'
            ),
            'requires_file': True,
        },
        'decisions': (
            (
                '01 · Enforce RBAC Inside SQL Before Retrieval Scoring',
                'Post-filtering vector search results leaks restricted document existence through rank shifts and empty top-k windows. '
                'Applying the 4-tier role visibility predicate directly inside SQL guarantees unauthorized rows never enter BM25 or dense RRF scoring.',
                'Verified via Python RBAC test suite and interactive Stage 2 RBAC RAG inspector.',
            ),
            (
                '02 · Symmetric Two-Way Scope Matrix & Zero-Import Edge Decoupling',
                'Desktop automation adapters are fragile across OS updates; coupling them to agent reasoning creates runaway messaging risks. '
                'Enforcing inbound AND outbound allowlists with zero core imports keeps messaging fail-closed by default.',
                'Tested across dual-OS GitHub Actions CI (ubuntu-latest + windows-latest) and browser lab Stage 1.',
            ),
            (
                '03 · RoleToolPruner & AST Cross-File Merge Gates',
                'Giving every worker full write access inflates tool-selection error rates and breaks concurrent edits. '
                'Pruning the 34-tool catalog by role and validating cross-file imports via AST before merge prevents silent regressions.',
                'Implemented and verified in Python harness tests and mirrored in browser lab Stage 4.',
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
        'accent_bar': '#ffd500',
        'eyebrow': 'FIRST-AUTHOR RESEARCH · MULTIMODAL RETRIEVAL & PLANNING',
        'title': 'OSEF: One-Step Evidence Fusion',
        'subtitle': (
            'Given descriptions of the starting and goal states and a set of candidate videos, OSEF jointly predicts '
            'an ordered action sequence, the supporting video, and the interval that supports the sequence.'
        ),
        'role': 'First author · Wenzhou-Kean University',
        'period': 'arXiv v3 · November 28, 2026',
        'metrics': (
            ('+2.40 to +6.79 pp', 'Gain in mean joint success across four matched development-data comparisons', '#1f5b42'),
            ('3 Datasets', 'NIV, CrossTask, and COIN in the matched comparisons', '#002fa7'),
            ('11 Video Sources', 'Benchmark construction', '#ff6b35'),
            ('14 Settings', 'Evaluation across 9 planner families', '#ffd500'),
        ),
        'actions': (
            ('Read arXiv v3', 'https://arxiv.org/abs/2607.29401v3', True),
            ('Interactive v1 Archify Diagram', '../figures/osef-inference.archify.html?theme=light', False),
            ('July 2026 Archive (v1)', 'https://arxiv.org/abs/2607.29401v1', False),
        ),
        'figure': {
            'stem': 'osef-evidence-fusion',
            'eyebrow': 'HISTORICAL ARCHIVE',
            'heading': 'OSEF portfolio diagram from the v1 era',
            'caption': (
                'The diagram retains the earlier portfolio’s terminology and reported results, including the COIN and CrossTask '
                'comparisons and attention-masking measurements. The current project summary above follows arXiv v3.'
            ),
            'requires_file': True,
            'archived': True,
        },
        'decisions_heading': 'Method, evaluation, and reference sensitivity',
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
            'Zhentong Ye is the first author of arXiv:2607.29401v3. The reported gains describe the paper’s matched development-data comparisons.'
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
            'The practicum team reviewed 54 public forum cases and verified nine findings in a separate audit of live Zebra TechDocs. '
            'The public portal presents both. My individual CS 496 hardware-precondition agent is described separately below.'
        ),
        'role': 'Team contributor (Northwestern The Forge Practicum) & prototype author (CS 496)',
        'period': 'Fall 2026 (Delivered December 2026)',
        'metrics': (
            ('54 Forum Cases', 'Retrospective reviews of public developer questions', '#002fa7'),
            ('9 Live Findings', 'Human-verified source-linked discrepancies on techdocs.zebra.com', '#1f5b42'),
            ('4-Tab Portal', 'Plain-English public Vercel portal + 4-page executive PDF report', '#ff6b35'),
            ('Typed Gate', 'CS 496 enforces OS/hardware preconditions before any LLM call', '#ffd500'),
        ),
        'actions': (
            ('Open Live Practicum Portal', 'https://zebra-techdocs-practicum.vercel.app/', True),
            ('Interactive Workflow Diagram', '../figures/forge-docs-workflow.html', False),
            ('Zebra Public Archive GitHub', 'https://github.com/1235357/zebra-public-site-archive', False),
            ('CS 496 Evidence Agent GitHub', 'https://github.com/1235357/cs496-evidence-agent', False),
        ),
        'figure': {
            'stem': 'forge-docs-workflow',
            'heading': 'Documentation verification pipeline: source capture to human-adjudicated findings',
            'caption': (
                'Read the diagram first: Documentation claims are anchored to versioned TechDocs URLs, screened through reproducible checks, '
                'and published only after explicit human verification — keeping cross-model leaderboard claims strictly separated.'
            ),
            'requires_file': True,
        },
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
        'accent_bar': '#1f5b42',
        'eyebrow': 'SYSTEMS ENGINEERING CASE STUDY · LOCAL MOE INFERENCE & MULTI-AGENT OPS',
        'title': 'Heterogeneous Local LLM Serving & Multi-Agent Control Plane',
        'subtitle': (
            'A 125B-A6B MoE model configured for a 262,144-token context on a single 24 GB GPU with 250 GiB of DDR5 host memory. '
            'The one-slot local runtime is configured as a standby tier in a three-tier routing design. The platform also uses script-based evidence gates and on-demand media generation.'
        ),
        'role': 'Technical Co-Lead & Infrastructure Contributor · Spartina Technology (co-developed with Founder & Architect Yingda Yu)',
        'period': 'May 2026 – Present',
        'metrics': (
            ('262,144 Tokens', 'Configured context limit of the local standby tier', '#1f5b42'),
            ('125B-A6B MoE', 'Hot expert VRAM slots + pinned DDR5 RAM experts + INT8 KV cache', '#002fa7'),
            ('On-Demand', 'Media worker starts for jobs and is designed to release allocations afterward', '#ff6b35'),
            ('0-Token Gates', '5-layer SOP accepts only exit-code 0 scripts & AST merge checks', '#ffd500'),
        ),
        'actions': (
            ('Explore WeFlow-Harness Brief', 'weflow-harness.html', True),
            ('Read the Qwen cutover note', '../qwen-serving-cutover.html', False),
            ('Explore Agent Continue Brief', 'agent-continue.html', False),
            ('Spartina Technology on GitHub', 'https://github.com/Spartina-Technology', False),
        ),
        'figure': {
            'stem': 'heterogeneous-inference-control-plane',
            'heading': 'Heterogeneous MoE memory tiering, 3-tier failover & 5-layer objective gates',
            'caption': (
                'Panel A maps the three-tier OpenAI-compatible failover design and the local MoE configuration. '
                'The context label records the configured limit, and the arrows show the routing decisions. '
                'Panel B shows the five-layer agent SOP, script gates, and on-demand media worker.'
            ),
            'requires_file': True,
        },
        'decisions': (
            (
                '01 · Heterogeneous MoE Offloading on a Single 24 GB GPU',
                'The local runtime caches frequently used experts on the GPU, pins the complementary expert weights in DDR5 RAM, and uses an INT8 KV cache. '
                'The 262,144-token window is the configured limit for this build.',
                'Short probes measured decode throughput and verified the compatibility alias after the cutover. Full-window performance and failover interruption require separate tests.',
            ),
            (
                '02 · 0-Token Objective Script Gates Instead of Self-Reported Model Success',
                'LLM workers routinely declare tasks finished while builds fail, tests break, or secrets leak. '
                'The 5-layer SOP gates every worktree branch on deterministic exit-code 0 compile, unit-test, AST signature, and secret scans before an independent reviewer inspects the diff.',
                'Scripted checks reject missing evidence in the tested cases and feed observed failures into operating rules.',
            ),
            (
                '03 · Zero-Idle-VRAM Burst Media Worker Co-Existing with LLM Serving',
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
            'Two open-source evaluation tools addressing AI review bias: DebateEngine enforces Pydantic v2 typed cross-critique with mandatory '
            'Devil’s Advocate rotation and SARIF CI export; ReviewReceipt masks candidate identity and order for reproducible blind human ballots.'
        ),
        'role': 'Author & builder · Open-source Python package, GitHub Action & React/Hono web app',
        'period': '2026',
        'metrics': (
            ('PyPI v0.2.0', 'Installable Python package + drop-in GitHub Action with SARIF', '#1f5b42'),
            ('Pydantic v2', 'Strict typed claim/risk schemas reject unstructured prose drift', '#002fa7'),
            ('Minority Kept', 'Dissenting critiques survive synthesis alongside consensus verdicts', '#ff6b35'),
            ('Blind /blind', 'Per-reviewer randomized order masking eliminates position bias', '#ffd500'),
        ),
        'actions': (
            ('Open DebateEngine Live Demo', 'https://1235357.github.io/debate-engine/', True),
            ('DebateEngine on GitHub', 'https://github.com/1235357/debate-engine', False),
            ('Open ReviewReceipt Web App', 'https://scopecheck-zye.app.space/', False),
            ('ReviewReceipt on GitHub', 'https://github.com/1235357/reviewreceipt-deepspace', False),
        ),
        'figure': {
            'stem': 'debate-engine-architecture',
            'heading': 'Adversarial structured critique paired with order-masked blind evaluation',
            'caption': (
                'Read the diagram first: Panel A runs typed Pydantic v2 cross-critique with a rotated Devil’s Advocate and exports GitHub SARIF; '
                'Panel B strips model provenance and randomizes candidate order per human reviewer to produce verifiable ballot receipts.'
            ),
            'requires_file': True,
        },
        'decisions': (
            (
                '01 · Mandatory Devil’s Advocate Rotation & Minority Preservation',
                'Naive multi-agent voting collapses rapidly into sycophantic consensus that erases valid edge-case warnings. '
                'Assigning an explicit adversarial role each round and serializing minority dissent preserves concrete risk signals for human decision-makers.',
                'Shipped in DebateEngine v0.2.0 with typed Pydantic v2 contracts and SARIF output.',
            ),
            (
                '02 · Schema-First Critique Directly Inside Pull-Request CI',
                'Free-form markdown review comments cannot gate merges deterministically. '
                'Exporting structured findings as standard SARIF lets engineering teams surface high-severity risks inside native GitHub Code Scanning.',
                'Demonstrated in the live DebateEngine interactive walkthrough and GitHub Action.',
            ),
            (
                '03 · Neutralizing Position & Brand Bias in Human Adjudication',
                'When evaluators know which model produced Candidate A vs. Candidate B, preference scores track brand expectations rather than evidence quality. '
                'ReviewReceipt strips provenance labels, randomizes presentation order per rater, and exports tamper-evident ballot receipts.',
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
                        'Order-masked side-by-side candidate comparator exporting verifiable human adjudication ballots.',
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


def _render_figure_block(figure_info, *, output_dir):
    stem = figure_info['stem']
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
        '<section class="portfolio-section project-figure-section">'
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


def render_project_brief(brief, *, output_dir, public_release=False, stylesheet_href='../style.css',
                         demo_script_href='../portfolio-demo.mjs', has_rag_guide=False,
                         has_agent_continue_blog=False, all_briefs=PROJECT_BRIEFS):
    label = 'PERSONAL PORTFOLIO' if public_release else 'LOCAL REVIEW'
    license_link = ' · <a href="../SITE-LICENSE.txt">Site license</a>' if public_release else ''
    rag_guide_nav = '<a href="../browser-rag/index.html">RAG guide</a>' if has_rag_guide else ''

    # Keep action links strictly valid in partial synthetic builds (e.g., FreshBuildTest without browser-rag or blog)
    actions_html = []
    for act_label, href, is_primary in brief['actions']:
        if not has_rag_guide and ('browser-rag/' in href or href in ('../journal.html',)):
            continue
        if not has_agent_continue_blog and href == '../agent-continue-blog.html':
            continue
        if href.startswith('../figures/') and not (output_dir / href.removeprefix('../').split('?', 1)[0]).is_file():
            continue
        cls = ' class="primary-link"' if is_primary else ''
        suffix = ' <span>→</span>' if is_primary else ' →'
        actions_html.append(f'<a{cls} href="{escape(href, quote=True)}">{escape(act_label)}{suffix}</a>')

    stats_html = ''.join(
        f'<div class="gz-stat-cell" style="--stat-bar:{bar}">'
        f'<p class="gz-stat-value">{escape(val)}</p>'
        f'<p class="gz-stat-label">{escape(desc)}</p></div>'
        for val, desc, bar in brief['metrics']
    )

    figure = brief.get('figure')
    primary_fig = _render_figure_block(figure, output_dir=output_dir) if figure else ''
    archived_fig = ''
    if figure and figure.get('archived'):
        archived_fig, primary_fig = f'{primary_fig}\n', ''
    secondary_fig = (
        _render_figure_block(brief['secondary_figure'], output_dir=output_dir)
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
            extra_html += (
                f'<section id="{escape(sec["id"], quote=True)}" class="portfolio-section">'
                f'<div class="section-heading"><p class="eyebrow">{escape(sec["eyebrow"])}</p>'
                f'<h2>{escape(sec["title"])}</h2></div>'
                f'<ul class="archive-index">{"".join(items)}</ul></section>'
            )

    sibling_links = ''.join(
        f'<a href="{escape(other["slug"])}.html">{escape(other["short_name"])} →</a>'
        for other in all_briefs if other['slug'] != brief['slug']
    )

    return f'''<!doctype html>
<html lang="en" data-theme="light"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="color-scheme" content="light"><meta name="theme-color" content="#f5f1e8">
<title>{escape(brief["title"])} — Project Brief — Zhentong Ye</title>
<meta name="description" content="{escape(brief["subtitle"], quote=True)}">
<link rel="stylesheet" href="{escape(stylesheet_href, quote=True)}"></head>
<body class="portfolio-page project-brief-page">
<a class="skip-link" href="#main-content">Skip to content</a>
<header class="site-header portfolio-header">
<a class="wordmark" href="../index.html">{BRAND_MARK_HTML}<span class="wordmark-text">ZHENTONG YE <span>/ {label}</span></span></a>
<nav aria-label="Main navigation">
<a href="../index.html#projects" aria-current="page">Work</a>
<a href="../agent-continue.html">Agent Continue</a>
<a href="../journal.html">Journal</a>
{rag_guide_nav}
<a href="../index.html#demo">RAG lab</a>
</nav></header>
<main class="portfolio-main" id="main-content">
<section class="personal-hero showcase-hero project-brief-hero" aria-labelledby="brief-title">
<div class="project-brief-hero-copy">
<p class="brief-breadcrumb"><a href="../index.html#projects">Portfolio</a> / <span>Projects</span> / <span>{escape(brief["short_name"])}</span></p>
<p class="eyebrow">{escape(brief["eyebrow"])}</p>
<h1 id="brief-title">{escape(brief["title"])}</h1>
<p class="hero-intro">{escape(brief["subtitle"])}</p>
<p class="availability"><strong>{escape(brief["role"])}</strong> · {escape(brief["period"])}</p>
<div class="hero-actions">{"".join(actions_html)}</div>
</div>
</section>
<section class="gz-stats" aria-label="Key verified evidence">{stats_html}</section>
{primary_fig}
{secondary_fig}
<section class="portfolio-section" aria-labelledby="decisions-title">
<div class="section-heading"><p class="eyebrow">ENGINEERING DECISIONS &amp; EVIDENCE</p>
<h2 id="decisions-title">{escape(brief.get('decisions_heading', 'Key design choices and failure modes prevented'))}</h2></div>
<div class="education-grid showcase-grid-3">{decisions_html}</div>
</section>
{extra_html}
{archived_fig}<section class="portfolio-section" aria-label="Scope and attribution">
<p class="course-bridge showcase-boundary">{escape(brief["boundary"])}</p>
</section>
<section class="portfolio-section project-brief-nav" aria-label="Explore other project briefs">
<div class="section-heading"><p class="eyebrow">CONTINUE EXPLORING</p>
<h2>Other architecture briefs</h2></div>
<div class="project-links"><a href="../index.html#projects">← Back to full portfolio</a>{sibling_links}</div>
</section>
</main>
<footer class="portfolio-footer">© 2026 Zhentong Ye · <a href="https://github.com/1235357/1235357.github.io">Website source</a> · <a href="https://www.linkedin.com/in/tony-zhentong-ye/">LinkedIn</a>{license_link}<span>Learning in public. Building with evidence.</span></footer>
<script type="module" src="{escape(demo_script_href, quote=True)}"></script></body></html>'''


def write_project_pages(output_dir: Path, *, public_release=False, stylesheet_href='style.css',
                        demo_script_href='portfolio-demo.mjs', has_rag_guide=False,
                        has_agent_continue_blog=False) -> list[Path]:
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
        )
        target.write_text(html, encoding='utf-8')
        written.append(target)
    return written
