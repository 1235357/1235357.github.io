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

PAPER_BG = "#f5f1e8"
PANEL_IVORY = "#faf7f0"
SOFT_SAND = "#eee8dc"
INK = "#1a2e1f"
MUTED = "#47594b"

GREEN = "#1f5b42"
GREEN_BG = "#eaf4ee"
BLUE = "#1d4ed8"
BLUE_BG = "#eff6ff"
INDIGO = "#4f46e5"
INDIGO_BG = "#eef2ff"
AMBER = "#92400e"
AMBER_BG = "#fef3c7"
RED = "#b42318"
RED_BG = "#fef2f2"
BORDER_WARM = "#8b968a"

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
        f'pageWidth="{doc.width}" pageHeight="{doc.height}" background="{PAPER_BG}">',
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


def _s_pool(stroke: str = GREEN, fill: str = PANEL_IVORY, fsize: int = 12) -> str:
    return (
        f"rounded=1;arcSize=8;container=1;dashed=1;dashPattern=8 4;fillColor={fill};"
        f"strokeColor={stroke};strokeWidth=1.8;verticalAlign=top;align=left;spacingLeft=16;"
        f"spacingTop=8;fontSize={fsize};fontStyle=1;fontColor={INK};"
    )


def _s_box(fill: str = PANEL_IVORY, stroke: str = GREEN, fsize: int = 12, dashed: bool = False) -> str:
    dash = "dashed=1;dashPattern=8 4;" if dashed else ""
    return (
        f"rounded=1;arcSize=10;fillColor={fill};strokeColor={stroke};strokeWidth=1.8;{dash}"
        f"fontSize={fsize};fontColor={INK};align=center;verticalAlign=middle;"
    )


def _s_shape(extra: str, fill: str, stroke: str, fsize: int = 12, dashed: bool = False) -> str:
    dash = "dashed=1;dashPattern=8 4;" if dashed else ""
    return (
        f"{extra};fillColor={fill};strokeColor={stroke};strokeWidth=1.8;{dash}"
        f"fontSize={fsize};fontColor={INK};align=center;verticalAlign=middle;"
    )


def _s_edge(
    stroke: str = GREEN,
    width: float = 2.2,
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
    glyph = chr(0x245F + n)  # ①..⑥
    return f'<font color="{color}"><b>{glyph}</b></font>'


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
# 5. Agent Continue v5.6.0 — 3-Swimlane Plane + mcp-security.mjs Decision Tree
# ---------------------------------------------------------------------------
def build_agent_continue_system() -> DiagramDoc:
    h1, h2 = _hdr(
        "Agent Continue v5.6.0 — End-to-End Architecture & Unified Security Gate",
        "Matches blog ①→④ flow & 1–6 subsystems: MV3 scheduler, loopback port negotiator, 26-tool MCP + DPAPI, SSH -J, and fail-closed gate.",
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
            "<b>[1] MV3 Multi-Tab Scheduler</b><br><i>background.js · editorCommit()</i><br>highRiskActionOptionPattern deny",
            _s_shape("shape=process;size=12", BLUE_BG, BLUE, 11),
            396,
            92,
            420,
            102,
        ),
        VertexSpec(
            "ac_2",
            "<b>[2] Loopback Bridge & Port Negotiator</b><br><i>bridge-origin.mjs probes 127.0.0.1:39140..39150</i><br>AtLogOn watchdog + live bridge-port.json",
            _s_shape("shape=process;size=12", BLUE_BG, BLUE, 11),
            84,
            252,
            462,
            98,
        ),
        VertexSpec(
            "ac_5",
            "<b>[5] 26-Tool Windows MCP Host</b><br><i>19 Core Shell · File · PTY · SSH Tools</i><br>+ 7 Opt-In Win32 UIA Tools",
            _s_shape("chunkStack=1", INDIGO_BG, INDIGO, 11),
            84,
            392,
            364,
            108,
        ),
        VertexSpec(
            "ac_dpapi",
            "<b>DPAPI & Audit</b><br><i>ProtectedData</i><br>audit.jsonl",
            _s_shape("shape=cylinder3;size=14", AMBER_BG, AMBER, 11),
            482,
            384,
            190,
            122,
        ),
        VertexSpec(
            "ac_3",
            "<b>[3] Dual Ingress & Relay Plane</b><br><i>OpenAI Tunnel v0.0.22 stdio</i><br>Cloudflare DO OAuth 2.1",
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
            "<b>Legend:</b> Solid arrows = ①→③ runtime & audit flow · Red dashed = ④ Kill Switch & mcp-security.mjs fail-closed rejections.",
            718,
        ),
    )
    edges = (
        EdgeSpec("ae_tab", "ac_tabs", "ac_1", "DOM guard", _s_edge(GREEN, 2.0, 1.0, 0.5, 0.0, 0.5)),
        EdgeSpec("e1", "ac_1", "ac_2", "① /ext/* 39140..39150", _s_edge(INK, 2.6, 0.25, 1.0, 0.9026, 0.0)),
        EdgeSpec("e2", "ac_2", "ac_5", "② mcp-stdio.env", _s_edge(INK, 2.6, 0.42, 1.0, 0.58, 0.0), ((278, 370), (295, 370)), (0, 0)),
        EdgeSpec("e_dpapi", "ac_5", "ac_dpapi", "", _s_edge(AMBER, 1.8, 1.0, 0.5, 0.0, 0.5)),
        EdgeSpec("e3", "ac_5", "ac_6", "③ Tunnel / SSH -J", _s_edge(INK, 2.6, 0.5, 1.0, 0.0, 0.5), ((266, 526), (470, 526), (470, 621)), (0, 0)),
        EdgeSpec("e_rel", "ac_3", "ac_6", "OAuth 2.1", _s_edge(BLUE, 2.0, 1.0, 0.5, 0.0, 0.5)),
        EdgeSpec("e4", "ac_2", "p_d1", "④ Kill Switch", _s_edge(RED, 2.4, 1.0, 0.5, 0.0, 0.5, dashed=True), ((770, 301), (770, 242))),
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
        "Agent Continue v5.6.0 Architecture",
        1440,
        760,
        vertices,
        edges,
    )


# ---------------------------------------------------------------------------
# 6. Agent Continue Transport & Failover Recovery — Convergence + 120s Loop
# ---------------------------------------------------------------------------
def build_agent_continue_transport() -> DiagramDoc:
    h1, h2 = _hdr(
        "Agent Continue v5.6.0 — Dual Transport, DPAPI Secrets & 120s Failover Recovery",
        "Official OpenAI Tunnel stdio + Cloudflare DO WebSocket hibernation share mcp-security.mjs parity and zero-UAC reboot self-heal.",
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
            "<b>[2] Cloudflare DO Hibernation</b><br><i>worker-relay-client.mjs (PKCE)</i><br>256 KiB frames / 8 MiB max",
            _s_shape("shape=cloud", BLUE_BG, BLUE, 11),
            512,
            226,
            304,
            104,
        ),
        VertexSpec(
            "r_parity",
            "<b>Shared mcp-security.mjs Gate</b><br><i>identical HTTP + stdio policy</i>",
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
            "<b>Legend:</b> Solid edges = ①→③ tunnel, DPAPI & watchdog heal · Red dashed = ④ primary outage failover & fail-closed pause guard.",
            718,
        ),
    )
    edges = (
        EdgeSpec("re_c1", "r_clients", "r1_stdio", "① Tunnel stdio · OAuth 2.1", _s_edge(INK, 2.4, 0.22, 1.0, 0.5, 0.0)),
        EdgeSpec("re_conv", "r2_relay", "r_parity", "relay frames", _s_edge(BLUE, 2.0, 0.0, 0.5, 1.0, 0.5), ((444, 278), (444, 417)), (0, 36)),
        EdgeSpec("re_fail", "r1_stdio", "r5_backup", "④ Outage → Failover", _s_edge(RED, 2.2, 0.88, 1.0, 0.5, 0.0, dashed=True), ((367, 350), (655, 350)), (0, 0)),
        EdgeSpec("re_dp", "r3_dpapi", "r_parity", "② DPAPI + policy", _s_edge(INK, 2.4, 0.5, 0.0, 0.5, 1.0)),
        EdgeSpec("re_port", "r5_backup", "r4_watchdog", "③ 39140..39150", _s_edge(INK, 2.4, 0.45, 1.0, 0.505, 0.0)),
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


BUILDERS = (
    build_weflow_harness,
    build_osef_evidence,
    build_heterogeneous_control_plane,
    build_debate_engine,
    build_agent_continue_system,
    build_agent_continue_transport,
    build_forge_docs,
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
    print(f"CHECK PASS: {len(BUILDERS)} bespoke Kunling v2 project diagrams verified clean.")


if __name__ == "__main__":
    main()
