#!/usr/bin/env python3
"""Build a formal black-and-white Calibri 1-sheet A4 Landscape 3-panel trifold booklet (6 panels)."""

from __future__ import annotations

import argparse
from typing import Any

import docx
from docx.enum.section import WD_ORIENT
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Cm

from survey_docx_helpers import (
    GRAY,
    add_bottom_rule,
    add_run,
    apply_calibri_normal_style,
    cell_para,
    ensure_parent_dir,
    load_json,
    set_cell_margins,
    set_cell_shading,
    set_panel_borders,
    set_row_cant_split,
)


def _panel_tag(cell: Any, text: str) -> None:
    p = cell_para(cell, before=0, after=3, ls=1.0, align=WD_ALIGN_PARAGRAPH.RIGHT, first=True)
    add_run(p, text, bold=True, size=7.5, color=GRAY)


def _section_title(cell: Any, title: str, first: bool = False) -> None:
    p = cell_para(cell, before=4 if not first else 0, after=3, ls=1.08, first=first)
    add_run(p, title, bold=True, size=10.0)
    add_bottom_rule(p, sz="6")


def _bullet(cell: Any, lead: str, text: str, symbol: str = "• ") -> None:
    p = cell_para(cell, before=1, after=2, ls=1.10, align=WD_ALIGN_PARAGRAPH.LEFT)
    p.paragraph_format.left_indent = Cm(0.35)
    p.paragraph_format.first_line_indent = Cm(-0.35)
    add_run(p, symbol, bold=True, size=8.5)
    if lead:
        add_run(p, f"{lead}: ", bold=True, size=8.5)
    add_run(p, text, size=8.5)


def _box_note(cell: Any, title: str, body: str) -> None:
    p = cell_para(cell, before=4, after=2, ls=1.10)
    add_run(p, f"[{title}] ", bold=True, size=8.5)
    add_run(p, body, size=8.3)


def _create_panel_table(doc: docx.Document) -> list[Any]:
    tbl = doc.add_table(rows=1, cols=3)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    row = tbl.rows[0]
    set_row_cant_split(row)
    widths = [9.4, 9.4, 9.4]
    cells = []
    for ci in range(3):
        c = row.cells[ci]
        c.width = Cm(widths[ci])
        c.vertical_alignment = WD_ALIGN_VERTICAL.TOP
        set_cell_margins(c, top=120, bottom=120, left=130, right=130)
        set_panel_borders(c, outer=True, fold_right=(ci < 2), fold_left=(ci > 0))
        cells.append(c)
    return cells


def _render_generic_panel(cell: Any, panel: dict[str, Any], *, is_cover: bool = False) -> None:
    tag = str(panel.get("tag", ""))
    if tag:
        _panel_tag(cell, tag)

    if is_cover:
        inst = str(panel.get("institusi", ""))
        if inst:
            p = cell_para(cell, before=4, after=4, ls=1.08, align=WD_ALIGN_PARAGRAPH.CENTER, first=not bool(tag))
            add_run(p, inst, bold=True, size=8.5, color=GRAY)
        p_t = cell_para(cell, before=12, after=4, ls=1.10, align=WD_ALIGN_PARAGRAPH.CENTER)
        add_run(p_t, str(panel.get("judul", "PANDUAN SISTEM")).upper(), bold=True, size=14.0)
        sub = str(panel.get("subjudul", ""))
        if sub:
            p_s = cell_para(cell, before=0, after=8, ls=1.10, align=WD_ALIGN_PARAGRAPH.CENTER)
            add_run(p_s, sub, italic=True, size=9.5)
        add_bottom_rule(p_s if sub else p_t, sz="12")
        ringkas = str(panel.get("ringkasan", ""))
        if ringkas:
            p_r = cell_para(cell, before=8, after=6, ls=1.12, align=WD_ALIGN_PARAGRAPH.JUSTIFY)
            add_run(p_r, ringkas, size=9.0)
        for item in panel.get("poin", []):
            _bullet(cell, str(item.get("label", "")), str(item.get("isi", "")))
        kaki = str(panel.get("catatan_kaki", ""))
        if kaki:
            p_k = cell_para(cell, before=10, after=0, ls=1.08, align=WD_ALIGN_PARAGRAPH.CENTER)
            add_run(p_k, kaki, bold=True, size=8.2)
        return

    blocks = panel.get("blok", [])
    for bi, blk in enumerate(blocks):
        _section_title(cell, str(blk.get("judul", "")), first=(bi == 0 and not bool(tag)))
        intro = str(blk.get("pengantar", ""))
        if intro:
            p_i = cell_para(cell, before=1, after=2, ls=1.10, align=WD_ALIGN_PARAGRAPH.JUSTIFY)
            add_run(p_i, intro, size=8.5)
        for it_idx, item in enumerate(blk.get("poin", []), start=1):
            sym = f"{it_idx}. " if blk.get("bernourut", False) else "• "
            if isinstance(item, dict):
                _bullet(cell, str(item.get("label", "")), str(item.get("isi", "")), symbol=sym)
            else:
                _bullet(cell, "", str(item), symbol=sym)
        note = str(blk.get("kotak_catatan", ""))
        if note:
            set_cell_shading(cell, "FAFAFA")
            _box_note(cell, str(blk.get("label_catatan", "Catatan")), note)


def build_booklet_docx(data: dict[str, Any], output_path: str) -> None:
    """Compile a 1-sheet A4 Landscape 3-panel duplex booklet (6 panels across 2 pages)."""
    doc = docx.Document()
    sec = doc.sections[0]
    sec.orientation = WD_ORIENT.LANDSCAPE
    sec.page_width = Cm(29.7)
    sec.page_height = Cm(21.0)
    sec.top_margin = Cm(0.75)
    sec.bottom_margin = Cm(0.75)
    sec.left_margin = Cm(0.75)
    sec.right_margin = Cm(0.75)
    apply_calibri_normal_style(doc, size_pt=9.0)

    outer_panels = data.get("halaman_luar", [{}, {}, {}])
    inner_panels = data.get("halaman_dalam", [{}, {}, {}])

    cells_p1 = _create_panel_table(doc)
    for idx in range(3):
        p_data = outer_panels[idx] if idx < len(outer_panels) else {}
        _render_generic_panel(cells_p1[idx], p_data, is_cover=(idx == 2))

    doc.add_page_break()

    cells_p2 = _create_panel_table(doc)
    for idx in range(3):
        p_data = inner_panels[idx] if idx < len(inner_panels) else {}
        _render_generic_panel(cells_p2[idx], p_data, is_cover=False)

    ensure_parent_dir(output_path)
    doc.save(output_path)


def main() -> None:
    parser = argparse.ArgumentParser(description="Build 1-sheet A4 Landscape trifold demo booklet .docx")
    parser.add_argument("--input", required=True, help="Path to booklet JSON payload")
    parser.add_argument("--output", required=True, help="Output .docx path")
    args = parser.parse_args()

    data = load_json(args.input)
    build_booklet_docx(data, args.output)
    print(f"OK: generated {args.output}")


if __name__ == "__main__":
    main()
