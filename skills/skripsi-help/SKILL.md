---
name: skripsi-help
description: >-
  Displays a concise quick-reference guide for the entire skripsi/RDMC skill suite,
  all RDMC checklist codes (CLB01-01 to M05-02), non-negotiable red flags, and when to
  use each /skripsi-* command. Use when the user invokes /skripsi-help or asks how to
  use the RDMC/skripsi skills or what a checklist code means.
---

# Skripsi & RDMC Quick Reference (`/skripsi-help`)

When invoked, output a **one-shot, clear, scannable quick reference** in Indonesian (do not modify any workspace files). Read [canvas-rubric.md](../research-design-canvas/references/canvas-rubric.md) only if the user asks for the detailed definition of a specific code beyond the summary below.

## Content to Present

### 1. Daftar Perintah Skill yang Tersedia
| Perintah | Kapan Dipakai | Fungsi Utama |
| :--- | :--- | :--- |
| `/research-design-canvas` | Menyusun dari nol / alur lengkap | Orkestrator interaktif (`LB` → `LR` → `M`), salin *worksheet* kosong, dan kompilasi `KLB`/`KLR`. |
| `/skripsi-init` | Memulai project skripsi persisten | Membuat `AGENTS.md`, `profil-mahasiswa.md`, `matakuliah.md`, `checklist-tahap.md`, `saran-dosen.md`, `kontrak-riset.md`, `bank-referensi.md`, `log-data-hasil.md`, `naskah/`, `referensi/`, `data/`, & `analisis/`. |
| `/skripsi-topic` | Awal penentuan topik/judul | Mencari/memvalidasi topik **Nonimplementatif-Analitik** dari MK pilihan, cek bidang FILKOM, turunkan variabel & instrumen. |
| `/skripsi-audit` | Cek kualitas draf/proposal | Audit item-per-item kode checklist (`CLB*`, `CLR*`, `M*`), konsistensi cakupan lapangan, anti-kebocoran istilah repo/internal, & beri saran perbaikan. |
| `/skripsi-cite` | Merapikan sitasi & referensi | Format & sinkronisasi 1-ke-1 sitasi teks, status (`DIGUNAKAN`/`TIDAK DIGUNAKAN` & `SUDAH DIUNDUH`/`BELUM DIUNDUH`), unduh OA ke `referensi/`, & `RF` **Harvard-Anglia**. |
| `/skripsi-polish` | *Proofreading* naskah | Cek judul (10–15 kata), abstrak (200–300 kata), KBBI baku, ejaan `di/ke/dari`, *italic*, `Tabel/Gambar X.Y`, kebocoran artefak internal, & plagiasi `<25%`. |
| `/skripsi-humanize` | Menghilangkan kesan tulisan AI | Menaturalkan ritme kalimat, membuang klise/transisi repetitif AI tanpa mengubah logika RDMC, angka, & KBBI. |
| `/skripsi-paraphrase` | Bab 2, Bab 5, & turunkan similarity | Parafrase struktural berbasis ide inti + sintesis dengan sitasi **Harvard-Anglia** (bukan tukar sinonim) agar `<25%`. |
| `/skripsi-export` | Konversi ke Bab 1–6 | Mengubah `KLB`, `KLR`, `M01`–`M05`, `RF`, & `log-data-hasil.md` menjadi struktur Bab Skripsi FILKOM (tanpa Jadwal Penelitian). |
| `/skripsi-docx` | Cetak dokumen Word `.docx` | Membangkitkan file `.docx` resmi (`praproposal`, `proposal`, `skripsi`, `rdmc`) dengan persamaan OMML, tautan klik, tabel `tblHeader`/`cantSplit`, & `--update-fields`. |
| `/skripsi-latex` | Kontrol penuh `skripsi-latex` | Mengelola `template.tex` (metadata & mode proposal/skripsi), `abstrak.tex`/`abstract.tex`/`prakata.tex`, sinkronisasi `babs/*.tex`, `referensi.bib`, diagram `babs/images/`, audit, & kompilasi PDF. |
| `/skripsi-survey` | Paket lapangan & responden | Membuat surat + kuesioner 2 halaman hitam-putih `Calibri` bebas jargon, booklet lipat 3 A4 *landscape*, skrip Google Form (`.gs`), & draf pesan WA. |
| `/skripsi-help` | Lupa kode / bingung mulai | Menampilkan panduan cepat ini. |

### 2. File Memori Persisten, `audit-tahap/`, & Integrasi `Scientific Literature`
- **File fondasi (`/skripsi-init`):** `AGENTS.md` (auto-load tiap chat), `profil-mahasiswa.md` (biodata), `matakuliah.md` (daftar MK yang ditempuh tanpa nilai), `checklist-tahap.md`, `saran-dosen.md`, `kontrak-riset.md`, `bank-referensi.md`, `log-data-hasil.md`, `naskah/bagian-awal.md` & `bab-01..06`, `audit-tahap/` (perbandingan RDMC baris + bukti & Gate ACC per tahap), `referensi/` (PDF asli), `data/` (`mentah/` & `terolah/`), dan `analisis/` (skrip & grafik).
- **Status Referensi di `bank-referensi.md`:** `DIGUNAKAN` / `TIDAK DIGUNAKAN` (hanya `DIGUNAKAN` masuk Daftar Referensi final) + `SUDAH DIUNDUH` / `BELUM DIUNDUH` (path di `referensi/`).
- **Plugin `Scientific Literature`:** Dipakai otomatis untuk mencari paper (`literature-search-openalex`/`arxiv`), unduh PDF OA ke `referensi/` (`paper-finder`), bedah PDF (`paper-processing`), dan verifikasi klaim (`citation-checker`). Jika plugin belum terpasang, skill akan mem-prompt pemasangannya lewat Marketplace.
- **Lapisan *Q1-Rigor, S1-Feasible* (`q1-rigor-s1.md`):** Pelengkap non-overriding agar skripsi S1 setara rigor jurnal Q1 tanpa beban S3 — mencakup **4 pola *gap***, sintesis *concept-centric*, **AVE/CR/HTMT/CMB**, pelaporan ***effect size*** ($R^2, f^2, d, \eta^2, \beta$), *attention check* & anti-CMB survei, abstrak 5-pilar, serta *boundary conditions* & *threats to validity* Bab 5.

### 3. Peta Kode Checklist RDMC
- **LB (Latar Belakang):**
  - `LB01` Pengantar (`CLB01-01`)
  - `LB02` Ruang Lingkup (`CLB02-01` batasan, `CLB02-02` fenomena)
  - `LB03` Masalah Penelitian (`CLB03-01` konstruk terukur, `CLB03-02` bukti dari ruang lingkup, `CLB03-03` jumlah masalah = jumlah bukti, `CLB03-04` urgensi non-"belum diteliti", `CLB03-05` urgensi dari dalam `LB02`)
  - `LB04` Rumusan Masalah (`CLB04-01` kalimat tanya, `CLB04-02` IV, `CLB04-03` DV, `CLB04-04` diturunkan dari masalah, `CLB04-05` variabel dari masalah bukan instrumen, `CLB04-06` instrumen ukur, `CLB04-07` padanan manfaat)
  - `LB05` Tujuan (`CLB05-01` ukur variabel + analisis inferensial per rumusan masalah)
  - `LB06` Manfaat (`CLB06-01` pembaca spesifik, `CLB06-02` bukan pengetahuan/produk/angka/rekomendasi umum)
  - `KLB`: Kompilasi `LB01`–`LB06`
- **LR (Literature Review):**
  - `LR01` Pengantar (`CLR01-01`), `LR02` Sejarah (`CLR02-01`), `LR03` Dasar Teori (`CLR03-01` definisi teori, `CLR03-02` instrumen), `LR04` Urgensi (`CLR04-01`, `CLR04-02`), `LR05` Research Gap (`CLR05-01`), `LR06` Kesimpulan (`CLR06-01`), `KLR`: Kompilasi `LR01`–`LR06`
- **M (Metodologi) & RF:**
  - `M01` Variabel (`M01-01` IV, `M01-02` DV, `M01-03` tipe skor: *Single-item* / *Summed* / *Net*)
  - `M02` Model Hipotesis (`M02-01` variabel, `M02-02` garis hubungan, `M02-03` $H_0$/$H_a$)
  - `M03` Instrumen (`M03-01` pemetaan instrumen + uji validitas/reliabilitas)
  - `M04` Pengumpulan Data (`M04-01` sumber *repeatable* + sampling, `M04-02` *confounding variables*)
  - `M05` Analisis Data (`M05-01` hipotesis -> uji inferensial + praproses/normalitas, `M05-02` -> rumusan masalah)
  - `RF` Daftar Referensi: **Harvard-Anglia** (alfabetis, hanya sumber yang disitasi)

### 4. 7 *Red Flags* Terbesar yang Selalu Ditolak RDMC
1. Rumusan masalah kualitatif/teknis (*"Bagaimana perbedaan..."*, *"Bagaimana membangun..."*, *"Apakah..."*, *"Seberapa efektif..."*).
2. Menjadikan *"belum pernah diteliti"* sebagai alasan urgensi (`CLB03-04`).
3. Manfaat berupa *"menambah wawasan/pengetahuan"*, produk/software, atau syarat kelulusan (`CLB06-02`).
4. Variabel diambil dari item kuesioner, bukan diturunkan dari masalah (`CLB04-05`).
5. Tinjauan pustaka menyalin buku teks, tutorial alat, atau daftar paper tanpa sintesis *gap*.
6. Memasukkan *"analisis kebutuhan"* ke dalam `M05 Analisis Data`.
7. Mengarang sitasi atau membiarkan klaim evaluatif tanpa sitasi.
