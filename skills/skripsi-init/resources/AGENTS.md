# Konteks & Aturan Skripsi (Auto-Loaded di Setiap Sesi Chat)

## 1. Ringkasan Profil Akademik *(Detail lengkap di `profil-mahasiswa.md` & `matakuliah.md`)*
- **Nama / NIM:** [Nama Mahasiswa] / [NIM]
- **Mode Riset:** Solo (Default) *(atau `Tim Multi-Peneliti` sesuai tabel di `profil-mahasiswa.md`)*
- **Program Studi & Bidang:** [Sistem Informasi] — [Bidang: MDI / PSI / GI / TKMSI] (**Nonimplementatif-Analitik / Kuantitatif**)
- **MK Pilihan Pendukung (`P`):** [Ringkasan MK pilihan relevan dari `matakuliah.md`]
- **Judul Aktif:** [Belum ditetapkan]
- **Pembimbing:** Pembimbing 1: [Nama] | Pembimbing 2: [Nama]

## 2. Aturan Penulisan Wajib
1. **Ikuti RDMC (Edisi Penelitian Kuantitatif) secara ketat** untuk `LB01`–`LB06`, `LR01`–`LR06`, dan `M01`–`M05` (lihat skill `research-design-canvas`).
   - Dilarang rumusan masalah *"Bagaimana..."* deskriptif/teknis, *"Apakah..."*, atau *"Seberapa efektif..."*.
   - Dilarang alasan *"belum diteliti"* sebagai dasar urgensi.
   - Dilarang manfaat sirkular (*"menambah pengetahuan/wawasan"*), produk/software, atau syarat kelulusan.
   - Variabel diturunkan dari masalah penelitian, bukan dari kuesioner/instrumen.
   - Dilarang memasukkan *analisis kebutuhan* ke dalam `M05`.
2. **Gaya Sitasi & Daftar Referensi (`RF`):** Wajib **adaptasi Harvard-Anglia** sesuai *Panduan Skripsi FILKOM UB v3.0*. Jangan pernah mengarang sitasi atau URL/DOI; tandai klaim tanpa sumber dengan `[CITATION NEEDED]`.
3. **Pelengkap FILKOM UB v3.0 (Non-Overriding, Tanpa Jadwal):** Terapkan sampling & uji normalitas, indikator kecukupan bidang, aturan judul (10–15 kata) & abstrak (200–300 kata), kaidah bahasa baku KBBI, format `Tabel X.Y`/`Gambar X.Y`, dan target plagiarisme `< 25%`.
4. **Lapisan *Q1-Rigor, S1-Feasible* (`q1-rigor-s1.md`, Non-Overriding):** Terapkan 4 pola *gap* di `LR05` (bukan di `LB03`), sintesis *concept-centric*, validasi modern **AVE/CR/HTMT/CMB**, pelaporan arah & ***effect size*** ($R^2, f^2, d, \eta^2, \beta$), *boundary conditions* & *threats to validity* di Bab 5, serta abstrak 5-pilar—tanpa beban skala S3 (*multi-study*, longitudinal, atau *grand theory*).

## 3. Peta Memori Proyek (Wajib Dibaca Sesuai Tugas)
- **`profil-mahasiswa.md`** — Biodata lengkap mahasiswa & pembimbing (dipakai untuk bagian awal & identitas).
- **`matakuliah.md`** — Daftar mata kuliah yang sudah ditempuh (dipakai oleh `/skripsi-topic` untuk kesesuaian MK pilihan/bidang).
- **`checklist-tahap.md`** — Posisi progres Tahap 1–10 & `Next Action` terbaru.
- **`saran-dosen.md`** — Masukan & keputusan pembimbing (jangan melanggar kesepakatan yang sudah disetujui dosen).
- **`kontrak-riset.md`** — *Single source of truth* RDMC (`KLB`, `KLR`, `M01`–`M05`, tabel pemetaan variabel–hipotesis–uji). Semua bab harus 100% konsisten dengan file ini.
- **`bank-referensi.md`** — Matriks sintesis literatur, status pakai (`DIGUNAKAN` / `TIDAK DIGUNAKAN`), status unduh (`SUDAH DIUNDUH` / `BELUM DIUNDUH`), dan master `Daftar Referensi`.
- **`log-data-hasil.md`** — Fakta angka nyata hasil Tahap 5 (validitas, reliabilitas, normalitas, deskriptif, uji hipotesis). Jangan mengarang angka di Bab 4–6 atau Abstrak.
- **`naskah/`** — Draf terpisah per bab (`bagian-awal.md`, `bab-01` s.d. `bab-06`).
- **`skripsi-latex/`** *(bila tersedia di workspace)* — Proyek LaTeX FILKOM UB (`skripsi-filkom.cls`, `template.tex`, `abstrak.tex`, `abstract.tex`, `prakata.tex`, `babs/1-pendahuluan.tex` s.d. `6-penutup.tex`, `babs/images/`, `referensi.bib`, `lampiran.tex`) yang dikendalikan penuh lewat skill `/skripsi-latex`.
- **`audit-tahap/`** — Laporan perbandingan per tahap vs RDMC (tabel `Kode RDMC | Baris Naskah | Kutipan Bukti | Status`) untuk setiap tahap yang selesai (`tahap-01-topik.md` s.d. `tahap-10-plagiasi-docx.md`).
- **`referensi/`** — Dipisah menjadi `referensi/digunakan/` (PDF yang aktif disitasi di naskah, `DIGUNAKAN`) dan `referensi/cadangan/` (PDF baru diunduh, unduhan manual paywall, atau referensi bekas pakai yang disimpan untuk jaga-jaga, `TIDAK DIGUNAKAN` — jangan pernah dihapus).
- **`instrumen/`** — Hasil `/skripsi-survey`: surat pengantar + kuesioner final, booklet demo, skrip Google Form (`.gs`), template pesan distribusi WA, dan kisi-kisi instrumen.
- **`data/`** — Dataset penelitian: `data/pra-riset/` (bukti awal `LB03` / mini pra-survei / log *baseline*), `data/mentah/` (data utama `M04` asli tak diubah, di-ignore Git demi privasi), & `data/terolah/` (data bersih siap uji).
- **`analisis/`** — Skrip/file eksekusi pengolahan data (Python/R/SPSS/JASP) & subfolder `analisis/gambar/` untuk grafik hasil (`Gambar 4.x`).
- **`output/`** — Hasil ekspor utama **terbaru** dengan nama file stabil dari `/skripsi-docx` maupun `/skripsi-survey` (mis. `Proposal_Skripsi.docx`, `Skripsi_Final.docx` — **jangan** diberi akhiran tanggal/versi di sini).
- **`versi/`** — Arsip snapshot bertanggal untuk tiap versi bab maupun dokumen milestone (`<Target>_v<X.Y>_<YYYY-MM-DD>.<ext>`, mis. `Proposal_v1.0_2027-01-15.docx`, `bab-01_v1.1_2026-12-28.md`), berdampingan dengan riwayat Git commit/tag.

## 4. Aturan Alur Bertahap & Gate Persetujuan Wajib (Non-Overriding)
Pengerjaan skripsi berjalan berurutan dari **Tahap 1 -> Tahap 2 -> ... -> Tahap 10** sesuai `checklist-tahap.md`. Setiap kali menyelesaikan **1 tahap**:
1. **Audit & Simpan Bukti Markdown:** Bandingkan hasil tahap tersebut item-per-item dengan aturan **RDMC** (plus pelengkap FILKOM pada Bab 4–6/Finalisasi) lalu simpan file perbandingan ke **`audit-tahap/tahap-XX-*.md`** berisi **nomor baris (`Lxx–Lyy`)** dan **kutipan bukti verbatim** dari naskah/file target.
2. **STOP di Gate Persetujuan User:** Tampilkan ringkasan hasil, temuan audit RDMC, dan lokasi file `audit-tahap/tahap-XX-*.md`. **DILARANG** melanjutkan atau menulis tahap berikutnya (`Tahap N+1`) sebelum user menyatakan **setuju / ACC** secara eksplisit.
3. **Sinkronisasi Akhir Tahap:** Setelah user menyetujui, tandai `[x] Disetujui User` pada `audit-tahap/tahap-XX-*.md`, perbarui header komentar versi (`versi`, `dibuat`, `diperbarui`, `status`) di bagian atas file `naskah/*.md` yang diubah, catat baris baru pada tabel **Riwayat Versi Naskah & Dokumen** di `checklist-tahap.md`, perbarui `kontrak-riset.md`, `saran-dosen.md` (jika ada), dan `bank-referensi.md`, lalu (bila diminta / saat milestone) salin snapshot bertanggal ke `versi/` dan buat Git commit/tag — **file utama di `output/` tetap memakai nama stabil terbaru**. Baru mulai Tahap berikutnya.

> **Mode Multi-Peneliti *(Aktif Hanya Jika > 1 Peneliti di `profil-mahasiswa.md`)*:** Mode **solo** tetap default. Jika tim terdiri dari 2–3+ peneliti dalam 1 naskah: (1) kunci `kontrak-riset.md` bersama pada Tahap 1 sebelum berpencar, (2) bagi kerja secara **Hybrid** (**1 orang = 1 RM + 1 peran pendukung CRediT**) pada branch Git terpisah dengan 1 *Gatekeeper* untuk file bersama (`checklist-tahap.md`, `kontrak-riset.md`, `bank-referensi.md`), (3) pakai **1 instrumen terpadu** (`instrumen/`) & **1 dataset bersih** (`data/terolah/`), dan (4) lakukan **1 *final voice pass*** (`/skripsi-polish` + `/skripsi-humanize`) agar seluruh naskah tetap satu suara.
