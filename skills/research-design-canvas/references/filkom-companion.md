# Panduan Pelengkap FILKOM UB v3.0 (Komplementer RDMC)

Dokumen ini berisi aturan dan standar dari **Panduan Skripsi FILKOM UB (v3.0)** yang bersifat **melengkapi** *Research Design Model Canvas* (RDMC) pada area yang tidak diatur RDMC (sampling, prasyarat uji, indikator bidang, judul/abstrak, tata tulis, dan konversi bab hasil/penutup).

> **Aturan Prioritas Mutlak:** Dokumen ini **tidak pernah meng-override RDMC**. Seluruh aturan RDMC untuk **Bab 1–3** (`LB01`–`LB06`, `LR01`–`LR06`, `M01`–`M05`: `Rumusan Masalah`, `Alasan Masalah & Kalimat Jembatan`, `Urutan & Posisi`, `Kajian Penelitian Terdahulu`, `Komponen Wajib Metodologi`) berlaku mutlak, **Gaya Sitasi & Daftar Referensi** mengikuti **FILKOM Harvard-Anglia**, sedangkan **Bab 4–6** (`Hasil`, `Pembahasan`, `Penutup`) mengikuti **FILKOM UB v3.0** yang berakar pada pondasi Bab 1–3 RDMC.
> *(Catatan: Jadwal penelitian dan SOP administratif fakultas sengaja dikecualikan).*

---

## 1. Pelengkap Metodologi: Sampling, Validasi, & Prasyarat Uji (`M03`–`M05`)

Gunakan ketentuan berikut untuk memperdalam spesifikasi metodologi di `M03`–`M05` (Subbab `2.5` & `2.5.2.2`):

1. **Keunikan Penelitian (Bebas Perulangan Mutlak):**
   - Pastikan penelitian tidak melakukan perulangan mutlak (latar belakang, objek, metode, data, dan mekanisme pengujian sama persis dengan studi terdahulu). Minimal harus berbeda pada salah satu dari: **metode penelitian**, **data penelitian**, atau **mekanisme pengujian**.
2. **Argumentasi Sampling (`M04`):**
   - Jelaskan secara argumentatif **jenis sampel** (*probability* atau *non-probability sampling*), **ukuran sampel**, serta **validasi kecukupan data** terhadap populasi pada ruang lingkup `LB02`.
3. **Validasi Data Primer & Instrumen (`M03`–`M04`):**
   - Jika menggunakan data primer (survei/kuesioner/observasi/eksperimen), cantumkan minimal 1 teknik penggalian data, mekanisme **validasi keabsahan data primer**, serta **uji validitas dan reliabilitas** instrumen penelitian.
4. **Praproses & Uji Kenormalan Data (`M05`):**
   - Sebelum memaparkan uji hipotesis inferensial, cantumkan tahap **pengolahan data awal** (*data preprocessing/cleaning*) dan **uji kenormalan/asumsi data** (bila relevan untuk menentukan uji parametrik vs nonparametrik).

---

## 2. Indikator Kecukupan Bidang Skripsi (Jalur Nonimplementatif-Analitik)

RDMC Edisi Kuantitatif dipadankan dengan jalur **Nonimplementatif-Analitik** pada Panduan FILKOM UB. Pastikan topik memiliki dukungan minimal **1 mata kuliah pilihan yang relevan**, lalu cek ambang batas tambahan per bidang berikut:

### Program Studi Sistem Informasi
- **PSI (Pengembangan Sistem Informasi) — Analitik:**
  - Hipotesis terdefinisi di awal pada topik unik terkait fenomena data, antarmuka, proses bisnis, atau perangkat lunak SI.
  - Analisis melibatkan minimal **3 variabel/parameter**.
  - Pengumpulan data via wawancara/survei/kuesioner (instrumen tes/nontes) **wajib melalui uji validitas dan reliabilitas**.
  - Menerapkan metode kajian eksplanasi (evaluatif, deskriptif, asosiatif/korelatif, atau komparatif) dengan kerangka kerja/metode baku dan pendekatan statistik.
  - **Penyelarasan PLO Peningkatan Proses Bisnis (Nonimplementatif) dengan IPMA:** Jika mahasiswa menargetkan capaian pembelajaran proses bisnis/pengembangan berkelanjutan sistem informasi tanpa membangun aplikasi (*non-rancang bangun*), kombinasikan pengujian kausal/struktural (mis. **PLS-SEM**) dengan **IPMA (*Importance–Performance Map Analysis*)**. IPMA menjembatani hasil statistik (*total effect* = *importance* vs *rescaled latent variable scores* 0–100 = *performance*) menjadi **prioritas perbaikan proses bisnis dan sistem berbasis kuadran** tanpa menambah hipotesis baru di luar `M02`. *Syarat teknis wajib:* seluruh indikator berkode searah positif sebelum rescaling dan *outer weights* konstruk relevan bernilai positif (atau validasikan batasannya).
- **MDI (Manajemen Data dan Informasi) — Analitik:**
  - Hipotesis menguji dampak penerapan *data warehouse*, *business intelligence*, basis data terdistribusi, atau *data mining* terhadap tujuan bisnis organisasi.
  - Penentuan variabel bersumber dari studi pustaka topik sejenis dalam **5 tahun terakhir**.
  - Sumber data mencakup beragam tingkatan pengguna (tingkat eksekutif hingga operasional), disertai praproses, **uji kenormalan data**, dan analisis statistik (regresi, korelasi, variansi, multivariat, atau faktor).
- **GI (Geoinformatika) — Analitik:**
  - Hipotesis realistis dan diuji dengan statistik serta analisis spasial, mengaitkan variasi kondisi objek secara **spasial maupun temporal**.
  - Sampling mengacu pada kondisi keruangan objek, dan uji validitas mempertimbangkan logika ilmu *geoscience*.
- **TKMSI (Tata Kelola dan Manajemen SI):**
  - Pada panduan, jalur nonimplementatifnya berfokus pada evaluasi tata kelola/penerimaan TI (mis. COBIT 5, WebQual 4.0, UTAUT2). Jika memakai RDMC, **wajib diformulasikan sebagai analitik berhipotesis** yang menguji hubungan/pengaruh/perbandingan antarvariabel secara inferensial.

### Bidang Lain di FILKOM (Ringkas untuk Jalur Analitik Kuantitatif)
- **KC (Komputasi Cerdas):** Data lapangan valid atau data sekunder tepercaya (mis. UCI); kasus selaras RIP UB; membandingkan minimal **2 algoritme** pada seluruh parameter standar + kinerja komputasi (waktu eksekusi, kompleksitas, memori) dengan **> 2 metode evaluasi**.
- **RPL / MGM / ITI:** Gunakan kerangka kerja/metode baku (RPL/MGM/COBIT untuk ITI), sampel representatif, dan analisis statistik uji hipotesis (di MGM dapat berupa korelasi, sebab-akibat, eksperimental, atau *quasi-experimental*).
- **KBJ / RPC / RSK:** Untuk **RPC/RSK**, definisikan minimal **3 variabel** dan lakukan minimal **2 skenario** pengujian/simulasi; untuk **KBJ**, data berkaitan dengan aktivitas komunikasi pada *Internet layer* (pakai simulasi bila infrastruktur tidak tersedia) disertai validasi data.
- **IK (Ilmu Kependidikan):** Bisa noneksperimen kuantitatif atau eksperimen (*pre/true/factorial/quasi experimental*); wajib hipotesis hubungan/perbedaan/perbandingan, instrumen tervalidasi kualitatif/kuantitatif, serta statistik deskriptif & inferensial.

---

## 3. Standar Judul, Abstrak, & Kata Kunci

Gunakan aturan berikut saat merumuskan bagian depan naskah (Subbab `3.3.2` & `3.3.6`):

- **Judul Skripsi:**
  - Disarankan **10–15 kata** (gunakan subjudul jika konteks lokasi/studi kasus membuat judul terlalu panjang).
  - Mencerminkan tujuan, masalah, variabel, dan/atau metode/objek penelitian secara tepat dan ringkas.
  - **Hindari rumus matematika dan karakter/simbol** yang menyulitkan pengindeksan basis data.
- **Abstrak (Bahasa Indonesia & Bahasa Inggris):**
  - Panjang **200–300 kata**, mencakup 4 hal padat: (1) apa & mengapa penelitian dilakukan, (2) rancangan & metodologi, (3) hasil penting/temuan utama, dan (4) ringkasan pembahasan & kesimpulan terkait tujuan/pertanyaan penelitian.
  - **Dilarang memuat:** latar belakang terlalu panjang, kutipan/sitasi, kalimat tidak lengkap, singkatan/jargon membingungkan tanpa penjelasan, gambar/tabel, angka terlalu banyak, serta rumus/persamaan.
  - Akhiri dengan **5–7 kata kunci** yang diurutkan dari yang paling relevan dengan topik (utamakan istilah dari referensi rujukan).

---

## 4. Kaidah Bahasa Baku, Ilustrasi, Tata Letak, & Plagiarisme

Terapkan saat menyusun atau mengaudit naskah (`Subbab 3.6`, `3.7`, dan `7.1` poin 15):

### Kesalahan Umum yang Wajib Dihindari (`3.7`)
1. **Kata depan:** Pisahkan kata depan `di`, `ke`, dan `dari` dari kata yang mengikutinya (contoh benar: `di atas`, `ke dalam`; kecuali kata gabung baku seperti `kepada`, `daripada`).
2. **Istilah asing:** Cetak miring (*italic*) istilah asing atau ungkapan ilmiah yang belum diserap ke KBBI (contoh: *software engineering*), **kecuali nama produk/merek** yang tetap ditulis tegak dan kapital di awal (contoh: Android, Microsoft).
3. **Bahasa lisan & istilah tidak baku:** Gunakan kosakata baku KBBI (pakai **tampak**, bukan *nampak*; **algoritme**, bukan *algoritma*; **analisis**, bukan *analisa*; hindari istilah tidak baku seperti *rancang bangun*).
4. **Kapitalisasi:** Kapital di awal kalimat dan huruf pertama penyebutan `Gambar X.Y` atau `Tabel X.Y`.
5. **Acuan tabel/gambar:** **Jangan** merujuk dengan *"di atas"* atau *"di bawah"*; sebut langsung identitasnya (mis. `lihat Tabel 3.2`, `ditunjukkan pada Gambar 2.3`).

### Ilustrasi, Persamaan, Kode, Tata Letak, & Orisinalitas
- **Tabel (`3.6.3.2`):** Nomor dan judul di **atas** tabel, tebal (*bold*), tanpa titik di akhir (`Tabel 3.2 Judul tabel`), usahakan tidak terpotong halaman (jika terpaksa, ulangi *header* kolom dan beri label `(lanjutan)`), dan wajib dirujuk dari teks.
- **Gambar (`3.6.3.3`):** Nomor dan judul di **bawah** gambar, tebal (*bold*), tanpa titik di akhir (`Gambar 2.3 Judul gambar`), dan wajib dirujuk dari teks.
- **Persamaan (`3.6.3.1`):** Diberi nomor per bab di margin kanan dalam tanda kurung, mis. `(3.10)`, dan diacu dalam teks sebagai `Persamaan 3.10`.
- **Kode Sumber (`3.6.4`):** Utamakan *pseudocode* dibanding menempel *source code* panjang. Jika terpaksa menampilkan kode sumber, batasi hanya pada algoritme/metode utama dengan tabel 2 kolom (nomor baris + kode Courier New 9 pt, spasi 1).
- **Tata Letak (`3.6.1`):** Kertas A4 (HVS 70 mg), margin kiri **4 cm**, atas/kanan/bawah **3 cm**, font **Calibri** (Judul Bab 16 pt, Subbab level 2–3 14 pt, Subbab level 4 & badan teks 12 pt), spasi **1**, cegah *widow/orphan*, nomor halaman di tengah bawah (Romawi kecil untuk bagian awal mulai sampul dalam; angka Arab mulai Bab 1).
- **Orisinalitas (`3.6.5` & `7.1` poin 15):** Parafrase seluruh sumber dengan sitasi valid (Harvard-Anglia) dan jaga tingkat kemiripan plagiasi **< 25%** (rata-rata tiap bab tidak lebih dari 25%).

---

## 5. Konversi Pasca-RDMC ke Bab Skripsi (Tanpa Jadwal)

Setelah desain RDMC (`KLB`, `KLR`, `M01`–`M05`, `RF`) tuntas dan lulus seluruh *checklist*, petakan ke struktur naskah skripsi **Nonimplementatif-Analitik**:

1. **Bab 1 Pendahuluan (`Urutan & Posisi` mengikuti RDMC):**
   - Pecah `KLB` (`LB01`–`LB06`) secara terstruktur ke subbab `1.1 Latar Belakang` (`LB01` + `LB02` ruang lingkup/batasan objek-variabel-setting + `LB03`), `1.2 Rumusan Masalah` (`LB04`), `1.3 Tujuan` (`LB05`), `1.4 Manfaat` (`LB06`), dan **`1.5 Sistematika Pembahasan`**. *(Tidak memakai subbab terpisah `Batasan Masalah`; batasan teknis alat/lingkungan diletakkan di Bab 3).*
2. **Bab 2 Landasan Kepustakaan:**
   - Tuangkan `KLR` (`LR01`–`LR06`) sebagai tinjauan penelitian terdahulu yang tersintesis (membuktikan *gap* dan kontribusi) serta kerangka teori yang mendasari variabel dan hubungan antarvariabel (boleh memakai judul subbab tematik; tidak ada subbab yang hanya berisi satu kalimat/paragraf).
3. **Bab 3 Metodologi Penelitian:**
   - Tuangkan `M01`–`M05` (tipe penelitian, variabel & tipe skor, model & pernyataan hipotesis, instrumen + validasinya, strategi sampling & prosedur pengumpulan data, teknik praproses & uji statistika inferensial).
   - **Penting:** Bab 3 hanya menjelaskan *cara dan logika* meneliti (termasuk alasan pemilihan metode), **bukan** menuliskan hasil pengumpulan data atau hasil analisisnya.
4. **Bab 4 Hasil & Bab 5 Pembahasan (atau Bab 4 Hasil dan Pembahasan):**
   - Untuk penelitian kuantitatif, pisahkan secara tegas antara **Hasil** (sajian data terolah dalam teks, tabel, dan grafik—bukan data mentah) dan **Pembahasan** (interpretasi makna hasil, evaluasi kritis terhadap hipotesis/metode, serta pengaitan dengan teori dan penelitian terdahulu di Bab 2).
5. **Bab Penutup (`Kesimpulan` & `Saran` terpisah):**
   - **Kesimpulan:** Jawaban singkat, jelas, dan langsung atas setiap rumusan masalah/tujuan berdasarkan hasil pembahasan—**dilarang memuat informasi baru**.
   - **Saran:** Rekomendasi konkret pengembangan lanjutan (aspek metode, instrumen, atau populasi/sampel).

### Kriteria Kualitas Dokumen (Acuan Penilaian Pembimbing, Penguji, & Reviewer)
Pastikan naskah memenuhi skor tertinggi pada rubrik evaluasi dokumen (`SC2-10`, `SC2-11`, `SC2-21`):
1. Deskripsi masalah jelas, mengidentifikasi kesenjangan pengetahuan ilmiah, dengan hipotesis yang jelas terhadap masalah tersebut.
2. Referensi tepat dan terintegrasi menjadi argumen informasi (bukan sekadar ditempel).
3. Pemahaman teori kuat dan terhubung langsung menghasilkan hipotesis/permasalahan penelitian.
4. Metodologi jelas, tepat, dan mengidentifikasi kekuatan maupun keterbatasan/keakuratannya.
5. Pengolahan/analisis data terstruktur (tabel/grafik) dan menjawab permasalahan penelitian.
6. Penulisan jelas, logis, ringkas, dan memenuhi kaidah tata bahasa Indonesia baku.
