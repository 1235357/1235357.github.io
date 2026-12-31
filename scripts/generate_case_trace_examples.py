"""Export or verify the resume case-study mechanism diagrams in Draw.io, SVG, and Excalidraw."""
from __future__ import annotations

import argparse
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from scripts import generate_project_diagrams as diagrams
from scripts.generate_serving_examples import export


CASE_TRACE_BUILDERS = (
    diagrams.build_qwen_controller_handle_vs_order,
    diagrams.build_artisk_shared_intake_citation_gate,
    diagrams.build_spartina_studio_3d_pbr_verification,
    diagrams.build_spartina_v26_cinema_curator_gate,
    diagrams.build_heterogeneous_dynamic_gpu_switch,
    diagrams.build_sales_lead_scorecard_decoupling,
)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="regenerate the case-trace files")
    args = parser.parse_args()
    files: dict[str, bytes] = {}
    for builder in CASE_TRACE_BUILDERS:
        files.update(export(builder()))
    stale: list[str] = []
    for name, contents in files.items():
        target = ROOT / "figures" / name
        if args.write:
            target.write_bytes(contents)
        if not target.is_file() or target.read_bytes() != contents:
            stale.append(str(target))
    if stale:
        raise SystemExit("Missing or stale case-trace drawing files:\n" + "\n".join(stale))
    print(f"All {len(CASE_TRACE_BUILDERS)} case-trace diagrams match their sources in Draw.io, SVG, and Excalidraw.")


if __name__ == "__main__":
    main()
