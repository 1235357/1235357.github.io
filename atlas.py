"""Dynamic Graphical Mind-Map / System Atlas Navigator GUI (atlas.html + embedded stage)."""
from html import escape
import math
from project_pages import BRAND_MARK_HTML


ATLAS_PILLARS = (
    {
        'id': 'rag',
        'short': 'P1 · Full-Spectrum RAG',
        'label': 'Full-Spectrum Production & Browser RAG',
        'color': '#002fa7',
        'soft': '#e6edfa',
        'hub_href': 'browser-rag/index.html',
        'summary': '10-chapter guide across Browser WebGPU, SQL RBAC pre-filter RRF, Context Ledgers, and Ray Data/Serve.',
        'chapters': (
            ('01-two-lifecycles', '01 · Two Lifecycles', '01-two-lifecycles.html', 'Separate offline artifact preparation from online per-query verification.'),
            ('02-contracts-before-services', '02 · Service Contracts', '02-contracts-before-services.html', 'Request-ID scoping, timeouts, and REFUSE vs transport outage separation.'),
            ('03-ranking-is-not-confidence', '03 · Ranking & Hybrid RRF', '03-ranking-is-not-confidence.html', 'Metadata pre-filters, BM25 + Dense RRF fusion, and cross-encoder thresholds.'),
            ('04-preserve-evidence-before-embedding', '04 · UTF-16 Ingestion', '04-preserve-evidence-before-embedding.html', 'Preserve exact UTF-16 character offsets and atomic Markdown/SEC tables.'),
            ('05-generation-is-not-verification', '05 · Generation & Self-Check', '05-generation-is-not-verification.html', 'Edges-first context ordering and citation-to-chunk verification.'),
            ('06-evaluation-labels-before-scores', '06 · Eval & Batch Ray', '06-evaluation-labels-before-scores.html', 'RAG Triad rubrics, 4 failure buckets, and offline Ray batch judges.'),
            ('07-operational-receipts', '07 · Browser Ops Lab', '07-operational-receipts.html', 'Dedicated worker ownership, cancellation, and pinned model receipts.'),
            ('08-source-bound-startup', '08 · Source-Bound Startup', '08-source-bound-startup.html', 'Load immutable document snapshots and distinguish disabled vs bad config.'),
            ('09-structured-data-rag', '09 · Structured SQL & Tables', '09-structured-data-rag.html', 'Route exact arithmetic, shares, and fiscal joins to deterministic SQL tools.'),
            ('10-production-scalability', '10 · Production Scalability', '10-production-scalability.html', 'Ray CPU/GPU pipelines, KV prefix affinity, and qualifier-safe caches.'),
        ),
    },
    {
        'id': 'weflow',
        'short': 'P2 · WeFlow-Harness',
        'label': 'WeFlow-Harness v6.5.0 & Multi-Agent Ops',
        'color': '#c2410c',
        'soft': '#fee8de',
        'hub_href': 'projects/weflow-harness.html',
        'summary': 'Decoupled 3-tier multi-agent runtime: 4-tier SQL RBAC pre-filter, Context Ledger, RoleToolPruner, and WAL ops.',
        'chapters': (
            ('blog-weflow-harness', 'Ch 01 · 8-Stage Harness', 'blog-weflow-harness.html', 'Edge/Hub isolation, PEP 562 lazy imports, and fail-closed RAG contracts.'),
            ('blog-weflow-02-rbac-ledger', 'Ch 02 · SQL RBAC & Ledger', 'blog-weflow-02-rbac-ledger.html', 'Pre-scoring SQL WHERE domain filters and 4-scope Lossless Context Ledger.'),
            ('blog-weflow-03-mcp-pruner-ast', 'Ch 03 · 34->11 Pruner & AST', 'blog-weflow-03-mcp-pruner-ast.html', 'RoleToolPruner schema compaction, AST merge gates, and 0-token SOP loops.'),
            ('blog-weflow-04-production-ops', 'Ch 04 · WAL & Staging Swap', 'blog-weflow-04-production-ops.html', 'SQLite WAL single-lease claim, zero-clobber Next.js swap, and OOM guards.'),
        ),
    },
    {
        'id': 'strata',
        'short': 'P3 · Heterogeneous LLM',
        'label': 'Heterogeneous Local LLM & Strata Cutover',
        'color': '#4a6400',
        'soft': '#f2f8e1',
        'hub_href': 'projects/heterogeneous-systems.html',
        'summary': '24 GB VRAM + 250 GB DDR5 MoE expert offload, 262K DeltaNet KV + 4-token MTP, and dual-node hot-standby cutover.',
        'chapters': (
            ('blog-strata-01-moe-offload', 'Ch 01 · Strata MoE Offload', 'blog-strata-01-moe-offload.html', '24 GB VRAM + 250 GB DDR5 MoE routing and 228.6 vs 69.1 tok/s mechanics.'),
            ('blog-strata-02-kv-mtp-262k', 'Ch 02 · 262K KV & 4-Tok MTP', 'blog-strata-02-kv-mtp-262k.html', 'Gated DeltaNet, INT8 KV residency, 32 GiB prefix cache, and MTP acceptance.'),
            ('qwen-serving-cutover', 'Ch 03 · Dual-Node Cutover', 'qwen-serving-cutover.html', 'Hot-standby cutover, compatibility routing aliases, and strict JSON tool checks.'),
        ),
    },
    {
        'id': 'agent-continue',
        'short': 'P4 · Agent Continue',
        'label': 'Agent Continue v5.9.1 Bridge',
        'color': '#4f46e5',
        'soft': '#eef2ff',
        'hub_href': 'agent-continue.html',
        'summary': 'Cross-browser MV3 scheduler paired with 26-tool (18+8) Windows/OpenSSH MCP relay and L1-L6 reboot recovery.',
        'chapters': (
            ('agent-continue-blog', 'Ch 01 · 4-Layer Derivation', 'agent-continue-blog.html', 'First-principles Windows-Linux bridge keeping private GPU nodes off the internet.'),
            ('blog-ac-02-security-relay', 'Ch 02 · MV3 & 26-Tool Gate', 'blog-ac-02-security-relay.html', 'Paired Gemini consent guard, Workers OAuth 2.1 default, and mcp-security parity.'),
            ('blog-ac-03-l1-l6-recovery', 'Ch 03 · L1-L6 Recovery', 'blog-ac-03-l1-l6-recovery.html', 'Targeted /readyz vs /ext/status probes, <5s /ext/self-test, and revocation.'),
        ),
    },
    {
        'id': 'email-mcp',
        'short': 'P5 · Email MCP',
        'label': 'Universal Email MCP',
        'color': '#0e6b82',
        'soft': '#e6f4f7',
        'hub_href': 'blog-universal-email-mcp.html',
        'summary': 'Provider-agnostic Gmail & IMAP/SMTP MCP server: 9 local stdio + 27 cloud tools, SHA-256 draft binding, OAuth 2.1 PKCE.',
        'chapters': (
            ('blog-universal-email-mcp', 'Ch 01 · 9+27 Dual Transport', 'blog-universal-email-mcp.html', 'Unified provider-agnostic email discovery, drafting, and bounded MIME reads.'),
            ('blog-email-02-sha256-approval', 'Ch 02 · SHA-256 Tamper Gate', 'blog-email-02-sha256-approval.html', '3-gate out-of-band approval and single-use SHA-256 draft hash binding.'),
            ('blog-email-03-oauth-cloud-deploy', 'Ch 03 · OAuth 2.1 & Cloud CI', 'blog-email-03-oauth-cloud-deploy.html', 'PKCE S256 token isolation, preview/prod Postgres, and 323/323 Vitest CI.'),
        ),
    },
    {
        'id': 'research',
        'short': 'P6 · Vision & Eval',
        'label': 'Multimodal Vision & Evidence Research',
        'color': '#7a5f00',
        'soft': '#fbf6e1',
        'hub_href': 'projects/osef-video-evidence.html',
        'summary': 'OSEF video evidence fusion, LLaVA-GI medical VQA, Forge x Zebra TechDocs, CS496, DebateEngine, ReviewReceipt, NewsPulse.',
        'chapters': (
            ('blog-osef-video-evidence', 'OSEF Video Evidence', 'blog-osef-video-evidence.html', 'Compatible-Mass interval pooling (+2.40 to +6.79 pp; NIV -3.10 pp diagnostic).'),
            ('blog-llava-gi', 'LLaVA-GI Medical VQA', 'blog-llava-gi.html', 'LoRA adaptation of LLaVA-13B on Kvasir-VQA within non-clinical bounds.'),
            ('blog-zebra-techdocs', 'Forge x Zebra TechDocs', 'blog-zebra-techdocs.html', '54 retrospective forum checks separated from 9 live human-verified findings.'),
            ('blog-cs496-evidence-agent', 'CS 496 Evidence Agent', 'blog-cs496-evidence-agent.html', 'Deterministic OS/hardware precondition gates before LLM synthesis.'),
            ('blog-debate-engine', 'DebateEngine v0.2.0', 'blog-debate-engine.html', 'Pydantic v2 typed claims, Devil Advocate rotation, and CI SARIF exports.'),
            ('blog-reviewreceipt-blind', 'ReviewReceipt (/blind)', 'blog-reviewreceipt-blind.html', 'Per-rater order masking and tamper-evident locked ballot receipts.'),
            ('blog-newspulse-cs310', 'NewsPulse CS 310', 'blog-newspulse-cs310.html', '3-stage serverless walk-forward pipeline preventing same-day leakage.'),
            ('blog-academic-writing-skill', 'Academic Writing Skill', 'blog-academic-writing-skill.html', 'Zero-dependency Python rubrics catching vague claim verbs and drift.'),
        ),
    },
)

ATLAS_LABS = (
    ('lab-inspector', 'WebGPU PDF Inspector', 'browser-rag/inspector.html', '#002fa7', 'Upload any PDF locally and inspect UTF-16 spans + BM25/WebGPU retrieval.'),
    ('lab-notebook', '8-Cell RAG Notebook', 'browser-rag/notebook.html', '#002fa7', '64 documents, 48 eval queries, Shift+Enter cells, and raw JSON traces.'),
    ('lab-systems', 'Multi-System Glass-Box Lab', 'browser-rag/systems-lab.html', '#c2410c', '4 live interactive cells: SQL RBAC, Strata MoE/KV, RoleToolPruner+SHA-256, OSEF CM.'),
    ('lab-ac', '6-Layer AC Explorer', 'figures/agent-continue-architecture.html', '#4f46e5', 'Interactive L1-L6 bridge architecture, auth boundaries, and reboot recovery.'),
)

CROSS_PROBLEM_EDGES = (
    ('rag', 'weflow', 'Fail-Closed Pre-Filter RRF'),
    ('weflow', 'email-mcp', 'Least-Privilege & Tamper Gates'),
    ('rag', 'strata', 'KV Prefix Cache & Throughput'),
    ('weflow', 'agent-continue', 'Zero-Exposure Local/Cluster Isolation'),
    ('rag', 'research', 'Evidence Grounding & Audit Receipts'),
    ('agent-continue', 'email-mcp', 'OAuth 2.1 & Fail-Closed Consent'),
)


def _resolve_href(rel_path, path_prefix=''):
    if path_prefix == '../' and rel_path.startswith('browser-rag/'):
        return rel_path[len('browser-rag/'):]
    return path_prefix + rel_path


def _filter_chapters(chapters, available_pages):
    if available_pages is None:
        return list(chapters)
    return [ch for ch in chapters if ch[2] in available_pages]


def render_atlas_stage(*, path_prefix='', current_key='', available_pages=None,
                       has_systems_lab=False, compact=False):
    """Render interactive SVG + HTML Dynamic Mind-Map / System Atlas navigator."""
    cx, cy = 560, 290
    hub_positions = {
        'rag': (220, 128),
        'weflow': (560, 96),
        'strata': (900, 128),
        'agent-continue': (220, 452),
        'email-mcp': (560, 484),
        'research': (900, 452),
    }

    svg_edges = []
    svg_cross = []
    svg_nodes = []
    fallback_groups = []
    total_chapters = 0

    for src_id, dst_id, edge_label in CROSS_PROBLEM_EDGES:
        x1, y1 = hub_positions[src_id]
        x2, y2 = hub_positions[dst_id]
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2 - 18
        svg_cross.append(
            f'<path class="atlas-cross-edge" d="M {x1} {y1} Q {mx:.1f} {my:.1f} {x2} {y2}" '
            f'data-from="{src_id}" data-to="{dst_id}"/>'
            f'<text class="atlas-cross-label" x="{mx:.1f}" y="{my - 4:.1f}" text-anchor="middle">{escape(edge_label)}</text>'
        )

    for pillar in ATLAS_PILLARS:
        pid = pillar['id']
        px, py = hub_positions[pid]
        chapters = _filter_chapters(pillar['chapters'], available_pages)
        total_chapters += len(chapters)
        hub_href = _resolve_href(pillar['hub_href'], path_prefix)

        svg_edges.append(
            f'<line class="atlas-hub-edge" x1="{cx}" y1="{cy}" x2="{px}" y2="{py}" '
            f'stroke="{pillar["color"]}" data-pillar="{pid}"/>'
        )

        # Lay out focused chapter pills in a spacious non-overlapping 2-column grid (visible when pillar is focused)
        n = len(chapters)
        cols = 2 if n > 4 else 1
        pill_w = 340 if cols == 2 else 420
        pill_h = 38
        row_gap = 14
        col_gap = 36
        total_w = cols * pill_w + (cols - 1) * col_gap
        grid_x0 = (1120 - total_w) / 2
        grid_y0 = 178
        leaf_links = []
        for idx, (slug, short_label, rel_href, desc) in enumerate(chapters):
            col = idx % cols
            row = idx // cols
            lx = grid_x0 + col * (pill_w + col_gap)
            ly = grid_y0 + row * (pill_h + row_gap)
            href = _resolve_href(rel_href, path_prefix)
            is_cur = slug == current_key
            cur_cls = ' is-current' if is_cur else ''
            svg_edges.append(
                f'<line class="atlas-leaf-edge" x1="560" y1="126" x2="{lx + pill_w / 2:.1f}" y2="{ly:.1f}" '
                f'stroke="{pillar["color"]}" data-pillar="{pid}"/>'
            )
            svg_nodes.append(
                f'<a class="atlas-leaf-node{cur_cls}" href="{escape(href, quote=True)}" '
                f'data-pillar="{pid}" data-node-title="{escape(short_label, quote=True)}" '
                f'data-node-pillar="{escape(pillar["label"], quote=True)}" '
                f'data-node-desc="{escape(desc, quote=True)}" '
                f'data-node-href="{escape(href, quote=True)}">'
                f'<rect x="{lx:.1f}" y="{ly:.1f}" width="{pill_w}" height="{pill_h}" rx="0" '
                f'fill="#ffffff" stroke="{pillar["color"]}" stroke-width="{2.2 if is_cur else 1.4}"/>'
                f'<rect x="{lx:.1f}" y="{ly:.1f}" width="4" height="{pill_h}" fill="{pillar["color"]}"/>'
                f'<text x="{lx + 16:.1f}" y="{ly + 23:.1f}" text-anchor="start">{escape(short_label)}</text>'
                f'<text class="atlas-leaf-arrow" x="{lx + pill_w - 14:.1f}" y="{ly + 23:.1f}" text-anchor="end" fill="{pillar["color"]}">→</text>'
                '</a>'
            )
            leaf_links.append(
                f'<li><a href="{escape(href, quote=True)}"'
                f'{" aria-current=\"page\"" if is_cur else ""}>{escape(short_label)}</a>'
                f'<span>{escape(desc)}</span></li>'
            )

        svg_nodes.append(
            f'<g class="atlas-focus-hub" tabindex="0" role="button" '
            f'data-pillar="{pid}" data-pillar-toggle="{pid}" '
            f'data-node-title="{escape(pillar["label"], quote=True)}" '
            f'data-node-pillar="{escape(pillar["short"], quote=True)}" '
            f'data-node-desc="{escape(pillar["summary"], quote=True)}" '
            f'data-node-href="{escape(hub_href, quote=True)}">'
            f'<rect x="380" y="64" width="360" height="58" rx="0" '
            f'fill="{pillar["soft"]}" stroke="{pillar["color"]}" stroke-width="2.2"/>'
            f'<text class="atlas-pillar-title" x="560" y="88" text-anchor="middle" fill="#0a0a0a">{escape(pillar["label"])}</text>'
            f'<text class="atlas-pillar-count" x="560" y="108" text-anchor="middle" fill="{pillar["color"]}">{len(chapters)} chapters · click to return to all 6 pillars</text>'
            '</g>'
        )
        svg_nodes.append(
            f'<g class="atlas-pillar-node" tabindex="0" role="button" aria-pressed="false" '
            f'data-pillar="{pid}" data-pillar-toggle="{pid}" '
            f'data-node-title="{escape(pillar["label"], quote=True)}" '
            f'data-node-pillar="{escape(pillar["short"], quote=True)}" '
            f'data-node-desc="{escape(pillar["summary"], quote=True)}" '
            f'data-node-href="{escape(hub_href, quote=True)}">'
            f'<rect x="{px - 104}" y="{py - 26}" width="208" height="52" rx="0" '
            f'fill="{pillar["soft"]}" stroke="{pillar["color"]}" stroke-width="2"/>'
            f'<text class="atlas-pillar-title" x="{px}" y="{py - 4}" text-anchor="middle" fill="#0a0a0a">{escape(pillar["short"])}</text>'
            f'<text class="atlas-pillar-count" x="{px}" y="{py + 15}" text-anchor="middle" fill="{pillar["color"]}">{len(chapters)} chapters · click to expand</text>'
            '</g>'
        )

        fallback_groups.append(
            f'<article class="atlas-pillar-card" data-pillar="{pid}" style="--pillar-accent:{pillar["color"]};--pillar-soft:{pillar["soft"]}">'
            f'<p class="atlas-card-eyebrow">[ {escape(pillar["short"].upper())} · {len(chapters)} CHAPTERS ]</p>'
            f'<h3><a href="{escape(hub_href, quote=True)}">{escape(pillar["label"])} →</a></h3>'
            f'<p class="atlas-card-summary">{escape(pillar["summary"])}</p>'
            f'<ul class="atlas-card-list">{"".join(leaf_links)}</ul>'
            '</article>'
        )

    # Bottom Computation Labs rail inside SVG
    labs_visible = [
        lab for lab in ATLAS_LABS
        if lab[0] != 'lab-systems' or has_systems_lab
    ]
    lab_y = 626
    lab_w = 228
    gap = 20
    start_x = (1120 - (len(labs_visible) * lab_w + (len(labs_visible) - 1) * gap)) / 2
    for idx, (lab_id, lab_title, lab_rel, lab_color, lab_desc) in enumerate(labs_visible):
        lx = start_x + idx * (lab_w + gap)
        href = _resolve_href(lab_rel, path_prefix)
        svg_nodes.append(
            f'<a class="atlas-lab-node" href="{escape(href, quote=True)}" '
            f'data-pillar="labs" data-node-title="{escape(lab_title, quote=True)}" '
            f'data-node-pillar="Live Computation Lab" '
            f'data-node-desc="{escape(lab_desc, quote=True)}" '
            f'data-node-href="{escape(href, quote=True)}">'
            f'<rect x="{lx:.1f}" y="{lab_y - 20}" width="{lab_w}" height="40" rx="0" '
            f'fill="#ffffff" stroke="{lab_color}" stroke-width="1.8"/>'
            f'<rect x="{lx:.1f}" y="{lab_y - 20}" width="{lab_w}" height="3" fill="{lab_color}"/>'
            f'<text class="atlas-lab-title" x="{lx + lab_w / 2:.1f}" y="{lab_y + 4}" text-anchor="middle" fill="#0a0a0a">{escape(lab_title)} →</text>'
            '</a>'
        )

    # Center root node
    svg_nodes.append(
        f'<g class="atlas-root-node" data-node-title="Zhentong (Tony) Ye — Engineering Atlas" '
        f'data-node-pillar="6 Pillars · {total_chapters} Chapters · {len(labs_visible)} Labs" '
        f'data-node-desc="Click any pillar node to filter branches, hover any chapter for a summary, or toggle Cross-Project Problem edges." '
        f'data-node-href="{escape(_resolve_href("blog.html", path_prefix), quote=True)}">'
        f'<rect x="{cx - 102}" y="{cy - 28}" width="204" height="56" rx="0" fill="#0a0a0a" stroke="#002fa7" stroke-width="2.5"/>'
        f'<text class="atlas-root-title" x="{cx}" y="{cy - 4}" text-anchor="middle" fill="#ffffff">SYSTEMS ATLAS</text>'
        f'<text class="atlas-root-sub" x="{cx}" y="{cy + 14}" text-anchor="middle" fill="#e6edfa">6 Pillars · {total_chapters} Chapters · {len(labs_visible)} Labs</text>'
        '</g>'
    )

    filter_pills = [
        '<button type="button" class="atlas-pill" data-atlas-filter="all" aria-pressed="true">All 6 Pillars</button>'
    ]
    for pillar in ATLAS_PILLARS:
        filter_pills.append(
            f'<button type="button" class="atlas-pill" data-atlas-filter="{pillar["id"]}" '
            f'style="--pill-accent:{pillar["color"]}" aria-pressed="false">{escape(pillar["short"])}</button>'
        )

    full_link = (
        f'<a class="atlas-full-link" href="{escape(_resolve_href("atlas.html", path_prefix), quote=True)}">Open full Mind-Map Atlas →</a>'
        if compact else ''
    )

    cards_block = '' if compact else f'<div class="atlas-pillar-grid">{"".join(fallback_groups)}</div>'

    return f'''<section class="atlas-stage{" is-compact" if compact else ""}" data-atlas-root aria-labelledby="atlas-stage-title">
<div class="atlas-head">
  <div>
    <p class="eyebrow atlas-eyebrow">[ DYNAMIC SYSTEM ATLAS · 6 PILLARS · {total_chapters} CHAPTERS ]</p>
    <h2 id="atlas-stage-title">Interactive Mind-Map Navigator</h2>
    <p class="atlas-subtitle">Click any pillar to focus its chapters, toggle cross-project engineering problem links, or zoom/pan the live system graph.</p>
  </div>
  <div class="atlas-head-actions">{full_link}</div>
</div>
<div class="atlas-toolbar" role="toolbar" aria-label="Mind-map controls">
  <div class="atlas-filter-group" role="group" aria-label="Filter by pillar">{"".join(filter_pills)}</div>
  <div class="atlas-zoom-group" role="group" aria-label="Graph display controls">
    <button type="button" class="atlas-ctrl-btn" data-atlas-cross aria-pressed="true">Cross-Project Edges</button>
    <button type="button" class="atlas-ctrl-btn" data-atlas-zoom="out" aria-label="Zoom out">-</button>
    <button type="button" class="atlas-ctrl-btn" data-atlas-zoom="reset">Reset</button>
    <button type="button" class="atlas-ctrl-btn" data-atlas-zoom="in" aria-label="Zoom in">+</button>
  </div>
</div>
<div class="atlas-canvas-wrap" data-atlas-viewport>
  <svg class="atlas-svg is-overview" data-atlas-mode="overview" viewBox="0 0 1120 670" role="img" aria-label="Interactive mind-map graph connecting 6 engineering pillars, chapters, and live browser labs">
    <g class="atlas-pan-layer" data-atlas-layer>
      <g class="atlas-cross-layer">{"".join(svg_cross)}</g>
      <g class="atlas-edges-layer">{"".join(svg_edges)}</g>
      <g class="atlas-nodes-layer">{"".join(svg_nodes)}</g>
    </g>
  </svg>
</div>
<div class="atlas-preview-bar" data-atlas-preview aria-live="polite">
  <div class="atlas-preview-copy">
    <span class="atlas-preview-kicker" data-atlas-preview-kicker>6 PILLARS · {total_chapters} CHAPTERS · {len(labs_visible)} LIVE LABS</span>
    <strong class="atlas-preview-title" data-atlas-preview-title>Hover or focus any node in the graph to inspect its engineering scope</strong>
    <p class="atlas-preview-desc" data-atlas-preview-desc>Use the pillar filter buttons above to isolate one system, or click any node to jump directly to its chapter or interactive lab.</p>
  </div>
  <a class="atlas-preview-link" data-atlas-preview-link href="{escape(_resolve_href('blog.html', path_prefix), quote=True)}">Browse Engineering Blogs →</a>
</div>
{cards_block}
</section>'''


def render_atlas_page(*, public_release=False, stylesheet_href='style.css',
                      demo_script_href='portfolio-demo.mjs', has_rag_guide=True,
                      has_rag_notebook=True, has_systems_lab=False, available_pages=None):
    """Render standalone dist/atlas.html with exact swiss-ikb Qingzhi header & full Mind-Map Atlas."""
    label = 'SYSTEM ATLAS' if public_release else 'LOCAL REVIEW'
    license_link = ' · <a href="SITE-LICENSE.txt">Site license</a>' if public_release else ''
    notebook_href = 'browser-rag/notebook.html' if has_rag_notebook else 'index.html#demo'
    atlas_html = render_atlas_stage(
        path_prefix='',
        current_key='atlas',
        available_pages=available_pages,
        has_systems_lab=has_systems_lab,
        compact=False,
    )
    return f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="color-scheme" content="light"><meta name="theme-color" content="#fafaf8">
<title>System Atlas &amp; Mind-Map Navigator — Zhentong Ye</title>
<meta name="description" content="Interactive graphical mind-map connecting 6 engineering pillars, 31 chapters, cross-project problem edges, and live browser computation labs.">
<link rel="stylesheet" href="{escape(stylesheet_href, quote=True)}"></head>
<body class="portfolio-page atlas-page">
<a class="skip-link" href="#main-content">Skip to content</a>
<header class="site-header portfolio-header">
<a class="wordmark" href="index.html">{BRAND_MARK_HTML}<span class="wordmark-text">ZHENTONG YE <span>/ {label}</span></span></a>
<nav aria-label="Main navigation">
<a href="index.html#projects">Projects</a>
<a href="atlas.html" aria-current="page">Mind-Map Atlas</a>
<a href="{escape(notebook_href, quote=True)}">Notebook RAG Lab</a>
<a href="blog.html">Engineering Blogs</a>
<a href="agent-continue.html">Agent Continue</a>
</nav></header>
<main class="portfolio-main" id="main-content">
{atlas_html}
</main>
<footer class="portfolio-footer">© 2026 Zhentong Ye · <a href="https://github.com/1235357/1235357.github.io">Website source</a> · <a href="https://www.linkedin.com/in/tony-zhentong-ye/">LinkedIn</a>{license_link}<span>Learning in public. Building with evidence.</span></footer>
<script type="module" src="{escape(demo_script_href, quote=True)}"></script></body></html>'''
