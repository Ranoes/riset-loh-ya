"""FILKOM UB v3.0 Final Skripsi builder."""

from __future__ import annotations

from .base import AcademicTemplateBuilder


class SkripsiBuilder(AcademicTemplateBuilder):
    """Builds complete Skripsi .docx from Template-Skripsi-v3.0.docx."""

    default_template = "Template-Skripsi-v3.0.docx"
    is_proposal = False

    def populate(self, data: dict) -> None:
        self.update_cover(data)
        self._update_front_matter(data)
        self._update_supervisor_table(data)
        self.populate_academic_body(data)

    def _update_front_matter(self, data: dict) -> None:
        assert self.doc is not None
        meta = data.get("meta", {})
        approval_mode = meta.get("halaman_persetujuan_atau_pengesahan", "pengesahan").lower()
        judul = meta.get("judul", "JUDUL SKRIPSI").upper()
        researchers = self._resolve_researchers(meta)
        nama_inline = ", ".join(r["nama"] for r in researchers)
        nama_block = "\n".join(r["nama"] for r in researchers) if len(researchers) > 1 else researchers[0]["nama"]
        nim_block = (
            "\n".join(f"NIM: {r['nim']}" for r in researchers)
            if len(researchers) > 1
            else f"NIM: {researchers[0]['nim']}"
        )
        gelar = meta.get("gelar", "Sarjana Komputer")
        jurusan = meta.get("jurusan", "Jurusan Sistem Informasi")
        tgl_lulus = meta.get("tanggal_lulus", "[Tanggal Lulus]")
        tgl_dok = meta.get("tanggal_dokumen", "[Kota, Tanggal]")
        email = meta.get("email", "email@student.ub.ac.id")
        if len(researchers) > 1 and any(r.get("email") for r in researchers):
            email = ", ".join(r["email"] for r in researchers if r.get("email"))
        p1 = meta.get("pembimbing_1", "Nama Pembimbing 1")
        p2 = meta.get("pembimbing_2", "Nama Pembimbing 2")
        kajur = meta.get("ketua_jurusan", "Nama Ketua Jurusan")
        nip_kajur = meta.get("nip_ketua_jurusan", "-")

        for idx in range(24, min(83, len(self.doc.paragraphs))):
            p = self.doc.paragraphs[idx]
            t = p.text.strip()
            if idx == 24 and ("PENGESAHAN" in t or "PERSETUJUAN" in t):
                self.set_para_text_preserve_style(p, "PERSETUJUAN" if approval_mode == "persetujuan" else "PENGESAHAN")
            elif idx == 25 and t == "JUDUL SKRIPSI":
                self.set_para_text_preserve_style(p, judul)
            elif idx == 30 and "Sarjana Komputer" in t:
                self.set_para_text_preserve_style(p, f"memperoleh gelar {gelar}")
            elif idx in (33, 62) and t == "Nama Mahasiswa":
                self.set_para_text_preserve_style(p, nama_block)
            elif idx in (34, 63) and t.startswith("NIM:"):
                self.set_para_text_preserve_style(p, nim_block)
            elif idx == 36 and approval_mode == "persetujuan":
                self.set_para_text_preserve_style(p, "")
            elif idx == 37:
                self.set_para_text_preserve_style(p, "" if approval_mode == "persetujuan" else tgl_lulus)
            elif idx == 42 and approval_mode == "persetujuan":
                self.set_para_text_preserve_style(p, "")
            elif idx == 43:
                self.set_para_text_preserve_style(p, "" if approval_mode == "persetujuan" else f"Ketua {jurusan}")
            elif idx == 49:
                self.set_para_text_preserve_style(p, "" if approval_mode == "persetujuan" else kajur)
            elif idx == 50:
                self.set_para_text_preserve_style(p, "" if approval_mode == "persetujuan" else f"NIP: {nip_kajur}")
            elif idx == 51 and t.startswith("/*"):
                self.set_para_text_preserve_style(p, "")
            elif idx == 57 and t.startswith("Malang,"):
                self.set_para_text_preserve_style(p, tgl_dok)
            elif idx == 65 and data.get("prakata"):
                prakata_items = data["prakata"] if isinstance(data["prakata"], list) else [data["prakata"]]
                self.set_para_inline_preserve_style(p, prakata_items[0], allow_bold=False)
                anchor = p
                for extra_p in prakata_items[1:]:
                    anchor = self.insert_paragraph_after(anchor, style_name=p.style.name if p.style else None)
                    self.add_inline_formatted_runs(anchor, str(extra_p), allow_bold=False)
            elif idx == 67 and t.startswith("Malang,"):
                self.set_para_text_preserve_style(p, tgl_dok)
            elif idx == 70 and "email@" in t:
                self.set_para_text_preserve_style(p, email)
            elif idx == 72:
                self.set_para_text_preserve_style(p, f"{nama_inline}, {meta.get('judul', 'Judul Skripsi')}")
            elif idx == 73:
                self.set_para_text_preserve_style(p, f"Pembimbing: {p1} dan {p2}")
            elif idx == 74 and data.get("abstrak_id"):
                abs_items = data["abstrak_id"] if isinstance(data["abstrak_id"], list) else [data["abstrak_id"]]
                self.set_para_inline_preserve_style(p, abs_items[0], allow_bold=False)
                anchor = p
                for extra_p in abs_items[1:]:
                    anchor = self.insert_paragraph_after(anchor, style_name=p.style.name if p.style else None)
                    self.add_inline_formatted_runs(anchor, str(extra_p), allow_bold=False)
            elif idx in (75, 76) and data.get("abstrak_id"):
                self.set_para_text_preserve_style(p, "")
            elif idx == 78 and data.get("kata_kunci_id"):
                self.set_para_inline_preserve_style(p, f"Kata kunci: {', '.join(data['kata_kunci_id'])}", allow_bold=False)
            elif idx == 80:
                self.set_para_text_preserve_style(p, f"{nama_inline}, {meta.get('judul_en', meta.get('judul', 'Thesis Title'))}")
            elif idx == 81:
                self.set_para_text_preserve_style(p, f"Supervisors: {p1} and {p2}")
            elif idx == 82 and data.get("abstrak_en"):
                abs_en = data["abstrak_en"] if isinstance(data["abstrak_en"], list) else [data["abstrak_en"]]
                self.set_para_inline_preserve_style(p, abs_en[0], allow_bold=False)
                anchor = p
                for extra_p in abs_en[1:]:
                    anchor = self.insert_paragraph_after(anchor, style_name=p.style.name if p.style else None)
                    self.add_inline_formatted_runs(anchor, str(extra_p), allow_bold=False)
                if data.get("kata_kunci_en"):
                    kw_p = self.insert_paragraph_after(anchor, style_name="Normal")
                    self.add_inline_formatted_runs(kw_p, f"Keywords: {', '.join(data['kata_kunci_en'])}", allow_bold=False)

    def _update_supervisor_table(self, data: dict) -> None:
        assert self.doc is not None
        if not self.doc.tables:
            return
        meta = data.get("meta", {})
        t0 = self.doc.tables[0]
        if len(t0.rows) < 1 or len(t0.rows[0].cells) < 2:
            return

        supervisors = [
            (0, "Dosen Pembimbing I", meta.get("pembimbing_1", "Nama Pembimbing 1"), meta.get("nip_nik_1", "-")),
            (-1, "Dosen Pembimbing II", meta.get("pembimbing_2", "Nama Pembimbing 2"), meta.get("nip_nik_2", "-")),
        ]
        for col_idx, role_label, sup_name, sup_id in supervisors:
            cell = t0.rows[0].cells[col_idx]
            if cell.paragraphs:
                self.set_para_text_preserve_style(cell.paragraphs[0], role_label)
            if len(cell.paragraphs) >= 8:
                self.set_para_text_preserve_style(cell.paragraphs[6], sup_name)
                self.set_para_text_preserve_style(cell.paragraphs[7], f"NIP/NIK: {sup_id}")
            if len(cell.paragraphs) >= 9:
                self.set_para_text_preserve_style(cell.paragraphs[8], "")
