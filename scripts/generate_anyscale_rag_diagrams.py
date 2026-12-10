"""Generate all 24 Kunling Geng / Anyscale semantic RAG Draw.io v4 diagrams.

Follows the Phase 6 focused white-paper Anyscale grammar:
  - Compact readable canvases (880-960px wide, canvasBorder=0 borderless)
  - 5-8 semantic shapes per panel with 15-16px bold primary titles and
    12.5-13px muted subtitles (<span style="font-size:13px;color:#475569">)
  - 14px floating stage headers above shapes; 12-13px bare cutout edge labels
  - Soft Anyscale + Clear-Paper semantic pastels & crisp 1.7-1.8px strokes
  - 4-sheet docStack + 5-card chunkStack, cloud, hexagon, cylinder3, process,
    ellipse, rhombus, dashed Ray pools, and hollow blockArrow drop arrows.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from html import escape
from pathlib import Path
import sys
import xml.etree.ElementTree as ET

REPO_ROOT = Path(__file__).resolve().parents[1]
FIGURES_DIR = REPO_ROOT / "figures"

# Soft Anyscale + Clear-Paper v5 semantic palette (fill, stroke, ink)
PAL_COMPUTE = ("#dae8fc", "#002fa7", "#0F172A")
PAL_DATA = ("#d5e8d4", "#047857", "#0F172A")
PAL_STORAGE = ("#fff2cc", "#b45309", "#0F172A")
PAL_LLM = ("#e1d5e7", "#6d28d9", "#0F172A")
PAL_GUARD = ("#fff1f2", "#dc2626", "#7F1D1D")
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
        size: int = 15,
        bold: bool = True,
        color: str = "#0F172A",
        cid: str | None = None,
    ) -> str:
        node_id = cid or self._next_id("txt")
        b_flag = ";fontStyle=1" if bold else ""
        self.cells.append(
            f'        <mxCell id="{node_id}" value="{escape(text)}" '
            f'style="text;html=1;align={align};verticalAlign=middle;fontSize={size}{b_flag};fontColor={color};" '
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
        font_size: float = 15.5,
        sub_size: float = 13.0,
        card_accent: str | None = None,
        accent_pos: str = "top",
        badge: str | None = None,
        icon: str | None = None,
        spec_chip: str | None = None,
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

        shape_styles = {
            "rect": "rounded=1;arcSize=10;",
            "cloud": "ellipse;shape=cloud;",
            "hexagon": "shape=hexagon;size=16;",
            "cylinder": "shape=cylinder3;size=13;",
            "document": "shape=document;size=0.15;",
            "docStack": f"shape=mxgraph.flowchart.multi-document;docStack=1;stackCount={stack_count or 4};",
            "chunkStack": f"rounded=1;arcSize=10;chunkStack=1;stackCount={stack_count or 5};",
            "process": "shape=process;size=11;",
            "ellipse": "ellipse;",
            "rhombus": "rhombus;",
        }
        base_shape = shape_styles[kind]
        dash = "dashed=1;dashPattern=6 4;" if dashed else ""
        v5_chrome = ""
        node_fill, node_stroke, node_sw = fill, stroke, "1.8"
        if kind == "rect":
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
        shadow_val = "1" if kind == "rect" else "0"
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
            f'<mxfile host="app.diagrams.net" modified="2026-12-10T05:00:00.000Z" agent="Spartina Forge" version="24.7.17">\n'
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
    d = DiagramBuilder("00-rag-vs-finetuning-longcontext", "rag-decision-00", "RAG vs Fine-Tuning vs Long Context", 940, 380)
    d.add_title("Architecture Selection — RAG vs. Fine-Tuning vs. Long-Context Prompting")

    d.add_node("q", 24, 162, 136, 78, "Domain\nNeed", kind="ellipse", palette=PAL_DOC, font_size=15.5)
    d.add_header(242, 42, 200, "Knowledge Strategy")
    d.add_header(510, 42, 180, "Primary Tradeoff")
    d.add_header(756, 42, 160, "Best Fit")

    d.add_node("r1_a", 236, 76, 212, 74, "RAG Pipeline", subtitle="Retrieve + Cite Spans", kind="hexagon", palette=PAL_COMPUTE, font_size=15.5)
    d.add_node("r1_b", 506, 76, 188, 74, "Live Updates", subtitle="Zero Weight Retrain", kind="process", palette=PAL_DATA, font_size=15)
    d.add_node("r1_c", 748, 76, 168, 74, "Auditable\nFacts", kind="ellipse", palette=PAL_DATA, font_size=15)

    d.add_node("r2_a", 236, 174, 212, 74, "Fine-Tuning", subtitle="LoRA / Weight Update", kind="rect", palette=PAL_LLM, font_size=15.5)
    d.add_node("r2_b", 506, 174, 188, 74, "Fixed Weights", subtitle="Stale After Cut", kind="process", palette=PAL_STORAGE, font_size=15)
    d.add_node("r2_c", 748, 174, 168, 74, "Style &\nJargon", kind="ellipse", palette=PAL_LLM, font_size=15)

    d.add_node("r3_a", 236, 272, 212, 74, "Long Context", subtitle="Stuff Whole Corpus", kind="document", palette=PAL_STORAGE, font_size=15.5)
    d.add_node("r3_b", 506, 272, 188, 74, "High Prefill Cost", subtitle="Middle Attention Loss", kind="process", palette=PAL_GUARD, dashed=True, font_size=15)
    d.add_node("r3_c", 748, 272, 168, 74, "Ad-Hoc\nSingle Doc", kind="ellipse", palette=PAL_NEUTRAL, font_size=15)

    d.add_edge("q", "r1_a", ex=1.0, ey=0.25, nx=0.0, ny=0.5, points=[(192, 182), (192, 113)])
    d.add_edge("q", "r2_a")
    d.add_edge("q", "r3_a", ex=1.0, ey=0.75, nx=0.0, ny=0.5, points=[(192, 220), (192, 309)])
    for prefix in ("r1", "r2", "r3"):
        d.add_edge(f"{prefix}_a", f"{prefix}_b")
        d.add_edge(f"{prefix}_b", f"{prefix}_c")
    return d


def build_01_rag_architecture() -> DiagramBuilder:
    d = DiagramBuilder("01-rag-anyscale-architecture", "rag-arch-01", "End-to-End Anyscale RAG & Verified Serving", 960, 456)
    d.add_title("Two-Phase RAG — Offline Ingestion, Shared Store & Guarded Serving")

    d.add_pool("pool_off", 20, 46, 686, 150, "Offline Ingestion Lifecycle", stroke="#047857", zone_pill="BUILD TIME", zone_pill_fill="#ecfdf5")
    d.add_node("repo", 36, 98, 108, 76, "Filings", subtitle="PDFs", kind="cloud", palette=PAL_DOC, font_size=15)
    d.add_node("pages", 180, 96, 126, 80, "Pages", kind="docStack", stack_count=4, palette=PAL_DOC, font_size=15)
    d.add_node("chunks", 344, 96, 128, 80, "Chunks", kind="chunkStack", stack_count=5, palette=PAL_DOC, font_size=15)
    d.add_node("embed_off", 516, 94, 168, 84, "Embed Model", subtitle="SHA-256 Lock", kind="hexagon", palette=PAL_COMPUTE, font_size=15)

    d.add_header(760, 92, 176, "Shared Vector Store")
    d.add_node("vstore", 772, 122, 152, 120, "Vector Store", subtitle="Index + Spans", kind="cylinder", palette=PAL_STORAGE, font_size=15.5)

    d.add_edge("repo", "pages")
    d.add_edge("pages", "chunks")
    d.add_edge("chunks", "embed_off")
    d.add_edge("embed_off", "vstore", ex=1.0, ey=0.5, nx=0.0, ny=0.35, points=[(736, 136), (736, 164)], label="Build")

    d.add_pool("pool_on", 20, 240, 686, 146, "Online Serving & Verification", stroke="#002fa7", zone_pill="REQUEST PATH", zone_pill_fill="#eef2ff")
    d.add_node("q_in", 36, 294, 110, 72, "Query", kind="ellipse", palette=PAL_DOC, font_size=15.5)
    d.add_node("embed_on", 178, 290, 140, 80, "Query\nEmbed", kind="hexagon", palette=PAL_COMPUTE, font_size=15)
    d.add_node("gate", 356, 284, 134, 92, "Gate\n>= 0.78", kind="rhombus", palette=PAL_STORAGE, font_size=15)
    d.add_node("llm", 542, 282, 150, 92, "LLM", subtitle="Cited Reply", kind="rect", palette=PAL_LLM, icon="llm", spec_chip="temp=0", font_size=15.5)

    d.add_node("resp_ok", 770, 286, 164, 70, "Cited Answer", kind="ellipse", palette=PAL_DATA, font_size=15.5)
    d.add_node("resp_ref", 770, 376, 164, 66, "Safe Refusal", subtitle="Insufficient", kind="ellipse", palette=PAL_GUARD, font_size=15)

    d.add_edge("q_in", "embed_on")
    d.add_edge("embed_on", "vstore", ex=0.5, ey=0.0, nx=0.0, ny=0.68, points=[(248, 218), (740, 218), (740, 204)], label="Cosine Search", offset=(-70, 0))
    d.add_edge("vstore", "gate", ex=0.5, ey=1.0, nx=0.5, ny=0.0, points=[(848, 260), (423, 260)], label="Top-K Chunks", offset=(-195, 0))
    d.add_edge("gate", "llm", label="Pass", offset=(0, 0))
    d.add_edge("llm", "resp_ok", label="200 OK")
    d.add_edge("gate", "resp_ref", ex=0.5, ey=1.0, nx=0.0, ny=0.5, points=[(423, 412), (736, 412), (736, 409)], color="#dc2626", dashed=True, label="Below Threshold", offset=(-10, 0))
    return d


def build_01b_two_lifecycles() -> DiagramBuilder:
    d = DiagramBuilder("01b-online-vs-offline-lifecycles", "rag-two-lifecycles-01b", "Offline Index Prep vs Online Request Lifecycles", 940, 400)
    d.add_title("Decoupled Lifecycles — Offline Corpus Build vs. Per-Request Online Runtime")

    d.add_pool("pool_off", 20, 46, 682, 146, "Offline · Rebuild Only on Corpus Change", stroke="#047857", zone_pill="OFFLINE BUILD", zone_pill_fill="#ecfdf5")
    d.add_node("o_docs", 38, 96, 128, 76, "PDFs", kind="docStack", stack_count=4, palette=PAL_DOC, font_size=15)
    d.add_node("o_chunk", 204, 96, 134, 76, "Chunks", kind="chunkStack", stack_count=5, palette=PAL_DOC, font_size=15)
    d.add_node("o_enc", 376, 94, 142, 80, "Passage\nEmbed", kind="hexagon", palette=PAL_COMPUTE, font_size=15)
    d.add_node("o_hash", 554, 96, 130, 76, "SHA-256", subtitle="Lock", kind="process", palette=PAL_DATA, font_size=15)

    d.add_node("snapshot", 756, 136, 162, 120, "Versioned\nSnapshot", subtitle="Vectors + Hashes", kind="cylinder", palette=PAL_STORAGE, font_size=15)

    d.add_edge("o_docs", "o_chunk")
    d.add_edge("o_chunk", "o_enc")
    d.add_edge("o_enc", "o_hash")
    d.add_edge("o_hash", "snapshot", ex=1.0, ey=0.5, nx=0.0, ny=0.35, points=[(722, 134), (722, 178)], label="Write")

    d.add_pool("pool_on", 20, 232, 682, 146, "Online · Bounded Latency (Zero PDF Reparse)", stroke="#002fa7", zone_pill="ONLINE RUNTIME", zone_pill_fill="#eef2ff")
    d.add_node("q_in", 38, 286, 126, 70, "Request", kind="ellipse", palette=PAL_DOC, font_size=15)
    d.add_node("q_enc", 204, 282, 142, 78, "Query\nEmbed", kind="hexagon", palette=PAL_COMPUTE, font_size=15)
    d.add_node("q_gate", 386, 276, 142, 90, "Gate\n>= 0.78", kind="rhombus", palette=PAL_STORAGE, font_size=15)
    d.add_node("q_out", 560, 286, 126, 70, "Context", subtitle="Cited", kind="ellipse", palette=PAL_DATA, font_size=15)

    d.add_edge("q_in", "q_enc")
    d.add_edge("q_enc", "snapshot", ex=0.5, ey=0.0, nx=0.0, ny=0.68, points=[(275, 212), (726, 212), (726, 218)], label="Read Only", offset=(-30, 0))
    d.add_edge("snapshot", "q_gate", ex=0.5, ey=1.0, nx=0.5, ny=0.0, points=[(837, 260), (457, 260)], label="Top-K", offset=(36, 0))
    d.add_edge("q_gate", "q_out")
    return d


def build_01c_quickstart_e2e() -> DiagramBuilder:
    d = DiagramBuilder("01c-anyscale-quickstart-e2e", "rag-quickstart-01c", "Anyscale RAG Quickstart End-to-End Flow", 940, 390)
    d.add_title("Anyscale RAG Quickstart — Direct Two-Stage Ingestion to Query Synthesis")

    d.add_header(214, 48, 150, "Extract Pages")
    d.add_header(404, 48, 150, "Split Chunks")
    d.add_header(590, 48, 160, "Embed & Store")
    d.add_node("repo", 28, 86, 128, 80, "Data Repo", kind="cloud", palette=PAL_DOC, font_size=15.5)
    d.add_node("pages", 222, 84, 134, 84, "Page 1..N", kind="docStack", stack_count=4, palette=PAL_DOC, font_size=15.5)
    d.add_node("chunks", 412, 84, 134, 84, "Chunk 1..M", kind="chunkStack", stack_count=5, palette=PAL_DOC, font_size=15.5)
    d.add_node("emb_in", 602, 84, 140, 84, "Embedder", kind="hexagon", palette=PAL_COMPUTE, font_size=15.5)

    d.add_node("vstore", 790, 140, 126, 118, "Vector\nStore", kind="cylinder", palette=PAL_STORAGE, font_size=15.5)

    d.add_edge("repo", "pages")
    d.add_edge("pages", "chunks")
    d.add_edge("chunks", "emb_in")
    d.add_edge("emb_in", "vstore", ex=1.0, ey=0.5, nx=0.5, ny=0.0, points=[(853, 126)])

    d.add_node("q_in", 28, 276, 128, 72, "User Query", kind="ellipse", palette=PAL_DOC, font_size=15.5)
    d.add_node("q_emb", 214, 270, 142, 84, "Query\nEmbed", kind="hexagon", palette=PAL_COMPUTE, font_size=15.5)
    d.add_node("prompt", 412, 272, 138, 80, "Prompt\nTemplate", kind="document", palette=PAL_STORAGE, font_size=15)
    d.add_node("llm", 606, 272, 134, 80, "Ray Serve\nLLM", kind="rect", palette=PAL_LLM, font_size=15.5)
    d.add_node("ans", 784, 276, 136, 72, "Response", kind="ellipse", palette=PAL_DATA, font_size=15.5)

    d.add_edge("q_in", "q_emb")
    d.add_edge("q_emb", "vstore", ex=0.5, ey=0.0, nx=0.0, ny=0.5, points=[(285, 199), (758, 199)], label="Cosine Search", offset=(-50, 0))
    d.add_edge("vstore", "prompt", ex=0.5, ey=1.0, nx=0.5, ny=0.0, points=[(853, 258), (853, 240), (481, 240)], label="Relevant Chunks", offset=(-40, 0))
    d.add_edge("prompt", "llm")
    d.add_edge("llm", "ans")
    return d


def build_02_contract_api_flow() -> DiagramBuilder:
    d = DiagramBuilder("02-contract-api-flow", "rag-contract-02", "FastAPI Typed Contract & Failure Envelopes", 940, 380)
    d.add_title("API Contract Boundary — Strict Request Schema & Explicit HTTP Envelopes")

    d.add_node("cli", 24, 102, 126, 76, "Client", subtitle="POST /v1/*", kind="ellipse", palette=PAL_DOC, font_size=15.5)
    d.add_node("auth", 204, 98, 152, 84, "Bearer Gate", subtitle="extra='forbid'", kind="hexagon", palette=PAL_COMPUTE, font_size=15)
    d.add_node("route", 414, 94, 134, 92, "Route\nSwitch", kind="rhombus", palette=PAL_STORAGE, font_size=15)
    d.add_node("evid", 604, 98, 156, 84, "Evidence\nService", subtitle=">= 0.78", kind="process", palette=PAL_DATA, font_size=15)
    d.add_node("ok200", 808, 102, 110, 76, "200 OK", subtitle="Cited", kind="ellipse", palette=PAL_DATA, font_size=15.5)

    d.add_node("err4xx", 200, 266, 160, 76, "401 / 422", subtitle="Auth / Schema", kind="rect", palette=PAL_GUARD, dashed=True, font_size=15.5)
    d.add_node("stmt", 402, 266, 158, 76, "Statements", subtitle="Cell Catalog", kind="rect", palette=PAL_STORAGE, font_size=15)
    d.add_node("err5xx", 602, 266, 160, 76, "503 / 504", subtitle="Keep Evidence", kind="rect", palette=PAL_GUARD, dashed=True, font_size=15.5)

    d.add_edge("cli", "auth")
    d.add_edge("auth", "route", label="Valid")
    d.add_edge("route", "evid", label="/query")
    d.add_edge("evid", "ok200", label="Pass")

    d.add_edge("auth", "err4xx", ex=0.5, ey=1.0, nx=0.5, ny=0.0, color="#C24D49", dashed=True, label="Reject")
    d.add_edge("route", "stmt", ex=0.5, ey=1.0, nx=0.5, ny=0.0, label="/statement")
    d.add_edge("evid", "err5xx", ex=0.5, ey=1.0, nx=0.5, ny=0.0, color="#C24D49", dashed=True, label="Unready / Timeout")
    return d


def build_03_ranking_vs_threshold() -> DiagramBuilder:
    d = DiagramBuilder("03-ranking-vs-threshold", "rag-ranking-03", "Dense Ranking vs Threshold & Period Check", 1020, 396)
    d.add_title("Cosine Ranking != Financial Truth — Worked Threshold (0.78) & Period-Decoy Trace")

    d.add_header(18, 52, 114, "Question")
    d.add_header(178, 52, 158, "Vector Top-K")
    d.add_header(402, 52, 138, "Score >= 0.78")
    d.add_header(608, 52, 138, "Quarter Gate")
    d.add_header(816, 52, 184, "Adjudication")

    d.add_node("q", 18, 108, 114, 78, "Q1 FY26\nRevenue?", kind="ellipse", palette=PAL_DOC, font_size=14.5)
    d.add_node("vs", 176, 102, 162, 90, "Top-K Pool", subtitle="#1 0.84 · #2 0.79", kind="hexagon", palette=PAL_COMPUTE, font_size=15)
    d.add_node("tg", 404, 100, 134, 94, "Score\n>= 0.78?", kind="rhombus", palette=PAL_STORAGE, font_size=15)
    d.add_node("pg", 610, 100, 134, 94, "Quarter\nMatch?", kind="rhombus", palette=PAL_STORAGE, font_size=15)
    d.add_node("ok", 814, 102, 186, 90, "Cited Q1 Fact", subtitle="Rank #2 (0.79) Pass", kind="rect", palette=PAL_DATA, icon="shield", spec_chip="evidence=verified", font_size=15)

    d.add_node("ref_low", 376, 268, 190, 92, "Safe Refusal", subtitle="Floor < 0.78 Blocked", kind="rect", palette=PAL_GUARD, dashed=True, icon="filter", spec_chip="refusal_mode", font_size=15)
    d.add_node("ref_dec", 584, 268, 198, 92, "Period Decoy Held", subtitle="Rank #1 FY25 (0.84)", kind="rect", palette=PAL_GUARD, dashed=True, icon="shield", spec_chip="period_mismatch", font_size=15)

    d.add_edge("q", "vs")
    d.add_edge("vs", "tg", label="Top-5", offset=(0, -16))
    d.add_edge("tg", "pg", label=">= 0.78", offset=(0, -16))
    d.add_edge("pg", "ok", label="Exact Q1", offset=(0, -16))
    d.add_edge("tg", "ref_low", ex=0.5, ey=1.0, nx=0.5, ny=0.0, color="#dc2626", dashed=True, label="0.61 Hold")
    d.add_edge("pg", "ref_dec", ex=0.5, ey=1.0, nx=0.5, ny=0.0, color="#dc2626", dashed=True, label="FY25 Decoy")
    return d


def build_03b_hybrid_rerank() -> DiagramBuilder:
    d = DiagramBuilder("03b-query-intent-hybrid-rerank", "rag-hybrid-03b", "Query Rewrite, Hybrid Retrieval & RRF", 940, 380)
    d.add_title("Hybrid Retrieval — Query Rewrite, Parallel Dense + BM25 & RRF Fusion")

    d.add_node("q", 24, 166, 114, 72, "Query", kind="ellipse", palette=PAL_DOC, font_size=15.5)
    d.add_node("rew", 184, 160, 138, 84, "Query\nRewriter", kind="hexagon", palette=PAL_COMPUTE, font_size=15)

    d.add_node("dense", 386, 66, 148, 104, "Dense\nVector", subtitle="Semantic", kind="cylinder", palette=PAL_COMPUTE, font_size=15)
    d.add_node("bm25", 386, 240, 148, 104, "BM25\nLexical", subtitle="Exact IDs", kind="cylinder", palette=PAL_DATA, font_size=15)

    d.add_node("rrf", 596, 162, 136, 80, "RRF", subtitle="k = 60", kind="process", palette=PAL_STORAGE, font_size=16)
    d.add_node("out", 784, 160, 136, 84, "Top-K\nContext", kind="chunkStack", stack_count=5, palette=PAL_DOC, font_size=15)

    d.add_edge("q", "rew")
    d.add_edge("rew", "dense", ex=1.0, ey=0.35, nx=0.0, ny=0.5, points=[(352, 190), (352, 118)], label="Vectors", offset=(-10, -24))
    d.add_edge("rew", "bm25", ex=1.0, ey=0.65, nx=0.0, ny=0.5, points=[(352, 214), (352, 292)], label="Terms", offset=(-10, 24))
    d.add_edge("dense", "rrf", ex=1.0, ey=0.5, nx=0.0, ny=0.35, points=[(564, 118), (564, 190)])
    d.add_edge("bm25", "rrf", ex=1.0, ey=0.5, nx=0.0, ny=0.65, points=[(564, 292), (564, 214)])
    d.add_edge("rrf", "out", label="Blend")
    return d


def build_03c_query_transform_hyde() -> DiagramBuilder:
    d = DiagramBuilder("03c-query-transformation-hyde", "rag-qtransform-03c", "Query Transformation: Rewrite, Multi-Query, HyDE", 940, 390)
    d.add_title("Query Transformation — Intent Expansion, Multi-Query Decomposition & HyDE")

    d.add_node("q", 24, 174, 132, 74, "Raw\nQuery", kind="ellipse", palette=PAL_DOC, font_size=15.5)

    d.add_node("rew", 232, 62, 188, 76, "Query Rewrite", subtitle="Expand Acronyms", kind="hexagon", palette=PAL_COMPUTE, font_size=15)
    d.add_node("mq", 232, 172, 188, 76, "Multi-Query", subtitle="3 Sub-Angles", kind="hexagon", palette=PAL_DATA, font_size=15)
    d.add_node("hyde", 232, 282, 188, 76, "HyDE Draft", subtitle="Fake Doc Embed", kind="rect", palette=PAL_LLM, font_size=15)

    d.add_node("search", 514, 152, 154, 116, "Vector +\nBM25 Index", subtitle="Parallel Probes", kind="cylinder", palette=PAL_STORAGE, font_size=15)
    d.add_node("merge", 756, 168, 160, 84, "Deduped\nUnion Set", kind="chunkStack", stack_count=5, palette=PAL_DOC, font_size=15.5)

    d.add_edge("q", "rew", ex=1.0, ey=0.3, nx=0.0, ny=0.5, points=[(192, 196), (192, 100)])
    d.add_edge("q", "mq")
    d.add_edge("q", "hyde", ex=1.0, ey=0.7, nx=0.0, ny=0.5, points=[(192, 226), (192, 320)])

    d.add_edge("rew", "search", ex=1.0, ey=0.5, nx=0.0, ny=0.25, points=[(464, 100), (464, 181)], label="Clean Query")
    d.add_edge("mq", "search", label="Sub-Queries")
    d.add_edge("hyde", "search", ex=1.0, ey=0.5, nx=0.0, ny=0.75, points=[(464, 320), (464, 239)], label="Draft Vector")
    d.add_edge("search", "merge", label="Merge")
    return d


def build_03d_biencoder_crossencoder() -> DiagramBuilder:
    d = DiagramBuilder("03d-biencoder-to-crossencoder-rerank", "rag-rerank-03d", "Two-Stage Bi-Encoder to Cross-Encoder Reranking", 940, 320)
    d.add_title("Two-Stage Precision — Fast Bi-Encoder Recall -> Deep Cross-Encoder Reranking")

    d.add_header(24, 54, 130, "Corpus Index")
    d.add_header(214, 54, 178, "Stage 1 · Recall")
    d.add_header(462, 54, 192, "Stage 2 · Rerank")
    d.add_header(732, 54, 180, "Context Window")

    d.add_node("idx", 26, 98, 126, 112, "Vector\nStore", subtitle="10K+ Chunks", kind="cylinder", palette=PAL_STORAGE, font_size=15)
    d.add_node("bi", 214, 110, 178, 88, "Bi-Encoder", subtitle="Cosine Dot Prod", kind="hexagon", palette=PAL_COMPUTE, font_size=15.5)
    d.add_node("cross", 464, 110, 188, 88, "Cross-Encoder", subtitle="Token Attention", kind="hexagon", palette=PAL_LLM, font_size=15.5)
    d.add_node("top5", 734, 112, 176, 84, "Ranked Top-5", subtitle="High Signal", kind="chunkStack", stack_count=5, palette=PAL_DATA, font_size=15.5)

    d.add_edge("idx", "bi")
    d.add_edge("bi", "cross", label="Top-50")
    d.add_edge("cross", "top5", label="Top-5")
    d.add_text(214, 236, 540, 44, "Latency tradeoff: Bi-Encoder caches doc vectors once; Cross-Encoder scores only 50 pairs online.", align="left", size=13, bold=False, color="#475569")
    return d


def build_04_utf16_chunking() -> DiagramBuilder:
    d = DiagramBuilder("04-utf16-span-chunking", "rag-chunking-04", "UTF-16 Span-Preserving Chunking Pipeline", 940, 310)
    d.add_title("Ingestion & UTF-16 Span Safety — Exact Character Offsets Before Embedding")

    d.add_header(188, 60, 146, "Extract Texts")
    d.add_header(374, 60, 146, "Text Chunking")
    d.add_header(558, 60, 152, "Surrogate Check")
    d.add_header(756, 60, 160, "Store Vectors")

    d.add_node("repo", 24, 108, 122, 82, "Filings", kind="cloud", palette=PAL_DOC, font_size=15.5)
    d.add_node("pages", 192, 104, 138, 90, "Pages 1..N", kind="docStack", stack_count=4, palette=PAL_DOC, font_size=15)
    d.add_node("chunks", 378, 104, 138, 90, "Chunks", subtitle="Offset Locked", kind="chunkStack", stack_count=5, palette=PAL_DOC, font_size=15)
    d.add_node("guard", 564, 102, 142, 94, "insidePair?", kind="rhombus", palette=PAL_STORAGE, font_size=15)
    d.add_node("store", 764, 92, 146, 114, "Vector\nIndex", subtitle="Safe Spans", kind="cylinder", palette=PAL_COMPUTE, font_size=15.5)

    d.add_edge("repo", "pages")
    d.add_edge("pages", "chunks")
    d.add_edge("chunks", "guard", label="Split")
    d.add_edge("guard", "store", label="Embed")
    return d


def build_04b_chunking_comparison() -> DiagramBuilder:
    d = DiagramBuilder("04b-chunking-strategies-comparison", "rag-chunk-cmp-04b", "Anyscale Chunking Strategies Comparison", 960, 446)
    d.add_title("Chunking Strategies — Fixed Split Cuts Financial Tables vs. Structure-Aware Preservation")

    d.add_header(216, 44, 188, "Strategy")
    d.add_header(444, 44, 240, "Worked Split Boundary")
    d.add_header(726, 44, 212, "Retrieval Outcome")

    d.add_node("src", 22, 186, 138, 96, "Filing PDF\n& Table", kind="docStack", stack_count=4, palette=PAL_DOC, font_size=15)
    rows = [
        ("s1", "Fixed-Size", "Cut @ 512 Tok Mid-Row", "Severed Unit Header", PAL_NEUTRAL, PAL_GUARD, "split", "severed=fail"),
        ("s2", "Recursive", "Heading -> Para Split", "Intact Narrative Para", PAL_COMPUTE, PAL_DATA, "pdf", None),
        ("s3", "Semantic", "Cosine Drop Split", "Coherent Section", PAL_LLM, PAL_DATA, "vector", None),
        ("s4", "Parent-Child", "Child Hit -> 512 Parent", "Precise + Context", PAL_STORAGE, PAL_DATA, "split", "parent_id"),
        ("s5", "Table-Aware", "Header + Rows Locked", "Exact Cell + $M Unit", PAL_DATA, PAL_DATA, "table", "unit_locked"),
    ]
    for i, (prefix, name, mech, outcome, p_strat, p_out, ico, chip) in enumerate(rows):
        ry = 76 + i * 72
        nid = d.add_node(f"{prefix}_n", 214, ry, 192, 56, name, kind="rect", palette=p_strat, icon=ico, font_size=14.5)
        mid = d.add_node(f"{prefix}_m", 442, ry, 244, 56, mech, kind="process", palette=PAL_DOC, font_size=13.5)
        oid = d.add_node(f"{prefix}_o", 726, ry, 212, 56, outcome, kind="rect", palette=p_out, dashed=(p_out == PAL_GUARD), icon="shield" if chip else None, font_size=14)
        d.add_edge("src", nid, ex=1.0, ey=0.5, nx=0.0, ny=0.5, points=[(186, 234), (186, ry + 28)])
        d.add_edge(nid, mid)
        d.add_edge(mid, oid)
    return d


def build_04c_metadata_parent_child() -> DiagramBuilder:
    d = DiagramBuilder("04c-metadata-enrichment-parent-child", "rag-parent-04c", "Metadata Enrichment & Parent-Child Retrieval", 940, 380)
    d.add_title("Small-to-Big Retrieval — Index Precise Children, Expand Enriched Parent Spans")

    d.add_node("doc", 24, 152, 132, 92, "Financial\nTable PDF", kind="docStack", stack_count=4, palette=PAL_DOC, font_size=15)

    d.add_node("child", 224, 72, 186, 80, "Child Sentences", subtitle="Tight Match Vectors", kind="chunkStack", stack_count=5, palette=PAL_COMPUTE, font_size=14.5)
    d.add_node("parent", 224, 248, 186, 84, "Parent + Metadata", subtitle="Page · Header · Year", kind="process", palette=PAL_STORAGE, font_size=14.5)

    d.add_node("match", 494, 72, 160, 80, "Index Hit", subtitle="parent_id Link", kind="hexagon", palette=PAL_COMPUTE, font_size=15)
    d.add_node("store", 494, 240, 160, 100, "Parent\nDoc Store", kind="cylinder", palette=PAL_STORAGE, font_size=15.5)

    d.add_node("out", 740, 154, 176, 88, "Expanded Context", subtitle="Headers + Full Rows", kind="ellipse", palette=PAL_DATA, font_size=15)

    d.add_edge("doc", "child", ex=1.0, ey=0.35, nx=0.0, ny=0.5, points=[(188, 184), (188, 112)])
    d.add_edge("doc", "parent", ex=1.0, ey=0.65, nx=0.0, ny=0.5, points=[(188, 212), (188, 290)])
    d.add_edge("child", "match", label="Embed")
    d.add_edge("parent", "store", label="Keyed")
    d.add_edge("match", "store", ex=0.5, ey=1.0, nx=0.5, ny=0.0, label="Fetch ID")
    d.add_edge("store", "out", ex=1.0, ey=0.5, nx=0.0, ny=0.5, points=[(696, 290), (696, 198)], label="Synthesize")
    return d


def build_05_prompt_budget_verifier() -> DiagramBuilder:
    d = DiagramBuilder("05-prompt-budget-verifier", "rag-prompt-05", "Prompt Assembly, Budget & Verifier Gate", 940, 350)
    d.add_title("Generation Pipeline — Token Budget Assembly & Post-Generation Verification")

    d.add_node("vs", 24, 100, 128, 104, "Vector\nStore", subtitle="Top-K Hits", kind="cylinder", palette=PAL_STORAGE, font_size=15.5)
    d.add_node("tmpl", 216, 110, 138, 84, "Prompt\nTemplate", kind="document", palette=PAL_STORAGE, font_size=15)
    d.add_node("rend", 408, 110, 152, 84, "Budget Gate", subtitle="<= 1,920 Tok", kind="process", palette=PAL_COMPUTE, font_size=15)
    d.add_node("llm", 604, 102, 134, 96, "LLM", subtitle="temp = 0", kind="rect", palette=PAL_LLM, icon="llm", spec_chip="grounded", font_size=16)
    d.add_node("ver", 780, 104, 134, 96, "Verify\nCites?", kind="rhombus", palette=PAL_DATA, font_size=15)

    d.add_node("ok", 764, 260, 152, 68, "Cited Answer", kind="ellipse", palette=PAL_DATA, font_size=15)
    d.add_node("hold", 424, 260, 176, 68, "Refusal / Hold", subtitle="UNVERIFIED", kind="ellipse", palette=PAL_GUARD, font_size=15)

    d.add_edge("vs", "tmpl", label="Chunks")
    d.add_edge("tmpl", "rend")
    d.add_edge("rend", "llm")
    d.add_edge("llm", "ver")
    d.add_edge("ver", "ok", ex=0.5, ey=1.0, nx=0.5, ny=0.0, label="Pass")
    d.add_edge("ver", "hold", ex=0.25, ey=1.0, nx=1.0, ny=0.5, points=[(814, 224), (650, 224), (650, 294)], color="#C24D49", dashed=True, label="Fail / Drift", offset=(-30, -10))
    return d


def build_05b_lost_in_middle() -> DiagramBuilder:
    d = DiagramBuilder("05b-lost-in-the-middle-reordering", "rag-middle-05b", "Lost-in-the-Middle Reordering & Compression", 940, 380)
    d.add_title("Attention U-Curve — Reordering Highest-Relevance Evidence to Context Edges")

    d.add_node("in_c", 24, 72, 152, 86, "Ranked\nChunks", subtitle="E1 > E2 > E3 > E4", kind="chunkStack", stack_count=5, palette=PAL_DOC, font_size=15)
    d.add_node("mid_drop", 242, 74, 178, 82, "Naive Middle", subtitle="E2, E3 Dropped", kind="rect", palette=PAL_GUARD, dashed=True, font_size=15)
    d.add_node("reord", 494, 74, 176, 82, "Edges-First", subtitle="[E1, E3, E4, E2]", kind="process", palette=PAL_COMPUTE, font_size=15)
    d.add_node("llm", 748, 76, 168, 78, "Grounded LLM", subtitle="Edges Sharp", kind="ellipse", palette=PAL_DATA, font_size=15.5)

    d.add_pool("pool_u", 24, 206, 892, 146, "U-Shaped LLM Attention Curve Across Prompt Positions", stroke="#4A7EC7", align="center")
    d.add_node("u1", 56, 260, 224, 66, "Prompt Start: E1", subtitle="Peak Attention", kind="rect", palette=PAL_DATA, font_size=15)
    d.add_node("u2", 358, 260, 224, 66, "Prompt Middle: E4", subtitle="Lowest Attention", kind="rect", palette=PAL_NEUTRAL, font_size=15)
    d.add_node("u3", 660, 260, 224, 66, "Prompt End: E2", subtitle="Strong Recall", kind="rect", palette=PAL_DATA, font_size=15)

    d.add_edge("in_c", "mid_drop", label="Default")
    d.add_edge("mid_drop", "reord", label="Mitigate")
    d.add_edge("reord", "llm", label="Prompt")
    d.add_edge("u1", "u2", color="#94A3B8", dashed=True, label="Dip")
    d.add_edge("u2", "u3", color="#4B9460", label="Rise")
    return d


def build_05c_grounding_selfcheck() -> DiagramBuilder:
    d = DiagramBuilder("05c-grounding-citation-selfcheck", "rag-grounding-05c", "Grounded Prompting, JSON Schema & Verifier Loop", 940, 360)
    d.add_title("Hallucination Control — Strict Grounding Rules, Structured JSON & Verifier Agent")

    d.add_node("prm", 24, 96, 152, 86, "Grounding\nPrompt", subtitle="Only Context", kind="document", palette=PAL_STORAGE, font_size=15)
    d.add_node("json", 242, 96, 174, 86, "JSON Schema\nOutput", subtitle="claim + chunk_id", kind="rect", palette=PAL_LLM, font_size=15)
    d.add_node("chk", 494, 88, 176, 102, "Verifier\nCheck?", subtitle="Span + Math", kind="rhombus", palette=PAL_COMPUTE, font_size=15)
    d.add_node("pass", 756, 100, 160, 78, "Cited Final", subtitle="Audit Clean", kind="ellipse", palette=PAL_DATA, font_size=15.5)

    d.add_node("fail", 494, 260, 176, 74, "Abstain / Hold", subtitle="No Speculation", kind="ellipse", palette=PAL_GUARD, font_size=15)

    d.add_edge("prm", "json", label="temp = 0")
    d.add_edge("json", "chk", label="Validate")
    d.add_edge("chk", "pass", label="Supported")
    d.add_edge("chk", "fail", ex=0.5, ey=1.0, nx=0.5, ny=0.0, color="#C24D49", dashed=True, label="Drift Detected")
    return d


def build_06_evaluation_taxonomy() -> DiagramBuilder:
    d = DiagramBuilder("06-evaluation-taxonomy", "rag-eval-06", "Separated Evaluation & Failure Taxonomy", 940, 380)
    d.add_title("Decoupled Evaluation — Separate Retrieval vs. Generation Metrics & Buckets")

    d.add_node("set", 24, 156, 134, 90, "Golden\nEval Set", kind="docStack", stack_count=4, palette=PAL_DOC, font_size=15)

    d.add_pool("p_ret", 216, 48, 704, 140, "Retrieval Evaluation (Index & Ranking)", stroke="#002fa7", zone_pill="RETRIEVAL", zone_pill_fill="#eef2ff")
    d.add_node("r_m", 236, 94, 210, 74, "Recall@K · MRR", subtitle="NDCG · Hit Rate", kind="process", palette=PAL_COMPUTE, font_size=15)
    d.add_node("r_e", 500, 94, 198, 74, "Buckets [A / B]", subtitle="Miss / Rank Drift", kind="rect", palette=PAL_GUARD, dashed=True, font_size=15)
    d.add_node("r_g", 748, 96, 152, 70, "Index Gate", kind="ellipse", palette=PAL_DATA, font_size=15)

    d.add_pool("p_gen", 216, 214, 704, 144, "Generation Evaluation (Grounded Synthesis)", stroke="#6d28d9", zone_pill="GENERATION", zone_pill_fill="#f5f3ff")
    d.add_node("g_m", 236, 262, 210, 76, "Faithfulness", subtitle="+ Answer Relevance", kind="hexagon", palette=PAL_LLM, font_size=15)
    d.add_node("g_e", 500, 262, 198, 76, "Buckets [C / D]", subtitle="Math / Refusal", kind="rect", palette=PAL_GUARD, dashed=True, font_size=15)
    d.add_node("g_g", 748, 266, 152, 68, "Release Gate", kind="ellipse", palette=PAL_DATA, font_size=15)

    d.add_edge("set", "r_m", ex=1.0, ey=0.35, nx=0.0, ny=0.5, points=[(188, 188), (188, 131)])
    d.add_edge("set", "g_m", ex=1.0, ey=0.65, nx=0.0, ny=0.5, points=[(188, 214), (188, 300)])
    d.add_edge("r_m", "r_e")
    d.add_edge("r_e", "r_g")
    d.add_edge("g_m", "g_e")
    d.add_edge("g_e", "g_g")
    return d


def build_06b_eval_ray() -> DiagramBuilder:
    d = DiagramBuilder("06b-eval-online-vs-batch-ray", "rag-eval-ray-06b", "Online Inference vs Offline Batch Ray Data Evaluation", 960, 466)
    d.add_title("Offline Batch Evaluation vs. Online Path — Ray Data CPU & Ray Data LLM")

    d.add_pool("pool_on", 20, 44, 920, 130, "Online App Serving (Never Run Batch Judges Inline)", stroke="#002fa7", zone_pill="ONLINE PATH", zone_pill_fill="#eef2ff")
    d.add_node("on_q", 38, 86, 114, 68, "Request", kind="ellipse", palette=PAL_DOC, font_size=15)
    d.add_node("on_e", 214, 82, 146, 76, "Embed\nModel", kind="hexagon", palette=PAL_COMPUTE, font_size=15)
    d.add_node("on_v", 426, 76, 120, 88, "Vector\nStore", kind="cylinder", palette=PAL_STORAGE, font_size=15)
    d.add_node("on_l", 604, 80, 134, 80, "LLM", icon="llm", palette=PAL_LLM, font_size=16)
    d.add_node("on_r", 806, 86, 118, 68, "Reply", kind="ellipse", palette=PAL_DATA, font_size=15.5)

    d.add_edge("on_q", "on_e")
    d.add_edge("on_e", "on_v")
    d.add_edge("on_v", "on_l", label="Chunks")
    d.add_edge("on_l", "on_r", label="64 Req")

    d.add_drop_arrow(248, 184, w=28, h=34, fill="#ffffff", stroke="#047857")
    d.add_drop_arrow(612, 184, w=28, h=34, fill="#ffffff", stroke="#6d28d9")

    d.add_pool("pool_ray", 20, 228, 920, 220, "Offline Batch Evaluation — Ray Data & Ray Data LLM", stroke="#047857", zone_pill="BATCH EVAL", zone_pill_fill="#ecfdf5")
    d.add_pool("p_cpu", 38, 272, 376, 158, "Ray Data CPU Workers", stroke="#047857", fill="#f8fcf8", zone_pill="CPU POOL", zone_pill_fill="#ecfdf5")
    d.add_node("c1", 54, 320, 162, 90, "CPU #1..#N", subtitle="Recall@K / MRR", kind="rect", palette=PAL_DATA, icon="cpu", spec_chip="ray.data.cpu", font_size=14.5)
    d.add_node("c2", 234, 320, 162, 90, "Span Check", subtitle="Exact Offsets", kind="rect", palette=PAL_DATA, icon="eval", spec_chip="parquet_out", font_size=14.5)

    d.add_pool("p_gpu", 448, 272, 314, 158, "Ray Data LLM GPU Pool", stroke="#002fa7", fill="#f6f9fe", zone_pill="GPU ACTORS", zone_pill_fill="#eef2ff")
    d.add_node("g1", 468, 320, 274, 90, "GPU Judge #1..#N", subtitle="Faithfulness + Correctness", kind="rect", palette=PAL_COMPUTE, icon="gpu", spec_chip="batch_size=32", font_size=15)

    d.add_node("rep", 796, 314, 126, 98, "Eval\nReport", subtitle="Parquet", kind="document", palette=PAL_STORAGE, font_size=15.5)
    d.add_edge("c2", "g1", label="Batch")
    d.add_edge("g1", "rep", label="Score")
    return d


def build_06c_rag_triad() -> DiagramBuilder:
    d = DiagramBuilder("06c-rag-triad-metrics", "rag-triad-06c", "RAG Triad Metrics & IR Evaluation", 940, 380)
    d.add_title("The RAG Triad — Three Coupled Verification Checks (+ IR Ranking Bounds)")

    d.add_node("uq", 220, 52, 194, 74, "User Query", subtitle="Intent + Constraints", kind="ellipse", palette=PAL_DOC, font_size=15.5)
    d.add_node("ctx", 28, 258, 206, 88, "Retrieved Context", subtitle="Recall@K + Precision@K", kind="chunkStack", stack_count=5, palette=PAL_COMPUTE, font_size=15)
    d.add_node("ans", 394, 258, 208, 88, "Generated Answer", subtitle="Claims + Citations", kind="document", palette=PAL_DATA, font_size=15)

    d.add_edge("uq", "ctx", ex=0.25, ey=1.0, nx=0.5, ny=0.0, points=[(268, 160), (131, 160)], start_arrow="classic", end_arrow="classic", color="#002fa7", label="Context Relevance", offset=(-28, 0))
    d.add_edge("ctx", "ans", label="Groundedness /\nFaithfulness", color="#4B9460", bold=True, offset=(0, 0))
    d.add_edge("ans", "uq", ex=0.5, ey=0.0, nx=0.75, ny=1.0, points=[(498, 160), (366, 160)], color="#7C5AA6", label="Answer Relevance", offset=(38, 0))

    d.add_pool("p_ir", 648, 66, 268, 276, "Calibration Benchmarks", stroke="#C28E2C", fill="#fffdf6", align="center")
    d.add_node("ir1", 674, 114, 216, 62, "Hit Rate / MRR", subtitle="Rank 1 = 1.0, Rank 2 = 0.5", kind="process", palette=PAL_STORAGE, font_size=14.5)
    d.add_node("ir2", 674, 192, 216, 62, "Correctness", subtitle="Gold Reference Check", kind="rect", palette=PAL_LLM, font_size=14.5)
    d.add_node("ir3", 674, 268, 216, 56, "Human Audit Calibration", kind="ellipse", palette=PAL_DATA, font_size=13.5)
    return d


def build_07_browser_lifecycle() -> DiagramBuilder:
    d = DiagramBuilder("07-browser-execution-lifecycle", "rag-browser-07", "Browser RAG Worker & Epoch Execution Contract", 940, 370)
    d.add_title("Browser RAG Runtime — Worker Isolation, Opt-In BM25 & Stale-Write Epoch")

    d.add_node("pdf", 24, 146, 132, 82, "PDF / Demo", kind="document", palette=PAL_DOC, font_size=15)
    d.add_node("pw", 204, 146, 144, 82, "PDF Worker", subtitle="UTF-16 Spans", kind="process", palette=PAL_DATA, font_size=15)
    d.add_node("idb", 398, 134, 134, 106, "Browser\nStore", subtitle="IndexedDB", kind="cylinder", palette=PAL_STORAGE, font_size=15)

    d.add_node("wgpu", 590, 62, 168, 78, "WebGPU", subtitle="Dense Cosine", kind="hexagon", palette=PAL_COMPUTE, font_size=15)
    d.add_node("bm25", 590, 234, 168, 78, "BM25 JS", subtitle="Opt-In Mode", kind="hexagon", palette=PAL_DATA, font_size=15)

    d.add_node("epoch", 806, 142, 114, 90, "Epoch\nUI Lock", kind="rhombus", palette=PAL_STORAGE, font_size=14.5)

    d.add_edge("pdf", "pw")
    d.add_edge("pw", "idb")
    d.add_edge("idb", "wgpu", ex=1.0, ey=0.35, nx=0.0, ny=0.5, points=[(558, 171), (558, 101)], label="Dense")
    d.add_edge("idb", "bm25", ex=1.0, ey=0.65, nx=0.0, ny=0.5, points=[(558, 203), (558, 273)], label="Opt-In")
    d.add_edge("wgpu", "epoch", ex=1.0, ey=0.5, nx=0.5, ny=0.0, points=[(863, 101)])
    d.add_edge("bm25", "epoch", ex=1.0, ey=0.5, nx=0.5, ny=1.0, points=[(863, 273)])
    return d


def build_08_source_bound_startup() -> DiagramBuilder:
    d = DiagramBuilder("08-source-bound-startup", "rag-startup-08", "Source-Bound Startup Closure & Port Bind", 940, 350)
    d.add_title("Source-Bound Startup — Cryptographic Hash Closure Before Binding Port")

    d.add_header(24, 56, 138, "Artifact Inputs")
    d.add_header(214, 56, 160, "SHA-256 Verify")
    d.add_header(428, 56, 158, "Closure Gate")
    d.add_header(646, 56, 130, "Registry")

    d.add_node("arts", 24, 94, 138, 86, "Manifest &\nChunks", kind="docStack", stack_count=4, palette=PAL_DOC, font_size=15)
    d.add_node("hash", 214, 96, 160, 82, "Byte Match", subtitle="Exact Digest", kind="process", palette=PAL_STORAGE, font_size=15)
    d.add_node("gate", 428, 90, 158, 94, "No Links\nPending?", kind="rhombus", palette=PAL_COMPUTE, font_size=15)
    d.add_node("reg", 644, 84, 134, 106, "Corpus\nRegistry", kind="cylinder", palette=PAL_DATA, font_size=15.5)
    d.add_node("ready", 812, 98, 108, 78, "Bind\n/readyz", kind="ellipse", palette=PAL_DATA, font_size=15)

    d.add_node("fail", 420, 250, 174, 72, "Abort Startup", subtitle="Fail Closed", kind="ellipse", palette=PAL_GUARD, font_size=15.5)

    d.add_edge("arts", "hash")
    d.add_edge("hash", "gate")
    d.add_edge("gate", "reg", label="Clean")
    d.add_edge("reg", "ready")
    d.add_edge("gate", "fail", ex=0.5, ey=1.0, nx=0.5, ny=0.0, color="#C24D49", dashed=True, label="Tampered")
    return d


def build_09_structured_data_rag() -> DiagramBuilder:
    d = DiagramBuilder("09-structured-data-rag", "rag-structured-09", "Structured Data RAG — Metadata, Table & SQL Routing", 940, 400)
    d.add_title("Structured Data RAG — Routing Across Vector, Metadata & Statement Tools")

    d.add_node("q", 24, 174, 120, 72, "Query", kind="ellipse", palette=PAL_DOC, font_size=15.5)
    d.add_node("r", 198, 164, 142, 92, "Intent\nRouter", kind="rhombus", palette=PAL_COMPUTE, font_size=15.5)

    d.add_node("l1", 434, 62, 178, 76, "Vector Search", subtitle="Narrative Prose", kind="cylinder", palette=PAL_COMPUTE, font_size=15)
    d.add_node("l2", 434, 172, 178, 76, "Metadata Filter", subtitle="Quarter + Doc", kind="hexagon", palette=PAL_DATA, font_size=15)
    d.add_node("l3", 434, 282, 178, 76, "Table / SQL Tool", subtitle="Exact Cells", kind="process", palette=PAL_STORAGE, font_size=15)

    d.add_node("aud", 674, 170, 126, 80, "Unit\nAudit", kind="process", palette=PAL_LLM, font_size=15.5)
    d.add_node("ans", 828, 174, 96, 72, "Cited\nReply", kind="ellipse", palette=PAL_DATA, font_size=15)

    d.add_edge("q", "r")
    d.add_edge("r", "l1", ex=1.0, ey=0.25, nx=0.0, ny=0.5, points=[(382, 187), (382, 100)], label="Prose")
    d.add_edge("r", "l2", label="Filter")
    d.add_edge("r", "l3", ex=1.0, ey=0.75, nx=0.0, ny=0.5, points=[(382, 233), (382, 320)], label="Numeric")

    d.add_edge("l1", "aud", ex=1.0, ey=0.5, nx=0.0, ny=0.25, points=[(642, 100), (642, 190)])
    d.add_edge("l2", "aud")
    d.add_edge("l3", "aud", ex=1.0, ey=0.5, nx=0.0, ny=0.75, points=[(642, 320), (642, 230)])
    d.add_edge("aud", "ans")
    return d


def build_09b_text_to_sql_loop() -> DiagramBuilder:
    d = DiagramBuilder("09b-text-to-sql-tool-loop", "rag-sql-09b", "Deterministic Text-to-SQL & Sandbox Tool Loop", 940, 380)
    d.add_title("Programmatic Tool Loop — Schema Grounding, Sandboxed Query & Arithmetic Check")

    d.add_node("q", 24, 114, 134, 76, "Numeric\nQuery", kind="ellipse", palette=PAL_DOC, font_size=15.5)
    d.add_node("sch", 216, 110, 166, 84, "Schema Prompt", subtitle="Tables + Units", kind="document", palette=PAL_STORAGE, font_size=15)
    d.add_node("gen", 442, 102, 162, 96, "SQL / Python", subtitle="Plan Tool Call", kind="rect", palette=PAL_LLM, icon="terminal", spec_chip="ast_safe", font_size=15)
    d.add_node("box", 662, 110, 160, 84, "Sandbox Exec", subtitle="Read-Only DB", kind="process", palette=PAL_DATA, font_size=15)

    d.add_node("aud", 440, 260, 162, 92, "Sanity\nCheck?", subtitle="Unit & Sign", kind="rhombus", palette=PAL_COMPUTE, font_size=15)
    d.add_node("ans", 732, 270, 178, 72, "Grounded Result", kind="ellipse", palette=PAL_DATA, font_size=15.5)

    d.add_edge("q", "sch")
    d.add_edge("sch", "gen")
    d.add_edge("gen", "box", label="Run")
    d.add_edge("box", "aud", ex=0.5, ey=1.0, nx=1.0, ny=0.35, points=[(742, 232), (654, 232), (654, 292)], label="Rows", offset=(26, -12))
    d.add_edge("aud", "ans", label="Valid")
    d.add_edge("aud", "gen", ex=0.0, ey=0.5, nx=0.5, ny=1.0, points=[(360, 306), (360, 234), (521, 234)], color="#C24D49", dashed=True, label="Repair Error", offset=(-30, -10))
    return d


def build_10a_heterogeneous_ingestion_ray() -> DiagramBuilder:
    d = DiagramBuilder("10a-heterogeneous-ingestion-ray", "rag-ingest-ray-10a", "Heterogeneous Distributed Ingestion with Ray Data", 960, 466)
    d.add_title("Production Ingestion — Ray Data Streaming CPU Parse/Chunk & GPU Embed Pools")

    d.add_pool("pool_top", 20, 44, 920, 158, "Ray Data Streaming Execution Pipeline", stroke="#047857", zone_pill="STREAMING DAG", zone_pill_fill="#ecfdf5")
    d.add_node("repo", 36, 98, 108, 74, "Corpus", kind="cloud", palette=PAL_DOC, font_size=15)
    d.add_node("ext", 180, 96, 122, 78, "Pages", kind="docStack", stack_count=4, palette=PAL_DOC, font_size=15)
    d.add_node("chk", 336, 96, 126, 78, "Chunks", kind="chunkStack", stack_count=5, palette=PAL_DOC, font_size=15)
    d.add_node("emb", 518, 94, 146, 82, "GPU\nActors", kind="hexagon", palette=PAL_COMPUTE, font_size=15)
    d.add_node("pq", 706, 98, 108, 74, "Parquet", kind="document", palette=PAL_STORAGE, font_size=14.5)
    d.add_node("vdb", 840, 86, 86, 98, "DB", kind="cylinder", palette=PAL_STORAGE, font_size=15.5)

    d.add_edge("repo", "ext")
    d.add_edge("ext", "chk")
    d.add_edge("chk", "emb", label="Arrow")
    d.add_edge("emb", "pq")
    d.add_edge("pq", "vdb")

    d.add_drop_arrow(242, 214, w=28, h=34, fill="#ffffff", stroke="#047857")
    d.add_drop_arrow(576, 214, w=28, h=34, fill="#ffffff", stroke="#002fa7")

    d.add_pool("pool_cpu", 20, 258, 434, 188, "CPU Worker Pool (flat_map Parse + Chunk)", stroke="#047857", fill="#f8fcf8", zone_pill="CPU POOL", zone_pill_fill="#ecfdf5")
    d.add_node("cpu1", 40, 314, 184, 104, "CPU Worker #1", subtitle="PyMuPDF + Split", kind="rect", palette=PAL_DATA, icon="cpu", spec_chip="stateless", font_size=15)
    d.add_node("cpun", 248, 314, 184, 104, "CPU Worker #N", subtitle="Auto-Scaled", kind="rect", palette=PAL_DATA, icon="cpu", spec_chip="concurrency=8", font_size=15)

    d.add_pool("pool_gpu", 480, 258, 460, 188, "GPU Actor Pool (Stateful Micro-Batch)", stroke="#002fa7", fill="#f6f9fe", zone_pill="GPU ACTORS", zone_pill_fill="#eef2ff")
    d.add_node("gpu1", 502, 314, 196, 104, "GPU Worker #1", subtitle="Model Pinned Once", kind="rect", palette=PAL_COMPUTE, icon="gpu", spec_chip="batch=64", font_size=15)
    d.add_node("gpun", 722, 314, 196, 104, "GPU Worker #N", subtitle="Zero Cold Reload", kind="rect", palette=PAL_COMPUTE, icon="gpu", spec_chip="actors=4", font_size=15)
    return d


def build_10b_serving_prefix_cache() -> DiagramBuilder:
    d = DiagramBuilder("10b-serving-prefix-multilevel-cache", "rag-serving-cache-10b", "Prefix-Affinity Routing & Multi-Level Cache", 960, 452)
    d.add_title("Scalable Serving — Prefix-Cache Affinity Routing & Multi-Level Cache")

    d.add_node("q", 20, 126, 108, 72, "Query", kind="ellipse", palette=PAL_DOC, font_size=15.5)
    d.add_node("lookup", 168, 114, 134, 96, "Cache\nHit?", kind="rhombus", palette=PAL_STORAGE, font_size=15)
    d.add_node("router", 358, 118, 148, 88, "Prefix\nRouter", subtitle="Affinity Key", kind="hexagon", palette=PAL_COMPUTE, font_size=15)

    d.add_pool("pool_rep", 554, 72, 242, 182, "vLLM Replica Pool", stroke="#002fa7", fill="#f6f9fe", zone_pill="AFFINITY", zone_pill_fill="#eef2ff")
    d.add_node("r1", 574, 112, 202, 60, "Replica #1 (KV)", kind="rect", palette=PAL_COMPUTE, icon="llm", font_size=14.5)
    d.add_node("rn", 574, 184, 202, 60, "Replica #N (TTFT)", kind="rect", palette=PAL_DATA, icon="cache", font_size=14.5)

    d.add_node("out", 834, 126, 106, 72, "Reply", kind="ellipse", palette=PAL_DATA, font_size=15.5)

    d.add_pool("pool_cache", 20, 294, 920, 134, "L1-L3 Cache Tiers & Event Invalidation", stroke="#b45309", fill="#fffdf6", align="left", zone_pill="CACHE TIERS", zone_pill_fill="#fffbeb")
    d.add_node("l1", 36, 342, 184, 68, "L1 Embed", subtitle="Exact SHA-256", kind="cylinder", palette=PAL_STORAGE, font_size=14.5)
    d.add_node("l2", 252, 342, 192, 68, "L2 Semantic", subtitle="Cosine >= 0.96", kind="cylinder", palette=PAL_STORAGE, font_size=14.5)
    d.add_node("l3", 476, 342, 194, 68, "L3 KV Cache", subtitle="Shared Prefix", kind="cylinder", palette=PAL_COMPUTE, font_size=14.5)
    d.add_node("inv", 734, 342, 188, 68, "Invalidate", subtitle="Version / TTL", kind="process", palette=PAL_GUARD, font_size=14.5)

    d.add_edge("q", "lookup")
    d.add_edge("lookup", "router", label="Miss")
    d.add_edge("lookup", "out", ex=0.5, ey=0.0, nx=0.5, ny=0.0, points=[(235, 48), (887, 48)], color="#047857", label="Fast Hit", offset=(-100, 0))
    d.add_edge("router", "r1", ex=1.0, ey=0.5, nx=0.0, ny=0.5, label="Pin")
    d.add_edge("r1", "out", ex=1.0, ey=0.5, nx=0.0, ny=0.4, points=[(812, 142), (812, 155)])

    d.add_edge("l1", "lookup", ex=0.5, ey=0.0, nx=0.35, ny=1.0, points=[(128, 250), (215, 250)], dashed=True, label="Read")
    d.add_edge("l2", "lookup", ex=0.5, ey=0.0, nx=0.65, ny=1.0, points=[(348, 250), (255, 250)], dashed=True, label="Probe")
    d.add_edge("l3", "rn", ex=0.5, ey=0.0, nx=0.5, ny=1.0, points=[(573, 272), (675, 272)], dashed=True, label="Reuse", offset=(0, 0))
    d.add_edge("inv", "l3", ex=0.0, ey=0.5, nx=1.0, ny=0.5, color="#dc2626", dashed=True, label="Purge", offset=(0, 0))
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
    build_04_utf16_chunking,
    build_04b_chunking_comparison,
    build_04c_metadata_parent_child,
    build_05_prompt_budget_verifier,
    build_05b_lost_in_middle,
    build_05c_grounding_selfcheck,
    build_06_evaluation_taxonomy,
    build_06b_eval_ray,
    build_06c_rag_triad,
    build_07_browser_lifecycle,
    build_08_source_bound_startup,
    build_09_structured_data_rag,
    build_09b_text_to_sql_loop,
    build_10a_heterogeneous_ingestion_ray,
    build_10b_serving_prefix_cache,
]


def main() -> None:
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    stems: list[str] = []
    for builder_fn in ALL_BUILDERS:
        diagram = builder_fn()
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
