# Checklist Progres Skripsi (Tahap 1–10)

**Terakhir diperbarui:** [YYYY-MM-DD]
**Tahap aktif saat ini:** Tahap 1 — Penentuan Topik
**Next Action:** [Tuliskan langkah spesifik berikutnya di sini]

---

## Aturan Gate Antar-Tahap (Wajib)
Setiap tahap **wajib** ditutup dengan 2 gerbang berikut sebelum melanjutkan ke tahap berikutnya:
1. Simpan file perbandingan baris & bukti RDMC ke `audit-tahap/tahap-XX-*.md`.
2. **Dapatkan persetujuan (ACC) eksplisit dari user** sebelum memulai Tahap berikutnya.

## Progres 10 Tahap Kronologis

- [ ] **Tahap 1: Penentuan Topik** (`/skripsi-topic`)
  - [ ] Pilih bidang & MK pilihan pendukung (`P`)
  - [ ] Cek bebas perulangan mutlak & ambang batas bidang FILKOM
  - [ ] Kunci `LB02`–`LB04` awal (masalah, IV, DV, instrumen)
  - [ ] Simpan perbandingan RDMC ke `audit-tahap/tahap-01-topik.md` & **Gate ACC User**
- [ ] **Tahap 2: Menulis Bab 1 — Pendahuluan** (`/research-design-canvas`, `/skripsi-audit`, `/skripsi-export`)
  - [ ] `LB01` Pengantar (`CLB01-01`)
  - [ ] `LB02` Ruang Lingkup (`CLB02-01`, `CLB02-02`)
  - [ ] `LB03` Masalah Penelitian (`CLB03-01` s.d. `CLB03-05`)
  - [ ] `LB04` Rumusan Masalah (`CLB04-01` s.d. `CLB04-07`)
  - [ ] `LB05` Tujuan (`CLB05-01`)
  - [ ] `LB06` Manfaat (`CLB06-01`, `CLB06-02`)
  - [ ] `KLB` -> Ekspor ke `naskah/bab-01-pendahuluan.md` + `Sistematika Pembahasan`
  - [ ] Simpan perbandingan RDMC (baris & bukti) ke `audit-tahap/tahap-02-bab-01.md` & **Gate ACC User**
- [ ] **Tahap 3: Menulis Bab 2 — Landasan Kepustakaan** (`/research-design-canvas`, `/skripsi-cite`, `/skripsi-audit`, `/skripsi-export`)
  - [ ] Kumpulkan & unduh paper ke `referensi/` + isi `bank-referensi.md`
  - [ ] `LR01` Pengantar (`CLR01-01`)
  - [ ] `LR02` Sejarah & Sintesis (`CLR02-01`)
  - [ ] `LR03` Dasar Teori Variabel & Instrumen (`CLR03-01`, `CLR03-02`)
  - [ ] `LR04` Urgensi (`CLR04-01`, `CLR04-02`)
  - [ ] `LR05` Research Gap (`CLR05-01`)
  - [ ] `LR06` Kesimpulan Review (`CLR06-01`)
  - [ ] `KLR` -> Ekspor ke `naskah/bab-02-landasan-kepustakaan.md`
  - [ ] Simpan perbandingan RDMC (baris & bukti) ke `audit-tahap/tahap-03-bab-02.md` & **Gate ACC User**
- [ ] **Tahap 4: Menulis Bab 3 — Metodologi Penelitian** (`/research-design-canvas`, `/skripsi-audit`, `/skripsi-export`, `/skripsi-polish`)
  - [ ] `M01` Variabel & Tipe Skor (`M01-01` s.d. `M01-03`)
  - [ ] `M02` Model & Hipotesis $H_0$/$H_a$ (`M02-01` s.d. `M02-03`)
  - [ ] `M03` Instrumen + Rencana Validitas/Reliabilitas (`M03-01`)
  - [ ] `M04` Sampling, Skenario Pengumpulan Data & *Confounding Variables* (`M04-01`, `M04-02`)
  - [ ] `M05` Praproses, Uji Kenormalan, & Uji Inferensial (`M05-01`, `M05-02`)
  - [ ] **Gerbang Wajib:** Simpan `audit-tahap/tahap-04-bab-03.md` & **Gate ACC User** sebelum Tahap 5
- [ ] **Tahap 5: Pengumpulan & Pengolahan Data** *(Catat hasil valid di `log-data-hasil.md`)*
  - [ ] Uji validitas & reliabilitas instrumen (bila data primer)
  - [ ] Pengumpulan data selesai sesuai `M04`
  - [ ] Praproses, uji kenormalan, statistik deskriptif, & uji hipotesis inferensial selesai
  - [ ] Simpan perbandingan kesesuaian dengan `M03`–`M05` ke `audit-tahap/tahap-05-data-analisis.md` & **Gate ACC User**
- [ ] **Tahap 6: Menulis Bab 4 — Hasil** (`naskah/bab-04-hasil.md`) + simpan `audit-tahap/tahap-06-bab-04.md` & **Gate ACC User**
- [ ] **Tahap 7: Menulis Bab 5 — Pembahasan** (`naskah/bab-05-pembahasan.md`) + simpan `audit-tahap/tahap-07-bab-05.md` & **Gate ACC User**
- [ ] **Tahap 8: Menulis Bab 6 — Penutup** (`naskah/bab-06-penutup.md`) + simpan `audit-tahap/tahap-08-bab-06.md` & **Gate ACC User**
- [ ] **Tahap 9: Finalisasi** (`/skripsi-cite`, `/skripsi-polish`)
  - [ ] Finalisasi Judul (10–15 kata) & Abstrak ID/EN (200–300 kata + 5–7 kata kunci) di `naskah/bagian-awal.md`
  - [ ] Sinkronisasi 1-ke-1 sitasi & Daftar Referensi (`RF` Harvard-Anglia)
  - [ ] Audit bahasa KBBI, ilustrasi (`Tabel/Gambar X.Y`), & tata letak
  - [ ] Simpan `audit-tahap/tahap-09-finalisasi.md` & **Gate ACC User**
- [ ] **Tahap 10: Uji Plagiasi & Cetak `.docx` / Kompilasi LaTeX PDF** (`< 25%` rata-rata tiap bab, `SB2-08`, `/skripsi-docx` atau `/skripsi-latex`) + simpan `audit-tahap/tahap-10-plagiasi-docx.md` & **Gate ACC User**

---

## Riwayat Versi Naskah & Dokumen

> File utama di `output/` tetap memakai nama stabil terbaru (tidak diubah per versi). Simpan salinan bertanggal di `versi/` (`<Target>_v<X.Y>_<YYYY-MM-DD>.<ext>`). Konvensi versi: `v1.0` = draf ACC tahap, `v1.1` = revisi bimbingan; Git tag *milestone*: `v0.1-praproposal`, `v1.0-proposal`, `v2.0-skripsi`.

| Tanggal | Target / Bab | Versi | Ringkasan Perubahan | Tag Git / Arsip di `versi/` |
| :--- | :--- | :---: | :--- | :--- |
| `[YYYY-MM-DD]` | `bab-01` | `v1.0` | Draf awal Bab 1 + ACC Gate Tahap 2 | `bab01-v1.0` / `versi/bab-01_v1.0_[YYYY-MM-DD].md` |
