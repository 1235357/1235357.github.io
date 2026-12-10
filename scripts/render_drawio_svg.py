"""Deterministic stdlib Kunling Geng / Anyscale 2-panel Draw.io XML -> SVG compiler.

Renders Draw.io XML (`mxfile`/`mxGraphModel`) into standalone portable SVG
with embedded pinned Manrope font bytes and exact OFL license metadata.
"""
from __future__ import annotations

import argparse
import base64
from dataclasses import dataclass
from html import escape, unescape
from html.parser import HTMLParser
from pathlib import Path
import re
import xml.etree.ElementTree as ET

REPO_ROOT = Path(__file__).resolve().parents[1]
FIGURES_DIR = REPO_ROOT / "figures"
ASSETS_TYPOGRAPHY = REPO_ROOT / "assets" / "typography"

FORBIDDEN_LEAK_RE = re.compile(
    r"(?<!\d)(?:192\.168\.\d+|10\.33\.\d+|/(?:data|home|opt)/[A-Za-z0-9._-]+|(?i:[a-z]:\\(?:Users|Desktop)\\[^\s\"'<>]+)|(?<![0-9a-zA-Z])\.(?:18|141|15)(?=[:/\s\"',)\x60]|$))"
    r"|EasyConnect|elephant-goldfish|c3dgx\d*",
)


@dataclass(frozen=True)
class TextSpan:
    text: str
    bold: bool = False
    italic: bool = False
    code: bool = False
    color: str | None = None


class _HtmlLiteParser(HTMLParser):
    """Parse safe Draw.io HTML-lite value strings into styled text lines."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=False)
        self.lines: list[list[TextSpan]] = [[]]
        self.bold_depth = 0
        self.italic_depth = 0
        self.code_depth = 0
        self.color_stack: list[str] = []

    def _newline(self) -> None:
        self.lines.append([])

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        t = tag.lower()
        if t in ("b", "strong"):
            self.bold_depth += 1
        elif t in ("i", "em"):
            self.italic_depth += 1
        elif t == "code":
            self.code_depth += 1
        elif t == "font":
            col = dict(attrs).get("color")
            if col:
                self.color_stack.append(col.strip())
        elif t == "br":
            self._newline()
        elif t in ("div", "p") and self.lines[-1]:
            self._newline()

    def handle_endtag(self, tag: str) -> None:
        t = tag.lower()
        if t in ("b", "strong") and self.bold_depth > 0:
            self.bold_depth -= 1
        elif t in ("i", "em") and self.italic_depth > 0:
            self.italic_depth -= 1
        elif t == "code" and self.code_depth > 0:
            self.code_depth -= 1
        elif t == "font" and self.color_stack:
            self.color_stack.pop()
        elif t in ("div", "p") and self.lines[-1]:
            self._newline()

    def handle_data(self, data: str) -> None:
        self._push_text(data)

    def handle_entityref(self, name: str) -> None:
        if name == "nbsp":
            self._push_text("\u00a0")
        else:
            self._push_text(unescape(f"&{name};"))

    def handle_charref(self, name: str) -> None:
        self._push_text(unescape(f"&#{name};"))

    def _push_text(self, chunk: str) -> None:
        parts = chunk.replace("\r\n", "\n").replace("\r", "\n").split("\n")
        for idx, part in enumerate(parts):
            if idx > 0:
                self._newline()
            if not part:
                continue
            self.lines[-1].append(
                TextSpan(
                    text=part,
                    bold=self.bold_depth > 0,
                    italic=self.italic_depth > 0,
                    code=self.code_depth > 0,
                    color=self.color_stack[-1] if self.color_stack else None,
                )
            )


def _parse_html_lines(raw_value: str) -> list[list[TextSpan]]:
    parser = _HtmlLiteParser()
    parser.feed(raw_value or "")
    parser.close()
    lines = parser.lines
    while lines and not lines[-1]:
        lines.pop()
    return lines or [[]]


def _line_plain_text(line: list[TextSpan]) -> str:
    return "".join(span.text for span in line)


def _parse_style(style_str: str) -> dict[str, str]:
    out: dict[str, str] = {}
    for item in (style_str or "").split(";"):
        token = item.strip()
        if not token:
            continue
        if "=" in token:
            k, v = token.split("=", 1)
            out[k.strip()] = v.strip()
        else:
            out[token] = "1"
    return out


def _color_id(hex_color: str) -> str:
    return re.sub(r"[^0-9a-zA-Z]", "", hex_color or "333333") or "333333"


def _rects_overlap(
    a: tuple[float, float, float, float],
    b: tuple[float, float, float, float],
    pad: float = 0.0,
) -> bool:
    return (
        a[0] < b[2] + pad
        and a[2] > b[0] - pad
        and a[1] < b[3] + pad
        and a[3] > b[1] - pad
    )


def _clamp_pill_center(
    cx: float,
    cy: float,
    lbl_w: float,
    lbl_h: float,
    width: int,
    height: int,
) -> tuple[float, float]:
    min_x = 42.0 + lbl_w / 2.0
    max_x = float(width) - 18.0 - lbl_w / 2.0
    min_y = 48.0 + lbl_h / 2.0
    max_y = float(height) - 36.0 - lbl_h / 2.0
    clamped_x = min(max(cx, min_x), max_x) if min_x <= max_x else cx
    clamped_y = min(max(cy, min_y), max_y) if min_y <= max_y else cy
    return clamped_x, clamped_y


def _choose_edge_pill(
    mx: float,
    my: float,
    lbl_w: float,
    lbl_h: float,
    width: int,
    height: int,
    obstacle_rects: list[tuple[float, float, float, float]],
    placed_pills: list[tuple[float, float, float, float]],
) -> tuple[float, float]:
    def _pill_for(cx: float, cy: float) -> tuple[float, float, float, float]:
        return (cx - lbl_w / 2.0, cy - lbl_h / 2.0, cx + lbl_w / 2.0, cy + lbl_h / 2.0)

    candidates: list[tuple[float, float]] = [(mx, my)]
    mid_pill = _pill_for(mx, my)
    hit_boxes = [r for r in obstacle_rects if _rects_overlap(mid_pill, r, pad=2.0)]
    if hit_boxes:
        top_y = min(r[1] for r in hit_boxes)
        bot_y = max(r[3] for r in hit_boxes)
        candidates.extend(
            [
                (mx, top_y - lbl_h / 2.0 - 4.0),
                (mx, bot_y + lbl_h / 2.0 + 4.0),
            ]
        )

    for dx in (0.0, -70.0, 70.0, -130.0, 130.0):
        for dy in (-22.0, 22.0, -40.0, 40.0, 0.0):
            candidates.append((mx + dx, my + dy))

    for raw_cx, raw_cy in candidates:
        cx, cy = _clamp_pill_center(raw_cx, raw_cy, lbl_w, lbl_h, width, height)
        pill = _pill_for(cx, cy)
        if any(_rects_overlap(pill, vr, pad=2.0) for vr in obstacle_rects):
            continue
        if any(_rects_overlap(pill, pr, pad=2.0) for pr in placed_pills):
            continue
        return cx, cy

    return _clamp_pill_center(mx, my, lbl_w, lbl_h, width, height)


def _render_tspans(
    line: list[TextSpan],
    default_color: str,
    base_bold: bool = False,
) -> str:
    if not line:
        return "&#160;"
    parts: list[str] = []
    for span in line:
        attrs: list[str] = []
        if span.bold and not base_bold:
            attrs.append('font-weight="700"')
        elif not span.bold and base_bold:
            attrs.append('font-weight="400"')
        if span.italic:
            attrs.append('font-style="italic"')
        if span.code:
            attrs.append("font-family=\"'Cascadia Code',Consolas,ui-monospace,monospace\"")
        if span.color:
            attrs.append(f'fill="{escape(span.color)}"')
        elif span.code and not base_bold:
            attrs.append(f'fill="{escape(default_color)}"')
        attr_str = (" " + " ".join(attrs)) if attrs else ""
        # Render circled step digits (①..⑨) via system UI font so they stay crisp alongside Manrope.
        sub_parts = re.split(r"([\u2460-\u2473])", span.text)
        for sub in sub_parts:
            if not sub:
                continue
            if len(sub) == 1 and "\u2460" <= sub <= "\u2473":
                parts.append(
                    f'<tspan font-family="\'Segoe UI Symbol\',\'Segoe UI\',Arial,sans-serif" '
                    f'font-weight="700"{(" fill=\"" + escape(span.color) + "\"") if span.color else ""}>{escape(sub)}</tspan>'
                )
            else:
                parts.append(f"<tspan{attr_str}>{escape(sub)}</tspan>")
    return "".join(parts)


def _anchor_point(box: tuple[float, float, float, float], ax: float, ay: float) -> tuple[float, float]:
    x, y, w, h = box
    return (x + ax * w, y + ay * h)


def _resolve_edge_points(
    src_box: tuple[float, float, float, float] | None,
    tgt_box: tuple[float, float, float, float] | None,
    style: dict[str, str],
    waypoints: list[tuple[float, float]],
) -> list[tuple[float, float]]:
    ex = float(style.get("exitX", "0.5"))
    ey = float(style.get("exitY", "1.0"))
    nx = float(style.get("entryX", "0.5"))
    ny = float(style.get("entryY", "0.0"))

    if waypoints and src_box is None and tgt_box is None:
        return waypoints

    p0 = _anchor_point(src_box, ex, ey) if src_box else waypoints[0]
    p1 = _anchor_point(tgt_box, nx, ny) if tgt_box else waypoints[-1]

    if waypoints:
        pts = [p0, *waypoints, p1]
    elif abs(p0[0] - p1[0]) < 1.5 or abs(p0[1] - p1[1]) < 1.5:
        pts = [p0, p1]
    elif ex in (0.0, 1.0) and nx in (0.0, 1.0):
        mid_x = (p0[0] + p1[0]) / 2.0
        pts = [p0, (mid_x, p0[1]), (mid_x, p1[1]), p1]
    elif ey in (0.0, 1.0) and ny in (0.0, 1.0):
        mid_y = (p0[1] + p1[1]) / 2.0
        pts = [p0, (p0[0], mid_y), (p1[0], mid_y), p1]
    elif ex in (0.0, 1.0) and ny in (0.0, 1.0):
        pts = [p0, (p1[0], p0[1]), p1]
    else:
        pts = [p0, (p0[0], p1[1]), p1]

    # Deduplicate near-identical consecutive waypoints cleanly
    cleaned: list[tuple[float, float]] = []
    for pt in pts:
        if not cleaned or abs(pt[0] - cleaned[-1][0]) > 0.5 or abs(pt[1] - cleaned[-1][1]) > 0.5:
            cleaned.append(pt)
    return cleaned


def load_pinned_typography() -> tuple[str, str]:
    font_bytes = (ASSETS_TYPOGRAPHY / "Manrope-Variable.ttf").read_bytes()
    ofl_text = (ASSETS_TYPOGRAPHY / "Manrope-OFL.txt").read_text(encoding="utf-8")
    data_uri = "data:font/ttf;base64," + base64.b64encode(font_bytes).decode("ascii")
    return data_uri, ofl_text


def render_drawio_to_svg(drawio_path: Path, data_uri: str | None = None, ofl_text: str | None = None) -> str:
    if data_uri is None or ofl_text is None:
        data_uri, ofl_text = load_pinned_typography()

    raw_xml = drawio_path.read_text(encoding="utf-8")
    leak = FORBIDDEN_LEAK_RE.search(raw_xml)
    if leak:
        raise ValueError(f"{drawio_path.name}: forbidden token {leak.group(0)!r}")
    if "\u2197" in raw_xml:
        raise ValueError(f"{drawio_path.name}: forbidden U+2197 arrow")

    root = ET.fromstring(raw_xml)
    model = root.find(".//mxGraphModel")
    if model is None:
        raise ValueError(f"Missing mxGraphModel in {drawio_path}")

    width = int(float(model.attrib.get("pageWidth", "1440")))
    height = int(float(model.attrib.get("pageHeight", "720")))
    bg = model.attrib.get("background", "#ffffff")

    vertices: list[tuple[str, str, dict[str, str], float, float, float, float]] = []
    vertex_boxes: dict[str, tuple[float, float, float, float]] = {}
    edges: list[tuple[str, str, str | None, str | None, dict[str, str], list[tuple[float, float]], tuple[float, float] | None]] = []

    for cell in root.findall(".//mxCell"):
        cid = cell.attrib.get("id", "")
        style = _parse_style(cell.attrib.get("style", ""))
        val = cell.attrib.get("value", "")
        geo = cell.find("mxGeometry")
        if cell.attrib.get("vertex") == "1" and geo is not None:
            box = (
                float(geo.attrib["x"]),
                float(geo.attrib["y"]),
                float(geo.attrib["width"]),
                float(geo.attrib["height"]),
            )
            vertices.append((cid, val, style, *box))
            vertex_boxes[cid] = box
        elif cell.attrib.get("edge") == "1" and geo is not None:
            pts: list[tuple[float, float]] = []
            arr = geo.find("Array[@as='points']")
            if arr is not None:
                for pt in arr.findall("mxPoint"):
                    pts.append((float(pt.attrib["x"]), float(pt.attrib["y"])))
            offset_el = geo.find("mxPoint[@as='offset']")
            offset = (
                (float(offset_el.attrib.get("x", "0")), float(offset_el.attrib.get("y", "0")))
                if offset_el is not None
                else None
            )
            edges.append((cid, val, cell.attrib.get("source"), cell.attrib.get("target"), style, pts, offset))

    resolved_edges: list[tuple[str, str, dict[str, str], list[tuple[float, float]], tuple[float, float] | None]] = []
    for cid, val, src_id, tgt_id, style, waypoints, offset in edges:
        pts = _resolve_edge_points(
            vertex_boxes.get(src_id or ""),
            vertex_boxes.get(tgt_id or ""),
            style,
            waypoints,
        )
        if len(pts) >= 2:
            resolved_edges.append((cid, val, style, pts, offset))

    edge_colors = sorted({s.get("strokeColor", "#333333") for _, _, s, _, _ in resolved_edges} | {"#333333", "#666666", "#b85450"})
    defs_lines = [
        f'  <marker id="arrow-{_color_id(col)}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6.5" markerHeight="6.5" orient="auto">'
        f'<path d="M 0 1 L 10 5 L 0 9 z" fill="{escape(col)}"/></marker>'
        for col in edge_colors
    ]

    svg_parts: list[str] = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-label="{escape(drawio_path.stem)}">',
        f'<metadata id="manrope-font-license">{escape(ofl_text)}</metadata>',
        "<defs>",
        f'  <style id="embedded-portfolio-font">@font-face{{font-family:Manrope;src:url("{data_uri}") format("truetype");font-weight:200 800;font-style:normal;font-display:swap}}'
        " text{font-family:Manrope,'Segoe UI',Arial,sans-serif;}</style>",
        *defs_lines,
        "</defs>",
        f'<rect x="0" y="0" width="{width}" height="{height}" fill="{escape(bg)}"/>',
    ]

    obstacle_rects: list[tuple[float, float, float, float]] = []

    for cid, val, style, x, y, w, h in vertices:
        fill = style.get("fillColor", "#ffffff")
        stroke = style.get("strokeColor", "#6c8ebf")
        stroke_w = style.get("strokeWidth", "1.8")
        ink = style.get("fontColor", "#172033")
        fsize = float(style.get("fontSize", "12"))
        is_bold = style.get("fontStyle") == "1"
        dash_pat = style.get("dashPattern", "8 4").strip()
        is_dashed = style.get("dashed") == "1"
        dash_attr = f' stroke-dasharray="{escape(dash_pat)}"' if is_dashed else ""
        is_container = (
            fill == "none"
            or cid in ("panel", "tiers", "legend", "title", "hdr_title", "hdr_sub", "ftr_legend")
            or cid.startswith("lane")
        )

        # Text-only headers / titles / legends
        if "text" in style:
            lines = _parse_html_lines(val)
            align = style.get("align", "left")
            anchor = "middle" if align == "center" else "end" if align == "right" else "start"
            tx = x + w / 2.0 if anchor == "middle" else (x + w - 4.0 if anchor == "end" else x)
            line_h = fsize * 1.35
            total_h = len(lines) * line_h
            start_y = y + (h - total_h) / 2.0 + fsize * 0.85
            nodes = []
            for idx, line in enumerate(lines):
                nodes.append(
                    f'<text x="{tx:.1f}" y="{start_y + idx * line_h:.1f}" text-anchor="{anchor}" '
                    f'font-size="{fsize:.0f}"{" font-weight=\"700\"" if is_bold else ""} fill="{escape(ink)}">'
                    f'{_render_tspans(line, ink, base_bold=is_bold)}</text>'
                )
            svg_parts.append(f'<g data-vertex="{escape(cid)}">{"".join(nodes)}</g>')
            continue

        # Rotated vertical swimlane title strip
        if style.get("horizontal") == "0":
            cx, cy = x + w / 2.0, y + h / 2.0
            rx = "3" if style.get("rounded") != "1" else "6"
            rect_fill = "none" if fill == "none" else fill
            svg_parts.append(
                f'<g data-vertex="{escape(cid)}">'
                f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx}" '
                f'fill="{escape(rect_fill)}" stroke="{escape(stroke)}" stroke-width="{escape(stroke_w)}"/>'
                f'<text x="{cx:.1f}" y="{cy:.1f}" text-anchor="middle" dominant-baseline="central" '
                f'font-size="{fsize:.0f}" font-weight="700" fill="{escape(ink)}" '
                f'transform="rotate(-90 {cx:.1f} {cy:.1f})">{escape(val)}</text></g>'
            )
            continue

        # Rhombus decision diamond
        if "rhombus" in style:
            cx, cy = x + w / 2.0, y + h / 2.0
            pts_attr = f"{cx:.1f},{y:.1f} {x + w:.1f},{cy:.1f} {cx:.1f},{y + h:.1f} {x:.1f},{cy:.1f}"
            lines = _parse_html_lines(val)
            line_h = fsize * 1.34
            total_h = len(lines) * line_h
            start_y = cy - total_h / 2.0 + fsize * 0.85
            text_nodes = []
            for idx, line in enumerate(lines):
                text_nodes.append(
                    f'<text x="{cx:.1f}" y="{start_y + idx * line_h:.1f}" text-anchor="middle" '
                    f'font-size="{fsize:.0f}" fill="{escape(ink)}">{_render_tspans(line, ink, base_bold=is_bold)}</text>'
                )
            svg_parts.append(
                f'<g data-vertex="{escape(cid)}">'
                f'<polygon points="{pts_attr}" fill="{escape(fill)}" stroke="{escape(stroke)}" stroke-width="{escape(stroke_w)}"{dash_attr}/>'
                f'{"".join(text_nodes)}</g>'
            )
            obstacle_rects.append((x, y, x + w, y + h))
            continue

        # Rectangular / rounded node or swimlane / container
        rect_fill = "none" if fill == "none" else fill
        arc_size = float(style.get("arcSize", "8"))
        if style.get("rounded") == "1":
            rx = min(20.0, min(w, h) * (arc_size / 100.0) if arc_size >= 15 else 8.0)
        else:
            rx = 0.0

        rect_el = (
            f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" '
            f'rx="{rx:.1f}" fill="{escape(rect_fill)}" stroke="{escape(stroke)}" '
            f'stroke-width="{escape(stroke_w)}"{dash_attr}/>'
        )
        lines = _parse_html_lines(val) if val else []
        text_nodes = []
        if lines and _line_plain_text(lines[0]) or len(lines) > 1:
            align = style.get("align", "center")
            valign = style.get("verticalAlign", "middle")
            pad_left = float(style.get("spacingLeft", style.get("spacing", "10")))
            pad_top = float(style.get("spacingTop", "6"))
            anchor = "start" if align == "left" else "end" if align == "right" else "middle"
            tx = x + pad_left if anchor == "start" else (x + w - pad_left if anchor == "end" else x + w / 2.0)
            line_h = fsize * 1.38
            total_h = len(lines) * line_h
            if valign == "top":
                start_y = y + pad_top + fsize * 1.02
            else:
                start_y = y + (h - total_h) / 2.0 + fsize * 0.88
            for idx, line in enumerate(lines):
                text_nodes.append(
                    f'<text x="{tx:.1f}" y="{start_y + idx * line_h:.1f}" text-anchor="{anchor}" '
                    f'font-size="{fsize:.0f}"{" font-weight=\"700\"" if is_bold else ""} fill="{escape(ink)}">'
                    f'{_render_tspans(line, ink, base_bold=is_bold)}</text>'
                )

        svg_parts.append(f'<g data-vertex="{escape(cid)}">{rect_el}{"".join(text_nodes)}</g>')
        if not is_container:
            obstacle_rects.append((x, y, x + w, y + h))

    # Render edges & collision-free numbered pills
    placed_pills: list[tuple[float, float, float, float]] = []
    for cid, val, style, pts, offset in resolved_edges:
        col = style.get("strokeColor", "#333333")
        stroke_w = float(style.get("strokeWidth", "2.5"))
        dash_pat = style.get("dashPattern", "8 4").strip()
        dash_attr = f' stroke-dasharray="{escape(dash_pat)}"' if style.get("dashed") == "1" else ""
        pts_str = " ".join(f"{px:.1f},{py:.1f}" for px, py in pts)

        pill_svg = ""
        if val:
            lines = _parse_html_lines(val)
            best_mid = ((pts[0][0] + pts[1][0]) / 2.0, (pts[0][1] + pts[1][1]) / 2.0)
            best_len = -1.0
            for p1, p2 in zip(pts, pts[1:]):
                seg = abs(p2[0] - p1[0]) + abs(p2[1] - p1[1])
                if seg > best_len:
                    best_len = seg
                    best_mid = ((p1[0] + p2[0]) / 2.0, (p1[1] + p2[1]) / 2.0)
            mx, my = best_mid
            if offset is not None:
                mx += offset[0]
                my += offset[1]

            efont = float(style.get("fontSize", "11"))
            max_chars = max(len(_line_plain_text(line)) for line in lines)
            lbl_w = max(62.0, max_chars * (efont * 0.60) + 20.0)
            line_h = efont * 1.34
            lbl_h = max(22.0, len(lines) * line_h + 10.0)

            cx, cy = _choose_edge_pill(mx, my, lbl_w, lbl_h, width, height, obstacle_rects, placed_pills)
            placed_pills.append((cx - lbl_w / 2.0, cy - lbl_h / 2.0, cx + lbl_w / 2.0, cy + lbl_h / 2.0))

            t_start_y = cy - (len(lines) * line_h) / 2.0 + efont * 0.88
            text_els = []
            for idx, line in enumerate(lines):
                text_els.append(
                    f'<text x="{cx:.1f}" y="{t_start_y + idx * line_h:.1f}" text-anchor="middle" '
                    f'font-size="{efont:.0f}" fill="#1a2e1f">{_render_tspans(line, "#1a2e1f")}</text>'
                )
            pill_svg = (
                f'<rect x="{cx - lbl_w / 2.0:.1f}" y="{cy - lbl_h / 2.0:.1f}" '
                f'width="{lbl_w:.1f}" height="{lbl_h:.1f}" rx="4" fill="#faf7f0" '
                f'stroke="#cfc8b8" stroke-width="1"/>' + "".join(text_els)
            )

        svg_parts.append(
            f'<g data-edge="{escape(cid)}">'
            f'<polyline points="{pts_str}" fill="none" stroke="{escape(col)}" '
            f'stroke-width="{stroke_w:.1f}"{dash_attr} marker-end="url(#arrow-{_color_id(col)})"/>'
            f'{pill_svg}</g>'
        )

    svg_parts.append("</svg>")
    svg_text = "\n".join(svg_parts) + "\n"
    ET.fromstring(svg_text)
    return svg_text


def compile_directory(figures_dir: Path = FIGURES_DIR, names: list[str] | None = None) -> list[Path]:
    data_uri, ofl_text = load_pinned_typography()
    targets = (
        [figures_dir / f"{stem}.drawio" for stem in names]
        if names
        else sorted(figures_dir.glob("*.drawio"))
    )
    outputs: list[Path] = []
    for drawio_path in targets:
        svg_text = render_drawio_to_svg(drawio_path, data_uri=data_uri, ofl_text=ofl_text)
        out_path = drawio_path.with_suffix(".svg")
        with out_path.open("w", encoding="utf-8", newline="\n") as fh:
            fh.write(svg_text)
        outputs.append(out_path)
    return outputs


def main() -> None:
    parser = argparse.ArgumentParser(description="Compile Kunling 2-panel Draw.io XML files to portable SVGs.")
    parser.add_argument("stems", nargs="*", help="Optional figure stems (default: all 01-..06-*.drawio)")
    args = parser.parse_args()
    stems = args.stems or [
        "01-rag-anyscale-architecture",
        "02-contract-api-flow",
        "03-ranking-vs-threshold",
        "04-utf16-span-chunking",
        "05-prompt-budget-verifier",
        "06-evaluation-taxonomy",
    ]
    paths = compile_directory(FIGURES_DIR, stems)
    for p in paths:
        print(f"Compiled {p.relative_to(REPO_ROOT)} ({p.stat().st_size} B)")


if __name__ == "__main__":
    main()
