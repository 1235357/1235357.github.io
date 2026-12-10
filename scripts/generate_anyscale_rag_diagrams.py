"""Generate all 16 Kunling Geng / Anyscale semantic RAG Draw.io diagrams cleanly.

Follows the crisp white-paper Anyscale diagram grammar:
  - Pure `#ffffff` background, flat `shadow=0`, crisp `1.6-1.8px` strokes
  - Short `1-4` word node labels (`12.5-14px` Manrope), floating stage headers above
  - Bare haloed edge labels (`plainEdgeLabel=1`, zero boxed edge pill clutter)
  - 4-sheet document stacks (`docStack=1;stackCount=4`) & 5-card chunk stacks
    (`chunkStack=1;stackCount=5`), plus `cloud`, `hexagon`, `cylinder3`, `process`,
    `ellipse`, `rhombus`, dashed worker pools, and hollow `blockArrow` drop arrows.
  - Soft Anyscale semantic pastels:
      Compute / GPU: #dae8fc / #4A7EC7
      Data / CPU / Verified: #d5e8d4 / #4B9460
      Storage / Tables / Prompt: #fff2cc / #C28E2C
      LLM / Judge: #e1d5e7 / #7C5AA6
      Guardrails / Refusal: #f8cecc / #C24D49
      Docs / Chunks: #ffffff / #1E293B
"""
from __future__ import annotations

from dataclasses import dataclass, field
from html import escape
from pathlib import Path
import sys
import xml.etree.ElementTree as ET

REPO_ROOT = Path(__file__).resolve().parents[1]
FIGURES_DIR = REPO_ROOT / "figures"

# Soft Anyscale semantic palette (fill, stroke, ink)
PAL_COMPUTE = ("#dae8fc", "#4A7EC7", "#0F172A")
PAL_DATA = ("#d5e8d4", "#4B9460", "#0F172A")
PAL_STORAGE = ("#fff2cc", "#C28E2C", "#0F172A")
PAL_LLM = ("#e1d5e7", "#7C5AA6", "#0F172A")
PAL_GUARD = ("#f8cecc", "#C24D49", "#7F1D1D")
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
            f'          <mxGeometry x="24" y="10" width="{self.width - 48}" height="24" as="geometry" />\n'
            f'        </mxCell>'
        )

    def add_header(self, x: float, y: float, w: float, text: str, *, color: str = "#0F172A", size: int = 13) -> str:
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
        size: int = 13,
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
        stroke: str = "#4B9460",
        fill: str = "none",
        align: str = "left",
        size: int = 13,
        dashed: bool = True,
    ) -> str:
        dash = "dashed=1;dashPattern=8 5;" if dashed else ""
        pad_left = ";spacingLeft=10" if align == "left" else ""
        self.cells.append(
            f'        <mxCell id="{cid}" value="{escape(title)}" '
            f'style="rounded=1;arcSize=6;fillColor={fill};strokeColor={stroke};strokeWidth=1.6;{dash}'
            f'fontColor=#0F172A;fontSize={size};fontStyle=1;align={align};verticalAlign=top;spacingTop=8{pad_left};html=1;container=1;shadow=0;" '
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
        font_size: int = 13,
        sub_size: int = 11,
        extra_style: str = "",
    ) -> str:
        fill, stroke, ink = palette
        if subtitle:
            title_html = "<br>".join(f"<b>{escape(t)}</b>" for t in title.split("\n"))
            sub_html = "<br>".join(f'<font color="#475569">{escape(s)}</font>' for s in subtitle.split("\n"))
            val_html = f"{title_html}<br>{sub_html}"
        else:
            val_html = "<br>".join(f"<b>{escape(t)}</b>" for t in title.split("\n"))
        fsize = font_size

        shape_styles = {
            "rect": "rounded=1;arcSize=10;",
            "cloud": "ellipse;shape=cloud;",
            "hexagon": "shape=hexagon;size=18;",
            "cylinder": "shape=cylinder3;size=14;",
            "document": "shape=document;size=0.16;",
            "docStack": f"shape=mxgraph.flowchart.multi-document;docStack=1;stackCount={stack_count or 4};",
            "chunkStack": f"rounded=1;arcSize=10;chunkStack=1;stackCount={stack_count or 5};",
            "process": "shape=process;size=12;",
            "ellipse": "ellipse;",
            "rhombus": "rhombus;",
        }
        base_shape = shape_styles[kind]
        dash = "dashed=1;dashPattern=6 4;" if dashed else ""

        style = (
            f"{base_shape}whiteSpace=wrap;html=1;fillColor={fill};strokeColor={stroke};"
            f"strokeWidth=1.7;{dash}fontColor={ink};fontSize={fsize};align=center;verticalAlign=middle;shadow=0;{extra_style}"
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
        w: float = 30,
        h: float = 34,
        *,
        direction: str = "down",
        fill: str = "#ffffff",
        stroke: str = "#334155",
    ) -> str:
        cid = self._next_id("darr")
        self.cells.append(
            f'        <mxCell id="{cid}" value="" '
            f'style="blockArrow={direction};fillColor={fill};strokeColor={stroke};strokeWidth=1.6;shadow=0;" '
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
        font_size: int = 12,
        bold: bool = False,
        points: list[tuple[float, float]] | None = None,
        src_pt: tuple[float, float] | None = None,
        tgt_pt: tuple[float, float] | None = None,
        offset: tuple[float, float] | None = None,
        end_arrow: str = "classic",
    ) -> str:
        cid = self._next_id("e")
        dash = "dashed=1;dashPattern=6 4;" if dashed else ""
        b_flag = ";fontStyle=1" if bold else ""
        style = (
            f"edgeStyle=orthogonalEdgeStyle;html=1;endArrow={end_arrow};strokeColor={color};"
            f"strokeWidth={stroke_w};{dash}plainEdgeLabel=1;labelBackgroundColor=none;"
            f"fontSize={font_size}{b_flag};fontColor=#1E293B;"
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
            f'<mxfile host="app.diagrams.net" modified="2026-12-10T03:00:00.000Z" agent="Spartina Forge" version="24.7.17">\n'
            f'  <diagram id="{escape(self.diagram_id)}" name="{escape(self.title)}">\n'
            f'    <mxGraphModel dx="{self.width}" dy="{self.height}" grid="1" gridSize="10" guides="1" tooltips="1" '
            f'connect="1" arrows="1" fold="1" page="1" pageScale="1" pageWidth="{self.width}" pageHeight="{self.height}" '
            f'background="#ffffff">\n'
            f'      <root>\n'
            f'        <mxCell id="0" />\n'
            f'        <mxCell id="1" parent="0" />\n'
            f'{body}\n'
            f'      </root>\n'
            f'    </mxGraphModel>\n'
            f'  </diagram>\n'
            f'</mxfile>\n'
        )


def build_01_rag_architecture() -> DiagramBuilder:
    # Crisp Kunling non-crossing left-to-right bridge layout (Top Ingestion, Bottom Online, Shared Vector Store center-right)
    d = DiagramBuilder("01-rag-anyscale-architecture", "rag-arch-01", "End-to-End Anyscale RAG & Verified Serving", 1420, 468)
    d.add_title("End-to-End RAG Architecture — Offline Ingestion, Shared Index & Online Guarded Serving")

    d.add_pool("pool_off", 24, 46, 956, 162, "Offline Ingestion Lifecycle", stroke="#4B9460")
    d.add_node("repo", 44, 106, 120, 78, "Filings", subtitle="PDF Corpus", kind="cloud", palette=PAL_DOC)
    d.add_header(202, 72, 150, "Extract Page Texts")
    d.add_node("pages", 210, 100, 134, 88, "Page Texts", kind="docStack", stack_count=4, palette=PAL_DOC)
    d.add_header(394, 72, 150, "Text Chunking")
    d.add_node("chunks", 402, 104, 134, 82, "Text Chunks", kind="chunkStack", stack_count=5, palette=PAL_DOC)
    d.add_header(586, 72, 160, "Generate Embeddings")
    d.add_node("embed_off", 596, 102, 140, 86, "Embedding\nModel", kind="hexagon", palette=PAL_COMPUTE)
    d.add_node("manifest", 790, 106, 156, 78, "Corpus Closure", subtitle="SHA-256 Lock", kind="process", palette=PAL_DATA)

    d.add_header(1048, 104, 150, "Store Embeddings")
    d.add_node("vstore", 1056, 134, 134, 128, "Vector\nStore", subtitle="Shared Index", kind="cylinder", palette=PAL_STORAGE)

    d.add_edge("repo", "pages")
    d.add_edge("pages", "chunks")
    d.add_edge("chunks", "embed_off")
    d.add_edge("embed_off", "manifest")
    d.add_edge("manifest", "vstore", ex=1.0, ey=0.5, nx=0.0, ny=0.35, points=[(1016, 145), (1016, 179)], label="Build", offset=(-4, -14))

    d.add_pool("pool_on", 24, 256, 956, 138, "Online Query & Verification Lifecycle", stroke="#4A7EC7")
    q_lbl = d.add_text(44, 314, 110, 42, "User Query", size=13)
    d.add_node("embed_on", 196, 294, 144, 84, "Query\nEncoder", kind="hexagon", palette=PAL_COMPUTE)
    d.add_node("gate", 414, 290, 152, 92, "Evidence Gate", subtitle="top_k=5 >= 0.78", kind="rhombus", palette=PAL_STORAGE)
    d.add_node("tmpl", 636, 296, 136, 80, "Prompt\nTemplate", kind="document", palette=PAL_STORAGE)
    d.add_node("llm", 826, 296, 136, 80, "Grounded LLM", subtitle="Cites + Budget", kind="rect", palette=PAL_LLM)

    d.add_node("resp_ok", 1226, 272, 166, 68, "Cited Answer", kind="ellipse", palette=PAL_DATA)
    d.add_node("resp_ref", 1226, 384, 166, 66, "Safe Refusal", subtitle="can_answer=false", kind="ellipse", palette=PAL_GUARD)

    d.add_edge(q_lbl, "embed_on")
    d.add_edge("embed_on", "vstore", ex=0.5, ey=0.0, nx=0.0, ny=0.68, points=[(268, 228), (1018, 228), (1018, 221)], label="Cosine Query", offset=(-60, 0))
    d.add_edge("vstore", "gate", ex=0.5, ey=1.0, nx=0.5, ny=0.0, points=[(1123, 274), (490, 274)], label="Relevant Chunks", offset=(0, 0))
    d.add_edge("gate", "tmpl", label="Pass", offset=(0, -13))
    d.add_edge("tmpl", "llm")
    d.add_edge("llm", "resp_ok", ex=1.0, ey=0.4, nx=0.0, ny=0.5, points=[(1196, 328), (1196, 306)], label="200 Cited", offset=(18, -13))
    d.add_edge("gate", "resp_ref", ex=0.5, ey=1.0, nx=0.0, ny=0.5, points=[(490, 418), (1196, 418), (1196, 417)], color="#C24D49", dashed=True, label="Below Threshold", offset=(36, 0))
    return d


def build_01b_two_lifecycles() -> DiagramBuilder:
    d = DiagramBuilder("01b-online-vs-offline-lifecycles", "rag-two-lifecycles-01b", "Offline Index Prep vs Online Request Lifecycles", 1360, 420)
    d.add_title("Decoupled RAG Lifecycles — Offline Artifact Build vs. Online Query Execution")

    d.add_pool("pool_off", 24, 46, 1004, 152, "Offline Lifecycle · Rebuild Only When Corpus Changes", stroke="#4B9460")
    d.add_node("o_docs", 48, 100, 146, 78, "Reviewed PDFs", kind="docStack", stack_count=4, palette=PAL_DOC)
    d.add_node("o_chunk", 270, 100, 152, 78, "Span Chunks", kind="chunkStack", stack_count=5, palette=PAL_DOC)
    d.add_node("o_enc", 498, 98, 156, 82, "Passage\nEncoder", kind="hexagon", palette=PAL_COMPUTE)
    d.add_node("o_hash", 734, 100, 160, 78, "SHA-256 Sign", subtitle="Immutable Set", kind="process", palette=PAL_DATA)

    d.add_node("snapshot", 1126, 156, 206, 118, "Versioned\nIndex Snapshot", subtitle="Vectors + Registry", kind="cylinder", palette=PAL_STORAGE)

    d.add_edge("o_docs", "o_chunk", label="Extract")
    d.add_edge("o_chunk", "o_enc", label="UTF-16")
    d.add_edge("o_enc", "o_hash", label="Vectors")
    d.add_edge("o_hash", "snapshot", ex=1.0, ey=0.5, nx=0.0, ny=0.35, points=[(1076, 139), (1076, 197)], label="Write Once")

    d.add_pool("pool_on", 24, 240, 1004, 162, "Online Lifecycle · Per-Request Runtime", stroke="#4A7EC7")
    d.add_node("q_in", 48, 294, 146, 74, "Typed Query", kind="ellipse", palette=PAL_DOC)
    d.add_node("q_enc", 270, 290, 156, 82, "Query\nEncoder", kind="hexagon", palette=PAL_COMPUTE)
    d.add_node("q_gate", 506, 282, 166, 98, "Evidence Gate\n>= 0.78", kind="rhombus", palette=PAL_STORAGE)
    d.add_node("q_out", 760, 294, 200, 74, "Grounded Context", subtitle="Zero On-Fly Reparse", kind="ellipse", palette=PAL_DATA)

    d.add_edge("q_in", "q_enc", label="Validate")
    d.add_edge("q_enc", "snapshot", ex=0.5, ey=0.0, nx=0.0, ny=0.68, points=[(348, 219), (1084, 219), (1084, 236)], label="Read Only", offset=(0, 0))
    d.add_edge("snapshot", "q_gate", ex=0.5, ey=1.0, nx=0.5, ny=0.0, points=[(1229, 314), (1066, 314), (1066, 266), (589, 266)], label="Top-K", offset=(-90, 0))
    d.add_edge("q_gate", "q_out", label="Cite Spans")
    return d


def build_02_contract_api_flow() -> DiagramBuilder:
    d = DiagramBuilder("02-contract-api-flow", "rag-contract-02", "FastAPI Typed Contract & Failure Envelopes", 1380, 410)
    d.add_title("API Contract Boundary — Strict Request Schema, Service Separation & Explicit Error Envelopes")

    d.add_node("cli", 32, 128, 136, 76, "API Client", subtitle="POST /v1/*", kind="ellipse", palette=PAL_DOC)
    d.add_node("auth", 242, 122, 168, 88, "Bearer &\nSchema Gate", subtitle="extra='forbid'", kind="hexagon", palette=PAL_COMPUTE)
    d.add_node("route", 494, 118, 156, 96, "Route\nSwitch", kind="rhombus", palette=PAL_STORAGE)
    d.add_node("evid", 746, 122, 176, 88, "Evidence Service", subtitle="top_k=5 >= 0.78", kind="process", palette=PAL_DATA)
    d.add_node("gen", 996, 124, 150, 84, "Grounded\nResponse", kind="document", palette=PAL_LLM)
    d.add_node("ok200", 1212, 128, 144, 76, "HTTP 200", subtitle="Answer / Refusal", kind="ellipse", palette=PAL_DATA)

    # Secondary failure / split rows cleanly spaced below at y=282..362
    d.add_node("err4xx", 232, 294, 188, 76, "HTTP 401 / 422", subtitle="Bad Token / Field", kind="rect", palette=PAL_GUARD, dashed=True)
    d.add_node("stmt", 482, 294, 180, 76, "Statement Route", subtitle="ReportCatalog Cells", kind="rect", palette=PAL_STORAGE)
    d.add_node("err503", 744, 294, 180, 76, "HTTP 503", subtitle="Service Unready", kind="rect", palette=PAL_GUARD, dashed=True)
    d.add_node("err504", 982, 294, 178, 76, "HTTP 504", subtitle="Preserves Evidence", kind="rect", palette=PAL_GUARD, dashed=True)

    d.add_edge("cli", "auth", label="JSON")
    d.add_edge("auth", "route", label="Valid")
    d.add_edge("route", "evid", label="/v1/query")
    d.add_edge("evid", "gen", label="Chunks")
    d.add_edge("gen", "ok200", label="Cite")

    d.add_edge("auth", "err4xx", ex=0.5, ey=1.0, nx=0.5, ny=0.0, color="#C24D49", dashed=True, label="Reject")
    d.add_edge("route", "stmt", ex=0.5, ey=1.0, nx=0.5, ny=0.0, label="/statement")
    d.add_edge("evid", "err503", ex=0.5, ey=1.0, nx=0.5, ny=0.0, color="#C24D49", dashed=True, label="Unavailable")
    d.add_edge("gen", "err504", ex=0.5, ey=1.0, nx=0.5, ny=0.0, color="#C24D49", dashed=True, label="Timeout")
    return d


def build_03_ranking_vs_threshold() -> DiagramBuilder:
    d = DiagramBuilder("03-ranking-vs-threshold", "rag-ranking-03", "Dense Ranking vs Threshold & Period Check", 1380, 390)
    d.add_title("Cosine Similarity != Financial Truth — Threshold Gate & Period-Decoy Rejection")

    d.add_header(34, 70, 128, "Query Input")
    q = d.add_text(34, 122, 128, 44, "Q1 FY26\nRevenue?", size=13)

    d.add_header(224, 70, 160, "Vector Search")
    d.add_node("vsearch", 228, 102, 152, 86, "Exact Cosine\nTop-K", kind="hexagon", palette=PAL_COMPUTE)

    d.add_header(460, 70, 168, "Similarity Gate")
    d.add_node("tgate", 464, 98, 160, 94, "Score\n>= 0.78?", kind="rhombus", palette=PAL_STORAGE)

    d.add_header(710, 70, 176, "Period Verification")
    d.add_node("pgate", 718, 98, 160, 94, "Quarter\nMatches?", kind="rhombus", palette=PAL_STORAGE)

    d.add_header(968, 70, 160, "Primary PDF Check")
    d.add_node("cell", 974, 104, 148, 82, "Span + Unit\nLock", kind="process", palette=PAL_DATA)

    d.add_node("ans", 1196, 106, 156, 78, "Verified Fact", subtitle="Cited in Filing", kind="ellipse", palette=PAL_DATA)

    d.add_node("ref_low", 456, 274, 176, 76, "Safe Refusal", subtitle="Insufficient Score", kind="ellipse", palette=PAL_GUARD)
    d.add_node("ref_decoy", 708, 274, 180, 76, "Period Decoy", subtitle="Wrong Qtr Held", kind="rect", palette=PAL_GUARD, dashed=True)

    d.add_edge(q, "vsearch")
    d.add_edge("vsearch", "tgate", label="Top-5")
    d.add_edge("tgate", "pgate", label="Pass")
    d.add_edge("pgate", "cell", label="Exact Q1")
    d.add_edge("cell", "ans", label="Accept")

    d.add_edge("tgate", "ref_low", ex=0.5, ey=1.0, nx=0.5, ny=0.0, color="#C24D49", dashed=True, label="< 0.78")
    d.add_edge("pgate", "ref_decoy", ex=0.5, ey=1.0, nx=0.5, ny=0.0, color="#C24D49", dashed=True, label="FY25 Decoy")
    return d


def build_03b_hybrid_rerank() -> DiagramBuilder:
    d = DiagramBuilder("03b-query-intent-hybrid-rerank", "rag-hybrid-03b", "Query Rewrite, Hybrid Retrieval & Rerank", 1420, 420)
    d.add_title("Retrieval Strategies — Query Rewriting, Parallel Dense + BM25 Hybrid, RRF & Reranker")

    d.add_node("q", 32, 184, 134, 72, "User Query", kind="ellipse", palette=PAL_DOC)
    d.add_header(224, 140, 152, "Intent Rewrite")
    d.add_node("rew", 232, 176, 146, 86, "Query\nRewriter", subtitle="Multi-Query", kind="hexagon", palette=PAL_COMPUTE)

    # Parallel lanes
    d.add_node("dense", 488, 78, 156, 108, "Dense Vector\nStore", subtitle="Semantic Recall", kind="cylinder", palette=PAL_COMPUTE)
    d.add_node("bm25", 488, 266, 156, 108, "BM25 Lexical\nIndex", subtitle="Exact Symbols", kind="cylinder", palette=PAL_DATA)

    d.add_header(746, 140, 156, "Rank Fusion")
    d.add_node("rrf", 748, 178, 152, 84, "RRF Fusion", subtitle="k = 60 Blend", kind="process", palette=PAL_STORAGE)

    d.add_header(982, 140, 156, "Fine Scoring")
    d.add_node("rerank", 986, 176, 150, 86, "Cross-Encoder\nReranker", kind="hexagon", palette=PAL_LLM)

    d.add_header(1214, 140, 156, "Top-K Evidence")
    d.add_node("out", 1218, 178, 150, 84, "Ranked Chunks", kind="chunkStack", stack_count=5, palette=PAL_DOC)

    d.add_edge("q", "rew")
    d.add_edge("rew", "dense", ex=1.0, ey=0.35, nx=0.0, ny=0.5, points=[(424, 206), (424, 132)], label="Vectors")
    d.add_edge("rew", "bm25", ex=1.0, ey=0.65, nx=0.0, ny=0.5, points=[(424, 232), (424, 320)], label="Keywords")
    d.add_edge("dense", "rrf", ex=1.0, ey=0.5, nx=0.0, ny=0.35, points=[(694, 132), (694, 207)], label="Top-20")
    d.add_edge("bm25", "rrf", ex=1.0, ey=0.5, nx=0.0, ny=0.65, points=[(694, 320), (694, 233)], label="Top-20")
    d.add_edge("rrf", "rerank", label="Merged")
    d.add_edge("rerank", "out", label="Top-5")
    return d


def build_04_utf16_chunking() -> DiagramBuilder:
    # Mirrors anyscale_01_01 airy horizontal silhouette + UTF-16 span guard
    d = DiagramBuilder("04-utf16-span-chunking", "rag-chunking-04", "UTF-16 Span-Preserving Chunking Pipeline", 1420, 350)
    d.add_title("Data Ingestion & UTF-16 Span Preservation — Exact Byte & Surrogate-Safe Boundaries")

    d.add_node("repo", 32, 138, 128, 86, "Filing\nRepo", kind="cloud", palette=PAL_DOC)
    d.add_node("load", 224, 136, 144, 90, "Load Filings", subtitle="PDF Pages", kind="rect", palette=PAL_DATA)

    d.add_header(424, 94, 160, "Extract Page Texts")
    d.add_node("pages", 436, 132, 136, 98, "Page 1..N", kind="docStack", stack_count=4, palette=PAL_DOC)

    d.add_header(634, 94, 160, "Text Chunking")
    d.add_node("chunks", 644, 134, 140, 94, "Chunk 1..M", subtitle="Offset Locked", kind="chunkStack", stack_count=5, palette=PAL_DOC)

    d.add_header(844, 94, 168, "UTF-16 Boundary")
    d.add_node("guard", 854, 133, 148, 96, "insidePair?\nSpan Guard", kind="rhombus", palette=PAL_STORAGE)

    d.add_header(1062, 94, 152, "Generate Embeddings")
    d.add_node("embed", 1068, 137, 142, 88, "Embedding\nModel", kind="hexagon", palette=PAL_COMPUTE)

    d.add_header(1262, 94, 132, "Store Index")
    d.add_node("store", 1272, 125, 112, 112, "Vector\nStore", kind="cylinder", palette=PAL_STORAGE)

    d.add_edge("repo", "load")
    d.add_edge("load", "pages")
    d.add_edge("pages", "chunks")
    d.add_edge("chunks", "guard", label="Spans")
    d.add_edge("guard", "embed", label="Aligned")
    d.add_edge("embed", "store")
    return d


def build_04b_chunking_comparison() -> DiagramBuilder:
    d = DiagramBuilder("04b-chunking-strategies-comparison", "rag-chunk-cmp-04b", "Anyscale Chunking Strategies Comparison", 1380, 440)
    d.add_title("Data Ingestion Strategies — Comparing Five Chunking Approaches on Financial Filings")

    d.add_node("src", 30, 174, 136, 96, "Raw Filing\nPages", kind="docStack", stack_count=4, palette=PAL_DOC)

    rows = [
        ("s1", "Fixed-Size", "Char / Token Window", "Splits Mid-Table", PAL_NEUTRAL, PAL_GUARD),
        ("s2", "Recursive", "Heading + Paragraph", "Balanced Prose", PAL_COMPUTE, PAL_DATA),
        ("s3", "Semantic", "Cosine Shift Split", "Topic Coherent", PAL_LLM, PAL_DATA),
        ("s4", "Parent-Child", "Small Hit -> Wide Parent", "Rich Surrounding Text", PAL_STORAGE, PAL_DATA),
        ("s5", "Table-Aware", "Preserve Header + Units", "Exact Numeric Cells", PAL_DATA, PAL_DATA),
    ]
    d.add_header(270, 42, 180, "Chunk Strategy")
    d.add_header(560, 42, 220, "Split Mechanism")
    d.add_header(900, 42, 210, "Retrieval Tradeoff")

    for i, (prefix, name, mech, outcome, p_strat, p_out) in enumerate(rows):
        ry = 76 + i * 70
        nid = d.add_node(f"{prefix}_n", 268, ry, 184, 52, name, kind="rect", palette=p_strat, font_size=12.5)
        mid = d.add_node(f"{prefix}_m", 554, ry, 232, 52, mech, kind="process", palette=PAL_DOC, font_size=12.5)
        oid = d.add_node(f"{prefix}_o", 894, ry, 216, 52, outcome, kind="ellipse", palette=p_out, font_size=12.5)
        d.add_edge("src", nid, ex=1.0, ey=0.5, nx=0.0, ny=0.5, points=[(206, 222), (206, ry + 26)])
        d.add_edge(nid, mid)
        d.add_edge(mid, oid)

    d.add_node("rec", 1170, 174, 184, 100, "Recommended", subtitle="Recursive +\nTable-Aware", kind="hexagon", palette=PAL_DATA)
    d.add_edge("s2_o", "rec", ex=1.0, ey=0.5, nx=0.0, ny=0.3, points=[(1140, 172), (1140, 205)])
    d.add_edge("s5_o", "rec", ex=1.0, ey=0.5, nx=0.0, ny=0.7, points=[(1140, 382), (1140, 243)])
    return d


def build_05_prompt_budget_verifier() -> DiagramBuilder:
    # Mirrors anyscale_02_04 + rag_fig_2 + Citation/Budget Verifier Gate
    d = DiagramBuilder("05-prompt-budget-verifier", "rag-prompt-05", "Prompt Assembly, Budget & Verifier Gate", 1420, 390)
    d.add_title("Generation Pipeline — Fixed Prompt Budget, Grounded Synthesis & Post-Generation Verification")

    q = d.add_text(28, 152, 108, 40, "User Request", size=13)
    d.add_node("emb", 184, 130, 134, 84, "Embedding\nModel", kind="hexagon", palette=PAL_COMPUTE)
    d.add_node("vs", 374, 124, 114, 96, "Vector\nStore", kind="cylinder", palette=PAL_STORAGE)
    d.add_node("tmpl", 588, 132, 128, 80, "Prompt\nTemplate", kind="document", palette=PAL_STORAGE)
    d.add_node("rend", 782, 132, 148, 80, "Rendered Prompt", subtitle="<= 1,920 Tokens", kind="process", palette=PAL_COMPUTE)
    d.add_node("llm", 988, 132, 116, 80, "LLM", subtitle="Generator", kind="rect", palette=PAL_LLM)
    d.add_node("ver", 1152, 126, 120, 92, "Verify\nCitations", kind="rhombus", palette=PAL_DATA)

    d.add_node("ok", 1300, 56, 100, 68, "Verified\nAnswer", kind="ellipse", palette=PAL_DATA, font_size=12)
    d.add_node("hold", 1262, 276, 144, 72, "Refusal / Hold", subtitle="UNVERIFIED Draft", kind="ellipse", palette=PAL_GUARD)

    d.add_edge(q, "emb")
    d.add_edge("emb", "vs")
    d.add_edge("vs", "tmpl", label="Relevant\nChunks", offset=(0, -18))
    d.add_edge("tmpl", "rend")
    d.add_edge("rend", "llm")
    d.add_edge("llm", "ver")
    d.add_edge("ver", "ok", ex=0.5, ey=0.0, nx=0.0, ny=0.5, points=[(1212, 90)], label="Pass", offset=(-10, -14))
    d.add_edge("ver", "hold", ex=0.5, ey=1.0, nx=0.0, ny=0.5, points=[(1212, 312)], color="#C24D49", dashed=True, label="Fail / Drift", offset=(-34, -8))
    return d


def build_05b_lost_in_middle() -> DiagramBuilder:
    d = DiagramBuilder("05b-lost-in-the-middle-reordering", "rag-middle-05b", "Lost-in-the-Middle Reordering & Compression", 1380, 400)
    d.add_title("Generation Strategies — Fixing U-Curve Attention Decay via Edge Reordering & Compression")

    d.add_header(36, 70, 170, "Descending Top-K")
    d.add_node("in_chunks", 46, 110, 152, 94, "Ranked Chunks", subtitle="E1 > E2 > E3 > E4", kind="chunkStack", stack_count=5, palette=PAL_DOC)

    d.add_header(260, 70, 190, "Standard Concatenation")
    d.add_node("ucurve", 264, 114, 184, 86, "Middle Drop Zone", subtitle="E2, E3 Under-Attended", kind="rect", palette=PAL_GUARD, dashed=True)

    d.add_header(504, 70, 174, "Edge-First Reorder")
    d.add_node("reorder", 508, 114, 166, 86, "Reorder Context", subtitle="[E1, E3, E4, E2]", kind="process", palette=PAL_COMPUTE)

    d.add_header(782, 70, 166, "Noise Pruning")
    d.add_node("comp", 784, 112, 162, 90, "Prompt\nCompactor", subtitle="Keep Key Spans", kind="hexagon", palette=PAL_STORAGE)

    d.add_header(1008, 70, 150, "LLM Synthesis")
    d.add_node("llm", 1018, 116, 134, 82, "LLM", subtitle="Sharp Focus", kind="rect", palette=PAL_LLM)

    d.add_node("ans", 1214, 120, 140, 74, "Grounded\nAnswer", kind="ellipse", palette=PAL_DATA)

    d.add_pool("pool_note", 264, 248, 888, 114, "Attention Allocation Curve: Highest Weight at Prompt Head & Tail Edges", stroke="#4A7EC7", align="center")
    d.add_node("head", 296, 294, 200, 48, "Start Edge: Rank #1 (E1)", kind="rect", palette=PAL_DATA, font_size=12.5)
    d.add_node("mid", 608, 294, 200, 48, "Center Valley: Rank #4 (E4)", kind="rect", palette=PAL_NEUTRAL, font_size=12.5)
    d.add_node("tail", 920, 294, 200, 48, "End Edge: Rank #2 (E2)", kind="rect", palette=PAL_DATA, font_size=12.5)

    d.add_edge("in_chunks", "ucurve", label="Naive")
    d.add_edge("ucurve", "reorder", label="Mitigate")
    d.add_edge("reorder", "comp", label="Edges Placed")
    d.add_edge("comp", "llm", label="Trimmed")
    d.add_edge("llm", "ans")
    d.add_edge("head", "mid", color="#94A3B8", dashed=True, label="Low")
    d.add_edge("mid", "tail", color="#4B9460", label="Recover")
    return d


def build_06_evaluation_taxonomy() -> DiagramBuilder:
    d = DiagramBuilder("06-evaluation-taxonomy", "rag-eval-06", "Separated Evaluation & Failure Taxonomy", 1400, 430)
    d.add_title("RAG Evaluation Architecture — Decoupled Retrieval vs. Generation Judges & Error Buckets [A-D]")

    d.add_header(28, 144, 148, "Benchmark Set")
    d.add_node("bench", 36, 180, 134, 92, "Labeled Q&A\nDataset", subtitle="PDF Gold Spans", kind="docStack", stack_count=4, palette=PAL_DOC)

    # Top Lane: Retrieval Metrics
    d.add_pool("pool_ret", 242, 54, 1132, 160, "Retrieval Evaluation (Deterministic Index Quality)", stroke="#4A7EC7")
    d.add_node("ret_sys", 272, 108, 168, 82, "Retriever", subtitle="Top-K Chunks", kind="hexagon", palette=PAL_COMPUTE)
    d.add_node("ret_m", 536, 110, 224, 78, "Recall@K / Precision@K", subtitle="MRR & NDCG@K", kind="process", palette=PAL_DATA)
    d.add_node("ret_err", 864, 110, 220, 78, "Buckets [A / B]", subtitle="Corpus Miss / Rank Loss", kind="rect", palette=PAL_GUARD, dashed=True)
    d.add_node("ret_ok", 1170, 114, 180, 70, "Retrieval Gate", kind="ellipse", palette=PAL_DATA)

    # Bottom Lane: Generation Metrics
    d.add_pool("pool_gen", 242, 238, 1132, 166, "Generation Evaluation (Groundedness & Answer Correctness)", stroke="#7C5AA6")
    d.add_node("gen_sys", 272, 294, 168, 82, "Generator", subtitle="Model Response", kind="rect", palette=PAL_LLM)
    d.add_node("gen_j", 536, 292, 224, 86, "Faithfulness &\nCorrectness Judge", kind="hexagon", palette=PAL_LLM)
    d.add_node("gen_err", 864, 294, 220, 82, "Buckets [C / D]", subtitle="Claim Drift / Bad Refusal", kind="rect", palette=PAL_GUARD, dashed=True)
    d.add_node("gen_ok", 1170, 298, 180, 72, "Release Verdict", kind="ellipse", palette=PAL_DATA)

    d.add_edge("bench", "ret_sys", ex=1.0, ey=0.35, nx=0.0, ny=0.5, points=[(204, 212), (204, 149)], label="Queries")
    d.add_edge("bench", "gen_sys", ex=1.0, ey=0.65, nx=0.0, ny=0.5, points=[(204, 240), (204, 335)], label="Context")
    d.add_edge("ret_sys", "ret_m", label="Evaluate")
    d.add_edge("ret_m", "ret_err", color="#C24D49", dashed=True, label="Error")
    d.add_edge("ret_err", "ret_ok", label="Audit")
    d.add_edge("gen_sys", "gen_j", label="Judge")
    d.add_edge("gen_j", "gen_err", color="#C24D49", dashed=True, label="Error")
    d.add_edge("gen_err", "gen_ok", label="Score")
    return d


def build_06b_eval_ray() -> DiagramBuilder:
    # Mirrors rag_fig_3.png cleanly: Online App vs Offline Batch Ray Data CPU + Ray Data LLM GPU Pools
    d = DiagramBuilder("06b-eval-online-vs-batch-ray", "rag-eval-ray-06b", "Online Inference vs Offline Batch Ray Data Evaluation", 1420, 500)
    d.add_title("Offline Batch Evaluation vs. Online Request Path — Ray Data CPU & Ray Data LLM Pools")

    d.add_pool("pool_on", 24, 48, 1372, 134, "Online Request Serving (Never Run Batch Judges Inline)", stroke="#4A7EC7")
    q = d.add_text(44, 108, 114, 40, "Eval Request", size=13)
    d.add_node("on_emb", 224, 90, 142, 76, "Embedding\nModel", kind="hexagon", palette=PAL_COMPUTE)
    d.add_node("on_vs", 456, 84, 114, 88, "Vector\nStore", kind="cylinder", palette=PAL_STORAGE)
    d.add_node("on_tmpl", 666, 92, 132, 72, "Prompt\nTemplate", kind="document", palette=PAL_STORAGE)
    d.add_node("on_llm", 894, 92, 132, 72, "LLM", kind="rect", palette=PAL_LLM)
    d.add_node("on_resp", 1188, 94, 174, 68, "Final Response", kind="ellipse", palette=PAL_DATA)

    d.add_edge(q, "on_emb")
    d.add_edge("on_emb", "on_vs", label="Top-K")
    d.add_edge("on_vs", "on_tmpl", label="Chunks")
    d.add_edge("on_tmpl", "on_llm")
    d.add_edge("on_llm", "on_resp", label="64 Requests")

    # Drop arrows into Ray Batch layer
    d.add_drop_arrow(498, 192, w=32, h=38, fill="#ffffff", stroke="#4B9460")
    d.add_drop_arrow(944, 192, w=32, h=38, fill="#ffffff", stroke="#7C5AA6")

    # Ray Batch Pool
    d.add_pool("pool_ray", 24, 240, 1372, 236, "Offline Batch Evaluation — Ray Data & Ray Data LLM", stroke="#4B9460")
    d.add_pool("pool_cpu", 48, 286, 514, 166, "Ray Data CPU Workers (Retrieval & Exact Metrics)", stroke="#4B9460", fill="#f8fcf8")
    d.add_node("c1", 68, 344, 140, 82, "CPU Worker #1", subtitle="Recall@K / MRR", kind="rect", palette=PAL_DATA)
    d.add_node("c2", 234, 344, 140, 82, "CPU Worker #2", subtitle="Schema Checks", kind="rect", palette=PAL_DATA)
    d.add_node("cn", 400, 344, 140, 82, "CPU Worker #N", subtitle="Span Alignment", kind="rect", palette=PAL_DATA)

    d.add_pool("pool_gpu", 638, 286, 484, 166, "Ray Data LLM GPU Pool (Judge Model)", stroke="#4A7EC7", fill="#f6f9fe")
    d.add_node("g1", 660, 344, 134, 82, "GPU Worker #1", subtitle="Faithfulness", kind="rect", palette=PAL_COMPUTE)
    d.add_node("g2", 812, 344, 134, 82, "GPU Worker #2", subtitle="Correctness", kind="rect", palette=PAL_COMPUTE)
    d.add_node("gn", 964, 344, 134, 82, "GPU Worker #N", subtitle="Judge Batch", kind="rect", palette=PAL_COMPUTE)

    d.add_node("rep", 1204, 336, 162, 96, "Evaluation\nScorecard", subtitle="Parquet / JSON", kind="document", palette=PAL_STORAGE)
    d.add_edge("cn", "g1", label="Filtered", offset=(0, 0))
    d.add_edge("gn", "rep", label="Aggregate", offset=(0, 0))
    return d


def build_07_browser_lifecycle() -> DiagramBuilder:
    d = DiagramBuilder("07-browser-execution-lifecycle", "rag-browser-07", "Browser RAG Worker & Epoch Execution Contract", 1420, 410)
    d.add_title("Client-Side Browser RAG — Worker Isolation, Explicit Opt-In Retrieval & Stale-Write Epoch")

    d.add_node("pdf", 28, 168, 134, 88, "PDF File / Demo", subtitle="Client Bytes", kind="document", palette=PAL_DOC)
    d.add_node("pw", 232, 168, 152, 88, "PDF Worker", subtitle="UTF-16 Chunks", kind="process", palette=PAL_DATA)
    d.add_node("idb", 464, 154, 148, 116, "Browser Store", subtitle="IndexedDB + Cache", kind="cylinder", palette=PAL_STORAGE)

    # Explicit parallel retrieval tracks (NO silent fallback!)
    d.add_node("wgpu", 704, 78, 194, 84, "WebGPU Worker", subtitle="Explicit Dense Path", kind="hexagon", palette=PAL_COMPUTE)
    d.add_node("bm25", 704, 258, 194, 84, "BM25 Engine", subtitle="Opt-In Pure JS", kind="hexagon", palette=PAL_DATA)

    d.add_node("epoch", 988, 168, 166, 88, "Epoch Owner", subtitle="Cancel Old Run", kind="rhombus", palette=PAL_STORAGE)
    d.add_node("ui", 1228, 172, 162, 80, "Verified UI", subtitle="Span Citations", kind="ellipse", palette=PAL_DATA)

    d.add_edge("pdf", "pw", label="Parse")
    d.add_edge("pw", "idb", label="Chunks")
    d.add_edge("idb", "wgpu", ex=1.0, ey=0.35, nx=0.0, ny=0.5, points=[(650, 194), (650, 120)], label="Embed")
    d.add_edge("idb", "bm25", ex=1.0, ey=0.65, nx=0.0, ny=0.5, points=[(650, 229), (650, 300)], label="Opt-In")
    d.add_edge("wgpu", "epoch", ex=1.0, ey=0.5, nx=0.0, ny=0.35, points=[(944, 120), (944, 199)], label="Cosine")
    d.add_edge("bm25", "epoch", ex=1.0, ey=0.5, nx=0.0, ny=0.65, points=[(944, 300), (944, 225)], label="BM25/RRF")
    d.add_edge("epoch", "ui", label="Current")
    return d


def build_08_source_bound_startup() -> DiagramBuilder:
    d = DiagramBuilder("08-source-bound-startup", "rag-startup-08", "Source-Bound Startup Closure & Port Bind", 1380, 380)
    d.add_title("Source-Bound Startup — Cryptographic Artifact Closure Before Binding the HTTP Port")

    d.add_header(32, 70, 152, "Artifact Inputs")
    d.add_node("arts", 40, 102, 136, 92, "Manifest &\nChunks", kind="docStack", stack_count=4, palette=PAL_DOC)

    d.add_header(266, 70, 174, "Integrity Verify")
    d.add_node("hash", 272, 104, 162, 88, "SHA-256 Check", subtitle="Exact Byte Match", kind="process", palette=PAL_STORAGE)

    d.add_header(536, 70, 180, "Provenance Closure")
    d.add_node("gate", 542, 98, 172, 100, "All Clean &\nNo Symlinks?", kind="rhombus", palette=PAL_COMPUTE)

    d.add_header(810, 70, 170, "Immutable State")
    d.add_node("reg", 826, 94, 140, 108, "Corpus\nRegistry", kind="cylinder", palette=PAL_DATA)

    d.add_node("ready", 1074, 108, 256, 80, "Bind HTTP + /readyz", subtitle="Provenance Guaranteed", kind="ellipse", palette=PAL_DATA)
    d.add_node("fail", 530, 272, 196, 74, "Abort Startup", subtitle="Fail Closed (Exit != 0)", kind="ellipse", palette=PAL_GUARD)

    d.add_edge("arts", "hash", label="Read")
    d.add_edge("hash", "gate", label="Digest")
    d.add_edge("gate", "reg", label="Valid")
    d.add_edge("reg", "ready", label="Serve")
    d.add_edge("gate", "fail", ex=0.5, ey=1.0, nx=0.5, ny=0.0, color="#C24D49", dashed=True, label="Tampered / Pending")
    return d


def build_09_structured_data_rag() -> DiagramBuilder:
    d = DiagramBuilder("09-structured-data-rag", "rag-structured-09", "Structured Data RAG — Metadata, Table & SQL Routing", 1420, 440)
    d.add_title("Structured Data RAG — Routing Between Vector Search, Metadata Filter & Table / SQL Sandbox")

    d.add_node("q", 28, 194, 136, 76, "User Query", kind="ellipse", palette=PAL_DOC)
    d.add_header(224, 152, 160, "Query Classifier")
    d.add_node("router", 232, 186, 152, 92, "Intent\nRouter", kind="rhombus", palette=PAL_COMPUTE)

    # 3 distinct clean horizontal lanes
    d.add_node("l_vec", 502, 64, 192, 82, "Vector Search", subtitle="Narrative Prose", kind="cylinder", palette=PAL_COMPUTE)
    d.add_node("l_meta", 502, 190, 192, 82, "Metadata Filter", subtitle="Quarter & Doc Tag", kind="hexagon", palette=PAL_DATA)
    d.add_node("l_sql", 502, 316, 192, 82, "Table / SQL Tool", subtitle="ReportCatalog Grid", kind="process", palette=PAL_STORAGE)

    d.add_node("c_vec", 812, 68, 168, 74, "Prose Spans", kind="chunkStack", stack_count=4, palette=PAL_DOC)
    d.add_node("c_meta", 812, 194, 168, 74, "Scoped Chunks", kind="chunkStack", stack_count=4, palette=PAL_DOC)
    d.add_node("c_sql", 812, 320, 168, 74, "Exact Table Cells", subtitle="Unit + Period", kind="rect", palette=PAL_STORAGE)

    d.add_node("audit", 1068, 190, 144, 82, "Unit & Sign\nAudit", kind="process", palette=PAL_LLM)
    d.add_node("ans", 1268, 194, 128, 74, "Grounded\nAnswer", kind="ellipse", palette=PAL_DATA)

    d.add_edge("q", "router")
    d.add_edge("router", "l_vec", ex=1.0, ey=0.25, nx=0.0, ny=0.5, points=[(436, 209), (436, 105)], label="Open Text")
    d.add_edge("router", "l_meta", label="Period")
    d.add_edge("router", "l_sql", ex=1.0, ey=0.75, nx=0.0, ny=0.5, points=[(436, 255), (436, 357)], label="Numeric")

    d.add_edge("l_vec", "c_vec", label="Hits")
    d.add_edge("l_meta", "c_meta", label="Match")
    d.add_edge("l_sql", "c_sql", label="Query")

    d.add_edge("c_vec", "audit", ex=1.0, ey=0.5, nx=0.0, ny=0.25, points=[(1026, 105), (1026, 210)])
    d.add_edge("c_meta", "audit")
    d.add_edge("c_sql", "audit", ex=1.0, ey=0.5, nx=0.0, ny=0.75, points=[(1026, 357), (1026, 252)])
    d.add_edge("audit", "ans")
    return d


def build_10a_heterogeneous_ingestion_ray() -> DiagramBuilder:
    # Mirrors rag_fig_4.png: Ray Data heterogeneous CPU parse/chunk actors + stateful GPU embed actors + Parquet + Vector DB
    d = DiagramBuilder("10a-heterogeneous-ingestion-ray", "rag-ingest-ray-10a", "Heterogeneous Distributed Ingestion with Ray Data", 1420, 500)
    d.add_title("Scalable Production Ingestion — Heterogeneous Ray Data CPU Parse/Chunk & Stateful GPU Embed Pools")

    d.add_pool("pool_top", 24, 48, 1372, 178, "Ray Data Streaming Execution Pipeline (Backpressure + Fault Tolerance)", stroke="#4B9460")
    d.add_node("repo", 44, 114, 120, 80, "Filings\nBucket", kind="cloud", palette=PAL_DOC)
    d.add_header(214, 76, 152, "Load & Extract")
    d.add_node("ext", 224, 108, 132, 90, "Page Texts", kind="docStack", stack_count=4, palette=PAL_DOC)
    d.add_header(418, 76, 152, "CPU Chunking")
    d.add_node("chk", 426, 112, 136, 84, "Text Chunks", kind="chunkStack", stack_count=5, palette=PAL_DOC)
    d.add_header(676, 76, 166, "Stateful GPU Embed")
    d.add_node("emb", 684, 110, 150, 88, "Embedding\nActors", kind="hexagon", palette=PAL_COMPUTE)
    d.add_node("pq", 936, 114, 138, 80, "Parquet\nCache", kind="document", palette=PAL_STORAGE)
    d.add_node("vdb", 1218, 100, 140, 108, "Vector\nDatabase", subtitle="Bulk Upsert", kind="cylinder", palette=PAL_STORAGE)

    d.add_edge("repo", "ext")
    d.add_edge("ext", "chk")
    d.add_edge("chk", "emb", label="Batch Arrow")
    d.add_edge("emb", "pq", label="Shards")
    d.add_edge("pq", "vdb", label="Index Write")

    # Hollow drop-arrows to heterogeneous CPU / GPU pools
    d.add_drop_arrow(364, 238, w=32, h=38, fill="#ffffff", stroke="#4B9460")
    d.add_drop_arrow(744, 238, w=32, h=38, fill="#ffffff", stroke="#4A7EC7")

    d.add_pool("pool_cpu", 24, 286, 608, 188, "CPU Worker Pool (flat_map Parse + Chunk)", stroke="#4B9460", fill="#f8fcf8")
    d.add_node("cpu1", 48, 344, 164, 100, "CPU Worker #1", subtitle="PyMuPDF + Split", kind="rect", palette=PAL_DATA)
    d.add_node("cpu2", 246, 344, 164, 100, "CPU Worker #2", subtitle="UTF-16 Offsets", kind="rect", palette=PAL_DATA)
    d.add_node("cpun", 444, 344, 164, 100, "CPU Worker #N", subtitle="Auto-Scaled", kind="rect", palette=PAL_DATA)

    d.add_pool("pool_gpu", 666, 286, 730, 188, "GPU Actor Pool (Stateful Micro-Batch Inference)", stroke="#4A7EC7", fill="#f6f9fe")
    d.add_node("gpu1", 694, 344, 200, 100, "GPU Worker #1", subtitle="Model Pinned Once", kind="rect", palette=PAL_COMPUTE)
    d.add_node("gpu2", 930, 344, 200, 100, "GPU Worker #2", subtitle="FP16 Vector Batch", kind="rect", palette=PAL_COMPUTE)
    d.add_node("gpun", 1166, 344, 200, 100, "GPU Worker #N", subtitle="Zero Cold Reload", kind="rect", palette=PAL_COMPUTE)
    return d


def build_10b_serving_prefix_cache() -> DiagramBuilder:
    d = DiagramBuilder("10b-serving-prefix-multilevel-cache", "rag-serving-cache-10b", "Prefix-Affinity Routing & Multi-Level Cache", 1420, 470)
    d.add_title("Scalable Serving — Prefix-Cache Affinity Routing, vLLM KV Reuse & Multi-Level Caches")

    d.add_node("q", 28, 130, 130, 74, "Incoming\nQuery", kind="ellipse", palette=PAL_DOC)
    d.add_node("lookup", 232, 120, 164, 94, "Multi-Level\nCache Hit?", kind="rhombus", palette=PAL_STORAGE)
    d.add_node("router", 494, 124, 166, 86, "Prefix-Affinity\nRouter", subtitle="Hash System + Docs", kind="hexagon", palette=PAL_COMPUTE)

    # Replica pool safely below the y=48 fast-hit arc
    d.add_pool("pool_rep", 748, 74, 412, 206, "vLLM Replica Pool (Automatic Prefix Cache)", stroke="#4A7EC7", fill="#f6f9fe")
    d.add_node("r1", 776, 118, 168, 64, "Replica #1", subtitle="KV Prefix Warm", kind="rect", palette=PAL_COMPUTE, font_size=12.5)
    d.add_node("r2", 968, 118, 168, 64, "Replica #2", subtitle="KV Prefix Warm", kind="rect", palette=PAL_COMPUTE, font_size=12.5)
    d.add_node("rn", 872, 200, 168, 60, "Replica #N", subtitle="TTFT Cut <= 70%", kind="rect", palette=PAL_DATA, font_size=12.5)

    d.add_node("out", 1236, 130, 156, 76, "Streamed\nResponse", kind="ellipse", palette=PAL_DATA)

    # Multi-Level Cache tiers & Invalidation Bus (left/right cleanly clear of L1/L2/L3 upward arrows)
    d.add_pool("pool_cache", 24, 314, 1372, 134, "Cache Tiers & Invalidation", stroke="#C28E2C", fill="#fffdf6", align="right")
    d.add_node("l1", 60, 360, 232, 68, "L1 Embed Cache", subtitle="Repeated Queries", kind="cylinder", palette=PAL_STORAGE, font_size=12.5)
    d.add_node("l2", 380, 360, 250, 68, "L2 Semantic Cache", subtitle="High-Cosine Hits", kind="cylinder", palette=PAL_STORAGE, font_size=12.5)
    d.add_node("l3", 718, 360, 250, 68, "L3 KV Block Cache", subtitle="Shared Prompt Prefix", kind="cylinder", palette=PAL_COMPUTE, font_size=12.5)
    d.add_node("inv", 1072, 360, 290, 68, "Invalidation Bus", subtitle="Index Version Bump / TTL", kind="process", palette=PAL_GUARD, font_size=12.5)

    d.add_edge("q", "lookup")
    d.add_edge("lookup", "router", label="Miss")
    d.add_edge("lookup", "out", ex=0.5, ey=0.0, nx=0.5, ny=0.0, points=[(314, 48), (1314, 48)], color="#4B9460", label="Fast Hit", offset=(-140, 0))
    d.add_edge("router", "r1", ex=1.0, ey=0.5, nx=0.0, ny=0.5, label="Pin")
    d.add_edge("r2", "out", ex=1.0, ey=0.5, nx=0.0, ny=0.45, points=[(1190, 150), (1190, 164)], label="Tokens")

    d.add_edge("l1", "lookup", ex=0.5, ey=0.0, nx=0.35, ny=1.0, points=[(176, 260), (289, 260)], dashed=True, label="Read")
    d.add_edge("l2", "lookup", ex=0.5, ey=0.0, nx=0.65, ny=1.0, points=[(505, 260), (339, 260)], dashed=True, label="Lookup")
    d.add_edge("l3", "rn", ex=0.5, ey=0.0, nx=0.5, ny=1.0, dashed=True, label="Reuse", offset=(0, -6))
    d.add_edge("inv", "l3", ex=0.0, ey=0.5, nx=1.0, ny=0.5, color="#C24D49", dashed=True, label="Purge")
    return d


ALL_BUILDERS = [
    build_01_rag_architecture,
    build_01b_two_lifecycles,
    build_02_contract_api_flow,
    build_03_ranking_vs_threshold,
    build_03b_hybrid_rerank,
    build_04_utf16_chunking,
    build_04b_chunking_comparison,
    build_05_prompt_budget_verifier,
    build_05b_lost_in_middle,
    build_06_evaluation_taxonomy,
    build_06b_eval_ray,
    build_07_browser_lifecycle,
    build_08_source_bound_startup,
    build_09_structured_data_rag,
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
