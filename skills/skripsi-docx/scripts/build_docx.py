#!/usr/bin/env python3
"""CLI entrypoint for OOP FILKOM UB v3.0 & RDMC .docx builders."""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

# Ensure sibling `builders` package resolves regardless of current working directory
sys.path.insert(0, str(Path(__file__).resolve().parent))

from builders import (
    BaseDocxBuilder,
    PraproposalBuilder,
    ProposalBuilder,
    RdmcBuilder,
    SkripsiBuilder,
)

BUILDERS: dict[str, type[BaseDocxBuilder]] = {
    "praproposal": PraproposalBuilder,
    "proposal": ProposalBuilder,
    "skripsi": SkripsiBuilder,
    "rdmc": RdmcBuilder,
}


def load_json(path: str) -> dict:
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def main() -> None:
    parser = argparse.ArgumentParser(description="Build FILKOM UB / RDMC .docx from JSON input.")
    parser.add_argument("doc_type", choices=tuple(BUILDERS.keys()))
    parser.add_argument("--input", required=True, help="Path to JSON data file")
    parser.add_argument("--output", required=True, help="Output .docx path")
    parser.add_argument("--template", default="", help="Optional custom template path")
    args = parser.parse_args()

    data = load_json(args.input)
    os.makedirs(os.path.dirname(os.path.abspath(args.output)), exist_ok=True)

    builder_cls = BUILDERS[args.doc_type]
    builder = builder_cls(template_path=args.template or None)
    for warn in builder.build(data, args.output):
        print(f"WARNING: {warn}")

    print(f"OK: generated {args.output}")


if __name__ == "__main__":
    main()
