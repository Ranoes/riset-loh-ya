#!/usr/bin/env python3
"""Build a formal black-and-white Calibri 2-page respondent cover letter + questionnaire .docx."""

from __future__ import annotations

import argparse
from typing import Any

import docx
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Cm, Pt

from survey_docx_helpers import (
    add_bottom_rule,
    add_para,
    add_run,
    apply_calibri_normal_style,
    cell_para,
    ensure_parent_dir,
    load_json,
    set_cell_margins,
    set_cell_shading,
    set_grid_borders,
    set_row_cant_split,
)


def _add_list_item(
    doc: docx.Document,
    prefix: str,
    lead_bold: str,
    body: str,
    *,
    size: float = 9.0,
    after: float = 1.5,
) -> None:
    p = add_para(doc, space_before=0, space_after=after, line_spacing=1.08, align=WD_ALIGN_PARAGRAPH.JUSTIFY)
    p.paragraph_format.left_indent = Cm(0.45)
    p.paragraph_format.first_line_indent = Cm(-0.45)
    add_run(p, prefix, size=size)
    if lead_bold:
        add_run(p, lead_bold, bold=True, size=size)
    add_run(p, body, size=size)


def _render_kv_table(doc: docx.Document, rows: list[tuple[str, str]], widths_cm: tuple[float, float]) -> None:
    tbl = doc.add_table(rows=len(rows), cols=2)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    set_grid_borders(tbl, color_hex="000000", sz="4")
    for idx, (label, val) in enumerate(rows):
        row = tbl.rows[idx]
        set_row_cant_split(row)
        c0, c1 = row.cells[0], row.cells[1]
        c0.width = Cm(widths_cm[0])
        c1.width = Cm(widths_cm[1])
        c0.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        c1.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        set_cell_margins(c0, top=28, bottom=28, left=80, right=80)
        set_cell_margins(c1, top=28, bottom=28, left=80, right=80)
        set_cell_shading(c0, "F2F2F2")

        p0 = cell_para(c0, before=0, after=0, ls=1.05, first=True)
        add_run(p0, label, bold=True, size=8.5)
        p1 = cell_para(c1, before=0, after=0, ls=1.05, first=True)
        add_run(p1, val, size=8.5)


def build_survey_docx(data: dict[str, Any], output_path: str) -> None:
    """Compile a 2-page A4 black-and-white Calibri respondent cover letter & questionnaire."""
    doc = docx.Document()
    sec = doc.sections[0]
    sec.page_width = Cm(21.0)
    sec.page_height = Cm(29.7)
    sec.top_margin = Cm(0.95)
    sec.bottom_margin = Cm(0.95)
    sec.left_margin = Cm(1.3)
    sec.right_margin = Cm(1.3)
    apply_calibri_normal_style(doc, size_pt=9.5)

    kop = data.get("kop", {})
    judul = data.get("judul", "Judul Penelitian")
    sub_konteks = data.get("sub_konteks", "")
    sapaan = data.get("sapaan", "Yth. Bapak/Ibu Responden,")
    pengantar = data.get("pengantar", "")
    tujuan = data.get("tujuan", [])
    manfaat = data.get("manfaat", [])
    profil_responden = data.get("profil_responden", [])
    catatan_kerahasiaan = data.get(
        "catatan_kerahasiaan",
        "Seluruh data dijaga kerahasiaannya dan disajikan secara anonim/agregat semata-mata untuk keperluan akademik.",
    )
    peneliti_list = data.get("peneliti", [])

    # ================= PAGE 1 =================
    p_univ = add_para(doc, space_before=0, space_after=1, align=WD_ALIGN_PARAGRAPH.CENTER)
    add_run(p_univ, str(kop.get("institusi", "UNIVERSITAS BRAWIJAYA")).upper(), bold=True, size=11.0)
    p_fak = add_para(doc, space_before=0, space_after=4, align=WD_ALIGN_PARAGRAPH.CENTER)
    add_run(
        p_fak,
        str(kop.get("unit", "FAKULTAS ILMU KOMPUTER — PROGRAM STUDI SISTEM INFORMASI")).upper(),
        bold=True,
        size=9.5,
    )
    add_bottom_rule(p_fak, sz="12")

    p_doc = add_para(doc, space_before=4, space_after=1, align=WD_ALIGN_PARAGRAPH.CENTER)
    add_run(
        p_doc,
        str(data.get("header_dokumen", "SURAT PENGANTAR & KUESIONER PENELITIAN")).upper(),
        bold=True,
        size=11.0,
    )
    p_ttl = add_para(doc, space_before=1, space_after=1, align=WD_ALIGN_PARAGRAPH.CENTER)
    add_run(p_ttl, f"\"{judul}\"", bold=True, size=9.5)
    if sub_konteks:
        p_sub = add_para(doc, space_before=0, space_after=4, align=WD_ALIGN_PARAGRAPH.CENTER)
        add_run(p_sub, f"({sub_konteks})", italic=True, size=8.5)

    p_greet = add_para(doc, space_before=2, space_after=1.5)
    add_run(p_greet, sapaan, bold=True, size=9.0)
    if pengantar:
        p_intro = add_para(doc, space_before=0, space_after=3, line_spacing=1.08, align=WD_ALIGN_PARAGRAPH.JUSTIFY)
        add_run(p_intro, pengantar, size=9.0)

    p_sec_a = add_para(doc, space_before=2, space_after=1.5)
    add_run(p_sec_a, "A. Tujuan Penelitian", bold=True, size=9.5)
    for idx, item in enumerate(tujuan, start=1):
        _add_list_item(doc, f"{idx}. ", "", str(item), size=8.8, after=1.5)

    p_sec_b = add_para(doc, space_before=3, space_after=1.5)
    add_run(p_sec_b, "B. Manfaat Penelitian", bold=True, size=9.5)
    for idx, item in enumerate(manfaat, start=1):
        if isinstance(item, dict):
            _add_list_item(
                doc,
                f"{idx}. ",
                f"{item.get('sasaran', '')}: " if item.get("sasaran") else "",
                str(item.get("uraian", "")),
                size=8.8,
                after=1.5,
            )
        else:
            _add_list_item(doc, f"{idx}. ", "", str(item), size=8.8, after=1.5)

    p_sec_c = add_para(doc, space_before=3, space_after=1.5)
    add_run(p_sec_c, "C. Profil Responden ", bold=True, size=9.5)
    add_run(p_sec_c, f"({catatan_kerahasiaan})", italic=True, size=8.3)
    resp_rows = [(str(r.get("label", "")), str(r.get("isian", ""))) for r in profil_responden]
    if resp_rows:
        _render_kv_table(doc, resp_rows, widths_cm=(5.8, 12.6))

    if peneliti_list:
        p_sec_d = add_para(doc, space_before=3, space_after=1.5)
        add_run(p_sec_d, "D. Profil Peneliti", bold=True, size=9.5)
        for idx, pen in enumerate(peneliti_list):
            if len(peneliti_list) > 1:
                p_lbl = add_para(doc, space_before=2 if idx > 0 else 0, space_after=1)
                add_run(p_lbl, f"Peneliti {idx + 1}", bold=True, size=8.5)
            pen_rows = [
                ("Nama", str(pen.get("nama", ""))),
                ("NIM", str(pen.get("nim", ""))),
                ("Program Studi", str(pen.get("prodi", ""))),
                ("Fakultas / Universitas", str(pen.get("fakultas_univ", ""))),
                ("Surel Akademik", str(pen.get("email", ""))),
            ]
            _render_kv_table(doc, pen_rows, widths_cm=(4.8, 13.6))

    # ================= PAGE 2 =================
    doc.add_page_break()
    page2 = data.get("halaman_2", {})
    p_p2_hdr = add_para(doc, space_before=0, space_after=2, align=WD_ALIGN_PARAGRAPH.CENTER)
    add_run(
        p_p2_hdr,
        str(page2.get("judul", "INSTRUMEN KUESIONER PENILAIAN PENGGUNAAN SISTEM")).upper(),
        bold=True,
        size=10.5,
    )
    add_bottom_rule(p_p2_hdr, sz="8")

    petunjuk = page2.get("petunjuk", "")
    if petunjuk:
        p_pet = add_para(doc, space_before=3, space_after=2, line_spacing=1.1, align=WD_ALIGN_PARAGRAPH.JUSTIFY)
        add_run(p_pet, "Petunjuk Pengisian: ", bold=True, size=9.0)
        add_run(p_pet, petunjuk, size=9.0)

    skala_ket = page2.get("skala_keterangan", "1 = Sangat Tidak Setuju | 2 = Tidak Setuju | 3 = Netral | 4 = Setuju | 5 = Sangat Setuju")
    p_skala = add_para(doc, space_before=0, space_after=4, align=WD_ALIGN_PARAGRAPH.CENTER)
    add_run(p_skala, skala_ket, bold=True, size=8.5)

    butir = page2.get("butir", [])
    headers = ["No.", "Pernyataan Penilaian", "1", "2", "3", "4", "5"]
    tbl = doc.add_table(rows=1 + len(butir), cols=7)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    set_grid_borders(tbl, color_hex="000000", sz="4")
    col_widths = [0.9, 12.0, 1.1, 1.1, 1.1, 1.1, 1.1]

    hdr_row = tbl.rows[0]
    set_row_cant_split(hdr_row, is_header=True)
    for ci, h_txt in enumerate(headers):
        cell = hdr_row.cells[ci]
        cell.width = Cm(col_widths[ci])
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        set_cell_margins(cell, top=35, bottom=35, left=55, right=55)
        set_cell_shading(cell, "E6E6E6")
        p = cell_para(
            cell,
            before=0,
            after=0,
            ls=1.05,
            align=WD_ALIGN_PARAGRAPH.LEFT if ci == 1 else WD_ALIGN_PARAGRAPH.CENTER,
            first=True,
        )
        add_run(p, h_txt, bold=True, size=8.5)

    for idx, stmt in enumerate(butir, start=1):
        row = tbl.rows[idx]
        set_row_cant_split(row)
        text = stmt.get("teks", "") if isinstance(stmt, dict) else str(stmt)
        values = [str(idx), text, "[  ]", "[  ]", "[  ]", "[  ]", "[  ]"]
        for ci, val in enumerate(values):
            cell = row.cells[ci]
            cell.width = Cm(col_widths[ci])
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            set_cell_margins(cell, top=30, bottom=30, left=55, right=55)
            p = cell_para(
                cell,
                before=0,
                after=0,
                ls=1.08,
                align=WD_ALIGN_PARAGRAPH.LEFT if ci == 1 else WD_ALIGN_PARAGRAPH.CENTER,
                first=True,
            )
            add_run(p, val, size=8.5)

    catatan_akhir = page2.get("catatan_akhir", "Terima kasih atas waktu dan penilaian objektif Bapak/Ibu.")
    p_end = add_para(doc, space_before=4, space_after=0, align=WD_ALIGN_PARAGRAPH.CENTER)
    add_run(p_end, catatan_akhir, italic=True, size=8.5)

    ensure_parent_dir(output_path)
    doc.save(output_path)


def main() -> None:
    parser = argparse.ArgumentParser(description="Build 2-page respondent cover letter + questionnaire .docx")
    parser.add_argument("--input", required=True, help="Path to survey JSON payload")
    parser.add_argument("--output", required=True, help="Output .docx path")
    args = parser.parse_args()

    data = load_json(args.input)
    build_survey_docx(data, args.output)
    print(f"OK: generated {args.output}")


if __name__ == "__main__":
    main()
