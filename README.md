# Riset Loh Ya (`riset-loh-ya`)

Paket plugin Antigravity untuk membantu penyusunan skripsi S1 **Nonimplementatif-Analitik (Kuantitatif)** FILKOM UB v3.0 yang terintegrasi dengan **Research Design Model Canvas (RDMC)**, alur bertahap dengan **Gate Persetujuan User** + bukti baris (`audit-tahap/`), sitasi **Harvard-Anglia**, kontrol penuh proyek **LaTeX (`skripsi-latex`)**, dan generator dokumen **`.docx`** resmi.

---

## Instalasi & Penghubungan Workspace

### Opsi 1 — Instalasi Global via `agy plugin install`

```powershell
# Install langsung dari repositori GitHub
agy plugin install https://github.com/azkalbhqi/riset-loh-ya

# Atau validasi & aktifkan secara lokal
agy plugin validate . --strict
agy plugin enable riset-loh-ya
```

> Setelah instalasi plugin baru, *restart* Antigravity / `agy` agar seluruh skill dan perintah `/skripsi-*` aktif secara global di semua proyek.

### Opsi 2 — Penghubungan di Level Workspace (Bersama `skripsi-latex`)

Jika Anda menyimpan `riset-loh-ya/` berdampingan dengan proyek `skripsi-latex/` dalam satu folder kerja, tambahkan `.agents/skills.json` pada root workspace:

```json
{
  "entries": [
    { "path": "riset-loh-ya/skills" }
  ]
}
```

Seluruh 12 skill akan otomatis terbaca oleh Antigravity tanpa perlu instalasi global.

---

## Integrasi Template LaTeX FILKOM UB (`skripsi-latex`)

Skill **`/skripsi-latex`** dibangun khusus untuk mengendalikan penuh template LaTeX skripsi FILKOM UB dari repositori **[aryoxp/skripsi-latex](https://github.com/aryoxp/skripsi-latex)** yang dibuat oleh **Ir. Aryo Pinandito, S.T., M.MT, Ph.D** (`skripsi-filkom.cls`).

```powershell
# Clone template LaTeX resmi FILKOM UB karya Ir. Aryo Pinandito, S.T., M.MT, Ph.D
git clone https://github.com/aryoxp/skripsi-latex
```

### Kemampuan Kontrol Penuh (`/skripsi-latex` & `latex_tool.py`)

- **Status & Diagnostik Lingkungan (`status`, `doctor`):** Memeriksa metadata, mode dokumen, *placeholder* bawaan template, kesegaran PDF, serta ketersediaan `pdflatex`, `bibtex`, dan seluruh paket `.sty` yang dibutuhkan `skripsi-filkom.cls`.
- **Metadata & Mode Proposal / Skripsi (`set-meta`):** Memperbarui `\title`, `\titleen`, `\nama`, `\nim`, pembimbing tunggal/ganda, serta blok `\kadep` secara otomatis dari `profil-mahasiswa.md` dan `naskah/bagian-awal.md`, sekaligus beralih mode `--mode proposal` (Bab 1–3) atau `--mode skripsi` (Bab 1–6).
- **Sinkronisasi Bagian Awal & Bab (`sync-frontmatter`, `sync-chapter`, `sync-all`):** Mengonversi draf Markdown (`naskah/bagian-awal.md`, `naskah/bab-01`–`bab-06`) ke `abstrak.tex`, `abstract.tex`, `prakata.tex`, dan `babs/1-pendahuluan.tex`–`6-penutup.tex` sambil menjaga aturan kelas `skripsi-filkom.cls` (mempertahankan `\pagenumbering{arabic}` pada Bab 1 dan melarang `\subsubsection` karena di-remap ke `\subsubsubsection` yang tidak terdefinisi).
- **Manajemen BibTeX Harvard-Anglia (`bib list|add|remove|sync-check`):** Menjaga paritas 1-ke-1 antara sitasi `\citep`/`\citet` di `.tex`, entri `referensi.bib`, dan status `DIGUNAKAN` di `bank-referensi.md`.
- **Generator Diagram (`render-diagram`):** Merender model hipotesis, *flowchart*, Mermaid, atau Graphviz langsung ke `skripsi-latex/babs/images/` (`mmdc` → `dot` → `Pillow`) lengkap dengan potongan kode `\begin{figure}`.
- **Audit & Kompilasi PDF (`audit`, `build`, `clean`):** Memeriksa sitasi, `\label`/`\ref`, keberadaan gambar, jumlah kata judul (10–15) & abstrak (200–300), aturan RDMC, lalu mengompilasi PDF (`pdflatex` → `bibtex` → `pdflatex` × 2) dan membersihkan berkas bantu.

### Prasyarat LaTeX (Kompilasi Lokal)

Pastikan distribusi LaTeX (**MiKTeX** atau **TeX Live**) sudah terpasang. Untuk memeriksa paket yang dibutuhkan `skripsi-filkom.cls`, jalankan:

```powershell
python skills/skripsi-latex/scripts/latex_tool.py doctor
```

Pada MiKTeX, paket tambahan yang sering perlu dipasang sekali di awal antara lain:

```powershell
miktex packages install csquotes nowidow chngcntr tocloft parskip bera fancyvrb appendix carlito
```

---

## Standar Bab 4–5 (Skripsi Full)

Untuk penyusunan naskah akhir (Bab 1–3 selaras Proposal, Bab 4–6 berbasis data dan lampiran hasil), skill `/skripsi-export`, `/skripsi-audit`, `/skripsi-latex`, dan `log-data-hasil.md` menegakkan 5 komponen empiris utama:

1. **Tabel statistika deskriptif lengkap** atas data yang dikumpulkan.
2. **Analisis data** (uji prasyarat/asumsi + uji inferensial sesuai `M05`) yang langsung menjawab setiap rumusan masalah.
3. **Interpretasi hasil analisis** sebagai jawaban tegas atas rumusan masalah.
4. **Visualisasi wajib sesuai jenis uji** (disimpan di `babs/images/`):
   - **Uji beda** → **Boxplot** perbandingan kelompok yang dibandingkan.
   - **Uji korelasi** → **Correlation map** (*heatmap* korelasi).
   - **Uji pengaruh** → **Plot model linear/regresi**.
5. **Uraian penjelasan "mengapa" (Bab 5 Pembahasan)** berdasarkan **data dan fakta observasi saat eksperimen/pengambilan data** (diperkuat literatur Bab 2) — bukan opini pribadi peneliti dan dilarang menggunakan penalaran sirkular.

---

## Prasyarat Python (untuk `/skripsi-docx` & Diagram)

```powershell
pip install -r skills/skripsi-docx/requirements.txt
```

Template resmi (`template_SA2-01A.odt`, `Template-ProposalSkripsi-v3.0.docx`, `Template-Skripsi-v3.0.docx`, dan `Research Design Model Canvas v2.docx`) sudah dibundel di `skills/skripsi-docx/resources/templates/`, sehingga generator `.docx` tetap berfungsi penuh bahkan di folder proyek mahasiswa yang masih kosong. Generator diagram mendukung hierarki otomatis **`mmdc` (Mermaid CLI) → `dot` (Graphviz) → `Pillow` (fallback Python murni)**.

---

## Daftar Skill di Dalam Plugin (`12 Skills`)

| Command / Skill | Fungsi |
| :--- | :--- |
| `/skripsi-init` | Inisialisasi ruang kerja persisten (`AGENTS.md`, `profil-mahasiswa.md`, `matakuliah.md`, `checklist-tahap.md`, `kontrak-riset.md`, `bank-referensi.md`, `log-data-hasil.md`, `naskah/`, `audit-tahap/`, `referensi/`, `data/`, `analisis/`). |
| `/skripsi-topic` | Penentuan & validasi topik kuantitatif sesuai MK pilihan, bidang FILKOM, serta penurunan masalah → variabel → instrumen RDMC. |
| `/research-design-canvas` | Orkestrator penyusunan `LB01`–`LB06`, `LR01`–`LR06`, `M01`–`M05` secara bertahap dengan gate persetujuan. |
| `/skripsi-audit` | Audit item-per-item kode RDMC (`CLB01-01` s.d. `M05-02`), standar Bab 4–5, & penyimpanan perbandingan baris + bukti ke `audit-tahap/tahap-XX-*.md`. |
| `/skripsi-cite` | Sinkronisasi 1-ke-1 sitasi teks, status `bank-referensi.md`, `referensi.bib`, & `Daftar Referensi` **Harvard-Anglia**. |
| `/skripsi-paraphrase` | Parafrase mendalam berbasis ide & sintesis multi-paper agar similarity `< 25%`. |
| `/skripsi-polish` | *Proofreading* KBBI baku, judul, abstrak, ilustrasi, dan kelayakan tata tulis FILKOM UB v3.0 (Markdown maupun LaTeX). |
| `/skripsi-humanize` | Penghalusan gaya kalimat agar natural dan bebas pola tulisan AI generik sambil mempertahankan sintaks LaTeX & RDMC. |
| `/skripsi-export` | Konversi desain RDMC ke Bab 1–6 (Urutan Bab 1–3 RDMC, Bab 4–6 FILKOM, tanpa Jadwal Penelitian) untuk Markdown maupun `skripsi-latex`. |
| `/skripsi-docx` | Generator `.docx` OOP (`praproposal` SA2-01A, `proposal`, `skripsi`, dan `rdmc`). |
| `/skripsi-latex` | Kontrol penuh proyek LaTeX `skripsi-latex` (`template.tex`, `babs/*.tex`, `referensi.bib`, diagram `babs/images/`, audit LaTeX/RDMC, & kompilasi PDF `pdflatex` + `bibtex`). |
| `/skripsi-help` | Panduan cepat perintah dan peta kode checklist RDMC. |

---

## Kredit & Referensi

- **Template LaTeX Skripsi FILKOM UB (`skripsi-latex` / `skripsi-filkom.cls`):** Dibuat oleh **Ir. Aryo Pinandito, S.T., M.MT, Ph.D** — [https://github.com/aryoxp/skripsi-latex](https://github.com/aryoxp/skripsi-latex)
- **Repositori Dasar (`riset-loh-ya`):** [https://github.com/Ranoes/riset-loh-ya](https://github.com/Ranoes/riset-loh-ya)
- **Panduan Skripsi FILKOM UB v3.0** & **Research Design Model Canvas (RDMC — Edisi Penelitian Kuantitatif)**
