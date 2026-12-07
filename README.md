# Riset Loh Ya (`riset-loh-ya`)

Paket plugin Antigravity untuk membantu penyusunan skripsi S1 **Nonimplementatif-Analitik (Kuantitatif)** FILKOM UB v3.0 terintegrasi **Research Design Model Canvas (RDMC)**, alur bertahap dengan **Gate Persetujuan User** + bukti baris (`audit-tahap/`), sitasi **Harvard-Anglia**, dan generator dokumen `.docx` resmi.

## Instalasi via `agy plugin install`

```powershell
# Install langsung dari repositori GitHub
agy plugin install https://github.com/<owner>/riset-loh-ya

# Atau validasi & aktifkan secara lokal
agy plugin validate . --strict
agy plugin enable riset-loh-ya
```

> Setelah instalasi plugin baru, *restart* Antigravity / `agy` agar seluruh skill dan perintah `/skripsi-*` aktif secara global di semua proyek.

### Prasyarat Python (untuk `/skripsi-docx`)

```powershell
pip install -r skills/skripsi-docx/requirements.txt
```

Template resmi (`template_SA2-01A.odt`, `Template-ProposalSkripsi-v3.0.docx`, `Template-Skripsi-v3.0.docx`, dan `Research Design Model Canvas v2.docx`) sudah dibundel di `skills/skripsi-docx/resources/templates/`, sehingga generator `.docx` tetap berfungsi penuh bahkan di folder proyek mahasiswa yang masih kosong. Generator diagram mendukung hierarki otomatis **`mmdc` (Mermaid CLI) → `dot` (Graphviz) → `Pillow` (fallback Python murni)**.

## Daftar Skill di Dalam Plugin (`11 Skills`)

| Command / Skill | Fungsi |
| :--- | :--- |
| `/skripsi-init` | Inisialisasi ruang kerja persisten (`AGENTS.md`, `profil-mahasiswa.md`, `matakuliah.md`, `checklist-tahap.md`, `kontrak-riset.md`, `bank-referensi.md`, `log-data-hasil.md`, `naskah/`, `audit-tahap/`, `referensi/`, `data/`, `analisis/`). |
| `/skripsi-topic` | Penentuan & validasi topik kuantitatif sesuai MK pilihan, bidang FILKOM, serta penurunan masalah → variabel → instrumen RDMC. |
| `/research-design-canvas` | Orkestrator penyusunan `LB01`–`LB06`, `LR01`–`LR06`, `M01`–`M05` secara bertahap dengan gate persetujuan. |
| `/skripsi-audit` | Audit item-per-item kode RDMC (`CLB01-01` s.d. `M05-02`) + penyimpanan file perbandingan baris & bukti ke `audit-tahap/tahap-XX-*.md`. |
| `/skripsi-cite` | Sinkronisasi 1-ke-1 sitasi teks, status `bank-referensi.md`, & `Daftar Referensi` **Harvard-Anglia**. |
| `/skripsi-paraphrase` | Parafrase mendalam berbasis ide & sintesis multi-paper agar similarity `< 25%`. |
| `/skripsi-polish` | *Proofreading* KBBI baku, judul, abstrak, ilustrasi, dan kelayakan tata tulis FILKOM UB v3.0. |
| `/skripsi-humanize` | Penghalusan gaya kalimat agar natural dan bebas pola tulisan AI generik. |
| `/skripsi-export` | Konversi desain RDMC ke Bab 1–6 (Urutan Bab 1–3 RDMC, Bab 4–6 FILKOM, tanpa Jadwal Penelitian). |
| `/skripsi-docx` | Generator `.docx` OOP (`praproposal` SA2-01A, `proposal`, `skripsi`, dan `rdmc`). |
| `/skripsi-help` | Panduan cepat perintah dan peta kode checklist RDMC. |
