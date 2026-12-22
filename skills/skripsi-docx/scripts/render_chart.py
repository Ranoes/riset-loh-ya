#!/usr/bin/env python3
"""Standalone deterministic matplotlib chart CLI for .docx and LaTeX Bab 4 figures."""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from builders.chart import ChartRenderer


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Render a deterministic 300 DPI statistical chart from a JSON spec."
    )
    parser.add_argument("--spec", required=True, help="Path to chart JSON specification")
    parser.add_argument("--output", required=True, help="Output PNG file path")
    parser.add_argument("--latex", action="store_true", help="Print ready-to-insert LaTeX figure snippet")
    parser.add_argument("--caption", default="", help="Optional figure caption (used with --latex)")
    parser.add_argument("--label", default="fig:chart", help="Optional LaTeX \\label (used with --latex)")
    args = parser.parse_args()

    with open(args.spec, "r", encoding="utf-8") as f:
        spec = json.load(f)

    out_abs = os.path.abspath(args.output)
    out_dir = os.path.dirname(out_abs)
    spec["output_path"] = out_abs

    warnings: list[str] = []
    renderer = ChartRenderer(warnings=warnings)
    result = renderer.render(spec, out_dir=out_dir, name_hint=Path(out_abs).stem)
    for w in warnings:
        print(f"WARNING: {w}")
    if not result:
        sys.exit(1)

    print(f"OK: rendered {result}")
    if args.latex:
        rel_name = Path(result).name
        cap = args.caption or spec.get("caption") or spec.get("title") or "Visualisasi hasil analisis"
        print(
            "\n\\begin{figure}[ht]\n"
            "    \\centering\n"
            f"    \\includegraphics[width=0.85\\textwidth]{{babs/images/{rel_name}}}\n"
            f"    \\caption{{{cap}}}\n"
            f"    \\label{{{args.label}}}\n"
            "\\end{figure}"
        )


if __name__ == "__main__":
    main()
