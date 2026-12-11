"""Generate all 30 Anyscale / Jay-Alammar / Swiss semantic RAG Draw.io v6 diagrams.

Upgraded for Phase 9 on top of render_drawio_svg.py v6:
  - Builds 24 upgraded core RAG diagrams + 6 new deep-dive diagrams (30 total)
  - Never touches legacy 04-evidence-to-calculation.{drawio,svg} or scripts/render_drawio_svg.py
  - Uses Anyscale's signature sloped manualInput (#c9daf8), dimensionality trapezoids,
    3D shaded cylinder3 Vector DBs, dual-tone chunkStack/docStack (white + #fad7ac),
    orange numbered stepBadge circles, curlyBracket top-k braces, swimlanes, note cards,
    solid/hollow flexArrow drop arrows to CPU (#d5e8d4) & GPU (#dae8fc) worker pools,
    and green (#166534) / maroon (#881337) monospace data annotations.
  - Compiles ONLY its own 30 stems (never --all).
"""
from __future__ import annotations

from dataclasses import dataclass, field
from html import escape
from pathlib import Path
import sys
import xml.etree.ElementTree as ET

REPO_ROOT = Path(__file__).resolve().parents[1]
FIGURES_DIR = REPO_ROOT / "figures"

# Soft Anyscale + Porcelain Swiss semantic palettes (fill, stroke, ink)
PAL_COMPUTE = ("#dae8fc", "#002fa7", "#0F172A")
PAL_PERIWINKLE = ("#c9daf8", "#334155", "#0F172A")
PAL_AMBER_STACK = ("#fad7ac", "#334155", "#0F172A")
PAL_DATA = ("#d5e8d4", "#047857", "#0F172A")
PAL_STORAGE = ("#fff2cc", "#b45309", "#0F172A")
PAL_LLM = ("#e1d5e7", "#6d28d9", "#0F172A")
PAL_GUARD = ("#fff1f2", "#dc2626", "#7F1D1D")
PAL_NOTE = ("#fefce8", "#ca8a04", "#0F172A")
PAL_DOC = ("#ffffff", "#1E293B", "#0F172A")
PAL_NEUTRAL = ("#f8fafc", "#64748B", "#0F172A")
INK_EDGE = "#334155"


@dataclass
class DiagramBuilder:
    stem: str
    diagram_id: str
    title: str
    width: int
    height: int
    cells: list[str] = field(default_factory=list)
    _uid: int = 10

    def _next_id(self, prefix: str) -> str:
        self._uid += 1
        return f"{prefix}_{self._uid}"

    def add_title(self, text: str) -> None:
        self.cells.append(
            f'        <mxCell id="hdr_title" value="{escape(text)}" '
            f'style="text;html=1;align=left;verticalAlign=middle;fontSize=15;fontStyle=1;fontColor=#0F172A;" '
            f'vertex="1" parent="1">\n'
            f'          <mxGeometry x="20" y="10" width="{self.width - 40}" height="24" as="geometry" />\n'
            f'        </mxCell>'
        )

    def add_header(self, x: float, y: float, w: float, text: str, *, color: str = "#0F172A", size: int = 14) -> str:
        cid = self._next_id("lbl")
        self.cells.append(
            f'        <mxCell id="{cid}" value="{escape(text)}" '
            f'style="text;html=1;align=center;verticalAlign=middle;fontSize={size};fontStyle=1;fontColor={color};" '
            f'vertex="1" parent="1">\n'
            f'          <mxGeometry x="{x}" y="{y}" width="{w}" height="24" as="geometry" />\n'
            f'        </mxCell>'
        )
        return cid

    def add_text(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        text: str,
        *,
        align: str = "center",
        size: int = 14,
        bold: bool = True,
        color: str = "#0F172A",
        html_raw: bool = False,
        transparent: bool = False,
        cid: str | None = None,
    ) -> str:
        node_id = cid or self._next_id("txt")
        b_flag = ";fontStyle=1" if bold else ""
        bg_flag = ";fillColor=none;strokeColor=none" if transparent else ""
        val = escape(text, quote=True)
        self.cells.append(
            f'        <mxCell id="{node_id}" value="{val}" '
            f'style="text;html=1;align={align};verticalAlign=middle;fontSize={size}{b_flag};fontColor={color}{bg_flag};" '
            f'vertex="1" parent="1">\n'
            f'          <mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry" />\n'
            f'        </mxCell>'
        )
        return node_id

    def add_mono(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        html_text: str,
        *,
        align: str = "center",
        size: int = 12.5,
        color: str = "#166534",
        transparent: bool = True,
    ) -> str:
        return self.add_text(
            x,
            y,
            w,
            h,
            f"<code>{html_text}</code>",
            align=align,
            size=int(round(size)),
            bold=False,
            color=color,
            html_raw=True,
            transparent=transparent,
        )

    def add_badge(
        self,
        x: float,
        y: float,
        number: str | int,
        *,
        size: float = 26.0,
        fill: str = "#f59e0b",
        stroke: str = "#1e293b",
        cid: str | None = None,
    ) -> str:
        node_id = cid or self._next_id("step")
        self.cells.append(
            f'        <mxCell id="{node_id}" value="{escape(str(number))}" '
            f'style="stepBadge=1;fillColor={fill};strokeColor={stroke};strokeWidth=1.5;fontColor=#0F172A;fontSize=13;fontStyle=1;align=center;verticalAlign=middle;" '
            f'vertex="1" parent="1">\n'
            f'          <mxGeometry x="{x}" y="{y}" width="{size}" height="{size}" as="geometry" />\n'
            f'        </mxCell>'
        )
        return node_id

    def add_bracket(
        self,
        x: float,
        y: float,
        w: float = 18.0,
        h: float = 84.0,
        *,
        direction: str = "left",
        stroke: str = "#475569",
        cid: str | None = None,
    ) -> str:
        node_id = cid or self._next_id("brk")
        self.cells.append(
            f'        <mxCell id="{node_id}" value="" '
            f'style="shape=curlyBracket;direction={direction};fillColor=none;strokeColor={stroke};strokeWidth=2.4;" '
            f'vertex="1" parent="1">\n'
            f'          <mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry" />\n'
            f'        </mxCell>'
        )
        return node_id

    def add_pool(
        self,
        cid: str,
        x: float,
        y: float,
        w: float,
        h: float,
        title: str,
        *,
        stroke: str = "#047857",
        fill: str = "none",
        align: str = "left",
        size: int = 13,
        dashed: bool = True,
        zone_pill: str | None = None,
        zone_pill_fill: str = "#f8fafc",
        zone_pill_color: str | None = None,
    ) -> str:
        dash = "dashed=1;dashPattern=8 5;" if dashed else ""
        pad_edge = ";spacingLeft=10" if align == "left" else (";spacingRight=10" if align == "right" else "")
        zpill = ""
        if zone_pill:
            zpc = zone_pill_color or stroke
            zpill = f"zonePill={escape(zone_pill, quote=True)};zonePillFill={zone_pill_fill};zonePillColor={zpc};"
        self.cells.append(
            f'        <mxCell id="{cid}" value="{escape(title)}" '
            f'style="rounded=1;arcSize=6;fillColor={fill};strokeColor={stroke};strokeWidth=1.7;{dash}'
            f'fontColor=#0F172A;fontSize={size};fontStyle=1;align={align};verticalAlign=top;spacingTop=6{pad_edge};{zpill}html=1;container=1;shadow=0;" '
            f'vertex="1" parent="1">\n'
            f'          <mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry" />\n'
            f'        </mxCell>'
        )
        return cid

    def add_swimlane(
        self,
        cid: str,
        x: float,
        y: float,
        w: float,
        h: float,
        title: str,
        *,
        hdr_fill: str = "#eff6ff",
        body_fill: str = "#ffffff",
        stroke: str = "#002fa7",
        start_size: int = 32,
        font_size: int = 14,
    ) -> str:
        self.cells.append(
            f'        <mxCell id="{cid}" value="{escape(f"<b>{escape(title)}</b>", quote=True)}" '
            f'style="shape=swimlane;rounded=1;startSize={start_size};fillColor={hdr_fill};swimlaneFillColor={body_fill};'
            f'strokeColor={stroke};strokeWidth=1.7;fontColor=#0F172A;fontSize={font_size};fontStyle=1;align=center;verticalAlign=middle;html=1;container=1;shadow=0;" '
            f'vertex="1" parent="1">\n'
            f'          <mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry" />\n'
            f'        </mxCell>'
        )
        return cid

    def add_node(
        self,
        cid: str,
        x: float,
        y: float,
        w: float,
        h: float,
        title: str,
        *,
        subtitle: str | None = None,
        kind: str = "rect",
        palette: tuple[str, str, str] = PAL_DOC,
        dashed: bool = False,
        stack_count: int | None = None,
        back_fill: str | None = None,
        front_count: int | None = None,
        direction: str = "east",
        font_size: float = 15.0,
        sub_size: float = 12.5,
        card_accent: str | None = None,
        accent_pos: str = "top",
        badge: str | None = None,
        icon: str | None = None,
        spec_chip: str | None = None,
        flat_rect: bool = False,
        extra_style: str = "",
    ) -> str:
        fill, stroke, ink = palette
        if subtitle:
            title_html = "<br>".join(f"<b>{escape(t)}</b>" for t in title.split("\n"))
            sub_html = "<br>".join(
                f'<span style="font-size:{sub_size:g}px;color:#475569">{escape(s)}</span>'
                for s in subtitle.split("\n")
            )
            val_html = f"{title_html}<br>{sub_html}"
        else:
            val_html = "<br>".join(f"<b>{escape(t)}</b>" for t in title.split("\n"))

        bf = f"backFill={back_fill};" if back_fill else ""
        fc = f"frontCount={front_count};" if front_count else ""
        shape_styles = {
            "rect": "rounded=1;arcSize=10;",
            "cloud": "ellipse;shape=cloud;",
            "hexagon": "shape=hexagon;size=16;",
            "cylinder": "shape=cylinder3;size=13;",
            "document": "shape=document;size=0.15;",
            "docStack": f"shape=mxgraph.flowchart.multi-document;docStack=1;stackCount={stack_count or 4};{bf}{fc}",
            "chunkStack": f"rounded=1;arcSize=10;chunkStack=1;stackCount={stack_count or 5};{bf}{fc}",
            "process": "shape=process;size=11;",
            "ellipse": "ellipse;",
            "rhombus": "rhombus;",
            "manualInput": f"shape=manualInput;size=11;direction={direction};",
            "trapezoid": f"shape=trapezoid;size=14;direction={direction};",
            "note": "shape=note;",
        }
        base_shape = shape_styles[kind]
        dash = "dashed=1;dashPattern=6 4;" if dashed else ""
        v5_chrome = ""
        node_fill, node_stroke, node_sw = fill, stroke, "1.8"
        if kind == "rect" and not flat_rect:
            eff_accent = card_accent or (stroke if stroke != "#1E293B" else "#002fa7")
            node_fill = "#ffffff" if palette != PAL_GUARD else "#fff1f2"
            node_stroke = "#cbd5e1" if palette != PAL_GUARD else "#fca5a5"
            node_sw = "1.3"
            v5_chrome += f"cardAccent={eff_accent};cardAccentPos={accent_pos};"
            if icon:
                v5_chrome += f"icon={icon};"
            if badge:
                v5_chrome += f"badge={escape(badge, quote=True)};"
            if spec_chip:
                v5_chrome += f"specChip={escape(spec_chip, quote=True)};"
        shadow_val = "1" if (kind == "rect" and not flat_rect) else "0"
        style = (
            f"{base_shape}whiteSpace=wrap;html=1;fillColor={node_fill};strokeColor={node_stroke};"
            f"strokeWidth={node_sw};{dash}fontColor={ink};fontSize={font_size:g};align=center;verticalAlign=middle;shadow={shadow_val};{v5_chrome}{extra_style}"
        )
        self.cells.append(
            f'        <mxCell id="{cid}" value="{escape(val_html, quote=True)}" style="{style}" vertex="1" parent="1">\n'
            f'          <mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry" />\n'
            f'        </mxCell>'
        )
        return cid

    def add_drop_arrow(
        self,
        x: float,
        y: float,
        w: float = 28,
        h: float = 34,
        *,
        direction: str = "down",
        fill: str = "#ffffff",
        stroke: str = "#334155",
    ) -> str:
        cid = self._next_id("darr")
        self.cells.append(
            f'        <mxCell id="{cid}" value="" '
            f'style="blockArrow={direction};fillColor={fill};strokeColor={stroke};strokeWidth=1.7;shadow=0;" '
            f'vertex="1" parent="1">\n'
            f'          <mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry" />\n'
            f'        </mxCell>'
        )
        return cid

    def add_edge(
        self,
        src: str | None,
        tgt: str | None,
        *,
        label: str = "",
        ex: float = 1.0,
        ey: float = 0.5,
        nx: float = 0.0,
        ny: float = 0.5,
        color: str = INK_EDGE,
        dashed: bool = False,
        stroke_w: float = 1.8,
        font_size: float = 12.5,
        bold: bool = False,
        points: list[tuple[float, float]] | None = None,
        src_pt: tuple[float, float] | None = None,
        tgt_pt: tuple[float, float] | None = None,
        offset: tuple[float, float] | None = None,
        start_arrow: str = "none",
        end_arrow: str = "classic",
    ) -> str:
        cid = self._next_id("e")
        dash = "dashed=1;dashPattern=6 4;" if dashed else ""
        b_flag = ";fontStyle=1" if bold else ""
        style = (
            f"edgeStyle=orthogonalEdgeStyle;html=1;startArrow={start_arrow};endArrow={end_arrow};strokeColor={color};"
            f"strokeWidth={stroke_w};{dash}plainEdgeLabel=1;labelBackgroundColor=none;"
            f"fontSize={font_size:g}{b_flag};fontColor=#1E293B;"
            f"exitX={ex};exitY={ey};entryX={nx};entryY={ny};"
        )
        src_attr = f' source="{src}"' if src else ""
        tgt_attr = f' target="{tgt}"' if tgt else ""
        geo_inner: list[str] = []
        if src_pt is not None:
            geo_inner.append(f'            <mxPoint x="{src_pt[0]}" y="{src_pt[1]}" as="sourcePoint" />')
        if tgt_pt is not None:
            geo_inner.append(f'            <mxPoint x="{tgt_pt[0]}" y="{tgt_pt[1]}" as="targetPoint" />')
        if points:
            geo_inner.append('            <Array as="points">')
            for px, py in points:
                geo_inner.append(f'              <mxPoint x="{px}" y="{py}" />')
            geo_inner.append("            </Array>")
        if offset is not None:
            geo_inner.append(f'            <mxPoint x="{offset[0]}" y="{offset[1]}" as="offset" />')
        geo_body = "\n".join(geo_inner)
        val_escaped = escape(label.replace("\n", "<br>"), quote=True)
        if geo_body:
            self.cells.append(
                f'        <mxCell id="{cid}" value="{val_escaped}" style="{style}" edge="1" parent="1"{src_attr}{tgt_attr}>\n'
                f'          <mxGeometry relative="1" as="geometry">\n{geo_body}\n          </mxGeometry>\n'
                f'        </mxCell>'
            )
        else:
            self.cells.append(
                f'        <mxCell id="{cid}" value="{val_escaped}" style="{style}" edge="1" parent="1"{src_attr}{tgt_attr}>\n'
                f'          <mxGeometry relative="1" as="geometry" />\n'
                f'        </mxCell>'
            )
        return cid

    def to_xml(self) -> str:
        body = "\n".join(self.cells)
        return (
            f'<mxfile host="app.diagrams.net" modified="2026-12-10T18:00:00.000Z" agent="Spartina Forge v6" version="24.7.17">\n'
            f'  <diagram id="{escape(self.diagram_id)}" name="{escape(self.title)}">\n'
            f'    <mxGraphModel dx="{self.width}" dy="{self.height}" grid="1" gridSize="10" guides="1" tooltips="1" '
            f'connect="1" arrows="1" fold="1" page="1" pageScale="1" pageWidth="{self.width}" pageHeight="{self.height}" '
            f'background="#ffffff" canvasBorder="0">\n'
            f'      <root>\n'
            f'        <mxCell id="0" />\n'
            f'        <mxCell id="1" parent="0" />\n'
            f'{body}\n'
            f'      </root>\n'
            f'    </mxGraphModel>\n'
            f'  </diagram>\n'
            f'</mxfile>\n'
        )


def build_00_rag_vs_ft() -> DiagramBuilder:
    d = DiagramBuilder("00-rag-vs-finetuning-longcontext", "rag-decision-00", "RAG vs Fine-Tuning vs Long Context", 960, 410)
    d.add_title("Architecture Selection — RAG vs. Fine-Tuning vs. Long-Context Prompting")

    d.add_node("q", 22, 174, 134, 78, "Domain\nNeed", kind="ellipse", palette=PAL_DOC, font_size=15)
    d.add_header(230, 44, 214, "Knowledge Strategy")
    d.add_header(496, 44, 200, "Bottleneck / Update")
    d.add_header(756, 44, 180, "Provenance Outcome")

    d.add_node("r1_a", 228, 76, 216, 74, "RAG Pipeline", subtitle="External Vector DB", kind="manualInput", palette=PAL_PERIWINKLE, font_size=15)
    d.add_node("r1_b", 498, 76, 198, 74, "Live Refresh", subtitle="Zero Weight Retrain", kind="process", palette=PAL_DATA, font_size=14.5)
    d.add_node("r1_c", 752, 74, 184, 78, "Audited Spans", subtitle="Citation + Refusal", kind="chunkStack", stack_count=4, back_fill="#ffffff", front_count=2, palette=PAL_AMBER_STACK, font_size=14.5)

    d.add_node("r2_a", 228, 176, 216, 74, "Fine-Tuning", subtitle="LoRA / SFT Weights", kind="rect", palette=PAL_LLM, icon="llm", font_size=15)
    d.add_node("r2_b", 498, 176, 198, 74, "Static Cutoff", subtitle="Retrain Per Update", kind="trapezoid", palette=PAL_STORAGE, font_size=14.5)
    d.add_node("r2_c", 752, 178, 184, 70, "Style & Domain\nBehavior Only", kind="ellipse", palette=PAL_LLM, font_size=14)

    d.add_node("r3_a", 228, 276, 216, 74, "Long Context", subtitle="Stuff Full Filings", kind="docStack", stack_count=4, palette=PAL_STORAGE, font_size=15)
    d.add_node("r3_b", 498, 276, 198, 74, "O(L^2) Prefill", subtitle="Middle U-Curve Drop", kind="process", palette=PAL_GUARD, dashed=True, font_size=14.5)
    d.add_node("r3_c", 752, 278, 184, 70, "Single-Doc\nExploration", kind="ellipse", palette=PAL_NEUTRAL, font_size=14)

    d.add_badge(194, 98, 1)
    d.add_badge(194, 198, 2)
    d.add_badge(194, 298, 3)

    d.add_edge("q", "r1_a", ex=1.0, ey=0.25, nx=0.0, ny=0.5, points=[(182, 194), (182, 113)])
    d.add_edge("q", "r2_a")
    d.add_edge("q", "r3_a", ex=1.0, ey=0.75, nx=0.0, ny=0.5, points=[(182, 232), (182, 313)])
    for pfx in ("r1", "r2", "r3"):
        d.add_edge(f"{pfx}_a", f"{pfx}_b")
        d.add_edge(f"{pfx}_b", f"{pfx}_c")
    d.add_mono(228, 366, 708, 26, "Hybrid recipe: RAG anchors mutable facts + citations; fine-tuning adapts domain format or embeddings", size=12.5, color="#166534")
    return d


def build_01_rag_architecture() -> DiagramBuilder:
    d = DiagramBuilder("01-rag-anyscale-architecture", "rag-arch-01", "End-to-End Anyscale RAG & Verified Serving", 980, 486)
    d.add_title("Two-Phase RAG — Offline Ingestion Lifecycle vs. Online Verified Request Path")

    d.add_pool("pool_off", 20, 46, 694, 154, "Offline Ingestion Lifecycle (Rebuild Only on Corpus Change)", stroke="#047857", zone_pill="BUILD TIME", zone_pill_fill="#ecfdf5")
    d.add_node("repo", 36, 98, 108, 76, "Filings", subtitle="PDFs", kind="cloud", palette=PAL_DOC, font_size=15)
    d.add_node("pages", 178, 96, 126, 80, "Pages", kind="docStack", stack_count=4, palette=PAL_DOC, font_size=15)
    d.add_node("chunks", 338, 96, 134, 80, "Chunks", kind="chunkStack", stack_count=5, back_fill="#ffffff", front_count=3, palette=PAL_AMBER_STACK, font_size=15)
    d.add_node("embed_off", 514, 94, 180, 84, "Embedding\nModel", subtitle="SHA-256 Pin", kind="manualInput", palette=PAL_PERIWINKLE, font_size=14.5)

    d.add_header(768, 52, 184, "Shared Vector DB")
    d.add_node("vstore", 784, 84, 152, 122, "Vector DB", subtitle="Embeddings + Spans", kind="cylinder", palette=PAL_PERIWINKLE, font_size=15)

    d.add_edge("repo", "pages")
    d.add_edge("pages", "chunks")
    d.add_edge("chunks", "embed_off")
    d.add_edge("embed_off", "vstore", ex=1.0, ey=0.5, nx=0.0, ny=0.45, label="Upsert")

    d.add_pool("pool_on", 20, 238, 706, 212, "Online Request Lifecycle (Bounded Per-Query Path)", stroke="#002fa7", zone_pill="REQUEST PATH", zone_pill_fill="#eef2ff")
    d.add_node("q_in", 34, 294, 96, 70, "Query", kind="ellipse", palette=PAL_DOC, font_size=15)
    d.add_node("embed_on", 162, 288, 138, 80, "Embedding\nModel", kind="manualInput", palette=PAL_PERIWINKLE, font_size=14.5)
    d.add_node("top_k", 348, 288, 144, 82, "Top-K\n(text, src)", kind="chunkStack", stack_count=5, back_fill="#ffffff", front_count=3, palette=PAL_AMBER_STACK, font_size=13.5)
    d.add_node("llm", 566, 284, 142, 88, "LLM", subtitle="Cited Reply", kind="rect", palette=PAL_COMPUTE, icon="llm", spec_chip="temp=0", font_size=15)

    d.add_badge(134, 272, 1)
    d.add_badge(284, 186, 2)
    d.add_badge(608, 224, 3)
    d.add_badge(516, 266, 4)
    d.add_badge(732, 274, 5)
    d.add_bracket(324, 288, w=18, h=82, direction="left")

    d.add_node("resp_ok", 772, 288, 178, 68, "Cited Answer", kind="ellipse", palette=PAL_DATA, font_size=15)
    d.add_node("resp_ref", 772, 378, 178, 66, "Safe Refusal", subtitle="< 0.78 / Missing", kind="ellipse", palette=PAL_GUARD, font_size=14.5)

    d.add_edge("q_in", "embed_on")
    d.add_edge("embed_on", "vstore", ex=0.5, ey=0.0, nx=0.0, ny=0.72, points=[(231, 218), (746, 218), (746, 172)], label="Query Embed", offset=(-70, 0))
    d.add_edge("vstore", "top_k", ex=0.5, ey=1.0, nx=0.5, ny=0.0, points=[(860, 258), (420, 258)], label="Cosine Top-K", offset=(-90, 0))
    d.add_edge("top_k", "llm", label="Fill")
    d.add_edge("llm", "resp_ok", label="200 OK")
    d.add_edge("top_k", "resp_ref", ex=0.5, ey=1.0, nx=0.0, ny=0.5, points=[(420, 411), (740, 411)], color="#dc2626", dashed=True, label="Threshold Hold", offset=(-20, 0))
    d.add_mono(36, 456, 680, 22, "top-k chunks remain inspectable evidence whether LLM generates 200 OK or abstains", align="left", size=12.5, color="#166534")
    return d


def build_01b_two_lifecycles() -> DiagramBuilder:
    d = DiagramBuilder("01b-online-vs-offline-lifecycles", "rag-two-lifecycles-01b", "Offline Index Prep vs Online Request Lifecycles", 960, 420)
    d.add_title("Decoupled Lifecycles — Immutable Offline Snapshot vs. Stateless Online Query")

    d.add_pool("pool_off", 20, 46, 690, 152, "Offline · Run Only When Source Documents Change", stroke="#047857", zone_pill="OFFLINE BUILD", zone_pill_fill="#ecfdf5")
    d.add_node("o_docs", 36, 98, 126, 76, "PDFs", kind="docStack", stack_count=4, palette=PAL_DOC, font_size=15)
    d.add_node("o_chunk", 198, 98, 134, 76, "Chunks", kind="chunkStack", stack_count=5, back_fill="#ffffff", front_count=3, palette=PAL_AMBER_STACK, font_size=15)
    d.add_node("o_enc", 368, 94, 152, 82, "Passage\nEmbedder", kind="manualInput", palette=PAL_PERIWINKLE, font_size=14.5)
    d.add_node("o_hash", 554, 98, 136, 76, "SHA-256", subtitle="Artifact Lock", kind="process", palette=PAL_DATA, font_size=14.5)

    d.add_node("snapshot", 760, 126, 174, 118, "Versioned\nSnapshot", subtitle="Vectors + Spans", kind="cylinder", palette=PAL_PERIWINKLE, font_size=15)

    d.add_edge("o_docs", "o_chunk")
    d.add_edge("o_chunk", "o_enc")
    d.add_edge("o_enc", "o_hash")
    d.add_edge("o_hash", "snapshot", ex=1.0, ey=0.5, nx=0.0, ny=0.35, points=[(728, 136), (728, 167)], label="Write")

    d.add_pool("pool_on", 20, 240, 682, 152, "Online · Bounded Latency", stroke="#002fa7", zone_pill="ONLINE", zone_pill_fill="#eef2ff")
    d.add_node("q_in", 34, 298, 118, 70, "Request", kind="ellipse", palette=PAL_DOC, font_size=15)
    d.add_node("q_enc", 190, 294, 150, 78, "Query\nEmbed", kind="manualInput", palette=PAL_PERIWINKLE, font_size=14.5)
    d.add_node("q_gate", 384, 288, 140, 90, "Gate\n>= 0.78", kind="rhombus", palette=PAL_STORAGE, font_size=15)
    d.add_node("q_out", 554, 294, 128, 78, "Cited\nContext", kind="chunkStack", stack_count=4, back_fill="#ffffff", front_count=3, palette=PAL_AMBER_STACK, font_size=14.5)

    d.add_badge(158, 276, 1)
    d.add_badge(318, 182, 2)
    d.add_badge(496, 246, 3)

    d.add_edge("q_in", "q_enc")
    d.add_edge("q_enc", "snapshot", ex=0.5, ey=0.0, nx=0.0, ny=0.68, points=[(265, 214), (732, 214), (732, 206)], label="Read Only", offset=(-35, 0))
    d.add_edge("snapshot", "q_gate", ex=0.5, ey=1.0, nx=0.5, ny=0.0, points=[(847, 273), (454, 273)], label="Top-K", offset=(36, 0))
    d.add_edge("q_gate", "q_out")
    d.add_mono(24, 394, 680, 22, "index_id + encoder_digest must match across offline snapshot and online request", align="left", size=12.5, color="#881337")
    return d


def build_01c_quickstart_e2e() -> DiagramBuilder:
    d = DiagramBuilder("01c-anyscale-quickstart-e2e", "rag-quickstart-01c", "Anyscale RAG Quickstart End-to-End Flow", 960, 420)
    d.add_title("Anyscale RAG Blueprint — 5-Step Query Flow Over Shared Vector Index")

    d.add_header(208, 44, 146, "Extract Pages")
    d.add_header(394, 44, 148, "Text Chunking")
    d.add_header(582, 44, 160, "Embedding Model")
    d.add_node("repo", 24, 84, 126, 78, "Data Repo", kind="cloud", palette=PAL_DOC, font_size=15)
    d.add_node("pages", 214, 82, 134, 82, "Page 1..N", kind="docStack", stack_count=4, palette=PAL_DOC, font_size=15)
    d.add_node("chunks", 400, 82, 136, 82, "Chunk 1..M", kind="chunkStack", stack_count=5, back_fill="#ffffff", front_count=3, palette=PAL_AMBER_STACK, font_size=15)
    d.add_node("emb_in", 590, 82, 150, 82, "Embedding\nModel", kind="manualInput", palette=PAL_PERIWINKLE, font_size=14.5)

    d.add_node("vstore", 796, 138, 134, 122, "Vector\nDB", kind="cylinder", palette=PAL_PERIWINKLE, font_size=15.5)

    d.add_edge("repo", "pages")
    d.add_edge("pages", "chunks")
    d.add_edge("chunks", "emb_in")
    d.add_edge("emb_in", "vstore", ex=1.0, ey=0.5, nx=0.5, ny=0.0, points=[(863, 123)])

    d.add_node("q_in", 24, 286, 122, 72, "Query", kind="ellipse", palette=PAL_DOC, font_size=15.5)
    d.add_node("q_emb", 196, 282, 148, 80, "Query\nEmbed", kind="manualInput", palette=PAL_PERIWINKLE, font_size=14.5)
    d.add_node("ctx", 404, 282, 150, 82, "Retrieved\nContexts", kind="chunkStack", stack_count=4, back_fill="#ffffff", front_count=3, palette=PAL_AMBER_STACK, font_size=14.5)
    d.add_node("llm", 614, 280, 136, 84, "Ray Serve\nLLM", kind="rect", palette=PAL_COMPUTE, icon="llm", flat_rect=False, font_size=15)
    d.add_node("ans", 798, 286, 132, 72, "Response", kind="ellipse", palette=PAL_DATA, font_size=15.5)

    d.add_bracket(380, 282, w=18, h=82, direction="left")
    d.add_badge(158, 266, 1)
    d.add_badge(328, 174, 2)
    d.add_badge(636, 212, 3)
    d.add_badge(572, 272, 4)
    d.add_badge(764, 272, 5)

    d.add_edge("q_in", "q_emb")
    d.add_edge("q_emb", "vstore", ex=0.5, ey=0.0, nx=0.0, ny=0.5, points=[(270, 206), (764, 206)], label="Query Vector", offset=(-45, 0))
    d.add_edge("vstore", "ctx", ex=0.5, ey=1.0, nx=0.5, ny=0.0, points=[(863, 260), (863, 244), (479, 244)], label="top-k (text, src)", offset=(-30, 0))
    d.add_edge("ctx", "llm")
    d.add_edge("llm", "ans")
    d.add_mono(24, 384, 700, 24, "steps 1-5 match Anyscale runtime path; steps 1-3 remain pure retrieval without LLM generation", align="left", size=12.5, color="#166534")
    return d


def build_02_contract_api_flow() -> DiagramBuilder:
    d = DiagramBuilder("02-contract-api-flow", "rag-contract-02", "FastAPI Typed Contract & Failure Envelopes", 960, 400)
    d.add_title("API Contract Boundary — Strict Request Schema, Auth Gate & Explicit Envelopes")

    d.add_node("cli", 24, 108, 128, 76, "Client", subtitle="POST /v1/*", kind="ellipse", palette=PAL_DOC, font_size=15)
    d.add_node("auth", 202, 104, 160, 84, "Bearer +\nPydantic", subtitle="extra='forbid'", kind="manualInput", palette=PAL_PERIWINKLE, font_size=14.5)
    d.add_node("route", 422, 100, 134, 92, "Route\nSwitch", kind="rhombus", palette=PAL_STORAGE, font_size=15)
    d.add_node("evid", 614, 104, 156, 84, "Evidence\nService", subtitle=">= 0.78", kind="process", palette=PAL_DATA, font_size=15)
    d.add_node("ok200", 818, 108, 118, 76, "200 OK", subtitle="Cited JSON", kind="ellipse", palette=PAL_DATA, font_size=15)

    d.add_node("err4xx", 200, 276, 164, 78, "401 / 422", subtitle="Auth / Bad Shape", kind="rect", palette=PAL_GUARD, dashed=True, badge="FAIL", font_size=15)
    d.add_node("stmt", 410, 276, 158, 78, "Statements", subtitle="Cell Catalog", kind="cylinder", palette=PAL_PERIWINKLE, font_size=15)
    d.add_node("err5xx", 612, 276, 160, 78, "503 / 504", subtitle="Keep Evidence", kind="rect", palette=PAL_GUARD, dashed=True, badge="KEEP", font_size=15)

    d.add_badge(164, 90, 1)
    d.add_badge(384, 90, 2)
    d.add_badge(578, 90, 3)
    d.add_badge(784, 90, 4)

    d.add_edge("cli", "auth")
    d.add_edge("auth", "route", label="Valid")
    d.add_edge("route", "evid", label="/query")
    d.add_edge("evid", "ok200", label="Pass")

    d.add_edge("auth", "err4xx", ex=0.5, ey=1.0, nx=0.5, ny=0.0, color="#dc2626", dashed=True, label="Reject")
    d.add_edge("route", "stmt", ex=0.5, ey=1.0, nx=0.5, ny=0.0, label="/statement")
    d.add_edge("evid", "err5xx", ex=0.5, ey=1.0, nx=0.5, ny=0.0, color="#dc2626", dashed=True, label="Timeout / Hold")
    d.add_mono(24, 370, 912, 22, "typed error envelopes forbid silent prose fallback when retriever or runtime dependency fails", size=12.5, color="#881337")
    return d


def build_03_ranking_vs_threshold() -> DiagramBuilder:
    d = DiagramBuilder("03-ranking-vs-threshold", "rag-ranking-03", "Dense Ranking vs Threshold & Period Check", 1020, 420)
    d.add_title("Cosine Ranking != Financial Truth — Worked Threshold (0.78) & Period-Decoy Trace")

    d.add_header(18, 52, 114, "Question")
    d.add_header(170, 52, 168, "Top-K Candidates")
    d.add_header(404, 52, 134, "Floor >= 0.78")
    d.add_header(608, 52, 134, "Quarter Match")
    d.add_header(816, 52, 184, "Adjudication")

    d.add_node("q", 18, 112, 114, 78, "Q1 FY26\nRevenue?", kind="ellipse", palette=PAL_DOC, font_size=14.5)
    d.add_node("vs", 172, 104, 164, 92, "Top-K Pool", subtitle="#1 0.84 · #2 0.79", kind="chunkStack", stack_count=5, back_fill="#ffffff", front_count=3, palette=PAL_AMBER_STACK, font_size=14.5)
    d.add_node("tg", 404, 102, 134, 94, "Score\n>= 0.78?", kind="rhombus", palette=PAL_STORAGE, font_size=15)
    d.add_node("pg", 610, 102, 134, 94, "Quarter\nMatch?", kind="rhombus", palette=PAL_STORAGE, font_size=15)
    d.add_node("ok", 814, 104, 186, 90, "Cited Q1 Fact", subtitle="Rank #2 (0.79) Pass", kind="rect", palette=PAL_DATA, icon="shield", spec_chip="evidence=verified", font_size=15)

    d.add_node("ref_low", 376, 274, 190, 92, "Safe Refusal", subtitle="Floor < 0.78 Blocked", kind="rect", palette=PAL_GUARD, dashed=True, icon="filter", spec_chip="refusal_mode", font_size=15)
    d.add_node("ref_dec", 584, 274, 198, 92, "Period Decoy Held", subtitle="Rank #1 FY25 (0.84)", kind="rect", palette=PAL_GUARD, dashed=True, icon="shield", spec_chip="period_mismatch", font_size=15)

    d.add_badge(140, 90, 1)
    d.add_badge(360, 90, 2)
    d.add_badge(568, 90, 3)

    d.add_edge("q", "vs")
    d.add_edge("vs", "tg", label="Top-5", offset=(0, -16))
    d.add_edge("tg", "pg", label=">= 0.78", offset=(0, -16))
    d.add_edge("pg", "ok", label="Exact Q1", offset=(0, -16))
    d.add_edge("tg", "ref_low", ex=0.5, ey=1.0, nx=0.5, ny=0.0, color="#dc2626", dashed=True, label="0.61 Hold")
    d.add_edge("pg", "ref_dec", ex=0.5, ey=1.0, nx=0.5, ny=0.0, color="#dc2626", dashed=True, label="FY25 Decoy")
    d.add_mono(20, 384, 980, 24, "cosine order sorts topic resemblance; metadata filters must isolate fiscal period BEFORE top-K cut", size=12.5, color="#881337")
    return d


def build_03b_hybrid_rerank() -> DiagramBuilder:
    d = DiagramBuilder("03b-query-intent-hybrid-rerank", "rag-hybrid-03b", "Query Rewrite, Hybrid Retrieval & RRF", 960, 410)
    d.add_title("Hybrid Search — Query Rewrite, Parallel Dense + BM25 & Reciprocal Rank Fusion")

    d.add_node("q", 22, 174, 114, 72, "Query", kind="ellipse", palette=PAL_DOC, font_size=15.5)
    d.add_node("rew", 180, 168, 152, 84, "Query\nRewriter", kind="manualInput", palette=PAL_PERIWINKLE, font_size=15)

    d.add_node("dense", 394, 68, 160, 108, "Dense\nVector DB", subtitle="Semantic Recall", kind="cylinder", palette=PAL_PERIWINKLE, font_size=14.5)
    d.add_node("bm25", 394, 244, 160, 96, "BM25\nLexical Index", subtitle="Exact IDs / Codes", kind="manualInput", palette=PAL_DATA, font_size=14.5)

    d.add_node("rrf", 614, 168, 138, 82, "RRF", subtitle="1 / (k + rank)", kind="process", palette=PAL_STORAGE, font_size=15.5)
    d.add_node("out", 802, 166, 136, 86, "Top-K\nContext", kind="chunkStack", stack_count=5, back_fill="#ffffff", front_count=3, palette=PAL_AMBER_STACK, font_size=15)

    d.add_bracket(778, 166, w=18, h=86, direction="left")
    d.add_badge(146, 152, 1)
    d.add_badge(350, 86, 2)
    d.add_badge(576, 152, 3)

    d.add_edge("q", "rew")
    d.add_edge("rew", "dense", ex=1.0, ey=0.35, nx=0.0, ny=0.5, points=[(362, 198), (362, 122)], label="Vectors", offset=(-10, -24))
    d.add_edge("rew", "bm25", ex=1.0, ey=0.65, nx=0.0, ny=0.5, points=[(362, 222), (362, 292)], label="Terms", offset=(-10, 24))
    d.add_edge("dense", "rrf", ex=1.0, ey=0.5, nx=0.0, ny=0.35, points=[(580, 122), (580, 198)])
    d.add_edge("bm25", "rrf", ex=1.0, ey=0.5, nx=0.0, ny=0.65, points=[(580, 292), (580, 222)])
    d.add_edge("rrf", "out", label="Blend")
    d.add_mono(24, 376, 912, 24, "rank-only fusion avoids normalizing uncalibrated cosine [0..1] vs unbounded BM25 scores", size=12.5, color="#166534")
    return d


def build_03c_query_transform_hyde() -> DiagramBuilder:
    d = DiagramBuilder("03c-query-transformation-hyde", "rag-qtransform-03c", "Query Transformation: Rewrite, Multi-Query, HyDE", 960, 420)
    d.add_title("Query Transformation — Rewrite, Multi-Query Expansion & HyDE / Reverse HyDE")

    d.add_node("q", 22, 178, 128, 74, "Raw\nQuery", kind="ellipse", palette=PAL_DOC, font_size=15)

    d.add_node("rew", 226, 56, 192, 76, "Query Rewrite", subtitle="Expand Acronyms", kind="manualInput", palette=PAL_PERIWINKLE, font_size=14.5)
    d.add_node("mq", 226, 176, 192, 76, "Multi-Query", subtitle="3 Intent Angles", kind="manualInput", palette=PAL_DATA, font_size=14.5)
    d.add_node("hyde", 226, 296, 192, 78, "HyDE Answer", subtitle="Embed Fake Doc", kind="note", palette=PAL_NOTE, font_size=14.5)

    d.add_node("search", 518, 152, 160, 120, "Vector +\nBM25 Index", subtitle="Reverse HyDE Opt", kind="cylinder", palette=PAL_PERIWINKLE, font_size=15)
    d.add_node("merge", 760, 168, 176, 88, "Deduped\nUnion Set", kind="chunkStack", stack_count=5, back_fill="#ffffff", front_count=3, palette=PAL_AMBER_STACK, font_size=15)

    d.add_badge(190, 76, 1)
    d.add_badge(190, 196, 2)
    d.add_badge(190, 316, 3)

    d.add_edge("q", "rew", ex=1.0, ey=0.3, nx=0.0, ny=0.5, points=[(176, 200), (176, 94)])
    d.add_edge("q", "mq")
    d.add_edge("q", "hyde", ex=1.0, ey=0.7, nx=0.0, ny=0.5, points=[(176, 230), (176, 335)])

    d.add_edge("rew", "search", ex=1.0, ey=0.5, nx=0.0, ny=0.25, points=[(462, 94), (462, 182)], label="Clean Query")
    d.add_edge("mq", "search", label="Sub-Queries")
    d.add_edge("hyde", "search", ex=1.0, ey=0.5, nx=0.0, ny=0.75, points=[(462, 335), (462, 242)], label="Draft Vector")
    d.add_edge("search", "merge", label="RRF")
    d.add_mono(488, 304, 444, 68, "HyDE adds query-time LLM latency & risks factual drift;<br>Reverse HyDE pre-indexes synthetic Qs for fast runtime", align="left", size=12, color="#881337")
    return d


def build_03d_biencoder_crossencoder() -> DiagramBuilder:
    d = DiagramBuilder("03d-biencoder-to-crossencoder-rerank", "rag-rerank-03d", "Two-Stage Bi-Encoder to Cross-Encoder Reranking", 980, 420)
    d.add_title("Two-Stage Retrieval & Reranking — Dual Bi-Encoder Recall -> Deep Cross-Encoder Order")

    d.add_node("q", 24, 152, 126, 76, "Query", kind="ellipse", palette=PAL_DOC, font_size=15.5)
    d.add_node("bi", 206, 62, 168, 76, "Embedding\nModel", kind="manualInput", palette=PAL_PERIWINKLE, font_size=15)
    d.add_node("vdb", 426, 46, 134, 110, "Vector DB", kind="cylinder", palette=PAL_PERIWINKLE, font_size=15)
    d.add_node("ret", 614, 52, 162, 96, "Retrieved\nContexts", kind="docStack", stack_count=5, palette=PAL_DOC, font_size=14.5)

    d.add_node("rer", 206, 244, 168, 76, "Reranker", kind="manualInput", palette=PAL_PERIWINKLE, font_size=15)
    d.add_node("tag", 424, 248, 146, 68, "Predicted\nScore / Tag", kind="rect", palette=PAL_DOC, font_size=14.5)
    d.add_node("rer_ctx", 614, 232, 162, 96, "Reranked\nContexts", kind="docStack", stack_count=5, back_fill="#ffffff", front_count=3, palette=PAL_AMBER_STACK, font_size=14.5)
    d.add_node("llm", 832, 240, 126, 80, "LLM", kind="rect", palette=PAL_PERIWINKLE, flat_rect=True, font_size=16)

    d.add_badge(170, 82, 1)
    d.add_badge(170, 264, 2)
    d.add_badge(790, 264, 3)

    d.add_edge("q", "bi", ex=1.0, ey=0.35, nx=0.0, ny=0.5, points=[(170, 178), (170, 100)])
    d.add_edge("bi", "vdb")
    d.add_edge("vdb", "ret")
    d.add_edge("q", "rer", ex=1.0, ey=0.65, nx=0.0, ny=0.5, points=[(170, 202), (170, 282)])
    d.add_edge("rer", "tag")
    d.add_edge("tag", "rer_ctx")
    d.add_edge("ret", "rer_ctx", ex=0.5, ey=1.0, nx=0.5, ny=0.0, label="rerank top-50")
    d.add_edge("rer_ctx", "llm")

    d.add_mono(614, 152, 180, 22, "high num_chunks = 50", size=12, color="#166534")
    d.add_mono(614, 336, 162, 22, "top_k = 5", size=12, color="#166534")
    d.add_mono(170, 354, 460, 42, "supervised model trained using <font color=\"#881337\">(query, passage)</font> relevance pairs", align="left", size=12.5, color="#166534")
    return d


def build_03e_embedding_finetuning() -> DiagramBuilder:
    d = DiagramBuilder("03e-embedding-finetuning-mnrl", "rag-finetune-03e", "Embedding Fine-Tuning with Contrastive MNRL", 960, 420)
    d.add_title("Domain Adaptation — Synthetic Pairs & MultipleNegativesRankingLoss Fine-Tuning")

    d.add_pool("p_synth", 20, 48, 386, 166, "1. Synthetic Pair Generation", stroke="#047857", zone_pill="DATASET", zone_pill_fill="#ecfdf5")
    d.add_node("chunks", 36, 98, 128, 86, "Domain\nChunks", kind="chunkStack", stack_count=4, palette=PAL_DOC, font_size=14.5)
    d.add_node("synth_llm", 218, 98, 166, 86, "Open-Source\nLLM", subtitle="Query Gen", kind="rect", palette=PAL_LLM, icon="llm", font_size=14.5)

    d.add_node("pairs", 442, 92, 146, 96, "(query, pos_doc)\nDataset", kind="chunkStack", stack_count=5, back_fill="#ffffff", front_count=3, palette=PAL_AMBER_STACK, font_size=13.5)

    d.add_pool("p_trn", 620, 48, 320, 166, "2. Contrastive Training", stroke="#002fa7", zone_pill="MNRL", zone_pill_fill="#eef2ff")
    d.add_node("base_m", 638, 98, 134, 84, "Base MTEB\nEncoder", kind="manualInput", palette=PAL_PERIWINKLE, font_size=14)
    d.add_node("loss", 802, 94, 122, 92, "MNRL\nLoss", subtitle="In-Batch Neg", kind="trapezoid", palette=PAL_STORAGE, font_size=14)

    d.add_node("tuned", 628, 268, 174, 88, "Domain-Tuned\nEncoder", kind="manualInput", palette=PAL_DATA, font_size=14.5)
    d.add_node("vdb", 386, 256, 148, 110, "Production\nVector DB", subtitle="Higher Separation", kind="cylinder", palette=PAL_PERIWINKLE, font_size=14.5)
    d.add_node("eval_box", 36, 268, 248, 88, "Domain Vocabulary Aligned", subtitle="'Project Titan' <-> 'Q4 Initiative'", kind="note", palette=PAL_NOTE, font_size=14)

    d.add_badge(178, 80, 1)
    d.add_badge(408, 80, 2)
    d.add_badge(592, 80, 3)

    d.add_edge("chunks", "synth_llm")
    d.add_edge("synth_llm", "pairs")
    d.add_edge("pairs", "base_m")
    d.add_edge("base_m", "loss")
    d.add_edge("loss", "tuned", ex=0.5, ey=1.0, nx=0.8, ny=0.0, points=[(863, 232), (767, 232)], label="Checkpoint")
    d.add_edge("tuned", "vdb", ex=0.0, ey=0.5, nx=1.0, ny=0.5, label="Re-Embed")
    d.add_edge("vdb", "eval_box", ex=0.0, ey=0.5, nx=1.0, ny=0.5, label="+0.18 Cos")
    d.add_mono(24, 384, 912, 22, "MultipleNegativesRankingLoss pushes positive query-doc cosine above every other in-batch passage", size=12.5, color="#166534")
    return d


def build_03f_reranking_paradigms() -> DiagramBuilder:
    d = DiagramBuilder("03f-reranking-paradigms-colbert", "rag-rerank-cmp-03f", "Reranking Paradigms: LLM vs Cross-Encoder vs ColBERT", 980, 440)
    d.add_title("Three Reranking Paradigms — Cross-Encoder Accuracy vs. ColBERT Caching vs. LLM Listwise")

    # 3 Swimlane columns comparing rerankers cleanly
    d.add_swimlane("sw_llm", 20, 48, 300, 336, "1. Listwise LLM-as-a-Reranker", hdr_fill="#e1d5e7", stroke="#6d28d9")
    d.add_node("l_in", 42, 102, 256, 72, "Query + 20 Chunks", subtitle="JSON Rank Prompt", kind="docStack", stack_count=3, palette=PAL_DOC, font_size=14)
    d.add_node("l_mod", 42, 200, 256, 74, "Small Tuned LLM", subtitle="Zero-Shot Out of Box", kind="rect", palette=PAL_LLM, icon="llm", font_size=14.5)
    d.add_node("l_out", 42, 300, 256, 62, "Ranked Chunk IDs", subtitle="Higher Latency · Zero Train", kind="chunkStack", stack_count=3, back_fill="#ffffff", front_count=2, palette=PAL_AMBER_STACK, font_size=13.5)

    d.add_swimlane("sw_ce", 340, 48, 300, 336, "2. Deep Cross-Encoder (BGE)", hdr_fill="#dae8fc", stroke="#002fa7")
    d.add_node("c_in", 362, 102, 256, 72, "[CLS] Query [SEP] Doc", subtitle="Joined Input Sequence", kind="process", palette=PAL_PERIWINKLE, font_size=13.5)
    d.add_node("c_mod", 362, 200, 256, 74, "Full Cross-Attention", subtitle="Every Token Reads Every Token", kind="manualInput", palette=PAL_PERIWINKLE, font_size=14)
    d.add_node("c_out", 362, 300, 256, 62, "Peak Relevance Accuracy", subtitle="O(N) Online Forward Pass", kind="chunkStack", stack_count=3, back_fill="#ffffff", front_count=2, palette=PAL_AMBER_STACK, font_size=13.5)

    d.add_swimlane("sw_col", 660, 48, 300, 336, "3. ColBERT Late Interaction", hdr_fill="#d5e8d4", stroke="#047857")
    d.add_node("k_in", 682, 102, 256, 72, "Precomputed Doc Matrix", subtitle="Token Vectors [M x d] Cached", kind="cylinder", palette=PAL_PERIWINKLE, font_size=13.5)
    d.add_node("k_mod", 682, 200, 256, 74, "MaxSim Late Scoring", subtitle="Sum_i Max_j (q_i . d_j)", kind="trapezoid", palette=PAL_DATA, font_size=14)
    d.add_node("k_out", 682, 300, 256, 62, "Fast + Token Precision", subtitle="Balances Speed & Recall", kind="chunkStack", stack_count=3, back_fill="#ffffff", front_count=2, palette=PAL_AMBER_STACK, font_size=13.5)

    for s, t in (("l_in", "l_mod"), ("l_mod", "l_out"), ("c_in", "c_mod"), ("c_mod", "c_out"), ("k_in", "k_mod"), ("k_mod", "k_out")):
        d.add_edge(s, t, ex=0.5, ey=1.0, nx=0.5, ny=0.0)

    d.add_mono(20, 400, 940, 24, "Rule: use Cross-Encoder on top-50 candidates when accuracy is paramount; ColBERT when precomputing corpus token vectors", size=12.5, color="#166534")
    return d


def build_04_utf16_chunking() -> DiagramBuilder:
    d = DiagramBuilder("04-utf16-span-chunking", "rag-chunking-04", "UTF-16 Span-Preserving Chunking Pipeline", 960, 360)
    d.add_title("Ingestion & UTF-16 Span Safety — Exact Character Offsets Before Embedding")

    d.add_header(178, 56, 134, "PDF.js Texts")
    d.add_header(352, 56, 136, "Surrogate Guard")
    d.add_header(566, 56, 148, "Span Chunks")
    d.add_header(778, 56, 156, "Store & Spans")

    d.add_node("repo", 20, 104, 116, 82, "Filings", kind="cloud", palette=PAL_DOC, font_size=15.5)
    d.add_node("pages", 178, 100, 132, 90, "Pages 1..N", kind="docStack", stack_count=4, palette=PAL_DOC, font_size=15)
    d.add_node("guard", 352, 98, 136, 94, "insidePair?", kind="rhombus", palette=PAL_STORAGE, font_size=15)
    d.add_node("chunks", 568, 100, 146, 90, "Chunk Tuple", subtitle="[start, end)", kind="chunkStack", stack_count=5, back_fill="#ffffff", front_count=3, palette=PAL_AMBER_STACK, font_size=14.5)
    d.add_node("store", 782, 90, 152, 112, "Vector\nStore", subtitle="Locked Offsets", kind="cylinder", palette=PAL_PERIWINKLE, font_size=15)

    d.add_badge(142, 82, 1)
    d.add_badge(316, 82, 2)
    d.add_badge(514, 174, 3)
    d.add_badge(732, 82, 4)

    d.add_edge("repo", "pages")
    d.add_edge("pages", "guard", label="Join")
    d.add_edge("guard", "chunks", label="Safe Cut")
    d.add_edge("chunks", "store", label="Embed")
    d.add_mono(24, 236, 912, 84, "Browser UTF-16 invariant: advance cut past low surrogate [0xDC00..0xDFFF];<br>never normalize spaces or merge distinct period columns before recording item offsets", align="center", size=12.5, color="#166534")
    return d


def build_04b_chunking_comparison() -> DiagramBuilder:
    d = DiagramBuilder("04b-chunking-strategies-comparison", "rag-chunk-cmp-04b", "Anyscale Chunking Strategies Comparison", 960, 456)
    d.add_title("Chunking Strategies — Fixed Split Cuts Financial Tables vs. Structure-Aware Preservation")

    d.add_header(216, 44, 188, "Strategy")
    d.add_header(444, 44, 240, "Worked Split Boundary")
    d.add_header(726, 44, 212, "Retrieval Outcome")

    d.add_node("src", 22, 192, 138, 96, "Filing PDF\n& Table", kind="docStack", stack_count=4, palette=PAL_DOC, font_size=15)
    rows = [
        ("s1", "Fixed-Size", "Cut @ 512 Tok Mid-Row", "Severed Unit Header", PAL_NEUTRAL, PAL_GUARD, "split", "severed=fail"),
        ("s2", "Recursive", "Heading -> Para Split", "Intact Narrative Para", PAL_COMPUTE, PAL_DATA, "pdf", None),
        ("s3", "Semantic", "Cosine Drop Split", "Coherent Section", PAL_LLM, PAL_DATA, "vector", None),
        ("s4", "Parent-Child", "Child Hit -> 512 Parent", "Precise + Context", PAL_STORAGE, PAL_DATA, "split", "parent_id"),
        ("s5", "Table-Aware", "Header + Rows Locked", "Exact Cell + $M Unit", PAL_DATA, PAL_DATA, "table", "unit_locked"),
    ]
    for i, (prefix, name, mech, outcome, p_strat, p_out, ico, chip) in enumerate(rows):
        ry = 78 + i * 72
        nid = d.add_node(f"{prefix}_n", 214, ry, 192, 56, name, kind="rect", palette=p_strat, icon=ico, font_size=14.5)
        mid = d.add_node(f"{prefix}_m", 442, ry, 244, 56, mech, kind="process", palette=PAL_DOC, font_size=13.5)
        oid = d.add_node(f"{prefix}_o", 726, ry, 212, 56, outcome, kind="rect", palette=p_out, dashed=(p_out == PAL_GUARD), icon="shield" if chip else None, font_size=14)
        d.add_edge("src", nid, ex=1.0, ey=0.5, nx=0.0, ny=0.5, points=[(186, 240), (186, ry + 28)])
        d.add_edge(nid, mid)
        d.add_edge(mid, oid)
    return d


def build_04c_metadata_parent_child() -> DiagramBuilder:
    d = DiagramBuilder("04c-metadata-enrichment-parent-child", "rag-parent-04c", "Metadata Enrichment & Parent-Child Retrieval", 960, 410)
    d.add_title("Small-to-Big Retrieval — Index Precise Children, Expand Enriched Parent Spans")

    d.add_node("doc", 22, 152, 134, 94, "Financial\nTable PDF", kind="docStack", stack_count=4, palette=PAL_DOC, font_size=15)

    d.add_node("child", 222, 68, 190, 82, "Child Sentences", subtitle="Tight Cosine Vectors", kind="chunkStack", stack_count=5, palette=PAL_PERIWINKLE, font_size=14.5)
    d.add_node("parent", 222, 248, 190, 84, "Parent + Metadata", subtitle="Header · Date · Unit", kind="process", palette=PAL_STORAGE, font_size=14.5)

    d.add_node("match", 494, 68, 166, 82, "Child Embed", subtitle="parent_id Link", kind="manualInput", palette=PAL_PERIWINKLE, font_size=14.5)
    d.add_node("store", 494, 236, 166, 104, "Parent\nDoc Store", kind="cylinder", palette=PAL_PERIWINKLE, font_size=15)

    d.add_node("out", 748, 150, 184, 92, "Expanded\nParent Context", kind="chunkStack", stack_count=4, back_fill="#ffffff", front_count=3, palette=PAL_AMBER_STACK, font_size=14.5)

    d.add_bracket(724, 150, w=18, h=92, direction="left")
    d.add_badge(440, 50, 1)
    d.add_badge(562, 174, 2)

    d.add_edge("doc", "child", ex=1.0, ey=0.35, nx=0.0, ny=0.5, points=[(188, 184), (188, 109)])
    d.add_edge("doc", "parent", ex=1.0, ey=0.65, nx=0.0, ny=0.5, points=[(188, 212), (188, 290)])
    d.add_edge("child", "match", label="Index")
    d.add_edge("parent", "store", label="Keyed")
    d.add_edge("match", "store", ex=0.5, ey=1.0, nx=0.5, ny=0.0, label="Fetch ID")
    d.add_edge("store", "out", ex=1.0, ey=0.5, nx=0.0, ny=0.5, points=[(694, 288), (694, 196)], label="Expand")
    d.add_mono(24, 368, 912, 24, "retrieve on crisp 128-token child sentences, pass full 512-token parent table block to LLM", size=12.5, color="#166534")
    return d


def build_04d_ocr_table_dual_index() -> DiagramBuilder:
    d = DiagramBuilder("04d-ocr-table-dual-index", "rag-ocr-04d", "Layout-Aware OCR, Schema Gate & Dual-Index", 980, 430)
    d.add_title("Poor OCR Mitigation — Layout-Aware Parsing, Schema Gate & Dual-Index Persistence")

    d.add_node("pdf", 20, 134, 122, 90, "Scanned /\nMixed PDF", kind="docStack", stack_count=4, palette=PAL_DOC, font_size=14.5)
    d.add_node("prep", 180, 138, 140, 82, "Native Text or\nDeskew Prep", kind="process", palette=PAL_DATA, font_size=14)
    d.add_node("ocr", 356, 136, 162, 86, "Layout OCR", subtitle="PaddleOCR / VLM", kind="manualInput", palette=PAL_PERIWINKLE, font_size=14.5)
    d.add_node("gate", 596, 130, 140, 98, "Schema &\nConf OK?", kind="rhombus", palette=PAL_STORAGE, font_size=14.5)

    d.add_node("flat", 782, 54, 174, 86, "Vector Index", subtitle="Flattened Narrative", kind="cylinder", palette=PAL_PERIWINKLE, font_size=14.5)
    d.add_node("dual", 782, 162, 174, 88, "Structured DB", subtitle="Markdown + Header", kind="cylinder", palette=PAL_DATA, font_size=14.5)
    d.add_node("hitl", 580, 294, 174, 78, "HITL Re-Scan", subtitle="Low CER Quarantined", kind="rect", palette=PAL_GUARD, dashed=True, badge="AUDIT", font_size=14.5)

    d.add_badge(146, 114, 1)
    d.add_badge(324, 114, 2)
    d.add_badge(546, 114, 3)

    d.add_edge("pdf", "prep")
    d.add_edge("prep", "ocr")
    d.add_edge("ocr", "gate", label="MD")
    d.add_edge("gate", "flat", ex=1.0, ey=0.35, nx=0.0, ny=0.5, points=[(758, 164), (758, 97)])
    d.add_edge("gate", "dual", ex=1.0, ey=0.65, nx=0.0, ny=0.5, points=[(758, 194), (758, 206)])
    d.add_edge("gate", "hitl", ex=0.5, ey=1.0, nx=0.5, ny=0.0, color="#dc2626", dashed=True, label="Low Conf")
    d.add_mono(22, 392, 936, 24, "serialize rows cleanly: 'Name: Q1 Rev | Year: 2025 | Unit: $M' & repeat header every 10 table rows", size=12.5, color="#166534")
    return d


def build_05_prompt_budget_verifier() -> DiagramBuilder:
    d = DiagramBuilder("05-prompt-budget-verifier", "rag-prompt-05", "Prompt Assembly, Budget & Verifier Gate", 960, 380)
    d.add_title("Generation Pipeline — Token Budget Assembly & Post-Generation Verification")

    d.add_node("vs", 22, 102, 132, 106, "Vector\nDB", subtitle="Ranked Hits", kind="cylinder", palette=PAL_PERIWINKLE, font_size=15)
    d.add_node("tmpl", 214, 112, 146, 86, "Prompt\nTemplate", kind="document", palette=PAL_STORAGE, font_size=15)
    d.add_node("rend", 408, 112, 154, 86, "Budget Gate", subtitle="<= 1,920 Tok", kind="trapezoid", palette=PAL_COMPUTE, font_size=14.5)
    d.add_node("llm", 604, 106, 138, 96, "LLM", subtitle="temp = 0", kind="rect", palette=PAL_LLM, icon="llm", spec_chip="json_mode", font_size=15.5)
    d.add_node("ver", 784, 106, 140, 98, "Support\nVerified?", kind="rhombus", palette=PAL_DATA, font_size=14.5)

    d.add_node("ok", 768, 266, 160, 72, "Cited Answer", kind="ellipse", palette=PAL_DATA, font_size=15)
    d.add_node("hold", 422, 266, 184, 72, "Refusal / Hold", subtitle="UNVERIFIED", kind="ellipse", palette=PAL_GUARD, font_size=15)

    d.add_badge(174, 92, 1)
    d.add_badge(368, 92, 2)
    d.add_badge(568, 92, 3)
    d.add_badge(748, 92, 4)

    d.add_edge("vs", "tmpl", label="Chunks")
    d.add_edge("tmpl", "rend")
    d.add_edge("rend", "llm")
    d.add_edge("llm", "ver")
    d.add_edge("ver", "ok", ex=0.5, ey=1.0, nx=0.5, ny=0.0, label="Pass")
    d.add_edge("ver", "hold", ex=0.25, ey=1.0, nx=1.0, ny=0.5, points=[(819, 226), (656, 226), (656, 302)], color="#dc2626", dashed=True, label="Shape != Proof", offset=(-35, -10))
    return d


def build_05b_lost_in_middle() -> DiagramBuilder:
    d = DiagramBuilder("05b-lost-in-the-middle-reordering", "rag-middle-05b", "Lost-in-the-Middle Reordering & Compression", 960, 400)
    d.add_title("Attention U-Curve — Sentence Compression & Reordering Highest-Signal Spans to Edges")

    d.add_node("in_c", 22, 68, 158, 86, "Ranked\nChunks", subtitle="E1 > E2 > E3 > E4", kind="chunkStack", stack_count=5, back_fill="#ffffff", front_count=3, palette=PAL_AMBER_STACK, font_size=14.5)
    d.add_node("comp", 242, 70, 174, 82, "Context\nCompress", subtitle="Extract Key Lines", kind="trapezoid", palette=PAL_COMPUTE, font_size=14.5)
    d.add_node("reord", 488, 70, 180, 82, "Edges-First\nReorder", subtitle="[E1, E3, E4, E2]", kind="process", palette=PAL_PERIWINKLE, font_size=14.5)
    d.add_node("llm", 748, 72, 186, 78, "Grounded LLM", subtitle="Ends Stay Sharp", kind="ellipse", palette=PAL_DATA, font_size=15)

    d.add_pool("pool_u", 22, 206, 912, 166, "U-Shaped LLM Attention Curve Across Context Window Positions", stroke="#002fa7", align="center", zone_pill="U-CURVE", zone_pill_fill="#eef2ff")
    d.add_node("u1", 44, 266, 212, 70, "Prompt Start: E1", subtitle="Highest Recall", kind="rect", palette=PAL_DATA, icon="shield", font_size=14.5)
    d.add_node("u2", 364, 266, 218, 70, "Prompt Middle: E4", subtitle="Lowest Attention", kind="rect", palette=PAL_NEUTRAL, font_size=14.5)
    d.add_node("u3", 690, 266, 216, 70, "Prompt End: E2", subtitle="Strong Recall", kind="rect", palette=PAL_DATA, icon="shield", font_size=14.5)

    d.add_edge("in_c", "comp", label="Prune")
    d.add_edge("comp", "reord", label="Order")
    d.add_edge("reord", "llm", label="Prompt")
    d.add_edge("u1", "u2", color="#dc2626", dashed=True, label="Drop")
    d.add_edge("u2", "u3", color="#047857", label="Rise")
    return d


def build_05c_grounding_selfcheck() -> DiagramBuilder:
    d = DiagramBuilder("05c-grounding-citation-selfcheck", "rag-grounding-05c", "Grounded Prompting, JSON Schema & Verifier Loop", 960, 380)
    d.add_title("Hallucination Control — Grounding Prompt, Pydantic JSON Mode & Independent Verifier")

    d.add_node("prm", 22, 96, 148, 88, "Grounding\nPrompt", subtitle="temp=0 · Abstain Rule", kind="document", palette=PAL_STORAGE, font_size=14.5)
    d.add_node("json", 246, 92, 174, 96, "JSON Schema\nDraft", subtitle="answer + citations[]", kind="rect", palette=PAL_LLM, icon="llm", spec_chip="strict=true", font_size=14.5)
    d.add_node("chk", 494, 84, 188, 112, "Independent\nVerifier?", subtitle="Span + Math", kind="rhombus", palette=PAL_COMPUTE, font_size=14.5)
    d.add_node("pass", 764, 102, 170, 78, "Cited Final", subtitle="Audit Clean", kind="ellipse", palette=PAL_DATA, font_size=15.5)

    d.add_node("fail", 500, 264, 176, 76, "Abstain / Hold", subtitle="Unestablished Claim", kind="ellipse", palette=PAL_GUARD, font_size=14.5)

    d.add_badge(196, 172, 1)
    d.add_badge(446, 76, 2)
    d.add_badge(708, 76, 3)

    d.add_edge("prm", "json", label="Gen")
    d.add_edge("json", "chk", label="Audit")
    d.add_edge("chk", "pass", label="Supported")
    d.add_edge("chk", "fail", ex=0.5, ey=1.0, nx=0.5, ny=0.0, color="#dc2626", dashed=True, label="Unsupported")
    d.add_mono(24, 344, 440, 22, "JSON validity != factual truth: verifier agent must re-read span", align="left", size=12, color="#881337")
    return d


def build_05d_contradiction_math_verification() -> DiagramBuilder:
    d = DiagramBuilder("05d-contradiction-and-math-tool-verification", "rag-math-05d", "Contradiction Handling & Math Tool Delegation", 980, 440)
    d.add_title("Conflict & Arithmetic Control — Resolve Contradictions & Delegate Math to Sandbox")

    # Lane A: Conflict Handling
    d.add_pool("p_conf", 20, 46, 940, 170, "Path A · Contradiction Handling Across Retrieved Chunks", stroke="#b45309", zone_pill="CONFLICTS", zone_pill_fill="#fffbeb")
    d.add_node("c_src", 38, 96, 172, 92, "Conflicting\nChunks", subtitle="Source A != Source B", kind="chunkStack", stack_count=4, back_fill="#ffffff", front_count=2, palette=PAL_GUARD, font_size=14.5)
    d.add_node("c_pol", 274, 96, 170, 92, "Resolution\nPolicy?", kind="rhombus", palette=PAL_STORAGE, font_size=14.5)
    d.add_node("c1", 514, 78, 134, 54, "1. Acknowledge", subtitle="Cite A vs B", kind="note", palette=PAL_NOTE, font_size=13)
    d.add_node("c2", 666, 78, 138, 54, "2. Prioritize", subtitle="Newest Filing", kind="process", palette=PAL_DATA, font_size=13)
    d.add_node("c3", 822, 78, 122, 54, "3. Clarify", subtitle="Ask User", kind="ellipse", palette=PAL_COMPUTE, font_size=13)
    d.add_mono(514, 152, 424, 48, "never average conflicting values in prose;<br>expose discrepancy or metadata authority", align="left", size=12, color="#881337")

    d.add_edge("c_src", "c_pol", label="Detect")
    d.add_edge("c_pol", "c1", ex=1.0, ey=0.5, nx=0.0, ny=0.5, points=[(476, 142), (476, 105)], label="Policy")

    # Lane B: Math Tool Delegation
    d.add_pool("p_math", 20, 238, 940, 182, "Path B · Delegate Arithmetic & Consistency Checks Outside LLM Weights", stroke="#047857", zone_pill="TOOL MATH", zone_pill_fill="#ecfdf5")
    d.add_node("m_q", 36, 294, 134, 78, "Numeric\nQuestion", subtitle="Sum / Share %", kind="ellipse", palette=PAL_DOC, font_size=14.5)
    d.add_node("m_plan", 224, 292, 154, 82, "Emit Code /\nSQL Plan", subtitle="No Mental Math", kind="manualInput", palette=PAL_PERIWINKLE, font_size=14.5)
    d.add_node("m_exec", 442, 292, 154, 82, "Sandbox\nExecution", subtitle="Exact Arithmetic", kind="process", palette=PAL_DATA, font_size=14.5)
    d.add_node("m_chk", 666, 286, 136, 94, "1.5M/10k\n== Avg?", kind="rhombus", palette=PAL_STORAGE, font_size=14)
    d.add_node("m_ok", 856, 296, 86, 74, "Exact\nValue", kind="ellipse", palette=PAL_DATA, font_size=14)

    d.add_badge(184, 274, 1)
    d.add_badge(400, 274, 2)
    d.add_badge(622, 274, 3)

    d.add_edge("m_q", "m_plan")
    d.add_edge("m_plan", "m_exec", label="Run")
    d.add_edge("m_exec", "m_chk", label="Verify")
    d.add_edge("m_chk", "m_ok", label="OK")
    return d


def build_06_evaluation_taxonomy() -> DiagramBuilder:
    d = DiagramBuilder("06-evaluation-taxonomy", "rag-eval-06", "Separated Evaluation & Failure Taxonomy", 960, 410)
    d.add_title("Decoupled Evaluation — Separate Retrieval vs. Generation Metrics & [A..D] Buckets")

    d.add_node("set", 22, 162, 138, 92, "Golden\nEval Set", kind="docStack", stack_count=4, palette=PAL_DOC, font_size=15)

    d.add_pool("p_ret", 218, 48, 720, 148, "1. Retrieval Evaluation (Index & Ranking Quality)", stroke="#002fa7", zone_pill="RETRIEVAL", zone_pill_fill="#eef2ff")
    d.add_node("r_m", 238, 96, 214, 78, "P@K · R@K · MRR\nNDCG · MAP", kind="manualInput", palette=PAL_PERIWINKLE, font_size=14)
    d.add_node("r_e", 506, 96, 206, 78, "Buckets [A / B]", subtitle="Miss / Period Drift", kind="rect", palette=PAL_GUARD, dashed=True, badge="A/B", font_size=14.5)
    d.add_node("r_g", 756, 100, 162, 70, "Index Gate", kind="ellipse", palette=PAL_DATA, font_size=15)

    d.add_pool("p_gen", 218, 222, 720, 148, "2. Generation Evaluation (Faithfulness & Grounded Synthesis)", stroke="#6d28d9", zone_pill="GENERATION", zone_pill_fill="#f5f3ff")
    d.add_node("g_m", 238, 270, 214, 78, "Faithfulness\n& Answer Rel.", kind="manualInput", palette=PAL_LLM, font_size=14.5)
    d.add_node("g_e", 506, 270, 206, 78, "Buckets [C / D]", subtitle="Math / Over-Refusal", kind="rect", palette=PAL_GUARD, dashed=True, badge="C/D", font_size=14.5)
    d.add_node("g_g", 756, 274, 162, 70, "Release Gate", kind="ellipse", palette=PAL_DATA, font_size=15)

    d.add_edge("set", "r_m", ex=1.0, ey=0.35, nx=0.0, ny=0.5, points=[(188, 194), (188, 135)])
    d.add_edge("set", "g_m", ex=1.0, ey=0.65, nx=0.0, ny=0.5, points=[(188, 222), (188, 309)])
    d.add_edge("r_m", "r_e")
    d.add_edge("r_e", "r_g")
    d.add_edge("g_m", "g_e")
    d.add_edge("g_e", "g_g")
    d.add_mono(24, 382, 912, 22, "isolate [A/B] retrieval misses BEFORE tuning prompts or attributing errors to [C/D] generator behavior", size=12.5, color="#166534")
    return d


def build_06b_eval_ray() -> DiagramBuilder:
    d = DiagramBuilder("06b-eval-online-vs-batch-ray", "rag-eval-ray-06b", "Offline RAG Evaluation Pipeline with Ray Data", 980, 480)
    d.add_title("RAG Evaluation Pipeline with Batch Inference — Ray Data CPU & Ray Data LLM")

    d.add_node("csv_in", 20, 94, 114, 68, "CSV Eval\n64 Req", kind="rect", palette=PAL_DOC, flat_rect=True, font_size=13.5)

    d.add_pool("p_ray", 156, 46, 484, 162, "Ray Data · Batch Retrieval & Prompt Render", stroke="#047857", zone_pill="RAY DATA", zone_pill_fill="#ecfdf5")
    d.add_node("emb", 174, 92, 118, 78, "Embed\nModel", kind="manualInput", palette=PAL_PERIWINKLE, font_size=13.5)
    d.add_node("chr", 316, 84, 96, 94, "Chroma", kind="cylinder", palette=PAL_PERIWINKLE, font_size=14)
    d.add_node("prm", 434, 94, 92, 74, "Prompt\nTmpl", kind="document", palette=PAL_STORAGE, font_size=13)
    d.add_node("rnd", 542, 94, 84, 74, "64\nPrompts", kind="process", palette=PAL_DOC, font_size=12.5)

    d.add_pool("p_llm", 656, 46, 174, 162, "Ray Data LLM", stroke="#002fa7", align="center")
    d.add_node("lbatch", 672, 94, 142, 76, "LLM Batch\nJudge", kind="rect", palette=PAL_COMPUTE, icon="llm", flat_rect=False, font_size=14)

    d.add_node("res", 846, 98, 56, 66, "64\nAns", kind="ellipse", palette=PAL_DATA, font_size=13)
    d.add_node("csv_out", 914, 96, 52, 70, "CSV\nOut", kind="rect", palette=PAL_STORAGE, flat_rect=True, font_size=13)

    d.add_edge("csv_in", "emb")
    d.add_edge("emb", "chr")
    d.add_edge("chr", "prm")
    d.add_edge("prm", "rnd")
    d.add_edge("rnd", "lbatch")
    d.add_edge("lbatch", "res")
    d.add_edge("res", "csv_out")

    d.add_drop_arrow(378, 218, w=28, h=36, fill="#ffffff", stroke="#047857")
    d.add_drop_arrow(728, 218, w=28, h=36, fill="#ffffff", stroke="#002fa7")

    d.add_pool("p_cpu", 156, 266, 484, 184, "CPU Worker Pool (Parse · Retrieve · Recall@K)", stroke="#047857", fill="#f8fcf8", zone_pill="CPU WORKERS", zone_pill_fill="#ecfdf5")
    d.add_node("c1", 178, 320, 200, 102, "CPU Worker #1", subtitle="Recall@K & MRR", kind="rect", palette=PAL_DATA, icon="cpu", spec_chip="stateless", font_size=14.5)
    d.add_node("cn", 418, 320, 200, 102, "CPU Worker #M", subtitle="Span Audit", kind="rect", palette=PAL_DATA, icon="eval", spec_chip="parquet", font_size=14.5)

    d.add_pool("p_gpu", 656, 266, 310, 184, "GPU Worker Pool (Judge)", stroke="#002fa7", fill="#f6f9fe", zone_pill="GPU ACTORS", zone_pill_fill="#eef2ff")
    d.add_node("g1", 674, 320, 130, 102, "GPU #1", subtitle="Faithful", kind="rect", palette=PAL_COMPUTE, icon="gpu", spec_chip="batch=32", font_size=14)
    d.add_node("gn", 820, 320, 130, 102, "GPU #N", subtitle="Calibrate", kind="rect", palette=PAL_COMPUTE, icon="gpu", spec_chip="vLLM", font_size=14)
    return d


def build_06c_rag_triad() -> DiagramBuilder:
    d = DiagramBuilder("06c-rag-triad-metrics", "rag-triad-06c", "RAG Triad Metrics & IR Evaluation", 960, 400)
    d.add_title("The RAG Triad & Judge Calibration — Diagnosing Retrieval vs. Hallucination")

    d.add_node("uq", 220, 54, 198, 76, "User Query", subtitle="Intent + Qualifiers", kind="ellipse", palette=PAL_DOC, font_size=15)
    d.add_node("ctx", 24, 268, 212, 92, "Retrieved Context", subtitle="R@K · P@K · NDCG", kind="chunkStack", stack_count=5, back_fill="#ffffff", front_count=3, palette=PAL_AMBER_STACK, font_size=14.5)
    d.add_node("ans", 398, 268, 212, 92, "Generated Answer", subtitle="Claims + Spans", kind="document", palette=PAL_DATA, font_size=14.5)

    d.add_edge("uq", "ctx", ex=0.25, ey=1.0, nx=0.5, ny=0.0, points=[(270, 166), (130, 166)], start_arrow="classic", end_arrow="classic", color="#002fa7", label="Context Relevance", offset=(-30, 0))
    d.add_edge("ctx", "ans", label="Faithfulness\n(Groundedness)", color="#047857", bold=True, offset=(0, 0))
    d.add_edge("ans", "uq", ex=0.5, ey=0.0, nx=0.75, ny=1.0, points=[(504, 166), (368, 166)], color="#6d28d9", label="Answer Relevance", offset=(36, 0))

    d.add_pool("p_ir", 654, 54, 284, 306, "Judge & Calibration", stroke="#b45309", fill="#fffdf6", align="left", zone_pill="BENCHMARK", zone_pill_fill="#fffbeb")
    d.add_node("ir1", 680, 106, 232, 66, "MRR / MAP Ranking", subtitle="1 / rank across Q", kind="process", palette=PAL_STORAGE, font_size=14.5)
    d.add_node("ir2", 680, 190, 232, 72, "LLM-as-a-Judge Bias", subtitle="Guard Length / Position Bias", kind="note", palette=PAL_NOTE, font_size=13.5)
    d.add_node("ir3", 680, 280, 232, 60, "Golden Human Audit", subtitle="Calibrate Automated Scores", kind="ellipse", palette=PAL_DATA, font_size=13.5)
    return d


def build_07_browser_lifecycle() -> DiagramBuilder:
    d = DiagramBuilder("07-browser-execution-lifecycle", "rag-browser-07", "Browser RAG Worker & Epoch Execution Contract", 960, 400)
    d.add_title("Browser RAG Runtime — Worker Isolation, Opt-In BM25 & Stale-Write Epoch Lock")

    d.add_node("pdf", 22, 152, 134, 84, "Local PDF /\nDemo PDF", kind="docStack", stack_count=3, palette=PAL_DOC, font_size=14.5)
    d.add_node("pw", 204, 152, 150, 84, "PDF.js Worker", subtitle="UTF-16 Spans", kind="process", palette=PAL_DATA, font_size=14.5)
    d.add_node("idb", 398, 140, 138, 108, "Browser\nStore", subtitle="IndexedDB", kind="cylinder", palette=PAL_PERIWINKLE, font_size=15)

    d.add_node("wgpu", 588, 64, 174, 80, "WebGPU\nMiniLM", subtitle="Dense Vectors", kind="manualInput", palette=PAL_PERIWINKLE, font_size=14.5)
    d.add_node("bm25", 588, 240, 174, 80, "Pure-JS BM25", subtitle="Zero WebGPU Mode", kind="manualInput", palette=PAL_DATA, font_size=14.5)

    d.add_node("epoch", 810, 148, 126, 94, "Epoch\nUI Lock", kind="rhombus", palette=PAL_STORAGE, font_size=14.5)

    d.add_badge(164, 134, 1)
    d.add_badge(360, 134, 2)
    d.add_badge(550, 44, 3)

    d.add_edge("pdf", "pw")
    d.add_edge("pw", "idb")
    d.add_edge("idb", "wgpu", ex=1.0, ey=0.35, nx=0.0, ny=0.5, points=[(560, 178), (560, 104)], label="Dense")
    d.add_edge("idb", "bm25", ex=1.0, ey=0.65, nx=0.0, ny=0.5, points=[(560, 210), (560, 280)], label="Opt-In")
    d.add_edge("wgpu", "epoch", ex=1.0, ey=0.5, nx=0.5, ny=0.0, points=[(873, 104)])
    d.add_edge("bm25", "epoch", ex=1.0, ey=0.5, nx=0.5, ny=1.0, points=[(873, 280)])
    d.add_mono(24, 362, 912, 24, "BM25 lexical preview is opt-in and never acts as a silent fallback for failed WebGPU dense indexing", size=12.5, color="#881337")
    return d


def build_08_source_bound_startup() -> DiagramBuilder:
    d = DiagramBuilder("08-source-bound-startup", "rag-startup-08", "Source-Bound Startup Closure & Port Bind", 960, 380)
    d.add_title("Source-Bound Startup — Cryptographic Hash Closure Before Binding Server Port")

    d.add_header(22, 54, 140, "Artifact Inputs")
    d.add_header(214, 54, 162, "SHA-256 Closure")
    d.add_header(428, 54, 158, "Integrity Gate")
    d.add_header(646, 54, 134, "Snapshot")

    d.add_node("arts", 22, 98, 140, 88, "Manifest &\nChunks", kind="docStack", stack_count=4, palette=PAL_DOC, font_size=14.5)
    d.add_node("hash", 214, 100, 162, 84, "Byte Match", subtitle="Pinned SHA-256", kind="process", palette=PAL_STORAGE, font_size=14.5)
    d.add_node("gate", 428, 94, 158, 96, "No Links\nDangling?", kind="rhombus", palette=PAL_COMPUTE, font_size=14.5)
    d.add_node("reg", 644, 88, 138, 108, "Corpus\nRegistry", kind="cylinder", palette=PAL_PERIWINKLE, font_size=15)
    d.add_node("ready", 818, 102, 118, 80, "Bind\n/readyz", kind="ellipse", palette=PAL_DATA, font_size=15)

    d.add_node("fail", 420, 260, 174, 74, "Abort Startup", subtitle="Fail Closed", kind="ellipse", palette=PAL_GUARD, font_size=15)

    d.add_badge(174, 80, 1)
    d.add_badge(390, 80, 2)
    d.add_badge(604, 80, 3)

    d.add_edge("arts", "hash")
    d.add_edge("hash", "gate")
    d.add_edge("gate", "reg", label="Clean")
    d.add_edge("reg", "ready")
    d.add_edge("gate", "fail", ex=0.5, ey=1.0, nx=0.5, ny=0.0, color="#dc2626", dashed=True, label="Mismatch")
    d.add_mono(24, 348, 370, 22, "optional statement snapshot may remain disabled cleanly", align="left", size=12, color="#166534")
    return d


def build_08b_multihop_decomposition() -> DiagramBuilder:
    d = DiagramBuilder("08b-multihop-decomposition-loop", "rag-multihop-08b", "Multi-Hop Query Decomposition Over Pinned Corpus", 980, 420)
    d.add_title("Multi-Hop Reasoning — Query Decomposition, Independent Sub-Queries & Hop Synthesis")

    d.add_node("q", 22, 152, 140, 80, "Multi-Hop\nQuestion", kind="ellipse", palette=PAL_DOC, font_size=14.5)
    d.add_node("dec", 206, 148, 162, 88, "Query\nDecomposer", subtitle="Break Sub-Hops", kind="manualInput", palette=PAL_PERIWINKLE, font_size=14.5)

    d.add_node("q1", 428, 70, 178, 72, "Sub-Query q1", subtitle="Fetch Metric A Row", kind="process", palette=PAL_COMPUTE, font_size=14)
    d.add_node("q2", 428, 232, 178, 72, "Sub-Query q2", subtitle="Fetch Period B Cap", kind="process", palette=PAL_DATA, font_size=14)

    d.add_node("idx", 640, 134, 126, 114, "Pinned\nCorpus", kind="cylinder", palette=PAL_PERIWINKLE, font_size=14.5)
    d.add_node("chk", 834, 142, 124, 98, "All Hops\nFound?", kind="rhombus", palette=PAL_STORAGE, font_size=14)

    d.add_node("ok", 796, 300, 162, 74, "Synthesized\nCited Reply", kind="ellipse", palette=PAL_DATA, font_size=14.5)
    d.add_node("ref", 448, 330, 210, 64, "Missing-Hop Refusal", subtitle="Abstain Without Guess", kind="rect", palette=PAL_GUARD, dashed=True, font_size=14)

    d.add_badge(172, 128, 1)
    d.add_badge(386, 56, 2)
    d.add_badge(612, 56, 3)

    d.add_edge("q", "dec")
    d.add_edge("dec", "q1", ex=1.0, ey=0.35, nx=0.0, ny=0.5, points=[(396, 178), (396, 106)])
    d.add_edge("dec", "q2", ex=1.0, ey=0.65, nx=0.0, ny=0.5, points=[(396, 206), (396, 268)])
    d.add_edge("q1", "idx", ex=1.0, ey=0.5, nx=0.0, ny=0.35, points=[(624, 106), (624, 174)])
    d.add_edge("q2", "idx", ex=1.0, ey=0.5, nx=0.0, ny=0.65, points=[(624, 268), (624, 208)])
    d.add_edge("idx", "chk", label="Hits")
    d.add_edge("chk", "ok", ex=0.5, ey=1.0, nx=0.6, ny=0.0, label="Complete")
    d.add_edge("chk", "ref", ex=0.25, ey=1.0, nx=1.0, ny=0.5, points=[(865, 276), (700, 276), (700, 362)], color="#dc2626", dashed=True, label="Gap in Hop 2", offset=(-20, -10))
    return d


def build_09_structured_data_rag() -> DiagramBuilder:
    d = DiagramBuilder("09-structured-data-rag", "rag-structured-09", "Structured Data RAG — Metadata, Table & SQL Routing", 960, 420)
    d.add_title("Structured Data RAG — Separating Semantic Lookup from Sandboxed SQL / Table Tools")

    d.add_node("q", 22, 174, 120, 72, "Query", kind="ellipse", palette=PAL_DOC, font_size=15.5)
    d.add_node("r", 198, 164, 142, 92, "Intent\nRouter", kind="rhombus", palette=PAL_COMPUTE, font_size=15)

    d.add_node("l1", 434, 58, 184, 80, "Vector Search", subtitle="Narrative Prose", kind="cylinder", palette=PAL_PERIWINKLE, font_size=14.5)
    d.add_node("l2", 434, 170, 184, 80, "Metadata + Row", subtitle="Serialized Key: Val", kind="manualInput", palette=PAL_DATA, font_size=14.5)
    d.add_node("l3", 434, 282, 184, 80, "Table / SQL Tool", subtitle="Live DB / pandas", kind="process", palette=PAL_STORAGE, font_size=14.5)

    d.add_node("aud", 682, 170, 128, 82, "Unit ($M)\nAudit", kind="trapezoid", palette=PAL_LLM, font_size=14.5)
    d.add_node("ans", 840, 174, 98, 72, "Cited\nReply", kind="ellipse", palette=PAL_DATA, font_size=15)

    d.add_badge(156, 152, 1)
    d.add_badge(386, 46, 2)
    d.add_badge(640, 152, 3)

    d.add_edge("q", "r")
    d.add_edge("r", "l1", ex=1.0, ey=0.25, nx=0.0, ny=0.5, points=[(382, 187), (382, 98)], label="Prose")
    d.add_edge("r", "l2", label="Filter")
    d.add_edge("r", "l3", ex=1.0, ey=0.75, nx=0.0, ny=0.5, points=[(382, 233), (382, 322)], label="Numeric")

    d.add_edge("l1", "aud", ex=1.0, ey=0.5, nx=0.0, ny=0.25, points=[(648, 98), (648, 190)])
    d.add_edge("l2", "aud")
    d.add_edge("l3", "aud", ex=1.0, ey=0.5, nx=0.0, ny=0.75, points=[(648, 322), (648, 230)])
    d.add_edge("aud", "ans")
    d.add_mono(24, 384, 912, 24, "data-to-text serialization + WHERE date >= '2024-01-01' preserves exact lookup rows without prose guesswork", size=12.5, color="#166534")
    return d


def build_09b_text_to_sql_loop() -> DiagramBuilder:
    d = DiagramBuilder("09b-text-to-sql-tool-loop", "rag-sql-09b", "Deterministic Text-to-SQL & Sandbox Tool Loop", 960, 400)
    d.add_title("Programmatic Tool Loop — Schema Grounding, Sandboxed Query & Arithmetic Check")

    d.add_node("q", 22, 114, 134, 76, "Numeric\nQuery", kind="ellipse", palette=PAL_DOC, font_size=15)
    d.add_node("sch", 214, 110, 168, 84, "Schema Prompt", subtitle="Tables + Units", kind="document", palette=PAL_STORAGE, font_size=14.5)
    d.add_node("gen", 442, 102, 166, 98, "SQL / Python", subtitle="Plan Tool Call", kind="rect", palette=PAL_LLM, icon="terminal", spec_chip="ast_safe", font_size=15)
    d.add_node("box", 666, 110, 162, 84, "Sandbox Exec", subtitle="Read-Only DB", kind="process", palette=PAL_DATA, font_size=14.5)

    d.add_node("aud", 442, 266, 164, 94, "Unit & Sign\nCheck?", subtitle="$M vs $B", kind="rhombus", palette=PAL_COMPUTE, font_size=14.5)
    d.add_node("ans", 736, 276, 184, 74, "Grounded Result", kind="ellipse", palette=PAL_DATA, font_size=15)

    d.add_badge(172, 92, 1)
    d.add_badge(396, 92, 2)
    d.add_badge(624, 92, 3)

    d.add_edge("q", "sch")
    d.add_edge("sch", "gen")
    d.add_edge("gen", "box", label="Run")
    d.add_edge("box", "aud", ex=0.5, ey=1.0, nx=1.0, ny=0.35, points=[(747, 234), (656, 234), (656, 298)], label="Rows", offset=(26, -12))
    d.add_edge("aud", "ans", label="Valid")
    d.add_edge("aud", "gen", ex=0.0, ey=0.5, nx=0.5, ny=1.0, points=[(360, 313), (360, 236), (525, 236)], color="#dc2626", dashed=True, label="Repair Error", offset=(-30, -10))
    return d


def build_10a_heterogeneous_ingestion_ray() -> DiagramBuilder:
    d = DiagramBuilder("10a-heterogeneous-ingestion-ray", "rag-ingest-ray-10a", "Heterogeneous Distributed Ingestion with Ray Data", 980, 480)
    d.add_title("Scalable RAG Ingestion — Ray Data Streaming CPU Split, GPU Embed & Parquet Decouple")

    d.add_pool("pool_top", 20, 46, 940, 162, "Ray Data Streaming Pipeline (Zero Idle GPUs Waiting on PDF Parse)", stroke="#047857", zone_pill="STREAMING DAG", zone_pill_fill="#ecfdf5")
    d.add_node("repo", 36, 100, 108, 74, "Data Repo\n(S3)", kind="cloud", palette=PAL_DOC, font_size=14)
    d.add_node("ext", 178, 98, 120, 78, "Pages", kind="docStack", stack_count=4, palette=PAL_DOC, font_size=14.5)
    d.add_node("chk", 332, 98, 124, 78, "Chunks", kind="chunkStack", stack_count=5, back_fill="#ffffff", front_count=3, palette=PAL_AMBER_STACK, font_size=14.5)
    d.add_node("emb", 514, 96, 148, 82, "GPU Actor\nEmbedder", kind="manualInput", palette=PAL_PERIWINKLE, font_size=14)
    d.add_node("pq", 706, 100, 114, 74, "Parquet", subtitle="Decoupled", kind="document", palette=PAL_STORAGE, font_size=14)
    d.add_node("vdb", 848, 88, 94, 98, "Chroma\n/ DB", kind="cylinder", palette=PAL_PERIWINKLE, font_size=14.5)

    d.add_edge("repo", "ext")
    d.add_edge("ext", "chk")
    d.add_edge("chk", "emb", label="Arrow")
    d.add_edge("emb", "pq")
    d.add_edge("pq", "vdb")

    d.add_drop_arrow(242, 220, w=28, h=36, fill="#ffffff", stroke="#047857")
    d.add_drop_arrow(584, 220, w=28, h=36, fill="#ffffff", stroke="#002fa7")

    d.add_pool("pool_cpu", 20, 266, 444, 188, "CPU Worker Pool (Parse + Recursive Chunk)", stroke="#047857", fill="#f8fcf8", zone_pill="CPU WORKERS", zone_pill_fill="#ecfdf5")
    d.add_node("cpu1", 40, 322, 188, 104, "CPU Worker #1", subtitle="PyMuPDF + Split", kind="rect", palette=PAL_DATA, icon="cpu", spec_chip="stateless", font_size=14.5)
    d.add_node("cpun", 256, 322, 188, 104, "CPU Worker #M", subtitle="Auto-Scaled", kind="rect", palette=PAL_DATA, icon="cpu", spec_chip="concurrency=8", font_size=14.5)

    d.add_pool("pool_gpu", 492, 266, 468, 188, "GPU Worker Pool (Stateful Model Actors)", stroke="#002fa7", fill="#f6f9fe", zone_pill="GPU ACTORS", zone_pill_fill="#eef2ff")
    d.add_node("gpu1", 514, 322, 198, 104, "GPU Worker #1", subtitle="Model Pinned Once", kind="rect", palette=PAL_COMPUTE, icon="gpu", spec_chip="batch=64", font_size=14.5)
    d.add_node("gpun", 738, 322, 198, 104, "GPU Worker #N", subtitle="Zero Reload I/O", kind="rect", palette=PAL_COMPUTE, icon="gpu", spec_chip="actors=4", font_size=14.5)
    return d


def build_10b_serving_prefix_cache() -> DiagramBuilder:
    d = DiagramBuilder("10b-serving-prefix-multilevel-cache", "rag-serving-cache-10b", "Prefix-Affinity Routing & Multi-Level Cache", 980, 460)
    d.add_title("Scalable Serving — Prefix-Cache Affinity Routing & Multi-Level Qualifier Cache")

    d.add_node("q", 22, 126, 108, 72, "Query", kind="ellipse", palette=PAL_DOC, font_size=15)
    d.add_node("lookup", 172, 114, 134, 96, "Cache\nHit?", kind="rhombus", palette=PAL_STORAGE, font_size=15)
    d.add_node("router", 362, 118, 156, 88, "PrefixAffinity\nRouter", kind="manualInput", palette=PAL_PERIWINKLE, font_size=14)

    d.add_pool("pool_rep", 564, 68, 242, 184, "vLLM Replicas", stroke="#002fa7", fill="#f6f9fe", zone_pill="AFFINITY", zone_pill_fill="#eef2ff")
    d.add_node("r1", 584, 110, 202, 60, "Replica #1 (KV)", kind="rect", palette=PAL_COMPUTE, icon="llm", font_size=14.5)
    d.add_node("rn", 584, 182, 202, 60, "Replica #N (TTFT)", kind="rect", palette=PAL_DATA, icon="cache", font_size=14.5)

    d.add_node("out", 844, 126, 114, 72, "Reply", kind="ellipse", palette=PAL_DATA, font_size=15)

    d.add_pool("pool_cache", 22, 294, 936, 140, "L1-L3 Cache Tiers & Data-Version Invalidation", stroke="#b45309", fill="#fffdf6", align="left", zone_pill="CACHE TIERS", zone_pill_fill="#fffbeb")
    d.add_node("l1", 40, 344, 186, 68, "L1 Embed", subtitle="Exact SHA-256", kind="cylinder", palette=PAL_PERIWINKLE, font_size=14)
    d.add_node("l2", 260, 344, 198, 68, "L2 Semantic", subtitle=">=0.96 + Qualifiers", kind="cylinder", palette=PAL_STORAGE, font_size=14)
    d.add_node("l3", 492, 344, 196, 68, "L3 KV Cache", subtitle="Shared System Prefix", kind="cylinder", palette=PAL_PERIWINKLE, font_size=14)
    d.add_node("inv", 748, 344, 190, 68, "Invalidate", subtitle="Version Key + Webhook", kind="process", palette=PAL_GUARD, font_size=14)

    d.add_edge("q", "lookup")
    d.add_edge("lookup", "router", label="Miss")
    d.add_edge("lookup", "out", ex=0.5, ey=0.0, nx=0.5, ny=0.0, points=[(239, 48), (901, 48)], color="#047857", label="Fast Hit", offset=(-100, 0))
    d.add_edge("router", "r1", ex=1.0, ey=0.5, nx=0.0, ny=0.5, label="Pin")
    d.add_edge("r1", "out", ex=1.0, ey=0.5, nx=0.0, ny=0.4, points=[(822, 140), (822, 155)])

    d.add_edge("l1", "lookup", ex=0.5, ey=0.0, nx=0.35, ny=1.0, points=[(133, 250), (219, 250)], dashed=True, label="Read")
    d.add_edge("l2", "lookup", ex=0.5, ey=0.0, nx=0.65, ny=1.0, points=[(359, 250), (259, 250)], dashed=True, label="Scope")
    d.add_edge("l3", "rn", ex=0.5, ey=0.0, nx=0.5, ny=1.0, points=[(590, 272), (685, 272)], dashed=True, label="Reuse", offset=(0, 0))
    d.add_edge("inv", "l3", ex=0.0, ey=0.5, nx=1.0, ny=0.5, color="#dc2626", dashed=True, label="Purge", offset=(0, 0))
    return d


def build_10c_speculative_vectordb_matrix() -> DiagramBuilder:
    d = DiagramBuilder("10c-ngram-speculative-and-vectordb-matrix", "rag-spec-vdb-10c", "N-Gram Speculative Decoding & Vector DB Matrix", 980, 440)
    d.add_title("Serving Speedup & Store Selection — N-Gram Speculative Loop & Vector DB Tradeoffs")

    # Top Lane: N-Gram Speculative Decoding
    d.add_pool("p_spec", 20, 46, 940, 156, "N-Gram Speculative Decoding (High Acceptance on Templated RAG)", stroke="#002fa7", zone_pill="SPECULATIVE", zone_pill_fill="#eef2ff")
    d.add_node("s_prm", 38, 96, 156, 78, "Prefix + RAG\nContext", kind="chunkStack", stack_count=3, back_fill="#ffffff", front_count=2, palette=PAL_AMBER_STACK, font_size=14)
    d.add_node("s_drf", 242, 96, 174, 78, "N-Gram Drafter", subtitle="k = 2..4 Look-Ahead", kind="trapezoid", palette=PAL_PERIWINKLE, font_size=14)
    d.add_node("s_ver", 472, 90, 158, 90, "Target Model\nSingle Pass?", kind="rhombus", palette=PAL_STORAGE, font_size=14)
    d.add_node("s_acc", 698, 96, 240, 78, "Accept Match / Fallback", subtitle="Near-Greedy -> High Speedup", kind="ellipse", palette=PAL_DATA, font_size=14)

    d.add_badge(204, 78, 1)
    d.add_badge(430, 78, 2)
    d.add_badge(652, 78, 3)

    d.add_edge("s_prm", "s_drf")
    d.add_edge("s_drf", "s_ver", label="Draft")
    d.add_edge("s_ver", "s_acc", label="Verify")

    # Bottom Lane: 6-Store Production Vector DB Matrix
    d.add_pool("p_vdb", 20, 224, 940, 198, "Production Vector Database Tradeoff Matrix", stroke="#047857", zone_pill="VECTOR DBS", zone_pill_fill="#ecfdf5")
    dbs = [
        ("v1", "Pinecone", "Managed SaaS · Serverless", PAL_PERIWINKLE, "cloud"),
        ("v2", "Weaviate", "Native Hybrid BM25 + Vec", PAL_DATA, "vector"),
        ("v3", "Milvus", "Billion-Scale Enterprise", PAL_COMPUTE, "db"),
        ("v4", "Qdrant", "Rust · Strong Filters", PAL_STORAGE, "filter"),
        ("v5", "Chroma", "Local-First + Native FTS", PAL_DATA, "db"),
        ("v6", "pgvector", "Reuse Existing Postgres", PAL_LLM, "table"),
    ]
    for idx, (vid, name, sub, pal, ico) in enumerate(dbs):
        col = idx % 3
        row = idx // 3
        vx = 40 + col * 308
        vy = 266 + row * 74
        d.add_node(vid, vx, vy, 286, 62, name, subtitle=sub, kind="rect", palette=pal, icon=ico, font_size=14.5)
    return d


ALL_BUILDERS = [
    build_00_rag_vs_ft,
    build_01_rag_architecture,
    build_01b_two_lifecycles,
    build_01c_quickstart_e2e,
    build_02_contract_api_flow,
    build_03_ranking_vs_threshold,
    build_03b_hybrid_rerank,
    build_03c_query_transform_hyde,
    build_03d_biencoder_crossencoder,
    build_03e_embedding_finetuning,
    build_03f_reranking_paradigms,
    build_04_utf16_chunking,
    build_04b_chunking_comparison,
    build_04c_metadata_parent_child,
    build_04d_ocr_table_dual_index,
    build_05_prompt_budget_verifier,
    build_05b_lost_in_middle,
    build_05c_grounding_selfcheck,
    build_05d_contradiction_math_verification,
    build_06_evaluation_taxonomy,
    build_06b_eval_ray,
    build_06c_rag_triad,
    build_07_browser_lifecycle,
    build_08_source_bound_startup,
    build_08b_multihop_decomposition,
    build_09_structured_data_rag,
    build_09b_text_to_sql_loop,
    build_10a_heterogeneous_ingestion_ray,
    build_10b_serving_prefix_cache,
    build_10c_speculative_vectordb_matrix,
]


def main() -> None:
    assert len(ALL_BUILDERS) == 30, f"Expected 30 Anyscale RAG builders, got {len(ALL_BUILDERS)}"
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    stems: list[str] = []
    for builder_fn in ALL_BUILDERS:
        diagram = builder_fn()
        assert diagram.stem != "04-evidence-to-calculation", "Never overwrite legacy 04-evidence-to-calculation"
        xml_text = diagram.to_xml()
        ET.fromstring(xml_text)
        out_drawio = FIGURES_DIR / f"{diagram.stem}.drawio"
        with out_drawio.open("w", encoding="utf-8", newline="\n") as fh:
            fh.write(xml_text)
        stems.append(diagram.stem)
        print(f"Wrote {out_drawio.relative_to(REPO_ROOT)}")

    sys.path.insert(0, str(REPO_ROOT / "scripts"))
    import render_drawio_svg as compiler

    outputs, errors = compiler.compile_directory(
        FIGURES_DIR,
        names=stems,
        embed_font=True,
        check=True,
    )
    for out_path in outputs:
        print(f"Compiled {out_path.relative_to(REPO_ROOT)} ({out_path.stat().st_size} B)")
    if errors:
        for err in errors:
            print(f"CHECK FAIL: {err}", file=sys.stderr)
        sys.exit(1)
    print(f"CHECK PASS: {len(outputs)} diagram(s) verified clean.")


if __name__ == "__main__":
    main()
