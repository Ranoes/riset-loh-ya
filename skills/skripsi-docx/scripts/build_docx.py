#!/usr/bin/env python3
"""CLI entrypoint for OOP FILKOM UB v3.0 & RDMC .docx builders."""

from __future__ import annotations

import argparse
import json
import os
import subprocess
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


def _update_fields_via_word_com(docx_path: str) -> bool:
    """Refresh TOC, TOF, and field page numbers headless via Microsoft Word COM on Windows."""
    if os.name != "nt":
        return False
    abs_path = os.path.abspath(docx_path)
    try:
        import win32com.client  # type: ignore[import-not-found]

        word = win32com.client.DispatchEx("Word.Application")
        word.Visible = False
        word.DisplayAlerts = 0
        doc = None
        try:
            doc = word.Documents.Open(abs_path)
            doc.Fields.Update()
            for toc in doc.TablesOfContents:
                toc.Update()
            for tof in doc.TablesOfFigures:
                tof.Update()
            doc.Save()
            return True
        finally:
            if doc is not None:
                doc.Close(SaveChanges=False)
            word.Quit()
    except ImportError:
        escaped = abs_path.replace("'", "''")
        ps_script = (
            "$w = New-Object -ComObject Word.Application; "
            "$w.Visible = $false; $w.DisplayAlerts = 0; "
            f"$d = $w.Documents.Open('{escaped}'); "
            "try { $d.Fields.Update() | Out-Null; "
            "foreach ($t in $d.TablesOfContents) { $t.Update() }; "
            "foreach ($f in $d.TablesOfFigures) { $f.Update() }; "
            "$d.Save() } finally { $d.Close($false); $w.Quit() }"
        )
        res = subprocess.run(
            ["powershell", "-NoProfile", "-Command", ps_script],
            capture_output=True,
            text=True,
        )
        return res.returncode == 0


def main() -> None:
    parser = argparse.ArgumentParser(description="Build FILKOM UB / RDMC .docx from JSON input.")
    parser.add_argument("doc_type", choices=tuple(BUILDERS.keys()))
    parser.add_argument("--input", required=True, help="Path to JSON data file")
    parser.add_argument("--output", required=True, help="Output .docx path")
    parser.add_argument("--template", default="", help="Optional custom template path")
    parser.add_argument(
        "--update-fields",
        action="store_true",
        help="Refresh TOC/TOF/SEQ fields via Microsoft Word COM after building (Windows + pywin32)",
    )
    args = parser.parse_args()

    data = load_json(args.input)
    os.makedirs(os.path.dirname(os.path.abspath(args.output)), exist_ok=True)

    builder_cls = BUILDERS[args.doc_type]
    builder = builder_cls(template_path=args.template or None)
    for warn in builder.build(data, args.output):
        print(f"WARNING: {warn}")

    if args.update_fields:
        if _update_fields_via_word_com(args.output):
            print("OK: updated Word fields (TOC/TOF/SEQ)")
        else:
            print("WARNING: --update-fields skipped (requires Windows Microsoft Word)")

    print(f"OK: generated {args.output}")


if __name__ == "__main__":
    main()
