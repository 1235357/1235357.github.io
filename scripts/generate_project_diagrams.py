"""Generate 4 Kunling/Anyscale-style 2-panel Draw.io XML diagrams and compile portable SVGs.

Each diagram uses the portfolio's Sunlit Paper + Forest Ink editorial palette,
strictly excludes internal IPs/paths/secrets, and compiles through
`scripts/render_drawio_svg.py` with embedded pinned Manrope typography.
"""
from __future__ import annotations

from dataclasses import dataclass
from html import escape
from pathlib import Path
import sys
import xml.etree.ElementTree as ET

REPO_ROOT = Path(__file__).resolve().parents[1]
FIGURES_DIR = REPO_ROOT / "figures"
sys.path.insert(0, str(Path(__file__).resolve().parent))

import render_drawio_svg as renderer  # noqa: E402


@dataclass(frozen=True)
class Box:
    cid: str
    title: str
    subtitle: str
    fill: str
    stroke: str
    ink: str = "#1a2e1f"


@dataclass(frozen=True)
class Edge:
    cid: str
    src: str
    tgt: str
    label: str
    color: str
    exit_x: float = 0.5
    exit_y: float = 1.0
    entry_x: float = 0.5
    entry_y: float = 0.0
    dashed: bool = False


@dataclass(frozen=True)
class DiagramSpec:
    stem: str
    title: str
    subtitle: str
    left_heading: str
    left_accent: str
    left_boxes: tuple[Box, Box, Box, Box]
    right_heading: str
    right_accent: str
    right_boxes: tuple[Box, Box, Box, Box]
    edges: tuple[Edge, ...]
    legend: str


def _cell_value(title: str, subtitle: str) -> str:
    return f"<b>{escape(title)}</b><br/>{escape(subtitle)}"


def build_drawio_xml(spec: DiagramSpec) -> str:
    width, height = 1440, 700
    cells: list[str] = [
        '<mxCell id="0"/>',
        '<mxCell id="1" parent="0"/>',
        # Header title & subtitle
        (
            f'<mxCell id="hdr_title" value="{escape(spec.title, quote=True)}" '
            'style="text;html=1;align=left;verticalAlign=middle;fontSize=20;fontStyle=1;fontColor=#1a2e1f;" '
            'vertex="1" parent="1">'
            '<mxGeometry x="28" y="14" width="1384" height="28" as="geometry"/></mxCell>'
        ),
        (
            f'<mxCell id="hdr_sub" value="{escape(spec.subtitle, quote=True)}" '
            'style="text;html=1;align=left;verticalAlign=middle;fontSize=12;fontColor=#47594b;" '
            'vertex="1" parent="1">'
            '<mxGeometry x="28" y="42" width="1384" height="22" as="geometry"/></mxCell>'
        ),
        # Left & Right panel containers
        (
            f'<mxCell id="lane_left" value="{escape(spec.left_heading, quote=True)}" '
            f'style="rounded=1;arcSize=4;whiteSpace=wrap;html=1;fillColor=#faf7f0;strokeColor={spec.left_accent};'
            'strokeWidth=2;align=left;verticalAlign=top;spacingLeft=16;spacingTop=10;fontSize=14;fontStyle=1;'
            f'fontColor={spec.left_accent};" vertex="1" parent="1">'
            '<mxGeometry x="24" y="76" width="676" height="574" as="geometry"/></mxCell>'
        ),
        (
            f'<mxCell id="lane_right" value="{escape(spec.right_heading, quote=True)}" '
            f'style="rounded=1;arcSize=4;whiteSpace=wrap;html=1;fillColor=#faf7f0;strokeColor={spec.right_accent};'
            'strokeWidth=2;align=left;verticalAlign=top;spacingLeft=16;spacingTop=10;fontSize=14;fontStyle=1;'
            f'fontColor={spec.right_accent};" vertex="1" parent="1">'
            '<mxGeometry x="740" y="76" width="676" height="574" as="geometry"/></mxCell>'
        ),
    ]

    ys = (126, 260, 394, 528)
    for box, y in zip(spec.left_boxes, ys):
        val = escape(_cell_value(box.title, box.subtitle), quote=True)
        cells.append(
            f'<mxCell id="{box.cid}" value="{val}" '
            f'style="rounded=1;arcSize=8;whiteSpace=wrap;html=1;fillColor={box.fill};'
            f'strokeColor={box.stroke};strokeWidth=1.8;align=center;verticalAlign=middle;'
            f'fontSize=12;fontColor={box.ink};" vertex="1" parent="1">'
            f'<mxGeometry x="58" y="{y}" width="608" height="78" as="geometry"/></mxCell>'
        )

    for box, y in zip(spec.right_boxes, ys):
        val = escape(_cell_value(box.title, box.subtitle), quote=True)
        cells.append(
            f'<mxCell id="{box.cid}" value="{val}" '
            f'style="rounded=1;arcSize=8;whiteSpace=wrap;html=1;fillColor={box.fill};'
            f'strokeColor={box.stroke};strokeWidth=1.8;align=center;verticalAlign=middle;'
            f'fontSize=12;fontColor={box.ink};" vertex="1" parent="1">'
            f'<mxGeometry x="774" y="{y}" width="608" height="78" as="geometry"/></mxCell>'
        )

    for edge in spec.edges:
        dash = "dashed=1;dashPattern=8 4;" if edge.dashed else ""
        cells.append(
            f'<mxCell id="{edge.cid}" value="{escape(edge.label, quote=True)}" '
            f'style="edgeStyle=orthogonalEdgeStyle;rounded=0;html=1;strokeColor={edge.color};'
            f'strokeWidth=2.2;{dash}fontSize=11;fontColor=#1a2e1f;'
            f'exitX={edge.exit_x};exitY={edge.exit_y};entryX={edge.entry_x};entryY={edge.entry_y};" '
            f'edge="1" parent="1" source="{edge.src}" target="{edge.tgt}">'
            '<mxGeometry relative="1" as="geometry"/></mxCell>'
        )

    # Bottom footer legend
    cells.append(
        f'<mxCell id="ftr_legend" value="{escape(spec.legend, quote=True)}" '
        'style="text;html=1;align=left;verticalAlign=middle;fontSize=11;fontColor=#47594b;" '
        'vertex="1" parent="1">'
        '<mxGeometry x="28" y="662" width="1384" height="24" as="geometry"/></mxCell>'
    )

    xml_body = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        f'<mxfile host="app.diagrams.net" modified="2026-12-10T00:00:00.000Z" agent="generate_project_diagrams.py" version="24.7.17">\n'
        f'  <diagram id="{spec.stem}" name="Architecture">\n'
        f'    <mxGraphModel dx="1440" dy="700" grid="1" gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" '
        f'fold="1" page="1" pageScale="1" pageWidth="{width}" pageHeight="{height}" background="#f5f1e8">\n'
        '      <root>\n'
        + "\n".join("        " + c for c in cells)
        + "\n      </root>\n"
        "    </mxGraphModel>\n"
        "  </diagram>\n"
        "</mxfile>\n"
    )
    ET.fromstring(xml_body)
    return xml_body


SPECS: tuple[DiagramSpec, ...] = (
    DiagramSpec(
        stem="weflow-harness-architecture",
        title="WeFlow-Harness v6.3.0 — 3-Tier Decoupled Runtime & Fail-Closed RBAC Retrieval",
        subtitle="Strict separation between desktop adapters, symmetric scope isolation, SQL-level RBAC retrieval, and 34-tool MCP governance.",
        left_heading="A · Edge Adapters, Symmetric Scope Matrix & Context Isolation",
        left_accent="#1f5b42",
        left_boxes=(
            Box(
                "wf_a1",
                "Edge Desktop Adapters (Zero Core Imports)",
                "Client Bridge / UIA / Webhook -> Typed Envelope + Heartbeat Telemetry",
                "#ffffff",
                "#1f5b42",
            ),
            Box(
                "wf_a2",
                "Symmetric Two-Way Scope Matrix (Fail-Closed)",
                "Inbound & Outbound Group / Contact Allowlists Enforced Before Inference",
                "#eaf4ee",
                "#1f5b42",
            ),
            Box(
                "wf_a3",
                "LosslessContextLedger + PowerContextEngine",
                "Per-Session Isolation · Thread Compaction · Forwarded Chat Record Parsing",
                "#ffffff",
                "#002fa7",
            ),
            Box(
                "wf_a4",
                "Approval Gate & Redacted Audit Log",
                "Dry-Run Diffs · Explicit Human Confirmation · Deterministic Exit Status",
                "#fff5ef",
                "#b83c0c",
            ),
        ),
        right_heading="B · SQL-Level 4-Tier RBAC Hybrid RAG, 34-Tool MCP & Verification Lab",
        right_accent="#002fa7",
        right_boxes=(
            Box(
                "wf_b1",
                "SQL-Level 4-Tier RBAC Filter (Pre-Scoring)",
                "Role Visibility Predicate Applied Inside SQL Before Vector or BM25 Ranking",
                "#edf2ff",
                "#002fa7",
            ),
            Box(
                "wf_b2",
                "Hybrid BM25 + Dense RRF (k=60) & 0-Token Abstention",
                "Monotonic Provenance Ranking · Refuses Cleanly When Support Falls Below Gate",
                "#ffffff",
                "#002fa7",
            ),
            Box(
                "wf_b3",
                "34-Tool JSON-RPC 2.0 MCP Server + RoleToolPruner",
                "Least-Privilege Per-Role Tool Projection · AST Cross-File Merge Gate",
                "#eaf4ee",
                "#1f5b42",
            ),
            Box(
                "wf_b4",
                "5-Stage Browser Verification Lab (Python Parity)",
                "Scope Matrix · RBAC RAG · Context Ledger · MCP Pruner · Growth Dispatch",
                "#fcf7e6",
                "#7a5f00",
            ),
        ),
        edges=(
            Edge("wf_e1", "wf_a1", "wf_a2", "① Typed event", "#1f5b42"),
            Edge("wf_e2", "wf_a2", "wf_a3", "② Scope allowed", "#1f5b42"),
            Edge("wf_e3", "wf_a3", "wf_a4", "③ Grounded draft", "#b83c0c"),
            Edge("wf_e4", "wf_b1", "wf_b2", "④ Allowed rows only", "#002fa7"),
            Edge("wf_e5", "wf_b2", "wf_b3", "⑤ Verified spans", "#002fa7"),
            Edge("wf_e6", "wf_b3", "wf_b4", "⑥ Parity checks", "#1f5b42", dashed=True),
        ),
        legend="Solid arrows: runtime enforcement boundaries. Dashed arrow: browser-parity verification harness (Apache-2.0 showcase; foundation by Yingda Yu & contributors).",
    ),
    DiagramSpec(
        stem="osef-evidence-fusion",
        title="OSEF (arXiv:2607.29401) — One-Step Evidence Fusion vs. Early Hard Selection",
        subtitle="Cross-Video Scene Procedure Planning (CVSPP): jointly retrieve supporting video, localize temporal span, and decode exact action sequence.",
        left_heading="A · Soft Evidence Lattice & Joint Interval-Plan Pooling",
        left_accent="#1f5b42",
        left_boxes=(
            Box(
                "os_a1",
                "Answer-Redacted Start–Goal Query + K Candidate Videos",
                "Typed Hard Negatives: Same-Task Wrong Video, Wrong Span, Distractor Task",
                "#ffffff",
                "#1f5b42",
            ),
            Box(
                "os_a2",
                "Query-Conditioned Evidence Lattice (K × M Windows)",
                "Retains Full Soft Distribution Over All Candidate Spans (No Hard Argmax Lock)",
                "#eaf4ee",
                "#1f5b42",
            ),
            Box(
                "os_a3",
                "Token-Global Evidence Adapter (OSEF)",
                "Planning Supervision Reshapes Soft Evidence Even When Top-1 Retrieval Misses",
                "#edf2ff",
                "#002fa7",
            ),
            Box(
                "os_a4",
                "Overlapping-Interval Pooling & FULL-SR Output",
                "Pools Mass Across Overlapping Same-Video Spans Supporting Identical Action Plan",
                "#fcf7e6",
                "#7a5f00",
            ),
        ),
        right_heading="B · Causal Attribution, Leakage Gate & Bottleneck Decomposition",
        right_accent="#002fa7",
        right_boxes=(
            Box(
                "os_b1",
                "11-Source Benchmark + Fail-Closed Leakage Gate",
                "Quarantines Failing Data Lineages Rather Than Relaxing Leakage Thresholds",
                "#ffffff",
                "#002fa7",
            ),
            Box(
                "os_b2",
                "Causal Masking Proof (48 High-Attn vs. 48 Random / 64)",
                "High-Attn Mask: PLAN-SR 65.74% -> 24.89% | Random: 65.60% (Identical R@1)",
                "#fff5ef",
                "#b83c0c",
            ),
            Box(
                "os_b3",
                "Matched COIN / CrossTask Gains (+2.9 to +10.7 FULL-SR)",
                "Ranks #1 Across All 6 Benchmark Cells Certified as Method-Rankable",
                "#eaf4ee",
                "#1f5b42",
            ),
            Box(
                "os_b4",
                "Error Decomposition: Retrieval vs. Plan Horizon",
                "Same-Task R@1: 99.20% -> 28.15% | 3->4 Steps: -17.81 to -22.70 FULL-SR",
                "#ffffff",
                "#4f46e5",
            ),
        ),
        edges=(
            Edge("os_e1", "os_a1", "os_a2", "① Score K×M spans", "#1f5b42"),
            Edge("os_e2", "os_a2", "os_a3", "② Soft lattice", "#002fa7"),
            Edge("os_e3", "os_a3", "os_a4", "③ Pool same plan", "#7a5f00"),
            Edge("os_e4", "os_b1", "os_b2", "④ Frozen retriever", "#002fa7"),
            Edge("os_e5", "os_b2", "os_b3", "⑤ Causal planning gain", "#b83c0c"),
            Edge("os_e6", "os_b3", "os_b4", "⑥ Horizon audit", "#4f46e5", dashed=True),
        ),
        legend="First-author paper (Zhentong Ye; advisors Prof. Gaurav Gupta & Prof. Bin Li). FULL-SR requires exact video, temporal IoU, and complete ordered action plan jointly.",
    ),
    DiagramSpec(
        stem="heterogeneous-inference-control-plane",
        title="Heterogeneous Local LLM Inference & Multi-Agent Control Plane",
        subtitle="Sanitized systems architecture: 125B-A6B MoE on 24GB GPU + 250GB DDR5 RAM, 3-tier failover bus, 0-token gates, and burst media.",
        left_heading="A · Heterogeneous Memory Hierarchy & 3-Tier Failover Bus",
        left_accent="#1f5b42",
        left_boxes=(
            Box(
                "hs_a1",
                "Unified OpenAI-Compatible Routing Gateway",
                "Zero-Downtime Hot Switch · Circuit Breaker · Health Telemetry",
                "#ffffff",
                "#1f5b42",
            ),
            Box(
                "hs_a2",
                "Tier 1 · Primary High-Throughput Cluster Endpoint",
                "262K Context Production Lane (High-Reasoning Default Route)",
                "#eaf4ee",
                "#1f5b42",
            ),
            Box(
                "hs_a3",
                "Tier 2 · Single 24GB GPU + 250GB DDR5 Hot Standby",
                "125B-A6B MoE: Hot Expert Slots in VRAM + Pinned RAM Experts + 262K INT8 KV",
                "#edf2ff",
                "#002fa7",
            ),
            Box(
                "hs_a4",
                "Tier 3 · Local Quantized Continuity Pool",
                "Graceful Degradation When Upstream Links Undergo Maintenance",
                "#fcf7e6",
                "#7a5f00",
            ),
        ),
        right_heading="B · 5-Layer SOP Orchestration, 0-Token Gates & Burst Media",
        right_accent="#b83c0c",
        right_boxes=(
            Box(
                "hs_b1",
                "5-Layer Agent SOP + Isolated Git Worktree Pool",
                "Architect -> Worker -> Objective Gate -> Independent Reviewer -> Owner Sign-Off",
                "#ffffff",
                "#b83c0c",
            ),
            Box(
                "hs_b2",
                "0-Token Objective Script Gates & AST Merge Queue",
                "Accepts Only Exit-Code 0 (Build, Unit Tests, Secret & Cross-File AST Scan)",
                "#fff5ef",
                "#b83c0c",
            ),
            Box(
                "hs_b3",
                "Zero-Idle-VRAM Burst Media Engine (0 MiB Idle)",
                "Launches Diffusion / Vision Pipelines On Demand; Releases Full GPU Memory",
                "#eaf4ee",
                "#1f5b42",
            ),
            Box(
                "hs_b4",
                "Recursive Improvement Loop & Watermark Brake",
                "Converts Failed Gate Receipts Into SOP Rules · Pauses Dispatch at Watermark",
                "#edf2ff",
                "#002fa7",
            ),
        ),
        edges=(
            Edge("hs_e1", "hs_a1", "hs_a2", "① Primary route", "#1f5b42"),
            Edge("hs_e2", "hs_a2", "hs_a3", "② Failover on timeout", "#002fa7", dashed=True),
            Edge("hs_e3", "hs_a3", "hs_a4", "③ Emergency fallback", "#7a5f00", dashed=True),
            Edge("hs_e4", "hs_b1", "hs_b2", "④ Worktree PR diff", "#b83c0c"),
            Edge("hs_e5", "hs_b2", "hs_b3", "⑤ Verified assets", "#1f5b42"),
            Edge("hs_e6", "hs_b3", "hs_b4", "⑥ Gate receipts", "#002fa7", dashed=True),
        ),
        legend="Sanitized production systems architecture co-developed at Spartina Technology (co-authored with Founder & Architect Yingda Yu). Zero private hosts or client data disclosed.",
    ),
    DiagramSpec(
        stem="debate-engine-architecture",
        title="DebateEngine v0.2.0 & ReviewReceipt — Structured Critique & Blind Evaluation",
        subtitle="Pairing schema-enforced adversarial multi-agent review with position-masked human evaluation ballots.",
        left_heading="A · DebateEngine (PyPI v0.2.0) — Typed Multi-Agent Cross-Critique",
        left_accent="#1f5b42",
        left_boxes=(
            Box(
                "db_a1",
                "Pydantic v2 Task, Rubric & Claim Schema",
                "Enforces Typed Evidence Citations & Risk Levels; Rejects Unstructured Output",
                "#ffffff",
                "#1f5b42",
            ),
            Box(
                "db_a2",
                "Independent Proposals + Mandatory Devil's Advocate",
                "Rotated Adversarial Critic Challenges Consensus Assumptions Every Round",
                "#eaf4ee",
                "#1f5b42",
            ),
            Box(
                "db_a3",
                "Cross-Critique Matrix & Minority Preservation",
                "Dissenting Evidence Survives Synthesis Instead of Being Averaged Away",
                "#fff5ef",
                "#b83c0c",
            ),
            Box(
                "db_a4",
                "Deterministic JSON Receipt & GitHub SARIF Export",
                "Integrates Directly Into CI Pull-Request Code Scanning & Release Gates",
                "#edf2ff",
                "#002fa7",
            ),
        ),
        right_heading="B · ReviewReceipt (DeepSpace) — Order-Masked Blind Human Review",
        right_accent="#4f46e5",
        right_boxes=(
            Box(
                "db_b1",
                "Candidate Batch Ingestion (React + Hono)",
                "Strips Model Names, Timestamps & Prompt Lineage Before Reviewer Display",
                "#ffffff",
                "#4f46e5",
            ),
            Box(
                "db_b2",
                "Per-Reviewer Randomized Position Masking (/blind)",
                "Neutralizes Left/Right Position Bias & Brand Anchoring Across Raters",
                "#f3f2ff",
                "#4f46e5",
            ),
            Box(
                "db_b3",
                "Structured Rubric & Mandatory Defect Rationale",
                "Requires Explicit Failure Tags & Span Notes Before Ballot Commit",
                "#eaf4ee",
                "#1f5b42",
            ),
            Box(
                "db_b4",
                "Verifiable Ballot Receipt & Adjudication Export",
                "Reproducible Human Preference Ledger for Release Sign-Off Audits",
                "#fcf7e6",
                "#7a5f00",
            ),
        ),
        edges=(
            Edge("db_e1", "db_a1", "db_a2", "① Typed prompts", "#1f5b42"),
            Edge("db_e2", "db_a2", "db_a3", "② Cross-critique", "#b83c0c"),
            Edge("db_e3", "db_a3", "db_a4", "③ SARIF + dissent", "#002fa7"),
            Edge("db_e4", "db_b1", "db_b2", "④ Strip metadata", "#4f46e5"),
            Edge("db_e5", "db_b2", "db_b3", "⑤ Blind scoring", "#1f5b42"),
            Edge("db_e6", "db_b3", "db_b4", "⑥ Ballot receipt", "#7a5f00"),
        ),
        legend="Open-source evaluation tools authored by Zhentong Ye: DebateEngine (PyPI / GitHub Action) and ReviewReceipt (React / Hono blind workspace).",
    ),
)


def main() -> None:
    data_uri, ofl_text = renderer.load_pinned_typography()
    for spec in SPECS:
        drawio_path = FIGURES_DIR / f"{spec.stem}.drawio"
        svg_path = FIGURES_DIR / f"{spec.stem}.svg"
        drawio_xml = build_drawio_xml(spec)
        with drawio_path.open("w", encoding="utf-8", newline="\n") as fh:
            fh.write(drawio_xml)
        svg_text = renderer.render_drawio_to_svg(drawio_path, data_uri=data_uri, ofl_text=ofl_text)
        with svg_path.open("w", encoding="utf-8", newline="\n") as fh:
            fh.write(svg_text)
        print(f"Generated {drawio_path.name} ({drawio_path.stat().st_size} B) -> {svg_path.name} ({svg_path.stat().st_size} B)")


if __name__ == "__main__":
    main()
