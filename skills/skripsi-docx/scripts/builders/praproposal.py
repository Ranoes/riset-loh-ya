"""SA2-01A Praproposal Skripsi builder."""

from __future__ import annotations

import io
import os
import zipfile

import docx
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Cm, Pt

from .base import BaseDocxBuilder


class PraproposalBuilder(BaseDocxBuilder):
    """Builds formatted SA2-01A Praproposal .docx using logo/layout from template_SA2-01A.odt."""

    default_template = "template_SA2-01A.odt"

    def create_document(self) -> docx.Document:
        """Create a fresh A4 Word document styled to match SA2-01A (ODT isn't opened by python-docx)."""
        doc = docx.Document()
        sec = doc.sections[0]
        sec.page_width = Cm(21.0)
        sec.page_height = Cm(29.7)
        sec.top_margin = Cm(1.5)
        sec.bottom_margin = Cm(1.5)
        sec.left_margin = Cm(2.0)
        sec.right_margin = Cm(2.0)
        normal = doc.styles["Normal"]
        normal.font.name = "Calibri"
        normal.font.size = Pt(10)
        return doc

    def _extract_ub_logo(self) -> bytes | None:
        if not self.template_path or not os.path.exists(self.template_path):
            return None
        with zipfile.ZipFile(self.template_path) as z:
            for name in z.namelist():
                if name.startswith("Pictures/") and name.lower().endswith((".jpg", ".jpeg", ".png")):
                    return z.read(name)
        return None

    def _validate_word_limits(self, lb_text: str, lk_text: str, metode_text: str) -> None:
        limits = [
            ("Latar Belakang Praproposal", lb_text, 500),
            ("Landasan Kepustakaan Praproposal", lk_text, 250),
            ("Metode Praproposal", metode_text, 250),
        ]
        for label, text, limit in limits:
            wc = len(text.split())
            if wc > limit:
                self.warnings.append(f"{label} = {wc} kata (batas SA2-01A: maks {limit} kata).")

    def populate(self, data: dict) -> None:
        assert self.doc is not None
        meta = data.get("meta", {})
        pra = data.get("praproposal", {})

        lb_text = pra.get("latar_belakang", "")
        lk_text = pra.get("landasan_kepustakaan", "")
        metode_text = pra.get("metode", "")
        self._validate_word_limits(lb_text, lk_text, metode_text)

        self._build_header_and_banner()
        self._build_identity_table(meta)
        self._build_content_table(meta, pra, data, lb_text, lk_text, metode_text)

        note = self.doc.add_paragraph()
        note.add_run(
            "*) Coret yang tidak perlu\n**) Keminatan pada JTIF sesuai dengan bidang skripsi yang diambil"
        ).font.size = Pt(8)

    def _build_header_and_banner(self) -> None:
        assert self.doc is not None
        kop = self.doc.add_table(rows=1, cols=2)
        kop.alignment = WD_TABLE_ALIGNMENT.CENTER
        logo_bytes = self._extract_ub_logo()
        if logo_bytes:
            p_logo = kop.rows[0].cells[0].paragraphs[0]
            p_logo.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p_logo.add_run().add_picture(io.BytesIO(logo_bytes), width=Cm(2.2))
        kop.rows[0].cells[0].width = Cm(2.8)
        kop.rows[0].cells[1].width = Cm(14.2)

        p_kop = kop.rows[0].cells[1].paragraphs[0]
        p_kop.alignment = WD_ALIGN_PARAGRAPH.CENTER
        for txt, is_bold, sz in [
            ("KEMENTERIAN PENDIDIKAN TINGGI, SAINS, DAN TEKNOLOGI\n", False, 9),
            ("UNIVERSITAS BRAWIJAYA\n", True, 12),
            ("FAKULTAS ILMU KOMPUTER\n", True, 11),
            ("Jl. Veteran 8, Malang 65145, Indonesia\nTelp: +62-341-577911 ; Fax: +62-341-577911\nhttp://filkom.ub.ac.id   e-mail: filkom@ub.ac.id", False, 8),
        ]:
            r = p_kop.add_run(txt)
            r.bold = is_bold
            r.font.size = Pt(sz)

        self.doc.add_paragraph()

        banner = self.doc.add_table(rows=1, cols=2)
        banner.style = "Table Grid"
        banner.alignment = WD_TABLE_ALIGNMENT.CENTER
        banner.rows[0].cells[0].width = Cm(13.5)
        banner.rows[0].cells[1].width = Cm(3.5)
        p_b0 = banner.rows[0].cells[0].paragraphs[0]
        p_b0.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r0 = p_b0.add_run("DOKUMEN PRAPROPOSAL SKRIPSI")
        r0.bold = True
        r0.underline = True
        p_b1 = banner.rows[0].cells[1].paragraphs[0]
        p_b1.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_b1.add_run("SA2 - 01A").bold = True

        self.doc.add_paragraph()

    def _build_identity_table(self, meta: dict) -> None:
        assert self.doc is not None
        researchers = self._resolve_researchers(meta)
        if len(researchers) == 1:
            nama_val = researchers[0]["nama"]
            nim_val = researchers[0]["nim"]
        else:
            nama_val = "\n".join(f"{i + 1}. {r['nama']}" for i, r in enumerate(researchers))
            nim_val = "\n".join(f"{i + 1}. {r['nim']}" for i, r in enumerate(researchers))

        id_rows = [
            ("Nama Mahasiswa", nama_val),
            ("NIM", nim_val),
            ("Jurusan", meta.get("jurusan", "")),
            ("Program Studi", meta.get("prodi", "")),
            ("Keminatan **)", meta.get("konsentrasi", "Non Konsentrasi")),
            ("Bidang Skripsi", meta.get("bidang_skripsi", "")),
            ("Jenis Penelitian *)", meta.get("jenis_penelitian", "Non-implementatif")),
            ("Tipe Penelitian", meta.get("tipe_penelitian", "Analitik (Kuantitatif)")),
            ("Asal Judul Skripsi *)", meta.get("asal_judul", "Usulan Sendiri")),
            ("Judul", meta.get("judul", "")),
        ]
        t_id = self.doc.add_table(rows=len(id_rows), cols=3)
        t_id.alignment = WD_TABLE_ALIGNMENT.CENTER
        for idx, (lbl, val) in enumerate(id_rows):
            row = t_id.rows[idx]
            row.cells[0].width = Cm(4.8)
            row.cells[1].width = Cm(0.5)
            row.cells[2].width = Cm(11.7)
            row.cells[0].paragraphs[0].text = lbl
            row.cells[1].paragraphs[0].text = ":"
            row.cells[2].paragraphs[0].text = str(val)
        self.doc.add_paragraph()

    def _build_content_table(
        self, meta: dict, pra: dict, data: dict, lb_text: str, lk_text: str, metode_text: str
    ) -> None:
        assert self.doc is not None
        rm_list = pra.get("rumusan_masalah", [])
        rm_text = "\n".join(f"{i+1}. {q}" for i, q in enumerate(rm_list)) if isinstance(rm_list, list) else str(rm_list)
        ref_text = "\n".join(sorted(data.get("referensi", []), key=lambda x: x.lower()))

        content_rows = [
            ("Latar Belakang\n(Maksimal 500 Kata dan Sitasi Penelitian atau fakta lapangan yang ada)", lb_text),
            ("Landasan Kepustakaan\n(Maksimal 250 Kata)", lk_text),
            ("Rumusan Masalah\n(Diisi dalam bentuk numbering)", rm_text),
            ("Metode yang digunakan untuk menyelesaikan permasalahan\n(Maks 250 kata dan 1 Gambar Metode)", metode_text),
            ("Daftar Pustaka", ref_text),
            ("Status Usulan", "Diteruskan menjadi proposal / Ditolak *)\n\nKeterangan (apabila ditolak):"),
            ("Masukan pembimbing untuk penulisan proposal", "(diisi oleh calon pembimbing)"),
        ]

        t_cnt = self.doc.add_table(rows=len(content_rows) + 2, cols=2)
        t_cnt.style = "Table Grid"
        t_cnt.alignment = WD_TABLE_ALIGNMENT.CENTER
        for idx, (lbl, val) in enumerate(content_rows):
            row = t_cnt.rows[idx]
            row.cells[0].width = Cm(4.8)
            row.cells[1].width = Cm(12.2)
            row.cells[0].paragraphs[0].add_run(lbl).bold = True
            lines = [ln for ln in str(val).splitlines()] or [""]
            self.add_inline_formatted_runs(row.cells[1].paragraphs[0], lines[0], allow_bold=False)
            for extra_line in lines[1:]:
                p_extra = row.cells[1].add_paragraph()
                self.add_inline_formatted_runs(p_extra, extra_line, allow_bold=False)
            if idx == 3:
                img_path = pra.get("gambar_metode")
                if (not img_path or not os.path.exists(img_path)) and isinstance(pra.get("diagram_metode"), dict):
                    img_path = self.diagram_renderer.render(
                        pra["diagram_metode"],
                        self._diagram_dir,
                        name_hint="sa2_metode",
                    )
                if img_path and os.path.exists(img_path):
                    p_img = row.cells[1].add_paragraph()
                    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    p_img.add_run().add_picture(img_path, width=Cm(10.5))

        tgl = meta.get("tanggal_dokumen", "Malang, ................ 2026")
        researchers = self._resolve_researchers(meta)
        if len(researchers) == 1:
            mhs_sig = f"{tgl}\n\n\n\n{researchers[0]['nama']}\nNIM: {researchers[0]['nim']}"
        else:
            names_block = "\n\n\n".join(f"{r['nama']}\nNIM: {r['nim']}" for r in researchers)
            mhs_sig = f"{tgl}\n\n\n{names_block}"
        signatures = [
            (len(content_rows), "Tanda Tangan Mahasiswa", mhs_sig),
            (len(content_rows) + 1, "Tanda Tangan Calon Pembimbing", f"{tgl}\n\n\n\n{meta.get('pembimbing_1', '[Nama Calon Pembimbing]')}\nNIP/NIK: {meta.get('nip_nik_1', '-')}"),
        ]
        for row_idx, label, sig_text in signatures:
            row = t_cnt.rows[row_idx]
            row.cells[0].width = Cm(4.8)
            row.cells[1].width = Cm(12.2)
            row.cells[0].paragraphs[0].add_run(label).bold = True
            row.cells[1].paragraphs[0].text = sig_text
