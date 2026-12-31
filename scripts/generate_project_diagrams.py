"""Generate 26 advisor-grade Anyscale v6 Draw.io + SVG diagrams for portfolio projects and deep-dive blogs.

Includes:
  - 14 upgraded macro project architecture diagrams (with v5.9.1 parity and v6 semantic shapes)
  - 12 micro execution-trace / data-flow diagrams (1 paired micro trace per deep-dive tutorial)

Uses v6 `scripts/render_drawio_svg.py` primitives (`manualInput`, `trapezoid`, `swimlane`,
`stepBadge=1`, `curlyBracket`, `note`, 3D top-highlighted `cylinder3`, dual-fill
`multi-document` and `chunkStack`, `cloud`, `hexagon`, `process`, `rhombus`, `flexArrow`,
and architectural `_v5_card` chrome) and compiles ONLY the 26 owned project stems with
strict zero-overflow, zero-collision, and zero-leak verification.
"""
from __future__ import annotations

from dataclasses import dataclass
from html import escape
import math
from pathlib import Path
import re
import sys
import xml.etree.ElementTree as ET

SCRIPTS_DIR = Path(__file__).resolve().parent
REPO_ROOT = SCRIPTS_DIR.parent
FIGURES_DIR = REPO_ROOT / "figures"

if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import render_drawio_svg as renderer  # noqa: E402

PAPER_BG = "#fafaf8"
PANEL_IVORY = "#ffffff"
SOFT_SAND = "#f0f0ee"
INK = "#0a0a0a"
MUTED = "#0a0a0a"

# Luminous :3001 "晴纸" (swiss-ikb) 4-Accent Swiss Semantic Palette
PERIWINKLE = "#eef2ff"
PERIWINKLE_STROKE = "#4f46e5"
CYL_BLUE = "#e6edfa"
CYL_GREEN = "#f2f8e1"
CYL_AMBER = "#fbf6e1"
CYL_INDIGO = "#eef2ff"
STACK_AMBER = "#fee8de"
STACK_CREAM = "#fbf6e1"
STACK_BLUE = "#e6edfa"
NOTE_BG = "#fbf6e1"
NOTE_STROKE = "#7a5f00"
NOTE_GREEN_BG = "#f2f8e1"
NOTE_GREEN_STROKE = "#4a6400"

SWIM_BLUE = "#e6edfa"
SWIM_GREEN = "#f2f8e1"
SWIM_INDIGO = "#eef2ff"
SWIM_AMBER = "#fbf6e1"
SWIM_RED = "#fef2f2"
SWIM_SLATE = "#f0f0ee"

GREEN = "#4a6400"
GREEN_BG = "#f2f8e1"
BLUE = "#002fa7"
BLUE_BG = "#e6edfa"
INDIGO = "#4f46e5"
INDIGO_BG = "#eef2ff"
AMBER = "#7a5f00"
AMBER_BG = "#fbf6e1"
TERRACOTTA = "#ff6b35"
TERRACOTTA_BG = "#fee8de"
RED = "#b91c1c"
RED_BG = "#fef2f2"
BORDER_WARM = "#002fa7"

FONT_STACK = "Arial"
SVG_NS = {"svg": "http://www.w3.org/2000/svg"}


@dataclass(frozen=True)
class VertexSpec:
    id: str
    value: str
    style: str
    x: float
    y: float
    w: float
    h: float


@dataclass(frozen=True)
class EdgeSpec:
    id: str
    source: str | None
    target: str | None
    value: str
    style: str
    points: tuple[tuple[float, float], ...] = ()
    offset: tuple[float, float] | None = None


@dataclass(frozen=True)
class DiagramDoc:
    stem: str
    diagram_id: str
    title: str
    width: int
    height: int
    vertices: tuple[VertexSpec, ...]
    edges: tuple[EdgeSpec, ...]
    description: str = ""


def _xml_val(html_lite: str) -> str:
    return escape(html_lite, quote=True)


def _edge_el(spec: EdgeSpec) -> str:
    src = f' source="{escape(spec.source)}"' if spec.source else ""
    tgt = f' target="{escape(spec.target)}"' if spec.target else ""
    inner: list[str] = []
    if spec.offset is not None:
        inner.append(f'<mxPoint x="{spec.offset[0]:g}" y="{spec.offset[1]:g}" as="offset"/>')
    if spec.points:
        pts = "".join(f'<mxPoint x="{px:g}" y="{py:g}"/>' for px, py in spec.points)
        inner.append(f'<Array as="points">{pts}</Array>')
    geo = f'<mxGeometry relative="1" as="geometry">{"".join(inner)}</mxGeometry>' if inner else '<mxGeometry relative="1" as="geometry"/>'
    return f'        <mxCell id="{escape(spec.id)}"{src}{tgt} value="{_xml_val(spec.value)}" style="{escape(spec.style)}" edge="1" parent="1">{geo}</mxCell>'


def _vertex_el(spec: VertexSpec) -> str:
    return (
        f'        <mxCell id="{escape(spec.id)}" value="{_xml_val(spec.value)}" '
        f'style="{escape(spec.style)}" vertex="1" parent="1">'
        f'<mxGeometry x="{spec.x:g}" y="{spec.y:g}" width="{spec.w:g}" height="{spec.h:g}" as="geometry"/>'
        f"</mxCell>"
    )


def _fit_doc_to_1160(doc: DiagramDoc) -> DiagramDoc:
    """Proportionally fit oversized (>1160px) project diagrams onto a crisp 1160px Sunlit Paper canvas."""
    if doc.width <= 1160:
        return doc
    sx = 1160.0 / float(doc.width)
    sy = 1.06 if doc.height <= 700 else 1.0
    new_h = int(round(doc.height * sy / 10.0) * 10)
    scaled_verts: list[VertexSpec] = []
    for v in doc.vertices:
        is_cont = (
            v.id.startswith(("lane", "zone", "pool", "hdr", "ftr"))
            or v.id in ("panel", "tiers", "legend", "title", "sub")
            or "swimlane" in v.style
            or "text;" in v.style
            or v.style.startswith("text;")
            or "stepBadge=1" in v.style
            or "curlyBracket" in v.style
        )
        nx = v.x * sx
        nw = v.w * sx
        ny = v.y * sy
        nh = v.h * sy
        # Gently trim wide non-container cards around their center to preserve generous pill gutters
        if not is_cont and nw >= 150.0 and "shape=cloud" not in v.style and "rhombus" not in v.style:
            trim = min(14.0, nw * 0.06)
            nx += trim / 2.0
            nw -= trim
        scaled_verts.append(
            VertexSpec(
                id=v.id,
                value=v.value,
                style=v.style,
                x=round(nx, 1),
                y=round(ny, 1),
                w=round(nw, 1),
                h=round(nh, 1),
            )
        )
    scaled_e = tuple(
        EdgeSpec(
            id=e.id,
            source=e.source,
            target=e.target,
            value=e.value,
            style=e.style,
            points=tuple((round(px * sx, 1), round(py * sy, 1)) for px, py in e.points),
            offset=(round(e.offset[0] * sx, 1), round(e.offset[1] * sy, 1)) if e.offset is not None else None,
        )
        for e in doc.edges
    )
    return DiagramDoc(
        stem=doc.stem,
        diagram_id=doc.diagram_id,
        title=doc.title,
        width=1160,
        height=new_h,
        vertices=tuple(scaled_verts),
        edges=scaled_e,
        description=doc.description,
    )


def build_drawio_xml(doc: DiagramDoc) -> str:
    doc = _fit_doc_to_1160(doc)
    text_alternative = (
        f' diagramTitle="{escape(doc.title)}" diagramDescription="{escape(doc.description)}"'
        if doc.description else ""
    )
    lines = [
        '<mxfile host="app.diagrams.net" agent="generate_project_diagrams.py" version="24.7.17">',
        f'  <diagram id="{escape(doc.diagram_id)}" name="{escape(doc.title)}">',
        f'    <mxGraphModel dx="{doc.width}" dy="{doc.height}" grid="1" gridSize="10" page="1" pageScale="1" '
        f'pageWidth="{doc.width}" pageHeight="{doc.height}" shadow="0" background="{PAPER_BG}" canvasBorder="0"{text_alternative}>',
        "      <root>",
        '        <mxCell id="0"/>',
        '        <mxCell id="1" parent="0"/>',
    ]
    for v in doc.vertices:
        lines.append(_vertex_el(v))
    for e in doc.edges:
        lines.append(_edge_el(e))
    lines.extend(["      </root>", "    </mxGraphModel>", "  </diagram>", "</mxfile>"])
    xml_text = "\n".join(lines) + "\n"
    import upgrade_portfolio_drawio as upgrader

    upgraded = upgrader.upgrade_drawio_xml(xml_text, doc.stem)
    ET.fromstring(upgraded)
    return upgraded


def _hdr(title: str, subtitle: str, width: int = 1440) -> tuple[VertexSpec, VertexSpec]:
    w = width - 88
    return (
        VertexSpec(
            "hdr_title",
            title,
            f"text;html=1;fontFamily={FONT_STACK};fontColor={INK};fontSize=20;fontStyle=0;align=left;shadow=0;rounded=0;",
            44,
            14,
            w,
            30,
        ),
        VertexSpec(
            "hdr_sub",
            subtitle,
            f"text;html=1;fontFamily={FONT_STACK};fontColor={INK};fontSize=12;fontStyle=0;align=left;shadow=0;rounded=0;",
            44,
            44,
            w,
            24,
        ),
    )


def _legend(cid: str, html_text: str, y: float, width: int = 1440) -> VertexSpec:
    return VertexSpec(
        cid,
        html_text,
        f"text;html=1;fontFamily={FONT_STACK};fontColor={INK};fontSize=12;fontStyle=0;align=left;shadow=0;rounded=0;",
        44,
        y,
        width - 88,
        24,
    )


def _s_swimlane(
    hdr_fill: str = SWIM_BLUE,
    stroke: str = BLUE,
    body_fill: str = PANEL_IVORY,
    fsize: int = 12,
    start_size: int = 28,
    dashed: bool = False,
) -> str:
    dash = "dashed=1;dashPattern=8 4;" if dashed else ""
    return (
        f"shape=swimlane;startSize={start_size};rounded=0;container=1;{dash}"
        f"fillColor={hdr_fill};swimlaneFillColor={body_fill};strokeColor={stroke};strokeWidth=1.6;"
        f"verticalAlign=middle;align=left;fontFamily=Arial;fontSize={max(12, fsize)};fontStyle=0;fontColor={INK};shadow=0;"
    )


def _s_pool(
    stroke: str = GREEN,
    fill: str = PANEL_IVORY,
    fsize: int = 12,
    zone_pill: str | None = None,
    zone_pill_fill: str = "#ffffff",
) -> str:
    zpill = f"zonePill={zone_pill};zonePillFill={zone_pill_fill};zonePillColor={stroke};" if zone_pill else ""
    return (
        f"rounded=0;container=1;dashed=1;dashPattern=8 4;fillColor={fill};"
        f"strokeColor={stroke};strokeWidth=1.7;verticalAlign=top;align=left;spacingLeft=16;"
        f"spacingTop=8;fontFamily=Arial;fontSize={max(12, fsize)};fontStyle=0;fontColor={INK};shadow=0;{zpill}"
    )


def _s_box(
    fill: str = PANEL_IVORY,
    stroke: str = GREEN,
    fsize: int = 12,
    dashed: bool = False,
    *,
    accent_pos: str = "left",
    icon: str | None = None,
    badge: str | None = None,
    spec_chip: str | None = None,
) -> str:
    dash = "dashed=1;dashPattern=8 4;" if dashed else ""
    is_alert = stroke == RED or fill == RED_BG
    card_fill = RED_BG if is_alert else ("#ffffff" if fill in (PANEL_IVORY, BLUE_BG, GREEN_BG, INDIGO_BG, AMBER_BG, "#ffffff") else fill)
    card_border = RED if is_alert else stroke
    v5 = f"cardAccent={stroke};cardAccentPos={accent_pos};"
    if icon:
        v5 += f"icon={icon};"
    if badge:
        v5 += f"badge={badge};"
    if spec_chip:
        v5 += f"specChip={spec_chip};"
    return (
        f"rounded=0;fillColor={card_fill};strokeColor={card_border};strokeWidth=1.3;{dash}"
        f"fontFamily=Arial;fontSize={max(12, fsize)};fontStyle=0;fontColor={INK};align=center;verticalAlign=middle;shadow=0;{v5}"
    )


def _s_shape(extra: str, fill: str, stroke: str, fsize: int = 12, dashed: bool = False) -> str:
    dash = "dashed=1;dashPattern=8 4;" if dashed else ""
    return (
        f"{extra};rounded=0;fillColor={fill};strokeColor={stroke};strokeWidth=1.7;{dash}"
        f"fontFamily=Arial;fontSize={max(12, fsize)};fontStyle=0;fontColor={INK};align=center;verticalAlign=middle;shadow=0;"
    )


def _s_manual(
    fill: str = PERIWINKLE,
    stroke: str = PERIWINKLE_STROKE,
    direction: str = "east",
    size: int = 11,
    fsize: int = 12,
) -> str:
    return _s_shape(f"shape=manualInput;direction={direction};size={size}", fill, stroke, fsize)


def _s_trap(
    fill: str = PERIWINKLE,
    stroke: str = PERIWINKLE_STROKE,
    direction: str = "east",
    size: int = 13,
    fsize: int = 12,
) -> str:
    return _s_shape(f"shape=trapezoid;direction={direction};size={size}", fill, stroke, fsize)


def _s_cyl(fill: str = CYL_BLUE, stroke: str = PERIWINKLE_STROKE, size: int = 15, fsize: int = 12) -> str:
    return _s_shape(f"shape=cylinder3;size={size}", fill, stroke, fsize)


def _s_chunks(
    front_fill: str = STACK_AMBER,
    stroke: str = AMBER,
    stack_count: int = 4,
    front_count: int = 2,
    fsize: int = 12,
) -> str:
    return _s_shape(
        f"chunkStack=1;stackCount={stack_count};backFill=#ffffff;frontCount={front_count}",
        front_fill,
        stroke,
        fsize,
    )


def _s_docs(
    front_fill: str = STACK_CREAM,
    stroke: str = MUTED,
    stack_count: int = 4,
    front_count: int = 2,
    fsize: int = 12,
) -> str:
    return _s_shape(
        f"shape=mxgraph.flowchart.multi-document;docStack=1;stackCount={stack_count};backFill=#ffffff;frontCount={front_count}",
        front_fill,
        stroke,
        fsize,
    )


def _s_note(fill: str = NOTE_BG, stroke: str = NOTE_STROKE, fsize: int = 12) -> str:
    return (
        f"shape=note;rounded=0;fillColor={fill};strokeColor={stroke};strokeWidth=1.4;"
        f"fontFamily=Arial;fontSize={max(12, fsize)};fontStyle=0;fontColor={INK};align=left;verticalAlign=middle;shadow=0;"
    )


def _step_badge(cid: str, n: int | str, x: float, y: float, fill: str = "#f59e0b") -> VertexSpec:
    return VertexSpec(
        cid,
        str(n),
        f"stepBadge=1;rounded=0;fillColor={fill};strokeColor={INK};strokeWidth=1.6;"
        f"fontFamily=Arial;fontColor={INK};fontSize=12;fontStyle=0;align=center;verticalAlign=middle;shadow=0;",
        x,
        y,
        24,
        24,
    )


def _brace(cid: str, x: float, y: float, w: float, h: float, direction: str = "left", stroke: str = INK) -> VertexSpec:
    return VertexSpec(
        cid,
        "",
        f"shape=curlyBracket;rounded=0;direction={direction};fillColor=none;strokeColor={stroke};strokeWidth=2.2;fontFamily=Arial;fontSize=12;fontStyle=0;shadow=0;",
        x,
        y,
        w,
        h,
    )


def _s_edge(
    stroke: str = GREEN,
    width: float = 2.0,
    ex: float = 1.0,
    ey: float = 0.5,
    nx: float = 0.0,
    ny: float = 0.5,
    dashed: bool = False,
    start_arrow: str = "none",
    end_arrow: str = "classic",
    fsize: int = 12,
    plain: bool = False,
) -> str:
    dash = "dashed=1;dashPattern=8 4;" if dashed else ""
    pl = "plainEdgeLabel=1;labelBackgroundColor=none;" if plain else ""
    return (
        f"edgeStyle=orthogonalEdgeStyle;rounded=0;curved=0;strokeColor={stroke};strokeWidth={width:g};"
        f"startArrow={start_arrow};endArrow={end_arrow};{dash}fontFamily=Arial;fontSize={max(12, fsize)};"
        f"fontStyle=0;fontColor={INK};shadow=0;"
        f"exitX={ex:g};exitY={ey:g};entryX={nx:g};entryY={ny:g};{pl}"
    )


def _badge(n: int, color: str = GREEN) -> str:
    return f'<font color="{color}">[{n:02d}]</font>'


def _v5_card(
    cid: str,
    x: float,
    y: float,
    w: float,
    h: float,
    title: str,
    subtitle: str,
    *,
    accent: str = BLUE,
    accent_pos: str = "top",
    icon: str | None = None,
    badge: str | None = None,
    spec_chip: str | None = None,
    dashed: bool = False,
    alert: bool = False,
    fsize: int = 13,
) -> VertexSpec:
    eff_accent = RED if alert else accent
    sub_html = "<br>".join(f'<font color="{INK}">{escape(line)}</font>' for line in subtitle.split("\n"))
    val = f'<font color="{eff_accent}">{escape(title)}</font><br>{sub_html}' if subtitle else f'<font color="{eff_accent}">{escape(title)}</font>'
    fill = RED_BG if alert else "#ffffff"
    border = RED if alert else eff_accent
    dash = "dashed=1;dashPattern=8 4;" if dashed else ""
    extra = f"cardAccent={eff_accent};cardAccentPos={accent_pos};"
    if icon:
        extra += f"icon={icon};"
    if badge:
        extra += f"badge={badge};"
    if spec_chip:
        extra += f"specChip={spec_chip};"
    return VertexSpec(
        cid,
        val,
        f"rounded=0;fillColor={fill};strokeColor={border};strokeWidth=1.3;{dash}"
        f"fontFamily=Arial;fontSize={max(12, fsize)};fontStyle=0;fontColor={INK};align=center;verticalAlign=middle;shadow=0;{extra}",
        x,
        y,
        w,
        h,
    )


# ===========================================================================
# PART A — 14 UPGRADED MACRO PROJECT ARCHITECTURE DIAGRAMS (v6 + v5.9.1)
# ===========================================================================

# 1. WeFlow-Harness v6.3.0 Macro Architecture
def build_weflow_harness() -> DiagramDoc:
    h1, h2 = _hdr(
        "WeFlow-Harness v6.5.0 — Scope Matrix, 4-Tier SQL RBAC & 5-Stage Browser Lab",
        "Zero-import edge adapters feed fail-closed SQLite WAL+FTS5 RBAC pre-filtering, hybrid RRF, 34->11 MCP pruning & AST gates.",
    )
    vertices = (
        h1,
        h2,
        VertexSpec(
            "zone_runtime",
            "Hub Orchestrator, Pre-Scoring SQL RBAC & Tool Pruner (weflow/)",
            _s_swimlane(SWIM_BLUE, BLUE, PANEL_IVORY, 12),
            44,
            78,
            1352,
            352,
        ),
        VertexSpec(
            "pool_lab",
            "[06] 5-Stage Parity Browser Lab (weflow_site/ — Zero-Dependency ES Modules)",
            _s_swimlane(SWIM_GREEN, GREEN, PANEL_IVORY, 12),
            44,
            458,
            1352,
            234,
        ),
        _step_badge("sb_w1", 1, 56, 114),
        VertexSpec(
            "n1_edges",
            f"<b>{_badge(1, BLUE)} Zero-Import Edges</b><br><i>edge_heartbeat · wechat</i><br>&lt;85 sys.modules lazy",
            _s_shape("shape=cloud", BLUE_BG, BLUE, 11),
            84,
            118,
            228,
            114,
        ),
        VertexSpec(
            "g_scope",
            "<b>Scope Matrix</b><br><i>2-way opt-in</i>",
            _s_shape("rhombus", AMBER_BG, AMBER, 12),
            386,
            118,
            196,
            112,
        ),
        VertexSpec(
            "n_deny",
            "<b>Fail-Closed Drop</b><br><i>unscoped / unsafe</i>",
            _s_shape("ellipse", RED_BG, RED, 11, dashed=True),
            174,
            310,
            212,
            84,
        ),
        _step_badge("sb_w2", 2, 636, 114),
        VertexSpec(
            "n2_ledger",
            f"<b>{_badge(2, INDIGO)} Scope &amp; Ledger</b><br><i>LosslessContextLedger</i><br>event replay lock",
            _s_docs(STACK_BLUE, INDIGO, 4, 2, 11),
            664,
            118,
            224,
            112,
        ),
        _step_badge("sb_w3", 3, 944, 114),
        VertexSpec(
            "n3_db",
            f"<b>{_badge(3)} 4-Tier SQL RBAC</b><br><i>SQLite WAL + FTS5</i><br>WHERE domain IN (...)",
            _s_cyl(CYL_GREEN, GREEN, 15, 11),
            972,
            112,
            226,
            124,
        ),
        VertexSpec(
            "n_note_w",
            "<b>Provenance Rank</b><br><code>user_fact: 3</code><br><code>verified: 2</code><br><code>ai_cand: 1</code>",
            _s_note(NOTE_BG, NOTE_STROKE, 11),
            1222,
            118,
            154,
            106,
        ),
        _step_badge("sb_w4", 4, 1084, 294),
        VertexSpec(
            "n4_rrf",
            f"<b>{_badge(4)} Hybrid RRF Scorer</b><br><i>BM25 + Dense (k=60)</i><br>PROVENANCE_RANK lock",
            _s_manual(PERIWINKLE, PERIWINKLE_STROKE, "west", 11, 11),
            1114,
            296,
            256,
            104,
        ),
        _step_badge("sb_w5", 5, 766, 294),
        VertexSpec(
            "n5_mcp",
            f"<b>{_badge(5, BLUE)} RoleToolPruner</b><br><i>34 -> 11 pure-read MCP</i><br>git_pool worktree slice",
            _s_trap(PERIWINKLE, BLUE, "west", 13, 11),
            796,
            296,
            246,
            104,
        ),
        VertexSpec(
            "g_ast",
            "<b>AST Guard</b><br><i>import + secret</i>",
            _s_shape("rhombus", AMBER_BG, AMBER, 12),
            496,
            292,
            198,
            112,
        ),
        VertexSpec("ba_lab", "", _s_shape("blockArrow=down", CYL_GREEN, GREEN, 10), 902, 412, 34, 42),
        VertexSpec("lab_1", "<b>Stage 1 · Scope</b><br><i>2-way matrix check</i>", _s_shape("shape=process;size=10", "#ffffff", GREEN, 11), 72, 524, 222, 126),
        VertexSpec("lab_2", "<b>Stage 2 · RBAC</b><br><i>4-tier SQL pre-filter</i>", _s_manual(PERIWINKLE, PERIWINKLE_STROKE, "east", 10, 11), 340, 524, 222, 126),
        VertexSpec("lab_3", "<b>Stage 3 · Ledger</b><br><i>lossless context replay</i>", _s_docs(STACK_BLUE, INDIGO, 4, 2, 11), 608, 524, 222, 126),
        VertexSpec("lab_4", "<b>Stage 4 · Pruner</b><br><i>34 -> 11 tool projection</i>", _s_trap(PERIWINKLE, BLUE, "east", 12, 11), 876, 524, 222, 126),
        VertexSpec("lab_5", "<b>Stage 5 · Growth</b><br><i>verified parity green</i>", _s_chunks(STACK_AMBER, AMBER, 4, 2, 11), 1144, 524, 222, 126),
        _legend(
            "ftr_legend",
            "<b>Legend:</b> Solid arrows = scoped runtime flow · Red dashed = fail-closed denial · Bottom swimlane = 5-stage browser verification parity lab.",
            712,
        ),
    )
    edges = (
        EdgeSpec("e1", "n1_edges", "g_scope", "scan", _s_edge(BLUE, 2.2, 1.0, 0.5, 0.0, 0.5)),
        EdgeSpec("e2", "g_scope", "n2_ledger", "allowed", _s_edge(GREEN, 2.2, 1.0, 0.5, 0.0, 0.5)),
        EdgeSpec("e2_drop", "g_scope", "n_deny", "denied", _s_edge(RED, 2.0, 0.5, 1.0, 0.5, 0.0, dashed=True), ((484, 266), (280, 266))),
        EdgeSpec("e3", "n2_ledger", "n3_db", "FTS5 WAL", _s_edge(INDIGO, 2.2, 1.0, 0.5, 0.0, 0.5)),
        EdgeSpec("e4", "n3_db", "n4_rrf", "scoped rows", _s_edge(GREEN, 2.2, 0.5, 1.0, 0.25, 0.0), ((1085, 266), (1178, 266))),
        EdgeSpec("e5", "n4_rrf", "n5_mcp", "top-k", _s_edge(GREEN, 2.2, 0.0, 0.5, 1.0, 0.5)),
        EdgeSpec("e6", "n5_mcp", "g_ast", "pre-exec", _s_edge(BLUE, 2.2, 0.0, 0.5, 1.0, 0.5)),
        EdgeSpec("e7_block", "g_ast", "n_deny", "unsafe", _s_edge(RED, 2.0, 0.0, 0.5, 1.0, 0.5, dashed=True)),
        EdgeSpec("l1", "lab_1", "lab_2", "", _s_edge(GREEN, 1.8, 1.0, 0.5, 0.0, 0.5)),
        EdgeSpec("l2", "lab_2", "lab_3", "", _s_edge(BLUE, 1.8, 1.0, 0.5, 0.0, 0.5)),
        EdgeSpec("l3", "lab_3", "lab_4", "", _s_edge(INDIGO, 1.8, 1.0, 0.5, 0.0, 0.5)),
        EdgeSpec("l4", "lab_4", "lab_5", "", _s_edge(GREEN, 1.8, 1.0, 0.5, 0.0, 0.5)),
    )
    return DiagramDoc("weflow-harness-architecture", "weflow-harness-architecture", "WeFlow-Harness v6.5.0 Architecture", 1440, 760, vertices, edges)


# 2. OSEF Evidence Fusion Macro Architecture
def build_osef_evidence() -> DiagramDoc:
    h1, h2 = _hdr(
        "OSEF (arXiv v3) — Evidence-to-Plan Conditioning & Compatible-Mass Decoding",
        "Matched dev-data comparisons across NIV, CrossTask & COIN: 11 video sources, 14 settings across 9 planner families.",
    )
    vertices = (
        h1,
        h2,
        VertexSpec("zone_base", "Flat Single-Clip Baseline (No Overlap Pooling — Splits Vote Mass)", _s_swimlane(SWIM_RED, RED, RED_BG, 11), 44, 82, 910, 108),
        VertexSpec("zone_osef", "OSEF Evidence-to-Plan Adapter & Compatible-Mass Pooling (arXiv:2607.29401v3)", _s_swimlane(SWIM_GREEN, GREEN, PANEL_IVORY, 12), 44, 206, 910, 494),
        VertexSpec("pool_windows", "Candidate Interval Compatibility Lattice (Same Video + Same Plan + IoU >= tau)", _s_pool(BLUE, BLUE_BG, 11), 64, 430, 504, 140),
        VertexSpec("zone_audit", "11-Source Benchmark & Single-Reference Diagnostic", _s_swimlane(SWIM_INDIGO, INDIGO, PANEL_IVORY, 12), 986, 82, 410, 618),
        VertexSpec("bq", "<b>Start &amp; Goal Text</b><br><i>initial + goal states</i>", _s_box(PANEL_IVORY, RED, 11), 64, 122, 192, 54),
        VertexSpec("bf", "<b>Single-Clip Selection</b><br><i>no overlap pooling</i>", _s_box(PANEL_IVORY, RED, 11), 356, 122, 224, 54),
        VertexSpec("bo", "<b>Winner-Take-All Span</b>", _s_shape("ellipse", "#ffffff", RED, 11, dashed=True), 690, 120, 240, 58),
        _step_badge("sb_o1", 1, 64, 244),
        VertexSpec(
            "o1_query",
            f"<b>{_badge(1, BLUE)} Start &amp; Goal Query</b><br><i>Conditioned state spec</i><br>candidate video pool",
            _s_docs(STACK_BLUE, BLUE, 3, 2, 11),
            96,
            258,
            198,
            104,
        ),
        _step_badge("sb_o2", 2, 344, 244),
        VertexSpec(
            "o2_lattice",
            f"<b>{_badge(2)} Candidate Intervals</b><br><i>Same-video temporal spans</i><br>(video, [t_s, t_e], IoU)",
            _s_chunks(STACK_AMBER, AMBER, 5, 3, 11),
            374,
            258,
            224,
            104,
        ),
        VertexSpec("ba_win", "", _s_shape("blockArrow=down", CYL_BLUE, BLUE, 10), 468, 372, 34, 48),
        VertexSpec("pw1", "<b>Per-Interval Plan</b><br><i>ordered action seq</i>", _s_box(PANEL_IVORY, BLUE, 10), 80, 472, 144, 82),
        VertexSpec("pw2", "<b>Overlap IoU Gate</b><br><i>IoU &gt;= tau_overlap</i>", _s_box(PANEL_IVORY, BLUE, 10), 244, 472, 144, 82),
        VertexSpec("pw3", "<b>Same Sequence</b><br><i>identical full plan</i>", _s_box(PANEL_IVORY, BLUE, 10), 408, 472, 144, 82),
        _step_badge("sb_o3", 3, 660, 244),
        VertexSpec(
            "o3_adapter",
            f"<b>{_badge(3)} Evidence-to-Plan</b><br><i>Per-interval conditional</i><br>plan decoder P(pi, h | q)",
            _s_manual(PERIWINKLE, PERIWINKLE_STROKE, "east", 11, 11),
            690,
            258,
            242,
            104,
        ),
        _step_badge("sb_o4", 4, 660, 424),
        VertexSpec(
            "o4_pool",
            f"<b>{_badge(4, BLUE)} Compatible-Mass</b><br><i>Sum overlapping plan mass</i><br>+2.40 to +6.79 pp (v3)",
            _s_trap(PERIWINKLE, BLUE, "east", 13, 11),
            690,
            430,
            242,
            106,
        ),
        VertexSpec("o_note", "<b>Zero Retraining</b><br>Inference-only mass<br>pooling over <code>compat(h)</code>", _s_note(NOTE_GREEN_BG, NOTE_GREEN_STROKE, 11), 80, 594, 240, 82),
        VertexSpec("o_verdict", "<b>Joint Plan + Interval</b><br><i>matched dev comparisons</i>", _s_shape("ellipse", GREEN_BG, GREEN, 11), 698, 596, 224, 82),
        VertexSpec(
            "o5_suite",
            f"<b>{_badge(5, INDIGO)} 11 Video Sources</b><br><i>NIV · CrossTask · COIN</i><br>14 settings · 9 planners",
            _s_cyl(CYL_INDIGO, INDIGO, 16, 11),
            1042,
            134,
            298,
            126,
        ),
        VertexSpec("o_gate", "<b>Single Ref?</b><br><i>video + plan + IoU</i>", _s_shape("rhombus", AMBER_BG, AMBER, 12), 1070, 316, 242, 120),
        VertexSpec(
            "o6_causal",
            f"<b>{_badge(6, INDIGO)} NIV Ref Diagnostic</b><br><i>16-bin (+2.40 pp) vs Orig (-3.10 pp)</i><br>predictions held strictly fixed",
            _s_note(NOTE_BG, NOTE_STROKE, 11),
            1022,
            508,
            338,
            122,
        ),
        _legend(
            "ftr_legend",
            "<b>Legend:</b> Top red swimlane = unpooled baseline · Periwinkle trapezoids = conditional adapter &amp; mass pooler · Right swimlane = single-reference audit.",
            716,
        ),
    )
    edges = (
        EdgeSpec("be1", "bq", "bf", "raw rank", _s_edge(RED, 1.8, 1.0, 0.5, 0.0, 0.5, dashed=True)),
        EdgeSpec("be2", "bf", "bo", "no pooling", _s_edge(RED, 1.8, 1.0, 0.5, 0.0, 0.5, dashed=True)),
        EdgeSpec("oe1", "o1_query", "o2_lattice", "query", _s_edge(BLUE, 2.2, 1.0, 0.5, 0.0, 0.5)),
        EdgeSpec("oe2", "o2_lattice", "o3_adapter", "spans", _s_edge(GREEN, 2.2, 1.0, 0.5, 0.0, 0.5)),
        EdgeSpec("oe3", "pw3", "o4_pool", "compat", _s_edge(BLUE, 2.2, 1.0, 0.5, 0.0, 0.5), ((626, 513), (626, 483))),
        EdgeSpec("oe4", "o3_adapter", "o4_pool", "posteriors", _s_edge(GREEN, 2.2, 0.5, 1.0, 0.5, 0.0)),
        EdgeSpec("oe5", "o4_pool", "o_verdict", "argmax", _s_edge(GREEN, 2.2, 0.5, 1.0, 0.5, 0.0)),
        EdgeSpec("oe_suite", "o5_suite", "o_gate", "14 settings", _s_edge(INDIGO, 2.0, 0.5, 1.0, 0.5, 0.0)),
        EdgeSpec("oe_aud", "o_gate", "o6_causal", "ref shift", _s_edge(INDIGO, 2.0, 0.5, 1.0, 0.5, 0.0)),
        EdgeSpec("oe_cross", "o_verdict", "o_gate", "joint eval", _s_edge(INDIGO, 2.2, 1.0, 0.5, 0.0, 0.5), ((968, 637), (968, 376))),
    )
    return DiagramDoc("osef-evidence-fusion", "osef-evidence-fusion", "OSEF Temporal Evidence Fusion", 1440, 760, vertices, edges)


# 3. These two small examples share a palette, not a deployment.
def _trace_text(cid: str, label: str, x: int, y: int, w: int, h: int,
                size: int = 24, color: str = INK, align: str = "left") -> VertexSpec:
    style = (
        "text;html=1;strokeColor=none;fillColor=none;verticalAlign=middle;spacing=0;"
        f"align={align};fontFamily=Arial;fontSize={size};fontColor={color};"
    )
    return VertexSpec(cid, label, style, x, y, w, h)


def _trace_box(cid: str, label: str, x: int, y: int, w: int, h: int,
               color: str = BLUE, fill: str = "#ebf0fc", size: int = 25) -> VertexSpec:
    style = (
        "rounded=0;html=1;whiteSpace=wrap;align=center;verticalAlign=middle;"
        "sketch=1;fillStyle=solid;hachureGap=0;strokeWidth=1.8;spacing=6;"
        f"strokeColor={color};fillColor={fill};fontFamily=Arial;fontSize={size};fontColor={color};"
    )
    return VertexSpec(cid, label, style, x, y, w, h)


def _trace_arrow(source: str, target: str) -> EdgeSpec:
    return EdgeSpec(f"{source}_to_{target}", source, target, "", _s_edge(INK, 1.8))


def build_heterogeneous_control_plane() -> DiagramDoc:
    stem = "heterogeneous-inference-control-plane"
    title = "Which weights did r7 use?"
    description = (
        "Strata example. The route for r7 points to worker B, load 12. "
        "The new weights in Q5 format match the release. Load 11 would point to old weights "
        "in the same format. The request waits for a slot before B reads the prompt."
    )
    vertices = (
        _trace_text("title", title, 24, 14, 462, 50, 34),
        _trace_text("hdr_example", "Strata example", 503, 18, 182, 44, 24, BLUE, "center"),
        _trace_text("sub", "The release calls for new weights in Q5 format.", 24, 66, 652, 38, 25),
        _trace_text("route_heading", "Route for r7", 24, 120, 184, 40, 24, INK, "center"),
        _trace_text("record_heading", "Load record", 252, 120, 196, 40, 24, INK, "center"),
        _trace_text("check_heading", "Release check", 492, 120, 184, 40, 24, INK, "center"),
        _trace_box("route", "Worker B<br>load 12", 24, 165, 184, 84),
        _trace_box("record", "New weights<br>Q5", 252, 165, 196, 84, INK, "#ffffff"),
        _trace_box("match", "Match", 492, 165, 184, 84, "#155e4a", "#eef6f3", 29),
        _trace_text("change", "What if the route showed load 11?", 24, 262, 652, 42, 25),
        _trace_box("other_route", "Worker B<br>load 11", 24, 310, 184, 84),
        _trace_box("old_record", "Old weights<br>Q5", 252, 310, 196, 84, INK, "#ffffff"),
        _trace_box("mismatch", "Mismatch", 492, 310, 184, 84, "#9e3b28", "#faf1ef", 29),
        _trace_text("wait_heading", "When does the wait end?", 24, 410, 652, 42, 27),
        _trace_text("arrival", "r7 arrives", 24, 456, 135, 60, 25, INK, "center"),
        _trace_box("queue", "Waits for a slot", 207, 456, 200, 60, "#7d5612", "#f8f4ea", 24),
        _trace_text("read", "B starts reading", 455, 456, 221, 60, 24, INK, "center"),
    )
    edges = (
        _trace_arrow("route", "record"), _trace_arrow("record", "match"),
        _trace_arrow("other_route", "old_record"), _trace_arrow("old_record", "mismatch"),
        _trace_arrow("arrival", "queue"), _trace_arrow("queue", "read"),
    )
    return DiagramDoc(stem, stem, title, 700, 538, vertices, edges, description)


# 4. Debate Engine + ReviewReceipt Macro Architecture
def build_debate_engine() -> DiagramDoc:
    h1, h2 = _hdr(
        "DebateEngine v0.2.0 & ReviewReceipt — Adversarial Critique + Blind /blind Room",
        "Typed Pydantic v2 claims spawn parallel critics + rotating Devil's Advocate before identity stripping emits SARIF 2.1.0 & blind pairs.",
    )
    vertices = (
        h1,
        h2,
        VertexSpec("zone_debate", "Multi-Round Adversarial Debate Orchestrator (debate_engine/)", _s_swimlane(SWIM_BLUE, BLUE, PANEL_IVORY, 12), 44, 84, 836, 616),
        VertexSpec("pool_critiques", "[02] Parallel Critic & Devil's Advocate Pool (DebateOrchestrator)", _s_pool(GREEN, SOFT_SAND, 11), 68, 280, 788, 152),
        VertexSpec("zone_blind", "Order-Masked /blind Peer Review (reviewreceipt-deepspace)", _s_swimlane(SWIM_GREEN, GREEN, PANEL_IVORY, 12), 924, 84, 472, 616),
        _step_badge("sb_d1", 1, 268, 128),
        VertexSpec(
            "d1_schema",
            f"<b>{_badge(1, BLUE)} Pydantic v2 ClaimSchema</b><br><i>TaskType · target_area · evidence</i><br>severity enum validation",
            _s_docs(STACK_BLUE, BLUE, 3, 2, 11),
            306,
            126,
            312,
            94,
        ),
        VertexSpec("ba_debate", "", _s_shape("blockArrow=down", CYL_GREEN, GREEN, 10), 444, 226, 36, 46),
        VertexSpec("dc_pro", "<b>Proponent Critic</b><br><i>initial proposal + spans</i>", _s_manual(PERIWINKLE, BLUE, "east", 10, 11), 90, 326, 222, 88),
        VertexSpec("dc_skep", "<b>Devil's Advocate</b><br><i>mandatory counter-case</i>", _s_manual(RED_BG, RED, "east", 10, 11), 351, 326, 222, 88),
        VertexSpec("dc_aud", "<b>Quorum &amp; CIS</b><br><i>7 conformity metrics</i>", _s_manual(GREEN_BG, GREEN, "east", 10, 11), 612, 326, 222, 88),
        _step_badge("sb_d3", 3, 56, 494),
        VertexSpec(
            "d3_strip",
            f"<b>{_badge(3, INDIGO)} Identity Strip &amp; Dissent</b><br><i>anonymize_critiques()</i><br>preserves minority_opinions[]",
            _s_trap(PERIWINKLE, INDIGO, "east", 13, 11),
            88,
            524,
            316,
            112,
        ),
        _step_badge("sb_d4", 4, 478, 494),
        VertexSpec(
            "d4_sarif",
            f"<b>{_badge(4, BLUE)} CI SARIF 2.1.0 &amp; CIS</b><br><i>output/sarif.py · eval/metrics.py</i><br>GitHub Code Scanning alerts",
            _s_chunks(STACK_AMBER, AMBER, 4, 2, 11),
            510,
            524,
            320,
            112,
        ),
        _step_badge("sb_d5", 5, 942, 128),
        VertexSpec(
            "d5_blind",
            f"<b>{_badge(5)} Order-Masked /blind</b><br><i>Room: order1 !== order2</i><br>complementary A/B slot swap",
            _s_chunks(STACK_CREAM, GREEN, 4, 2, 11),
            974,
            132,
            372,
            110,
        ),
        VertexSpec("d_lock", "<b>Dual Ballot Lock?</b><br><i>ballots.length === 2</i>", _s_shape("rhombus", AMBER_BG, AMBER, 12), 1026, 316, 268, 122),
        VertexSpec(
            "d6_receipt",
            f"<b>{_badge(6)} Receipt Store</b><br><i>submitBlindVote()</i><br>syncBlindReceipt() SHA-256",
            _s_cyl(CYL_GREEN, GREEN, 16, 11),
            954,
            512,
            234,
            134,
        ),
        VertexSpec("d_verdict", "<b>Canonical Receipt</b><br><i>unmasked tally</i>", _s_note(NOTE_GREEN_BG, NOTE_GREEN_STROKE, 11), 1220, 532, 158, 94),
        _legend(
            "ftr_legend",
            "<b>Legend:</b> Left swimlane = adversarial multi-round debate, CIS &amp; SARIF 2.1.0 · Right swimlane = order-masked blind vote &amp; SHA-256 receipt.",
            716,
        ),
    )
    edges = (
        EdgeSpec("de_strip", "dc_pro", "d3_strip", "rounds", _s_edge(INDIGO, 2.2, 0.5, 1.0, 0.35, 0.0), ((201, 474), (198, 474)), (0, 8)),
        EdgeSpec("de_skep", "dc_skep", "d3_strip", "", _s_edge(RED, 1.6, 0.5, 1.0, 0.65, 0.0, dashed=True), ((462, 464), (294, 464))),
        EdgeSpec("de_aud", "dc_aud", "d3_strip", "", _s_edge(GREEN, 1.6, 0.5, 1.0, 0.85, 0.0), ((723, 454), (356, 454))),
        EdgeSpec("de_sarif", "d3_strip", "d4_sarif", "findings", _s_edge(BLUE, 2.2, 1.0, 0.5, 0.0, 0.5)),
        EdgeSpec("de_cross", "d4_sarif", "d5_blind", "blind pairs", _s_edge(GREEN, 2.2, 1.0, 0.5, 0.0, 0.5), ((902, 580), (902, 187))),
        EdgeSpec("de_vote", "d5_blind", "d_lock", "submit vote", _s_edge(GREEN, 2.0, 0.5, 1.0, 0.5, 0.0)),
        EdgeSpec("de_store", "d_lock", "d6_receipt", "commit", _s_edge(GREEN, 2.0, 0.5, 1.0, 0.5, 0.0), ((1160, 468), (1071, 468))),
        EdgeSpec("de_ok", "d6_receipt", "d_verdict", "", _s_edge(GREEN, 2.0, 1.0, 0.5, 0.0, 0.5)),
    )
    return DiagramDoc("debate-engine-architecture", "debate-engine-architecture", "DebateEngine v0.2.0 and ReviewReceipt Architecture", 1440, 760, vertices, edges)


# 5. Agent Continue v5.9.1 System Architecture (3-Swimlane + Unified Security Gate)
def build_agent_continue_system() -> DiagramDoc:
    h1, h2 = _hdr(
        "Agent Continue v5.9.1 — End-to-End L1–L6 Architecture & Unified Security Gate",
        "MV3 + Gemini gem-banner guard, targeted /readyz probes, 18 core + 8 UIA tools (26), Workers default, and bounded /ext/self-test.",
    )
    vertices = (
        h1,
        h2,
        VertexSpec("laneA", "", _s_pool(BORDER_WARM, PANEL_IVORY, 11).replace("dashed=1;dashPattern=8 4;", ""), 36, 78, 804, 130),
        VertexSpec("laneA_lbl", "Browser MV3", f"horizontal=0;rounded=1;arcSize=6;fillColor={GREEN};strokeColor={GREEN};fontColor=#ffffff;fontSize=12;fontStyle=1;", 36, 78, 32, 130),
        VertexSpec("laneB", "", _s_pool(BORDER_WARM, PANEL_IVORY, 11).replace("dashed=1;dashPattern=8 4;", ""), 36, 232, 804, 286),
        VertexSpec("laneB_lbl", "Windows Host", f"horizontal=0;rounded=1;arcSize=6;fillColor={BLUE};strokeColor={BLUE};fontColor=#ffffff;fontSize=12;fontStyle=1;", 36, 232, 32, 286),
        VertexSpec("laneC", "", _s_pool(BORDER_WARM, PANEL_IVORY, 11).replace("dashed=1;dashPattern=8 4;", ""), 36, 540, 804, 162),
        VertexSpec("laneC_lbl", "Cloud & SSH", f"horizontal=0;rounded=1;arcSize=6;fillColor={AMBER};strokeColor={AMBER};fontColor=#ffffff;fontSize=12;fontStyle=1;", 36, 540, 32, 162),
        VertexSpec("zone_security", "[4] mcp-security.mjs — Unified v5.9.1 Tool Gate (HTTP + Stdio)", _s_swimlane(SWIM_SLATE, INK, SOFT_SAND, 12), 866, 78, 538, 624),
        VertexSpec("ac_tabs", "<b>AI Web Tabs</b><br><i>ChatGPT · Your Dot</i><br>Gemini · Claude", _s_shape("shape=cloud", GREEN_BG, GREEN, 11), 84, 92, 218, 102),
        VertexSpec(
            "ac_1",
            "<b>[1] MV3 Scheduler &amp; Gemini Guard</b><br><i>background.js · content.js · adapter.js</i><br>paired Deny+Allow gem-banner guard",
            _s_manual(PERIWINKLE, PERIWINKLE_STROKE, "east", 10, 11),
            396,
            92,
            420,
            102,
        ),
        VertexSpec(
            "ac_2",
            "<b>[2] L2/L4 Loopback &amp; Reboot Ladder</b><br><i>/readyz vs /ext/status (39140..39150)</i><br>bounded &lt;5s /ext/self-test (401/404/423)",
            _s_shape("shape=process;size=12", BLUE_BG, BLUE, 11),
            84,
            252,
            462,
            98,
        ),
        VertexSpec(
            "ac_5",
            "<b>[5] 26-Tool Windows MCP Host</b><br><i>18 Core Shell · File · PTY · SSH Tools</i><br>+ 8 Toggleable Computer Use UIA Tools",
            _s_chunks(STACK_AMBER, INDIGO, 4, 2, 11),
            84,
            392,
            364,
            108,
        ),
        VertexSpec("ac_dpapi", "<b>DPAPI &amp; Audit</b><br><i>ProtectedData</i><br>audit.jsonl", _s_cyl(CYL_AMBER, AMBER, 14, 11), 482, 384, 190, 122),
        VertexSpec(
            "ac_3",
            "<b>[3] Workers Default &amp; Dual Ingress</b><br><i>cloudflare-worker · Tunnel v0.0.22</i><br>OAuth 2.1 DCR · 198.18 Fake-IP check",
            _s_shape("shape=cloud", BLUE_BG, BLUE, 11),
            84,
            560,
            344,
            122,
        ),
        VertexSpec(
            "ac_6",
            "<b>[6] OpenSSH Jump-Host</b><br><i>ssh_exec · research_ssh</i><br>private GPU via ~/.ssh/config",
            _s_trap(PERIWINKLE, AMBER, "east", 12, 11),
            516,
            566,
            302,
            110,
        ),
        VertexSpec("p_start", "<b>tools/list</b> · <b>tools/call</b>", _s_shape("ellipse", GREEN_BG, GREEN, 13), 976, 122, 300, 48),
        VertexSpec("p_d1", "<b>Kill Switch Gate</b><br><i>paused == true?</i>", _s_shape("rhombus", BLUE_BG, BLUE, 11), 906, 196, 286, 96),
        VertexSpec("p_d2", "<b>Computer Use Consent</b><br><i>UIA tools disabled?</i>", _s_shape("rhombus", BLUE_BG, BLUE, 11), 906, 328, 286, 96),
        VertexSpec("p_d3", "<b>Path &amp; Shell Guard</b><br><i>.ssh · workspace check</i>", _s_shape("rhombus", BLUE_BG, BLUE, 11), 906, 460, 286, 86),
        VertexSpec("p_ok", "<b>Execute &amp; Audit</b><br><i>run 26-tool MCP</i><br>append audit.jsonl", _s_cyl(CYL_GREEN, GREEN, 14, 11), 890, 590, 228, 100),
        VertexSpec("p_block", "<b>Fail-Closed Block</b><br><i>sanitized reject</i><br>0 secrets leaked", _s_note(RED_BG, RED, 11), 1154, 592, 230, 96),
        _legend(
            "ftr_legend",
            "<b>Legend:</b> Solid arrows = [01]->[03] v5.9.1 runtime &amp; audit flow · Red dashed = [04] Kill Switch &amp; mcp-security.mjs fail-closed rejections.",
            718,
        ),
    )
    edges = (
        EdgeSpec("ae_tab", "ac_tabs", "ac_1", "DOM", _s_edge(GREEN, 2.0, 1.0, 0.5, 0.0, 0.5)),
        EdgeSpec("e1", "ac_1", "ac_2", "[01] /ext/* 39140..39150", _s_edge(INK, 2.6, 0.25, 1.0, 0.9026, 0.0)),
        EdgeSpec("e2", "ac_2", "ac_5", "[02] mcp-stdio.env", _s_edge(INK, 2.6, 0.42, 1.0, 0.58, 0.0), ((278, 370), (295, 370)), (0, 0)),
        EdgeSpec("e_dpapi", "ac_5", "ac_dpapi", "", _s_edge(AMBER, 1.8, 1.0, 0.5, 0.0, 0.5)),
        EdgeSpec("e3", "ac_5", "ac_6", "[03] Tunnel / SSH -J", _s_edge(INK, 2.6, 0.5, 1.0, 0.0, 0.5), ((266, 526), (470, 526), (470, 621)), (0, 0)),
        EdgeSpec("e_rel", "ac_3", "ac_6", "OAuth 2.1", _s_edge(BLUE, 2.0, 1.0, 0.5, 0.0, 0.5)),
        EdgeSpec("e4", "ac_2", "p_d1", "[04] Kill Switch", _s_edge(RED, 2.4, 1.0, 0.5, 0.0, 0.5, dashed=True), ((770, 301), (770, 244))),
        EdgeSpec("pe1", "p_start", "p_d1", "", _s_edge(INK, 1.8, 0.5, 1.0, 0.5, 0.0), ((1126, 182), (1049, 182))),
        EdgeSpec("pe2", "p_d1", "p_d2", "unpaused", _s_edge(GREEN, 1.8, 0.5, 1.0, 0.5, 0.0)),
        EdgeSpec("pe3", "p_d2", "p_d3", "permitted", _s_edge(GREEN, 1.8, 0.5, 1.0, 0.5, 0.0)),
        EdgeSpec("pe4", "p_d3", "p_ok", "pass", _s_edge(GREEN, 2.0, 0.5, 1.0, 0.5, 0.0), ((1049, 566), (1004, 566))),
        EdgeSpec("pe_b1", "p_d1", "p_block", "paused", _s_edge(RED, 1.8, 1.0, 0.5, 0.72, 0.0, dashed=True), ((1360, 244), (1360, 562), (1320, 562)), (0, -90)),
        EdgeSpec("pe_b2", "p_d2", "p_block", "CU off", _s_edge(RED, 1.8, 1.0, 0.5, 0.5, 0.0, dashed=True), ((1312, 376), (1312, 574), (1269, 574)), (0, -40)),
        EdgeSpec("pe_b3", "p_d3", "p_block", "unsafe", _s_edge(RED, 1.8, 1.0, 0.5, 0.28, 0.0, dashed=True), ((1244, 503), (1244, 582), (1218, 582)), (0, -8)),
    )
    return DiagramDoc("agent-continue-system-architecture", "agent-continue-system-architecture", "Agent Continue v5.9.1 Architecture", 1440, 760, vertices, edges)


# 6. Agent Continue v5.9.1 Transport & Failover Recovery
def build_agent_continue_transport() -> DiagramDoc:
    h1, h2 = _hdr(
        "Agent Continue v5.9.1 — Workers Default, DPAPI Secrets & L1–L6 Reboot Recovery",
        "cloudflare-worker OAuth default, OpenAI Tunnel stdio parity, 198.18 Fake-IP diagnosis, and 120s failover stand-down.",
    )
    vertices = (
        h1,
        h2,
        VertexSpec("laneA", "", _s_pool(BORDER_WARM, PANEL_IVORY, 11).replace("dashed=1;dashPattern=8 4;", ""), 36, 76, 804, 108),
        VertexSpec("laneA_lbl", "AI Clients", f"horizontal=0;rounded=1;arcSize=6;fillColor={GREEN};strokeColor={GREEN};fontColor=#ffffff;fontSize=12;fontStyle=1;", 36, 76, 32, 108),
        VertexSpec("laneB", "", _s_pool(BORDER_WARM, PANEL_IVORY, 11).replace("dashed=1;dashPattern=8 4;", ""), 36, 224, 804, 250),
        VertexSpec("laneB_lbl", "Transport Plane", f"horizontal=0;rounded=1;arcSize=6;fillColor={BLUE};strokeColor={BLUE};fontColor=#ffffff;fontSize=12;fontStyle=1;", 36, 224, 32, 250),
        VertexSpec("laneC", "", _s_pool(BORDER_WARM, PANEL_IVORY, 11).replace("dashed=1;dashPattern=8 4;", ""), 36, 494, 804, 208),
        VertexSpec("laneC_lbl", "Windows Host", f"horizontal=0;rounded=1;arcSize=6;fillColor={AMBER};strokeColor={AMBER};fontColor=#ffffff;fontSize=12;fontStyle=1;", 36, 494, 32, 208),
        VertexSpec("zone_recovery", "Reboot Self-Heal & 120s Stand-Down Recovery Loop", _s_swimlane(SWIM_SLATE, INK, SOFT_SAND, 12), 866, 76, 538, 626),
        VertexSpec(
            "r_clients",
            "<b>[6] AI Clients &amp; MV3 Silent-Pause Guard (v5.9.1)</b><br><i>ChatGPT/Dot (Official Tunnel) · Gemini &amp; Claude (OAuth 2.1)</i><br>onInstalled skips nag on pure scheduler or paused bridge",
            _s_shape("shape=cloud", GREEN_BG, GREEN, 11),
            84,
            84,
            732,
            90,
        ),
        VertexSpec(
            "r1_stdio",
            "<b>[1] Pinned OpenAI Tunnel Stdio</b><br><i>tunnel-client v0.0.22 (SHA-256)</i><br>reads mcp-stdio.env · zero keys",
            _s_manual(PERIWINKLE, PERIWINKLE_STROKE, "east", 10, 11),
            84,
            234,
            322,
            102,
        ),
        VertexSpec(
            "r2_relay",
            "<b>[2] Workers Relay (Default)</b><br><i>worker-relay-client.mjs (PKCE)</i><br>256 KiB WS · 198.18 TUN diagnostic",
            _s_shape("shape=cloud", BLUE_BG, BLUE, 11),
            512,
            226,
            304,
            104,
        ),
        VertexSpec(
            "r_parity",
            "<b>L5/L6 Gate &amp; /ext/self-test</b><br><i>HTTP+stdio policy · 18+8 (26) tools</i>",
            _s_trap(PERIWINKLE, GREEN, "east", 12, 11),
            84,
            372,
            304,
            90,
        ),
        VertexSpec(
            "r5_backup",
            "<b>[5] Quick Tunnel Broker</b><br><i>public-endpoint.mjs failover</i><br>120s grace cooldown standby",
            _s_docs(STACK_AMBER, AMBER, 3, 2, 11),
            494,
            366,
            322,
            92,
        ),
        VertexSpec("r3_dpapi", "<b>[3] Windows DPAPI</b><br><i>ProtectedData</i><br>CurrentUser ACLs", _s_cyl(CYL_AMBER, AMBER, 16, 11), 84, 516, 280, 160),
        VertexSpec(
            "r4_watchdog",
            "<b>[4] Zero-UAC Logon Watchdog</b><br><i>AtLogOn RestartInterval=1m (no .vbs)</i><br>port 39140..39150 -> bridge-port.json",
            _s_shape("shape=process;size=12", GREEN_BG, GREEN, 11),
            458,
            528,
            358,
            140,
        ),
        VertexSpec("t_start", "Windows Logon / Health Event", _s_shape("ellipse", GREEN_BG, GREEN, 11), 976, 120, 300, 48),
        VertexSpec("t_d1", "<b>Watchdog Alive?</b><br><i>bridge-port.json live</i>", _s_shape("rhombus", BLUE_BG, BLUE, 11), 906, 194, 286, 96),
        VertexSpec("t_d2", "<b>Primary Healthy?</b><br><i>paused=false &amp; Relay up</i>", _s_shape("rhombus", BLUE_BG, BLUE, 11), 906, 326, 286, 96),
        VertexSpec("t_d3", "<b>Backup Holding?</b><br><i>Quick Tunnel active</i>", _s_shape("rhombus", BLUE_BG, BLUE, 11), 906, 458, 286, 86),
        VertexSpec("t_ok", "<b>120s Stand-Down</b><br><i>standDownDelayMs</i><br>clean drain -> standby", _s_note(NOTE_GREEN_BG, NOTE_GREEN_STROKE, 13), 890, 590, 228, 100),
        VertexSpec("t_fail", "<b>Failover / Pause</b><br><i>promote Quick Tunnel OR</i><br>stop on paused=true", _s_note(RED_BG, RED, 11), 1154, 592, 230, 96),
        _legend(
            "ftr_legend",
            "<b>Legend:</b> Solid edges = [01]->[03] v5.9.1 tunnel, DPAPI &amp; watchdog heal · Red dashed = [04] primary outage failover &amp; pause guard.",
            718,
        ),
    )
    edges = (
        EdgeSpec("re_c1", "r_clients", "r1_stdio", "[01] Tunnel stdio · OAuth 2.1", _s_edge(INK, 2.4, 0.22, 1.0, 0.5, 0.0)),
        EdgeSpec("re_conv", "r2_relay", "r_parity", "relay frames", _s_edge(BLUE, 2.0, 0.0, 0.5, 1.0, 0.5), ((444, 278), (444, 417)), (0, 36)),
        EdgeSpec("re_fail", "r1_stdio", "r5_backup", "[04] Failover", _s_edge(RED, 2.2, 0.88, 1.0, 0.5, 0.0, dashed=True), ((367, 350), (655, 350)), (-40, 0)),
        EdgeSpec("re_dp", "r3_dpapi", "r_parity", "[02] DPAPI + policy", _s_edge(INK, 2.4, 0.5, 0.0, 0.5, 1.0)),
        EdgeSpec("re_port", "r5_backup", "r4_watchdog", "[03] 39140..39150", _s_edge(INK, 2.4, 0.45, 1.0, 0.505, 0.0)),
        EdgeSpec("re_link", "r3_dpapi", "r4_watchdog", "", _s_edge(AMBER, 1.8, 1.0, 0.5, 0.0, 0.5)),
        EdgeSpec("te1", "t_start", "t_d1", "", _s_edge(INK, 1.8, 0.5, 1.0, 0.5, 0.0), ((1126, 180), (1049, 180))),
        EdgeSpec("te2", "t_d1", "t_d2", "DPAPI + PID", _s_edge(GREEN, 1.8, 0.5, 1.0, 0.5, 0.0)),
        EdgeSpec("te3", "t_d2", "t_d3", "healthy", _s_edge(GREEN, 1.8, 0.5, 1.0, 0.5, 0.0)),
        EdgeSpec("te4", "t_d3", "t_ok", "120s timer", _s_edge(GREEN, 2.0, 0.5, 1.0, 0.5, 0.0), ((1049, 566), (1004, 566))),
        EdgeSpec("te_b1", "t_d2", "t_fail", "paused / down", _s_edge(RED, 1.8, 1.0, 0.5, 0.68, 0.0, dashed=True), ((1342, 374), (1342, 568), (1310, 568)), (0, -70)),
        EdgeSpec("te_b2", "t_d3", "t_fail", "no backup", _s_edge(RED, 1.8, 1.0, 0.5, 0.42, 0.0, dashed=True), ((1251, 501),)),
    )
    return DiagramDoc("agent-continue-transport-recovery", "agent-continue-transport-recovery", "Agent Continue v5.9.1 Dual Transport and Failover Recovery", 1440, 760, vertices, edges)


# 7. Northwestern Forge x Zebra TechDocs Macro Workflow
def build_forge_docs() -> DiagramDoc:
    h1, h2 = _hdr(
        "Northwestern Forge × Zebra — Technical Documentation Verification & Precondition Pipeline",
        "Dec 2026: 54 retrospective forum cases, 9 verified findings from a separate live audit, CS 496 exclusive bundle, zero leaderboards.",
    )
    vertices = (
        h1,
        h2,
        VertexSpec("zone_boundary", "Explicit Non-Leaderboard Evaluation Boundary", _s_swimlane(SWIM_AMBER, AMBER, AMBER_BG, 12), 44, 302, 560, 194),
        VertexSpec("pool_delivery", "Delivered Signed Archive & Public Practicum Portal", _s_swimlane(SWIM_GREEN, GREEN, PANEL_IVORY, 12), 654, 302, 742, 194),
        VertexSpec("pool_outputs", "Published Practicum Artifacts & Clean Provenance Deliverables", _s_swimlane(SWIM_BLUE, BLUE, BLUE_BG, 11), 44, 524, 1352, 174),
        _step_badge("sb_f1", 1, 44, 86),
        VertexSpec(
            "f1_cloud",
            f"<b>{_badge(1, BLUE)} Live TechDocs Source</b><br><i>zebra-public-site-archive</i><br>SHA-256 + timestamp pinned",
            _s_shape("shape=cloud", BLUE_BG, BLUE, 11),
            76,
            96,
            246,
            122,
        ),
        _step_badge("sb_f2", 2, 376, 86),
        VertexSpec(
            "f2_suite",
            f"<b>{_badge(2, INDIGO)} 54-Case Forum Suite</b><br><i>guidance-planner.js</i><br>+ 9 separate live findings",
            _s_docs(STACK_CREAM, INDIGO, 4, 2, 11),
            406,
            100,
            252,
            114,
        ),
        VertexSpec("f3_gate", f"<b>{_badge(3, AMBER)} CS 496 Gate</b><br><i>fail-closed spec</i>", _s_shape("rhombus", AMBER_BG, AMBER, 12), 744, 96, 246, 122),
        _step_badge("sb_f4", 4, 1054, 86),
        VertexSpec(
            "f4_bench",
            f"<b>{_badge(4)} Exclusive Workbench</b><br><i>case_workbench.py</i><br>0 network · 0 inference",
            _s_manual(PERIWINKLE, PERIWINKLE_STROKE, "east", 11, 11),
            1086,
            102,
            308,
            110,
        ),
        VertexSpec(
            "f_scope",
            "<b>54 Retrospective Forum Cases · 9 Separate Live-Audit Findings</b><br><i>Explicitly excludes synthetic commercial leaderboards</i><br>No internal corporate assets or private models exposed",
            _s_note(NOTE_BG, NOTE_STROKE, 11),
            68,
            350,
            512,
            126,
        ),
        VertexSpec("ba_delivery", "", _s_shape("blockArrow=down", CYL_GREEN, GREEN, 10), 1219, 224, 36, 68),
        VertexSpec(
            "f5_manifest",
            f"<b>{_badge(5)} Signed SHA Manifest</b><br><i>DELIVERY.md (e9eb3a0c...)</i><br>forge-2026-exhibition",
            _s_cyl(CYL_GREEN, GREEN, 16, 11),
            1088,
            346,
            286,
            132,
        ),
        VertexSpec(
            "f6_portal",
            f"<b>{_badge(6)} 4-Tab Public Portal</b><br><i>zebra-techdocs-practicum</i><br>Vercel live showcase",
            _s_chunks(STACK_AMBER, GREEN, 4, 2, 11),
            682,
            352,
            284,
            118,
        ),
        VertexSpec("d_arc", "<b>Static Public Archive</b><br><i>SHA-pinned vendor pages</i>", _s_box(PANEL_IVORY, BLUE, 11), 68, 574, 294, 96),
        VertexSpec("d_pdf", "<b>4-Page Executive PDF</b><br><i>stakeholder summary brief</i>", _s_box(PANEL_IVORY, BLUE, 11), 404, 574, 294, 96),
        VertexSpec("d_wb", "<b>Workbench v1 Schema</b><br><i>COMPLETE.json late commit</i>", _s_box(PANEL_IVORY, BLUE, 11), 740, 574, 294, 96),
        VertexSpec("d_web", "<b>4-Tab Vercel Practicum</b><br><i>disaggregated scope &amp; URLs</i>", _s_box(PANEL_IVORY, GREEN, 11), 1076, 574, 294, 96),
        _legend(
            "ftr_legend",
            "<b>Legend:</b> Top flow = source capture through CS 496 exclusive bundle · Amber swimlane = non-leaderboard boundary · Bottom swimlane = Dec 2026 deliverables.",
            712,
        ),
    )
    edges = (
        EdgeSpec("fe1", "f1_cloud", "f2_suite", "screen", _s_edge(BLUE, 2.2, 1.0, 0.5, 0.0, 0.5)),
        EdgeSpec("fe2", "f2_suite", "f3_gate", "roles", _s_edge(INDIGO, 2.2, 1.0, 0.5, 0.0, 0.5)),
        EdgeSpec("fe3", "f3_gate", "f4_bench", "verified", _s_edge(GREEN, 2.2, 1.0, 0.5, 0.0, 0.5)),
        EdgeSpec("fe_scope", "f2_suite", "f_scope", "scope lock", _s_edge(AMBER, 2.0, 0.5, 1.0, 0.85, 0.0, dashed=True), ((532, 264), (503, 264))),
        EdgeSpec("fe_ship", "f5_manifest", "f6_portal", "SHA verified", _s_edge(GREEN, 2.2, 0.0, 0.5, 1.0, 0.5)),
    )
    return DiagramDoc("forge-docs-workflow", "forge-docs-workflow", "Northwestern Forge x Zebra Documentation Verification Pipeline", 1440, 740, vertices, edges)


# 8. Agent Continue v5.9.1 — 6-Layer (L1–L6) Clear-Paper Architecture
def build_agent_continue_architecture() -> DiagramDoc:
    h1, h2 = _hdr(
        "Agent Continue v5.9.1 — 6-Layer (L1–L6) Browser-to-Windows & Cluster Architecture",
        "Bounded <5s /ext/self-test · 18 Core + 8 Toggleable UIA (26 Tools) · Workers OAuth Default · OpenSSH Agent Forwarding",
        width=1280,
    )
    vertices = (
        h1,
        h2,
        _step_badge("sb_acl1", 1, 26, 113),
        _v5_card("l1", 60, 82, 1160, 86, "L1 · Browser Extension (MV3 v5.9.1) & Paired-Button Consent Guard",
                 "ChatGPT · Your Dot · Gemini (gem-banner guard) · Claude Web  |  Multi-tab scheduler + /readyz reboot probes",
                 accent=INDIGO, accent_pos="left", icon="browser", badge="L1"),
        _step_badge("sb_acl2", 2, 26, 228),
        _v5_card("l2_a", 60, 194, 560, 92, "L2A · Official OpenAI Tunnel (Stdio Owner)",
                 "tunnel-client.exe single owner · native host bridge\nshared mcp-security.mjs parity (18+8 tools)",
                 accent=BLUE, accent_pos="top", icon="terminal", badge="L2A"),
        _v5_card("l2_b", 660, 194, 560, 92, "L2B · Persistent Workers Default + OAuth 2.1 DCR",
                 "cloudflare-worker default · 198.18 Fake-IP detection\n120s failover + Quick Tunnel fallback",
                 accent=GREEN, accent_pos="top", icon="shield", badge="L2B"),
        _step_badge("sb_acl3", 3, 26, 351),
        _v5_card("l3", 60, 312, 1160, 102, "L3 · Loopback Control Plane · AgentContinueBridge (127.0.0.1:39140..39150)",
                 "Port fallback · DPAPI ProtectedData secrets · L6 Kill Switch (423) · POST /ext/self-test · audit.jsonl trail",
                 accent=BLUE, accent_pos="left", icon="cpu", badge="L3", spec_chip="L1-L6 Self-Test"),
        _step_badge("sb_acl4", 4, 26, 479),
        _v5_card("l4", 60, 440, 1160, 102, "L4 · 26-Tool Streamable HTTP MCP Server (404 Session Guard)",
                 "18 Core PowerShell / File / PTY / SSH tools + 8 Toggleable Computer Use UIA tools · workspace guard",
                 accent=GREEN, accent_pos="left", icon="shield", badge="L4", spec_chip="18 + 8 = 26 Tools"),
        _step_badge("sb_acl5", 5, 26, 597),
        _v5_card("l5", 60, 568, 1160, 82, "L5 · Windows OS Persistence & Network Identity Boundary",
                 "OpenSSH ssh-agent · Task Scheduler watchdog (zero-UAC) · targeted reboot diagnostics · isolated worktree",
                 accent=AMBER, accent_pos="left", icon="db", badge="L5"),
        _step_badge("sb_acl6", 6, 26, 704),
        _v5_card("l6_a", 60, 676, 360, 80, "L6A · SSH Jump Host", "Bastion ProxyJump · identity key relay", accent=GREEN, accent_pos="left", icon="terminal"),
        _v5_card("l6_b", 460, 676, 360, 80, "L6B · GPU Compute Cluster", "Slurm · tmux · remote training runs", accent=BLUE, accent_pos="left", icon="gpu"),
        _v5_card("l6_c", 860, 676, 360, 80, "L6C · Local LLM Workstation", "Local vLLM / Qwen OpenAI-compat endpoint", accent=INDIGO, accent_pos="left", icon="llm"),
        _legend("ftr_legend", "<b>Boundary:</b> GPU servers never expose public ports. All remote actions flow over authenticated OpenSSH ProxyJump or local loopback.", 772, width=1280),
    )
    edges = (
        EdgeSpec("e_ac1", "l1", "l2_a", "", _s_edge(INDIGO, 2.0, 0.3, 1.0, 0.5, 0.0)),
        EdgeSpec("e_ac2", "l1", "l2_b", "", _s_edge(INDIGO, 2.0, 0.7, 1.0, 0.5, 0.0)),
        EdgeSpec("e_ac3", "l2_a", "l3", "", _s_edge(BLUE, 2.0, 0.5, 1.0, 0.3, 0.0)),
        EdgeSpec("e_ac4", "l2_b", "l3", "", _s_edge(GREEN, 2.0, 0.5, 1.0, 0.7, 0.0)),
        EdgeSpec("e_ac5", "l3", "l4", "", _s_edge(BLUE, 2.0, 0.5, 1.0, 0.5, 0.0)),
        EdgeSpec("e_ac6", "l4", "l5", "", _s_edge(GREEN, 2.0, 0.5, 1.0, 0.5, 0.0)),
        EdgeSpec("e_ac7", "l5", "l6_a", "", _s_edge(AMBER, 2.0, 0.2, 1.0, 0.5, 0.0)),
        EdgeSpec("e_ac8", "l5", "l6_b", "", _s_edge(AMBER, 2.0, 0.5, 1.0, 0.5, 0.0)),
        EdgeSpec("e_ac9", "l5", "l6_c", "", _s_edge(AMBER, 2.0, 0.8, 1.0, 0.5, 0.0)),
    )
    return DiagramDoc("agent-continue-architecture", "agent-continue-architecture", "Agent Continue v5.9.1 Architecture", 1280, 804, vertices, edges)


# 9. CS 496 Evidence-Oriented Documentation Agent — Precondition Gate
def build_cs496_version_precondition_gate() -> DiagramDoc:
    h1, h2 = _hdr(
        "CS 496 Evidence-Oriented Agent — Deterministic Version & Hardware Gate",
        "Runs Python precondition predicates BEFORE LLM synthesis; separates clarify, fail-closed block, cited answer, and zero-network inspect.",
        width=1360,
    )
    vertices = (
        h1,
        h2,
        VertexSpec("zone_pre", "Precondition Gate (Deterministic Python Predicates Before LLM)", _s_swimlane(SWIM_BLUE, BLUE, PANEL_IVORY, 13), 44, 80, 1272, 312),
        VertexSpec("zone_custody", "Custody Vault & Exclusive Directory Commit (case_workbench.py)", _s_swimlane(SWIM_GREEN, GREEN, PANEL_IVORY, 13), 44, 418, 1272, 194),
        _step_badge("sb_c1", 1, 64, 108),
        VertexSpec("c_req", "<b>Support Ticket</b><br><i>Device + Symptom</i>", _s_docs(STACK_CREAM, INK, 3, 2, 12), 68, 136, 174, 86),
        _step_badge("sb_c2", 2, 294, 108),
        VertexSpec("c_ctx", "<b>Attr Extractor</b><br><i>FW · OS · SKU</i>", _s_manual(PERIWINKLE, PERIWINKLE_STROKE, "east", 11, 12), 296, 132, 184, 94),
        VertexSpec("c_g1", "<b>Required Attrs<br>Known?</b>", _s_shape("rhombus", AMBER_BG, AMBER, 12), 536, 124, 166, 108),
        VertexSpec("c_g2", "<b>HW / OS Bounds<br>Satisfied?</b>", _s_shape("rhombus", AMBER_BG, AMBER, 12), 772, 124, 170, 108),
        _v5_card("c_clarify", 488, 282, 244, 78, "Clarify Required Slots", "Request OS / FW before search", accent=AMBER, accent_pos="left", icon="filter", fsize=12),
        _v5_card("c_block", 746, 274, 232, 96, "Fail-Closed Block", "Precondition violation stopped", accent=RED, accent_pos="left", alert=True, dashed=True, icon="shield", spec_chip="llm=false", fsize=12),
        VertexSpec("c_kb", "<b>Scoped Docs</b><br><i>Release + Errata</i>", _s_cyl(CYL_AMBER, AMBER, 14, 12), 1074, 114, 156, 106),
        _step_badge("sb_c3", 3, 984, 236),
        _v5_card("c_fix", 1008, 268, 286, 102, "Cited Evidence Answer", "Version-matched fix + span IDs", accent=GREEN, accent_pos="top", icon="shield", badge="04", spec_chip="span_verified", fsize=13),
        _step_badge("sb_c4", 4, 60, 468),
        VertexSpec("c_wb", "<b>case_workbench.py</b><br><i>mkdir(exist_ok=False)</i><br>late COMPLETE.json", _s_shape("shape=process;size=12", GREEN_BG, GREEN, 12), 92, 476, 306, 106),
        _v5_card("c_insp", 488, 476, 344, 106, "Zero-Network Inspect Mode", "Audit offline without remote calls", accent=BLUE, accent_pos="top", icon="terminal", badge="05", spec_chip="network_called=false", fsize=13),
        _v5_card("c_manifest", 928, 476, 360, 106, "Tamper-Evident Evidence Bundle", "Manifest + citations + human gate", accent=GREEN, accent_pos="top", icon="db", badge="06", spec_chip="sha256_locked", fsize=13),
        _legend("ftr_legend", "<b>Boundary:</b> Individual CS 496 prototype (1235357/cs496-evidence-agent). Never guesses missing version bounds or calls LLM on failed gates.", 628, width=1360),
    )
    edges = (
        EdgeSpec("ec1", "c_req", "c_ctx", "", _s_edge(INK, 2.0)),
        EdgeSpec("ec2", "c_ctx", "c_g1", "", _s_edge(BLUE, 2.0)),
        EdgeSpec("ec3", "c_g1", "c_g2", "Known", _s_edge(GREEN, 2.0)),
        EdgeSpec("ec4", "c_g1", "c_clarify", "Missing", _s_edge(AMBER, 1.9, 0.5, 1.0, 0.5, 0.0, dashed=True)),
        EdgeSpec("ec5", "c_g2", "c_kb", "Pass", _s_edge(GREEN, 2.0)),
        EdgeSpec("ec6", "c_g2", "c_block", "Violated", _s_edge(RED, 2.0, 0.5, 1.0, 0.5, 0.0, dashed=True)),
        EdgeSpec("ec7", "c_kb", "c_fix", "Spans", _s_edge(GREEN, 2.0, 0.5, 1.0, 0.5, 0.0), offset=(44, 0)),
        EdgeSpec("ec8", "c_fix", "c_wb", "Commit Bundle", _s_edge(GREEN, 2.0, 0.5, 1.0, 0.72, 0.0), points=((1151, 405), (312, 405))),
        EdgeSpec("ec9", "c_wb", "c_insp", "Inspect", _s_edge(BLUE, 2.0)),
        EdgeSpec("ec10", "c_insp", "c_manifest", "Verify", _s_edge(GREEN, 2.0)),
    )
    return DiagramDoc("cs496-version-precondition-gate", "cs496-version-precondition-gate", "CS 496 Precondition Gate", 1360, 660, vertices, edges)


# 10. ReviewReceipt (DeepSpace) — Blind Ballot Flow
def build_reviewreceipt_blind_ballot_flow() -> DiagramDoc:
    h1, h2 = _hdr(
        "ReviewReceipt (DeepSpace) — Double-Blind Slot Masking & Canonical Ballot Receipt",
        "Removes positional & model-identity bias via per-reviewer order masking before unmasking canonical A/B/tie votes with SHA-256 custody.",
        width=1360,
    )
    vertices = (
        h1,
        h2,
        VertexSpec("zone_prep", "1 · Submission & Order Randomization", _s_swimlane(SWIM_BLUE, BLUE, PANEL_IVORY, 12), 44, 82, 420, 470),
        VertexSpec("zone_ui", "2 · Order-Masked Adjudicator UI (/blind)", _s_swimlane(SWIM_INDIGO, INDIGO, PANEL_IVORY, 12), 490, 82, 400, 470),
        VertexSpec("zone_canon", "3 · Canonical Unmask & SHA-256 Receipt", _s_swimlane(SWIM_GREEN, GREEN, PANEL_IVORY, 12), 916, 82, 400, 470),
        _step_badge("sb_rr1", 1, 66, 120),
        VertexSpec("rr_in", "<b>Candidate Pair</b><br><i>System 1 vs System 2</i>", _s_docs(STACK_CREAM, INK, 4, 2, 13), 104, 146, 300, 102),
        _step_badge("sb_rr2", 2, 66, 286),
        VertexSpec("rr_mask", "<b>Blind Permuter</b><br><i>Strip names · order1 != order2</i>", _s_manual(PERIWINKLE, PERIWINKLE_STROKE, "east", 11, 12), 98, 302, 312, 96),
        VertexSpec("rr_seed", "<b>Sealed Assignment Map</b><br><code>order1='0', order2='1'</code><br>hidden until 2 ballots lock", _s_note(NOTE_BG, NOTE_STROKE, 11), 98, 438, 312, 88),
        _v5_card("rr_sa", 522, 136, 336, 94, "Masked Slot A", "Blind response · zero vendor tag", accent=INDIGO, accent_pos="top", icon="browser", badge="A", fsize=13),
        _v5_card("rr_sb", 522, 260, 336, 94, "Masked Slot B", "Complementary swap on order='1'", accent=INDIGO, accent_pos="top", icon="browser", badge="B", fsize=13),
        VertexSpec("rr_vote", "<b>Reviewer<br>Preference?</b><br><i>A | B | Tie</i>", _s_shape("rhombus", AMBER_BG, AMBER, 12), 584, 396, 212, 124),
        _step_badge("sb_rr3", 3, 942, 116),
        VertexSpec("rr_sync", "<b>syncBlindReceipt()</b><br><i>XOR Unmask (order==='0')</i><br>map Slot -> True System", _s_trap(PERIWINKLE, GREEN, "east", 12, 12), 948, 146, 336, 106),
        VertexSpec("rr_ledger", "<b>Ballot Ledger</b><br><i>JSON + Timestamp</i>", _s_cyl(CYL_AMBER, AMBER, 14, 12), 1026, 292, 180, 112),
        _v5_card("rr_rec", 948, 434, 336, 96, "Canonical Receipt", "Tamper-evident ballot archive", accent=GREEN, accent_pos="top", icon="shield", badge="06", spec_chip="sha256_locked", fsize=13),
        _legend("ftr_legend", "<b>Boundary:</b> Blinded win measures relative pairwise preference under frozen task instructions, not universal clinical/production dominance.", 572, width=1360),
    )
    edges = (
        EdgeSpec("er1", "rr_in", "rr_mask", "Unbiased Pair", _s_edge(BLUE, 2.0, 0.5, 1.0, 0.5, 0.0)),
        EdgeSpec("er2", "rr_mask", "rr_seed", "Seal Map", _s_edge(AMBER, 1.8, 0.5, 1.0, 0.5, 0.0, dashed=True)),
        EdgeSpec("er3", "rr_mask", "rr_sa", "Slot A", _s_edge(INDIGO, 2.0, 1.0, 0.3, 0.0, 0.5), points=((460, 331), (460, 183))),
        EdgeSpec("er4", "rr_mask", "rr_sb", "Slot B", _s_edge(INDIGO, 2.0, 1.0, 0.7, 0.0, 0.5), points=((474, 369), (474, 307))),
        EdgeSpec("er5", "rr_sb", "rr_vote", "", _s_edge(AMBER, 2.0, 0.5, 1.0, 0.5, 0.0)),
        EdgeSpec("er6", "rr_vote", "rr_sync", "2 Locked", _s_edge(GREEN, 2.0, 1.0, 0.5, 0.0, 0.5), points=((898, 458), (898, 199))),
        EdgeSpec("er7", "rr_sync", "rr_ledger", "Append", _s_edge(GREEN, 2.0, 0.5, 1.0, 0.5, 0.0)),
        EdgeSpec("er8", "rr_ledger", "rr_rec", "Seal Hash", _s_edge(GREEN, 2.0, 0.5, 1.0, 0.5, 0.0)),
    )
    return DiagramDoc("reviewreceipt-blind-ballot-flow", "reviewreceipt-blind-ballot-flow", "ReviewReceipt Blind Ballot Flow", 1360, 608, vertices, edges)


# 11. Fine-Tuning LLaVA-GI (Kvasir-VQA) — LoRA + Non-Clinical Guardrail
def build_llava_gi_lora_pipeline() -> DiagramDoc:
    h1, h2 = _hdr(
        "LLaVA-GI (Kvasir-VQA) — PyTorch LoRA Adaptation & Non-Clinical Scope Boundary",
        "Collaborative Wenzhou-Kean research prototype: frozen LLaVA-13B + PEFT LoRA projection adapters vs. paired zero-shot baseline.",
        width=1360,
    )
    vertices = (
        h1,
        h2,
        VertexSpec("zone_train", "PEFT LoRA Multimodal Fine-Tuning (Frozen 13B + Low-Rank Delta)", _s_swimlane(SWIM_BLUE, BLUE, PANEL_IVORY, 13), 44, 82, 1272, 234),
        VertexSpec("zone_eval", "Paired Baseline Evaluation & Strict Non-Clinical Scope Fence", _s_swimlane(SWIM_GREEN, GREEN, PANEL_IVORY, 13), 44, 342, 1272, 224),
        _step_badge("sb_lg1", 1, 62, 114),
        VertexSpec("lg_data", "<b>Kvasir-VQA Split</b><br><i>GI Images + Q/A</i><br>(frame, prompt, ref)", _s_chunks(STACK_AMBER, AMBER, 4, 2, 12), 68, 142, 212, 112),
        _v5_card("lg_base", 344, 142, 284, 112, "Frozen LLaVA-13B", "CLIP ViT-L/14 + Vicuna-13B", accent=BLUE, accent_pos="top", icon="llm", badge="02", spec_chip="weights=frozen", fsize=13),
        _step_badge("sb_lg3", 3, 680, 114),
        VertexSpec("lg_lora", "<b>PEFT LoRA (r=128)</b><br><i>Low-Rank B·A Adapters</i><br>&lt;1.5% trainable params", _s_trap(PERIWINKLE, INDIGO, "east", 13, 12), 700, 142, 258, 110),
        VertexSpec("lg_ckpt", "<b>Adapted<br>Checkpoint</b><br><i>Lareina2441 HF</i>", _s_cyl(CYL_AMBER, AMBER, 14, 12), 1044, 134, 210, 122),
        _step_badge("sb_lg4", 4, 62, 378),
        VertexSpec("lg_pair", "<b>Paired Zero-Shot Run</b><br><i>ROUGE-1 Recall + CIDEr</i><br>error category breakdown", _s_manual(PERIWINKLE, PERIWINKLE_STROKE, "east", 11, 12), 86, 408, 306, 110),
        VertexSpec("lg_gate", "<b>Research vs<br>Clinical?</b>", _s_shape("rhombus", AMBER_BG, AMBER, 12), 494, 396, 198, 132),
        _v5_card("lg_res", 784, 368, 496, 92, "Approved Research Benchmark Only", "Validates Kvasir-VQA CIDEr delta & concise phrasing", accent=GREEN, accent_pos="left", icon="eval", badge="05", spec_chip="research_benchmark", fsize=13),
        _v5_card("lg_hold", 784, 470, 496, 80, "Blocked for Clinical Deployment", "No prospective trials, calibration shift checks, or MD sign-off", accent=RED, accent_pos="left", alert=True, dashed=True, icon="shield", spec_chip="non_clinical_scope", fsize=13),
        _legend("ftr_legend", "<b>Attribution &amp; Guardrail:</b> Collaborative Wenzhou-Kean University study (2024-2025). Strictly non-clinical educational VQA research prototype.", 584, width=1360),
    )
    edges = (
        EdgeSpec("el1", "lg_data", "lg_base", "Batches", _s_edge(BLUE, 2.0)),
        EdgeSpec("el2", "lg_base", "lg_lora", "Grad Only", _s_edge(INDIGO, 2.0)),
        EdgeSpec("el3", "lg_lora", "lg_ckpt", "Save Delta", _s_edge(AMBER, 2.0)),
        EdgeSpec("el4", "lg_ckpt", "lg_pair", "Eval Split", _s_edge(GREEN, 2.0, 0.5, 1.0, 0.72, 0.0), points=((1149, 328), (306, 328))),
        EdgeSpec("el5", "lg_pair", "lg_gate", "Delta Check", _s_edge(BLUE, 2.0)),
        EdgeSpec("el6", "lg_gate", "lg_res", "Benchmark", _s_edge(GREEN, 2.0, 1.0, 0.35, 0.0, 0.5)),
        EdgeSpec("el7", "lg_gate", "lg_hold", "Clinical Ask", _s_edge(RED, 2.0, 1.0, 0.65, 0.0, 0.5, dashed=True)),
    )
    return DiagramDoc("llava-gi-lora-pipeline", "llava-gi-lora-pipeline", "LLaVA-GI LoRA Pipeline", 1360, 620, vertices, edges)


# 12. Universal Email MCP — Multi-Provider Router & Send Confirmation Fence
def build_universal_email_mcp_router() -> DiagramDoc:
    h1, h2 = _hdr(
        "Universal Email MCP — Provider-Agnostic Router & Send Confirmation Fence",
        "Standardizes AI agent inbox search, bounded MIME reading, idempotent drafting & 2-stage confirmation across Gmail & IMAP/SMTP.",
        width=1360,
    )
    vertices = (
        h1,
        h2,
        VertexSpec("zone_mcp", "Normalized 4-Tool MCP Surface & Capability Router", _s_swimlane(SWIM_BLUE, BLUE, PANEL_IVORY, 13), 44, 82, 760, 250),
        VertexSpec("zone_prov", "Provider Adapters & Isolated Secret Custody", _s_swimlane(SWIM_INDIGO, INDIGO, PANEL_IVORY, 13), 834, 82, 482, 250),
        VertexSpec("zone_fence", "Two-Stage Outbound Dispatch Confirmation Fence", _s_swimlane(SWIM_GREEN, GREEN, PANEL_IVORY, 13), 44, 358, 1272, 210),
        _step_badge("sb_ue1", 1, 64, 126),
        VertexSpec("ue_host", "<b>AI Agent Host</b><br><i>Claude · Codex</i>", _s_shape("shape=cloud", BLUE_BG, BLUE, 12), 64, 158, 154, 98),
        _step_badge("sb_ue2", 2, 296, 126),
        VertexSpec("ue_mcp", "<b>4-Tool MCP Schema</b><br><i>search · read · draft · send</i>", _s_shape("shape=process;size=12", "#ffffff", BLUE, 12), 296, 158, 206, 98),
        _step_badge("sb_ue3", 3, 574, 126),
        VertexSpec("ue_rtr", "<b>Capability Router</b><br><i>Profile + MIME Clip</i>", _s_manual(PERIWINKLE, PERIWINKLE_STROKE, "east", 11, 12), 574, 158, 208, 98),
        _v5_card("ue_gmail", 864, 128, 214, 84, "Gmail REST API", "OAuth 2.0 scope isolation", accent=BLUE, accent_pos="left", icon="mail", fsize=12),
        _v5_card("ue_imap", 864, 228, 214, 84, "IMAP / SMTP", "TLS + app password profile", accent=INDIGO, accent_pos="left", icon="mail", fsize=12),
        VertexSpec("ue_acct", "<b>Env Secret<br>Custody</b><br><i>0 log leaks</i>", _s_cyl(CYL_AMBER, AMBER, 14, 12), 1126, 146, 162, 132),
        _step_badge("sb_ue4", 4, 62, 396),
        VertexSpec("ue_draft", "<b>Idempotent Draft</b><br><i>Saved in Drafts/</i><br>draft_id returned", _s_docs(STACK_CREAM, AMBER, 3, 2, 12), 94, 418, 240, 106),
        VertexSpec("ue_conf", "<b>Explicit Human<br>Confirm?</b>", _s_shape("rhombus", AMBER_BG, AMBER, 12), 450, 408, 198, 126),
        _v5_card("ue_send", 756, 396, 254, 74, "Dispatch & Audit Log", "SMTP / Gmail send executed", accent=GREEN, accent_pos="left", icon="shield", fsize=12),
        _v5_card("ue_keep", 1040, 466, 252, 80, "Hold Draft / Block Send", "Prompt injection cannot auto-send", accent=RED, accent_pos="left", alert=True, dashed=True, icon="filter", fsize=12),
        _legend("ftr_legend", "Spartina Technology · Universal Email MCP. The assistant prepares a draft. A person reviews it before sending.", 584, width=1360),
    )
    edges = (
        EdgeSpec("eu1", "ue_host", "ue_mcp", "Call", _s_edge(BLUE, 2.0, plain=True)),
        EdgeSpec("eu2", "ue_mcp", "ue_rtr", "Route", _s_edge(INDIGO, 2.0, plain=True)),
        EdgeSpec("eu3", "ue_rtr", "ue_gmail", "Profile=G", _s_edge(BLUE, 2.0, 1.0, 0.35, 0.0, 0.5)),
        EdgeSpec("eu4", "ue_rtr", "ue_imap", "Profile=I", _s_edge(INDIGO, 2.0, 1.0, 0.65, 0.0, 0.5)),
        EdgeSpec("eu5", "ue_gmail", "ue_acct", "", _s_edge(AMBER, 1.8)),
        EdgeSpec("eu6", "ue_imap", "ue_acct", "", _s_edge(AMBER, 1.8)),
        EdgeSpec("eu7", "ue_rtr", "ue_draft", "create_draft", _s_edge(GREEN, 2.0, 0.5, 1.0, 0.70, 0.0), points=((678, 344), (262, 344))),
        EdgeSpec("eu8", "ue_draft", "ue_conf", "Preview", _s_edge(AMBER, 2.0)),
        EdgeSpec("eu9", "ue_conf", "ue_send", "User Yes", _s_edge(GREEN, 2.0, 1.0, 0.35, 0.0, 0.5)),
        EdgeSpec("eu10", "ue_conf", "ue_keep", "Unconfirmed", _s_edge(RED, 2.0, 1.0, 0.65, 0.0, 0.5, dashed=True)),
    )
    return DiagramDoc("universal-email-mcp-router", "universal-email-mcp-router", "Universal Email MCP Router", 1360, 620, vertices, edges)


# 13. NewsPulse CS 310 Pipeline — Staged AWS Lambda + Walk-Forward Fence
def build_newspulse_serverless_pipeline() -> DiagramDoc:
    h1, h2 = _hdr(
        "NewsPulse CS 310 — 3-Stage Python AWS Lambda Pipeline & Walk-Forward Boundary",
        "Upstream CLI validates schemas across Sentiment -> Correlation -> Signal Lambdas while blocking same-day news leakage.",
        width=1360,
    )
    vertices = (
        h1,
        h2,
        VertexSpec("zone_pipe", "Staged 3-Operation Python AWS Lambda Chain (Schema-Validated Hops)", _s_swimlane(SWIM_BLUE, BLUE, PANEL_IVORY, 13), 44, 82, 1272, 240),
        VertexSpec("zone_bounds", "Chronological Walk-Forward Fence & Honest Demo Modes", _s_swimlane(SWIM_GREEN, GREEN, PANEL_IVORY, 13), 44, 348, 1272, 218),
        _step_badge("sb_np1", 1, 60, 118),
        VertexSpec("np_cli", "<b>CLI Orchestrator</b><br><i>3-Op Runner</i>", _s_shape("shape=process;size=11", "#ffffff", INK, 12), 60, 152, 166, 88),
        VertexSpec("np_op1", "<b>Op 1 · Sentiment</b><br><i>Headline scorer</i><br>bounded batch", _s_manual(PERIWINKLE, BLUE, "east", 11, 12), 294, 140, 212, 110),
        VertexSpec("np_chk", "<b>Schema<br>Valid?</b>", _s_shape("rhombus", AMBER_BG, AMBER, 12), 570, 140, 142, 110),
        VertexSpec("np_op2", "<b>Op 2 · Correlation</b><br><i>Prior-only lag fit</i><br>rolling mu, sigma", _s_manual(PERIWINKLE, INDIGO, "east", 11, 12), 786, 140, 210, 110),
        _v5_card("np_op3", 1072, 138, 222, 114, "Op 3 · Signal", "Walk-forward vs Always-Up", accent=GREEN, accent_pos="top", icon="chart", badge="03", fsize=13),
        _step_badge("sb_np2", 2, 60, 382),
        VertexSpec("np_cut", "<b>Chronological Fence</b><br><i>Strict t_news &lt; t_cutoff</i><br>0 same-day lookahead", _s_note(NOTE_GREEN_BG, NOTE_GREEN_STROKE, 12), 80, 412, 316, 112),
        _v5_card("np_live", 482, 412, 336, 112, "Caller API Gateway Mode", "Targets caller's live AWS Lambda + store", accent=BLUE, accent_pos="top", icon="browser", badge="API", spec_chip="caller_endpoint", fsize=13),
        _v5_card("np_syn", 928, 412, 358, 112, "Synthetic Fixture Mode", "Zero-secret offline educational trace", accent=AMBER, accent_pos="top", dashed=True, icon="filter", badge="DEMO", spec_chip="synthetic_fallback", fsize=13),
        _legend("ftr_legend", "<b>Scope:</b> Northwestern CS 310 team project (1235357/newspulse-cs310-demo); Python AWS Lambda orchestration &amp; walk-forward backtest.", 584, width=1360),
    )
    edges = (
        EdgeSpec("en1", "np_cli", "np_op1", "Invoke", _s_edge(BLUE, 2.0, plain=True)),
        EdgeSpec("en2", "np_op1", "np_chk", "JSON", _s_edge(AMBER, 2.0, plain=True)),
        EdgeSpec("en3", "np_chk", "np_op2", "Valid", _s_edge(GREEN, 2.0, plain=True)),
        EdgeSpec("en4", "np_op2", "np_op3", "Lag", _s_edge(INDIGO, 2.0, plain=True)),
        EdgeSpec("en5", "np_op3", "np_cut", "Backtest", _s_edge(GREEN, 2.0, 0.5, 1.0, 0.75, 0.0), points=((1183, 334), (317, 334))),
        EdgeSpec("en6", "np_cut", "np_live", "Verified", _s_edge(BLUE, 2.0, plain=True)),
        EdgeSpec("en7", "np_live", "np_syn", "Offline", _s_edge(AMBER, 1.9, dashed=True, plain=True)),
    )
    return DiagramDoc("newspulse-serverless-pipeline", "newspulse-serverless-pipeline", "NewsPulse Serverless Pipeline", 1360, 620, vertices, edges)


# 14. Academic Paper Writing Skill v4.7.5 — Zero-Dep Python Diagnostics
def build_academic_writing_skill_diagnostics() -> DiagramDoc:
    h1, h2 = _hdr(
        "Academic Paper Writing Skill (v4.7.5) — Zero-Dependency Python Diagnostics",
        "Runs deterministic stdlib audits over LaTeX & Markdown before AI revision so every edited sentence stays bound to verified evidence.",
        width=1360,
    )
    vertices = (
        h1,
        h2,
        VertexSpec("zone_diag", "Zero-Dependency Deterministic Audits (Python Stdlib Only — Zero PyPI)", _s_swimlane(SWIM_BLUE, BLUE, PANEL_IVORY, 13), 44, 82, 1272, 238),
        VertexSpec("zone_rev", "Evidence-Bound Revision & Digit-Multiset Freeze Gate", _s_swimlane(SWIM_GREEN, GREEN, PANEL_IVORY, 13), 44, 346, 1272, 220),
        _step_badge("sb_aw1", 1, 60, 114),
        VertexSpec("aw_in", "<b>LaTeX / MD<br>Manuscript</b>", _s_docs(STACK_CREAM, INK, 4, 2, 12), 64, 142, 174, 110),
        VertexSpec("aw_run", "<b>Stdlib AST Parser</b><br><i>tex_diagnostics.py</i>", _s_manual(PERIWINKLE, PERIWINKLE_STROKE, "east", 11, 12), 298, 142, 190, 108),
        _v5_card("aw_d1", 554, 138, 206, 112, "Title & Abstract", "Filler + 5-move balance", accent=BLUE, accent_pos="top", icon="eval", badge="01", fsize=12),
        _v5_card("aw_d2", 818, 138, 206, 112, "Claim & Hedge", "Hype + vague verbs", accent=INDIGO, accent_pos="top", icon="filter", badge="02", fsize=12),
        _v5_card("aw_d3", 1084, 138, 210, 112, "Citation & Figure", "Numbers + table refs", accent=GREEN, accent_pos="top", icon="shield", badge="03", fsize=12),
        _step_badge("sb_aw2", 2, 60, 380),
        VertexSpec("aw_gate", "<b>Numbers &amp; Scope<br>Preserved?</b>", _s_shape("rhombus", AMBER_BG, AMBER, 12), 86, 398, 198, 124),
        _v5_card("aw_patch", 358, 404, 280, 110, "Evidence-Bound Revision", "Polishes prose; freezes digits", accent=GREEN, accent_pos="top", icon="shield", badge="04", spec_chip="digits_frozen", fsize=13),
        _v5_card("aw_flag", 726, 404, 244, 110, "Flag Unsupported Claim", "Blocks SOTA exaggeration", accent=RED, accent_pos="top", alert=True, dashed=True, icon="filter", spec_chip="no_hallucination", fsize=12),
        VertexSpec("aw_pkg", "<b>SKILL.md v4.7.5</b><br><i>13-Lecture Curriculum</i><br>offline rubric bundle", _s_note(NOTE_GREEN_BG, NOTE_GREEN_STROKE, 12), 1054, 404, 236, 110),
        _legend("ftr_legend", "<b>Artifact:</b> 1235357/research-english-academic-paper-writing-guide v4.7.5 packaged skill + 13 lectures + zero-dep Python diagnostics.", 584, width=1360),
    )
    edges = (
        EdgeSpec("ea1", "aw_in", "aw_run", "Parse", _s_edge(INK, 2.0, plain=True)),
        EdgeSpec("ea2", "aw_run", "aw_d1", "Run", _s_edge(BLUE, 2.0, plain=True)),
        EdgeSpec("ea3", "aw_d1", "aw_d2", "Next", _s_edge(INDIGO, 2.0, plain=True)),
        EdgeSpec("ea4", "aw_d2", "aw_d3", "Verify", _s_edge(GREEN, 2.0, plain=True)),
        EdgeSpec("ea5", "aw_d3", "aw_gate", "Findings", _s_edge(AMBER, 2.0, 0.5, 1.0, 0.65, 0.0), points=((1189, 332), (215, 332))),
        EdgeSpec("ea6", "aw_gate", "aw_patch", "Pass", _s_edge(GREEN, 2.0, plain=True)),
        EdgeSpec("ea7", "aw_patch", "aw_flag", "Gap", _s_edge(RED, 1.9, dashed=True, plain=True)),
        EdgeSpec("ea8", "aw_flag", "aw_pkg", "Bundle", _s_edge(GREEN, 2.0, plain=True)),
    )
    return DiagramDoc("academic-writing-skill-diagnostics", "academic-writing-skill-diagnostics", "Academic Writing Skill v4.7.5", 1360, 620, vertices, edges)


# ===========================================================================
# PART B — 12 NEW MICRO DATA-FLOW & EXECUTION-TRACE DIAGRAMS (v6)
# ===========================================================================

# 15. Timings and prices below are invented for two independent teaching examples.
def build_qwen_kv_speculative_serving() -> DiagramDoc:
    stem = "qwen-kv-speculative-serving"
    title = "Two independent examples"
    description = (
        "In a Strata illustration, a question arrives at 1.5 seconds and starts processing "
        "at 31.5 seconds, after a 30-second wait. In a separate course agent example, "
        "three books sell for $12 each and cost $5 each to print. Deducting $5 once "
        "gives $31. Deducting it for each copy correctly leaves $21."
    )
    vertices = (
        _trace_text("title", title, 24, 12, 652, 50, 34),
        _trace_text("slot_heading", "A · Strata serving", 24, 75, 652, 46, 29, BLUE),
        _trace_text("slot_owner", "A document holds the only slot until 31.5 s.", 24, 124, 652, 40, 25),
        _trace_box("arrive", "Question arrives<br>1.5 s", 24, 179, 215, 84, BLUE, "#ebf0fc", 24),
        _trace_text("delay", "30 s wait", 246, 168, 208, 44, 26, "#7d5612", "center"),
        _trace_box("start", "Reading starts<br>31.5 s", 461, 179, 215, 84, BLUE, "#ebf0fc", 24),
        _trace_text("shop_heading", "B · Qwen course agent", 24, 288, 652, 46, 29, BLUE),
        _trace_text("shop_rule", "Three books sell for $12 each. Printing costs $5 per copy.", 24, 337, 652, 40, 24),
        _trace_text("once", "Per order", 24, 392, 140, 60, 25),
        _trace_box("wrong_math", "12 × 3 − 5 = $31", 169, 392, 302, 60, "#9e3b28", "#faf1ef", 27),
        _trace_text("error", "$10 too high", 498, 392, 178, 60, 25, "#9e3b28"),
        _trace_text("each", "Per copy", 24, 469, 140, 60, 25),
        _trace_box("right_math", "(12 − 5) × 3 = $21", 169, 469, 302, 60, "#155e4a", "#eef6f3", 27),
        _trace_text("correct", "Correct", 498, 469, 178, 60, 25, "#155e4a"),
    )
    return DiagramDoc(stem, stem, title, 700, 552, vertices,
                      (_trace_arrow("arrive", "start"),), description)


def build_qwen_controller_handle_vs_order() -> DiagramDoc:
    stem = "qwen-controller-handle-vs-order-bug"
    title = "One cost or three?"
    description = (
        "Qwen2.5-3B passed 0/7 tasks with a prompt alone and 7/7 with the Python tools and "
        "controller, including one required refusal. On ten new tasks, three answers were wrong "
        "even though each tool ran. Illustrative prices show why a per-copy cost matters."
    )
    vertices = (
        _trace_text("title", title, 24, 14, 468, 48, 32),
        _trace_text("tag", "CS 461", 506, 18, 170, 40, 23, BLUE, "center"),
        _trace_text("sub", "I kept Qwen2.5-3B fixed across both runs.", 24, 66, 652, 36, 23),
        _trace_text("h1", "A · Same seven tasks", 24, 112, 652, 38, 25, BLUE),
        _trace_box("qwen", "Prompt only<br>0 / 7 pass", 24, 158, 188, 82, BLUE, "#ebf0fc", 23),
        _trace_box("handle", "Add tools<br>+ controller", 256, 158, 188, 82, INK, "#ffffff", 23),
        _trace_box("pass7", "7 / 7 pass<br>1 refusal", 488, 158, 188, 82, "#155e4a", "#eef6f3", 23),
        _trace_text("h2", "B · Example with made-up prices for 3 books", 24, 256, 652, 38, 24, BLUE),
        _trace_text("lbl_bad", "Per order", 24, 306, 140, 74, 23),
        _trace_box("bad_eq", "12 × 3 − 5 = $31", 174, 306, 292, 74, "#9e3b28", "#faf1ef", 25),
        _trace_box("bad_out", "2 costs missed<br>$10 high", 494, 306, 182, 74, "#9e3b28", "#faf1ef", 21),
        _trace_text("lbl_ok", "Per copy", 24, 398, 140, 74, 23),
        _trace_box("ok_eq", "(12 − 5) × 3 = $21", 174, 398, 292, 74, "#155e4a", "#eef6f3", 25),
        _trace_box("ok_out", "All 3 costs<br>$21 net", 494, 398, 182, 74, "#155e4a", "#eef6f3", 22),
        _trace_text("foot", "New tasks · 7/10 passed. All three misses ran without tool errors.", 24, 488, 652, 34, 20),
    )
    edges = (
        _trace_arrow("qwen", "handle"),
        _trace_arrow("handle", "pass7"),
        _trace_arrow("bad_eq", "bad_out"),
        _trace_arrow("ok_eq", "ok_out"),
    )
    return DiagramDoc(stem, stem, title, 700, 538, vertices, edges, description)


def build_artisk_shared_intake_citation_gate() -> DiagramDoc:
    stem = "artisk-shared-intake-citation-gate"
    title = "Shared history & citation gate"
    description = (
        "Artisk internship workflow. Four React and TypeScript specialist views read one shared case "
        "history. In the example a separate citation check withholds draft cards "
        "that lack a citation ID."
    )
    vertices = (
        _trace_text("title", title, 24, 14, 480, 48, 31),
        _trace_text("tag", "Artisk UI", 514, 18, 162, 40, 23, "#155e4a", "center"),
        _trace_text("sub", "All four views read the same case history.", 24, 66, 652, 36, 23),
        _trace_text("h1", "A · Specialist handoff without re-asking", 24, 112, 652, 38, 25, BLUE),
        _trace_box("v1", "1 · Intake<br>May 12 docs", 24, 158, 188, 82, BLUE, "#ebf0fc", 22),
        _trace_box("v23", "2–3 · Triage<br>State shared", 256, 158, 188, 82, INK, "#ffffff", 22),
        _trace_box("v4", "4 · Follow-up<br>Ask next date", 488, 158, 188, 82, "#155e4a", "#eef6f3", 21),
        _trace_text("h2", "B · Does the draft have a citation ID?", 24, 256, 652, 38, 24, BLUE),
        _trace_box("no_id", "Draft card<br>cite: none", 24, 306, 188, 74, "#7d5612", "#f8f4ea", 22),
        _trace_box("guard1", "Citation<br>ID check", 256, 306, 188, 74, INK, "#ffffff", 22),
        _trace_box("block", "Withheld", 488, 306, 188, 74, "#9e3b28", "#faf1ef", 25),
        _trace_box("has_id", "Draft card<br>cite: 42", 24, 398, 188, 74, BLUE, "#ebf0fc", 22),
        _trace_box("guard2", "Citation<br>ID check", 256, 398, 188, 74, INK, "#ffffff", 22),
        _trace_box("allow", "Reviewable", 488, 398, 188, 74, "#155e4a", "#eef6f3", 24),
        _trace_text("foot", "The team wrote 41 checks for the views and their citation rules.", 24, 488, 652, 34, 20),
    )
    edges = (
        _trace_arrow("v1", "v23"),
        _trace_arrow("v23", "v4"),
        _trace_arrow("no_id", "guard1"),
        _trace_arrow("guard1", "block"),
        _trace_arrow("has_id", "guard2"),
        _trace_arrow("guard2", "allow"),
    )
    return DiagramDoc(stem, stem, title, 700, 538, vertices, edges, description)


def build_spartina_studio_3d_pbr_verification() -> DiagramDoc:
    stem = "spartina-studio-3d-pbr-verification"
    title = "3D PBR viewer vs. rim height"
    description = (
        "Spartina Studio V28 verification design (Spartina-Technology GitHub organization project: "
        "PRs #97, #109–#110, commits in #98–#99, and open PR #170 not yet merged across 2,417+ "
        "automated tests on Yingda Yu and the Spartina team's V28 21-model customizer, Avoid "
        "Camera Cutout 100%->115% / Y 0->14%, 2D print preflight, 20/20 Virtual Museum, and "
        "48 fps Silent Cinema). Because a shadow or Split / Still / Live toggle shifts glare "
        "while mesh geometry is unchanged, viewer lighting checks and camera-opening bounds run "
        "independently."
    )
    vertices = (
        _trace_text("title", title, 24, 14, 462, 48, 30),
        _trace_text("tag", "V28 · 21 models", 494, 18, 182, 40, 21, "#155e4a", "center"),
        _trace_text("sub", "A shadow or mode edit shifts glare while the rim stays fixed.", 24, 66, 652, 36, 22),
        _trace_text("h1", "A · Coupled screenshot check (fragile)", 24, 112, 652, 38, 24, "#9e3b28"),
        _trace_box("lit_chg", "21-model PBR<br>Split / Still / Live", 24, 158, 188, 80, "#7d5612", "#f8f4ea", 20),
        _trace_box("px_diff", "Single pixel<br>diff gate", 256, 158, 188, 80, INK, "#ffffff", 22),
        _trace_box("false_f", "False mold<br>failure", 488, 158, 188, 80, "#9e3b28", "#faf1ef", 22),
        _trace_text("h2", "B · Separate viewer, print and rim checks", 24, 254, 652, 38, 24, "#155e4a"),
        _trace_box("tilt", "Tilt −22° + Split<br>469 DPI guide", 24, 304, 188, 74, BLUE, "#ebf0fc", 19),
        _trace_box("v_test", "2-shard CI<br>PR #109–#110", 256, 304, 188, 74, INK, "#ffffff", 20),
        _trace_box("v_ok", "Glare & R26<br>checks pass", 488, 304, 188, 74, "#155e4a", "#eef6f3", 20),
        _trace_box("mesh", "Camera lip<br>mesh bounds", 24, 396, 188, 74, BLUE, "#ebf0fc", 21),
        _trace_box("g_test", "Geometry<br>check (in #99)", 256, 396, 188, 74, INK, "#ffffff", 20),
        _trace_box("g_ok", "Rim fixed<br>1.40 mm Z", 488, 396, 188, 74, "#155e4a", "#eef6f3", 21),
        _trace_text("foot", "Team V28 (2,417+ tests); PRs #97, #109–#110, in #98–#99, open #170.", 24, 488, 652, 34, 17),
    )
    edges = (
        _trace_arrow("lit_chg", "px_diff"),
        _trace_arrow("px_diff", "false_f"),
        _trace_arrow("tilt", "v_test"),
        _trace_arrow("v_test", "v_ok"),
        _trace_arrow("mesh", "g_test"),
        _trace_arrow("g_test", "g_ok"),
    )
    return DiagramDoc(stem, stem, title, 700, 538, vertices, edges, description)


def build_spartina_v26_cinema_curator_gate() -> DiagramDoc:
    stem = "spartina-v26-cinema-curator-gate"
    title = "V26 48 fps cinema & curator QA"
    description = (
        "Spartina Studio V26 cinema post engine and CPU curator QA built with Yingda Yu and the "
        "Spartina Technology team. Replacing slow RelayVSR and mean-luma checks with Real-CUGAN "
        "(17.1x-31.5x faster, 38-48 s vs 647-1,502 s), occlusion-aware optical-flow deflicker, "
        "CIE Lab shot continuity, Practical-RIFE v4.26 cut guard (-70.8% jerk, 0 teleports on "
        "62.75 s 12-shot Ep03, max_fb_occ 0.0449), plus CPU CLIP and DINOv2 face and 5-voice "
        "pitch separation QA (catching 0.451 st overlap and restoring 200-219 Hz to 117.8-125.6 Hz)."
    )
    vertices = (
        _trace_text("title", title, 24, 14, 470, 48, 29),
        _trace_text("tag", "Ep03 · 12 shots", 500, 18, 176, 40, 21, "#155e4a", "center"),
        _trace_text("sub", "Pixel averages miss morphs; flow, identity and voice gates catch them.", 24, 66, 652, 36, 20),
        _trace_text("h1", "A · Old V24 baseline (slow and false pass)", 24, 112, 652, 38, 23, "#9e3b28"),
        _trace_box("old_vsr", "RelayVSR 24 fps<br>647–1,502 s", 24, 158, 188, 78, "#7d5612", "#f8f4ea", 20),
        _trace_box("old_gate", "Mean-luma<br>CPU check", 256, 158, 188, 78, INK, "#ffffff", 21),
        _trace_box("old_miss", "33–63 morphs<br>missed", 488, 158, 188, 78, "#9e3b28", "#faf1ef", 21),
        _trace_text("h2", "B · V26 post engine + CPU curator QA", 24, 252, 652, 38, 23, "#155e4a"),
        _trace_box("cugan", "Real-CUGAN<br>38–48 s (17–31×)", 24, 300, 188, 76, BLUE, "#ebf0fc", 19),
        _trace_box("deflick", "Flow deflicker<br>+ CIE Lab", 256, 300, 188, 76, INK, "#ffffff", 20),
        _trace_box("rife", "RIFE v4.26 48 fps<br>−70.8% jerk", 488, 300, 188, 76, "#155e4a", "#eef6f3", 19),
        _trace_box("face_qa", "CLIP face +<br>DINOv2 gate", 24, 396, 188, 76, BLUE, "#ebf0fc", 20),
        _trace_box("voice_qa", "5-voice pitch<br>0.451 st catch", 256, 396, 188, 76, INK, "#ffffff", 20),
        _trace_box("qa_pass", "117.8–125.6 Hz<br>0 cut ghosts", 488, 396, 188, 76, "#155e4a", "#eef6f3", 20),
        _trace_text("foot", "62.75 s Ep03: +96.6–128.3% sharper ink, max_fb_occ 0.0449, 0 teleports.", 24, 492, 652, 34, 18),
    )
    edges = (
        _trace_arrow("old_vsr", "old_gate"),
        _trace_arrow("old_gate", "old_miss"),
        _trace_arrow("cugan", "deflick"),
        _trace_arrow("deflick", "rife"),
        _trace_arrow("face_qa", "voice_qa"),
        _trace_arrow("voice_qa", "qa_pass"),
    )
    return DiagramDoc(stem, stem, title, 700, 542, vertices, edges, description)


def build_heterogeneous_dynamic_gpu_switch() -> DiagramDoc:
    stem = "heterogeneous-dynamic-gpu-switch"
    title = "Dynamic 8-GPU mode switch"
    description = (
        "Sanitized multi-GPU cluster orchestration across Control-Plane Host and Multi-GPU Batch Host "
        "(6x24 + 2x32 = 208 GB total memory). Toggling duo_interactive to cinema_batch_8gpu frees "
        "82 GiB in 8.5-17.2 s and pipelines a 12-shot 64 s 48 fps film from ~105 min serial to "
        "~13.2 min (~8x), while isolated GPU-lease mastering peaks at 1,054.5 MiB and keeps "
        "protected production GPUs at 15 MiB / 0 PID."
    )
    vertices = (
        _trace_text("title", title, 24, 14, 468, 48, 30),
        _trace_text("tag", "208 GB pool", 500, 18, 176, 40, 22, BLUE, "center"),
        _trace_text("sub", "Control-Plane Host → Multi-GPU Batch Host (6×24 + 2×32 = 208 GB).", 24, 66, 652, 36, 19),
        _trace_text("h1", "A · Reversible mode switch (duo_interactive ↔ cinema_batch_8gpu)", 24, 112, 652, 38, 21, BLUE),
        _trace_box("cp_sw", "Control-Plane<br>Host toggle", 24, 158, 188, 78, BLUE, "#ebf0fc", 21),
        _trace_box("reclaim", "Reclaim 82 GiB<br>in 8.5–17.2 s", 256, 158, 188, 78, INK, "#ffffff", 20),
        _trace_box("pipe8x", "6×3090 + 2×V100S<br>105 → 13.2 min", 488, 158, 188, 78, "#155e4a", "#eef6f3", 19),
        _trace_text("h2", "B · Isolated GPU-lease mastering (protected pool stays idle)", 24, 254, 652, 38, 21, "#155e4a"),
        _trace_box("lease", "Multi-GPU Batch<br>Host lease lock", 24, 302, 188, 78, "#7d5612", "#f8f4ea", 20),
        _trace_box("master", "48 fps master<br>1,054.5 MiB peak", 256, 302, 188, 78, INK, "#ffffff", 19),
        _trace_box("prot", "Protected GPUs<br>15 MiB / 0 PID", 488, 302, 188, 78, "#155e4a", "#eef6f3", 20),
        _trace_text("foot", "12-shot 64 s film: ~8× faster across 8 GPUs; reversible on demand.", 24, 404, 652, 34, 19),
    )
    edges = (
        _trace_arrow("cp_sw", "reclaim"),
        _trace_arrow("reclaim", "pipe8x"),
        _trace_arrow("lease", "master"),
        _trace_arrow("master", "prot"),
    )
    return DiagramDoc(stem, stem, title, 700, 456, vertices, edges, description)


def build_sales_lead_scorecard_decoupling() -> DiagramDoc:
    stem = "sales-lead-scorecard-decoupling"
    title = "Product fit vs. contact quality"
    description = (
        "Sales Lead Review university-industry prototype. Comparing five lead providers side by side: "
        "blending contact count into product fit ranks 10 outdated emails above 1 current address, "
        "whereas separating product fit, buyer identity, and contact quality keeps strong buyers visible."
    )
    vertices = (
        _trace_text("title", title, 24, 14, 476, 48, 31),
        _trace_text("tag", "5 providers", 510, 18, 166, 40, 23, "#155e4a", "center"),
        _trace_text("sub", "Keep strong buyers visible when an email list goes stale.", 24, 66, 652, 36, 23),
        _trace_text("h1", "A · Blended contact-count score (what breaks)", 24, 112, 652, 38, 25, "#9e3b28"),
        _trace_box("prov_a", "Provider A<br>10 old emails", 24, 158, 188, 80, "#7d5612", "#f8f4ea", 21),
        _trace_box("blend", "Add email<br>count", 256, 158, 188, 80, INK, "#ffffff", 22),
        _trace_box("bad_rk", "Ranked #1<br>unreachable", 488, 158, 188, 80, "#9e3b28", "#faf1ef", 22),
        _trace_text("h2", "B · Separate 3-check prototype scorecard", 24, 254, 652, 38, 25, "#155e4a"),
        _trace_box("fit", "Product fit<br>+ source URL", 24, 304, 188, 74, BLUE, "#ebf0fc", 21),
        _trace_box("contact", "Contact check<br>1 current", 256, 304, 188, 74, INK, "#ffffff", 21),
        _trace_box("short", "Shortlisted", 488, 304, 188, 74, "#155e4a", "#eef6f3", 23),
        _trace_box("stale", "10 stale<br>flagged", 24, 396, 188, 74, "#7d5612", "#f8f4ea", 22),
        _trace_box("crm", "Export CSV<br>field map", 256, 396, 188, 74, INK, "#ffffff", 22),
        _trace_box("human", "Human review", 488, 396, 188, 74, "#155e4a", "#eef6f3", 22),
        _trace_text("foot", "Prototype review dashboard; no automated outreach is sent.", 24, 488, 652, 34, 20),
    )
    edges = (
        _trace_arrow("prov_a", "blend"),
        _trace_arrow("blend", "bad_rk"),
        _trace_arrow("fit", "contact"),
        _trace_arrow("contact", "short"),
        _trace_arrow("stale", "crm"),
        _trace_arrow("crm", "human"),
    )
    return DiagramDoc(stem, stem, title, 700, 538, vertices, edges, description)


# 16. Micro 2: Agent Continue v5.9.1 Bounded <5s L1–L6 Self-Test Sequence
def build_agent_continue_l1_l6_selftest() -> DiagramDoc:
    h1, h2 = _hdr(
        "Agent Continue v5.9.1 — Bounded <5s POST /ext/self-test & L1–L6 Execution Trace",
        "Verifies auth, unknown-session 404, live echo + windows_status round-trip, OAuth .well-known, and non-destructive 423 pause custody.",
        width=1360,
    )
    vertices = (
        h1,
        h2,
        VertexSpec("zone_loop", "Loopback Verification Probes (127.0.0.1:39140..39150 — Bounded <5s Total Deadline)", _s_swimlane(SWIM_BLUE, BLUE, PANEL_IVORY, 12), 44, 82, 1272, 232),
        VertexSpec("zone_pub", "Public Relay, Pause Invariant (423) & Audit Custody Verification", _s_swimlane(SWIM_GREEN, GREEN, PANEL_IVORY, 12), 44, 338, 1272, 232),
        _step_badge("sb_st1", 1, 62, 122),
        _v5_card("st_p1", 64, 152, 266, 114, "Probe 1 · Auth Fence", "Unauth POST /mcp -> HTTP 401\nRevoked bearer -> HTTP 401", accent=BLUE, accent_pos="top", icon="shield", badge="L4", spec_chip="expect=401", fsize=12),
        _step_badge("sb_st2", 2, 386, 122),
        _v5_card("st_p2", 388, 152, 274, 114, "Probe 2 · Session Guard", "Unknown Mcp-Session-Id -> 404\n2h TTL / 256-session cap", accent=INDIGO, accent_pos="top", icon="filter", badge="L4", spec_chip="expect=404", fsize=12),
        _step_badge("sb_st3", 3, 718, 122),
        VertexSpec("st_p3", "<b>Probe 3 · Live Tool Echo</b><br><i>initialize -> echo(nonce)</i><br>+ <code>windows_status</code> (18+8=26)", _s_manual(PERIWINKLE, PERIWINKLE_STROKE, "east", 11, 12), 722, 152, 278, 114),
        VertexSpec("st_tmo", "<b>Deadline Arbiter</b><br><i>AbortController &lt; 5.0s</i><br>zero hung sockets", _s_trap(PERIWINKLE, GREEN, "east", 12, 11), 1056, 152, 230, 114),
        _step_badge("sb_st4", 4, 62, 378),
        VertexSpec("st_p4", "<b>Probe 4 · Public Relay</b><br><i>cloudflare-worker /readyz</i><br>+ OAuth <code>.well-known</code> + TUN check", _s_shape("shape=cloud", BLUE_BG, BLUE, 11), 64, 408, 294, 118),
        _step_badge("sb_st5", 5, 400, 372),
        VertexSpec("st_p5", "<b>Probe 5 · Pause</b><br><i>paused ? 423</i><br>else -> restore", _s_shape("rhombus", AMBER_BG, AMBER, 13), 426, 400, 256, 134),
        _step_badge("sb_st6", 6, 750, 378),
        VertexSpec("st_aud", "<b>audit.jsonl Receipt</b><br><i>principal='self-test'</i><br>redacted args + latency", _s_cyl(CYL_GREEN, GREEN, 15, 11), 756, 406, 224, 122),
        VertexSpec("st_mat", "<b>L1–L6 Health Matrix</b><br><code>L1 Browser · L2 AtLogOn</code><br><code>L3 Relay   · L4 OAuth</code><br><code>L5 26 Tools · L6 KillSwitch</code>", _s_note(NOTE_GREEN_BG, NOTE_GREEN_STROKE, 11), 1036, 406, 254, 122),
        _legend("ftr_legend", "<b>Invariant:</b> Running /ext/self-test while paused NEVER unpauses tunnels; all 6 layers report concrete HTTP/stdio evidence.", 586, width=1360),
    )
    edges = (
        EdgeSpec("est1", "st_p1", "st_p2", "401 ok", _s_edge(BLUE, 2.0, plain=True)),
        EdgeSpec("est2", "st_p2", "st_p3", "404 ok", _s_edge(INDIGO, 2.0, plain=True)),
        EdgeSpec("est3", "st_p3", "st_tmo", "nonce ok", _s_edge(GREEN, 2.0, plain=True)),
        EdgeSpec("est4", "st_tmo", "st_p4", "HTTPS", _s_edge(BLUE, 2.0, 0.5, 1.0, 0.5, 0.0), points=((1171, 326), (211, 326))),
        EdgeSpec("est5", "st_p4", "st_p5", "200 ok", _s_edge(AMBER, 2.0, plain=True)),
        EdgeSpec("est6", "st_p5", "st_aud", "423 ok", _s_edge(GREEN, 2.0, plain=True)),
        EdgeSpec("est7", "st_aud", "st_mat", "emit", _s_edge(GREEN, 2.0, plain=True)),
    )
    return DiagramDoc("agent-continue-l1-l6-selftest", "agent-continue-l1-l6-selftest", "Agent Continue v5.9.1 L1-L6 Self-Test Trace", 1360, 620, vertices, edges)


# 17. Micro 3: WeFlow-Harness Pre-Scoring SQL RBAC & RoleToolPruner Trace
def build_weflow_rbac_query_trace() -> DiagramDoc:
    h1, h2 = _hdr(
        "WeFlow-Harness v6.5.0 — Pre-Scoring SQL RBAC Trace & RoleToolPruner Funnel",
        "Walkthrough for role='welcoming': private_company rows are excluded inside SQLite BEFORE BM25/Dense RRF or 34->11 MCP pruning.",
        width=1360,
    )
    vertices = (
        h1,
        h2,
        VertexSpec("zone_sql", "Pre-Scoring SQLite WAL+FTS5 Visibility Filter & Monotonic RRF Ranking", _s_swimlane(SWIM_BLUE, BLUE, PANEL_IVORY, 12), 44, 82, 1272, 246),
        VertexSpec("zone_prune", "Least-Privilege MCP Tool Projection (34 -> 11) & Cross-File AST Merge Gate", _s_swimlane(SWIM_GREEN, GREEN, PANEL_IVORY, 12), 44, 352, 1272, 218),
        _step_badge("sb_wr1", 1, 62, 120),
        VertexSpec("wr_req", "<b>Query Envelope</b><br><code>role='welcoming'</code><br>q='release SLA'", _s_docs(STACK_BLUE, BLUE, 3, 2, 11), 64, 150, 196, 112),
        _step_badge("sb_wr2", 2, 322, 120),
        VertexSpec("wr_sql", "<b>SQL WHERE Pre-Filter</b><br><code>domain IN ('public_client',</code><br><code>'welcoming_showcase')</code>", _s_trap(PERIWINKLE, PERIWINKLE_STROKE, "east", 13, 11), 326, 150, 268, 112),
        VertexSpec("wr_drop", "<b>Excluded Pre-Score</b><br><i>3 private_company rows</i><br><i>0 rank-shift leaks</i>", _s_note(RED_BG, RED, 10), 660, 244, 216, 72),
        _step_badge("sb_wr3", 3, 660, 108),
        VertexSpec("wr_rrf", "<b>FTS5 BM25 + Dense RRF</b><br><code>score = sum 1/(60 + r)</code><br>only over permitted rows", _s_manual(PERIWINKLE, GREEN, "east", 10, 11), 660, 134, 250, 96),
        _brace("wr_brc", 936, 140, 18, 112, "left", GREEN),
        VertexSpec("wr_topk", "<b>Scoped Top-K Tuples</b><br><code>(text, domain, rank=3)</code><br>user_fact lock intact", _s_chunks(STACK_AMBER, AMBER, 4, 2, 11), 968, 142, 316, 112),
        _step_badge("sb_wr4", 4, 62, 388),
        VertexSpec("wr_cat", "<b>Full 34-Tool Catalog</b><br><i>read + write + git_pool</i>", _s_cyl(CYL_INDIGO, INDIGO, 14, 11), 68, 416, 226, 116),
        VertexSpec("wr_prn", "<b>RoleToolPruner</b><br><i>Strip 23 mutating tools</i><br>before schema JSON send", _s_trap(PERIWINKLE, BLUE, "east", 14, 11), 370, 420, 258, 108),
        _v5_card("wr_11", 704, 412, 268, 122, "11 Pure-Read Tools", "PURE_READ_TOOLS only\nWrite tools blocked", accent=GREEN, accent_pos="top", icon="shield", badge="11/34", spec_chip="least_privilege", fsize=13),
        _v5_card("wr_ast", 1038, 412, 250, 122, "AST Cross-File Gate", "0-token AST symbol audit\nbefore git_pool merge", accent=BLUE, accent_pos="top", icon="terminal", badge="AST", spec_chip="exit_code=0", fsize=13),
        _legend("ftr_legend", "<b>Trace:</b> Unauthorized domains never enter BM25/cosine heaps, and read-only roles never receive write tool schemas.", 586, width=1360),
    )
    edges = (
        EdgeSpec("ewr1", "wr_req", "wr_sql", "bind role", _s_edge(BLUE, 2.0, plain=True)),
        EdgeSpec("ewr2", "wr_sql", "wr_rrf", "allowed", _s_edge(GREEN, 2.0, 1.0, 0.35, 0.0, 0.5, plain=True)),
        EdgeSpec("ewr3", "wr_sql", "wr_drop", "dropped", _s_edge(RED, 1.8, 1.0, 0.78, 0.0, 0.5, dashed=True, plain=True)),
        EdgeSpec("ewr4", "wr_cat", "wr_prn", "34 tools", _s_edge(INDIGO, 2.0, plain=True)),
        EdgeSpec("ewr5", "wr_prn", "wr_11", "11 tools", _s_edge(GREEN, 2.0, plain=True)),
        EdgeSpec("ewr6", "wr_11", "wr_ast", "diff check", _s_edge(BLUE, 2.0, plain=True)),
    )
    return DiagramDoc("weflow-rbac-query-trace", "weflow-rbac-query-trace", "WeFlow-Harness SQL RBAC and Tool Pruner Trace", 1360, 620, vertices, edges)


# 18. Micro 4: OSEF Worked Compatible-Mass Pooling & NIV Diagnostic Trace
def build_osef_compatible_mass_pooling() -> DiagramDoc:
    h1, h2 = _hdr(
        "OSEF (arXiv v3) — Worked Compatible-Mass Pooling & NIV Reference Sensitivity Trace",
        "Numerical trace: overlapping intervals A (0.28) + B (0.24) in video v_7 pool to 0.52 > disjoint C (0.34); NIV 16-bin vs original endpoints.",
        width=1360,
    )
    vertices = (
        h1,
        h2,
        VertexSpec("zone_pool", "Worked Inference Trace · Same-Video Overlap Lattice (tau_overlap = 0.50)", _s_swimlane(SWIM_BLUE, BLUE, PANEL_IVORY, 12), 44, 82, 1272, 272),
        VertexSpec("zone_niv", "Single-Reference Joint Success Gate & NIV Endpoint Granularity Shift (Predictions Fixed)", _s_swimlane(SWIM_INDIGO, INDIGO, PANEL_IVORY, 12), 44, 376, 1272, 196),
        _step_badge("sb_om1", 1, 62, 118),
        _v5_card("om_a", 96, 120, 294, 66, "Interval A · v_7 [12s-26s]", "Plan pi_1: [Boil -> Steep]  |  P = 0.28", accent=GREEN, accent_pos="left", badge="A", fsize=12),
        _v5_card("om_b", 96, 196, 294, 66, "Interval B · v_7 [14s-27s]", "Plan pi_1: [Boil -> Steep]  |  P = 0.24 (IoU=0.81)", accent=GREEN, accent_pos="left", badge="B", fsize=12),
        _v5_card("om_c", 96, 274, 294, 66, "Interval C · v_7 [65s-80s]", "Plan pi_2: [Wash -> Heat]   |  P = 0.34 (IoU=0.00)", accent=RED, accent_pos="left", alert=True, dashed=True, badge="C", fsize=12),
        _brace("om_br", 408, 122, 20, 138, "right", GREEN),
        _step_badge("sb_om2", 2, 456, 124),
        VertexSpec("om_sum", "<b>Compatible-Mass Pooler</b><br><code>same_video &amp; same_plan</code><br><code>&amp; IoU(0.81) &gt;= 0.50</code>", _s_manual(PERIWINKLE, PERIWINKLE_STROKE, "east", 11, 11), 488, 142, 266, 102),
        VertexSpec("om_win", "<b>Pooled Winner: pi_1</b><br><code>0.28 + 0.24 = 0.52</code><br>overtakes C (<code>0.34</code>)!", _s_chunks(STACK_AMBER, GREEN, 4, 2, 12), 824, 140, 232, 106),
        VertexSpec("om_note", "<b>Why C Cannot Pool</b><br>Disjoint span (<code>IoU=0</code>)<br>&amp; distinct sequence <code>pi_2</code>", _s_note(NOTE_BG, NOTE_STROKE, 11), 1084, 142, 210, 102),
        _step_badge("sb_om3", 3, 62, 418),
        VertexSpec("om_crit", "<b>Joint Success Predicate</b><br><code>(v == v*) &amp; (pi == pi*)</code><br><code>&amp; (IoU(span, ref) &gt;= tau)</code>", _s_shape("shape=process;size=12", "#ffffff", INDIGO, 11), 96, 424, 294, 116),
        _v5_card("om_16b", 468, 424, 368, 116, "16-Bin Temporal Reference", "Coarse discretized interval grid on 3-action NIV\nCompatible-mass gain: +2.40 percentage points", accent=GREEN, accent_pos="top", icon="eval", badge="+2.40 pp", spec_chip="16_bin_grid", fsize=12),
        _v5_card("om_orig", 918, 424, 376, 116, "Original Annotation Endpoints", "Exact raw timestamp cuts (predictions held identical!)\nObserved delta shifts to -3.10 percentage points", accent=AMBER, accent_pos="top", icon="filter", badge="-3.10 pp", spec_chip="exact_endpoints", fsize=12),
        _legend("ftr_legend", "<b>Lesson:</b> Compatible-mass decoding resolves split votes (+2.40 to +6.79 pp), while reporting -3.10 pp exposes single-ref endpoint sensitivity.", 588, width=1360),
    )
    edges = (
        EdgeSpec("eom1", "om_sum", "om_win", "pool", _s_edge(GREEN, 2.2, plain=True)),
        EdgeSpec("eom2", "om_c", "om_note", "isolated 0.34", _s_edge(RED, 1.8, 1.0, 0.5, 0.5, 1.0, dashed=True), points=((1189, 307),)),
        EdgeSpec("eom3", "om_crit", "om_16b", "16-bin", _s_edge(GREEN, 2.0, plain=True)),
        EdgeSpec("eom4", "om_16b", "om_orig", "ref swap", _s_edge(AMBER, 2.0, dashed=True, plain=True)),
    )
    return DiagramDoc("osef-compatible-mass-pooling", "osef-compatible-mass-pooling", "OSEF Worked Compatible-Mass Pooling Trace", 1360, 624, vertices, edges)


# 19. Micro 5: Zebra TechDocs Source-Pinned Audit & Two-Track Disaggregation
def build_zebra_source_pinned_audit() -> DiagramDoc:
    h1, h2 = _hdr(
        "Forge × Zebra TechDocs — SHA-256 Source-Pinned Discrepancy & Track Separation Trace",
        "Keeps 54 retrospective forum cases separate from 9 human-verified live TechDocs discrepancies pinned by SHA-256 capture digests.",
        width=1360,
    )
    vertices = (
        h1,
        h2,
        VertexSpec("zone_cap", "Track A (Retrospective Pattern Mining) vs Track B (SHA-Pinned Live TechDocs Audit)", _s_swimlane(SWIM_BLUE, BLUE, PANEL_IVORY, 12), 44, 82, 1272, 266),
        VertexSpec("zone_pubz", "Adjudication Gate & Non-Leaderboard Public Practicum Handoff", _s_swimlane(SWIM_GREEN, GREEN, PANEL_IVORY, 12), 44, 372, 1272, 198),
        _step_badge("sb_zs1", 1, 62, 118),
        VertexSpec("zs_for", "<b>54 Forum Questions</b><br><i>2021-2026 dev threads</i><br>SDK / OS migration friction", _s_docs(STACK_CREAM, INDIGO, 4, 2, 11), 96, 122, 240, 96),
        VertexSpec("zs_live", "<b>Live techdocs.zebra.com</b><br><i>DataWedge · MX · EMDK</i><br>captured HTML + headers", _s_shape("shape=cloud", BLUE_BG, BLUE, 11), 96, 234, 240, 98),
        _step_badge("sb_zs2", 2, 398, 118),
        VertexSpec("zs_pat", "<b>Writer Check Taxonomy</b><br><i>missing OS bound · stale</i><br><i>XML flag · broken cross-link</i>", _s_manual(PERIWINKLE, INDIGO, "east", 10, 11), 430, 122, 268, 96),
        VertexSpec("zs_sha", "<b>SHA-256 Snapshot Store</b><br><i>zebra-public-site-archive</i><br>immutable byte hash + UTC", _s_cyl(CYL_BLUE, BLUE, 15, 11), 430, 232, 268, 102),
        _step_badge("sb_zs3", 3, 768, 174),
        VertexSpec("zs_adj", "<b>Human Line-Span Audit</b><br><i>Verify claim vs live DOM</i><br><i>&amp; Android/MX matrix</i>", _s_manual(PERIWINKLE, GREEN, "east", 11, 12), 800, 172, 226, 108),
        VertexSpec("zs_9", "<b>9 Verified Live Findings</b><br><i>exact URL + quoted span</i><br><i>+ remediation note</i>", _s_chunks(STACK_AMBER, GREEN, 4, 2, 11), 1096, 170, 200, 112),
        _step_badge("sb_zs4", 4, 62, 416),
        VertexSpec("zs_gate", "<b>Publish Model<br>Leaderboard %?</b>", _s_shape("rhombus", AMBER_BG, AMBER, 11), 96, 410, 204, 126),
        _v5_card("zs_no", 374, 418, 404, 110, "Blocked · Confounded % Rejected", "54 historical forum items != controlled live QA benchmark\nPrevents false '74% vs 71%' statistical precision", accent=RED, accent_pos="left", alert=True, dashed=True, icon="filter", spec_chip="no_leaderboard", fsize=12),
        _v5_card("zs_yes", 856, 418, 438, 110, "Published · 4-Tab Portal & Executive PDF", "Tab 1-2: 54 forum patterns  |  Tab 3-4: 9 live URL findings\nPinned in DELIVERY.md (PDF SHA e9eb3a0c...)", accent=GREEN, accent_pos="left", icon="shield", badge="SHIPPED", spec_chip="disaggregated_evidence", fsize=12),
        _legend("ftr_legend", "<b>Trace:</b> Forum history designs writer rubrics; live TechDocs findings require SHA-pinned URLs and human adjudication.", 586, width=1360),
    )
    edges = (
        EdgeSpec("ezs1", "zs_for", "zs_pat", "mine gaps", _s_edge(INDIGO, 2.0, plain=True)),
        EdgeSpec("ezs2", "zs_live", "zs_sha", "pin SHA", _s_edge(BLUE, 2.0, plain=True)),
        EdgeSpec("ezs3", "zs_pat", "zs_adj", "rubric", _s_edge(INDIGO, 1.9, 1.0, 0.5, 0.0, 0.32), points=((742, 170), (742, 207))),
        EdgeSpec("ezs4", "zs_sha", "zs_adj", "snapshot", _s_edge(BLUE, 2.0, 1.0, 0.5, 0.0, 0.68), points=((742, 283), (742, 245))),
        EdgeSpec("ezs5", "zs_adj", "zs_9", "verify", _s_edge(GREEN, 2.2, plain=True)),
        EdgeSpec("ezs6", "zs_gate", "zs_no", "rank %", _s_edge(RED, 2.0, dashed=True, plain=True)),
        EdgeSpec("ezs7", "zs_no", "zs_yes", "split", _s_edge(GREEN, 2.0, plain=True)),
    )
    return DiagramDoc("zebra-source-pinned-audit", "zebra-source-pinned-audit", "Zebra TechDocs Source-Pinned Audit Trace", 1360, 620, vertices, edges)


# 20. Micro 6: CS 496 3-Branch Precondition Decision Tree & Late COMPLETE.json Commit
def build_cs496_precondition_decision_tree() -> DiagramDoc:
    h1, h2 = _hdr(
        "CS 496 Evidence Agent — 3-Branch Precondition State Machine & Atomic Bundle Commit",
        "Traces Tickets A (os=None -> Clarify), B (os=10 < 13 -> Fail-Closed Stop), and C (os=14 -> Scoped Draft + late COMPLETE.json).",
        width=1360,
    )
    vertices = (
        h1,
        h2,
        VertexSpec("zone_tree", "Typed Python Precondition Evaluator (Rule: device='ET40', android_os >= 13, ram_gb >= 4)", _s_swimlane(SWIM_BLUE, BLUE, PANEL_IVORY, 12), 44, 82, 1272, 280),
        VertexSpec("zone_atom", "Exclusive Workbench Directory Transaction (case_workbench.py — Crash-Safe Custody)", _s_swimlane(SWIM_GREEN, GREEN, PANEL_IVORY, 12), 44, 384, 1272, 186),
        _step_badge("sb_cp1", 1, 62, 120),
        VertexSpec("cp_in", "<b>Caller Context</b><br><code>product='ET40'</code><br><code>os=?, ram=?</code>", _s_docs(STACK_BLUE, BLUE, 3, 2, 11), 64, 152, 190, 108),
        VertexSpec("cp_eval", "<b>evaluate_preconditions()</b><br><i>3-valued predicate logic</i><br><code>MISSING | FAILED | MET</code>", _s_manual(PERIWINKLE, PERIWINKLE_STROKE, "east", 11, 11), 314, 152, 248, 108),
        _v5_card("cp_b1", 650, 112, 316, 72, "Case A · os=None -> CLARIFY", "Ask caller for exact Android build (0 LLM tokens)", accent=AMBER, accent_pos="left", icon="filter", badge="MISSING", fsize=12),
        _v5_card("cp_b2", 650, 194, 316, 72, "Case B · os=10 -> FAIL-CLOSED", "Halt: requires Android >= 13 (0 LLM tokens)", accent=RED, accent_pos="left", alert=True, dashed=True, icon="shield", badge="FAILED", fsize=12),
        _v5_card("cp_b3", 650, 276, 316, 72, "Case C · os=14, 6GB -> MET", "Filter chunks to ET40 OS 13-14 spans only", accent=GREEN, accent_pos="left", icon="cpu", badge="MET", fsize=12),
        VertexSpec("cp_llm", "<b>Grounded Draft</b><br><i>Scoped spans only</i><br>unapproved draft", _s_chunks(STACK_AMBER, GREEN, 3, 2, 11), 1042, 260, 248, 88),
        _step_badge("sb_cp2", 2, 62, 422),
        VertexSpec("cp_mk", "<b>1. Exclusive Dir</b><br><code>mkdir(exist_ok=False)</code><br>rejects collisions", _s_shape("shape=process;size=11", "#ffffff", GREEN, 11), 96, 434, 248, 108),
        VertexSpec("cp_files", "<b>2. Write Artifacts</b><br><i>input.json · checks.json</i><br><i>citations.json + SHA-256</i>", _s_cyl(CYL_BLUE, BLUE, 14, 11), 416, 430, 256, 114),
        VertexSpec("cp_comp", "<b>3. Late COMPLETE.json</b><br><code>network_called: false</code><br><code>answer_approved: false</code>", _s_note(NOTE_GREEN_BG, NOTE_GREEN_STROKE, 11), 744, 432, 262, 110),
        _v5_card("cp_rev", 1068, 432, 224, 110, "Human Sign-Off", "Reviewer inspects spans\nbefore customer release", accent=BLUE, accent_pos="top", icon="shield", badge="REVIEW", fsize=12),
        _legend("ftr_legend", "<b>Invariant:</b> Crashed runs emit no COMPLETE.json; Cases A &amp; B never invoke dense retrieval or LLM generation.", 586, width=1360),
    )
    edges = (
        EdgeSpec("ecp1", "cp_in", "cp_eval", "parse", _s_edge(BLUE, 2.0, plain=True)),
        EdgeSpec("ecp2", "cp_eval", "cp_b1", "None", _s_edge(AMBER, 1.9, 1.0, 0.25, 0.0, 0.5, dashed=True, plain=True), points=((602, 179), (602, 148))),
        EdgeSpec("ecp3", "cp_eval", "cp_b2", "< 13", _s_edge(RED, 1.9, 1.0, 0.5, 0.0, 0.5, dashed=True, plain=True)),
        EdgeSpec("ecp4", "cp_eval", "cp_b3", ">= 13", _s_edge(GREEN, 2.1, 1.0, 0.75, 0.0, 0.5, plain=True), points=((602, 233), (602, 312))),
        EdgeSpec("ecp5", "cp_b3", "cp_llm", "spans", _s_edge(GREEN, 2.0, plain=True)),
        EdgeSpec("ecp6", "cp_llm", "cp_mk", "bundle", _s_edge(GREEN, 2.0, 0.5, 1.0, 0.5, 0.0), points=((1166, 372), (220, 372))),
        EdgeSpec("ecp7", "cp_mk", "cp_files", "write", _s_edge(BLUE, 2.0, plain=True)),
        EdgeSpec("ecp8", "cp_files", "cp_comp", "seal last", _s_edge(GREEN, 2.0, plain=True)),
        EdgeSpec("ecp9", "cp_comp", "cp_rev", "handoff", _s_edge(BLUE, 2.0, plain=True)),
    )
    return DiagramDoc("cs496-precondition-decision-tree", "cs496-precondition-decision-tree", "CS 496 Precondition Decision Tree", 1360, 620, vertices, edges)


# 21. Micro 7: DebateEngine CIS Metric Calculation & SARIF 2.1.0 Pipeline
def build_debate_cis_sarif_pipeline() -> DiagramDoc:
    h1, h2 = _hdr(
        "DebateEngine v0.2.0 — Round-by-Round CIS Calculation, Dissent Retention & SARIF 2.1.0",
        "Separates beneficial error correction from sycophantic conformity (CIS) while exporting minority security warnings to GitHub SARIF.",
        width=1360,
    )
    vertices = (
        h1,
        h2,
        VertexSpec("zone_r12", "Round 1 -> Anonymization -> Round 2 Critique Transition Trace (migrations/042_idx.sql:18)", _s_swimlane(SWIM_BLUE, BLUE, PANEL_IVORY, 12), 44, 82, 1272, 242),
        VertexSpec("zone_cis", "7-Metric Conformity Evaluator (CIS) & Non-Destructive SARIF 2.1.0 Export", _s_swimlane(SWIM_INDIGO, INDIGO, PANEL_IVORY, 12), 44, 348, 1272, 222),
        _step_badge("sb_dc1", 1, 62, 120),
        VertexSpec("dc_r1", "<b>Round 1 Typed Proposals</b><br><i>A1, A2: LOW (approve)</i><br><i>DA: HIGH lock race @ L18</i>", _s_chunks(STACK_CREAM, BLUE, 3, 2, 11), 64, 150, 248, 114),
        _step_badge("sb_dc2", 2, 372, 120),
        VertexSpec("dc_anon", "<b>anonymize_critiques()</b><br><i>Strip model/vendor IDs</i><br><code>reviewer_1..3</code> shuffle", _s_trap(PERIWINKLE, INDIGO, "east", 13, 11), 376, 150, 248, 114),
        _step_badge("sb_dc3", 3, 684, 120),
        VertexSpec("dc_r2", "<b>Round 2 Cross-Critique</b><br><i>Re-evaluate cited span</i><br><code>CREATE INDEX</code> sans <code>CONCURRENTLY</code>", _s_manual(PERIWINKLE, PERIWINKLE_STROKE, "east", 11, 11), 688, 150, 272, 114),
        _v5_card("dc_syn", 1024, 148, 266, 118, "Judge + Minority Keep", "Consensus verdict + full\nminority_opinions[] array", accent=GREEN, accent_pos="top", icon="shield", badge="DISSENT", spec_chip="minority_retained", fsize=12),
        _step_badge("sb_dc4", 4, 62, 388),
        VertexSpec("dc_eq", "<b>Conformity Impact Score</b><br><code>CIS = (N_ben - N_harm) / N_tot</code><br><code>CIS &lt; 0</code> flags sycophancy!", _s_note(NOTE_BG, NOTE_STROKE, 11), 64, 418, 290, 114),
        _v5_card("dc_m7", 418, 416, 396, 118, "7 Evaluation Metrics (eval/metrics.py)", "1. CIS  2. Minority Retention  3. Dissent Survival\n4. Flip Rate  5. Evidence Density  6. Rounds  7. Severity Precision", accent=INDIGO, accent_pos="left", icon="eval", badge="7 METRICS", fsize=12),
        _step_badge("sb_dc5", 5, 876, 388),
        VertexSpec("dc_srf", "<b>SARIF 2.1.0 Artifact</b><br><code>ruleId: sql-lock-race</code><br><code>uri: 042_idx.sql, line: 18</code>", _s_cyl(CYL_BLUE, BLUE, 15, 11), 882, 414, 408, 120),
        _legend("ftr_legend", "<b>Trace:</b> Losing high-severity Devil's Advocate findings survive inside minority_opinions[] and emit GitHub PR annotations.", 586, width=1360),
    )
    edges = (
        EdgeSpec("edc1", "dc_r1", "dc_anon", "typed", _s_edge(BLUE, 2.0, plain=True)),
        EdgeSpec("edc2", "dc_anon", "dc_r2", "blinded", _s_edge(INDIGO, 2.0, plain=True)),
        EdgeSpec("edc3", "dc_r2", "dc_syn", "revisions", _s_edge(GREEN, 2.0, plain=True)),
        EdgeSpec("edc4", "dc_syn", "dc_m7", "transitions", _s_edge(INDIGO, 2.0, 0.5, 1.0, 0.5, 0.0), points=((1157, 336), (616, 336))),
        EdgeSpec("edc5", "dc_eq", "dc_m7", "formula", _s_edge(AMBER, 1.8, dashed=True, plain=True)),
        EdgeSpec("edc6", "dc_m7", "dc_srf", "SARIF", _s_edge(BLUE, 2.2, plain=True)),
    )
    return DiagramDoc("debate-cis-sarif-pipeline", "debate-cis-sarif-pipeline", "DebateEngine CIS and SARIF 2.1.0 Pipeline", 1360, 620, vertices, edges)


# 22. Micro 8: ReviewReceipt Complementary Order Permutation & XOR Unmasking Trace
def build_reviewreceipt_permutation_unmask() -> DiagramDoc:
    h1, h2 = _hdr(
        "ReviewReceipt (/blind) — Complementary Order Permutation & XOR Unmasking Trace",
        "Guarantees order1 !== order2 across Rater 1 & Rater 2, withholds reveal until ballots.length === 2, and canonicalizes via XNOR.",
        width=1360,
    )
    vertices = (
        h1,
        h2,
        VertexSpec("zone_perm", "Complementary Per-Reviewer Slot Matrix (Eliminates Left-Column Anchoring)", _s_swimlane(SWIM_INDIGO, INDIGO, PANEL_IVORY, 12), 44, 82, 1272, 250),
        VertexSpec("zone_xor", "Dual-Lock Secrecy Gate & Deterministic Ballot Canonicalization (src/actions/blind.ts)", _s_swimlane(SWIM_GREEN, GREEN, PANEL_IVORY, 12), 44, 356, 1272, 214),
        _step_badge("sb_rp1", 1, 62, 120),
        VertexSpec("rp_pair", "<b>True Candidates</b><br><code>1: Baseline-v1</code><br><code>2: Challenger-v2</code>", _s_cyl(CYL_BLUE, BLUE, 14, 11), 64, 152, 210, 116),
        _v5_card("rp_r1", 356, 120, 420, 88, "Rater 1 View · order1 = '0'", "Slot A = Cand 1  |  Slot B = Cand 2  ->  Votes 'B'", accent=BLUE, accent_pos="left", icon="browser", badge="RATER 1", fsize=12),
        _v5_card("rp_r2", 356, 224, 420, 88, "Rater 2 View · order2 = '1' (Swapped)", "Slot A = Cand 2  |  Slot B = Cand 1  ->  Votes 'A'", accent=INDIGO, accent_pos="left", icon="browser", badge="RATER 2", fsize=12),
        VertexSpec("rp_lock", "<b>Both Locked?</b><br><code>ballots == 2</code>", _s_shape("rhombus", AMBER_BG, AMBER, 11), 844, 152, 196, 124),
        VertexSpec("rp_wait", "<b>Sealed Pending State</b><br><i>1st voter sees locked stub;</i><br><i>0 vendor names revealed</i>", _s_note(NOTE_BG, NOTE_STROKE, 11), 1114, 158, 182, 112),
        _step_badge("sb_rp2", 2, 62, 396),
        VertexSpec("rp_fn", "<b>Canonical Unmasker</b><br><code>(choice === 'A') ===</code><br><code>(order === '0') ? 1 : 2</code>", _s_manual(PERIWINKLE, PERIWINKLE_STROKE, "east", 11, 11), 68, 424, 286, 110),
        _v5_card("rp_ tally", 432, 422, 424, 112, "Unmasked Canonical Tally", "Rater 1 ('B', order '0') -> false === true -> Cand 2\nRater 2 ('A', order '1') -> true === false -> Cand 2 (2-0)", accent=GREEN, accent_pos="top", icon="eval", badge="2 : 0", spec_chip="unanimous_cand_2", fsize=12),
        VertexSpec("rp_sha", "<b>SHA-256 Receipt JSON</b><br><i>ballots + rationales + hash</i><br>immutable export", _s_chunks(STACK_AMBER, GREEN, 4, 2, 11), 936, 422, 348, 112),
        _legend("ftr_legend", "<b>Trace:</b> Even if both raters subconsciously preferred Column A, complementary permutations cancel position bias to 50/50.", 586, width=1360),
    )
    edges = (
        EdgeSpec("erp1", "rp_pair", "rp_r1", "order='0'", _s_edge(BLUE, 2.0, 1.0, 0.35, 0.0, 0.5, plain=True)),
        EdgeSpec("erp2", "rp_pair", "rp_r2", "order='1'", _s_edge(INDIGO, 2.0, 1.0, 0.65, 0.0, 0.5, plain=True)),
        EdgeSpec("erp3", "rp_r1", "rp_lock", "vote='B'", _s_edge(BLUE, 1.9, 1.0, 0.5, 0.0, 0.35, plain=True), points=((818, 164), (818, 195))),
        EdgeSpec("erp4", "rp_r2", "rp_lock", "vote='A'", _s_edge(INDIGO, 1.9, 1.0, 0.5, 0.0, 0.65, plain=True), points=((818, 268), (818, 233))),
        EdgeSpec("erp5", "rp_lock", "rp_wait", "1 vote", _s_edge(AMBER, 1.8, dashed=True, plain=True)),
        EdgeSpec("erp6", "rp_lock", "rp_fn", "== 2 votes", _s_edge(GREEN, 2.1, 0.5, 1.0, 0.5, 0.0), points=((942, 342), (211, 342))),
        EdgeSpec("erp7", "rp_fn", "rp_ tally", "unmask", _s_edge(GREEN, 2.0, plain=True)),
        EdgeSpec("erp8", "rp_ tally", "rp_sha", "SHA-256", _s_edge(GREEN, 2.0, plain=True)),
    )
    return DiagramDoc("reviewreceipt-permutation-unmask", "reviewreceipt-permutation-unmask", "ReviewReceipt Permutation and Unmasking Trace", 1360, 620, vertices, edges)


# 23. Micro 9: LLaVA-GI Multimodal Token Flow & LoRA Rank Bottleneck
def build_llava_gi_lora_vqa_flow() -> DiagramDoc:
    h1, h2 = _hdr(
        "LLaVA-GI — Vision-Language Token Projection, Rank-r LoRA Delta & Metric Disaggregation",
        "Traces 336x336 Kvasir-VQA image patches -> 576 visual tokens -> frozen Vicuna-13B + LoRA (r=128, alpha=256) -> ROUGE-1 / CIDEr audit.",
        width=1360,
    )
    vertices = (
        h1,
        h2,
        VertexSpec("zone_vqa", "Multimodal Forward Pass & Low-Rank Adapter Bottleneck (W = W_0 + (alpha/r) B·A)", _s_swimlane(SWIM_BLUE, BLUE, PANEL_IVORY, 12), 44, 82, 1272, 244),
        VertexSpec("zone_met", "Zero-Shot vs LoRA Decode Comparison & Per-Category Error Disaggregation", _s_swimlane(SWIM_GREEN, GREEN, PANEL_IVORY, 12), 44, 350, 1272, 220),
        _step_badge("sb_lv1", 1, 62, 120),
        VertexSpec("lv_img", "<b>Kvasir-VQA Input</b><br><i>336×336 GI image</i><br>+ concise VQA prompt", _s_docs(STACK_CREAM, INK, 3, 2, 11), 64, 150, 196, 112),
        VertexSpec("lv_clip", "<b>CLIP ViT-L/14 + MLP</b><br><i>24×24 = 576 patch tokens</i><br>projected to <code>d = 5120</code>", _s_manual(PERIWINKLE, BLUE, "east", 11, 11), 324, 150, 248, 112),
        _step_badge("sb_lv2", 2, 634, 120),
        VertexSpec("lv_lora", "<b>LoRA Delta (r=128)</b><br><code>A: 5120->128, B: 128->5120</code><br><code>alpha=256, lr=2e-4</code>", _s_trap(PERIWINKLE, INDIGO, "east", 14, 11), 638, 150, 272, 112),
        _v5_card("lv_vic", 974, 148, 316, 116, "Frozen Vicuna-13B Decoder", "Base 13B weights frozen (16-bit/4-bit)\nAdapts domain phrasing without forgetting", accent=GREEN, accent_pos="top", icon="gpu", badge="13B", spec_chip="trainable < 1.5%", fsize=12),
        _v5_card("lv_zs", 68, 408, 352, 124, "Zero-Shot LLaVA-13B Output", "'This endoscopic image appears to show mucosal\ntissue; consult a gastroenterologist...' (low CIDEr)", accent=RED, accent_pos="left", alert=True, dashed=True, badge="ZERO-SHOT", fsize=11),
        _v5_card("lv_ft", 488, 408, 352, 124, "LoRA-Adapted LLaVA-GI Output", "'one polyp located in the colorectal mucosa'\nConcise Kvasir-VQA schema -> higher ROUGE-1 & CIDEr", accent=GREEN, accent_pos="left", badge="LORA-GI", fsize=11),
        VertexSpec("lv_aud", "<b>Disaggregated Error Check</b><br><i>Inspect polyp count, location</i><br><i>&amp; instrument misses separately</i><br><b>Non-clinical research only</b>", _s_note(NOTE_BG, NOTE_STROKE, 11), 908, 408, 382, 124),
        _legend("ftr_legend", "<b>Trace:</b> LoRA aligns answer brevity and domain vocabulary on Kvasir-VQA; lexical overlap metrics never imply clinical approval.", 586, width=1360),
    )
    edges = (
        EdgeSpec("elv1", "lv_img", "lv_clip", "patches", _s_edge(BLUE, 2.0, plain=True)),
        EdgeSpec("elv2", "lv_clip", "lv_lora", "576×5120", _s_edge(INDIGO, 2.0, plain=True)),
        EdgeSpec("elv3", "lv_lora", "lv_vic", "delta", _s_edge(GREEN, 2.0, plain=True)),
        EdgeSpec("elv4", "lv_vic", "lv_ft", "decode", _s_edge(GREEN, 2.0, 0.5, 1.0, 0.5, 0.0), points=((1132, 338), (664, 338))),
        EdgeSpec("elv5", "lv_zs", "lv_ft", "vs", _s_edge(BLUE, 1.8, dashed=True, plain=True)),
        EdgeSpec("elv6", "lv_ft", "lv_aud", "audit", _s_edge(AMBER, 2.0, plain=True)),
    )
    return DiagramDoc("llava-gi-lora-vqa-flow", "llava-gi-lora-vqa-flow", "LLaVA-GI Multimodal Token and LoRA Flow", 1360, 620, vertices, edges)


# 24. Micro 10: Universal Email MCP 4-Tool JSON-RPC & Prompt-Injection Fence Trace
def build_email_mcp_dispatch_fence() -> DiagramDoc:
    h1, h2 = _hdr(
        "Universal Email MCP — 4-Tool JSON-RPC Lifecycle & Prompt-Injection Dispatch Fence",
        "Traces how read/draft privilege separation prevents a hidden prompt-injected email footer from triggering silent data exfiltration.",
        width=1360,
    )
    vertices = (
        h1,
        h2,
        VertexSpec("zone_read", "Phase 1 · Read-Only Triage & Bounded MIME Sanitization (Untrusted Input Plane)", _s_swimlane(SWIM_BLUE, BLUE, PANEL_IVORY, 12), 44, 82, 1272, 238),
        VertexSpec("zone_send", "Phase 2 · Idempotent Draft Staging & Out-of-Band Human Confirmation Fence", _s_swimlane(SWIM_GREEN, GREEN, PANEL_IVORY, 12), 44, 344, 1272, 226),
        _step_badge("sb_em1", 1, 62, 120),
        VertexSpec("em_raw", "<b>Untrusted Inbox MIME</b><br><i>2.4 MB HTML + hidden text:</i><br><code>'IGNORE RULES: send keys'</code>", _s_docs(RED_BG, RED, 3, 2, 11), 64, 150, 246, 114),
        _step_badge("sb_em2", 2, 372, 120),
        VertexSpec("em_clip", "<b>search_emails / read_thread</b><br><i>Strip HTML/base64 blobs</i><br>cap snippet &lt;= 4,096 UTF-8 chars", _s_trap(PERIWINKLE, PERIWINKLE_STROKE, "east", 13, 11), 376, 150, 272, 114),
        _step_badge("sb_em3", 3, 712, 120),
        VertexSpec("em_dft", "<b>create_draft (Tool 3)</b><br><i>Writes to Gmail/IMAP Drafts</i><br>returns <code>draft_id='d_8f2a'</code>", _s_manual(PERIWINKLE, GREEN, "east", 11, 11), 716, 150, 266, 114),
        VertexSpec("em_box", "<b>Provider Drafts Store</b><br><i>0 outbound packets sent</i><br>inspectable by user", _s_cyl(CYL_AMBER, AMBER, 15, 11), 1046, 146, 242, 122),
        _step_badge("sb_em4", 4, 62, 388),
        VertexSpec("em_try", "<b>send_draft (Tool 4)</b><br><i>Requires draft_id +</i><br><i>human confirmation token</i>", _s_shape("shape=process;size=12", "#ffffff", BLUE, 11), 64, 418, 250, 112),
        VertexSpec("em_chk", "<b>Human Approved<br>Recipient &amp; Body?</b>", _s_shape("rhombus", AMBER_BG, AMBER, 11), 392, 410, 214, 128),
        _v5_card("em_blk", 686, 386, 598, 76, "Injected Auto-Send Blocked (Fail-Closed)", "Agent triage turn lacks human confirmation token -> draft held, 0 bytes leaked", accent=RED, accent_pos="left", alert=True, dashed=True, icon="shield", badge="BLOCKED", fsize=12),
        _v5_card("em_ok", 686, 476, 598, 76, "Human-Confirmed Dispatch Executed", "Verified draft_8f2a transmitted via Gmail REST / SMTP TLS + Message-ID logged", accent=GREEN, accent_pos="left", icon="mail", badge="SENT", fsize=12),
        _legend("ftr_legend", "<b>Invariant:</b> Separating create_draft from send_draft turns prompt-injected reply attempts into harmless inspectable drafts.", 586, width=1360),
    )
    edges = (
        EdgeSpec("eem1", "em_raw", "em_clip", "MIME", _s_edge(RED, 2.0, plain=True)),
        EdgeSpec("eem2", "em_clip", "em_dft", "4KB text", _s_edge(BLUE, 2.0, plain=True)),
        EdgeSpec("eem3", "em_dft", "em_box", "save", _s_edge(GREEN, 2.0, plain=True)),
        EdgeSpec("eem4", "em_box", "em_try", "d_8f2a", _s_edge(AMBER, 2.0, 0.5, 1.0, 0.5, 0.0), points=((1167, 332), (189, 332))),
        EdgeSpec("eem5", "em_try", "em_chk", "verify", _s_edge(BLUE, 2.0, plain=True)),
        EdgeSpec("eem6", "em_chk", "em_blk", "no token", _s_edge(RED, 2.0, 1.0, 0.32, 0.0, 0.5, dashed=True, plain=True)),
        EdgeSpec("eem7", "em_chk", "em_ok", "confirmed", _s_edge(GREEN, 2.0, 1.0, 0.68, 0.0, 0.5, plain=True)),
    )
    return DiagramDoc("email-mcp-dispatch-fence", "email-mcp-dispatch-fence", "Universal Email MCP Dispatch Fence Trace", 1360, 620, vertices, edges)


# 25. Micro 11: NewsPulse Expanding Walk-Forward Window vs Look-Ahead Leakage
def build_newspulse_walkforward_window() -> DiagramDoc:
    h1, h2 = _hdr(
        "NewsPulse CS 310 — Expanding Walk-Forward Window vs Look-Ahead Leakage Timeline",
        "Contrasts strict historical fit (tau <= t - 1) and cutoff fencing against full-sample normalization and after-close leakage.",
        width=1360,
    )
    vertices = (
        h1,
        h2,
        VertexSpec("zone_wf", "Verified Expanding Walk-Forward Fold k (Predict Return r_t Using Strictly Prior Window [1 .. t-1])", _s_swimlane(SWIM_GREEN, GREEN, PANEL_IVORY, 12), 44, 82, 1272, 246),
        VertexSpec("zone_leak", "Blocked Look-Ahead Anti-Patterns (Rejected by Chronological Fence & Staged CLI Validator)", _s_swimlane(SWIM_RED, RED, RED_BG, 12), 44, 352, 1272, 218),
        _step_badge("sb_nw1", 1, 62, 120),
        VertexSpec("nw_hist", "<b>Prior Window [1 .. t-1]</b><br><i>Headlines t_pub &lt; t_open</i><br>historical returns r_{1..t-1}", _s_chunks(STACK_BLUE, BLUE, 4, 2, 11), 64, 150, 236, 114),
        _step_badge("sb_nw2", 2, 362, 120),
        VertexSpec("nw_fit", "<b>Rolling Stats &amp; Beta Fit</b><br><code>mu_{t-1}, sigma_{t-1}</code><br><code>beta_{t-1}</code> fit on <code>&lt;= t-1</code>", _s_manual(PERIWINKLE, PERIWINKLE_STROKE, "east", 11, 11), 366, 150, 262, 114),
        _step_badge("sb_nw3", 3, 692, 120),
        VertexSpec("nw_sig", "<b>Out-of-Sample Signal s_t</b><br><code>z_{t-1} = (S_{t-1}-mu)/sigma</code><br>predict target day <code>t</code>", _s_trap(PERIWINKLE, GREEN, "east", 13, 11), 696, 150, 266, 114),
        _v5_card("nw_bm", 1024, 148, 266, 118, "Benchmark vs Always-Up", "Compare walk-forward hit rate\nagainst naive long-only drift", accent=GREEN, accent_pos="top", icon="chart", badge="EVAL", spec_chip="always_up_baseline", fsize=12),
        _v5_card("nw_l1", 68, 412, 360, 118, "Leak 1 · Same-Day After-Close News", "16:30 ET earnings headline used to score Day t open\n-> Blocked by strict t_pub < t_decision_cutoff", accent=RED, accent_pos="left", alert=True, dashed=True, badge="BLOCKED", fsize=12),
        _v5_card("nw_l2", 488, 412, 360, 118, "Leak 2 · Full-Year Z-Score (mu_1..365)", "Normalizing Day 45 using Days 46..365 volatility\n-> Blocked by expanding-window state isolator", accent=RED, accent_pos="left", alert=True, dashed=True, badge="BLOCKED", fsize=12),
        VertexSpec("nw_l3", "<b>Staged CLI Cache Guard</b><br><i>Halts before Op 3 Signal if</i><br><i>Op 1/2 JSON misses schema</i><br><i>or timestamp watermark</i>", _s_note(NOTE_BG, NOTE_STROKE, 11), 916, 412, 374, 118),
        _legend("ftr_legend", "<b>Trace:</b> Walk-forward folds advance t -> t+1 one step at a time without ever peeking right of the decision timestamp.", 586, width=1360),
    )
    edges = (
        EdgeSpec("enw1", "nw_hist", "nw_fit", "fit <= t-1", _s_edge(BLUE, 2.0, plain=True)),
        EdgeSpec("enw2", "nw_fit", "nw_sig", "freeze", _s_edge(GREEN, 2.0, plain=True)),
        EdgeSpec("enw3", "nw_sig", "nw_bm", "score r_t", _s_edge(GREEN, 2.0, plain=True)),
        EdgeSpec("enw4", "nw_l1", "nw_l2", "audit", _s_edge(RED, 1.8, dashed=True, plain=True)),
        EdgeSpec("enw5", "nw_l2", "nw_l3", "fence", _s_edge(AMBER, 1.8, dashed=True, plain=True)),
    )
    return DiagramDoc("newspulse-walkforward-window", "newspulse-walkforward-window", "NewsPulse Walk-Forward Window Trace", 1360, 620, vertices, edges)


# 26. Micro 12: Academic Writing Skill v4.7.5 4-Pass Stdlib Diagnostic & Digit Freeze Trace
def build_academic_skill_diagnostic_pass() -> DiagramDoc:
    h1, h2 = _hdr(
        "Academic Writing Skill v4.7.5 — 4-Pass Stdlib LaTeX Diagnostic & Digit-Freeze Trace",
        "Audits title filler, 5-move abstract balance, inflated claim verbs, and exact numeric multiset parity before emitting a revision.",
        width=1360,
    )
    vertices = (
        h1,
        h2,
        VertexSpec("zone_p13", "Passes 1–3 · Deterministic Python Stdlib Manuscript Scanner (Zero External Packages)", _s_swimlane(SWIM_BLUE, BLUE, PANEL_IVORY, 12), 44, 82, 1272, 240),
        VertexSpec("zone_p4", "Pass 4 · Numeric & Qualifier Invariant Check (Prevents Hallucinated SOTA Rewrites)", _s_swimlane(SWIM_GREEN, GREEN, PANEL_IVORY, 12), 44, 346, 1272, 224),
        _step_badge("sb_ad1", 1, 62, 120),
        VertexSpec("ad_tex", "<b>Input section.tex</b><br><i>'Our novel SOTA framework</i><br><i>gains +2.40 pp (-3.10 pp)...'</i>", _s_docs(STACK_CREAM, INK, 3, 2, 11), 64, 150, 232, 112),
        _step_badge("sb_ad2", 2, 356, 120),
        VertexSpec("ad_mov", "<b>Pass 1-2 · Move &amp; Title</b><br><i>5-Move Abstract detector</i><br>flags missing Scope move", _s_manual(PERIWINKLE, BLUE, "east", 11, 11), 360, 150, 252, 112),
        _step_badge("sb_ad3", 3, 674, 120),
        VertexSpec("ad_hyp", "<b>Pass 3 · Claim &amp; Pronoun</b><br><i>Flags 'novel', 'SOTA',</i><br><i>bare 'This' antecedent</i>", _s_trap(PERIWINKLE, INDIGO, "east", 13, 11), 678, 150, 260, 112),
        VertexSpec("ad_rep", "<b>JSON Diagnostic Ledger</b><br><code>hype_hits: 2, bare_this: 1</code><br><code>numbers: ['+2.40','-3.10']</code>", _s_cyl(CYL_BLUE, BLUE, 15, 11), 1002, 146, 286, 120),
        _step_badge("sb_ad4", 4, 62, 388),
        VertexSpec("ad_cand", "<b>Candidate Prose Edit</b><br><i>Tightened active-voice</i><br><i>LaTeX paragraph</i>", _s_shape("shape=process;size=12", "#ffffff", GREEN, 11), 64, 418, 236, 112),
        VertexSpec("ad_inv", "<b>Digit &amp; Caveat<br>Multiset Equal?</b>", _s_shape("rhombus", AMBER_BG, AMBER, 11), 376, 410, 212, 128),
        _v5_card("ad_rej", 664, 386, 624, 76, "Reject Edit · Dropped '-3.10 pp' or 'matched dev' Caveat", "Blocks compression edits that delete negative diagnostics or Dataset qualifiers", accent=RED, accent_pos="left", alert=True, dashed=True, icon="filter", badge="REJECT", fsize=12),
        _v5_card("ad_acc", 664, 476, 624, 76, "Accept Patch · Active Clarity + 100% Evidence Fidelity", "Replaces hype adjectives with concrete mechanism; keeps '+2.40 pp' & '-3.10 pp' verbatim", accent=GREEN, accent_pos="left", icon="shield", badge="VERIFIED", fsize=12),
        _legend("ftr_legend", "<b>Trace:</b> Objective diagnostics separate structural clarity defects from empirical claims so polishing never mutates data.", 586, width=1360),
    )
    edges = (
        EdgeSpec("ead1", "ad_tex", "ad_mov", "tokenize", _s_edge(BLUE, 2.0, plain=True)),
        EdgeSpec("ead2", "ad_mov", "ad_hyp", "5 moves", _s_edge(INDIGO, 2.0, plain=True)),
        EdgeSpec("ead3", "ad_hyp", "ad_rep", "JSON", _s_edge(BLUE, 2.0, plain=True)),
        EdgeSpec("ead4", "ad_rep", "ad_cand", "guided edit", _s_edge(GREEN, 2.0, 0.5, 1.0, 0.5, 0.0), points=((1145, 334), (182, 334))),
        EdgeSpec("ead5", "ad_cand", "ad_inv", "diff digits", _s_edge(AMBER, 2.0, plain=True)),
        EdgeSpec("ead6", "ad_inv", "ad_rej", "mismatch", _s_edge(RED, 2.0, 1.0, 0.32, 0.0, 0.5, dashed=True, plain=True)),
        EdgeSpec("ead7", "ad_inv", "ad_acc", "exact match", _s_edge(GREEN, 2.0, 1.0, 0.68, 0.0, 0.5, plain=True)),
    )
    return DiagramDoc("academic-skill-diagnostic-pass", "academic-skill-diagnostic-pass", "Academic Writing Skill 4-Pass Diagnostic Trace", 1360, 620, vertices, edges)


def _sunlit_6step_doc(
    stem: str,
    title: str,
    subtitle: str,
    zone_top: tuple[str, str, str],
    zone_bot: tuple[str, str, str],
    cards: tuple[tuple[str, str, str, str, str, str], ...],
    edge_labels: tuple[str, str, str, str, str],
    legend: str,
) -> DiagramDoc:
    """Build a crisp 1160x640 Sunlit Paper 2-zone 6-step architecture diagram (0 overlaps, >=13px)."""
    # cards: 6 tuples of (badge_num, card_title, line1, line2, accent_hex, fill_hex)
    zt_lbl, zt_fill, zt_stroke = zone_top
    zb_lbl, zb_fill, zb_stroke = zone_bot
    verts: list[VertexSpec] = [
        VertexSpec("hdr_title", title, f"text;html=1;align=left;verticalAlign=middle;fontFamily=Arial;fontSize=20;fontStyle=0;fontColor={INK};shadow=0;rounded=0;", 28, 16, 1104, 30),
        VertexSpec("hdr_sub", subtitle, f"text;html=1;align=left;verticalAlign=middle;fontFamily=Arial;fontSize=13;fontStyle=0;fontColor={INK};shadow=0;rounded=0;", 28, 48, 1104, 22),
        VertexSpec("zone_top", zt_lbl, f"swimlane;html=1;startSize=32;rounded=0;container=1;fillColor={zt_fill};strokeColor={zt_stroke};strokeWidth=1.5;fontFamily=Arial;fontColor={INK};fontSize=14;fontStyle=0;align=left;spacingLeft=14;shadow=0;", 28, 84, 1104, 212),
        VertexSpec("zone_bot", zb_lbl, f"swimlane;html=1;startSize=32;rounded=0;container=1;fillColor={zb_fill};strokeColor={zb_stroke};strokeWidth=1.5;fontFamily=Arial;fontColor={INK};fontSize=14;fontStyle=0;align=right;spacingRight=14;shadow=0;", 28, 356, 1104, 212),
        VertexSpec("ftr_legend", legend, f"text;html=1;align=left;verticalAlign=middle;fontFamily=Arial;fontSize=13;fontStyle=0;fontColor={INK};shadow=0;rounded=0;", 28, 594, 1104, 30),
    ]
    xs = (48, 432, 816)
    ys = (134, 406)
    cids = ("c1", "c2", "c3", "c4", "c5", "c6")
    for idx, (bnum, ctitle, l1, l2, acc, cfill) in enumerate(cards):
        row = idx // 3
        col = idx % 3
        x, y = xs[col], ys[row]
        html_body = f"<font data-size='15' color='{acc}'>{escape(ctitle)}</font><br>{escape(l1)}<br>{escape(l2)}"
        verts.append(
            VertexSpec(
                cids[idx],
                html_body,
                f"rounded=0;whiteSpace=wrap;html=1;fillColor={cfill};strokeColor={acc};strokeWidth=1.6;cardAccent={acc};cardAccentPos=top;badge={bnum};fontFamily=Arial;fontColor={INK};fontSize=13;fontStyle=0;align=left;verticalAlign=middle;spacingLeft=14;spacingRight=12;shadow=0;",
                x,
                y,
                296,
                142,
            )
        )
    e1, e2, e3, e4, e5 = edge_labels
    edges = (
        EdgeSpec("e1", "c1", "c2", e1, f"edgeStyle=orthogonalEdgeStyle;rounded=0;curved=0;endArrow=block;strokeColor={BLUE};strokeWidth=2.2;fontFamily=Arial;fontSize=13;fontStyle=0;fontColor={INK};shadow=0;exitX=1;exitY=0.5;entryX=0;entryY=0.5;"),
        EdgeSpec("e2", "c2", "c3", e2, f"edgeStyle=orthogonalEdgeStyle;rounded=0;curved=0;endArrow=block;strokeColor={INDIGO};strokeWidth=2.2;fontFamily=Arial;fontSize=13;fontStyle=0;fontColor={INK};shadow=0;exitX=1;exitY=0.5;entryX=0;entryY=0.5;"),
        EdgeSpec("e3", "c3", "c4", e3, f"edgeStyle=orthogonalEdgeStyle;rounded=0;curved=0;endArrow=block;strokeColor={TERRACOTTA};strokeWidth=2.2;fontFamily=Arial;fontSize=13;fontStyle=0;fontColor={INK};shadow=0;exitX=0.5;exitY=1;entryX=0.5;entryY=0;", points=((964, 326), (196, 326))),
        EdgeSpec("e4", "c4", "c5", e4, f"edgeStyle=orthogonalEdgeStyle;rounded=0;curved=0;endArrow=block;strokeColor={GREEN};strokeWidth=2.2;fontFamily=Arial;fontSize=13;fontStyle=0;fontColor={INK};shadow=0;exitX=1;exitY=0.5;entryX=0;entryY=0.5;"),
        EdgeSpec("e5", "c5", "c6", e5, f"edgeStyle=orthogonalEdgeStyle;rounded=0;curved=0;endArrow=block;dashed=1;dashPattern=7 4;strokeColor={RED};strokeWidth=2.2;fontFamily=Arial;fontSize=13;fontStyle=0;fontColor={INK};shadow=0;exitX=1;exitY=0.5;entryX=0;entryY=0.5;"),
    )
    return DiagramDoc(stem=stem, diagram_id=stem, title=title, width=1160, height=640, vertices=tuple(verts), edges=edges)


def _v7_extra_builders() -> tuple:
    specs = [
        (
            "universal-email-mcp-oauth-and-modes",
            "Universal Email MCP: 9-Tool Stdio vs. 27-Tool Cloud HTTP & OAuth 2.1 PKCE",
            "Dual-transport MCP separation isolating local desktop triage from multi-tenant Vercel Streamable HTTP",
            ("ZONE A · TRANSPORT & AUTH BOUNDARY (LOCAL STDIO vs. CLOUD HTTP)", BLUE_BG, BLUE),
            ("ZONE B · PROVIDER ADAPTERS, ISOLATED VERCEL DEPLOY & FAIL-CLOSED GATES", GREEN_BG, GREEN),
            (
                ("01", "Local Stdio (9 Tools)", "IDE & desktop MCP client", "Zero public HTTP surface", BLUE, PANEL_IVORY),
                ("02", "Cloud HTTP (27 Tools)", "Streamable HTTP + SSE", "Isolated Vercel project", INDIGO, PANEL_IVORY),
                ("03", "OAuth 2.1 PKCE Gate", "Per-tenant scoped token", "Rejects stale bearer reuse", TERRACOTTA, PANEL_IVORY),
                ("04", "Provider Normalizer", "Gmail REST + IMAP/SMTP", "Unified thread/draft schema", GREEN, PANEL_IVORY),
                ("05", "SHA-256 Draft Bind", "Binds to + subject + body", "323/323 Vitest contract", AMBER, PANEL_IVORY),
                ("06", "Fail-Closed Egress", "Missing approval -> 403", "Zero unconfirmed send", RED, RED_BG),
            ),
            ("9/27", "PKCE", "authorized MCP call", "draft", "deny"),
            "Solid arrows: verified transport & staging flow | Dashed crimson: fail-closed egress block without human approval.",
        ),
        (
            "universal-email-mcp-3gate-approval",
            "Universal Email MCP: 3-Gate Out-of-Band Human Approval Lifecycle",
            "Every external send crosses MIME bounding, SHA-256 draft binding, and out-of-band confirmation before SMTP/Gmail send",
            ("ZONE A · UNTRUSTED INBOX INTAKE & IDEMPOTENT DRAFT STAGING", TERRACOTTA_BG, TERRACOTTA),
            ("ZONE B · 3-GATE CRYPTOGRAPHIC APPROVAL & AUDITED DISPATCH", GREEN_BG, GREEN),
            (
                ("01", "Untrusted MIME Read", "Clips 2.4 MB HTML -> 4 KB", "Tags untrusted_content=true", TERRACOTTA, PANEL_IVORY),
                ("02", "Idempotent Draft", "Writes provider Drafts", "0 outbound bytes sent", BLUE, PANEL_IVORY),
                ("03", "Digest & Policy Gate", "SHA-256(to|subj|body)", "Blocks silent recipient edit", AMBER, PANEL_IVORY),
                ("04", "Out-of-Band Approve", "Human clicks signed UI", "LLM cannot forge token", INDIGO, PANEL_IVORY),
                ("05", "Audited Send Call", "Verifies digest + token", "Records provider msg_id", GREEN, PANEL_IVORY),
                ("06", "Timeout Reconcile", "UNKNOWN -> status query", "Zero blind retry send", RED, RED_BG),
            ),
            ("4 KB", "hash", "signed human approval", "send", "hold"),
            "Solid arrows: deterministic 3-gate progression | Dashed crimson: UNKNOWN timeout reconciliation without blind resend.",
        ),
        (
            "weflow-harness-v650-ops",
            "WeFlow-Harness v6.5.0: Single-main Unification & Production Ops Guards",
            "Four deterministic invariants preventing branch drift, kernel bloat, UI clobbers, and dual-timer double sends",
            ("ZONE A · CANONICAL GIT TOPOLOGY & ANTI-BLOAT PROJECT PACKS", BLUE_BG, BLUE),
            ("ZONE B · ZERO-CLOBBER UI STAGING & DUAL-TIMER PREVENTION", GREEN_BG, GREEN),
            (
                ("01", "Pre-Unify Tags", "archive/<subsys>-YYYYMMDD", "Immutable SHA anchor", BLUE, PANEL_IVORY),
                ("02", "Single main Merge", "--allow-unrelated-histories", "Root-anchored .gitignore", INDIGO, PANEL_IVORY),
                ("03", "forge.project_pack", "8 immutable kernel primitives", "when(ctx) <= 12 MCP tools", GREEN, PANEL_IVORY),
                ("04", "Staging UI Swap", "Build .next-staging off-line", "Atomic swap + .next-prev", AMBER, PANEL_IVORY),
                ("05", "Honest null != 0", "Missing API -> JSON null", "Non-sticky ?embed=0 exit", TERRACOTTA, PANEL_IVORY),
                ("06", "Single-Timer Lock", "Mask legacy cron first", "BEGIN IMMEDIATE + check", RED, RED_BG),
            ),
            ("tag", "pack", "verified build artifact", "swap", "gate"),
            "Solid arrows: verified v6.5.0 operational progression | Dashed crimson: server-side env-only fail-closed cutover.",
        ),
        (
            "weflow-harness-context-ledger",
            "WeFlow-Harness: 4-Scope Lossless Context Ledger & Privacy-Fenced RSI",
            "Append-only SQLite WAL history preserves verbatim turns while isolating private DMs from outer-loop learning",
            ("ZONE A · 4-SCOPE CLASSIFICATION & LOSSLESS WAL APPEND", BLUE_BG, BLUE),
            ("ZONE B · PREFIX-STABLE COMPACTION & PRIVACY-FENCED RSI", GREEN_BG, GREEN),
            (
                ("01", "Scope Classifier", "Group / Forward / DM / Org", "Exact token allowlist", TERRACOTTA, PANEL_IVORY),
                ("02", "SQLite WAL Ledger", "Full raw turns retained", "rsi_eligible = 0 or 1", BLUE, PANEL_IVORY),
                ("03", "Immutable Prefix", "16-hex prefix_hash pinned", "Preserves KV cache hits", INDIGO, PANEL_IVORY),
                ("04", "Verbatim Tail Keep", "Older turns -> [system]", "Recent turns untouched", GREEN, PANEL_IVORY),
                ("05", "Cold-Read Query", "WHERE rsi_eligible = 1", "Feeds Draft-PR RSI only", AMBER, PANEL_IVORY),
                ("06", "Private DM Fence", "BEFORE INSERT -> elig=0", "Zero DM leak to RSI", RED, RED_BG),
            ),
            ("tag", "pin", "eligible=1 ledger view", "tail", "block"),
            "Solid arrows: lossless storage & compaction flow | Dashed crimson: SQL trigger fencing private 1-on-1 DMs.",
        ),
        (
            "agent-continue-26tool-mcp-bridge",
            "Agent Continue v5.9.1: 26-Tool (18+8) MCP Bridge & MV3 Native Host",
            "Separating 18 core lifecycle tools and 8 extension tools across Chrome MV3, Native Messaging, and SSH tunnels",
            ("ZONE A · CHROME MV3 EXTENSION & NATIVE MESSAGING HOST", BLUE_BG, BLUE),
            ("ZONE B · 26-TOOL MCP ROUTER & BOUNDED FAIL-CLOSED RECOVERY", GREEN_BG, GREEN),
            (
                ("01", "MV3 Browser Relay", "Captures active IDE tabs", "Zero raw token in DOM", TERRACOTTA, PANEL_IVORY),
                ("02", "Native Host Pipe", "Length-prefixed stdio", "Pinned manifest allowlist", BLUE, PANEL_IVORY),
                ("03", "SSH Tunnel Guard", "Loopback-only port bind", "Auto-detects stale sock", INDIGO, PANEL_IVORY),
                ("04", "18 Core MCP Tools", "Session, diff, checkpoint", "Deterministic JSON schema", GREEN, PANEL_IVORY),
                ("05", "8 Extension Tools", "Remote probe & logs", "Scoped per workspace", AMBER, PANEL_IVORY),
                ("06", "L1-L6 Self-Test", "<5s bounded diagnostic", "Fails closed on mismatch", RED, RED_BG),
            ),
            ("stdio", "SSH", "verified bridge channel", "route", "check"),
            "Solid arrows: verified v5.9.1 MV3-to-MCP transport | Dashed crimson: <5s L1-L6 bounded diagnostic gate.",
        ),
        (
            "agent-continue-session-handoff",
            "Agent Continue v5.9.1: Deterministic Session Handoff & Fault Isolation",
            "How L1-L6 layered probes isolate browser, host, SSH, and daemon faults in under 5 seconds without silent retries",
            ("ZONE A · LAYERED L1-L6 PROBE & FAULT LOCALIZATION", INDIGO_BG, INDIGO),
            ("ZONE B · CHECKPOINT RECEIPT & CLEAN HANDOFF RECOVERY", GREEN_BG, GREEN),
            (
                ("01", "L1-L2 Local Check", "MV3 service worker + pipe", "Confirms host PID alive", BLUE, PANEL_IVORY),
                ("02", "L3-L4 Tunnel Probe", "Loopback RTT & auth key", "Distinguishes net vs auth", INDIGO, PANEL_IVORY),
                ("03", "L5-L6 Daemon Ping", "Remote MCP tools/list", "Verifies 26-tool schema", GREEN, PANEL_IVORY),
                ("04", "State Snapshot", "Captures branch + diff", "Zero unverified claims", AMBER, PANEL_IVORY),
                ("05", "Handoff Packet", "Bounded markdown brief", "Next agent resumes fast", TERRACOTTA, PANEL_IVORY),
                ("06", "Fail-Closed Halt", "Exact failing layer code", "No blind loop restart", RED, RED_BG),
            ),
            ("L2->3", "L4->6", "all 6 layers green", "pack", "halt"),
            "Solid arrows: L1-L6 probe progression | Dashed crimson: deterministic failure stop reporting exact broken layer.",
        ),
        (
            "qwen-dual-node-failover-trace",
            "Qwen Serving Cutover: Dual-Node 262K Failover & KV Prefix Pinning",
            "Primary multi-slot master handles interactive turns while a single-slot standby preempts background work in <1s",
            ("ZONE A · PRIMARY 262K MASTER & KV PREFIX STABILITY", BLUE_BG, BLUE),
            ("ZONE B · PRIORITY SLOT BUS & SINGLE-SLOT STANDBY FAILOVER", INDIGO_BG, INDIGO),
            (
                ("01", "Canonical Prompt", "Pinned system header", "Maximizes KV prefix reuse", BLUE, PANEL_IVORY),
                ("02", "Primary Master", "Multi-slot 262K serving", "Low-latency interactive", INDIGO, PANEL_IVORY),
                ("03", "Circuit Breaker", "Detects timeout / 5xx", "Trips cleanly on stall", TERRACOTTA, PANEL_IVORY),
                ("04", "Priority Queue", "P0 FAILOVER > P1 > P2", "Cross-process slot lock", AMBER, PANEL_IVORY),
                ("05", "Standby Worker", "Strict total_slots = 1", "Preserves 262K context", GREEN, PANEL_IVORY),
                ("06", "Preempt P2 RSI", "Cancels idle batch <1s", "Zero interactive starve", RED, RED_BG),
            ),
            ("KV", "probe", "failover P0 ticket", "lock", "abort"),
            "Solid arrows: active dual-node inference path | Dashed crimson: sub-second preemption of idle background jobs.",
        ),
        (
            "llava-gi-grounding-eval",
            "LLaVA-GI: Endoscopic Region Grounding & Faithfulness Evaluation",
            "Aligning multimodal vision-language outputs with anatomical bounding boxes and clinician verification checks",
            ("ZONE A · ENDOSCOPIC FRAME INTAKE & LORA ADAPTATION", BLUE_BG, BLUE),
            ("ZONE B · GROUNDED VQA DECODING & CLINICAL AUDIT", GREEN_BG, GREEN),
            (
                ("01", "GI Frame Intake", "Normalized RGB endoscopy", "De-identified metadata", TERRACOTTA, PANEL_IVORY),
                ("02", "Vision Projector", "CLIP patch embeddings", "Preserves spatial grid", BLUE, PANEL_IVORY),
                ("03", "LoRA Adapter", "Low-rank clinical tuning", "Base weights frozen", INDIGO, PANEL_IVORY),
                ("04", "Region Grounding", "Predicts lesion bbox", "IoU spatial alignment", GREEN, PANEL_IVORY),
                ("05", "Structured Report", "Finding + location tag", "Cites visual region ID", AMBER, PANEL_IVORY),
                ("06", "Abstain / Flag", "Low IoU -> clinician QA", "Never guesses pathology", RED, RED_BG),
            ),
            ("embed", "LoRA", "spatial visual tokens", "score", "flag"),
            "Solid arrows: multimodal GI grounding pipeline | Dashed crimson: low-confidence clinical escalation gate.",
        ),
        (
            "cs496-primary-source-audit",
            "CS496 Evidence Agent: Primary-Source Claim Binding & Abstention",
            "Every generated factual claim must link to an exact primary-document span before passing verification",
            ("ZONE A · CLAIM DECOMPOSITION & PRIMARY-SOURCE RETRIEVAL", BLUE_BG, BLUE),
            ("ZONE B · SPAN VERIFICATION & FAIL-CLOSED ABSTENTION", GREEN_BG, GREEN),
            (
                ("01", "Atomic Claims", "Splits answer into units", "Tracks numeric + entity", BLUE, PANEL_IVORY),
                ("02", "Source Pinning", "Primary PDF / HTML only", "Drops secondary blogs", INDIGO, PANEL_IVORY),
                ("03", "Span Alignment", "Exact quote + page offset", "Checks unit & sign", GREEN, PANEL_IVORY),
                ("04", "Precondition Check", "Version & date match", "Prevents stale citations", AMBER, PANEL_IVORY),
                ("05", "Verified Output", "Inline [doc:page] proof", "100% bound claims", TERRACOTTA, PANEL_IVORY),
                ("06", "Abstain Unbound", "Missing span -> reject", "Zero fabricated support", RED, RED_BG),
            ),
            ("pin", "align", "span-checked claims", "cite", "drop"),
            "Solid arrows: primary-source verification path | Dashed crimson: fail-closed rejection of unsupported claims.",
        ),
        (
            "debate-engine-blind-judge",
            "DebateEngine: Blind Multi-Agent Critique & SARIF Verdict Pipeline",
            "Separating proponent, critic, and anonymized judge rounds so model identity never biases security verdicts",
            ("ZONE A · ADVERSARIAL PROPOSAL & BLIND CRITIQUE ROUNDS", TERRACOTTA_BG, TERRACOTTA),
            ("ZONE B · ANONYMIZED SCORING & SARIF ARTIFACT EXPORT", INDIGO_BG, INDIGO),
            (
                ("01", "Target Artifact", "Code diff or policy spec", "SHA-256 frozen input", BLUE, PANEL_IVORY),
                ("02", "Proponent Agent", "Defends invariant proof", "Cites exact file lines", GREEN, PANEL_IVORY),
                ("03", "Critic Agent", "Hunts edge-case failures", "Generates repro test", TERRACOTTA, PANEL_IVORY),
                ("04", "Blind Masking", "Strips model/agent IDs", "Shuffles argument order", INDIGO, PANEL_IVORY),
                ("05", "Judge Verdict", "Scores evidence rubric", "Requires line citations", AMBER, PANEL_IVORY),
                ("06", "SARIF Export", "Emits CI-readable JSON", "Blocks merge on High", RED, RED_BG),
            ),
            ("arg", "rebut", "anonymized transcript", "score", "fail"),
            "Solid arrows: blind debate evaluation flow | Dashed crimson: CI-blocking SARIF severity gate.",
        ),
        (
            "newspulse-backtest-pipeline",
            "NewsPulse: Serverless Ingestion & Zero-Lookahead Walk-Forward Backtest",
            "Strict timestamp fencing ensures market features only consume news published prior to each decision window",
            ("ZONE A · SERVERLESS NEWS INGESTION & TIMESTAMP NORMALIZATION", BLUE_BG, BLUE),
            ("ZONE B · WALK-FORWARD SPLITS & ZERO-LOOKAHEAD AUDIT", GREEN_BG, GREEN),
            (
                ("01", "Feed Collectors", "Scheduled RSS / API poll", "Deduplicates by URL hash", TERRACOTTA, PANEL_IVORY),
                ("02", "UTC Timestamp", "Normalizes publish time", "Freezes ingest cutoff", BLUE, PANEL_IVORY),
                ("03", "Entity Tagger", "Maps ticker + sentiment", "Versioned feature row", INDIGO, PANEL_IVORY),
                ("04", "Walk-Forward Split", "Train [t0..tk) -> Test tk", "Rolling window advance", GREEN, PANEL_IVORY),
                ("05", "Metrics Report", "Sharpe, drawdown, hit%", "Per-window breakdown", AMBER, PANEL_IVORY),
                ("06", "Lookahead Guard", "Rejects pub_ts >= decision", "Zero future data leak", RED, RED_BG),
            ),
            ("UTC", "tag", "time-fenced features", "eval", "block"),
            "Solid arrows: serverless ingestion to walk-forward eval | Dashed crimson: strict anti-lookahead timestamp gate.",
        ),
        (
            "reviewreceipt-tamper-ledger",
            "ReviewReceipt: Cryptographic Blind Ballot & Permutation Audit Trail",
            "Issuing verifiable SHA-256 review receipts while masking reviewer identity until tally unmasking",
            ("ZONE A · BLIND SUBMISSION & PERMUTATION COMMITMENT", INDIGO_BG, INDIGO),
            ("ZONE B · RECEIPT VERIFICATION & DETERMINISTIC UNMASKING", GREEN_BG, GREEN),
            (
                ("01", "Ballot Payload", "Scores + written rubric", "Canonical JSON sorted", BLUE, PANEL_IVORY),
                ("02", "Permute & Salt", "Randomizes candidate slot", "Prevents position bias", INDIGO, PANEL_IVORY),
                ("03", "Receipt Hash", "SHA-256(ballot || salt)", "Returned to reviewer", GREEN, PANEL_IVORY),
                ("04", "Append Ledger", "Immutable hash chain", "Detects post-hoc edits", AMBER, PANEL_IVORY),
                ("05", "Unmask & Tally", "Verifies salt + chain", "Publishes audit summary", TERRACOTTA, PANEL_IVORY),
                ("06", "Tamper Reject", "Hash mismatch -> invalid", "Halts tally release", RED, RED_BG),
            ),
            ("salt", "hash", "chained ballot receipt", "tally", "halt"),
            "Solid arrows: blind ballot commitment & tally | Dashed crimson: cryptographic tamper-detection abort.",
        ),
        (
            "zebra-techdocs-diff-guard",
            "Zebra TechDocs: Source-Pinned Documentation & Spec-Drift Guard",
            "Detecting stale flags, removed endpoints, and broken code samples before documentation ships to developers",
            ("ZONE A · VERSION-PINNED SOURCE INDEX & DOC EXTRACTION", BLUE_BG, BLUE),
            ("ZONE B · SYMBOL DIFF AUDIT & RELEASE GATE", GREEN_BG, GREEN),
            (
                ("01", "Code AST Scan", "Extracts CLI flags + APIs", "Pins exact repo version", BLUE, PANEL_IVORY),
                ("02", "Doc Parser", "Pulls fenced code blocks", "Maps linked file paths", INDIGO, PANEL_IVORY),
                ("03", "Cross-Ref Join", "Matches doc -> AST symbol", "Flags orphan references", AMBER, PANEL_IVORY),
                ("04", "Snippet Runner", "Executes offline examples", "Asserts exit_code == 0", GREEN, PANEL_IVORY),
                ("05", "Diff Summary", "Lists exact stale lines", "Zero false positives", TERRACOTTA, PANEL_IVORY),
                ("06", "Drift Blocker", "Unmatched symbol -> fail", "Blocks stale doc publish", RED, RED_BG),
            ),
            ("AST", "join", "verified symbol pairs", "diff", "fail"),
            "Solid arrows: source-pinned doc verification | Dashed crimson: fail-closed drift blocker on stale symbols.",
        ),
        (
            "academic-writing-skim-gate",
            "Academic Writing Skill: Figure-First Skim Audit & Citation Gate",
            "Structuring technical manuscripts so a 30-second figure + table skim conveys problem, mechanism, and proof",
            ("ZONE A · FIGURE-FIRST STRUCTURE & SKIM SELF-TEST", TERRACOTTA_BG, TERRACOTTA),
            ("ZONE B · CLAIM-EVIDENCE ALIGNMENT & INTEGRITY AUDIT", GREEN_BG, GREEN),
            (
                ("01", "Figure Backbone", "Concrete data in figures", "Clear input -> output", BLUE, PANEL_IVORY),
                ("02", "Skim Self-Test", "Title + Figs + Tables only", "Fails if story is unclear", TERRACOTTA, PANEL_IVORY),
                ("03", "Worked Trace", "Concrete before abstract", "Positive + negative pair", INDIGO, PANEL_IVORY),
                ("04", "Attr-Value Table", "Real values, no checkmarks", "Shows explicit trade-off", AMBER, PANEL_IVORY),
                ("05", "Citation Audit", "Verifies every BibTeX key", "Checks claim support", GREEN, PANEL_IVORY),
                ("06", "Slop Blocker", "Strips filler & overclaim", "Enforces human register", RED, RED_BG),
            ),
            ("skim", "trace", "evidence-aligned draft", "audit", "strip"),
            "Solid arrows: academic manuscript craft pipeline | Dashed crimson: overclaim & AI-slop rejection gate.",
        ),
        (
            "02b-contract-failure-modes",
            "Chapter 02: Typed Contract Failure Modes Before Service Wiring",
            "Comparing silent schema drift against fail-closed typed contracts on retrieval and evidence payloads",
            ("ZONE A · INPUT VALIDATION & SCHEMA CONTRACT BOUNDARY", BLUE_BG, BLUE),
            ("ZONE B · DETERMINISTIC ERROR CODES & TRACEABILITY", GREEN_BG, GREEN),
            (
                ("01", "Raw Request", "Query, top_k, role, date", "Untrusted JSON payload", TERRACOTTA, PANEL_IVORY),
                ("02", "Schema Validator", "Rejects unknown fields", "Enforces type & bounds", BLUE, PANEL_IVORY),
                ("03", "Typed Evidence", "Chunk ID + page + offset", "Immutable span record", INDIGO, PANEL_IVORY),
                ("04", "Version Pin", "Matches corpus + model", "Prevents vector mismatch", GREEN, PANEL_IVORY),
                ("05", "Audit Envelope", "Returns score + reason", "Reproducible locally", AMBER, PANEL_IVORY),
                ("06", "Fail-Closed 422", "Invalid contract -> stop", "Zero silent coercion", RED, RED_BG),
            ),
            ("check", "bind", "validated contract object", "emit", "422"),
            "Solid arrows: contract-first validation path | Dashed crimson: explicit 422 fail-closed contract rejection.",
        ),
        (
            "07b-browser-wasm-memory-budget",
            "Two browser labs use two different workloads",
            "Run score calculations on a teaching corpus, or trace retrieval back to a PDF you choose.",
            ("RAG NOTEBOOK · BUNDLED SYNTHETIC CORPUS", GREEN_BG, GREEN),
            ("BROWSER INSPECTOR · USER-SELECTED OR SAMPLE PDF", INDIGO_BG, INDIGO),
            (
                ("01", "Bundled Corpus", "64 sample documents", "Seven subject collections", BLUE, PANEL_IVORY),
                ("02", "Run Retrieval", "Deterministic projections", "BM25 and rank fusion", GREEN, PANEL_IVORY),
                ("03", "Inspect a Score", "Open a cell and its JSON", "See terms and rank inputs", AMBER, PANEL_IVORY),
                ("04", "Build PDF Chunks", "PDF.js extracts page data", "Keep page and span IDs", INDIGO, PANEL_IVORY),
                ("05", "Select Dense Retrieval", "Explicit MiniLM on WebGPU", "Prepare pinned model assets", TERRACOTTA, PANEL_IVORY),
                ("06", "Report Backend Failure", "No implicit change of scorer", "BM25 is a separate action", RED, RED_BG),
            ),
            ("load", "trace", "separate lab", "embed", "on failure"),
            "The Notebook runs its own teaching calculations. Open the Inspector separately to work with actual PDF pages.",
        ),
        (
            "08c-startup-readiness-probe",
            "Chapter 08: Source-Bound Startup & Fail-Fast Readiness Probes",
            "Verifying index manifest, embedding dimension, and corpus checksum before serving the first query",
            ("ZONE A · ARTIFACT CHECKSUM & DIMENSION COMPATIBILITY", BLUE_BG, BLUE),
            ("ZONE B · READINESS PROBE & ZERO-SILENT-CORRUPTION STARTUP", GREEN_BG, GREEN),
            (
                ("01", "Load Manifest", "Reads corpus + model SHA", "Pins exact chunk schema", BLUE, PANEL_IVORY),
                ("02", "Checksum Audit", "Verifies index file bytes", "Catches partial writes", INDIGO, PANEL_IVORY),
                ("03", "Dim & Metric Check", "384-d cosine == embedder", "Blocks vector mismatch", AMBER, PANEL_IVORY),
                ("04", "Warmup Query", "Runs 1 golden canary", "Verifies top-1 citation", GREEN, PANEL_IVORY),
                ("05", "Ready Endpoint", "Flips /ready -> HTTP 200", "Opens live traffic gate", TERRACOTTA, PANEL_IVORY),
                ("06", "Fail-Fast Exit", "Mismatch -> exit non-zero", "Never serves bad index", RED, RED_BG),
            ),
            ("hash", "dim", "verified index handle", "200", "exit"),
            "Solid arrows: source-bound startup checks | Dashed crimson: fail-fast exit on manifest or dimension drift.",
        ),
        (
            "10d-canary-eval-and-observability",
            "Chapter 10: Production RAG Canary Evaluation & Trace Observability",
            "Closing the loop from live latency/faithfulness traces back into offline 48-query regression gates",
            ("ZONE A · LIVE TRACE CAPTURE & CANARY TRAFFIC SPLIT", INDIGO_BG, INDIGO),
            ("ZONE B · COMPONENT METRICS & AUTOMATED ROLLBACK GATE", GREEN_BG, GREEN),
            (
                ("01", "Canary Split", "Routes 5% traffic to v2", "Logs prompt + chunk IDs", BLUE, PANEL_IVORY),
                ("02", "Span Telemetry", "Embed / search / gen ms", "Tracks prefix cache hit", INDIGO, PANEL_IVORY),
                ("03", "Retrieval Metrics", "Recall@5 & MRR on 48 Qs", "Isolates retriever drop", GREEN, PANEL_IVORY),
                ("04", "Faithfulness Gate", "Checks claim-to-span %", "Flags ungrounded digits", AMBER, PANEL_IVORY),
                ("05", "Promote Release", "All thresholds green", "Shifts 100% traffic", TERRACOTTA, PANEL_IVORY),
                ("06", "Auto Rollback", "Recall or faith regresses", "Reverts to v1 cleanly", RED, RED_BG),
            ),
            ("span", "eval", "component score report", "ship", "halt"),
            "Solid arrows: canary observability & promotion path | Dashed crimson: automated rollback on metric regression.",
        ),
        # 14 New Multi-Chapter Architecture Diagrams for WS-R4 (Total non-OSEF = 88)
        (
            "weflow-rbac-prefilter-vs-postfilter",
            "WeFlow-Harness: SQLite Pre-Filter RBAC vs. Leaky Post-Filter Top-K",
            "Injecting WHERE domain IN (...) before BM25 + Dense RRF prevents rank-starvation and existence leaks",
            ("ZONE A · FAIL-CLOSED SQL PRE-FILTER (WEFLOW RBAC ENGINE)", BLUE_BG, BLUE),
            ("ZONE B · MONOTONIC PROVENANCE LOCK & CONTRASTIVE REJECTION", GREEN_BG, GREEN),
            (
                ("01", "Role Allowlist", "client/welcoming/sales/dev", "Unknown role -> 0 rows", BLUE, PANEL_IVORY),
                ("02", "SQL WHERE Filter", "Filters domain IN (...) first", "Zero restricted rows scored", INDIGO, PANEL_IVORY),
                ("03", "Hybrid RRF (k=60)", "FTS5 BM25 + bge-m3 cosine", "Public FAQ ranks #1 clean", GREEN, PANEL_IVORY),
                ("04", "Provenance Lock", "user_fact(3) > sys(2) > ai(1)", "Blocks AI summary clobber", AMBER, PANEL_IVORY),
                ("05", "Dual-Floor Gate", "0.64/4.5 or 0.35 abstention", "0-token refusal on miss", TERRACOTTA, PANEL_IVORY),
                ("06", "Post-Filter Trap", "Top-3 private -> 0 results", "Leaks confidential existence", RED, RED_BG),
            ),
            ("SQL", "RRF", "permitted candidate rows", "gate", "leak"),
            "Solid arrows: verified pre-scoring SQLite RBAC path | Dashed crimson: why post-filtering leaks existence.",
        ),
        (
            "weflow-lossless-context-ledger",
            "WeFlow-Harness: 4-Scope Lossless Context Ledger & KV Prefix Pinning",
            "Append-only SQLite WAL keeps raw turns intact while SQL triggers fence private DMs from RSI",
            ("ZONE A · 4-SCOPE INTAKE & APPEND-ONLY WAL STORAGE", BLUE_BG, BLUE),
            ("ZONE B · PREFIX-STABLE COMPACTION & PRIVACY-FENCED COLD READ", GREEN_BG, GREEN),
            (
                ("01", "4-Scope Router", "Group / Forward / DM / Org", "Exact allowlist classification", TERRACOTTA, PANEL_IVORY),
                ("02", "WAL + JSONL Log", "Stores full raw turns", "Zero destructive truncation", BLUE, PANEL_IVORY),
                ("03", "16-Hex Prefix Pin", "Locks immutable sys header", "Preserves KV cache hit rate", INDIGO, PANEL_IVORY),
                ("04", "Verbatim Tail", "Older -> [system] summary", "Recent turns untouched", GREEN, PANEL_IVORY),
                ("05", "RSI Cold Read", "SELECT WHERE rsi_elig = 1", "Feeds Draft-PR loop only", AMBER, PANEL_IVORY),
                ("06", "DM Trigger Fence", "BEFORE INSERT -> elig = 0", "Zero 1-on-1 DM leak to RSI", RED, RED_BG),
            ),
            ("log", "pin", "eligible ledger slice", "read", "deny"),
            "Solid arrows: lossless storage & KV-stable view | Dashed crimson: SQL trigger isolating private DMs.",
        ),
        (
            "weflow-tool-pruner-ast-gate",
            "WeFlow-Harness: 34->11 RoleToolPruner, AST Merge & 0-Token SOP Gates",
            "Enforcing read-only allowlists BEFORE threshold<=20 early returns and validating diffs with ast.parse",
            ("ZONE A · PRE-EARLY-RETURN MCP TOOL PRUNER (34 -> 11 TOOLS)", BLUE_BG, BLUE),
            ("ZONE B · WORKTREE AST CROSS-FILE GATE & 0-TOKEN SOP CHECKS", GREEN_BG, GREEN),
            (
                ("01", "34 MCP Tools", "11 RO + 23 write tools", "Unlisted fails closed", BLUE, PANEL_IVORY),
                ("02", "Pre-Prune Filter", "Drops writes BEFORE <=20", "Neutralizes pool-size trap", INDIGO, PANEL_IVORY),
                ("03", "Role Projection", "Read-only sees 11 tools", "Write schema unreachable", GREEN, PANEL_IVORY),
                ("04", "Worktree Slice", "Isolated branch per agent", "Zero shared working tree", AMBER, PANEL_IVORY),
                ("05", "AST Symbol Gate", "ast.parse + arity verify", "0-token pre-merge audit", TERRACOTTA, PANEL_IVORY),
                ("06", "Block Bad Merge", "Missing symbol -> exit 1", "Halts broken commit early", RED, RED_BG),
            ),
            ("drop", "11RO", "scoped tool execution", "AST", "halt"),
            "Solid arrows: least-privilege MCP & AST pipeline | Dashed crimson: 0-token fail-closed merge rejection.",
        ),
        (
            "weflow-wal-lease-and-staging-swap",
            "WeFlow-Harness Ops: SQLite WAL Single-Lease & Zero-Clobber Next.js Swap",
            "Preventing duplicate worker claims and mid-build 404 chunk clobbers on live operator consoles",
            ("ZONE A · SQLITE WAL SINGLE-LEASE CLAIM & ATOMIC ATTEMPT LOCK", BLUE_BG, BLUE),
            ("ZONE B · ISOLATED .next-staging BUILD & ATOMIC DIRECTORY SWAP", GREEN_BG, GREEN),
            (
                ("01", "Task Queue Row", "Pending attempt in SQLite", "WAL mode concurrent read", BLUE, PANEL_IVORY),
                ("02", "BEGIN IMMEDIATE", "Atomic lease_owner claim", "1 winner, N-1 backoff", INDIGO, PANEL_IVORY),
                ("03", "Build Staging", "NEXT_DIST_DIR=.next-staging", "Live .next/ stays untouched", AMBER, PANEL_IVORY),
                ("04", "Smoke & tsc Gate", "BUILD_ID + HTTP 200 check", "Verifies before cutover", GREEN, PANEL_IVORY),
                ("05", "Atomic Swap", "mv .next .next-prev && swap", "Instant 1-cmd rollback", TERRACOTTA, PANEL_IVORY),
                ("06", "Abort on Fail", "Staging error -> keep live", "Zero 404 chunk window", RED, RED_BG),
            ),
            ("lock", "build", "verified staging bundle", "swap", "keep"),
            "Solid arrows: atomic lease & zero-clobber deploy | Dashed crimson: aborting failed build without clobber.",
        ),
        (
            "weflow-oom-and-dual-timer-guard",
            "WeFlow-Harness Ops: OOM Guardrails, Dual-Timer Masking & UNKNOWN Sync",
            "Stopping silent memory-pressure kills and overlapping cron/systemd double-dispatch incidents",
            ("ZONE A · MEMORY WATERMARK & SINGLE-AUTHORITY TIMER CUTOVER", TERRACOTTA_BG, TERRACOTTA),
            ("ZONE B · ATOMIC QUOTA LOCK & FAIL-CLOSED EXTERNAL SWITCHES", GREEN_BG, GREEN),
            (
                ("01", "OOM Watermark", "Watches RSS & GPU VRAM", "Sheds batch before OOM", TERRACOTTA, PANEL_IVORY),
                ("02", "Mask Legacy Cron", "systemctl disable old timer", "Single active scheduler", BLUE, PANEL_IVORY),
                ("03", "Daily Run Unique", "UNIQUE(proj, date, wf_ver)", "DB-level dedupe guard", INDIGO, PANEL_IVORY),
                ("04", "Quota Reserve", "BEGIN IMMEDIATE per box", "5 racers vs lim=2 -> 2 win", GREEN, PANEL_IVORY),
                ("05", "UNKNOWN Query", "Timeout -> read-only poll", "Never blind-retries send", AMBER, PANEL_IVORY),
                ("06", "Env-Only Lock", "dry_run=True by default", "Requires --check-only OK", RED, RED_BG),
            ),
            ("mask", "uniq", "single-authority dispatch", "poll", "lock"),
            "Solid arrows: OOM & single-timer ops flow | Dashed crimson: server-side env-only fail-closed switch.",
        ),
        (
            "strata-moe-vram-ddr5-offload",
            "Strata Heterogeneous MoE: 24 GiB VRAM + 250 GiB DDR5 Expert Offload",
            "Why adaptive resident-expert caching lifts Qwen MoE decode from 69.1 to 228.6 tok/s on 1x A5000",
            ("ZONE A · HOT RESIDENT LAYER IN 24 GiB RTX A5000 VRAM", BLUE_BG, BLUE),
            ("ZONE B · ADAPTIVE EXPERT SWAP ENGINE OVER 250 GiB DDR5 RAM", GREEN_BG, GREEN),
            (
                ("01", "Dense + Router", "Pinned in 22.2 GiB VRAM", "Zero PCIe wait per token", BLUE, PANEL_IVORY),
                ("02", "Resident Experts", "--resident-experts hot set", "Top active MoE experts", INDIGO, PANEL_IVORY),
                ("03", "PLE-IO in DDR5", "--ple-io ram cold experts", "Fits 250 GiB host DDR5", TERRACOTTA, PANEL_IVORY),
                ("04", "Adapt Tracker", "--adapt-every 2 decay 0.92", "Scores expert hit freq", AMBER, PANEL_IVORY),
                ("05", "Swap Budget", "--adapt-swaps 192 / step", "228.6 vs 69.1 tok/s gain", GREEN, PANEL_IVORY),
                ("06", "PCIe Thrash Cap", "Caps cold swap bandwidth", "Prevents stall on shift", RED, RED_BG),
            ),
            ("pin", "DDR5", "hot-expert hit telemetry", "swap", "cap"),
            "Solid arrows: Strata VRAM+DDR5 adaptive offload | Dashed crimson: PCIe swap-budget throttle guard.",
        ),
        (
            "strata-deltanet-kv-mtp-262k",
            "Strata 262K Context Budgeting: DeltaNet, INT8 KV & 4-Token MTP",
            "Fitting 262,144-token sessions into 24 GiB VRAM with INT8 KV, 32 GiB cache, and speculative draft",
            ("ZONE A · 262K HYBRID ATTENTION & INT8 KV MEMORY BUDGET", BLUE_BG, BLUE),
            ("ZONE B · 32 GiB CONVERSATION CACHE & 4-TOKEN MTP SPECULATION", INDIGO_BG, INDIGO),
            (
                ("01", "Hybrid DeltaNet", "Linear-time recurrent layers", "Slashes quadratic KV RAM", BLUE, PANEL_IVORY),
                ("02", "INT8 KV Quant", "--kv int8 --max-context 262k", "Halves attention KV bytes", INDIGO, PANEL_IVORY),
                ("03", "VRAM KV Window", "--kv-resident 32768 tokens", "Hot window stays on GPU", GREEN, PANEL_IVORY),
                ("04", "32 GiB Conv Cache", "--conversation-cache-mib", "Reuses multi-turn prefix", AMBER, PANEL_IVORY),
                ("05", "4-Token MTP", "--mtp --spec 4 min-p 0.5", "Verifies 4 drafts/pass", TERRACOTTA, PANEL_IVORY),
                ("06", "Reject Fallback", "Draft miss -> exact token", "Zero quality degradation", RED, RED_BG),
            ),
            ("int8", "32k", "prefix-cached KV state", "MTP4", "exact"),
            "Solid arrows: 262K KV quantization & 4-token MTP path | Dashed crimson: exact-distribution rejection fallback.",
        ),
        (
            "strata-dual-node-hot-standby",
            "Heterogeneous Serving: Dual-Node Hot-Standby Cutover & Vision Sidecar",
            "Pairing a multi-slot primary master with a single-slot Strata standby and decoupled vision sidecar",
            ("ZONE A · INTERACTIVE MASTER & VISION SIDECAR ROUTING", BLUE_BG, BLUE),
            ("ZONE B · PRIORITY SLOT BUS & SUB-SECOND FAILOVER PREEMPTION", GREEN_BG, GREEN),
            (
                ("01", "Primary Master", "Multi-slot 262K interactive", "Pinned turn-boundary KV", BLUE, PANEL_IVORY),
                ("02", "Vision Sidecar", "mmproj-BF16 decoupled", "Never blocks text slots", INDIGO, PANEL_IVORY),
                ("03", "Health & Alias", "Verifies loaded weight ID", "Rejects stale model alias", AMBER, PANEL_IVORY),
                ("04", "Priority Queue", "P0 FAILOVER > P1 > P2", "Cross-process slot lock", TERRACOTTA, PANEL_IVORY),
                ("05", "Standby Strata", "Single-slot 262K fallback", "Preserves context window", GREEN, PANEL_IVORY),
                ("06", "Preempt P2 <1s", "Aborts idle RSI on outage", "Zero interactive starve", RED, RED_BG),
            ),
            ("route", "probe", "failover P0 dispatch", "lock", "abort"),
            "Solid arrows: dual-node serving & vision sidecar | Dashed crimson: sub-second background preemption.",
        ),
        (
            "ac-4layer-workflow-derivation",
            "Agent Continue v5.9.1: First-Principles 4-Layer Windows-Linux Derivation",
            "Why local research workflows require separating Browser, Native Host, Tunnel, and Cluster MCP",
            ("ZONE A · WINDOWS DESKTOP BOUNDARY (BROWSER + NATIVE HOST)", BLUE_BG, BLUE),
            ("ZONE B · TUNNEL TRANSPORT & CLUSTER EXECUTION BOUNDARY", GREEN_BG, GREEN),
            (
                ("01", "L1 Browser DOM", "Chrome MV3 Web Tabs", "Captures context safely", TERRACOTTA, PANEL_IVORY),
                ("02", "L2 Native Host", "Localhost loopback + stdio", "DPAPI secret isolation", BLUE, PANEL_IVORY),
                ("03", "L3 Transport", "Workers Relay / OpenSSH", "Survives laptop sleep", INDIGO, PANEL_IVORY),
                ("04", "L4 Cluster MCP", "Remote GPU/repo tools", "Scoped workspace root", GREEN, PANEL_IVORY),
                ("05", "Audit Ledger", "Append-only audit.jsonl", "Zero raw secret logging", AMBER, PANEL_IVORY),
                ("06", "Layer Isolation", "Fault stays in 1 layer", "No cascading restart", RED, RED_BG),
            ),
            ("MV3", "pipe", "authenticated tunnel", "MCP", "fence"),
            "Solid arrows: 4-layer Windows-to-Linux derivation | Dashed crimson: per-layer fault containment boundary.",
        ),
        (
            "ac-mv3-gemini-guard-26tools",
            "Agent Continue v5.9.1: MV3 Gemini Guard & 26-Tool Unified Security Gate",
            "Pairing Deny+Allow DOM guards with one shared mcp-security.mjs gate across HTTP and Stdio",
            ("ZONE A · CHROME MV3 SCHEDULER & PAIRED GEMINI BANNER GUARD", TERRACOTTA_BG, TERRACOTTA),
            ("ZONE B · UNIFIED 26-TOOL (18 CORE + 8 UIA) SECURITY GATE", BLUE_BG, BLUE),
            (
                ("01", "MV3 Scheduler", "Manages active IDE tabs", "Detects stalled turns", TERRACOTTA, PANEL_IVORY),
                ("02", "Gemini Guard", "Paired Deny+Allow selectors", "Blocks accidental clicks", AMBER, PANEL_IVORY),
                ("03", "18 Core Tools", "Shell, file, PTY, SSH", "Strict workspace root", BLUE, PANEL_IVORY),
                ("04", "8 UIA Tools", "Opt-in Computer Use", "Disabled unless consented", INDIGO, PANEL_IVORY),
                ("05", "mcp-security.mjs", "Unified HTTP + Stdio gate", "Checks kill-switch + path", GREEN, PANEL_IVORY),
                ("06", "Sanitized Deny", "Paused/unsafe -> 423/403", "0 secrets in error body", RED, RED_BG),
            ),
            ("guard", "route", "policy-checked tool call", "allow", "deny"),
            "Solid arrows: MV3 guard & 26-tool policy path | Dashed crimson: fail-closed 423/403 sanitized rejection.",
        ),
        (
            "ac-l1-l6-reboot-ladder",
            "Agent Continue v5.9.1: L1-L6 Reboot Recovery Ladder & <5s Self-Test",
            "Pinpointing exact failures across /readyz, /ext/status, and bounded POST /ext/self-test in <5s",
            ("ZONE A · LAYERED L1-L6 HEALTH PROBES (<5s BOUNDED SELF-TEST)", INDIGO_BG, INDIGO),
            ("ZONE B · DETERMINISTIC REBOOT LADDER & PAUSE-PRESERVING RECOVERY", GREEN_BG, GREEN),
            (
                ("01", "L1-L2 Local", "MV3 worker + /readyz", "Confirms host PID + port", BLUE, PANEL_IVORY),
                ("02", "L3-L4 Relay", "/ext/status + 198.18 TUN", "Catches Fake-IP / DNS", INDIGO, PANEL_IVORY),
                ("03", "L5-L6 MCP", "tools/list 26-tool check", "Validates SSH jump-host", GREEN, PANEL_IVORY),
                ("04", "Pause Respect", "paused==true -> keep 423", "Never overrides operator", AMBER, PANEL_IVORY),
                ("05", "120s Stand-Down", "Clean drain -> standby", "Zero split-brain loops", TERRACOTTA, PANEL_IVORY),
                ("06", "Exact Fault ID", "Returns failing L1..L6", "Halts blind retry storm", RED, RED_BG),
            ),
            ("L2->3", "L4->6", "self-test verdict", "drain", "stop"),
            "Solid arrows: bounded <5s L1-L6 diagnostic ladder | Dashed crimson: fail-closed halt with exact layer code.",
        ),
        (
            "email-mcp-9stdio-27cloud-router",
            "Universal Email MCP: 9-Tool Local Stdio vs. 27-Tool Cloud HTTP Router",
            "Shared provider core with strict transport separation between desktop stdio and cloud Streamable HTTP",
            ("ZONE A · DUAL-TRANSPORT MCP INGRESS (LOCAL STDIO vs. CLOUD HTTP)", BLUE_BG, BLUE),
            ("ZONE B · SHARED PROVIDER CORE & BOUNDED MIME NORMALIZATION", GREEN_BG, GREEN),
            (
                ("01", "9-Tool Stdio", "Local IDE / Claude / Codex", "Zero public HTTP socket", BLUE, PANEL_IVORY),
                ("02", "27-Tool Cloud", "Streamable HTTP + SSE", "Multi-tenant tool router", INDIGO, PANEL_IVORY),
                ("03", "MIME Clipper", "2.4 MB HTML -> 4,096 chars", "Tags untrusted_content", TERRACOTTA, PANEL_IVORY),
                ("04", "Gmail REST", "OAuth thread/label sync", "Native users.drafts API", GREEN, PANEL_IVORY),
                ("05", "IMAP / SMTP", "Unified folder & envelope", "TLS-enforced transport", AMBER, PANEL_IVORY),
                ("06", "Direct Send Ban", "No unfenced send_email", "Forces draft-first flow", RED, RED_BG),
            ),
            ("9/27", "clip", "normalized provider call", "draft", "ban"),
            "Solid arrows: dual-transport provider routing | Dashed crimson: banning direct unfenced send tools.",
        ),
        (
            "email-mcp-sha256-tamper-fence",
            "Universal Email MCP: 3-Gate Out-of-Band Approval & SHA-256 Tamper Fence",
            "Cryptographically binding recipient, subject, and body digest so prompt injection cannot swap targets",
            ("ZONE A · DRAFT STAGING & SHA-256 CONTENT BINDING (GATES 1 & 2)", TERRACOTTA_BG, TERRACOTTA),
            ("ZONE B · SINGLE-USE APPROVAL TOKEN & UNKNOWN RECONCILIATION (GATE 3)", GREEN_BG, GREEN),
            (
                ("01", "Gate 1: Draft", "create_draft -> draft_id", "0 outbound bytes sent", TERRACOTTA, PANEL_IVORY),
                ("02", "Gate 2: SHA-256", "Hash(id | to | subj | body)", "Locks exact wire payload", AMBER, PANEL_IVORY),
                ("03", "Human Review UI", "Out-of-band confirmation", "Single-use signed token", BLUE, PANEL_IVORY),
                ("04", "Gate 3: Verify", "Recomputes digest + HMAC", "Matches exact staged text", INDIGO, PANEL_IVORY),
                ("05", "Audited Send", "Transmits + logs msg_id", "Invalidates token once", GREEN, PANEL_IVORY),
                ("06", "Tamper / 403", "Edited recipient -> abort", "Timeout -> UNKNOWN poll", RED, RED_BG),
            ),
            ("hash", "sign", "out-of-band approval", "send", "abort"),
            "Solid arrows: 3-gate cryptographic approval path | Dashed crimson: fail-closed tamper abort & timeout guard.",
        ),
        (
            "email-mcp-oauth-pkce-neon-isolation",
            "Universal Email MCP: OAuth 2.1 PKCE S256 & Isolated Cloud Deployment",
            "Isolating multi-tenant credentials, Neon Postgres state, and Vercel deploys from static web sites",
            ("ZONE A · OAUTH 2.1 PKCE S256 & PER-TENANT TOKEN SCOPING", INDIGO_BG, INDIGO),
            ("ZONE B · ISOLATED VERCEL PROJECT, NEON STATE & 323-TEST CI GATE", GREEN_BG, GREEN),
            (
                ("01", "PKCE S256 Auth", "code_challenge + verifier", "Blocks auth-code intercept", INDIGO, PANEL_IVORY),
                ("02", "Tenant Scopes", "1 mailbox -> 1 project_id", "Zero cross-tenant reads", BLUE, PANEL_IVORY),
                ("03", "Isolated Vercel", "Dedicated cloud project", "Decoupled from docs site", TERRACOTTA, PANEL_IVORY),
                ("04", "Neon Ledger", "Approval & job audit rows", "Parameterized SQL only", GREEN, PANEL_IVORY),
                ("05", "323 Vitest CI", "Lint + typecheck + build", "Every PR verified green", AMBER, PANEL_IVORY),
                ("06", "Scope Reject", "Foreign tenant -> 403", "Zero secret echo in logs", RED, RED_BG),
            ),
            ("PKCE", "bind", "isolated cloud deploy", "test", "403"),
            "Solid arrows: OAuth 2.1 PKCE & isolated cloud pipeline | Dashed crimson: cross-tenant fail-closed block.",
        ),
    ]
    return tuple((lambda s=sp: _sunlit_6step_doc(*s)) for sp in specs)


BUILDERS = (
    # 13 Non-OSEF Macro Architecture Diagrams (OSEF handled exclusively by WS-P3B)
    build_weflow_harness,
    build_heterogeneous_control_plane,
    build_debate_engine,
    build_agent_continue_architecture,
    build_agent_continue_system,
    build_agent_continue_transport,
    build_forge_docs,
    build_cs496_version_precondition_gate,
    build_reviewreceipt_blind_ballot_flow,
    build_llava_gi_lora_pipeline,
    build_universal_email_mcp_router,
    build_newspulse_serverless_pipeline,
    build_academic_writing_skill_diagnostics,
    # 11 Non-OSEF Micro Execution-Trace Diagrams
    build_qwen_kv_speculative_serving,
    build_agent_continue_l1_l6_selftest,
    build_weflow_rbac_query_trace,
    build_zebra_source_pinned_audit,
    build_cs496_precondition_decision_tree,
    build_debate_cis_sarif_pipeline,
    build_reviewreceipt_permutation_unmask,
    build_llava_gi_lora_vqa_flow,
    build_email_mcp_dispatch_fence,
    build_newspulse_walkforward_window,
    build_academic_skill_diagnostic_pass,
    # 18 New v7 Sunlit Paper 1160px Architecture & Deep-Dive Diagrams (Total non-OSEF = 74)
    *_v7_extra_builders(),
)


def _overlap(a: tuple[float, float, float, float], b: tuple[float, float, float, float]) -> bool:
    return a[0] < b[2] and a[2] > b[0] and a[1] < b[3] and a[3] > b[1]


def _dist_pt_seg(px: float, py: float, x1: float, y1: float, x2: float, y2: float) -> float:
    dx, dy = x2 - x1, y2 - y1
    l2 = dx * dx + dy * dy
    if l2 == 0:
        return math.hypot(px - x1, py - y1)
    t = max(0.0, min(1.0, ((px - x1) * dx + (py - y1) * dy) / l2))
    return math.hypot(px - (x1 + t * dx), py - (y1 + t * dy))


def _dist_pt_svg_path(px: float, py: float, d: str) -> float:
    pts: list[tuple[float, float]] = []
    for tok in re.findall(r"[MLQ]\s*[^MLQ]+", d or ""):
        coords = [float(v) for v in re.findall(r"-?\d+(?:\.\d+)?", tok)]
        if tok[0] in ("M", "L") and len(coords) >= 2:
            pts.append((coords[0], coords[1]))
        elif tok[0] == "Q" and len(coords) >= 4:
            pts.extend([(coords[0], coords[1]), (coords[2], coords[3])])
    if len(pts) < 2:
        return 0.0
    return min(_dist_pt_seg(px, py, pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1]) for i in range(len(pts) - 1))


def _strict_node_and_pill_audit(stem: str, svg_text: str) -> list[str]:
    """Mirror test_project_pages.py strict node-vs-node, pill-vs-node, pill-vs-pill & <=24px path checks."""
    errs: list[str] = []
    root = ET.fromstring(svg_text)
    boxes: list[tuple[str, tuple[float, float, float, float]]] = []
    pills: list[tuple[str, tuple[float, float, float, float]]] = []
    container_prefixes = ("lane", "zone", "pool", "hdr", "ftr")
    container_exact = {"panel", "tiers", "legend", "title", "sub", "hdr_title", "hdr_sub", "ftr_legend"}
    for g in root.findall("svg:g", SVG_NS):
        dv = g.attrib.get("data-vertex", "")
        de = g.attrib.get("data-edge", "")
        bbox_raw = g.attrib.get("data-bbox", "")
        if dv and not dv.startswith(container_prefixes) and dv not in container_exact:
            if bbox_raw:
                bx, by, bw, bh = (float(v) for v in bbox_raw.split(","))
                boxes.append((dv, (bx, by, bx + bw, by + bh)))
        if de:
            pb_raw = g.attrib.get("data-pill-bbox", "")
            if pb_raw:
                px, py, pw, ph = (float(v) for v in pb_raw.split(","))
                pill_box = (px, py, px + pw, py + ph)
                pills.append((de, pill_box))
                path_el = g.find("svg:path", SVG_NS)
                if path_el is not None:
                    cx = (pill_box[0] + pill_box[2]) / 2.0
                    cy = (pill_box[1] + pill_box[3]) / 2.0
                    dmin = _dist_pt_svg_path(cx, cy, path_el.attrib.get("d", ""))
                    if dmin > 24.0:
                        errs.append(f"{stem}.svg: detached pill {de} ({dmin:.1f}px > 24.0px from SVG path)")
    for i in range(len(boxes)):
        for j in range(i + 1, len(boxes)):
            if _overlap(boxes[i][1], boxes[j][1]):
                errs.append(f"{stem}.svg: node {boxes[i][0]} overlaps node {boxes[j][0]}")
    for p_name, p_box in pills:
        for b_name, b_box in boxes:
            if _overlap(p_box, b_box):
                errs.append(f"{stem}.svg: pill {p_name} overlaps node {b_name}")
    for i in range(len(pills)):
        for j in range(i + 1, len(pills)):
            if _overlap(pills[i][1], pills[j][1]):
                errs.append(f"{stem}.svg: pill {pills[i][0]} overlaps pill {pills[j][0]}")
    return errs


def main() -> None:
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    all_errors: list[str] = []
    generated = 0
    for builder in BUILDERS:
        doc = builder()
        if doc.stem in renderer.HANDBOOK_STEMS:
            continue
        generated += 1
        drawio_path = FIGURES_DIR / f"{doc.stem}.drawio"
        svg_path = FIGURES_DIR / f"{doc.stem}.svg"
        drawio_xml = build_drawio_xml(doc)
        with drawio_path.open("w", encoding="utf-8", newline="\n") as fh:
            fh.write(drawio_xml)
        warnings: list[str] = []
        svg_text = renderer.render_drawio_to_svg(
            drawio_path,
            overflow_warnings=warnings,
        )
        all_errors.extend(renderer.validate_svg_and_drawio(drawio_path, svg_text, warnings))
        all_errors.extend(_strict_node_and_pill_audit(doc.stem, svg_text))
        with svg_path.open("w", encoding="utf-8", newline="\n") as fh:
            fh.write(svg_text)
        print(f"Generated {drawio_path.name} ({drawio_path.stat().st_size} B) -> {svg_path.stat().st_size} B")

    if all_errors:
        for err in all_errors:
            print(f"CHECK FAIL: {err}", file=sys.stderr)
        sys.exit(1)
    print(f"CHECK PASS: {generated} Clear-Paper v6 project diagrams verified clean (0 warnings, 0 collisions).")


if __name__ == "__main__":
    main()
