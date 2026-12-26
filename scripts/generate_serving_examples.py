"""Export only the two public worked examples, or check their reproducibility.

From the portfolio root, run python -B scripts/generate_serving_examples.py
to verify the three local formats. Use --write to regenerate them here.
--compare DIRECTORY also checks the independently published SVG and Excalidraw
copies, read-only. Nothing outside this repository is ever published or edited.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from editable_diagrams import editable_scene
from scripts import generate_project_diagrams as diagrams


def native_scene(doc: diagrams.DiagramDoc, svg: str) -> bytes:
    """Turn the actual export into editable boxes, text and straight arrows."""
    root = ET.fromstring(svg)
    # Page border, metadata and font definitions are not editable objects.
    root[:] = root.findall("{*}g")
    edges = {e.id: e for e in doc.edges}
    for group in root:
        if key := group.get("data-edge"):
            group.set("data-edge-from", edges[key].source)
            group.set("data-edge-to", edges[key].target)
        elif group.get("data-shape") == "rect":
            # Use a native sketch rectangle instead of tracing its bent outline.
            box = group.find("{*}path")
            box.tag = "rect"
            box.attrib.pop("d")
            box.attrib.update(zip(("x", "y", "width", "height"), group.get("data-bbox").split(",")))
        for label in group.findall("{*}text"):
            label.text = "".join(label.itertext())
            label[:] = []

    scene = json.loads(editable_scene(root, doc.stem))
    objects = scene["elements"]
    # Every primitive has exactly one native counterpart in these examples.
    for item, node in zip(objects, (n for group in root for n in group), strict=True):
        if item["type"] == "text":
            if item["text"] != node.text:
                raise ValueError(f"{doc.stem} lost a label in the editable drawing")
            item["strokeColor"] = node.get("fill")
        else:
            item.update(roughness=1, strokeColor=node.get("stroke"), strokeWidth=1.8)
        if item["x"] < 0 or item["x"] + item["width"] > doc.width:
            raise ValueError(f"{doc.stem} exceeds the page width at {item.get('text', item['id'])}")
    scene["appState"]["viewBackgroundColor"] = diagrams.PAPER_BG
    return json.dumps(scene, ensure_ascii=False, separators=(",", ":")).encode()


def export(doc: diagrams.DiagramDoc) -> dict[str, bytes]:
    with TemporaryDirectory() as scratch:
        drawing = Path(scratch) / f"{doc.stem}.drawio"
        drawing.write_bytes(diagrams.build_drawio_xml(doc).encode())
        warnings = []
        svg = diagrams.renderer.render_drawio_to_svg(drawing, overflow_warnings=warnings)
        errors = diagrams.renderer.validate_svg_and_drawio(drawing, svg, warnings)
        errors.extend(diagrams._strict_node_and_pill_audit(doc.stem, svg))
        if errors:
            raise ValueError("\n".join(errors))
        return {
            drawing.name: drawing.read_bytes(),
            f"{doc.stem}.svg": svg.encode(),
            f"{doc.stem}.excalidraw": native_scene(doc, svg),
        }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="regenerate the six portfolio files")
    parser.add_argument("--compare", type=Path, help="read-only directory of SVG and Excalidraw copies")
    args = parser.parse_args()
    files = {
        **export(diagrams.build_heterogeneous_control_plane()),
        **export(diagrams.build_qwen_kv_speculative_serving()),
    }
    stale = []
    for name, contents in files.items():
        target = ROOT / "figures" / name
        if args.write:
            target.write_bytes(contents)
        copies = [target]
        if args.compare and target.suffix != ".drawio":
            copies.append(args.compare / name)
        for path in copies:
            if not path.is_file() or path.read_bytes() != contents:
                stale.append(str(path))
    if stale:
        raise SystemExit("Missing or stale drawing files\n" + "\n".join(stale))
    print("Both worked examples match their sources in all requested formats.")


if __name__ == "__main__":
    main()
