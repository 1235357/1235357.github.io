"""Build showcase/universe-graph.js from curated portfolio facts and sky-index.js."""
from __future__ import annotations

import base64
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SHOWCASE = ROOT / 'showcase'
SKY_INDEX_PATH = SHOWCASE / 'sky-index.js'
UNIVERSE_GRAPH_PATH = SHOWCASE / 'universe-graph.js'

BOOK_BASE = 'https://1235357.github.io/agent-delivery-handbook/notes/'

# Encoded privacy and punctuation guard list so no forbidden token appears in source.
_ENCODED_GUARDS = (
    '4oCU',
    'MTkyLjE2OC4=',
    'MTAuMzMu',
    'RWFzeUNvbm5lY3Q=',
    'YzNkZ3g=',
)
FORBIDDEN_SUBSTRINGS = tuple(
    base64.b64decode(tok).decode('utf8') for tok in _ENCODED_GUARDS
)

SUN = {
    'id': 'sun',
    'key': 'sun',
    'slug': 'sun',
    'kind': 'sun',
    'title': 'Zhentong (Tony) Ye',
    'subject': 'Trinary Core Barycenter · Applied AI & Frontend',
    'summary': (
        'Northwestern MSCS student at the barycenter of three mutually orbiting engineering pillars: '
        'Cross-OS AI Agents & Local Serving (Star α), Frontend, 3D WebGL & Inspectable UI (Star β), '
        'and Cited Evidence, RAG & Research (Star γ).'
    ),
    'href': '#background',
    'color': '#7d5612',
    'pigment': '#f5e7c6',
    'cues': {
        'c': 'Northwestern MSCS (Expected June 2028) and Wenzhou-Kean BA Math (2026, Magna Cum Laude) anchoring three mutually orbiting engineering pillars.',
        'e': 'AI systems break at boundaries: agent permissions leak after ranking, flat mockups hide 3D geometry, and ungrounded answers cite the wrong cell or clip.',
        'd': 'Couples Star α (Agents & Runtime), Star β (Frontend, 3D & WebGL), and Star γ (Evidence, RAG & Research) around one inspectable barycenter.',
        'v': '3 core stars, 16 case studies, 51 linked engineering notes, 3 browser labs, 4 curated career storylines, and first-author arXiv research.',
    },
}

TRINARY_STARS = [
    {
        'id': 'star-agents',
        'key': 'star-agents',
        'slug': 'star-agents',
        'kind': 'star',
        'symbol': 'α',
        'shortLabel': 'α · Agents',
        'title': 'Star α · AI Agents & Runtime',
        'subject': 'Cross-OS execution, permissions & local serving',
        'cluster': 'agents',
        'secondaryClusters': [],
        'color': '#002fa7',
        'pigment': '#dce6fa',
        'labelInk': '#00227a',
        'href': '#agent-continue',
        'orbitRole': 'inner-a',
        'mass': 0.36,
        'notes': [11, 13, 21, 23, 28, 32],
        'summary': (
            'Engineering pillar for cross-OS agent execution, pre-ranking SQL permissions, '
            'heterogeneous 125B MoE local serving, and deterministic tool-call controllers.'
        ),
        'cues': {
            'c': 'Autonomous workflows fail silently when bridges hide failing hops, permissions run after ranking, or local models emit broken tool calls.',
            'e': 'Across Agent Continue v6.0.0, WeFlow-Harness, 125B MoE Serving, and Qwen Controller, fail-closed boundaries isolate bridge keys, role scopes, VRAM/DDR5 tiers, and JSON schemas.',
            'd': 'Pair L1-L6 bridge probes, SQL RBAC pre-filtering, zero-token worktree failover gates, and Python schema refusal controllers.',
            'v': 'Shipped through Agent Continue v6.0.0 releases, WeFlow-Harness Windows/Linux CI and 5-stage lab, 125B MoE Serving (24 GB GPU + 250 GiB DDR5), and Qwen Controller (0/7 to 7/7).',
        },
    },
    {
        'id': 'star-frontend',
        'key': 'star-frontend',
        'slug': 'star-frontend',
        'kind': 'star',
        'symbol': 'β',
        'shortLabel': 'β · 3D & UI',
        'title': 'Star β · Frontend, 3D & WebGL',
        'subject': 'React, TypeScript, Three.js PBR & inspectable interfaces',
        'cluster': 'frontend',
        'secondaryClusters': [],
        'color': '#155e4a',
        'pigment': '#d7ebe4',
        'labelInk': '#0f4738',
        'href': '#spartina-studio',
        'orbitRole': 'inner-b',
        'mass': 0.34,
        'notes': [2, 4, 5, 7, 18],
        'summary': (
            'Engineering pillar turning complex models and workflows into inspectable React, '
            'TypeScript, and Three.js WebGL interfaces with explicit async state ownership.'
        ),
        'cues': {
            'c': 'Flat mockups conceal raised 3D rims, siloed tools drop specialist context, and late async search results paint stale highlights onto the wrong document.',
            'e': 'Without separate viewer-vs-mold checks, shared typed handoff state, and per-document query IDs, visual regressions erode trust in AI outputs.',
            'd': 'Combine Three.js physically based lighting and parametric camera rims, typed React/TS specialist views, and stale-proof async PDF highlights.',
            'v': 'Delivered in Spartina Studio PRs #97-#99 (studio.spartina.tech/customize), Artisk Inc. views (4 specialist views, 41 checks), and the CS 381 PDF Inspector.',
        },
    },
    {
        'id': 'star-evidence',
        'key': 'star-evidence',
        'slug': 'star-evidence',
        'kind': 'star',
        'symbol': 'γ',
        'shortLabel': 'γ · Evidence',
        'title': 'Star γ · Evidence, RAG & Research',
        'subject': 'Table-bound citations, video pooling & device gates',
        'cluster': 'rag',
        'secondaryClusters': ['research'],
        'color': '#8c5a18',
        'pigment': '#f6ead0',
        'labelInk': '#66400d',
        'href': '#nvidia-rag',
        'orbitRole': 'outer-c',
        'mass': 0.30,
        'notes': [1, 6, 9, 35, 37, 41, 43, 45],
        'summary': (
            'Engineering pillar anchoring answers to auditable evidence: atomic fiscal table spans, '
            'training-free video clip pooling, version-bound vendor manuals, and leak-free evaluation.'
        ),
        'cues': {
            'c': 'Fluent outputs mislead when RAG drops a fiscal table row, a video benchmark hides split leakage, or support cites the wrong scanner build.',
            'e': 'Missing one row shifts a share from 75.84% to 83.69%, unsnapped timestamps invert video planner rankings, and DataWedge 11.2 lacks 15.0 OCR settings.',
            'd': 'Bind UTF-16 table spans, pool compatible probability mass across overlapping video clips, verify live vendor docs verbatim, and run 3-valued precondition gates.',
            'v': 'Proven across the 64-doc 48-query RAG eval, first-author arXiv:2607.29401v3 (+2.40 to +6.79 pp across four dev cohorts), and the 57-case Zebra archive.',
        },
    },
]

CLUSTERS = {
    'all': {'label': 'All orbits', 'color': '#002fa7', 'yaw': -0.24, 'pitch': 0.62},
    'agents': {'label': 'Agents & Runtime', 'color': '#002fa7', 'yaw': -0.58, 'pitch': 0.56},
    'frontend': {'label': 'Frontend & 3D', 'color': '#155e4a', 'yaw': 0.34, 'pitch': 0.52},
    'rag': {'label': 'RAG & Triage', 'color': '#334268', 'yaw': 0.85, 'pitch': 0.64},
    'research': {'label': 'Video & Research', 'color': '#7d5612', 'yaw': -1.02, 'pitch': 0.60},
}

PLANETS = [
    {
        'key': 'agent-continue',
        'id': 'agent-continue',
        'slug': 'agent-continue',
        'kind': 'planet',
        'title': 'Agent Continue',
        'subject': 'Cross-OS agent runtime',
        'cluster': 'agents',
        'secondaryClusters': ['frontend'],
        'color': '#002fa7',
        'pigment': '#dce6fa',
        'labelInk': '#00227a',
        'chapter': 'blog-ac-03-l1-l6-recovery',
        'notes': [21, 22, 23, 24, 25, 26, 27],
        'orbitR': 0.45,
        'inclination': 0.13,
        'ascNode': 0.20,
        'phase': 0.35,
        'radius': 0.056,
        'tilt': 0.26,
        'href': 'projects/agent-continue.html',
        'sketch': 'agent-continue.svg',
        'repoUrl': 'https://github.com/Spartina-Technology/agent-continue/releases',
        'question': 'Why did the browser say connected while Linux never ran the command?',
        'summary': (
            'Manifest V3 browser extension, Windows bridge over OpenSSH, and a six-layer '
            'self-test (L1 to L6) that separates local bridge health, key pairing, pause locks, and remote execution.'
        ),
        'cues': {
            'c': 'Multi-step browser agents lose trust when a green badge hides where a command stopped.',
            'e': 'Windows returns HTTP 200 on health, then HTTP 403 on pairing or 423 on pause lock before Linux ever runs.',
            'd': 'Six fail-closed probes pinpoint the exact failing hop instead of asking users to reinstall blindly.',
            'v': '26 MCP tools (18 core + 8 toggleable desktop UIA tools) shipped through v6.0.0 releases.',
        },
    },
    {
        'key': 'weflow-harness',
        'id': 'weflow-harness',
        'slug': 'weflow-harness',
        'kind': 'planet',
        'title': 'WeFlow-Harness',
        'subject': 'Agent permissions & RBAC',
        'cluster': 'agents',
        'secondaryClusters': ['rag'],
        'color': '#9e3b28',
        'pigment': '#f3ded9',
        'labelInk': '#7a2919',
        'chapter': 'blog-weflow-09-project-hint-and-scope',
        'notes': [11, 12, 13, 14, 15, 16, 17, 18, 19, 20],
        'orbitR': 0.59,
        'inclination': -0.15,
        'ascNode': 1.25,
        'phase': 2.75,
        'radius': 0.058,
        'tilt': -0.34,
        'href': 'projects/weflow-harness.html',
        'sketch': 'weflow-harness.svg',
        'liveUrl': 'https://1235357.github.io/weflow-harness/',
        'repoUrl': 'https://github.com/1235357/weflow-harness',
        'question': 'When two roles search the same chat phrase, who is allowed to see each room?',
        'summary': (
            'Built on Apache-2.0 WeFlow by Yingda Yu and Spartina contributors, adding role-based SQL '
            'pre-filtering before hybrid ranking and a 34-tool role pruner. Verified across Windows/Linux '
            'tests and a five-stage browser lab.'
        ),
        'cues': {
            'c': 'Filtering private chats after ranking lets restricted snippets crowd out public answers or leak across teams.',
            'e': 'A ranking hint puts Packaging first while letting Training room dates slip into slot two.',
            'd': 'Role-scoped SQL predicates run before LIMIT and Reciprocal Rank Fusion (RRF), paired with symmetric inbound/outbound scope checks.',
            'v': 'Verified across Windows/Linux CI suites and the interactive 5-stage browser lab.',
        },
    },
    {
        'key': 'spartina-studio',
        'id': 'spartina-studio',
        'slug': 'spartina-studio',
        'kind': 'planet',
        'title': 'Spartina Studio',
        'subject': '3D WebGL & React UI',
        'cluster': 'frontend',
        'secondaryClusters': [],
        'color': '#155e4a',
        'pigment': '#d7ebe4',
        'labelInk': '#0f4738',
        'chapter': '07-operational-receipts',
        'notes': [7],
        'orbitR': 0.73,
        'inclination': 0.17,
        'ascNode': 2.35,
        'phase': 5.15,
        'radius': 0.060,
        'tilt': 0.22,
        'hasPrism': True,
        'href': 'projects/spartina-studio.html',
        'sketch': 'spartina-studio.svg',
        'liveUrl': 'https://studio.spartina.tech/customize',
        'question': 'How can shoppers inspect raised camera rims, edge curves, and surface glare before ordering?',
        'summary': (
            'Collaborating with Yingda Yu and the Spartina Technology team across PRs #97 to #99, '
            'I contributed physically based 3D lighting, soft contact shadows, and parametric camera-rim '
            'mold details. Separate viewer and mold checks guard rendering polish and cutout geometry.'
        ),
        'cues': {
            'c': 'Flat 2D back mockups hide raised camera-rim lips, curved edges, and real viewing-angle glare.',
            'e': 'Without separate checks, lighting or UI tweaks can mask subtle camera-cutout mold regressions.',
            'd': 'Combined Three.js physically based lighting, soft contact shadows, and parametric empty-case rims.',
            'v': 'Live at studio.spartina.tech/customize with separate viewer-vs-mold regression checks.',
        },
    },
    {
        'key': 'nvidia-rag',
        'id': 'nvidia-rag',
        'slug': 'financial-rag',
        'kind': 'planet',
        'title': 'Financial RAG',
        'subject': 'Citation & table search',
        'cluster': 'rag',
        'secondaryClusters': ['frontend'],
        'color': '#1d4996',
        'pigment': '#dde7f7',
        'labelInk': '#14356e',
        'chapter': '09-structured-data-rag',
        'notes': [1, 2, 3, 4, 5, 6, 8, 9, 10],
        'orbitR': 0.87,
        'inclination': -0.14,
        'ascNode': 3.45,
        'phase': 1.27,
        'radius': 0.063,
        'tilt': -0.32,
        'ringed': True,
        'href': 'projects/financial-rag.html',
        'sketch': 'financial-rag.svg',
        'liveUrl': 'browser-rag/inspector.html',
        'repoUrl': 'https://github.com/1235357/nvidia-financial-rag',
        'question': 'Two fiscal years sit on the same table row: which cell backs the answer?',
        'summary': (
            'Python retrieval API and WebGPU browser PDF lab preserving exact page numbers and UTF-16 '
            'character offsets so every answer jumps straight to its highlighted source row.'
        ),
        'cues': {
            'c': 'Financial tables share row labels across years and units, making unverified keyword hits risky.',
            'e': 'Missing one division row shifts a computed revenue share from 75.84% to a misleading 83.69%.',
            'd': 'Preserve atomic table structure, UTF-16 page spans, and optional generation behind a refusal gate.',
            'v': 'Backed by a 64-document, 48-query notebook evaluation and live local PDF inspector.',
        },
    },
    {
        'key': 'osef-video',
        'id': 'osef-video',
        'slug': 'osef-video-evidence',
        'kind': 'planet',
        'title': 'OSEF · arXiv v3',
        'subject': 'Video evidence research',
        'cluster': 'research',
        'secondaryClusters': [],
        'color': '#7d5612',
        'pigment': '#efe3ca',
        'labelInk': '#5e400b',
        'chapter': 'blog-osef-video-evidence',
        'notes': [43, 44, 45, 50, 51],
        'orbitR': 1.01,
        'inclination': 0.16,
        'ascNode': 4.55,
        'phase': 3.67,
        'radius': 0.060,
        'tilt': 0.25,
        'hasIntervals': True,
        'href': 'projects/osef-video-evidence.html',
        'sketch': 'osef-video-evidence.svg',
        'liveUrl': 'https://arxiv.org/abs/2607.29401v3',
        'question': 'Can a planner predict the steps and locate the exact video interval that proves them?',
        'summary': (
            'First-author preprint (arXiv:2607.29401v3) introducing per-interval conditioning and training-free '
            'Compatible-Mass pooling across overlapping clips. Raises joint plan-and-interval success by '
            '2.40 to 6.79 percentage points across four dev cohorts.'
        ),
        'cues': {
            'c': 'Whole-video summaries give conflicting clips in the same recording identical context.',
            'e': 'In the text-only (no-video) ablation, 71.87% of plans are right while only 8.01% match video and span; 16-bin rounded timestamps yield +2.40 percentage points, whereas unsnapped original timestamps reverse the gap to -3.10 percentage points.',
            'd': 'Condition per candidate interval and pool probability mass across overlapping clips sharing one ordered plan.',
            'v': 'Audited 11 Cross-Video Scene Procedure Planning sources (25,750 videos, withholding the leaky GUIDE split) across four dev cohorts.',
        },
    },
    {
        'key': 'forge-docs',
        'id': 'forge-docs',
        'slug': 'zebra-techdocs',
        'kind': 'planet',
        'title': 'Forge × Zebra',
        'subject': 'Forward-deployed triage',
        'cluster': 'rag',
        'secondaryClusters': ['agents'],
        'color': '#334268',
        'pigment': '#e1e5f0',
        'labelInk': '#232e4a',
        'chapter': 'blog-zebra-02-versioned-triage',
        'notes': [34, 35, 36],
        'orbitR': 1.14,
        'inclination': -0.12,
        'ascNode': 5.60,
        'phase': 6.07,
        'radius': 0.058,
        'tilt': -0.21,
        'href': 'projects/zebra-techdocs.html',
        'sketch': 'zebra-techdocs.svg',
        'liveUrl': 'https://1235357.github.io/zebra-public-site-archive/',
        'repoUrl': 'https://github.com/1235357/zebra-public-site-archive',
        'question': 'How do you stop a developer from following a manual written for the wrong scanner build?',
        'summary': (
            'With the Northwestern Forge practicum team (Dec 2026), reviewed 54 developer forum questions, '
            'verified nine separate findings against live Zebra TechDocs, and published the public handoff portal.'
        ),
        'cues': {
            'c': 'Enterprise developers burn hours when keyword search opens instructions for a different DataWedge release.',
            'e': 'Guide 11.2 only describes photo capture, while Guide 15.0 adds free_form_ocr for shipping-label text.',
            'd': 'Anchor every documentation finding to verbatim captured vendor pages and separate forum review from error rates.',
            'v': '54 forum questions triaged, 9 verified TechDocs findings linked in the public 57-case archive.',
        },
    },
]

SATELLITES = [
    # 9 active project & internship satellites
    {
        'id': 'artisk-agent-product',
        'key': 'artisk-agent-product',
        'slug': 'artisk-agent-product',
        'kind': 'satellite',
        'title': 'Artisk Inc.',
        'subject': 'React/TS specialist handoffs',
        'cluster': 'frontend',
        'secondaryClusters': ['agents'],
        'parent': 'spartina-studio',
        'moonOrbitR': 0.082,
        'moonPhase': 0.45,
        'moonInc': 0.16,
        'summary': (
            'Summer 2026 software engineering internship: built four React/TypeScript specialist views that '
            'carry structured customer case state across handoffs, backed by a 180-node, 571-edge concept graph '
            'and 41 architecture and citation tests written with the team.'
        ),
        'href': 'projects/artisk-agent-product.html',
        'sketch': 'artisk-agent-product.svg',
        'chapter': None,
        'notes': [5, 7],
        'roleTag': 'd',
        'color': '#155e4a',
        'pigment': '#dceee8',
        'question': 'How do four specialists share one case without making the customer repeat themselves?',
    },
    {
        'id': 'heterogeneous-systems',
        'key': 'heterogeneous-systems',
        'slug': 'heterogeneous-systems',
        'kind': 'satellite',
        'title': 'Heterogeneous 125B MoE',
        'subject': '24 GB GPU + 250 GiB DDR5 serving',
        'cluster': 'agents',
        'secondaryClusters': [],
        'parent': 'weflow-harness',
        'moonOrbitR': 0.084,
        'moonPhase': 0.35,
        'moonInc': 0.16,
        'summary': (
            'With Yingda Yu at Spartina Technology, mapped hot 125B sparse experts into 24 GB GPU video '
            'memory with cold weights in 250 GiB DDR5 and 8-bit KV caching. Clients route across three-tier '
            'failover behind zero-token worktree gates.'
        ),
        'href': 'projects/heterogeneous-systems.html',
        'sketch': 'heterogeneous-systems.svg',
        'chapter': 'blog-strata-01-moe-offload',
        'notes': [28, 29, 30, 31, 32, 33],
        'roleTag': 'd',
        'color': '#9e3b28',
        'pigment': '#f4e2de',
        'question': 'How do you keep a 125B sparse MoE model serving a 262K standby context on one 24 GB GPU?',
    },
    {
        'id': 'qwen-tool-call-controller',
        'key': 'qwen-tool-call-controller',
        'slug': 'qwen-tool-call-controller',
        'kind': 'satellite',
        'title': 'Qwen Tool Controller',
        'subject': 'Frozen 3B schema & refusal gate',
        'cluster': 'agents',
        'secondaryClusters': ['research'],
        'parent': 'weflow-harness',
        'moonOrbitR': 0.078,
        'moonPhase': 2.44,
        'moonInc': -0.16,
        'summary': (
            'Solo Northwestern CS 461 project wrapping frozen Qwen2.5-3B-Instruct in a Python schema and '
            'refusal controller, lifting the seven-task fixed suite from 0/7 to 7/7 and diagnosing planning '
            'errors on 7/10 extension tasks.'
        ),
        'href': 'projects/qwen-tool-call-controller.html',
        'sketch': 'qwen-tool-call-controller.svg',
        'chapter': 'blog-weflow-03-mcp-pruner-ast',
        'notes': [13, 32],
        'roleTag': 'v',
        'color': '#9e3b28',
        'pigment': '#f4e2de',
        'question': 'What happens when a small local model proposes malformed JSON or invents a missing tool?',
    },
    {
        'id': 'browser-rag-evidence-inspector',
        'key': 'browser-rag-evidence-inspector',
        'slug': 'browser-rag-evidence-inspector',
        'kind': 'satellite',
        'title': 'PDF Evidence Inspector',
        'subject': 'Async document ownership (CS 381)',
        'cluster': 'frontend',
        'secondaryClusters': ['rag'],
        'parent': 'nvidia-rag',
        'moonOrbitR': 0.088,
        'moonPhase': 0.25,
        'moonInc': 0.14,
        'summary': (
            'Individual Northwestern CS 381 project splitting status projection, record-pane lifetime, and '
            'query bindings into three modules with per-document and per-query IDs so late async results drop cleanly.'
        ),
        'href': 'projects/browser-rag-evidence-inspector.html',
        'sketch': 'browser-rag-evidence-inspector.svg',
        'chapter': '07-operational-receipts',
        'notes': [7, 2],
        'roleTag': 'e',
        'color': '#1d4996',
        'pigment': '#e0e9f8',
        'question': 'You switch PDFs while a search is running: how does the UI keep old highlights off the new page?',
    },
    {
        'id': 'cs496-support-evidence-gate',
        'key': 'cs496-support-evidence-gate',
        'slug': 'cs496-support-evidence-gate',
        'kind': 'satellite',
        'title': 'CS 496 Evidence Gate',
        'subject': 'Three-valued device pre-check',
        'cluster': 'rag',
        'secondaryClusters': ['agents'],
        'parent': 'forge-docs',
        'moonOrbitR': 0.080,
        'moonPhase': 0.80,
        'moonInc': 0.16,
        'summary': (
            'Independent Northwestern CS 496 Python prototype evaluating hardware, OS, and memory preconditions '
            'with three-valued logic before prompting, asking for missing specs or halting on mismatches with offline JSON receipts.'
        ),
        'href': 'projects/cs496-support-evidence-gate.html',
        'sketch': 'cs496-support-evidence-gate.svg',
        'chapter': 'blog-cs496-evidence-agent',
        'notes': [37, 38],
        'roleTag': 'd',
        'color': '#334268',
        'pigment': '#e3e7f1',
        'question': 'Should a support agent guess when the OS build is missing or ask before drafting a fix?',
    },
    {
        'id': 'debate-engine',
        'key': 'debate-engine',
        'slug': 'debate-engine',
        'kind': 'satellite',
        'title': 'DebateEngine & ReviewReceipt',
        'subject': 'Multi-agent critique & blind review',
        'cluster': 'research',
        'secondaryClusters': ['rag', 'agents'],
        'parent': 'forge-docs',
        'moonOrbitR': 0.086,
        'moonPhase': 3.94,
        'moonInc': -0.16,
        'summary': (
            'Co-authored DebateEngine (PyPI v0.2.0) with JerryshuaiwuDong for Pydantic-typed multi-agent '
            'critique preserving minority dissent and SARIF export, and independently built ReviewReceipt '
            'in React/TS/Hono for order-masked blind voting.'
        ),
        'href': 'projects/debate-engine.html',
        'sketch': 'debate-engine.svg',
        'chapter': 'blog-debate-engine',
        'notes': [39, 40, 41, 42],
        'roleTag': 'v',
        'color': '#334268',
        'pigment': '#e3e7f1',
        'question': 'If you hide the authors and flip display order, do reviewers still pick the same answer?',
    },
    {
        'id': 'newspulse-cs310',
        'key': 'newspulse-cs310',
        'slug': 'newspulse-cs310',
        'kind': 'satellite',
        'title': 'NewsPulse (CS 310)',
        'subject': 'Walk-forward backtest & CLI',
        'cluster': 'rag',
        'secondaryClusters': ['research'],
        'parent': 'nvidia-rag',
        'moonOrbitR': 0.084,
        'moonPhase': 1.82,
        'moonInc': -0.14,
        'summary': (
            'Northwestern CS 310 team project: wrote the Python walk-forward backtest fitting strictly on '
            'prior dates against an always-up baseline, built the stage-validated CLI, and published a standalone static fixture demo.'
        ),
        'href': 'projects/newspulse-cs310.html',
        'sketch': 'newspulse-cs310.svg',
        'chapter': 'blog-newspulse-cs310',
        'notes': [48, 49],
        'roleTag': 'e',
        'color': '#1d4996',
        'pigment': '#e0e9f8',
        'question': 'How do you backtest market news sentiment without letting after-close headlines peek into the future?',
    },
    {
        'id': 'llava-gi',
        'key': 'llava-gi',
        'slug': 'llava-gi',
        'kind': 'satellite',
        'title': 'LLaVA-GI Medical VQA',
        'subject': 'Endoscopy split audit & LoRA',
        'cluster': 'research',
        'secondaryClusters': [],
        'parent': 'osef-video',
        'moonOrbitR': 0.080,
        'moonPhase': 1.55,
        'moonInc': 0.16,
        'summary': (
            'Wenzhou-Kean research collaborator: prepared Kvasir-VQA pairs, audited train/validation splits '
            'for duplicate endoscopy frames, and ran PyTorch PEFT LoRA evaluations on LLaVA-13B alongside '
            'teammate Lareina2441, who hosts the public repo and weights.'
        ),
        'href': 'projects/llava-gi.html',
        'sketch': 'llava-gi.svg',
        'chapter': 'blog-llava-gi',
        'notes': [46, 47],
        'roleTag': 'e',
        'color': '#7d5612',
        'pigment': '#f1e6d0',
        'question': 'What happens to medical VQA scores when the same endoscopy frame appears in both train and validation?',
    },
    {
        'id': 'wku-overseas-lead-qualification',
        'key': 'wku-overseas-lead-qualification',
        'slug': 'wku-overseas-lead-qualification',
        'kind': 'satellite',
        'title': 'Overseas Lead Scorecard',
        'subject': 'Multi-provider buyer review UI',
        'cluster': 'frontend',
        'secondaryClusters': ['agents'],
        'parent': 'spartina-studio',
        'moonOrbitR': 0.084,
        'moonPhase': 3.59,
        'moonInc': -0.16,
        'summary': (
            'Designed a weighted proof-of-concept scorecard separating product fit, buyer identity, and '
            'contact quality across five data providers, with a review dashboard, CSV templates, and '
            'human sign-off before sending outreach.'
        ),
        'href': 'projects/wku-overseas-lead-qualification.html',
        'sketch': 'wku-overseas-lead-qualification.svg',
        'chapter': 'blog-weflow-08-qualify-one-record',
        'notes': [18],
        'roleTag': 'c',
        'color': '#155e4a',
        'pigment': '#dceee8',
        'question': 'How do you keep a strong buyer match from being buried by one outdated email address?',
    },

    # 3 Browser Lab docking stations
    {
        'id': 'lab-systems',
        'key': 'lab-systems',
        'slug': 'lab-systems',
        'kind': 'lab',
        'title': 'Systems Lab',
        'subject': 'Interactive RBAC search sandbox',
        'cluster': 'agents',
        'secondaryClusters': ['rag'],
        'parent': 'weflow-harness',
        'moonOrbitR': 0.082,
        'moonPhase': 4.54,
        'moonInc': 0.16,
        'summary': (
            'Browser-native lab for switching user roles and comparing keyword vs. hybrid retrieval to '
            'verify that private chat rooms drop before ranking runs.'
        ),
        'href': 'browser-rag/systems-lab.html',
        'chapter': 'blog-weflow-02-rbac-ledger',
        'notes': [11, 12, 19],
        'roleTag': 'v',
        'color': '#002fa7',
        'pigment': '#dfe7fb',
        'question': 'Switch roles in the browser: do private chats vanish before ranking starts?',
    },
    {
        'id': 'lab-notebook',
        'key': 'lab-notebook',
        'slug': 'lab-notebook',
        'kind': 'lab',
        'title': 'RAG Notebook',
        'subject': '64-doc, 48-query evaluation',
        'cluster': 'rag',
        'secondaryClusters': [],
        'parent': 'nvidia-rag',
        'moonOrbitR': 0.086,
        'moonPhase': 3.39,
        'moonInc': 0.14,
        'summary': (
            'Interactive browser notebook tracing a financial question from chunking and hybrid Reciprocal Rank Fusion (RRF) '
            'ranking across 64 documents to citation-verified answer drafts.'
        ),
        'href': 'browser-rag/notebook.html',
        'chapter': '06-evaluation-labels-before-scores',
        'notes': [1, 3, 6],
        'roleTag': 'v',
        'color': '#1d4996',
        'pigment': '#e0e9f8',
        'question': 'Trace one query across 64 filings from BM25+dense scores to cited spans.',
    },
    {
        'id': 'lab-inspector',
        'key': 'lab-inspector',
        'slug': 'lab-inspector',
        'kind': 'lab',
        'title': 'WebGPU PDF Lab',
        'subject': 'WebGPU PDF citation viewer',
        'cluster': 'frontend',
        'secondaryClusters': ['rag'],
        'parent': 'nvidia-rag',
        'moonOrbitR': 0.090,
        'moonPhase': 4.96,
        'moonInc': -0.14,
        'summary': (
            'Local-first WebGPU PDF viewer that indexes pages with UTF-16 character offsets and highlights '
            'the exact financial table cell behind any search result.'
        ),
        'href': 'browser-rag/inspector.html',
        'chapter': '04-preserve-evidence-before-embedding',
        'notes': [4, 5, 7],
        'roleTag': 'v',
        'color': '#155e4a',
        'pigment': '#dceee8',
        'question': 'Open a financial PDF locally and jump straight to the highlighted table cell.',
    },

    # 2 Education beacons (orbiting Sun in an outer celestial compass crown)
    {
        'id': 'edu-nu',
        'key': 'edu-nu',
        'slug': 'edu-nu',
        'kind': 'education',
        'title': 'Northwestern MSCS',
        'subject': 'Expected June 2028 · Evanston, IL',
        'cluster': 'research',
        'secondaryClusters': [],
        'parent': 'sun',
        'moonOrbitR': 1.21,
        'moonPhase': 0.95,
        'moonInc': 0.09,
        'summary': (
            'M.S. in Computer Science at Northwestern University (Expected June 2028), studying LLMs, '
            'Agent AI, scalable architectures, and software design while contributing to Forge × Zebra '
            'and CS 310 / 381 / 461 / 496 systems projects.'
        ),
        'href': '#background',
        'chapter': None,
        'notes': [34, 37, 48],
        'roleTag': 'c',
        'color': '#334268',
        'pigment': '#e3e7f1',
        'question': 'Graduate computer science training grounded in production agent and systems engineering.',
    },
    {
        'id': 'edu-wku',
        'key': 'edu-wku',
        'slug': 'edu-wku',
        'kind': 'education',
        'title': 'Wenzhou-Kean BA Math',
        'subject': '2026 · Magna Cum Laude · CS minor',
        'cluster': 'research',
        'secondaryClusters': [],
        'parent': 'sun',
        'moonOrbitR': 1.21,
        'moonPhase': 4.09,
        'moonInc': -0.09,
        'summary': (
            'B.A. in Mathematical Sciences (Data Analytics) with CS minor at Wenzhou-Kean University '
            '(2026, GPA 3.822/4.00, Magna Cum Laude), spanning applied ML, algorithms, LLaVA-GI research, '
            'and overseas lead qualification.'
        ),
        'href': '#background',
        'chapter': None,
        'notes': [46, 47],
        'roleTag': 'c',
        'color': '#002fa7',
        'pigment': '#dfe7fb',
        'question': 'Mathematical and statistical foundation behind calibrated evaluation and VQA audits.',
    },
]

ORBIT_ORDER = [
    'agent-continue',
    'weflow-harness',
    'spartina-studio',
    'artisk-agent-product',
    'financial-rag',
    'browser-rag-evidence-inspector',
    'osef-video-evidence',
    'llava-gi',
    'zebra-techdocs',
    'cs496-support-evidence-gate',
    'heterogeneous-systems',
    'qwen-tool-call-controller',
    'debate-engine',
    'newspulse-cs310',
    'wku-overseas-lead-qualification',
]

ARCHIVED = {
    'wku-ecommerce-agent': {
        'prev': 'wku-overseas-lead-qualification',
        'next': 'spartina-studio',
        'slug': 'wku-ecommerce-agent',
        'title': 'E-Commerce Agent Platform',
        'subject': 'Catalog contract & quantile backtest',
        'cluster': 'agents',
        'color': '#7d5612',
        'pigment': '#efe3ca',
        'href': 'projects/wku-ecommerce-agent.html',
        'sketch': 'wku-ecommerce-agent.svg',
        'question': 'How do stockout zero-sales days distort a retail reorder forecast?',
        'summary': (
            'Defined a shared catalog search interface across support, inventory, and copywriting, '
            'audited nine duplicate product codes, and designed a P50 / P80 / P90 walk-forward backtest.'
        ),
    },
}

# Rich bidirectional conceptual edges connecting trinary stars, planets, satellites, and note chapter indices (1..51).
EDGES = [
    # 7 core trinary-star anchor edges
    {
        'from': 'star-agents',
        'to': 'agent-continue',
        'label': 'Cross-OS bridge & L1-L6 runtime',
        'notes': [21, 22, 23],
    },
    {
        'from': 'star-agents',
        'to': 'weflow-harness',
        'label': 'Pre-ranking SQL RBAC & tool pruner',
        'notes': [11, 12, 13],
    },
    {
        'from': 'star-frontend',
        'to': 'spartina-studio',
        'label': 'Three.js PBR lighting & parametric molds',
        'notes': [7],
    },
    {
        'from': 'star-frontend',
        'to': 'nvidia-rag',
        'label': 'Inspectable PDF citations & UTF-16 spans',
        'notes': [2, 4, 5, 7],
    },
    {
        'from': 'star-evidence',
        'to': 'nvidia-rag',
        'label': 'Atomic table spans & 48-query eval',
        'notes': [1, 6, 9],
    },
    {
        'from': 'star-evidence',
        'to': 'osef-video',
        'label': 'Per-interval clip pooling & split audit',
        'notes': [43, 44, 45],
    },
    {
        'from': 'star-evidence',
        'to': 'forge-docs',
        'label': 'Version-bound manuals & 3-valued gates',
        'notes': [34, 35, 37],
    },
    {
        'from': 'agent-continue',
        'to': 'weflow-harness',
        'label': 'Fail-closed access and policy gates',
        'notes': [22, 13, 23],
    },
    {
        'from': 'agent-continue',
        'to': 'forge-docs',
        'label': 'Fail-closed hop diagnostics',
        'notes': [23, 35, 37],
    },
    {
        'from': 'agent-continue',
        'to': 'heterogeneous-systems',
        'label': 'Zero-token local runtime checks',
        'notes': [21, 31, 33],
    },
    {
        'from': 'weflow-harness',
        'to': 'nvidia-rag',
        'label': 'Pre-ranking permission gate',
        'notes': [11, 12, 3, 19],
    },
    {
        'from': 'weflow-harness',
        'to': 'heterogeneous-systems',
        'label': 'Serving identity and worktree isolation',
        'notes': [14, 30, 33],
    },
    {
        'from': 'weflow-harness',
        'to': 'qwen-tool-call-controller',
        'label': 'Schema-checked tool menus',
        'notes': [13, 32],
    },
    {
        'from': 'weflow-harness',
        'to': 'lab-systems',
        'label': 'Interactive RBAC verification',
        'notes': [11, 12, 19],
    },
    {
        'from': 'spartina-studio',
        'to': 'artisk-agent-product',
        'label': '3D PBR and UI state ownership',
        'notes': [7],
    },
    {
        'from': 'spartina-studio',
        'to': 'browser-rag-evidence-inspector',
        'label': 'Deterministic browser state and checks',
        'notes': [7, 2],
    },
    {
        'from': 'spartina-studio',
        'to': 'wku-overseas-lead-qualification',
        'label': 'Reviewable front-end workflows',
        'notes': [18],
    },
    {
        'from': 'artisk-agent-product',
        'to': 'nvidia-rag',
        'label': 'Citation schema before display',
        'notes': [5, 6],
    },
    {
        'from': 'nvidia-rag',
        'to': 'forge-docs',
        'label': 'Source selection and passage grounding',
        'notes': [5, 9, 34, 35],
    },
    {
        'from': 'nvidia-rag',
        'to': 'browser-rag-evidence-inspector',
        'label': 'Cancel stale async PDF searches',
        'notes': [2, 7],
    },
    {
        'from': 'nvidia-rag',
        'to': 'lab-inspector',
        'label': 'UTF-16 PDF cell highlighting',
        'notes': [4, 5, 7],
    },
    {
        'from': 'nvidia-rag',
        'to': 'lab-notebook',
        'label': '64-document hybrid evaluation',
        'notes': [1, 3, 6],
    },
    {
        'from': 'nvidia-rag',
        'to': 'newspulse-cs310',
        'label': 'Temporal cutoff without leakage',
        'notes': [8, 9, 48, 49],
    },
    {
        'from': 'osef-video',
        'to': 'llava-gi',
        'label': 'Benchmark split and leakage audit',
        'notes': [44, 46, 47],
    },
    {
        'from': 'osef-video',
        'to': 'debate-engine',
        'label': 'Scoring rules can flip winners',
        'notes': [45, 41, 42],
    },
    {
        'from': 'osef-video',
        'to': 'nvidia-rag',
        'label': 'Evidence spans behind every claim',
        'notes': [43, 5, 6],
    },
    {
        'from': 'forge-docs',
        'to': 'cs496-support-evidence-gate',
        'label': 'Three-valued device check',
        'notes': [35, 37, 38],
    },
    {
        'from': 'forge-docs',
        'to': 'debate-engine',
        'label': 'Order-masked review',
        'notes': [36, 39, 41, 42],
    },
    {
        'from': 'cs496-support-evidence-gate',
        'to': 'qwen-tool-call-controller',
        'label': 'Structured pre-generation refusal',
        'notes': [37, 38, 13],
    },
    {
        'from': 'newspulse-cs310',
        'to': 'osef-video',
        'label': 'Strict evaluation boundary checks',
        'notes': [48, 49, 45],
    },
    {
        'from': 'edu-nu',
        'to': 'forge-docs',
        'label': 'Northwestern Forge practicum',
        'notes': [34, 35],
    },
    {
        'from': 'edu-nu',
        'to': 'cs496-support-evidence-gate',
        'label': 'Northwestern CS 496 systems',
        'notes': [37, 38],
    },
    {
        'from': 'edu-wku',
        'to': 'llava-gi',
        'label': 'Wenzhou-Kean medical VQA',
        'notes': [46, 47],
    },
    {
        'from': 'edu-wku',
        'to': 'wku-overseas-lead-qualification',
        'label': 'Wenzhou-Kean industry research',
        'notes': [18],
    },
]

# Curated 5-step career storylines guiding readers through Tony's interconnected systems.
STORYLINES = [
    {
        'id': 'story-cross-os',
        'shortTitle': 'Cross-OS Agents',
        'title': 'Cross-OS Agent Runtime',
        'cluster': 'agents',
        'color': '#002fa7',
        'caption': (
            'Trace how a browser command crosses Windows and Linux safely: '
            'hop probes, SQL role filters, and pre-execution device gates.'
        ),
        'steps': [
            {'id': 'star-agents', 'badge': '1', 'label': 'Core: Agents', 'edgeLabel': 'Runtime spine'},
            {'id': 'agent-continue', 'badge': '2', 'label': 'L1-L6 Bridge', 'edgeLabel': 'Fail-closed hop checks'},
            {'id': 'weflow-harness', 'badge': '3', 'label': 'SQL RBAC', 'edgeLabel': 'Pre-ranking permissions'},
            {'id': 'forge-docs', 'badge': '4', 'label': 'Device Triage', 'edgeLabel': 'Versioned manuals'},
            {'id': 'cs496-support-evidence-gate', 'badge': '5', 'label': '3-Valued Gate', 'edgeLabel': 'ASK / STOP / CITE'},
        ],
    },
    {
        'id': 'story-grounded-rag',
        'shortTitle': 'Cited RAG & Research',
        'title': 'Cited Tables & Video Evidence',
        'cluster': 'rag',
        'color': '#1d4996',
        'caption': (
            'Follow how raw tables and video clips become trustworthy claims: '
            'column-bound spans, overlap pooling, and blind evaluation.'
        ),
        'steps': [
            {'id': 'star-evidence', 'badge': '1', 'label': 'Core: Evidence', 'edgeLabel': 'Grounded claims'},
            {'id': 'nvidia-rag', 'badge': '2', 'label': 'Table RAG', 'edgeLabel': 'Atomic fiscal rows'},
            {'id': 'lab-notebook', 'badge': '3', 'label': '48-Query Eval', 'edgeLabel': 'Hybrid RRF trace'},
            {'id': 'osef-video', 'badge': '4', 'label': 'Clip Pooling', 'edgeLabel': 'Compatible-Mass IoU'},
            {'id': 'debate-engine', 'badge': '5', 'label': 'Blind Review', 'edgeLabel': 'Order-masked vote'},
        ],
    },
    {
        'id': 'story-3d-ui',
        'shortTitle': '3D & Inspectable UI',
        'title': '3D WebGL & Inspectable UI',
        'cluster': 'frontend',
        'color': '#155e4a',
        'caption': (
            'See how complex models meet human eyes: Three.js PBR product lighting, '
            'typed React handoffs, and stale-proof PDF highlights.'
        ),
        'steps': [
            {'id': 'star-frontend', 'badge': '1', 'label': 'Core: 3D & UI', 'edgeLabel': 'Visual craft'},
            {'id': 'spartina-studio', 'badge': '2', 'label': '3D PBR & Molds', 'edgeLabel': 'Camera-rim depth'},
            {'id': 'artisk-agent-product', 'badge': '3', 'label': '4-View Handoff', 'edgeLabel': 'Shared case history'},
            {'id': 'browser-rag-evidence-inspector', 'badge': '4', 'label': 'Async PDF Gate', 'edgeLabel': 'Cancel stale runs'},
            {'id': 'lab-inspector', 'badge': '5', 'label': 'WebGPU Viewer', 'edgeLabel': 'UTF-16 cell jump'},
        ],
    },
    {
        'id': 'story-local-models',
        'shortTitle': 'Local Serving & Guardrails',
        'title': 'Local Models & Guardrails',
        'cluster': 'research',
        'color': '#9e3b28',
        'caption': (
            'Explore local model engineering under tight hardware and data rules: '
            '24 GB MoE offload, JSON tool controllers, and leak-free splits.'
        ),
        'steps': [
            {'id': 'star-agents', 'badge': '1', 'label': 'Core: Runtime', 'edgeLabel': 'Local hardware'},
            {'id': 'heterogeneous-systems', 'badge': '2', 'label': '125B MoE Offload', 'edgeLabel': '24 GB GPU + 250 GiB DDR5'},
            {'id': 'qwen-tool-call-controller', 'badge': '3', 'label': '3B Schema Gate', 'edgeLabel': '0/7 to 7/7 tool accuracy'},
            {'id': 'llava-gi', 'badge': '4', 'label': 'VQA Split Audit', 'edgeLabel': 'Duplicate frame check'},
            {'id': 'newspulse-cs310', 'badge': '5', 'label': 'Walk-Forward', 'edgeLabel': 'Strict temporal cutoff'},
        ],
    },
]

# Maps each of the 6 handbook Parts to a 3D inclined asteroid belt & default cluster lens.
PART_BELTS = {
    'Reading financial reports': {
        'cluster': 'rag',
        'parent': 'nvidia-rag',
        'orbitR': 0.940,
        'inclination': -0.17,
        'ascNode': 3.5,
        'color': '#3b6659',
    },
    'Memory and permissions': {
        'cluster': 'agents',
        'parent': 'weflow-harness',
        'orbitR': 0.660,
        'inclination': -0.21,
        'ascNode': 1.3,
        'color': '#7c4d42',
    },
    'Browser and email agents': {
        'cluster': 'agents',
        'parent': 'agent-continue',
        'orbitR': 0.520,
        'inclination': 0.17,
        'ascNode': 0.3,
        'color': '#3b557d',
    },
    'Running models locally': {
        'cluster': 'agents',
        'parent': 'heterogeneous-systems',
        'orbitR': 0.800,
        'inclination': 0.24,
        'ascNode': 1.9,
        'color': '#4f566b',
    },
    'Support and review': {
        'cluster': 'rag',
        'parent': 'forge-docs',
        'orbitR': 1.205,
        'inclination': -0.14,
        'ascNode': 5.6,
        'color': '#4a5d8a',
    },
    'Video, data and writing': {
        'cluster': 'research',
        'parent': 'osef-video',
        'orbitR': 1.075,
        'inclination': 0.22,
        'ascNode': 4.8,
        'color': '#7a5e2f',
    },
}


def load_sky_index(path: Path = SKY_INDEX_PATH) -> list[dict]:
    raw = path.read_text(encoding='utf8')
    _, body = raw.split(' = ', 1)
    return json.loads(body.strip().rstrip(';'))


def build_universe(notes: list[dict] | None = None) -> dict:
    notes = notes if notes is not None else load_sky_index()
    chapter_to_index = {
        n['url'].removesuffix('.html'): idx
        for idx, n in enumerate(notes, start=1)
    }

    trinary_stars = []
    for st in TRINARY_STARS:
        item = dict(st)
        for note_idx in item.get('notes', []):
            if not (1 <= note_idx <= len(notes)):
                raise ValueError(f'Invalid note index {note_idx} in trinary star {item["id"]}')
        trinary_stars.append(item)

    planets = []
    for p in PLANETS:
        item = dict(p)
        ch = item.get('chapter')
        if ch and ch not in chapter_to_index:
            raise ValueError(f'Unknown flagship chapter {ch!r} for {item["key"]}')
        item['chapterIndex'] = chapter_to_index[ch] if ch else None
        planets.append(item)

    satellites = []
    for s in SATELLITES:
        item = dict(s)
        ch = item.get('chapter')
        if ch and ch not in chapter_to_index:
            raise ValueError(f'Unknown satellite chapter {ch!r} for {item["slug"]}')
        item['chapterIndex'] = chapter_to_index[ch] if ch else None
        satellites.append(item)

    key_to_slug = {st['id']: st['slug'] for st in trinary_stars}
    for p in planets:
        key_to_slug[p['key']] = p['slug']
    for s in satellites:
        key_to_slug[s['slug']] = s['slug']

    valid_ids = (
        {p['key'] for p in planets}
        | {s['slug'] for s in satellites}
        | {st['id'] for st in trinary_stars}
        | {'sun'}
    )
    enriched_edges = []
    for edge in EDGES:
        if edge['from'] not in valid_ids or edge['to'] not in valid_ids:
            raise ValueError(f'Invalid edge endpoint: {edge}')
        for note_idx in edge.get('notes', []):
            if not (1 <= note_idx <= len(notes)):
                raise ValueError(f'Invalid note index {note_idx} in edge {edge}')
        enriched_edges.append({
            'from': edge['from'],
            'to': edge['to'],
            'fromSlug': key_to_slug.get(edge['from'], edge['from']),
            'toSlug': key_to_slug.get(edge['to'], edge['to']),
            'label': edge['label'],
            'notes': list(edge.get('notes', [])),
        })

    step_keys = {'id', 'badge', 'label', 'edgeLabel'}
    storylines = []
    for story in STORYLINES:
        item = dict(story)
        validated_steps = []
        for idx, step in enumerate(item.get('steps', []), start=1):
            if set(step.keys()) != step_keys:
                raise ValueError(f'Storyline {item["id"]} step {idx} keys mismatch: {step}')
            if step['id'] not in valid_ids:
                raise ValueError(f'Invalid storyline step id {step["id"]!r} in {item["id"]}')
            validated_steps.append({
                'id': step['id'],
                'badge': step['badge'],
                'label': step['label'],
                'edgeLabel': step['edgeLabel'],
            })
        item['steps'] = validated_steps
        storylines.append(item)

    # Verify orbitOrder covers exactly the 15 active projects (6 flagships + 9 project satellites).
    active_slugs = {p['slug'] for p in planets} | {
        s['slug'] for s in satellites if s['kind'] == 'satellite'
    }
    if set(ORBIT_ORDER) != active_slugs or len(ORBIT_ORDER) != 15:
        raise ValueError(f'orbitOrder mismatch: expected {sorted(active_slugs)}, got {ORBIT_ORDER}')

    return {
        'version': 2,
        'bookBase': BOOK_BASE,
        'counts': {
            'trinaryStars': len(trinary_stars),
            'storylines': len(storylines),
            'planets': len(planets),
            'satellites': len(satellites),
            'activeProjects': len(ORBIT_ORDER),
            'totalProjects': len(ORBIT_ORDER) + len(ARCHIVED),
            'labs': sum(1 for s in satellites if s['kind'] == 'lab'),
            'education': sum(1 for s in satellites if s['kind'] == 'education'),
            'notes': len(notes),
            'edges': len(enriched_edges),
        },
        'sun': SUN,
        'trinaryStars': trinary_stars,
        'storylines': storylines,
        'clusters': CLUSTERS,
        'partBelts': PART_BELTS,
        'planets': planets,
        'satellites': satellites,
        'orbitOrder': list(ORBIT_ORDER),
        'archived': ARCHIVED,
        'edges': enriched_edges,
    }


def render_js(universe: dict) -> str:
    payload = 'window.knowledgeUniverse = ' + json.dumps(
        universe, ensure_ascii=False, indent=1
    ) + ';\n'
    for bad in FORBIDDEN_SUBSTRINGS:
        if bad in payload:
            raise ValueError(f'Forbidden substring {bad!r} found in generated universe-graph.js')
    return payload


def write_universe_graph(
    sky_index_path: Path = SKY_INDEX_PATH,
    output_path: Path = UNIVERSE_GRAPH_PATH,
) -> dict:
    notes = load_sky_index(sky_index_path)
    universe = build_universe(notes)
    js_text = render_js(universe)
    output_path.write_text(js_text, encoding='utf8', newline='\n')
    return universe


if __name__ == '__main__':
    result = write_universe_graph()
    c = result['counts']
    print(
        f'Wrote {UNIVERSE_GRAPH_PATH.name}: '
        f'{c["trinaryStars"]} trinary stars, {c["storylines"]} storylines, '
        f'{c["planets"]} planets, {c["satellites"]} satellites '
        f'({c["activeProjects"]} active / {c["totalProjects"]} total projects, '
        f'{c["labs"]} labs, {c["education"]} education), '
        f'{c["notes"]} notes, {c["edges"]} conceptual edges.'
    )
