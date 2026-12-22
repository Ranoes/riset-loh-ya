"""Research Design Model Canvas (RDMC v2) builder."""

from __future__ import annotations

import copy
import os

from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Cm

from .base import BaseDocxBuilder


class RdmcBuilder(BaseDocxBuilder):
    """Populates Research Design Model Canvas v2.docx and replaces IEEE sample refs with Harvard-Anglia."""

    default_template = "Research Design Model Canvas v2.docx"

    NARRATIVE_PARAGRAPH_MAP = (
        (6, "lb01"),
        (11, "lb02"),
        (16, "lb03"),
        (21, "lb04"),
        (26, "lb05"),
        (30, "lb06"),
        (34, "klb"),
        (53, "lr01"),
        (58, "lr02"),
        (63, "lr03"),
        (68, "lr04"),
        (73, "lr05"),
        (78, "lr06"),
        (83, "klr"),
        (90, "m01"),
        (95, "m02"),
        (100, "m03"),
        (105, "m04"),
        (110, "m05"),
    )

    @staticmethod
    def _as_text(val) -> str:
        if isinstance(val, list):
            parts = []
            for v in val:
                if isinstance(v, str):
                    parts.append(v)
                elif isinstance(v, dict) and v.get("text"):
                    parts.append(v["text"])
                elif isinstance(v, dict) and v.get("items"):
                    parts.append("\n".join(f"{i+1}. {it}" for i, it in enumerate(v["items"])))
            return "\n\n".join(parts)
        return str(val or "")

    def populate(self, data: dict) -> None:
        assert self.doc is not None
        rdmc = data.get("rdmc", {})

        for idx, key in self.NARRATIVE_PARAGRAPH_MAP:
            text = self._as_text(rdmc.get(key, ""))
            if text and idx < len(self.doc.paragraphs):
                self.set_para_inline_preserve_style(self.doc.paragraphs[idx], text, allow_bold=False)

        if isinstance(rdmc.get("m02_diagram"), dict) and len(self.doc.paragraphs) > 96:
            png_path = self.diagram_renderer.render(
                rdmc["m02_diagram"],
                self._diagram_dir,
                name_hint="rdmc_m02",
            )
            if png_path and os.path.exists(png_path):
                p_diag = self.doc.paragraphs[96]
                p_diag.alignment = WD_ALIGN_PARAGRAPH.CENTER
                p_diag.add_run().add_picture(png_path, width=Cm(12.0))

        self._update_references(data.get("referensi", []))
        self._fill_checklists(rdmc.get("checklist", {}))

    def _update_references(self, raw_refs: list[str]) -> None:
        assert self.doc is not None
        if len(self.doc.tables) > 34 and len(self.doc.tables[34].rows) > 0:
            self.set_para_text_preserve_style(
                self.doc.tables[34].rows[0].cells[0].paragraphs[0],
                "Susun seluruh referensi yang diacu dari dalam naskah dalam bentuk daftar menggunakan "
                "adaptasi gaya Harvard-Anglia (Panduan Skripsi FILKOM UB v3.0), diurutkan alfabetis.",
            )
        refs = sorted(raw_refs, key=lambda x: x.lower())
        if not refs:
            return

        slot_paras = [self.doc.paragraphs[idx] for idx in range(114, min(124, len(self.doc.paragraphs)))]
        if not slot_paras:
            return

        tmpl_p = slot_paras[-1]
        ref_pPr = copy.deepcopy(tmpl_p._p.pPr) if tmpl_p._p.pPr is not None else None
        ref_rPr = (
            copy.deepcopy(tmpl_p.runs[0]._r.rPr)
            if tmpl_p.runs and tmpl_p.runs[0]._r.rPr is not None
            else None
        )

        for i, p in enumerate(slot_paras):
            if i < len(refs):
                self.set_para_inline_preserve_style(p, refs[i], allow_bold=False)
            else:
                p._p.getparent().remove(p._p)

        anchor = slot_paras[-1]
        for extra in refs[len(slot_paras) :]:
            p_extra = self.insert_paragraph_after(anchor)
            if ref_pPr is not None:
                old_pPr = p_extra._p.pPr
                if old_pPr is not None:
                    p_extra._p.replace(old_pPr, copy.deepcopy(ref_pPr))
                else:
                    p_extra._p.insert(0, copy.deepcopy(ref_pPr))
            self.add_inline_formatted_runs(p_extra, extra, allow_bold=False, template_rPr=ref_rPr)
            anchor = p_extra

    def _fill_checklists(self, checklist: dict) -> None:
        assert self.doc is not None
        for tbl in self.doc.tables:
            if len(tbl.columns) == 3 and tbl.rows[0].cells[0].text.strip() == "Kode":
                for ri in range(1, len(tbl.rows)):
                    code = tbl.rows[ri].cells[0].text.strip()
                    if code not in checklist:
                        continue
                    entry = checklist[code]
                    self.set_para_text_preserve_style(
                        tbl.rows[ri].cells[2].paragraphs[0],
                        "v" if entry.get("ok", True) else "o",
                    )
                    evidence = entry.get("evidence", "")
                    if evidence and ri + 1 < len(tbl.rows) and not tbl.rows[ri + 1].cells[0].text.strip():
                        self.set_para_inline_preserve_style(
                            tbl.rows[ri + 1].cells[1].paragraphs[0],
                            str(evidence),
                            allow_bold=False,
                        )
