# Standar Kualitas Q1-Rigor, S1-Feasible (Komplementer)

Dokumen ini merangkum pola kualitas ilmiah dari analisis **70 artikel *top-cited* Scopus Q1 (2018–2026)** (*MISQ*, *ISR*, *JMIS*, *Information & Management*, *IJIM*, *IEEE TPAMI*, dan *IEEE TKDE*) yang telah disaring agar **realistis dan dapat diterapkan pada skripsi S1** dalam 1–2 semester.

> **Aturan Prioritas:** Panduan ini bersifat **pelengkap (non-overriding)**. Seluruh aturan inti RDMC Bab 1–3 (`LB01`–`LB06`, `LR01`–`LR06`, `M01`–`M05`) dan sitasi Harvard-Anglia tetap berlaku penuh. Jangan gunakan dokumen ini untuk menambah beban skala S2/S3 (lihat Bagian 7).

---

## 1. Latar Belakang & *Framing* Masalah (`LB01`–`LB04`)

1. **Pivot Kontras (*The Complication*):**
   - Buka dari fenomena nyata dan taruhan terukur di dalam `LB02` (bukan definisi kamus atau kalimat *"Di era digital saat ini..."*).
   - Gunakan kontras eksplisit (*"Namun..."*, *"Meskipun..."*, *"Di sisi lain..."*) untuk memunculkan ketegangan, paradoks, *trade-off*, atau kegagalan sistemik sebelum merumuskan pertanyaan penelitian.
   - **Batas Wajib RDMC (`CLB03-02`, `CLB03-04`, `CLB03-05`):** Bukti masalah dan alasan urgensi di `LB03` **wajib** berasal dari fenomena di dalam ruang lingkup `LB02`—**bukan** diambil dari *research gap* atau kontradiksi studi terdahulu (yang tempatnya berada di `LR05` Bab 2).
2. **Daftar Kontribusi Bernomor *(Opsional)*:**
   - Di akhir pengantar atau `1.1 Latar Belakang`, boleh merangkum 2–3 poin kontribusi utama `(1)... (2)... (3)...` agar penilai langsung melihat nilai tambah penelitian.
3. **Pola Judul Dua Bagian (`:`):**
   - Disarankan 10–15 kata (bebas rumus/simbol), dapat memakai pola **Konsep/Fenomena: Sudut Mekanisme atau Metode** (mis. *Kualitas Data dan Adopsi Dasbor Analitik: Pengaruhnya terhadap Kecepatan Keputusan Manajerial*).

---

## 2. Tinjauan Pustaka *Concept-Centric* & 4 Pola *Research Gap* (`LR01`–`LR06`)

1. **Sintesis Berbasis Sumbu Konsep (*Concept-Centric*):**
   - Kelompokkan literatur menurut **dimensi konsep, mekanisme, atau kontradiksi temuan** (banyak sitasi dalam satu paragraf sintesis), **bukan** daftar ringkasan *author-centric* (*"Menurut A (2019)... Menurut B (2020)..."*).
2. **4 Pola *Research Gap* Standar Q1 untuk `LR05` (`CLR05-01`, 0% *"belum diteliti"*):**
   - **Conflicting Evidence (Gap Kontradiksi):** Studi A menemukan efek positif, Studi B negatif/tidak signifikan -> menuntut pengujian konteks/moderator.
   - **Black-Box / Mechanism Gap (Gap Mekanisme):** Hubungan $X \to Y$ sudah diketahui, namun *melalui mekanisme apa* efek terjadi belum terjelaskan (mediasi).
   - **Boundary Condition Gap (Gap Kondisi Batas):** Model/metode terbukti di kondisi umum, namun belum teruji pada kondisi batas/karakteristik unit spesifik.
   - **Structural Limitation Gap (Gap Keterbatasan Struktural):** Metode/instrumen/desain studi sebelumnya memiliki bias pengukuran, keterbatasan asumsi, atau *bottleneck* kinerja yang terukur.
   - Kemudian ikat *gap* di `LR05` kembali ke rumusan masalah `LB04` pada `LR06` (`CLR06-01`).
3. **Jembatan Teori → Hipotesis Eksplisit:**
   - Setiap hipotesis harus diturunkan dari proposisi teori atau mekanisme literatur (bukan intuisi pribadi atau sekadar *"diduga berpengaruh"*).
4. **Opsi 1 Variabel Mediator atau Moderator *(Nilai Plus S1 — Bersyarat RDMC)*:**
   - Bila selaras dengan masalah di `LB03`, pertimbangkan menambahkan **1 variabel mediator atau moderator** (menjaga total **3–4 variabel** agar tetap realistis untuk S1) alih-alih hanya hubungan datar $X \to Y$.
   - **Syarat Wajib RDMC:** Variabel mediator/moderator tetap wajib diturunkan dari masalah (`CLB04-05`, **bukan** dari kuesioner), memiliki instrumen pengukuran (`CLB04-06`) dan tipe skor (`M01-03`), tergambar beserta garis hubungannya di model hipotesis `M02`, serta dipetakan ke hipotesis $H_0/H_a$ (`M02-03`) dan uji inferensial (`M05-01`).

---

## 3. Metodologi & Validasi Modern (`M03`–`M05`)

1. **Validasi Pengukuran Modern (`M03`, untuk instrumen multi-item / SEM / PLS-SEM):**
   - Jangan berhenti di *Cronbach's Alpha*. Laporkan:
     - **Validitas Konvergen:** *outer loading* dan **AVE** ($\ge 0,50$).
     - **Reliabilitas Konstruk:** *Cronbach's Alpha* dan **Composite Reliability (CR)** ($\ge 0,70$).
     - **Validitas Diskriminan:** **HTMT** ($< 0,85$ ketat atau $< 0,90$ longgar), bukan hanya *Fornell-Larcker*.
     - **Common Method Bias (CMB):** untuk data survei satu sumber (*self-report*), cek **full-collinearity VIF** ($\le 3,3$) atau *Harman's single-factor test* bila relevan.
2. **Pelaporan *Effect Size* & Signifikansi Praktis (`M05` & Bab 4):**
   - Nilai $p < 0,05$ saja **tidak cukup**. Setiap hasil uji hipotesis wajib melaporkan:
     - **Arah efek (*sign*)** — positif atau negatif sesuai/bertentangan dengan hipotesis.
     - **Besaran efek (*effect size*)** sesuai jenis uji: $R^2$ & $f^2$ (regresi/PLS-SEM), Cohen's $d$ / $r$ (uji beda), $\eta^2$ (ANOVA), serta koefisien $\beta$ terstandar / *confidence interval* (CI) bila tersedia.
     - **Makna praktis** terhadap masalah di `LB03`.
3. **Uji Sensitivitas / Subgrup & Reproduksibilitas *(Nilai Plus S1)*:**
   - Manfaatkan variabel kontrol/pengganggu (`M04-02`) untuk **uji sensitivitas/subgrup** sederhana (atau *ablation study* sederhana untuk jalur AI/analitik data).
   - Sertakan skrip analisis (R/Python) atau ringkasan prosedur reproduksi pada lampiran/repositori bila memungkinkan.
4. **Konsistensi & Determinisme Visualisasi (`ChartRenderer` / `render_chart.py`):**
   - Seluruh grafik statistik Bab 4 (`boxplot`, `correlation_heatmap`, `regression`, `bar`, `histogram`, `likert`) **wajib** memakai satu tema akademik tunggal berbasis `matplotlib` (**300 DPI**, palet warna *colorblind-safe* tetap, font `Calibri`/`DejaVu Sans`, PRNG `seed=42`, urutan kategori deterministik, dan metadata PNG bebas *timestamp*).
   - Dengan aturan ini, **data yang sama wajib selalu menghasilkan gambar yang identik secara visual maupun byte-per-byte** di setiap kali *generate* ulang (baik untuk `.docx` maupun `babs/images/` LaTeX).

---

## 4. Protokol Survei Anti-CMB & *Attention Check*

Saat menyusun instrumen kuesioner lapangan (`/skripsi-survey`):
- **Pemisahan blok IV dan DV** (tampilkan pada bagian/halaman berbeda dengan pengantar transisi netral) untuk menekan bias asosiasi semu.
- **Anonimitas & framing non-evaluatif** eksplisit (tegaskan tidak ada jawaban benar/salah dan identitas tidak dipublikasikan).
- **1–2 butir *attention check*** bernada netral (mis. *"Untuk memastikan pertanyaan terbaca dengan baik, silakan pilih angka 4 pada pernyataan ini"*) untuk mendeteksi *straight-lining* atau respon acak saat pembersihan data.
- Catat jumlah respon yang gugur beserta alasannya di `log-data-hasil.md`.

---

## 5. Pembahasan Bab 5 Standar Q1

Lengkapi penjelasan kausal non-sirkular di Bab 5 dengan 5 unsur:
1. **Ringkasan Temuan Termasuk Hasil Tak Terduga:** Bahas secara objektif baik hipotesis yang **didukung** maupun yang **tidak signifikan / berbalik arah**.
2. **Penjelasan Mekanisme *"Mengapa"*:** Gabungkan **fakta observasi lapangan/eksperimen** (`log-data-hasil.md`) dengan **konfrontasi literatur Bab 2** (mengapa sejalan atau bertentangan)—nol opini pribadi, nol penalaran sirkular.
3. **Pemisahan Tegas Implikasi Teoretis vs. Praktis/Manajerial:**
   - *Teoretis:* teori/model/konstruk apa yang diperkuat, diperluas, atau dikoreksi.
   - *Praktis:* keputusan konkret bagi praktisi/organisasi yang bertumpu pada besaran efek (*effect size*) temuan.
4. **Kondisi Batas (*Boundary Conditions*) & Ancaman Validitas (*Threats to Validity*):**
   - **Validitas Internal:** potensi *confounding variables* yang belum terkontrol penuh.
   - **Validitas Eksternal:** batas generalisasi sampel, periode, lokasi, atau versi sistem.
   - **Validitas Konstruk:** keterbatasan instrumen *self-report*, skala, atau proksi pengukuran.
5. **Keterbatasan → Saran 1-ke-1 (Bab 6):** Setiap saran penelitian lanjutan harus berpasangan langsung dengan keterbatasan konkret di atas (hindari saran klise seperti *"perbanyak jumlah responden"* tanpa alasan spesifik).

---

## 6. Abstrak 5-Pilar Q1

Untuk abstrak Bahasa Indonesia & Inggris (**200–300 kata**, tanpa sitasi, rumus, tabel, gambar, atau jargon tak terjelaskan), pastikan kelima pilar hadir berurutan:
1. **Konteks:** fenomena dan ruang lingkup masalah.
2. **Ketegangan / *Gap*:** apa yang gagal, bertentangan, atau belum terjawab secara mekanistis.
3. **Metode & Sampel:** desain penelitian, instrumen, jumlah sampel ($N$), dan teknik analisis.
4. **Temuan Utama + Besaran Efek:** arah, *p-value*/status hipotesis, dan *effect size* kunci (tanpa menumpuk terlalu banyak angka mentah).
5. **Implikasi:** kontribusi teoretis dan/atau dampak praktis utama.

---

## 7. Batas Realistis S1 (*Guardrails*)

Agar cakupan skripsi S1 tetap selesai tepat waktu, **JANGAN memaksa** mahasiswa S1 melakukan hal berikut:
- *Multi-study* terpisah (Study 1 + Study 2 + Study 3).
- Pengumpulan data panel longitudinal lintas tahun atau lintas ratusan organisasi.
- Pembangunan *grand theory* baru dari nol atau pembuktian teorema matematis/algoritma baru skala jurnal *tier-1* CS/AI.
