"""Base OOP classes and shared XML/block helpers for .docx template builders."""

from __future__ import annotations

import copy
import os
import re
import tempfile
from abc import ABC, abstractmethod
from pathlib import Path

import docx
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm

from .diagram import DiagramRenderer


class BaseDocxBuilder(ABC):
    """Abstract base builder implementing the template -> populate -> save lifecycle."""

    default_template: str = ""

    def __init__(self, template_path: str | None = None) -> None:
        self.template_path = self._resolve_template(template_path)
        self.doc: docx.Document | None = None
        self.warnings: list[str] = []
        self.diagram_renderer = DiagramRenderer(warnings=self.warnings)
        self._diagram_dir: str = ""

    def _resolve_template(self, custom_path: str | None) -> str:
        """Resolve template: explicit override -> CWD workspace file -> bundled plugin template."""
        if custom_path:
            if not os.path.exists(custom_path):
                raise FileNotFoundError(f"Custom template not found: {custom_path}")
            return custom_path
        if self.default_template:
            if os.path.exists(self.default_template):
                return self.default_template
            bundled = Path(__file__).resolve().parents[2] / "resources" / "templates" / self.default_template
            if bundled.exists():
                return str(bundled)
        return self.default_template

    def create_document(self) -> docx.Document:
        """Load the configured .docx template or initialize a blank document."""
        if self.template_path and os.path.exists(self.template_path):
            return docx.Document(self.template_path)
        if self.template_path:
            raise FileNotFoundError(f"Template not found in CWD or bundled resources: {self.template_path}")
        return docx.Document()

    @abstractmethod
    def populate(self, data: dict) -> None:
        """Populate document content from parsed JSON payload."""

    def build(self, data: dict, output_path: str) -> list[str]:
        """Run the full build pipeline and write output_path."""
        self.warnings.clear()
        self.diagram_renderer.last_engines.clear()
        self.doc = self.create_document()
        with tempfile.TemporaryDirectory() as tmp_dir:
            self._diagram_dir = tmp_dir
            self.populate(data)
            self.doc.save(output_path)
        self._diagram_dir = ""
        return self.warnings

    @staticmethod
    def set_para_text_preserve_style(para, text: str) -> None:
        """Replace paragraph text while keeping first run formatting if available."""
        if not para.runs:
            para.text = text
            return
        first_run = para.runs[0]
        for r in para.runs[1:]:
            r._element.getparent().remove(r._element)
        first_run.text = text

    @classmethod
    def set_para_inline_preserve_style(cls, para, text: str, allow_bold: bool = False) -> None:
        """Replace paragraph text using first run's rPr while rendering *italic* (and optional bold)."""
        template_rPr = copy.deepcopy(para.runs[0]._r.rPr) if para.runs and para.runs[0]._r.rPr is not None else None
        for r in list(para.runs):
            r._element.getparent().remove(r._element)
        cls.add_inline_formatted_runs(para, text, allow_bold=allow_bold, template_rPr=template_rPr)

    @staticmethod
    def insert_paragraph_after(anchor_para, text: str = "", style_name: str | None = None):
        """Insert a new paragraph directly after anchor_para in XML document order."""
        new_p = OxmlElement("w:p")
        anchor_para._p.addnext(new_p)
        from docx.text.paragraph import Paragraph

        p = Paragraph(new_p, anchor_para._parent)
        if style_name:
            p.style = style_name
        elif anchor_para.style:
            p.style = anchor_para.style
        if text:
            p.add_run(text)
        return p

    def resolve_style(self, candidates: list[str]) -> str | None:
        assert self.doc is not None
        existing = {s.name for s in self.doc.styles}
        for name in candidates:
            if name in existing:
                return name
        return None

    def insert_paragraph(
        self,
        text: str,
        style_candidates: list[str],
        bold: bool | None = None,
        align=None,
    ):
        assert self.doc is not None
        style_name = self.resolve_style(style_candidates)
        p = self.doc.add_paragraph(style=style_name) if style_name else self.doc.add_paragraph()
        run = p.add_run(text)
        if bold is not None:
            run.bold = bold
        if align is not None:
            p.alignment = align
        return p

    @staticmethod
    def add_inline_formatted_runs(
        para,
        text: str,
        allow_bold: bool = False,
        template_rPr=None,
    ) -> None:
        """Render *italic* cleanly and strip stray **bold** in prose unless allow_bold=True."""
        tokens = re.split(r"(\*\*.*?\*\*|\*[^*]+\*)", str(text))
        for tok in tokens:
            if not tok:
                continue
            if tok.startswith("**") and tok.endswith("**") and len(tok) > 4:
                r = para.add_run(tok[2:-2])
                if template_rPr is not None:
                    r._r.insert(0, copy.deepcopy(template_rPr))
                if allow_bold:
                    r.bold = True
                elif r._r.rPr is not None and r._r.rPr.find(qn("w:b")) is not None:
                    r.bold = False
            elif tok.startswith("*") and tok.endswith("*") and len(tok) > 2:
                r = para.add_run(tok[1:-1])
                if template_rPr is not None:
                    r._r.insert(0, copy.deepcopy(template_rPr))
                r.italic = True
            else:
                r = para.add_run(tok)
                if template_rPr is not None:
                    r._r.insert(0, copy.deepcopy(template_rPr))
                if not allow_bold and r._r.rPr is not None and r._r.rPr.find(qn("w:b")) is not None:
                    r.bold = False

    def render_blocks(
        self,
        blocks: list | str,
        body_styles: list[str],
        list_num_styles: list[str],
        list_bul_styles: list[str],
        caption_styles: list[str],
    ) -> None:
        """Render structured blocks following FILKOM template styles without stray paragraph bold."""
        assert self.doc is not None
        if isinstance(blocks, str):
            blocks = [seg for seg in blocks.split("\n\n") if seg.strip()] if blocks.strip() else []

        for item in blocks or []:
            if isinstance(item, str):
                style_name = self.resolve_style(body_styles)
                p = self.doc.add_paragraph(style=style_name) if style_name else self.doc.add_paragraph()
                self.add_inline_formatted_runs(p, item, allow_bold=False)
                continue

            if not isinstance(item, dict):
                continue

            btype = item.get("type", "paragraph")
            if btype == "paragraph":
                style_name = self.resolve_style(body_styles)
                p = self.doc.add_paragraph(style=style_name) if style_name else self.doc.add_paragraph()
                self.add_inline_formatted_runs(p, item.get("text", ""), allow_bold=False)
            elif btype in ("numbered_list", "alphabet_list", "bullet_list"):
                if btype == "alphabet_list":
                    candidates, fallback = ["List Alphabet", "List Number 2", "List Number"], "List Number"
                elif btype == "numbered_list":
                    candidates, fallback = list_num_styles, "List Number"
                else:
                    candidates, fallback = list_bul_styles, "List Bullet"
                style_name = self.resolve_style(candidates)
                for entry in item.get("items", []):
                    p = self.doc.add_paragraph(style=style_name) if style_name else self.doc.add_paragraph(style=fallback)
                    self.add_inline_formatted_runs(p, str(entry), allow_bold=False)
            elif btype == "equation":
                eq_text = item.get("text", "")
                eq_num = item.get("number", "")
                eq_style = self.resolve_style(["Body Text", "Normal"])
                p = self.doc.add_paragraph(style=eq_style) if eq_style else self.doc.add_paragraph()
                p.paragraph_format.left_indent = Cm(1.0)
                self.add_inline_formatted_runs(p, f"{eq_text}    ({eq_num})" if eq_num else eq_text, allow_bold=False)
            elif btype == "table":
                self._render_table_block(item, caption_styles)
            elif btype == "figure":
                self._render_figure_block(item, caption_styles)
            elif btype == "diagram":
                png_path = self.diagram_renderer.render(
                    item,
                    self._diagram_dir or tempfile.gettempdir(),
                    name_hint=item.get("kind", "diagram"),
                )
                if png_path:
                    self._render_figure_block(
                        {
                            "path": png_path,
                            "caption": item.get("caption", ""),
                            "source": item.get("source", ""),
                            "width_cm": item.get("width_cm", 12.5),
                        },
                        caption_styles,
                    )

    def _render_table_block(self, item: dict, caption_styles: list[str]) -> None:
        assert self.doc is not None
        cap = item.get("caption", "")
        if cap:
            cap_style = self.resolve_style(caption_styles)
            p = self.doc.add_paragraph(style=cap_style) if cap_style else self.doc.add_paragraph()
            if not cap_style:
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            self.add_inline_formatted_runs(p, cap, allow_bold=(cap_style is None))

        headers = item.get("headers", [])
        rows = item.get("rows", [])
        cols = max(len(headers), max((len(r) for r in rows), default=0))
        if cols > 0:
            tbl = self.doc.add_table(rows=(1 if headers else 0) + len(rows), cols=cols)
            tbl.style = "Table Grid"
            tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
            hdr_style = self.resolve_style(["Table Column Title"])
            cell_style = self.resolve_style(["Table Content"])
            row_offset = 0
            if headers:
                for ci, h in enumerate(headers):
                    cp = tbl.rows[0].cells[ci].paragraphs[0]
                    if hdr_style:
                        cp.style = hdr_style
                    self.add_inline_formatted_runs(cp, str(h), allow_bold=(hdr_style is None))
                row_offset = 1
            for ri, rdata in enumerate(rows):
                for ci in range(min(cols, len(rdata))):
                    cp = tbl.rows[row_offset + ri].cells[ci].paragraphs[0]
                    if cell_style:
                        cp.style = cell_style
                    self.add_inline_formatted_runs(cp, str(rdata[ci]), allow_bold=False)

        if item.get("source"):
            sub_style = self.resolve_style(["Sub Caption", "Normal"])
            psrc = self.doc.add_paragraph(style=sub_style) if sub_style else self.doc.add_paragraph()
            psrc.alignment = WD_ALIGN_PARAGRAPH.CENTER
            self.add_inline_formatted_runs(psrc, f"Sumber: {item['source']}", allow_bold=False)

    def _render_figure_block(self, item: dict, caption_styles: list[str]) -> None:
        assert self.doc is not None
        img_path = item.get("path", "")
        if img_path and os.path.exists(img_path):
            pimg = self.doc.add_paragraph()
            pimg.alignment = WD_ALIGN_PARAGRAPH.CENTER
            pimg.add_run().add_picture(img_path, width=Cm(float(item.get("width_cm", 12.0))))

        cap = item.get("caption", "")
        if cap:
            cap_style = self.resolve_style(caption_styles)
            p = self.doc.add_paragraph(style=cap_style) if cap_style else self.doc.add_paragraph()
            if not cap_style:
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            self.add_inline_formatted_runs(p, cap, allow_bold=(cap_style is None))

        if item.get("source"):
            sub_style = self.resolve_style(["Sub Caption", "Normal"])
            psrc = self.doc.add_paragraph(style=sub_style) if sub_style else self.doc.add_paragraph()
            psrc.alignment = WD_ALIGN_PARAGRAPH.CENTER
            self.add_inline_formatted_runs(psrc, f"Sumber: {item['source']}", allow_bold=False)


class AcademicTemplateBuilder(BaseDocxBuilder, ABC):
    """Shared base class for Proposal & Skripsi FILKOM UB v3.0 templates synced with RDMC."""

    is_proposal: bool = True
    start_heading_text: str = "PENDAHULUAN"

    def update_cover(self, data: dict) -> None:
        assert self.doc is not None
        meta = data.get("meta", {})
        title = meta.get("judul", "JUDUL PROPOSAL SKRIPSI" if self.is_proposal else "JUDUL SKRIPSI")
        nama = meta.get("nama", "Nama Mahasiswa")
        nim = meta.get("nim", "123456789")
        prodi = meta.get("prodi", "Program Studi Sistem Informasi")
        jurusan = meta.get("jurusan", "Jurusan Sistem Informasi")
        tahun = str(meta.get("tahun", "2026"))
        gelar = meta.get("gelar", "Sarjana Komputer")

        for p in self.doc.paragraphs[:26]:
            st = p.style.name if p.style else ""
            t = p.text.strip()
            if st == "Title":
                self.set_para_text_preserve_style(p, title.upper())
            elif st == "Academic Requirement" and not self.is_proposal:
                self.set_para_text_preserve_style(p, f"Untuk memenuhi sebagian persyaratan memperoleh gelar {gelar}")
            elif st == "Author":
                if t == "Nama Mahasiswa":
                    self.set_para_text_preserve_style(p, nama)
                elif t.startswith("NIM:"):
                    self.set_para_text_preserve_style(p, f"NIM: {nim}")
            elif st == "Institution":
                if t == "NAMA PROGRAM STUDI":
                    self.set_para_text_preserve_style(p, prodi.upper())
                elif t == "NAMA JURUSAN":
                    self.set_para_text_preserve_style(p, jurusan.upper())
                elif t == "TAHUN":
                    self.set_para_text_preserve_style(p, tahun)

    def clear_cached_toc_entries(self) -> None:
        """Clear stale cached template TOC/TOF/TOL entries before Bab 1 while preserving Word field tags."""
        assert self.doc is not None
        body = self.doc.element.body
        toc_styles = {"TOC1", "TOC2", "TOC3", "TableofFigures"}
        to_remove = []

        for el in list(body):
            if not el.tag.endswith("}p"):
                continue
            pstyle = el.find(".//" + qn("w:pStyle"))
            st = pstyle.attrib.get(qn("w:val"), "") if pstyle is not None else ""
            txt = "".join(el.itertext()).strip()
            if st == "Heading1" and self.start_heading_text.upper() in txt.upper():
                break
            if st not in toc_styles:
                continue

            instr_txt = "".join(e.text or "" for e in el.findall(".//" + qn("w:instrText")))
            if "TOC " in instr_txt:
                for child in list(el):
                    if child.tag.endswith("}hyperlink"):
                        el.remove(child)
                r_el = OxmlElement("w:r")
                rpr_el = OxmlElement("w:rPr")
                rpr_el.append(OxmlElement("w:i"))
                r_el.append(rpr_el)
                t_el = OxmlElement("w:t")
                t_el.text = "[Daftar otomatis: buka di Microsoft Word lalu tekan Ctrl+A dan F9 untuk memperbarui]"
                r_el.append(t_el)
                el.append(r_el)
            else:
                to_remove.append(el)

        for el in to_remove:
            body.remove(el)

    def clear_sample_body(self) -> None:
        """Remove all sample template elements from start_heading_text up to final body sectPr."""
        assert self.doc is not None
        body = self.doc.element.body
        children = list(body)
        start_idx = None
        for idx, el in enumerate(children):
            if el.tag.endswith("}p"):
                pstyle = el.find(".//" + qn("w:pStyle"))
                st = pstyle.attrib.get(qn("w:val"), "") if pstyle is not None else ""
                txt = "".join(el.itertext()).strip()
                if st == "Heading1" and self.start_heading_text.upper() in txt.upper():
                    start_idx = idx
                    break
        if start_idx is None:
            raise ValueError(f"Could not find Heading1 containing '{self.start_heading_text}' in template.")

        end_idx = len(children)
        for idx in range(len(children) - 1, -1, -1):
            if children[idx].tag.endswith("}sectPr"):
                end_idx = idx
                break

        for el in children[start_idx:end_idx]:
            body.remove(el)

    def build_default_chapters_from_rdmc(self, data: dict) -> list[dict]:
        """Assemble Bab 1-3 (strict RDMC order) + Bab 4-6 (skripsi) when explicit chapters are omitted."""
        rdmc = data.get("rdmc", {})
        bab1_sections = [
            {
                "title": "Latar Belakang",
                "content": rdmc.get("klb_latar_belakang", [rdmc.get("lb01", ""), rdmc.get("lb02", ""), rdmc.get("lb03", "")]),
            },
            {"title": "Rumusan Masalah", "content": rdmc.get("lb04", [])},
            {"title": "Tujuan", "content": rdmc.get("lb05", [])},
            {"title": "Manfaat", "content": rdmc.get("lb06", [])},
            {"title": "Sistematika Pembahasan", "content": data.get("sistematika_pembahasan", [])},
        ]
        bab2_sections = data.get("bab2_sections") or [
            {"title": "Pengantar Tinjauan Pustaka", "content": rdmc.get("lr01", [])},
            {"title": "Sejarah dan Penelitian Terdahulu", "content": rdmc.get("lr02", [])},
            {"title": "Dasar Teori Variabel dan Hubungan Antarvariabel", "content": rdmc.get("lr03", [])},
            {"title": "Urgensi Penelitian", "content": rdmc.get("lr04", [])},
            {"title": "Research Gap", "content": rdmc.get("lr05", [])},
            {"title": "Sintesis Tinjauan Pustaka", "content": rdmc.get("lr06", [])},
        ]
        bab3_sections = data.get("bab3_sections") or [
            {"title": "Tipe dan Rancangan Penelitian", "content": data.get("rancangan_penelitian", [])},
            {"title": "Variabel Penelitian", "content": rdmc.get("m01", [])},
            {"title": "Model dan Hipotesis Penelitian", "content": rdmc.get("m02", [])},
            {"title": "Instrumen Penelitian", "content": rdmc.get("m03", [])},
            {"title": "Populasi, Sampel, dan Pengumpulan Data", "content": rdmc.get("m04", [])},
            {"title": "Pengolahan dan Analisis Data", "content": rdmc.get("m05", [])},
        ]

        chapters = [
            {"title": "PENDAHULUAN", "sections": bab1_sections},
            {"title": "LANDASAN KEPUSTAKAAN", "sections": bab2_sections},
            {"title": "METODOLOGI" if self.is_proposal else "METODOLOGI PENELITIAN", "sections": bab3_sections},
        ]
        if not self.is_proposal:
            chapters.extend([
                {"title": "HASIL", "sections": data.get("bab4_sections", [])},
                {"title": "PEMBAHASAN", "sections": data.get("bab5_sections", [])},
                {"title": "PENUTUP", "sections": [
                    {"title": "Kesimpulan", "content": data.get("kesimpulan", [])},
                    {"title": "Saran", "content": data.get("saran", [])},
                ]},
            ])
        return chapters

    def enable_update_fields(self) -> None:
        assert self.doc is not None
        settings = self.doc.settings.element
        if settings.find(qn("w:updateFields")) is None:
            el = OxmlElement("w:updateFields")
            el.set(qn("w:val"), "true")
            settings.append(el)

    @staticmethod
    def _clean_heading_title(title: str) -> str:
        """Remove accidental manual prefixes like 'BAB 1 ' or '1.1 ' so Word outline numbering isn't doubled."""
        cleaned = re.sub(r"^\s*(?:BAB\s+\d+\s+|\d+(?:\.\d+)+\s+)", "", str(title), flags=re.IGNORECASE)
        return cleaned.strip()

    def populate_academic_body(self, data: dict) -> None:
        assert self.doc is not None
        self.clear_cached_toc_entries()
        self.clear_sample_body()

        body_styles = ["Body Text First Indent", "Normal"]
        num_styles = ["List Number", "List Number 2"]
        bul_styles = ["List Bullet", "List Bullet 2"]
        cap_styles = ["Caption"]

        chapters = data.get("chapters") or self.build_default_chapters_from_rdmc(data)
        for chap in chapters:
            chap_title = self._clean_heading_title(chap.get("title", "BAB")).upper()
            self.insert_paragraph(chap_title, ["Heading 1"])
            if chap.get("intro"):
                self.render_blocks(chap["intro"], body_styles, num_styles, bul_styles, cap_styles)
            for sec in chap.get("sections", []):
                self.insert_paragraph(self._clean_heading_title(sec.get("title", "")), ["Heading 2"])
                if sec.get("content"):
                    self.render_blocks(sec["content"], body_styles, num_styles, bul_styles, cap_styles)
                for sub in sec.get("subsections", []):
                    self.insert_paragraph(self._clean_heading_title(sub.get("title", "")), ["Heading 3"])
                    if sub.get("content"):
                        self.render_blocks(sub["content"], body_styles, num_styles, bul_styles, cap_styles)
                    for sub4 in sub.get("subsubsections", []):
                        self.insert_paragraph(
                            self._clean_heading_title(sub4.get("title", "")),
                            ["Heading 4", "Heading 4 Unnumbered"],
                        )
                        if sub4.get("content"):
                            self.render_blocks(sub4["content"], body_styles, num_styles, bul_styles, cap_styles)

        # Daftar Referensi (Harvard-Anglia, sorted alphabetically, book/journal titles in *italic*, no bold)
        self.insert_paragraph("DAFTAR REFERENSI", ["Reference Heading", "Heading 1"])
        ref_style = self.resolve_style(["References", "Normal"])
        for ref in sorted(data.get("referensi", []), key=lambda x: x.lower()):
            p = self.doc.add_paragraph(style=ref_style) if ref_style else self.doc.add_paragraph()
            self.add_inline_formatted_runs(p, ref, allow_bold=False)

        for app in data.get("lampiran", []):
            self.insert_paragraph(app.get("title", "LAMPIRAN").upper(), ["Appendix Heading 1", "Heading 1"])
            self.render_blocks(app.get("content", []), body_styles, num_styles, bul_styles, cap_styles)

        self.enable_update_fields()
