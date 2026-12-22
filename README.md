# Riset Loh Ya (`riset-loh-ya`)

Plugin **Antigravity** untuk mendampingi penyusunan riset dan skripsi kuantitatif S1 secara terstruktur—mulai dari validasi topik, perancangan latar belakang–tinjauan pustaka–metodologi bertahap dengan **gerbang persetujuan (*approval gate*)** dan log audit berbasis bukti (`audit-tahap/`), paket survei lapangan, paritas sitasi **Harvard-Anglia**, hingga dokumen **`.docx`** dan **LaTeX PDF** siap cetak.

---

## Alur Kerja Ringkas

1. **Inisialisasi & Topik:** `/skripsi-init` menyiapkan struktur berkas kerja persisten (`naskah/`, `audit-tahap/`, `referensi/`, `data/`, `analisis/`), lalu `/skripsi-topic` memvalidasi topik, variabel, dan instrumen kuantitatif.
2. **Desain & Penulisan Bertahap:** `/research-design-canvas` menyusun blok Latar Belakang, Tinjauan Pustaka, dan Metodologi secara bertahap dengan kontrol kualitas lewat `/skripsi-audit`, `/skripsi-cite`, `/skripsi-paraphrase`, `/skripsi-polish`, dan `/skripsi-humanize`.
3. **Pengumpulan Data:** `/skripsi-survey` menyiapkan surat pengantar, kuesioner bebas jargon, booklet uji coba, dan skrip Google Form.
4. **Kompilasi Naskah Akhir:** `/skripsi-export` menyatukan draf Bab 1–6 (Markdown atau LaTeX), lalu `/skripsi-docx` atau `/skripsi-latex` menghasilkan dokumen final.

---

## Instalasi

### Opsi 1 — Instalasi Global via `agy`

```powershell
# Install langsung dari GitHub
agy plugin install https://github.com/Ranoes/riset-loh-ya

# Atau validasi & aktifkan dari direktori lokal
agy plugin validate . --strict
agy plugin enable riset-loh-ya
```

> Setelah instalasi, *restart* Antigravity / `agy` agar seluruh 13 skill aktif secara global.

### Opsi 2 — Penghubungan di Level Workspace

Jika `riset-loh-ya/` diletakkan berdampingan dengan folder proyek riset atau `skripsi-latex/` dalam satu workspace, tambahkan `.agents/skills.json` pada root workspace:

```json
{
  "entries": [
    { "path": "riset-loh-ya/skills" }
  ]
}
```

Seluruh skill akan otomatis terbaca oleh Antigravity tanpa instalasi global.

---

## Daftar Skill (`13 Skills`)

| Perintah | Peran |
| :--- | :--- |
| `/skripsi-init` | Menginisialisasi ruang kerja persisten (`AGENTS.md`, `profil-mahasiswa.md`, `matakuliah.md`, `checklist-tahap.md`, `kontrak-riset.md`, `bank-referensi.md`, `log-data-hasil.md`, dan folder kerja). |
| `/skripsi-topic` | Menelusuri dan memvalidasi topik kuantitatif, dukungan mata kuliah pilihan, variabel, serta instrumen pengukuran. |
| `/research-design-canvas` | Orkestrator penyusunan bertahap Latar Belakang, Tinjauan Pustaka, dan Metodologi dengan gerbang persetujuan per tahap. |
| `/skripsi-audit` | Mengaudit kesesuaian logis antarbagian, validasi instrumen/uji statistik, standar empiris Bab 4–5, serta menyimpan bukti baris ke `audit-tahap/`. |
| `/skripsi-cite` | Menjaga paritas 1-ke-1 antara sitasi di naskah, status `bank-referensi.md`, `referensi.bib`, dan daftar referensi **Harvard-Anglia**. |
| `/skripsi-paraphrase` | Melakukan parafrase struktural berbasis ide dan sintesis multi-referensi untuk menjaga tingkat kemiripan teks `< 25%`. |
| `/skripsi-polish` | Menyunting tata tulis ilmiah KBBI baku, judul, abstrak, tabel, gambar, persamaan, dan kerapian format naskah (Markdown & LaTeX). |
| `/skripsi-humanize` | Menghaluskan diksi agar lebih alami dan bebas pola kalimat robotik tanpa merusak sintaks LaTeX maupun akurasi data. |
| `/skripsi-export` | Mengonversi rancangan desain riset menjadi struktur utuh Bab 1–6 (Markdown maupun proyek `skripsi-latex`). |
| `/skripsi-docx` | Generator `.docx` berorientasi objek (Praproposal, Proposal, Skripsi Final, dan Kanvas Riset) dengan native equation OMML, hyperlink, caption otomatis, & diagram. |
| `/skripsi-latex` | Pengendali penuh proyek LaTeX (`template.tex`, `babs/*.tex`, `referensi.bib`, diagram `babs/images/`, audit, & kompilasi PDF `pdflatex` + `bibtex`). |
| `/skripsi-survey` | Menyusun paket lapangan responden: surat pengantar + kuesioner 2 halaman, booklet lipat 3 A4 *landscape*, skrip Google Form (`.gs`), dan template distribusi WhatsApp. |
| `/skripsi-help` | Panduan ringkas alur perintah, kode audit, dan aturan validasi utama. |

---

## Dukungan Output & Standar Penulisan

### 1. Generator Dokumen Word (`/skripsi-docx`)
- Mendukung keluaran **Praproposal**, **Proposal**, **Skripsi Final**, dan **Kanvas Desain Riset** dari template bawaan di `skills/skripsi-docx/resources/templates/`.
- Mendukung persamaan matematika **OMML** (`$...$` / `$$...$$`), tautan referensi **hyperlink** aktif, *restart* penomoran daftar antarbagian, caption **Daftar Tabel/Gambar** otomatis, serta rendering diagram (`mmdc` → `dot` → `Pillow`).

### 2. Kontrol Proyek LaTeX (`/skripsi-latex`)
- Dirancang untuk bekerja langsung dengan template LaTeX dari **[aryoxp/skripsi-latex](https://github.com/aryoxp/skripsi-latex)**:
  - `status` & `doctor` — memeriksa metadata, mode dokumen, *placeholder*, dan kelengkapan paket LaTeX.
  - `set-meta` & `sync-all` — menyinkronkan metadata, bagian awal, dan bab Markdown ke berkas `.tex` (mode `--mode proposal` Bab 1–3 maupun `--mode skripsi` Bab 1–6).
  - `bib`, `render-diagram`, `audit`, `build`, & `clean` — manajemen BibTeX Harvard-Anglia, ekspor diagram ke `babs/images/`, audit naskah, dan kompilasi PDF (`pdflatex` → `bibtex` → `pdflatex` × 2).

### 3. Standar Empiris Bab 4–5 (Naskah Akhir)
Untuk menjaga keterlacakan hasil dari rancangan penelitian, penyusunan Bab 4–5 menegakkan 5 komponen utama:
1. **Statistika deskriptif lengkap** atas data yang terkumpul.
2. **Uji prasyarat/asumsi & uji inferensial** yang selaras dengan metode analisis dan menjawab tiap rumusan masalah.
3. **Interpretasi hasil** yang tegas dan objektif terhadap hipotesis.
4. **Visualisasi wajib sesuai jenis uji** (`boxplot` untuk uji beda, *correlation heatmap* untuk uji korelasi, dan plot regresi/linear untuk uji pengaruh).
5. **Pembahasan berbasis bukti** yang menjelaskan *mengapa* temuan terjadi berdasarkan data observasi lapangan/eksperimen dan literatur terkait.

---

## Prasyarat Lingkungan

### Python (untuk `/skripsi-docx`, `/skripsi-survey`, & Diagram)

```powershell
pip install -r skills/skripsi-docx/requirements.txt
```

### LaTeX (opsional, untuk kompilasi lokal `/skripsi-latex`)

Pasang **MiKTeX** atau **TeX Live**, lalu cek kesiapan paket melalui:

```powershell
python skills/skripsi-latex/scripts/latex_tool.py doctor
```

Pada MiKTeX, paket tambahan yang umumnya perlu dipasang sekali di awal:

```powershell
miktex packages install csquotes nowidow chngcntr tocloft parskip bera fancyvrb appendix carlito
```

---

## Kredit

- **Template LaTeX (`skripsi-latex`):** Ir. Aryo Pinandito, S.T., M.MT, Ph.D — [aryoxp/skripsi-latex](https://github.com/aryoxp/skripsi-latex)
- **Repositori Plugin (`riset-loh-ya`):** [Ranoes/riset-loh-ya](https://github.com/Ranoes/riset-loh-ya)
