"""Generate 7 bespoke Kunling Semantic v2 Draw.io + SVG diagrams for portfolio project briefs.

Each diagram translates its real codebase architecture into semantic Kunling v2 shapes
(cloud, cylinder3, hexagon, document, docStack=1, chunkStack=1, process, ellipse,
rhombus, blockArrow=down, dashed worker pools) styled on Sunlit Paper (#f5f1e8)
with Forest Ink (#1a2e1f) and Forest Green (#1f5b42), and compiles via
``scripts/render_drawio_svg.py`` with embedded pinned Manrope typography and strict
``--check`` verification.
"""
from __future__ import annotations

from dataclasses import dataclass
from html import escape
from pathlib import Path
import sys
import xml.etree.ElementTree as ET

SCRIPTS_DIR = Path(__file__).resolve().parent
REPO_ROOT = SCRIPTS_DIR.parent
FIGURES_DIR = REPO_ROOT / "figures"

if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import render_drawio_svg as renderer  # noqa: E402

PAPER_BG = "#ffffff"
PANEL_IVORY = "#f8fafc"
SOFT_SAND = "#f1f5f9"
INK = "#0F172A"
MUTED = "#475569"

GREEN = "#047857"
GREEN_BG = "#ecfdf5"
BLUE = "#002fa7"
BLUE_BG = "#eef2ff"
INDIGO = "#6d28d9"
INDIGO_BG = "#f5f3ff"
AMBER = "#b45309"
AMBER_BG = "#fffbeb"
RED = "#dc2626"
RED_BG = "#fff1f2"
BORDER_WARM = "#94a3b8"

FONT_STACK = "Manrope,'Segoe UI',system-ui,sans-serif"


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


def build_drawio_xml(doc: DiagramDoc) -> str:
    lines = [
        '<mxfile host="app.diagrams.net" agent="generate_project_diagrams.py" version="24.7.17">',
        f'  <diagram id="{escape(doc.diagram_id)}" name="{escape(doc.title)}">',
        f'    <mxGraphModel dx="{doc.width}" dy="{doc.height}" grid="1" gridSize="10" page="1" pageScale="1" '
        f'pageWidth="{doc.width}" pageHeight="{doc.height}" background="{PAPER_BG}" canvasBorder="0">',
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
    ET.fromstring(xml_text)
    return xml_text


def _hdr(title: str, subtitle: str, width: int = 1440) -> tuple[VertexSpec, VertexSpec]:
    w = width - 88
    return (
        VertexSpec(
            "hdr_title",
            f"<b>{title}</b>",
            f"text;html=1;fontFamily={FONT_STACK};fontColor={INK};fontSize=20;fontStyle=1;align=left;",
            44,
            14,
            w,
            30,
        ),
        VertexSpec(
            "hdr_sub",
            subtitle,
            f"text;html=1;fontFamily={FONT_STACK};fontColor={MUTED};fontSize=12;align=left;",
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
        f"text;html=1;fontFamily={FONT_STACK};fontColor={MUTED};fontSize=11;align=left;",
        44,
        y,
        width - 88,
        24,
    )


def _s_pool(
    stroke: str = GREEN,
    fill: str = PANEL_IVORY,
    fsize: int = 12,
    zone_pill: str | None = None,
    zone_pill_fill: str = "#f8fafc",
) -> str:
    zpill = f"zonePill={zone_pill};zonePillFill={zone_pill_fill};zonePillColor={stroke};" if zone_pill else ""
    return (
        f"rounded=1;arcSize=8;container=1;dashed=1;dashPattern=8 4;fillColor={fill};"
        f"strokeColor={stroke};strokeWidth=1.7;verticalAlign=top;align=left;spacingLeft=16;"
        f"spacingTop=8;fontSize={fsize};fontStyle=1;fontColor={INK};shadow=0;{zpill}"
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
    card_border = "#fca5a5" if is_alert else "#cbd5e1"
    v5 = f"cardAccent={stroke};cardAccentPos={accent_pos};"
    if icon:
        v5 += f"icon={icon};"
    if badge:
        v5 += f"badge={badge};"
    if spec_chip:
        v5 += f"specChip={spec_chip};"
    return (
        f"rounded=1;arcSize=10;fillColor={card_fill};strokeColor={card_border};strokeWidth=1.3;{dash}"
        f"fontSize={fsize};fontColor={INK};align=center;verticalAlign=middle;{v5}"
    )


def _s_shape(extra: str, fill: str, stroke: str, fsize: int = 12, dashed: bool = False) -> str:
    dash = "dashed=1;dashPattern=8 4;" if dashed else ""
    return (
        f"{extra};fillColor={fill};strokeColor={stroke};strokeWidth=1.8;{dash}"
        f"fontSize={fsize};fontColor={INK};align=center;verticalAlign=middle;shadow=0;"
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
    fsize: int = 11,
) -> str:
    dash = "dashed=1;dashPattern=8 4;" if dashed else ""
    return (
        f"edgeStyle=orthogonalEdgeStyle;strokeColor={stroke};strokeWidth={width:g};"
        f"startArrow={start_arrow};endArrow={end_arrow};{dash}fontSize={fsize};"
        f"exitX={ex:g};exitY={ey:g};entryX={nx:g};entryY={ny:g};"
    )


def _badge(n: int, color: str = GREEN) -> str:
    return f'<font color="{color}"><b>[{n:02d}]</b></font>'


# ---------------------------------------------------------------------------
# 1. WeFlow-Harness v6.3.0 — Left-to-Right Gated Matrix + Bottom Browser Pool
# ---------------------------------------------------------------------------
def build_weflow_harness() -> DiagramDoc:
    h1, h2 = _hdr(
        "WeFlow-Harness v6.3.0 — Scope Matrix, 4-Tier SQL RBAC & 5-Stage Browser Lab",
        "Decoupled edge adapters feed fail-closed SQLite WAL+FTS5 RBAC, hybrid RRF, 34-tool MCP pruning, and parity tests.",
    )
    vertices = (
        h1,
        h2,
        VertexSpec(
            "pool_lab",
            f"{_badge(6)} 5-Stage Parity Browser Lab (weflow_site/)",
            _s_pool(GREEN, PANEL_IVORY, 12),
            44,
            458,
            1352,
            234,
        ),
        VertexSpec(
            "n1_edges",
            f"<b>{_badge(1, BLUE)} Zero-Import Edges</b><br><i>edge_heartbeat · wechat</i><br>isolated telemetry",
            _s_shape("shape=cloud", BLUE_BG, BLUE, 11),
            44,
            92,
            236,
            118,
        ),
        VertexSpec(
            "g_scope",
            "<b>Scope Matrix</b><br><i>2-way opt-in</i>",
            _s_shape("rhombus", AMBER_BG, AMBER, 12),
            366,
            94,
            210,
            114,
        ),
        VertexSpec(
            "n_deny",
            "<b>Fail-Closed Drop</b><br><i>unscoped denied</i>",
            _s_shape("ellipse", RED_BG, RED, 11, dashed=True),
            190,
            286,
            216,
            82,
        ),
        VertexSpec(
            "n2_ledger",
            f"<b>{_badge(2, INDIGO)} Scope & Ledger</b><br><i>LosslessContextLedger</i><br>event replay lock",
            _s_shape("docStack=1", INDIGO_BG, INDIGO, 11),
            664,
            96,
            218,
            110,
        ),
        VertexSpec(
            "n3_db",
            f"<b>{_badge(3)} 4-Tier SQL RBAC</b><br><i>SQLite WAL + FTS5</i><br>ALLOWED_DOMAINS",
            _s_shape("shape=cylinder3;size=16", GREEN_BG, GREEN, 11),
            970,
            86,
            220,
            128,
        ),
        VertexSpec(
            "n4_rrf",
            f"<b>{_badge(4)} Hybrid RRF Engine</b><br><i>PROVENANCE_RANK</i><br>BM25 + dense lock",
            _s_shape("shape=hexagon;size=18", GREEN_BG, GREEN, 11),
            1144,
            274,
            252,
            106,
        ),
        VertexSpec(
            "n5_mcp",
            f"<b>{_badge(5, BLUE)} 34-Tool MCP & Pruner</b><br><i>weflow/mcp_server.py</i><br>git_pool + pure reads",
            _s_shape("shape=process;size=12", BLUE_BG, BLUE, 11),
            806,
            274,
            244,
            106,
        ),
        VertexSpec(
            "g_ast",
            "<b>AST Guard</b><br><i>secret filter</i>",
            _s_shape("rhombus", AMBER_BG, AMBER, 12),
            516,
            270,
            200,
            114,
        ),
        VertexSpec(
            "ba_lab",
            "",
            _s_shape("blockArrow=down", GREEN_BG, GREEN, 10),
            910,
            394,
            36,
            54,
        ),
        VertexSpec(
            "lab_1",
            "<b>Stage 1 · Scope</b><br><i>opt-in matrix check</i>",
            _s_shape("shape=process;size=10", SOFT_SAND, GREEN, 11),
            72,
            524,
            222,
            126,
        ),
        VertexSpec(
            "lab_2",
            "<b>Stage 2 · RBAC</b><br><i>4-tier SQL filter</i>",
            _s_shape("shape=process;size=10", SOFT_SAND, BLUE, 11),
            340,
            524,
            222,
            126,
        ),
        VertexSpec(
            "lab_3",
            "<b>Stage 3 · Ledger</b><br><i>lossless context replay</i>",
            _s_shape("docStack=1", INDIGO_BG, INDIGO, 11),
            608,
            524,
            222,
            126,
        ),
        VertexSpec(
            "lab_4",
            "<b>Stage 4 · Pruner</b><br><i>git_pool & tool slice</i>",
            _s_shape("shape=hexagon;size=16", GREEN_BG, GREEN, 11),
            876,
            524,
            222,
            126,
        ),
        VertexSpec(
            "lab_5",
            "<b>Stage 5 · Growth</b><br><i>verified parity green</i>",
            _s_shape("ellipse", GREEN_BG, GREEN, 11),
            1144,
            536,
            222,
            102,
        ),
        _legend(
            "ftr_legend",
            "<b>Legend:</b> Solid arrows = scoped runtime flow · Red dashed = fail-closed denial · Dashed bottom pool = 5-stage browser verification parity lab.",
            712,
        ),
    )
    edges = (
        EdgeSpec("e1", "n1_edges", "g_scope", "scan", _s_edge(BLUE, 2.2, 1.0, 0.5, 0.0, 0.5)),
        EdgeSpec("e2", "g_scope", "n2_ledger", "allowed", _s_edge(GREEN, 2.2, 1.0, 0.5, 0.0, 0.5)),
        EdgeSpec("e2_drop", "g_scope", "n_deny", "denied", _s_edge(RED, 2.0, 0.5, 1.0, 0.5, 0.0, dashed=True), ((471, 242), (298, 242))),
        EdgeSpec("e3", "n2_ledger", "n3_db", "FTS5 WAL", _s_edge(INDIGO, 2.2, 1.0, 0.5, 0.0, 0.5)),
        EdgeSpec("e4", "n3_db", "n4_rrf", "role-scoped", _s_edge(GREEN, 2.2, 1.0, 0.5, 0.5, 0.0), ((1270, 150),)),
        EdgeSpec("e5", "n4_rrf", "n5_mcp", "top-k", _s_edge(GREEN, 2.2, 0.0, 0.5, 1.0, 0.5)),
        EdgeSpec("e6", "n5_mcp", "g_ast", "pre-exec", _s_edge(BLUE, 2.2, 0.0, 0.5, 1.0, 0.5)),
        EdgeSpec("e7_block", "g_ast", "n_deny", "unsafe", _s_edge(RED, 2.0, 0.0, 0.5, 1.0, 0.5, dashed=True)),
        EdgeSpec("l1", "lab_1", "lab_2", "", _s_edge(GREEN, 1.8, 1.0, 0.5, 0.0, 0.5)),
        EdgeSpec("l2", "lab_2", "lab_3", "", _s_edge(BLUE, 1.8, 1.0, 0.5, 0.0, 0.5)),
        EdgeSpec("l3", "lab_3", "lab_4", "", _s_edge(INDIGO, 1.8, 1.0, 0.5, 0.0, 0.5)),
        EdgeSpec("l4", "lab_4", "lab_5", "", _s_edge(GREEN, 1.8, 1.0, 0.5, 0.0, 0.5)),
    )
    return DiagramDoc(
        "weflow-harness-architecture",
        "weflow-harness-architecture",
        "WeFlow-Harness v6.3.0 Architecture",
        1440,
        760,
        vertices,
        edges,
    )


# ---------------------------------------------------------------------------
# 2. OSEF Evidence Fusion — Top Baseline Strip + Main Stream + Right Causal Panel
# ---------------------------------------------------------------------------
def build_osef_evidence() -> DiagramDoc:
    h1, h2 = _hdr(
        "OSEF (arXiv v3) — Evidence-to-Plan Conditioning & Compatible-Mass Decoding",
        "Matched dev-data comparisons across NIV, CrossTask & COIN: 11 video sources, 14 settings across 9 planner families.",
    )
    vertices = (
        h1,
        h2,
        VertexSpec(
            "zone_base",
            "Flat Single-Frame Baseline (No Temporal Interval Conditioning)",
            _s_pool(RED, RED_BG, 11),
            44,
            82,
            910,
            104,
        ),
        VertexSpec(
            "zone_osef",
            "OSEF Evidence-to-Plan Adapter & Compatible-Mass Pooling (arXiv v3)",
            _s_pool(GREEN, PANEL_IVORY, 12),
            44,
            204,
            910,
            496,
        ),
        VertexSpec(
            "pool_windows",
            "Candidate Interval Conditioning Pool (Same-Video Overlap Lattice)",
            _s_pool(BLUE, BLUE_BG, 11),
            64,
            426,
            504,
            142,
        ),
        VertexSpec(
            "zone_audit",
            "11-Source Benchmark & Single-Reference Diagnostic",
            _s_pool(INDIGO, INDIGO_BG, 12),
            986,
            82,
            410,
            618,
        ),
        VertexSpec("bq", "<b>Start & Goal Text</b><br><i>initial + goal states</i>", _s_box(PANEL_IVORY, RED, 11), 64, 118, 192, 54),
        VertexSpec("bf", "<b>Single-Clip Selection</b><br><i>no overlap pooling</i>", _s_box(PANEL_IVORY, RED, 11), 356, 118, 224, 54),
        VertexSpec("bo", "<b>Isolated Top-1 Heuristic</b>", _s_shape("ellipse", PANEL_IVORY, RED, 11, dashed=True), 690, 116, 240, 58),
        VertexSpec(
            "o1_query",
            f"<b>{_badge(1, BLUE)} Start & Goal Query</b><br><i>Conditioned state spec</i><br>candidate video set",
            _s_shape("document;size=0.18", BLUE_BG, BLUE, 11),
            64,
            254,
            208,
            104,
        ),
        VertexSpec(
            "o2_lattice",
            f"<b>{_badge(2)} Candidate Intervals</b><br><i>Same-video temporal spans</i><br>overlap compatibility",
            _s_shape("chunkStack=1", GREEN_BG, GREEN, 11),
            356,
            254,
            230,
            104,
        ),
        VertexSpec(
            "ba_win",
            "",
            _s_shape("blockArrow=down", GREEN_BG, GREEN, 10),
            454,
            368,
            34,
            48,
        ),
        VertexSpec("pw1", "<b>Per-Interval Plan</b><br><i>distinct action order</i>", _s_box(PANEL_IVORY, BLUE, 10), 80, 470, 144, 82),
        VertexSpec("pw2", "<b>Overlap IoU Gate</b><br><i>sufficiently overlapping</i>", _s_box(PANEL_IVORY, BLUE, 10), 244, 470, 144, 82),
        VertexSpec("pw3", "<b>Same Sequence</b><br><i>identical complete plan</i>", _s_box(PANEL_IVORY, BLUE, 10), 408, 470, 144, 82),
        VertexSpec(
            "o3_adapter",
            f"<b>{_badge(3)} Evidence-to-Plan</b><br><i>Condition plan decoding</i><br>per candidate interval",
            _s_shape("shape=hexagon;size=18", GREEN_BG, GREEN, 11),
            686,
            254,
            246,
            104,
        ),
        VertexSpec(
            "o4_pool",
            f"<b>{_badge(4, BLUE)} Compatible-Mass</b><br><i>Pool probability mass</i><br>+2.40 to +6.79 pp v3",
            _s_shape("shape=process;size=12", BLUE_BG, BLUE, 11),
            686,
            426,
            246,
            106,
        ),
        VertexSpec(
            "o_verdict",
            "<b>Joint Plan + Interval</b><br><i>matched dev comparisons</i>",
            _s_shape("ellipse", GREEN_BG, GREEN, 11),
            698,
            596,
            222,
            82,
        ),
        VertexSpec(
            "o5_suite",
            f"<b>{_badge(5, INDIGO)} 11 Video Sources</b><br><i>NIV · CrossTask · COIN</i><br>14 settings · 9 planners",
            _s_shape("shape=cylinder3;size=16", PANEL_IVORY, INDIGO, 11),
            1042,
            134,
            298,
            124,
        ),
        VertexSpec(
            "o_gate",
            "<b>Single Ref?</b><br><i>video + plan + IoU</i>",
            _s_shape("rhombus", AMBER_BG, AMBER, 12),
            1070,
            312,
            242,
            122,
        ),
        VertexSpec(
            "o6_causal",
            f"<b>{_badge(6, INDIGO)} NIV Ref Diagnostic</b><br><i>16-bin (+2.40) vs Orig (-3.10)</i><br>predictions held fixed",
            _s_shape("shape=process;size=12", PANEL_IVORY, INDIGO, 11),
            1026,
            510,
            330,
            116,
        ),
        _legend(
            "ftr_legend",
            "<b>Legend:</b> Red strip = baseline without pooling · Dashed worker pool = interval compatibility · Right panel = NIV, CrossTask & COIN single-reference evaluation (v3).",
            716,
        ),
    )
    edges = (
        EdgeSpec("be1", "bq", "bf", "raw rank", _s_edge(RED, 1.8, 1.0, 0.5, 0.0, 0.5, dashed=True)),
        EdgeSpec("be2", "bf", "bo", "no pooling", _s_edge(RED, 1.8, 1.0, 0.5, 0.0, 0.5, dashed=True)),
        EdgeSpec("oe1", "o1_query", "o2_lattice", "query", _s_edge(BLUE, 2.2, 1.0, 0.5, 0.0, 0.5)),
        EdgeSpec("oe2", "o2_lattice", "o3_adapter", "intervals", _s_edge(GREEN, 2.2, 1.0, 0.5, 0.0, 0.5)),
        EdgeSpec("oe3", "pw3", "o4_pool", "overlap mass", _s_edge(BLUE, 2.2, 1.0, 0.5, 0.0, 0.5), ((636, 511), (636, 479))),
        EdgeSpec("oe4", "o3_adapter", "o4_pool", "posteriors", _s_edge(GREEN, 2.2, 0.5, 1.0, 0.5, 0.0)),
        EdgeSpec("oe5", "o4_pool", "o_verdict", "select plan", _s_edge(GREEN, 2.2, 0.5, 1.0, 0.5, 0.0)),
        EdgeSpec("oe_suite", "o5_suite", "o_gate", "14 settings", _s_edge(INDIGO, 2.0, 0.5, 1.0, 0.5, 0.0)),
        EdgeSpec("oe_aud", "o_gate", "o6_causal", "ref shift", _s_edge(INDIGO, 2.0, 0.5, 1.0, 0.5, 0.0)),
        EdgeSpec("oe_cross", "o_verdict", "o_gate", "joint eval", _s_edge(INDIGO, 2.2, 1.0, 0.5, 0.0, 0.5), ((968, 637), (968, 373))),
    )
    return DiagramDoc(
        "osef-evidence-fusion",
        "osef-evidence-fusion",
        "OSEF Temporal Evidence Fusion",
        1440,
        760,
        vertices,
        edges,
    )


# ---------------------------------------------------------------------------
# 3. Heterogeneous Inference Control Plane — 3-Pool Fan-Out + Worktree/0-Token Gate
# ---------------------------------------------------------------------------
def build_heterogeneous_control_plane() -> DiagramDoc:
    h1, h2 = _hdr(
        "Heterogeneous Inference Control Plane — OpenAI Bus, 3 Compute Pools & 0-Token Gate",
        "Sanitized tiered workstation orchestration: 125B-A6B MoE on 24 GB GPU + 250 GiB DDR5 (262,144-token limit), failover routing & gates.",
    )
    vertices = (
        h1,
        h2,
        VertexSpec("pool_t2", "Tier 2 Sparse MoE Workstation Pool", _s_pool(GREEN, PANEL_IVORY, 12), 44, 282, 424, 198),
        VertexSpec("pool_t3", "Tier 3 Local Continuity Pool", _s_pool(BLUE, PANEL_IVORY, 12), 508, 282, 424, 198),
        VertexSpec("pool_media", "On-Demand Burst Media Pool", _s_pool(INDIGO, PANEL_IVORY, 12), 972, 282, 424, 198),
        VertexSpec(
            "h_clients",
            "<b>Agents & Sessions</b><br><i>IDE · CLI · Batch</i><br>unified requests",
            _s_shape("shape=cloud", BLUE_BG, BLUE, 11),
            44,
            92,
            248,
            114,
        ),
        VertexSpec(
            "h1_bus",
            f"<b>{_badge(1)} OpenAI Routing Bus</b><br><i>/v1/chat/completions</i><br>failover routing & health",
            _s_shape("shape=hexagon;size=18", GREEN_BG, GREEN, 11),
            392,
            94,
            306,
            110,
        ),
        VertexSpec(
            "h_router",
            "<b>Tier & SLA Arbiter</b><br><i>latency + memory policy</i><br>abstract host roles only",
            _s_shape("shape=process;size=12", SOFT_SAND, GREEN, 11),
            798,
            94,
            274,
            110,
        ),
        VertexSpec(
            "h_lease",
            "<b>Active Tier Lease</b><br><i>isolated lane</i>",
            _s_shape("ellipse", GREEN_BG, GREEN, 11),
            1168,
            106,
            226,
            86,
        ),
        VertexSpec("ba_t2", "", _s_shape("blockArrow=down", GREEN_BG, GREEN, 10), 238, 224, 36, 48),
        VertexSpec("ba_t3", "", _s_shape("blockArrow=down", BLUE_BG, BLUE, 10), 702, 224, 36, 48),
        VertexSpec("ba_media", "", _s_shape("blockArrow=down", INDIGO_BG, INDIGO, 10), 1166, 224, 36, 48),
        VertexSpec(
            "h2_moe",
            f"<b>{_badge(2)} 24 GB GPU + 250 GiB DDR5</b><br><i>125B-A6B MoE · INT8 KV</i><br>262,144-token configured limit",
            _s_shape("shape=cylinder3;size=16", GREEN_BG, GREEN, 11),
            84,
            334,
            344,
            126,
        ),
        VertexSpec(
            "h3_local",
            f"<b>{_badge(3, BLUE)} Local Continuity Pool</b><br><i>Quantized Standby Lane</i><br>fallback on upstream restart",
            _s_shape("shape=process;size=12", BLUE_BG, BLUE, 11),
            548,
            342,
            344,
            112,
        ),
        VertexSpec(
            "h6_media",
            f"<b>{_badge(6, INDIGO)} On-Demand Burst Media</b><br><i>Vision & Diffusion Worker</i><br>starts on job → releases on exit",
            _s_shape("chunkStack=1", INDIGO_BG, INDIGO, 11),
            1012,
            342,
            344,
            112,
        ),
        VertexSpec(
            "h4_sop",
            f"<b>{_badge(4, INDIGO)} 5-Layer Worktree SOP</b><br><i>Architect → Worker → Gate</i><br>Reviewer → Owner tree",
            _s_shape("docStack=1", INDIGO_BG, INDIGO, 11),
            44,
            544,
            306,
            116,
        ),
        VertexSpec(
            "h5_gate",
            f"<b>{_badge(5, AMBER)} 0-Token Gate</b><br><i>tests · AST · secrets</i>",
            _s_shape("rhombus", AMBER_BG, AMBER, 12),
            480,
            536,
            290,
            132,
        ),
        VertexSpec(
            "h_ship",
            "<b>Verified Merge Receipt</b><br><i>tests + static clean</i><br>pinned SHA artifact",
            _s_shape("shape=cylinder3;size=14", GREEN_BG, GREEN, 11),
            866,
            540,
            258,
            124,
        ),
        VertexSpec(
            "h_hold",
            "<b>Fail-Closed Hold</b><br><i>fix before review</i>",
            _s_shape("ellipse", RED_BG, RED, 11, dashed=True),
            1214,
            560,
            182,
            84,
        ),
        _legend(
            "ftr_legend",
            "<b>Legend:</b> Zero literal IPs, hostnames, or host paths · Block drops dispatch into 3 tiered pools · Bottom 0-token gates reject bad code pre-review.",
            716,
        ),
    )
    edges = (
        EdgeSpec("he1", "h_clients", "h1_bus", "OpenAI API", _s_edge(BLUE, 2.2, 1.0, 0.5, 0.0, 0.5)),
        EdgeSpec("he2", "h1_bus", "h_router", "health route", _s_edge(GREEN, 2.2, 1.0, 0.5, 0.0, 0.5)),
        EdgeSpec("he3", "h_router", "h_lease", "lease", _s_edge(GREEN, 2.2, 1.0, 0.5, 0.0, 0.5)),
        EdgeSpec("he4", "h4_sop", "h5_gate", "candidate diff", _s_edge(INDIGO, 2.2, 1.0, 0.5, 0.0, 0.5)),
        EdgeSpec("he5", "h5_gate", "h_ship", "0 errors", _s_edge(GREEN, 2.2, 1.0, 0.5, 0.0, 0.5)),
        EdgeSpec("he6", "h5_gate", "h_hold", "fail", _s_edge(RED, 2.0, 0.5, 1.0, 0.5, 1.0, dashed=True), ((625, 686), (1305, 686))),
        EdgeSpec("he_p2", "h2_moe", "h4_sop", "branch diff", _s_edge(GREEN, 2.0, 0.5, 1.0, 0.5, 0.0), ((256, 510), (197, 510))),
        EdgeSpec("he_p3", "h3_local", "h4_sop", "", _s_edge(BLUE, 1.8, 0.5, 1.0, 0.72, 0.0, dashed=True), ((720, 506), (264, 506))),
        EdgeSpec("he_pm", "h6_media", "h4_sop", "", _s_edge(INDIGO, 1.8, 0.5, 1.0, 0.85, 0.0, dashed=True), ((1184, 514), (304, 514))),
    )
    return DiagramDoc(
        "heterogeneous-inference-control-plane",
        "heterogeneous-inference-control-plane",
        "Heterogeneous Inference Control Plane",
        1440,
        760,
        vertices,
        edges,
    )


# ---------------------------------------------------------------------------
# 4. Debate Engine + ReviewReceipt — Cross-Panel Adversarial Debate & Blind Room
# ---------------------------------------------------------------------------
def build_debate_engine() -> DiagramDoc:
    h1, h2 = _hdr(
        "Debate Engine & ReviewReceipt — Adversarial Multi-Round Critique + Blind /blind Room",
        "Typed Pydantic v2 claims spawn parallel critic hexagons before identity stripping feeds deterministic SARIF and blinded votes.",
    )
    vertices = (
        h1,
        h2,
        VertexSpec(
            "zone_debate",
            "Multi-Round Adversarial Debate Orchestrator (debate-engine)",
            _s_pool(BLUE, PANEL_IVORY, 12),
            44,
            84,
            836,
            616,
        ),
        VertexSpec(
            "pool_critiques",
            f"{_badge(2)} Adversarial Multi-Round Critique Pool (DebateOrchestrator)",
            _s_pool(GREEN, SOFT_SAND, 11),
            68,
            280,
            788,
            152,
        ),
        VertexSpec(
            "zone_blind",
            "Order-Masked /blind Peer Review (reviewreceipt-deepspace)",
            _s_pool(GREEN, PANEL_IVORY, 12),
            924,
            84,
            472,
            616,
        ),
        VertexSpec(
            "d1_schema",
            f"<b>{_badge(1, BLUE)} Pydantic v2 Claim</b><br><i>config · critique · consensus</i><br>typed task schema",
            _s_shape("document;size=0.18", BLUE_BG, BLUE, 11),
            306,
            126,
            312,
            92,
        ),
        VertexSpec("ba_debate", "", _s_shape("blockArrow=down", GREEN_BG, GREEN, 10), 444, 224, 36, 48),
        VertexSpec(
            "dc_pro",
            "<b>Proponent</b><br><i>evidence claim</i>",
            _s_shape("shape=hexagon;size=16", PANEL_IVORY, BLUE, 11),
            90,
            328,
            222,
            86,
        ),
        VertexSpec(
            "dc_skep",
            "<b>Skeptic</b><br><i>counter-critique</i>",
            _s_shape("shape=hexagon;size=16", PANEL_IVORY, RED, 11),
            351,
            328,
            222,
            86,
        ),
        VertexSpec(
            "dc_aud",
            "<b>Audit Judge</b><br><i>quorum check</i>",
            _s_shape("shape=hexagon;size=16", PANEL_IVORY, GREEN, 11),
            612,
            328,
            222,
            86,
        ),
        VertexSpec(
            "d3_strip",
            f"<b>{_badge(3, INDIGO)} Identity Strip & Dissent</b><br><i>anonymize_critiques()</i><br>preserve minority signal",
            _s_shape("shape=process;size=12", INDIGO_BG, INDIGO, 11),
            84,
            526,
            320,
            110,
        ),
        VertexSpec(
            "d4_sarif",
            f"<b>{_badge(4, BLUE)} CI SARIF & Metrics</b><br><i>output/sarif.py</i><br>eval/metrics.py",
            _s_shape("document;size=0.18", BLUE_BG, BLUE, 11),
            510,
            526,
            320,
            110,
        ),
        VertexSpec(
            "d5_blind",
            f"<b>{_badge(5)} Order-Masked /blind</b><br><i>Room: order1 !== order2</i><br>blinded A/B slot swap",
            _s_shape("chunkStack=1", GREEN_BG, GREEN, 11),
            974,
            132,
            372,
            110,
        ),
        VertexSpec(
            "d_lock",
            "<b>Ballot Lock?</b><br><i>A | B | tie</i>",
            _s_shape("rhombus", AMBER_BG, AMBER, 12),
            1026,
            316,
            268,
            122,
        ),
        VertexSpec(
            "d6_receipt",
            f"<b>{_badge(6)} Receipt Store</b><br><i>submitBlindVote()</i><br>syncBlindReceipt()",
            _s_shape("shape=cylinder3;size=16", GREEN_BG, GREEN, 11),
            954,
            512,
            234,
            134,
        ),
        VertexSpec(
            "d_verdict",
            "<b>Canonical Receipt</b><br><i>locked audit</i>",
            _s_shape("ellipse", GREEN_BG, GREEN, 11),
            1224,
            536,
            152,
            88,
        ),
        _legend(
            "ftr_legend",
            "<b>Legend:</b> Left panel = adversarial multi-round debate & SARIF · Right panel = order-masked blind vote & immutable receipt store.",
            716,
        ),
    )
    edges = (
        EdgeSpec("de_strip", "dc_pro", "d3_strip", "rounds", _s_edge(INDIGO, 2.2, 0.5, 1.0, 0.35, 0.0), ((201, 474), (196, 474)), (0, 8)),
        EdgeSpec("de_skep", "dc_skep", "d3_strip", "", _s_edge(RED, 1.6, 0.5, 1.0, 0.65, 0.0, dashed=True), ((462, 464), (292, 464))),
        EdgeSpec("de_aud", "dc_aud", "d3_strip", "", _s_edge(GREEN, 1.6, 0.5, 1.0, 0.85, 0.0), ((723, 454), (356, 454))),
        EdgeSpec("de_sarif", "d3_strip", "d4_sarif", "findings", _s_edge(BLUE, 2.2, 1.0, 0.5, 0.0, 0.5)),
        EdgeSpec("de_cross", "d4_sarif", "d5_blind", "blind pairs", _s_edge(GREEN, 2.2, 1.0, 0.5, 0.0, 0.5), ((902, 581), (902, 187))),
        EdgeSpec("de_vote", "d5_blind", "d_lock", "submit vote", _s_edge(GREEN, 2.0, 0.5, 1.0, 0.5, 0.0)),
        EdgeSpec("de_store", "d_lock", "d6_receipt", "commit", _s_edge(GREEN, 2.0, 0.5, 1.0, 0.5, 0.0), ((1160, 468), (1071, 468))),
        EdgeSpec("de_ok", "d6_receipt", "d_verdict", "", _s_edge(GREEN, 2.0, 1.0, 0.5, 0.0, 0.5)),
    )
    return DiagramDoc(
        "debate-engine-architecture",
        "debate-engine-architecture",
        "Debate Engine and ReviewReceipt Architecture",
        1440,
        760,
        vertices,
        edges,
    )


# ---------------------------------------------------------------------------
# 5. Agent Continue v5.9.0 — 3-Swimlane Plane + L1–L6 /ext/self-test & mcp-security.mjs
# ---------------------------------------------------------------------------
def build_agent_continue_system() -> DiagramDoc:
    h1, h2 = _hdr(
        "Agent Continue v5.9.0 — End-to-End L1–L6 Architecture & Unified Security Gate",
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
        VertexSpec("zone_security", "[4] mcp-security.mjs — Unified Tool Gate (HTTP + Stdio)", _s_pool(INK, SOFT_SAND, 12), 866, 78, 538, 624),
        VertexSpec(
            "ac_tabs",
            "<b>AI Web Tabs</b><br><i>ChatGPT · Your Dot</i><br>Gemini · Claude",
            _s_shape("shape=cloud", GREEN_BG, GREEN, 11),
            84,
            92,
            218,
            102,
        ),
        VertexSpec(
            "ac_1",
            "<b>[1] MV3 Scheduler &amp; Gemini Guard</b><br><i>background.js · content.js · adapter.js</i><br>paired Deny+Allow gem-banner guard",
            _s_shape("shape=process;size=12", BLUE_BG, BLUE, 11),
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
            _s_shape("chunkStack=1", INDIGO_BG, INDIGO, 11),
            84,
            392,
            364,
            108,
        ),
        VertexSpec(
            "ac_dpapi",
            "<b>DPAPI &amp; Audit</b><br><i>ProtectedData</i><br>audit.jsonl",
            _s_shape("shape=cylinder3;size=14", AMBER_BG, AMBER, 11),
            482,
            384,
            190,
            122,
        ),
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
            _s_shape("shape=hexagon;size=18", AMBER_BG, AMBER, 11),
            516,
            566,
            302,
            110,
        ),
        VertexSpec(
            "p_start",
            "<b>tools/list</b> or <b>tools/call</b> (HTTP / Stdio)",
            _s_shape("ellipse", GREEN_BG, GREEN, 11),
            976,
            120,
            300,
            48,
        ),
        VertexSpec(
            "p_d1",
            "<b>Kill Switch Gate</b><br><i>paused == true?</i>",
            _s_shape("rhombus", BLUE_BG, BLUE, 11),
            906,
            194,
            286,
            96,
        ),
        VertexSpec(
            "p_d2",
            "<b>Computer Use Consent</b><br><i>UIA tools disabled?</i>",
            _s_shape("rhombus", BLUE_BG, BLUE, 11),
            906,
            326,
            286,
            96,
        ),
        VertexSpec(
            "p_d3",
            "<b>Path & Shell Guard</b><br><i>.ssh · workspace check</i>",
            _s_shape("rhombus", BLUE_BG, BLUE, 11),
            906,
            458,
            286,
            86,
        ),
        VertexSpec(
            "p_ok",
            "<b>Execute & Audit</b><br><i>run 26-tool MCP</i><br>append audit.jsonl",
            _s_shape("shape=cylinder3;size=14", GREEN_BG, GREEN, 11),
            890,
            590,
            228,
            100,
        ),
        VertexSpec(
            "p_block",
            "<b>Fail-Closed Block</b><br><i>sanitized reject</i><br>0 secrets leaked",
            _s_shape("shape=hexagon;size=16", RED_BG, RED, 11, dashed=True),
            1154,
            592,
            230,
            96,
        ),
        _legend(
            "ftr_legend",
            "<b>Legend:</b> Solid arrows = [01]->[03] runtime & audit flow · Red dashed = [04] Kill Switch & mcp-security.mjs fail-closed rejections.",
            718,
        ),
    )
    edges = (
        EdgeSpec("ae_tab", "ac_tabs", "ac_1", "DOM guard", _s_edge(GREEN, 2.0, 1.0, 0.5, 0.0, 0.5)),
        EdgeSpec("e1", "ac_1", "ac_2", "[01] /ext/* 39140..39150", _s_edge(INK, 2.6, 0.25, 1.0, 0.9026, 0.0)),
        EdgeSpec("e2", "ac_2", "ac_5", "[02] mcp-stdio.env", _s_edge(INK, 2.6, 0.42, 1.0, 0.58, 0.0), ((278, 370), (295, 370)), (0, 0)),
        EdgeSpec("e_dpapi", "ac_5", "ac_dpapi", "", _s_edge(AMBER, 1.8, 1.0, 0.5, 0.0, 0.5)),
        EdgeSpec("e3", "ac_5", "ac_6", "[03] Tunnel / SSH -J", _s_edge(INK, 2.6, 0.5, 1.0, 0.0, 0.5), ((266, 526), (470, 526), (470, 621)), (0, 0)),
        EdgeSpec("e_rel", "ac_3", "ac_6", "OAuth 2.1", _s_edge(BLUE, 2.0, 1.0, 0.5, 0.0, 0.5)),
        EdgeSpec("e4", "ac_2", "p_d1", "[04] Kill Switch", _s_edge(RED, 2.4, 1.0, 0.5, 0.0, 0.5, dashed=True), ((770, 301), (770, 242))),
        EdgeSpec("pe1", "p_start", "p_d1", "", _s_edge(INK, 1.8, 0.5, 1.0, 0.5, 0.0), ((1126, 180), (1049, 180))),
        EdgeSpec("pe2", "p_d1", "p_d2", "unpaused", _s_edge(GREEN, 1.8, 0.5, 1.0, 0.5, 0.0)),
        EdgeSpec("pe3", "p_d2", "p_d3", "permitted", _s_edge(GREEN, 1.8, 0.5, 1.0, 0.5, 0.0)),
        EdgeSpec("pe4", "p_d3", "p_ok", "pass", _s_edge(GREEN, 2.0, 0.5, 1.0, 0.5, 0.0), ((1049, 566), (1004, 566))),
        EdgeSpec("pe_b1", "p_d1", "p_block", "paused", _s_edge(RED, 1.8, 1.0, 0.5, 0.72, 0.0, dashed=True), ((1360, 242), (1360, 562), (1320, 562)), (0, -90)),
        EdgeSpec("pe_b2", "p_d2", "p_block", "CU off", _s_edge(RED, 1.8, 1.0, 0.5, 0.5, 0.0, dashed=True), ((1312, 374), (1312, 574), (1269, 574)), (0, -40)),
        EdgeSpec("pe_b3", "p_d3", "p_block", "unsafe", _s_edge(RED, 1.8, 1.0, 0.5, 0.28, 0.0, dashed=True), ((1244, 506), (1244, 582), (1218, 582)), (0, -8)),
    )
    return DiagramDoc(
        "agent-continue-system-architecture",
        "agent-continue-system-architecture",
        "Agent Continue v5.9.0 Architecture",
        1440,
        760,
        vertices,
        edges,
    )


# ---------------------------------------------------------------------------
# 6. Agent Continue v5.9.0 Transport & Recovery — Workers Default + Self-Test
# ---------------------------------------------------------------------------
def build_agent_continue_transport() -> DiagramDoc:
    h1, h2 = _hdr(
        "Agent Continue v5.9.0 — Workers Default, DPAPI Secrets & L1–L6 Reboot Recovery",
        "cloudflare-worker OAuth default, OpenAI Tunnel stdio parity, 198.18 Fake-IP diagnosis, and bounded /ext/self-test.",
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
        VertexSpec("zone_recovery", "Reboot Self-Heal & 120s Stand-Down Recovery Loop", _s_pool(INK, SOFT_SAND, 12), 866, 76, 538, 626),
        VertexSpec(
            "r_clients",
            "<b>[6] AI Clients & MV3 Silent-Pause Guard</b><br><i>ChatGPT/Dot (Official Tunnel) · Gemini & Claude (OAuth 2.1)</i><br>onInstalled skips nag on pure scheduler or paused bridge",
            _s_shape("shape=cloud", GREEN_BG, GREEN, 11),
            84,
            84,
            732,
            90,
        ),
        VertexSpec(
            "r1_stdio",
            "<b>[1] Pinned OpenAI Tunnel Stdio</b><br><i>tunnel-client v0.0.22 (SHA-256)</i><br>reads mcp-stdio.env · zero keys",
            _s_shape("shape=process;size=12", BLUE_BG, BLUE, 11),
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
            _s_shape("shape=hexagon;size=18", GREEN_BG, GREEN, 11),
            84,
            372,
            304,
            90,
        ),
        VertexSpec(
            "r5_backup",
            "<b>[5] Quick Tunnel Broker</b><br><i>public-endpoint.mjs failover</i><br>120s grace cooldown standby",
            _s_shape("docStack=1", AMBER_BG, AMBER, 11),
            494,
            366,
            322,
            92,
        ),
        VertexSpec(
            "r3_dpapi",
            "<b>[3] Windows DPAPI</b><br><i>ProtectedData</i><br>CurrentUser ACLs",
            _s_shape("shape=cylinder3;size=16", AMBER_BG, AMBER, 11),
            84,
            516,
            280,
            160,
        ),
        VertexSpec(
            "r4_watchdog",
            "<b>[4] Zero-UAC Logon Watchdog</b><br><i>AtLogOn RestartInterval=1m (no .vbs)</i><br>port 39140..39150 → bridge-port.json",
            _s_shape("shape=process;size=12", GREEN_BG, GREEN, 11),
            458,
            528,
            358,
            140,
        ),
        VertexSpec("t_start", "Windows Logon / Health Event", _s_shape("ellipse", GREEN_BG, GREEN, 11), 976, 120, 300, 48),
        VertexSpec("t_d1", "<b>Watchdog Alive?</b><br><i>bridge-port.json live</i>", _s_shape("rhombus", BLUE_BG, BLUE, 11), 906, 194, 286, 96),
        VertexSpec("t_d2", "<b>Primary Healthy?</b><br><i>paused=false & Relay up</i>", _s_shape("rhombus", BLUE_BG, BLUE, 11), 906, 326, 286, 96),
        VertexSpec("t_d3", "<b>Backup Holding?</b><br><i>Quick Tunnel active</i>", _s_shape("rhombus", BLUE_BG, BLUE, 11), 906, 458, 286, 86),
        VertexSpec("t_ok", "<b>120s Stand-Down</b><br><i>failoverStandDownDelayMs</i><br>clean drain → standby", _s_shape("shape=process;size=12", GREEN_BG, GREEN, 11), 890, 590, 228, 100),
        VertexSpec("t_fail", "<b>Failover / Pause</b><br><i>promote Quick Tunnel OR</i><br>stop on paused=true", _s_shape("shape=hexagon;size=16", RED_BG, RED, 11, dashed=True), 1154, 592, 230, 96),
        _legend(
            "ftr_legend",
            "<b>Legend:</b> Solid edges = [01]->[03] tunnel, DPAPI & watchdog heal · Red dashed = [04] primary outage failover & fail-closed pause guard.",
            718,
        ),
    )
    edges = (
        EdgeSpec("re_c1", "r_clients", "r1_stdio", "[01] Tunnel stdio · OAuth 2.1", _s_edge(INK, 2.4, 0.22, 1.0, 0.5, 0.0)),
        EdgeSpec("re_conv", "r2_relay", "r_parity", "relay frames", _s_edge(BLUE, 2.0, 0.0, 0.5, 1.0, 0.5), ((444, 278), (444, 417)), (0, 36)),
        EdgeSpec("re_fail", "r1_stdio", "r5_backup", "[04] Outage -> Failover", _s_edge(RED, 2.2, 0.88, 1.0, 0.5, 0.0, dashed=True), ((367, 350), (655, 350)), (0, 0)),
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
    return DiagramDoc(
        "agent-continue-transport-recovery",
        "agent-continue-transport-recovery",
        "Agent Continue Dual Transport and Failover Recovery",
        1440,
        760,
        vertices,
        edges,
    )


# ---------------------------------------------------------------------------
# 7. Northwestern Forge x Zebra TechDocs — Verification & Non-Leaderboard Pipeline
# ---------------------------------------------------------------------------
def build_forge_docs() -> DiagramDoc:
    h1, h2 = _hdr(
        "Northwestern Forge × Zebra — Technical Documentation Verification & Precondition Pipeline",
        "Dec 2026: 54 retrospective forum cases, 9 verified findings from a separate live audit, CS 496 exclusive bundle, zero leaderboards.",
    )
    vertices = (
        h1,
        h2,
        VertexSpec(
            "zone_boundary",
            "Explicit Non-Leaderboard Evaluation Boundary",
            _s_pool(AMBER, AMBER_BG, 12),
            44,
            302,
            560,
            194,
        ),
        VertexSpec(
            "pool_delivery",
            "Delivered Signed Archive & Public Practicum Portal",
            _s_pool(GREEN, PANEL_IVORY, 12),
            654,
            302,
            742,
            194,
        ),
        VertexSpec(
            "pool_outputs",
            "Published Practicum Artifacts & Clean Provenance Deliverables",
            _s_pool(BLUE, BLUE_BG, 11),
            44,
            524,
            1352,
            174,
        ),
        VertexSpec(
            "f1_cloud",
            f"<b>{_badge(1, BLUE)} Live TechDocs Source</b><br><i>zebra-public-site-archive</i><br>public URLs preserved",
            _s_shape("shape=cloud", BLUE_BG, BLUE, 11),
            44,
            96,
            262,
            122,
        ),
        VertexSpec(
            "f2_suite",
            f"<b>{_badge(2, INDIGO)} 54-Case Forum Suite</b><br><i>guidance-planner.js</i><br>9 separate live-audit findings",
            _s_shape("docStack=1", INDIGO_BG, INDIGO, 11),
            396,
            100,
            258,
            114,
        ),
        VertexSpec(
            "f3_gate",
            f"<b>{_badge(3, AMBER)} CS 496 Gate</b><br><i>fail-closed spec</i>",
            _s_shape("rhombus", AMBER_BG, AMBER, 12),
            744,
            96,
            246,
            122,
        ),
        VertexSpec(
            "f4_bench",
            f"<b>{_badge(4)} Exclusive Workbench</b><br><i>case_workbench.py</i><br>0 network · 0 inference",
            _s_shape("shape=hexagon;size=18", GREEN_BG, GREEN, 11),
            1080,
            102,
            314,
            110,
        ),
        VertexSpec(
            "f_scope",
            "<b>54 Retrospective Forum Cases · 9 Separate Live-Audit Findings</b><br><i>Explicitly excludes synthetic commercial leaderboards</i><br>No internal corporate assets or private models exposed",
            _s_shape("document;size=0.18", PANEL_IVORY, AMBER, 11, dashed=True),
            68,
            350,
            512,
            126,
        ),
        VertexSpec("ba_delivery", "", _s_shape("blockArrow=down", GREEN_BG, GREEN, 10), 1219, 224, 36, 68),
        VertexSpec(
            "f5_manifest",
            f"<b>{_badge(5)} Signed SHA Manifest</b><br><i>DELIVERY.md</i><br>forge-2026-exhibition",
            _s_shape("shape=cylinder3;size=16", GREEN_BG, GREEN, 11),
            1088,
            346,
            286,
            132,
        ),
        VertexSpec(
            "f6_portal",
            f"<b>{_badge(6)} 4-Tab Public Portal</b><br><i>zebra-techdocs-practicum</i><br>Vercel live showcase",
            _s_shape("ellipse", GREEN_BG, GREEN, 11),
            682,
            356,
            284,
            112,
        ),
        VertexSpec("d_arc", "<b>Static Public Archive</b><br><i>clean public docs mirror</i>", _s_box(PANEL_IVORY, BLUE, 11), 68, 574, 294, 96),
        VertexSpec("d_pdf", "<b>4-Page Executive PDF</b><br><i>stakeholder summary brief</i>", _s_box(PANEL_IVORY, BLUE, 11), 404, 574, 294, 96),
        VertexSpec("d_wb", "<b>Workbench v1 Schema</b><br><i>case_workbench deterministic</i>", _s_box(PANEL_IVORY, BLUE, 11), 740, 574, 294, 96),
        VertexSpec("d_web", "<b>4-Tab Vercel Practicum</b><br><i>interactive scope & evidence</i>", _s_box(PANEL_IVORY, GREEN, 11), 1076, 574, 294, 96),
        _legend(
            "ftr_legend",
            "<b>Legend:</b> Top flow = source capture through CS 496 exclusive bundle · Amber panel = non-leaderboard scope boundary · Bottom pool = Dec 2026 deliverables.",
            712,
        ),
    )
    edges = (
        EdgeSpec("fe1", "f1_cloud", "f2_suite", "screen", _s_edge(BLUE, 2.2, 1.0, 0.5, 0.0, 0.5)),
        EdgeSpec("fe2", "f2_suite", "f3_gate", "roles", _s_edge(INDIGO, 2.2, 1.0, 0.5, 0.0, 0.5)),
        EdgeSpec("fe3", "f3_gate", "f4_bench", "verified", _s_edge(GREEN, 2.2, 1.0, 0.5, 0.0, 0.5)),
        EdgeSpec("fe_scope", "f2_suite", "f_scope", "scope lock", _s_edge(AMBER, 2.0, 0.5, 1.0, 0.85, 0.0, dashed=True), ((525, 264), (503, 264))),
        EdgeSpec("fe_ship", "f5_manifest", "f6_portal", "SHA verified", _s_edge(GREEN, 2.2, 0.0, 0.5, 1.0, 0.5)),
    )
    return DiagramDoc(
        "forge-docs-workflow",
        "forge-docs-workflow",
        "Northwestern Forge x Zebra Documentation Verification Pipeline",
        1440,
        740,
        vertices,
        edges,
    )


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
    sub_html = "<br>".join(f'<font color="#475569">{escape(line)}</font>' for line in subtitle.split("\n"))
    val = f"<b>{escape(title)}</b><br>{sub_html}" if subtitle else f"<b>{escape(title)}</b>"
    fill = RED_BG if alert else "#ffffff"
    border = "#fca5a5" if alert else "#cbd5e1"
    eff_accent = RED if alert else accent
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
        f"rounded=1;arcSize=10;fillColor={fill};strokeColor={border};strokeWidth=1.3;{dash}"
        f"fontSize={fsize};fontColor={INK};align=center;verticalAlign=middle;{extra}",
        x,
        y,
        w,
        h,
    )


# ---------------------------------------------------------------------------
# 8. Agent Continue v5.9.0 — 6-Layer (L1–L6) Clear-Paper Architecture
# ---------------------------------------------------------------------------
def build_agent_continue_architecture() -> DiagramDoc:
    h1, h2 = _hdr(
        "Agent Continue v5.9.0 — 6-Layer (L1–L6) Browser-to-Windows & Cluster Architecture",
        "Bounded <5s /ext/self-test · 18 Core + 8 Toggleable UIA (26 Tools) · Workers OAuth Default · OpenSSH Agent Forwarding",
        width=1280,
    )
    vertices = (
        h1,
        h2,
        _v5_card("l1", 60, 82, 1160, 86, "L1 · Browser Extension (MV3) & Paired-Button Consent Guard",
                 "ChatGPT · Your Dot · Gemini (gem-banner guard) · Claude Web  |  Multi-tab scheduler + /readyz reboot probes",
                 accent=INDIGO, accent_pos="left", icon="browser", badge="L1"),
        _v5_card("l2_a", 60, 194, 560, 92, "L2A · Official OpenAI Tunnel (Stdio Owner)",
                 "tunnel-client.exe single owner · native host bridge\nshared mcp-security.mjs parity (18+8 tools)",
                 accent=BLUE, accent_pos="top", icon="terminal", badge="L2A"),
        _v5_card("l2_b", 660, 194, 560, 92, "L2B · Persistent Workers Default + OAuth 2.1 DCR",
                 "cloudflare-worker default · 198.18 Fake-IP detection\n120s failover + Quick Tunnel fallback",
                 accent=GREEN, accent_pos="top", icon="shield", badge="L2B"),
        _v5_card("l3", 60, 312, 1160, 102, "L3 · Loopback Control Plane · AgentContinueBridge (127.0.0.1:39140..39150)",
                 "Port fallback · DPAPI ProtectedData secrets · L6 Kill Switch (423) · POST /ext/self-test · audit.jsonl trail",
                 accent=BLUE, accent_pos="left", icon="cpu", badge="L3", spec_chip="L1–L6 Self-Test"),
        _v5_card("l4", 60, 440, 1160, 102, "L4 · 26-Tool Streamable HTTP MCP Server (404 Session Guard)",
                 "18 Core PowerShell / File / PTY / SSH tools + 8 Toggleable Computer Use UIA tools · workspace guard",
                 accent=GREEN, accent_pos="left", icon="shield", badge="L4", spec_chip="18 + 8 = 26 Tools"),
        _v5_card("l5", 60, 568, 1160, 82, "L5 · Windows OS Persistence & Network Identity Boundary",
                 "OpenSSH ssh-agent · Task Scheduler watchdog (zero-UAC) · targeted reboot diagnostics · isolated worktree",
                 accent=AMBER, accent_pos="left", icon="db", badge="L5"),
        _v5_card("l6_a", 60, 676, 360, 80, "L6A · SSH Jump Host",
                 "Bastion ProxyJump · identity key relay",
                 accent=GREEN, accent_pos="left", icon="terminal"),
        _v5_card("l6_b", 460, 676, 360, 80, "L6B · GPU Compute Cluster",
                 "Slurm · tmux · remote training runs",
                 accent=BLUE, accent_pos="left", icon="gpu"),
        _v5_card("l6_c", 860, 676, 360, 80, "L6C · Local LLM Workstation",
                 "Local vLLM / Qwen OpenAI-compat endpoint",
                 accent=INDIGO, accent_pos="left", icon="llm"),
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
    return DiagramDoc("agent-continue-architecture", "agent-continue-architecture", "Agent Continue v5.9.0 Architecture", 1280, 804, vertices, edges)


# ---------------------------------------------------------------------------
# 9. CS 496 Evidence-Oriented Documentation Agent — Precondition Gate
# ---------------------------------------------------------------------------
def build_cs496_version_precondition_gate() -> DiagramDoc:
    h1, h2 = _hdr(
        "CS 496 Evidence-Oriented Agent — Deterministic Version & Hardware Gate",
        "Runs Python precondition predicates BEFORE LLM synthesis; separates clarify, fail-closed block, cited answer, and zero-network inspect.",
        width=1360,
    )
    vertices = (
        h1,
        h2,
        VertexSpec("zone_pre", "Precondition Gate (Before LLM)", _s_pool(BLUE, BLUE_BG, 13, "DETERMINISTIC GATE", "#ffffff"), 44, 80, 1272, 312),
        VertexSpec("zone_custody", "Custody Vault", _s_pool(GREEN, GREEN_BG, 13, "RECEIPT CUSTODY", "#ffffff"), 44, 418, 1272, 194),
        VertexSpec("c_req", "<b>Support Ticket</b><br><i>Device + Symptom</i>", _s_shape("ellipse", "#ffffff", INK, 13), 68, 128, 174, 86),
        VertexSpec("c_ctx", "<b>Attr Extractor</b><br><i>FW · OS · SKU</i>", _s_shape("shape=hexagon;size=16", BLUE_BG, BLUE, 13), 296, 124, 184, 94),
        VertexSpec("c_g1", "<b>Required Attrs<br>Known?</b>", _s_shape("rhombus", AMBER_BG, AMBER, 13), 536, 118, 166, 106),
        VertexSpec("c_g2", "<b>HW / OS Bounds<br>Satisfied?</b>", _s_shape("rhombus", AMBER_BG, AMBER, 13), 772, 118, 170, 106),
        _v5_card("c_clarify", 488, 280, 244, 78, "Clarify Required Slots", "Request OS / FW before search", accent=AMBER, accent_pos="left", icon="filter", fsize=12),
        _v5_card("c_block", 746, 272, 232, 96, "Fail-Closed Block", "Precondition violation stopped", accent=RED, accent_pos="left", alert=True, dashed=True, icon="shield", spec_chip="llm=false", fsize=12),
        VertexSpec("c_kb", "<b>Scoped Docs</b><br><i>Release + Errata</i>", _s_shape("shape=cylinder3;size=13", AMBER_BG, AMBER, 13), 1074, 110, 152, 104),
        _v5_card("c_fix", 1008, 266, 286, 102, "Cited Evidence Answer", "Version-matched fix + span IDs", accent=GREEN, accent_pos="top", icon="shield", badge="04", spec_chip="span_verified", fsize=13),
        VertexSpec("c_wb", "<b>case_workbench.py</b><br><i>mkdir(exist_ok=False)</i><br>late SHA-256 commit", _s_shape("shape=process;size=12", GREEN_BG, GREEN, 13), 86, 476, 312, 106),
        _v5_card("c_insp", 488, 476, 344, 106, "Zero-Network Inspect Mode", "Audit offline without remote calls", accent=BLUE, accent_pos="top", icon="terminal", badge="05", spec_chip="network_called=false", fsize=13),
        _v5_card("c_manifest", 928, 476, 360, 106, "Tamper-Evident Evidence Bundle", "Manifest + citations + check trace", accent=GREEN, accent_pos="top", icon="db", badge="06", spec_chip="sha256_locked", fsize=13),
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
        EdgeSpec("ec8", "c_fix", "c_wb", "Commit Bundle", _s_edge(GREEN, 2.0, 0.5, 1.0, 0.72, 0.0), points=[(1151, 405), (311, 405)]),
        EdgeSpec("ec9", "c_wb", "c_insp", "Inspect", _s_edge(BLUE, 2.0)),
        EdgeSpec("ec10", "c_insp", "c_manifest", "Verify", _s_edge(GREEN, 2.0)),
    )
    return DiagramDoc("cs496-version-precondition-gate", "cs496-version-precondition-gate", "CS 496 Precondition Gate", 1360, 660, vertices, edges)


# ---------------------------------------------------------------------------
# 10. ReviewReceipt (DeepSpace) — Blind Ballot Flow
# ---------------------------------------------------------------------------
def build_reviewreceipt_blind_ballot_flow() -> DiagramDoc:
    h1, h2 = _hdr(
        "ReviewReceipt (DeepSpace) — Double-Blind Slot Masking & Canonical Ballot Receipt",
        "Removes positional & model-identity bias via per-reviewer order masking before unmasking canonical A/B/tie votes with SHA-256 custody.",
        width=1360,
    )
    vertices = (
        h1,
        h2,
        VertexSpec("zone_prep", "Submission & Order Randomization", _s_pool(BLUE, BLUE_BG, 13, "BLIND MASKING", "#ffffff"), 44, 82, 420, 470),
        VertexSpec("zone_ui", "Order-Masked Adjudicator UI", _s_pool(INDIGO, INDIGO_BG, 13, "PER-REVIEWER VIEW", "#ffffff"), 490, 82, 400, 470),
        VertexSpec("zone_canon", "Canonical Receipt & SHA-256", _s_pool(GREEN, GREEN_BG, 13, "IMMUTABLE BALLOT", "#ffffff"), 916, 82, 400, 470),
        VertexSpec("rr_in", "<b>Candidate Pair</b><br><i>Model 1 vs Model 2</i>", _s_shape("shape=mxgraph.flowchart.multi-document;docStack=1;stackCount=4", "#ffffff", INK, 13), 104, 146, 300, 102),
        VertexSpec("rr_mask", "<b>Blind Randomizer</b><br><i>Strip names · flip order</i>", _s_shape("shape=hexagon;size=16", BLUE_BG, BLUE, 13), 94, 302, 320, 96),
        _v5_card("rr_seed", 94, 444, 320, 80, "Sealed Assignment Map", "order in {0,1} stored offline", accent=AMBER, accent_pos="left", icon="db", fsize=12),
        _v5_card("rr_sa", 522, 136, 336, 94, "Masked Slot A", "Blind response · no provider tag", accent=INDIGO, accent_pos="top", icon="browser", badge="A", fsize=13),
        _v5_card("rr_sb", 522, 260, 336, 94, "Masked Slot B", "Swapped position on order=1", accent=INDIGO, accent_pos="top", icon="browser", badge="B", fsize=13),
        VertexSpec("rr_vote", "<b>Reviewer<br>Preference?</b><br><i>A | B | Tie</i>", _s_shape("rhombus", AMBER_BG, AMBER, 13), 584, 396, 212, 124),
        VertexSpec("rr_sync", "<b>syncBlindReceipt()</b><br><i>Unmask (order==='0')</i><br>map Slot -> True System", _s_shape("shape=process;size=12", GREEN_BG, GREEN, 13), 948, 146, 336, 108),
        VertexSpec("rr_ledger", "<b>Ballot Ledger</b><br><i>JSON + Timestamp</i>", _s_shape("shape=cylinder3;size=13", AMBER_BG, AMBER, 13), 1026, 294, 180, 110),
        _v5_card("rr_rec", 948, 434, 336, 96, "Canonical Receipt", "Tamper-evident ballot archive", accent=GREEN, accent_pos="top", icon="shield", badge="06", spec_chip="sha256_locked", fsize=13),
        _legend("ftr_legend", "<b>Boundary:</b> Blinded win measures relative pairwise preference under frozen task instructions, not universal clinical/production dominance.", 572, width=1360),
    )
    edges = (
        EdgeSpec("er1", "rr_in", "rr_mask", "Unbiased Pair", _s_edge(BLUE, 2.0, 0.5, 1.0, 0.5, 0.0)),
        EdgeSpec("er2", "rr_mask", "rr_seed", "Record Seed", _s_edge(AMBER, 1.8, 0.5, 1.0, 0.5, 0.0, dashed=True)),
        EdgeSpec("er3", "rr_mask", "rr_sa", "Show Left", _s_edge(INDIGO, 2.0, 1.0, 0.3, 0.0, 0.5), points=[(460, 331), (460, 183)]),
        EdgeSpec("er4", "rr_mask", "rr_sb", "Show Right", _s_edge(INDIGO, 2.0, 1.0, 0.7, 0.0, 0.5), points=[(474, 369), (474, 307)]),
        EdgeSpec("er5", "rr_sb", "rr_vote", "", _s_edge(AMBER, 2.0, 0.5, 1.0, 0.5, 0.0)),
        EdgeSpec("er6", "rr_vote", "rr_sync", "Cast Ballot", _s_edge(GREEN, 2.0, 1.0, 0.5, 0.0, 0.5), points=[(898, 458), (898, 200)]),
        EdgeSpec("er7", "rr_sync", "rr_ledger", "Append", _s_edge(GREEN, 2.0, 0.5, 1.0, 0.5, 0.0)),
        EdgeSpec("er8", "rr_ledger", "rr_rec", "Seal Hash", _s_edge(GREEN, 2.0, 0.5, 1.0, 0.5, 0.0)),
    )
    return DiagramDoc("reviewreceipt-blind-ballot-flow", "reviewreceipt-blind-ballot-flow", "ReviewReceipt Blind Ballot Flow", 1360, 608, vertices, edges)


# ---------------------------------------------------------------------------
# 11. Fine-Tuning LLaVA-GI (Kvasir-VQA) — LoRA + Non-Clinical Guardrail
# ---------------------------------------------------------------------------
def build_llava_gi_lora_pipeline() -> DiagramDoc:
    h1, h2 = _hdr(
        "LLaVA-GI (Kvasir-VQA) — PyTorch LoRA Adaptation & Non-Clinical Scope Boundary",
        "Collaborative Wenzhou-Kean research prototype: frozen LLaVA-13B + PEFT LoRA projection adapters vs. paired zero-shot baseline.",
        width=1360,
    )
    vertices = (
        h1,
        h2,
        VertexSpec("zone_train", "PEFT LoRA Multimodal Fine-Tuning", _s_pool(BLUE, BLUE_BG, 13, "LORA TRAINING", "#ffffff"), 44, 82, 1272, 234),
        VertexSpec("zone_eval", "Baseline & Scope", _s_pool(GREEN, GREEN_BG, 13, "NON-CLINICAL BOUNDS", "#ffffff"), 44, 342, 1272, 224),
        VertexSpec("lg_data", "<b>Kvasir-VQA Split</b><br><i>GI Images + Q/A</i>", _s_shape("shape=mxgraph.flowchart.multi-document;docStack=1;stackCount=4", "#ffffff", INK, 13), 68, 138, 210, 114),
        _v5_card("lg_base", 342, 138, 286, 114, "Frozen LLaVA-13B", "CLIP Vision + Vicuna backbone", accent=BLUE, accent_pos="top", icon="llm", badge="01", spec_chip="weights=frozen", fsize=13),
        VertexSpec("lg_lora", "<b>PEFT LoRA</b><br><i>Low-Rank Proj Adapters</i>", _s_shape("shape=hexagon;size=16", INDIGO_BG, INDIGO, 13), 700, 140, 260, 110),
        VertexSpec("lg_ckpt", "<b>Adapted<br>Checkpoint</b><br><i>Delta Weights</i>", _s_shape("shape=cylinder3;size=13", AMBER_BG, AMBER, 13), 1044, 134, 210, 122),
        VertexSpec("lg_pair", "<b>Paired Zero-Shot Run</b><br><i>Held-Out CIDEr + Factuality</i>", _s_shape("shape=process;size=12", BLUE_BG, BLUE, 13), 86, 408, 306, 110),
        VertexSpec("lg_gate", "<b>Research vs<br>Clinical?</b>", _s_shape("rhombus", AMBER_BG, AMBER, 13), 494, 396, 198, 132),
        _v5_card("lg_res", 784, 368, 496, 82, "Approved Research Benchmark Only", "Validates Kvasir-VQA CIDEr delta & concise phrasing", accent=GREEN, accent_pos="left", icon="eval", badge="05", spec_chip="research_benchmark", fsize=13),
        _v5_card("lg_hold", 784, 468, 496, 82, "Blocked for Clinical Deployment", "No prospective trials, calibration shift checks, or MD sign-off", accent=RED, accent_pos="left", alert=True, dashed=True, icon="shield", spec_chip="non_clinical_scope", fsize=13),
        _legend("ftr_legend", "<b>Attribution & Guardrail:</b> Collaborative Wenzhou-Kean University study (2024-2025). Strictly non-clinical educational VQA research prototype.", 584, width=1360),
    )
    edges = (
        EdgeSpec("el1", "lg_data", "lg_base", "Batches", _s_edge(BLUE, 2.0)),
        EdgeSpec("el2", "lg_base", "lg_lora", "Grad Only", _s_edge(INDIGO, 2.0)),
        EdgeSpec("el3", "lg_lora", "lg_ckpt", "Save Delta", _s_edge(AMBER, 2.0)),
        EdgeSpec("el4", "lg_ckpt", "lg_pair", "Eval Split", _s_edge(GREEN, 2.0, 0.5, 1.0, 0.72, 0.0), points=[(1149, 328), (306, 328)]),
        EdgeSpec("el5", "lg_pair", "lg_gate", "Delta Check", _s_edge(BLUE, 2.0)),
        EdgeSpec("el6", "lg_gate", "lg_res", "Benchmark", _s_edge(GREEN, 2.0, 1.0, 0.35, 0.0, 0.5)),
        EdgeSpec("el7", "lg_gate", "lg_hold", "Clinical Ask", _s_edge(RED, 2.0, 1.0, 0.65, 0.0, 0.5, dashed=True)),
    )
    return DiagramDoc("llava-gi-lora-pipeline", "llava-gi-lora-pipeline", "LLaVA-GI LoRA Pipeline", 1360, 620, vertices, edges)


# ---------------------------------------------------------------------------
# 12. Universal Email MCP — Multi-Provider Router & Send Confirmation Fence
# ---------------------------------------------------------------------------
def build_universal_email_mcp_router() -> DiagramDoc:
    h1, h2 = _hdr(
        "Universal Email MCP — Provider-Agnostic Router & Send Confirmation Fence",
        "Standardizes AI agent inbox queries, thread inspection, and two-stage confirmation across Gmail REST and IMAP/SMTP backends.",
        width=1360,
    )
    vertices = (
        h1,
        h2,
        VertexSpec("zone_mcp", "Normalized MCP Surface & Router", _s_pool(BLUE, BLUE_BG, 13, "MCP SERVER", "#ffffff"), 44, 82, 760, 250),
        VertexSpec("zone_prov", "Provider Adapters & Secret Profiles", _s_pool(INDIGO, INDIGO_BG, 13, "BACKENDS", "#ffffff"), 834, 82, 482, 250),
        VertexSpec("zone_fence", "Send Confirmation", _s_pool(GREEN, GREEN_BG, 13, "SEND GUARDRAIL", "#ffffff"), 44, 358, 1272, 210),
        VertexSpec("ue_host", "<b>AI Agent Host</b><br><i>Claude · Codex</i>", _s_shape("ellipse", "#ffffff", INK, 13), 64, 166, 156, 86),
        VertexSpec("ue_mcp", "<b>MCP Tool Schema</b><br><i>list · read · draft</i>", _s_shape("shape=process;size=12", BLUE_BG, BLUE, 13), 300, 160, 194, 98),
        VertexSpec("ue_rtr", "<b>Capability Router</b><br><i>Profile Resolve</i>", _s_shape("shape=hexagon;size=16", INDIGO_BG, INDIGO, 13), 576, 160, 206, 98),
        _v5_card("ue_gmail", 864, 128, 214, 84, "Gmail REST", "OAuth scope isolation", accent=BLUE, accent_pos="left", icon="mail", fsize=12),
        _v5_card("ue_imap", 864, 228, 214, 84, "IMAP / SMTP", "Standard app password", accent=INDIGO, accent_pos="left", icon="mail", fsize=12),
        VertexSpec("ue_acct", "<b>Account<br>Store</b><br><i>Isolated Keys</i>", _s_shape("shape=cylinder3;size=13", AMBER_BG, AMBER, 13), 1126, 146, 162, 132),
        VertexSpec("ue_draft", "<b>Draft Created</b><br><i>To · Subject · Body</i>", _s_shape("shape=document;size=0.16", AMBER_BG, AMBER, 13), 90, 420, 240, 102),
        VertexSpec("ue_conf", "<b>Explicit User<br>Confirm?</b>", _s_shape("rhombus", AMBER_BG, AMBER, 13), 450, 408, 198, 126),
        _v5_card("ue_send", 760, 396, 248, 72, "Dispatch & Audit Log", "SMTP / Gmail send executed", accent=GREEN, accent_pos="left", icon="shield", fsize=12),
        _v5_card("ue_keep", 1044, 468, 246, 78, "Keep Draft / Abort", "Prompt injection cannot auto-send", accent=RED, accent_pos="left", alert=True, dashed=True, icon="filter", fsize=12),
        _legend("ftr_legend", "<b>Attribution:</b> Open-source Spartina Technology MCP (authored by Yingda Yu; Zhentong Ye ecosystem integration & workflow wiring).", 584, width=1360),
    )
    edges = (
        EdgeSpec("eu1", "ue_host", "ue_mcp", "Call", _s_edge(BLUE, 2.0) + "plainEdgeLabel=1;labelBackgroundColor=none;"),
        EdgeSpec("eu2", "ue_mcp", "ue_rtr", "Route", _s_edge(INDIGO, 2.0) + "plainEdgeLabel=1;labelBackgroundColor=none;"),
        EdgeSpec("eu3", "ue_rtr", "ue_gmail", "Profile=G", _s_edge(BLUE, 2.0, 1.0, 0.35, 0.0, 0.5)),
        EdgeSpec("eu4", "ue_rtr", "ue_imap", "Profile=I", _s_edge(INDIGO, 2.0, 1.0, 0.65, 0.0, 0.5)),
        EdgeSpec("eu5", "ue_gmail", "ue_acct", "", _s_edge(AMBER, 1.8)),
        EdgeSpec("eu6", "ue_imap", "ue_acct", "", _s_edge(AMBER, 1.8)),
        EdgeSpec("eu7", "ue_rtr", "ue_draft", "Write Draft", _s_edge(GREEN, 2.0, 0.5, 1.0, 0.70, 0.0), points=[(680, 344), (258, 344)]),
        EdgeSpec("eu8", "ue_draft", "ue_conf", "Preview", _s_edge(AMBER, 2.0)),
        EdgeSpec("eu9", "ue_conf", "ue_send", "User Yes", _s_edge(GREEN, 2.0, 1.0, 0.35, 0.0, 0.5)),
        EdgeSpec("eu10", "ue_conf", "ue_keep", "No / Unverified", _s_edge(RED, 2.0, 1.0, 0.65, 0.0, 0.5, dashed=True)),
    )
    return DiagramDoc("universal-email-mcp-router", "universal-email-mcp-router", "Universal Email MCP Router", 1360, 620, vertices, edges)


# ---------------------------------------------------------------------------
# 13. NewsPulse CS 310 Pipeline — Staged AWS Lambda + Walk-Forward Fence
# ---------------------------------------------------------------------------
def build_newspulse_serverless_pipeline() -> DiagramDoc:
    h1, h2 = _hdr(
        "NewsPulse CS 310 — 3-Stage Python AWS Lambda Pipeline & Walk-Forward Boundary",
        "Upstream CLI validates schemas across Sentiment -> Correlation -> Signal Lambdas while blocking same-day news leakage and labeling demo modes.",
        width=1360,
    )
    vertices = (
        h1,
        h2,
        VertexSpec("zone_pipe", "Staged 3-Operation Python AWS Lambda Chain", _s_pool(BLUE, BLUE_BG, 13, "SERVERLESS PIPE", "#ffffff"), 44, 82, 1272, 240),
        VertexSpec("zone_bounds", "Walk-Forward Guard", _s_pool(GREEN, GREEN_BG, 13, "NO LOOKAHEAD", "#ffffff"), 44, 348, 1272, 218),
        VertexSpec("np_cli", "<b>CLI Orchestrator</b><br><i>3-Op Runner</i>", _s_shape("ellipse", "#ffffff", INK, 13), 60, 152, 160, 88),
        _v5_card("np_op1", 292, 138, 214, 114, "Op 1 · Sentiment", "Score financial headlines", accent=BLUE, accent_pos="top", icon="cpu", badge="01", fsize=13),
        VertexSpec("np_chk", "<b>Payload<br>Valid?</b>", _s_shape("rhombus", AMBER_BG, AMBER, 13), 570, 140, 142, 110),
        _v5_card("np_op2", 788, 138, 206, 114, "Op 2 · Correlation", "Sector & lag features", accent=INDIGO, accent_pos="top", icon="chart", badge="02", fsize=13),
        _v5_card("np_op3", 1076, 138, 218, 114, "Op 3 · Signal", "Walk-forward prediction", accent=GREEN, accent_pos="top", icon="shield", badge="03", fsize=13),
        VertexSpec("np_cut", "<b>Chronological Fence</b><br><i>Strict t_news < t_close</i><br>Zero same-day lookahead", _s_shape("shape=process;size=12", GREEN_BG, GREEN, 13), 80, 412, 316, 112),
        _v5_card("np_live", 482, 412, 336, 112, "Live AWS Gateway Mode", "Backed by live Lambda + Dynamo store", accent=BLUE, accent_pos="top", icon="browser", badge="LIVE", spec_chip="aws_live=true", fsize=13),
        _v5_card("np_syn", 928, 412, 358, 112, "Synthetic Fallback Mode", "Clearly labeled fixture offline preview", accent=AMBER, accent_pos="top", dashed=True, icon="filter", badge="DEMO", spec_chip="synthetic_fallback", fsize=13),
        _legend("ftr_legend", "<b>Scope:</b> Northwestern CS 310 team project (1235357/newspulse-cs310-demo); Python AWS Lambda orchestration & walk-forward backtest.", 584, width=1360),
    )
    edges = (
        EdgeSpec("en1", "np_cli", "np_op1", "Invoke", _s_edge(BLUE, 2.0) + "plainEdgeLabel=1;labelBackgroundColor=none;"),
        EdgeSpec("en2", "np_op1", "np_chk", "JSON", _s_edge(AMBER, 2.0) + "plainEdgeLabel=1;labelBackgroundColor=none;"),
        EdgeSpec("en3", "np_chk", "np_op2", "Valid", _s_edge(GREEN, 2.0) + "plainEdgeLabel=1;labelBackgroundColor=none;"),
        EdgeSpec("en4", "np_op2", "np_op3", "Lag", _s_edge(INDIGO, 2.0) + "plainEdgeLabel=1;labelBackgroundColor=none;"),
        EdgeSpec("en5", "np_op3", "np_cut", "Backtest", _s_edge(GREEN, 2.0, 0.5, 1.0, 0.75, 0.0), points=[(1185, 334), (317, 334)]),
        EdgeSpec("en6", "np_cut", "np_live", "API Ready", _s_edge(BLUE, 2.0) + "plainEdgeLabel=1;labelBackgroundColor=none;"),
        EdgeSpec("en7", "np_live", "np_syn", "Fallback", _s_edge(AMBER, 1.9, dashed=True) + "plainEdgeLabel=1;labelBackgroundColor=none;"),
    )
    return DiagramDoc("newspulse-serverless-pipeline", "newspulse-serverless-pipeline", "NewsPulse Serverless Pipeline", 1360, 620, vertices, edges)


# ---------------------------------------------------------------------------
# 14. Academic Paper Writing Skill v4.7.5 — Zero-Dep Python Diagnostics
# ---------------------------------------------------------------------------
def build_academic_writing_skill_diagnostics() -> DiagramDoc:
    h1, h2 = _hdr(
        "Academic Paper Writing Skill (v4.7.5) — Zero-Dependency Python Diagnostics",
        "Runs deterministic stdlib audits over LaTeX & Markdown before AI revision so every edited sentence stays bound to verified evidence.",
        width=1360,
    )
    vertices = (
        h1,
        h2,
        VertexSpec("zone_diag", "Zero-Dependency Deterministic Audits (Python Stdlib Only)", _s_pool(BLUE, BLUE_BG, 13, "OFFLINE DIAGNOSTICS", "#ffffff"), 44, 82, 1272, 238),
        VertexSpec("zone_rev", "Evidence Revision", _s_pool(GREEN, GREEN_BG, 13, "EVIDENCE LOCK", "#ffffff"), 44, 346, 1272, 220),
        VertexSpec("aw_in", "<b>LaTeX / MD<br>Manuscript</b>", _s_shape("shape=mxgraph.flowchart.multi-document;docStack=1;stackCount=4", "#ffffff", INK, 13), 64, 136, 174, 114),
        VertexSpec("aw_run", "<b>Stdlib Runner</b><br><i>Zero PyPI Deps</i>", _s_shape("shape=hexagon;size=16", BLUE_BG, BLUE, 13), 302, 140, 184, 106),
        _v5_card("aw_d1", 554, 138, 206, 112, "Title & Abstract", "Filler + 5-move score", accent=BLUE, accent_pos="top", icon="eval", badge="01", fsize=12),
        _v5_card("aw_d2", 818, 138, 206, 112, "Claim & Tone", "Hype + vague verbs", accent=INDIGO, accent_pos="top", icon="filter", badge="02", fsize=12),
        _v5_card("aw_d3", 1084, 138, 210, 112, "Citation & Figure", "Numbers + table refs", accent=GREEN, accent_pos="top", icon="shield", badge="03", fsize=12),
        VertexSpec("aw_gate", "<b>Source Evidence<br>Present?</b>", _s_shape("rhombus", AMBER_BG, AMBER, 13), 86, 396, 198, 126),
        _v5_card("aw_patch", 358, 404, 280, 110, "Evidence-Bound Revision", "Polishes prose; preserves numbers", accent=GREEN, accent_pos="top", icon="shield", badge="04", spec_chip="claims_grounded", fsize=13),
        _v5_card("aw_flag", 726, 404, 244, 110, "Flag Unsupported Claim", "No invented stats allowed", accent=RED, accent_pos="top", alert=True, dashed=True, icon="filter", spec_chip="no_hallucination", fsize=12),
        VertexSpec("aw_pkg", "<b>SKILL.md v4.7.5</b><br><i>13-Lecture Curriculum</i>", _s_shape("shape=document;size=0.16", GREEN_BG, GREEN, 13), 1064, 404, 224, 110),
        _legend("ftr_legend", "<b>Artifact:</b> 1235357/research-english-academic-paper-writing-guide v4.7.5 packaged skill + 13 lectures + zero-dep Python diagnostics.", 584, width=1360),
    )
    edges = (
        EdgeSpec("ea1", "aw_in", "aw_run", "Parse", _s_edge(INK, 2.0) + "plainEdgeLabel=1;labelBackgroundColor=none;"),
        EdgeSpec("ea2", "aw_run", "aw_d1", "Run", _s_edge(BLUE, 2.0) + "plainEdgeLabel=1;labelBackgroundColor=none;"),
        EdgeSpec("ea3", "aw_d1", "aw_d2", "Next", _s_edge(INDIGO, 2.0) + "plainEdgeLabel=1;labelBackgroundColor=none;"),
        EdgeSpec("ea4", "aw_d2", "aw_d3", "Verify", _s_edge(GREEN, 2.0) + "plainEdgeLabel=1;labelBackgroundColor=none;"),
        EdgeSpec("ea5", "aw_d3", "aw_gate", "Findings", _s_edge(AMBER, 2.0, 0.5, 1.0, 0.65, 0.0), points=[(1189, 332), (215, 332)]),
        EdgeSpec("ea6", "aw_gate", "aw_patch", "Pass", _s_edge(GREEN, 2.0) + "plainEdgeLabel=1;labelBackgroundColor=none;"),
        EdgeSpec("ea7", "aw_patch", "aw_flag", "Gap", _s_edge(RED, 1.9, dashed=True) + "plainEdgeLabel=1;labelBackgroundColor=none;"),
        EdgeSpec("ea8", "aw_flag", "aw_pkg", "Bundle", _s_edge(GREEN, 2.0) + "plainEdgeLabel=1;labelBackgroundColor=none;"),
    )
    return DiagramDoc("academic-writing-skill-diagnostics", "academic-writing-skill-diagnostics", "Academic Writing Skill v4.7.5", 1360, 620, vertices, edges)


BUILDERS = (
    build_weflow_harness,
    build_osef_evidence,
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
)


def main() -> None:
    data_uri, ofl_text = renderer.load_pinned_typography()
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    all_errors: list[str] = []
    for builder in BUILDERS:
        doc = builder()
        drawio_path = FIGURES_DIR / f"{doc.stem}.drawio"
        svg_path = FIGURES_DIR / f"{doc.stem}.svg"
        drawio_xml = build_drawio_xml(doc)
        with drawio_path.open("w", encoding="utf-8", newline="\n") as fh:
            fh.write(drawio_xml)
        warnings: list[str] = []
        svg_text = renderer.render_drawio_to_svg(
            drawio_path,
            data_uri=data_uri,
            ofl_text=ofl_text,
            embed_font=True,
            overflow_warnings=warnings,
        )
        all_errors.extend(renderer.validate_svg_and_drawio(drawio_path, svg_text, warnings))
        with svg_path.open("w", encoding="utf-8", newline="\n") as fh:
            fh.write(svg_text)
        print(f"Generated {drawio_path.name} ({drawio_path.stat().st_size} B) -> {svg_path.stat().st_size} B")

    if all_errors:
        for err in all_errors:
            print(f"CHECK FAIL: {err}", file=sys.stderr)
        sys.exit(1)
    print(f"CHECK PASS: {len(BUILDERS)} Clear-Paper v5 project diagrams verified clean.")


if __name__ == "__main__":
    main()
