"""Dynamic Graphical Mind-Map / System Atlas Navigator GUI (atlas.html + embedded stage)."""
from html import escape
from project_pages import BRAND_MARK_HTML, BRUSH_UNDERLINE_SVG, PAPER_BOOT_SCRIPT, render_main_navigation
from project_paths import CROSS_PROBLEM_EDGES, GITBOOK_PARTS, PART_BY_PROJECT_ID, PROJECT_PATHS


ATLAS_LABS = (
    ('lab-inspector', 'WebGPU PDF Inspector', 'browser-rag/inspector.html', '#002fa7', 'Load any local PDF and inspect UTF-16 spans + BM25/WebGPU retrieval.'),
    ('lab-notebook', 'RAG Notebook', 'browser-rag/notebook.html?collection=project_sources#cell-retrieval', '#002fa7', 'Search public project notes and follow a result to the original source.'),
    ('lab-systems', 'Systems Lab', 'browser-rag/systems-lab.html', '#c2410c', '4 live cells: SQL RBAC, MoE VRAM math, SHA-256 locks, and OSEF pooling.'),
    ('lab-ac', '6-Layer AC Explorer', 'figures/agent-continue-architecture.html', '#4f46e5', 'Inspect L1–L6 bridge auth, reboot recovery, and privilege stops.'),
)


def render_project_picker(available_pages, article_dates):
    links = []
    for pillar in PROJECT_PATHS:
        chapters = _filter_chapters(pillar['chapters'], available_pages)
        if not chapters:
            continue
        first_page = chapters[0][2]
        # When chapters share a writing date, follow the declared reading order.
        latest = max(
            (chapter for chapter in reversed(chapters) if chapter[0] in article_dates),
            key=lambda chapter: article_dates[chapter[0]],
            default=None,
        )
        latest_link = ''
        if latest is not None and latest[2] != first_page:
            latest_label = f'Latest note for {pillar["short"]}, {latest[1]}'
            latest_link = (
                f'<a class="project-picker-latest" href="{escape(latest[2], quote=True)}" '
                f'data-latest-project="{escape(pillar["id"], quote=True)}" '
                f'aria-label="{escape(latest_label, quote=True)}"><span>Latest</span> '
                f'{escape(latest[1].split(" · ", 1)[-1])}</a>'
            )
        part = PART_BY_PROJECT_ID.get(pillar['id'])
        part_prefix = f'{part["numeral"]} · ' if part else ''
        links.append(
            f'<li style="--route-accent:{escape(pillar["color"], quote=True)}">'
            f'<a href="{escape(first_page, quote=True)}" data-project-path="{escape(pillar["id"], quote=True)}">'
            f'{escape(pillar["short"])} <span>{escape(part_prefix + chapters[0][1].split(" · ", 1)[-1])}</span></a>{latest_link}</li>'
        )
    if not links:
        return ''
    return f'<ul class="reading-routes project-picker" aria-label="Start with a project">{"".join(links)}</ul>'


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
        'rag': (155, 90), 'weflow': (425, 90), 'agent-continue': (695, 90), 'strata': (965, 90),
        'email-mcp': (155, 205), 'osef': (965, 205),
        'llava-gi': (155, 310), 'zebra': (965, 310),
        'debate': (155, 415), 'cs496': (965, 415),
        'reviewreceipt': (290, 525), 'newspulse': (560, 525), 'writing': (830, 525),
    }

    svg_edges = []
    svg_cross = []
    svg_nodes = []
    fallback_groups = []
    total_chapters = 0

    visible_ids = {path['id'] for path in PROJECT_PATHS if _filter_chapters(path['chapters'], available_pages)}
    path_count = len(visible_ids)
    paths_by_id = {path['id']: path['short'] for path in PROJECT_PATHS}
    articles_by_slug = {
        slug: (label, href)
        for path in PROJECT_PATHS
        for slug, label, href, _ in _filter_chapters(path['chapters'], available_pages)
    }
    related = []
    for src_id, dst_id, edge_label, src_slug, dst_slug in CROSS_PROBLEM_EDGES:
        if src_slug not in articles_by_slug or dst_slug not in articles_by_slug:
            continue
        x1, y1 = hub_positions[src_id]
        x2, y2 = hub_positions[dst_id]
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2 - 18
        svg_cross.append(
            f'<path class="atlas-cross-edge" d="M {x1} {y1} Q {mx:.1f} {my:.1f} {x2} {y2}" '
            f'data-from="{src_id}" data-to="{dst_id}"/>'
        )
        links = []
        for project_id, slug in ((src_id, src_slug), (dst_id, dst_slug)):
            label, href = articles_by_slug[slug]
            href = _resolve_href(href, path_prefix)
            links.append(f'<a href="{escape(href, quote=True)}">'
                         f'{escape(paths_by_id[project_id])} · {escape(label)}</a>')
        related.append(
            f'<li data-from="{src_id}" data-to="{dst_id}"><strong>{escape(edge_label)}</strong>'
            f'<div class="atlas-related-lessons">{"".join(links)}</div></li>'
        )

    for pillar in PROJECT_PATHS:
        pid = pillar['id']
        px, py = hub_positions[pid]
        chapters = _filter_chapters(pillar['chapters'], available_pages)
        if not chapters:
            continue
        total_chapters += len(chapters)
        part = PART_BY_PROJECT_ID.get(pid)
        part_tag = f'{part["numeral"]} · ' if part else ''
        chapter_label = '1 note' if len(chapters) == 1 else f'{len(chapters)} notes'
        hub_href = _resolve_href(pillar['hub_href'], path_prefix)

        svg_edges.append(
            f'<line class="atlas-hub-edge" x1="{cx}" y1="{cy}" x2="{px}" y2="{py}" '
            f'stroke="{pillar["color"]}" data-pillar="{pid}"/>'
        )

        # Lay out focused chapter pills in a non-overlapping 2-column grid.
        n = len(chapters)
        cols = 2 if n > 4 else 1
        pill_w = 340 if cols == 2 else 420
        pill_h = 38
        row_gap = 14
        col_gap = 36
        total_w = cols * pill_w + (cols - 1) * col_gap
        grid_x0 = (1120 - total_w) / 2
        grid_y0 = 178
        focus_width = max(512, total_w + 64)
        focus_left = (1120 - focus_width) // 2
        rows = (n + cols - 1) // cols
        focus_bottom = grid_y0 + rows * (pill_h + row_gap) + 20
        focus_viewbox = f'{focus_left} 36 {focus_width} {focus_bottom - 36}'
        svg_nodes.append(
            f'<g class="atlas-focus-hub" tabindex="0" role="button" aria-label="Back to all projects" '
            f'data-pillar="{pid}" data-pillar-toggle="{pid}" data-focus-viewbox="{focus_viewbox}" '
            f'data-node-title="{escape(pillar["label"], quote=True)}" '
            f'data-node-pillar="{escape(part_tag + pillar["short"], quote=True)}" '
            f'data-node-desc="{escape(pillar["summary"], quote=True)}" '
            f'data-node-href="{escape(hub_href, quote=True)}">'
            f'<rect x="380" y="64" width="360" height="58" rx="0" '
            f'fill="{pillar["soft"]}" stroke="{pillar["color"]}" stroke-width="2.2"/>'
            f'<text class="atlas-pillar-title" x="560" y="88" text-anchor="middle" fill="#0a0a0a">{escape(pillar["label"])}</text>'
            f'<text class="atlas-pillar-count" x="560" y="108" text-anchor="middle" fill="{pillar["color"]}">{escape(part_tag + chapter_label)} · Back to map</text>'
            '</g>'
        )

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
                f'data-node-pillar="{escape(part_tag + pillar["short"], quote=True)}" '
                f'data-node-desc="{escape(desc, quote=True)}" '
                f'data-node-href="{escape(href, quote=True)}">'
                f'<rect x="{lx:.1f}" y="{ly:.1f}" width="{pill_w}" height="{pill_h}" rx="0" '
                f'fill="#ffffff" stroke="{pillar["color"]}" stroke-width="{2.2 if is_cur else 1.4}"/>'
                f'<rect x="{lx:.1f}" y="{ly:.1f}" width="4" height="{pill_h}" fill="{pillar["color"]}"/>'
                f'<text x="{lx + 16:.1f}" y="{ly + 23:.1f}" text-anchor="start">{escape(short_label)}</text>'
                f'<text class="atlas-leaf-arrow" x="{lx + pill_w - 14:.1f}" y="{ly + 23:.1f}" text-anchor="end" fill="{pillar["color"]}">→</text>'
                '</a>'
            )
            leaf_desc = '' if desc == pillar['summary'] else f'<span>{escape(desc)}</span>'
            leaf_links.append(
                f'<li><a href="{escape(href, quote=True)}"'
                f'{" aria-current=\"page\"" if is_cur else ""}>{escape(short_label)}</a>'
                f'{leaf_desc}</li>'
            )

        svg_nodes.append(
            f'<g class="atlas-pillar-node" tabindex="0" role="button" aria-pressed="false" '
            f'data-pillar="{pid}" data-pillar-toggle="{pid}" '
            f'data-node-title="{escape(pillar["label"], quote=True)}" '
            f'data-node-pillar="{escape(part_tag + pillar["short"], quote=True)}" '
            f'data-node-desc="{escape(pillar["summary"], quote=True)}" '
            f'data-node-href="{escape(hub_href, quote=True)}">'
            f'<rect x="{px - 104}" y="{py - 26}" width="208" height="52" rx="0" '
            f'fill="{pillar["soft"]}" stroke="{pillar["color"]}" stroke-width="2"/>'
            f'<text class="atlas-pillar-title" x="{px}" y="{py - 4}" text-anchor="middle" fill="#0a0a0a">{escape(pillar["short"])}</text>'
            f'<text class="atlas-pillar-count" x="{px}" y="{py + 15}" text-anchor="middle" fill="{pillar["color"]}">{escape(part_tag + chapter_label)}</text>'
            '</g>'
        )

        fallback_groups.append(
            f'<article class="atlas-pillar-card" data-pillar="{pid}" style="--pillar-accent:{pillar["color"]};--pillar-soft:{pillar["soft"]}">'
            f'<p class="atlas-card-eyebrow">{escape(part_tag + chapter_label)}</p>'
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
            f'data-node-pillar="Live Browser Lab" '
            f'data-node-desc="{escape(lab_desc, quote=True)}" '
            f'data-node-href="{escape(href, quote=True)}">'
            f'<rect x="{lx:.1f}" y="{lab_y - 20}" width="{lab_w}" height="40" rx="0" '
            f'fill="#ffffff" stroke="{lab_color}" stroke-width="1.8"/>'
            f'<rect x="{lx:.1f}" y="{lab_y - 20}" width="{lab_w}" height="3" fill="{lab_color}"/>'
            f'<text class="atlas-lab-title" x="{lx + lab_w / 2:.1f}" y="{lab_y + 4}" text-anchor="middle" fill="#0a0a0a">{escape(lab_title)} →</text>'
            '</a>'
        )

    # Center root node
    part_count = len(GITBOOK_PARTS)
    svg_nodes.append(
        f'<g class="atlas-root-node" data-node-title="Engineering notes" '
        f'data-node-pillar="{part_count} parts · {path_count} projects · {total_chapters} notes" '
        f'data-node-desc="Select any project to open its articles, or compare projects across shared engineering problems." '
        'data-node-link-label="Browse engineering notes →" '
        f'data-node-href="{escape(_resolve_href("blog.html", path_prefix), quote=True)}">'
        f'<rect x="{cx - 102}" y="{cy - 28}" width="204" height="56" rx="0" fill="#0a0a0a" stroke="#002fa7" stroke-width="2.5"/>'
        f'<text class="atlas-root-title" x="{cx}" y="{cy - 4}" text-anchor="middle" fill="#ffffff">ENGINEERING NOTES</text>'
        f'<text class="atlas-root-sub" x="{cx}" y="{cy + 14}" text-anchor="middle" fill="#e6edfa">{path_count} projects · {total_chapters} notes</text>'
        '</g>'
    )

    filter_pills = [
        '<button type="button" class="atlas-pill" data-atlas-filter="all" aria-pressed="true">All projects</button>'
    ]
    for pillar in PROJECT_PATHS:
        if pillar['id'] not in visible_ids:
            continue
        filter_pills.append(
            f'<button type="button" class="atlas-pill" data-atlas-filter="{pillar["id"]}" '
            f'style="--pill-accent:{pillar["color"]}" aria-pressed="false">{escape(pillar["short"])}</button>'
        )

    full_link = (
        f'<a class="atlas-full-link" href="{escape(_resolve_href("atlas.html", path_prefix), quote=True)}">Open project map →</a>'
        if compact else ''
    )

    relate_id = 'atlas-relationships'
    related_control = (
        f'<button type="button" class="atlas-ctrl-btn" data-atlas-cross aria-controls="{relate_id}" '
        'aria-pressed="false">Compare projects</button>'
    ) if related else ''
    related_list = (
        f'<ul class="atlas-relationships" id="{relate_id}" data-atlas-relationships '
        f'aria-label="Paired lessons from related projects" hidden>{"".join(related)}</ul>'
    ) if related else ''
    cards_block = '' if compact else f'<div class="atlas-pillar-grid">{"".join(fallback_groups)}</div>'

    heading_tag = 'h2' if compact else 'h1'
    heading_inner = 'Project map' if compact else f'Project <em class="brush-accent">map{BRUSH_UNDERLINE_SVG}</em>'
    return f'''<section class="atlas-stage{" is-compact" if compact else ""}" data-atlas-root aria-labelledby="atlas-stage-title">
<div class="atlas-head">
  <div>
    <{heading_tag} id="atlas-stage-title">{heading_inner}</{heading_tag}>
    <p class="atlas-subtitle">Choose a project to see its articles. Select Compare projects to explore two approaches side by side.</p>
  </div>
  <div class="atlas-head-actions">{full_link}</div>
</div>
<div class="atlas-toolbar" role="group" aria-label="Map controls">
  <div class="atlas-filter-group" role="group" aria-label="Choose a project">{"".join(filter_pills)}</div>
  <div class="atlas-zoom-group" role="group" aria-label="Graph display controls">
    {related_control}
    <button type="button" class="atlas-ctrl-btn" data-atlas-zoom="out" aria-label="Zoom out">-</button>
    <button type="button" class="atlas-ctrl-btn" data-atlas-zoom="reset">Reset</button>
    <button type="button" class="atlas-ctrl-btn" data-atlas-zoom="in" aria-label="Zoom in">+</button>
  </div>
</div>
<p class="atlas-compare-status" data-atlas-compare-status role="status" hidden></p>
<div class="atlas-canvas-wrap" data-atlas-viewport>
  <svg class="atlas-svg is-overview is-cross-hidden" data-atlas-mode="overview" data-overview-viewbox="0 0 1120 670" viewBox="0 0 1120 670" role="group" aria-label="Interactive project graph">
    <g class="atlas-pan-layer" data-atlas-layer>
      <g class="atlas-cross-layer">{"".join(svg_cross)}</g>
      <g class="atlas-edges-layer">{"".join(svg_edges)}</g>
      <g class="atlas-nodes-layer">{"".join(svg_nodes)}</g>
    </g>
  </svg>
</div>
<div class="atlas-preview-bar" data-atlas-preview aria-live="polite">
  <div class="atlas-preview-copy">
    <span class="atlas-preview-kicker" data-atlas-preview-kicker>{part_count} topics · {path_count} projects · {total_chapters} notes</span>
    <strong class="atlas-preview-title" data-atlas-preview-title>Choose a project or lab</strong>
    <p class="atlas-preview-desc" data-atlas-preview-desc></p>
  </div>
  <a class="atlas-preview-link" data-atlas-preview-link href="{escape(_resolve_href('blog.html', path_prefix), quote=True)}">Browse engineering notes →</a>
</div>
{related_list}
{cards_block}
</section>'''


def render_atlas_page(*, public_release=False, stylesheet_href='style.css',
                      demo_script_href='portfolio-demo.mjs', has_systems_lab=False, available_pages=None):
    """Render standalone dist/atlas.html with exact swiss-ikb Qingzhi header & full Mind-Map Atlas."""
    label = 'SYSTEM ATLAS' if public_release else 'LOCAL REVIEW'
    license_link = ' · <a href="SITE-LICENSE.txt">Site license</a>' if public_release else ''
    atlas_html = render_atlas_stage(
        path_prefix='',
        current_key='atlas',
        available_pages=available_pages,
        has_systems_lab=has_systems_lab,
        compact=False,
    )
    return f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="color-scheme" content="light"><meta name="theme-color" content="#fbfaf8">
<title>Project map — Zhentong Ye</title>
<meta name="description" content="Interactive map connecting 6 engineering topics, 13 projects, 51 notes, and live browser labs.">
{PAPER_BOOT_SCRIPT}
<link rel="stylesheet" href="{escape(stylesheet_href, quote=True)}"></head>
<body class="portfolio-page atlas-page">
<a class="skip-link" href="#main-content">Skip to content</a>
<header class="site-header portfolio-header">
<a class="wordmark" href="index.html">{BRAND_MARK_HTML}<span class="wordmark-text">ZHENTONG YE <span>/ {label}</span></span></a>
{render_main_navigation(current='map')}</header>
<main class="portfolio-main" id="main-content">
{atlas_html}
</main>
<footer class="portfolio-footer">© 2026 Zhentong Ye · <a href="https://github.com/1235357/1235357.github.io">Website source</a> · <a href="https://www.linkedin.com/in/tony-zhentong-ye/">LinkedIn</a>{license_link}<span>Engineering notes.</span></footer>
<script type="module" src="{escape(demo_script_href, quote=True)}"></script></body></html>'''
