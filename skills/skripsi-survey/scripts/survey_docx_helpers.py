"""Shared Calibri XML formatting and JSON helpers for skripsi-survey .docx builders."""

from __future__ import annotations

import json
import os
from typing import Any

import docx
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Pt, RGBColor

BLACK = RGBColor(0x00, 0x00, 0x00)
GRAY = RGBColor(0x44, 0x44, 0x44)


def load_json(path: str) -> dict[str, Any]:
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def ensure_parent_dir(output_path: str) -> None:
    parent = os.path.dirname(os.path.abspath(output_path))
    if parent:
        os.makedirs(parent, exist_ok=True)


def force_calibri(r_or_style: Any, size_pt: float | None = None) -> None:
    """Force Calibri across ASCII, hAnsi, CS, and EastAsia font slots."""
    r_pr = (
        r_or_style._element.get_or_add_rPr()
        if hasattr(r_or_style, "_element")
        else r_or_style._r.get_or_add_rPr()
    )
    r_fonts = r_pr.find(qn("w:rFonts"))
    if r_fonts is None:
        r_fonts = OxmlElement("w:rFonts")
        r_pr.insert(0, r_fonts)
    for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        r_fonts.set(qn(attr), "Calibri")
    if size_pt is not None and hasattr(r_or_style, "font"):
        r_or_style.font.name = "Calibri"
        r_or_style.font.size = Pt(size_pt)


def apply_calibri_normal_style(doc: docx.Document, size_pt: float = 10.0) -> None:
    normal = doc.styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(size_pt)
    normal.font.color.rgb = BLACK
    force_calibri(normal, size_pt)


def add_run(
    para: Any,
    text: str,
    *,
    bold: bool = False,
    italic: bool = False,
    size: float = 10.0,
    color: RGBColor = BLACK,
) -> Any:
    r = para.add_run(text)
    r.font.name = "Calibri"
    r.font.size = Pt(size)
    r.font.color.rgb = color
    r.bold = bold
    r.italic = italic
    force_calibri(r)
    return r


def add_para(
    doc: docx.Document,
    *,
    space_before: float = 0,
    space_after: float = 3,
    line_spacing: float = 1.12,
    align: WD_ALIGN_PARAGRAPH = WD_ALIGN_PARAGRAPH.LEFT,
) -> Any:
    p = doc.add_paragraph()
    p.alignment = align
    pf = p.paragraph_format
    pf.space_before = Pt(space_before)
    pf.space_after = Pt(space_after)
    pf.line_spacing = line_spacing
    return p


def cell_para(
    cell: Any,
    *,
    before: float = 0,
    after: float = 2,
    ls: float = 1.1,
    align: WD_ALIGN_PARAGRAPH = WD_ALIGN_PARAGRAPH.LEFT,
    first: bool = False,
) -> Any:
    p = cell.paragraphs[0] if first else cell.add_paragraph()
    p.alignment = align
    p.paragraph_format.space_before = Pt(before)
    p.paragraph_format.space_after = Pt(after)
    p.paragraph_format.line_spacing = ls
    return p


def set_cell_margins(cell: Any, *, top: int = 55, bottom: int = 55, left: int = 100, right: int = 100) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    for old in list(tc_pr.findall(qn("w:tcMar"))):
        tc_pr.remove(old)
    tc_mar = OxmlElement("w:tcMar")
    for side, val in (("top", top), ("bottom", bottom), ("left", left), ("right", right)):
        el = OxmlElement(f"w:{side}")
        el.set(qn("w:w"), str(val))
        el.set(qn("w:type"), "dxa")
        tc_mar.append(el)
    tc_pr.append(tc_mar)


def set_cell_shading(cell: Any, fill_hex: str) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    for old in list(tc_pr.findall(qn("w:shd"))):
        tc_pr.remove(old)
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    tc_pr.append(shading)


def add_bottom_rule(para: Any, color_hex: str = "000000", sz: str = "10", val: str = "single") -> None:
    p_pr = para._p.get_or_add_pPr()
    p_bdr = OxmlElement("w:pBdr")
    bot = OxmlElement("w:bottom")
    bot.set(qn("w:val"), val)
    bot.set(qn("w:sz"), sz)
    bot.set(qn("w:space"), "3")
    bot.set(qn("w:color"), color_hex)
    p_bdr.append(bot)
    p_pr.append(p_bdr)


def _mk_border_el(side: str, val: str, sz: str = "4", color: str = "000000") -> OxmlElement:
    el = OxmlElement(f"w:{side}")
    el.set(qn("w:val"), val)
    if val != "nil":
        el.set(qn("w:sz"), sz)
        el.set(qn("w:space"), "0")
        el.set(qn("w:color"), color)
    return el


def set_grid_borders(table: Any, color_hex: str = "000000", sz: str = "4") -> None:
    tbl_pr = table._tbl.tblPr
    for old in list(tbl_pr.findall(qn("w:tblBorders"))):
        tbl_pr.remove(old)
    borders = OxmlElement("w:tblBorders")
    for side in ("top", "left", "bottom", "right", "insideH", "insideV"):
        borders.append(_mk_border_el(side, "single", sz=sz, color=color_hex))
    tbl_pr.append(borders)


def set_panel_borders(cell: Any, *, outer: bool = True, fold_right: bool = False, fold_left: bool = False) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    for old in list(tc_pr.findall(qn("w:tcBorders"))):
        tc_pr.remove(old)
    borders = OxmlElement("w:tcBorders")
    borders.append(_mk_border_el("top", "single" if outer else "nil", "6", "000000"))
    borders.append(_mk_border_el("bottom", "single" if outer else "nil", "6", "000000"))
    borders.append(
        _mk_border_el("left", "dashed" if fold_left else ("single" if outer else "nil"), "6", "888888" if fold_left else "000000")
    )
    borders.append(
        _mk_border_el("right", "dashed" if fold_right else ("single" if outer else "nil"), "6", "888888" if fold_right else "000000")
    )
    tc_pr.append(borders)


def set_row_cant_split(row: Any, *, is_header: bool = False) -> None:
    tr_pr = row._tr.get_or_add_trPr()
    if tr_pr.find(qn("w:cantSplit")) is None:
        tr_pr.append(OxmlElement("w:cantSplit"))
    if is_header and tr_pr.find(qn("w:tblHeader")) is None:
        tr_pr.append(OxmlElement("w:tblHeader"))
