/**
 * Template Google Apps Script — Pembuat Otomatis Google Form Kuesioner Skripsi
 * Cara pakai:
 * 1. Buka https://script.google.com -> New project.
 * 2. Ganti seluruh nilai placeholder {{...}} dari kontrak-riset.md & profil-mahasiswa.md.
 * 3. Save -> jalankan fungsi buatKuesionerSkripsi() -> buka Edit URL & Published URL di log.
 */

function buatKuesionerSkripsi() {
  var form = FormApp.create('{{FORM_TITLE}}');

  var deskripsiSurat = [
    'UNIVERSITAS BRAWIJAYA — FAKULTAS ILMU KOMPUTER — PROGRAM STUDI SISTEM INFORMASI',
    'Judul Penelitian: "{{JUDUL_SKRIPSI}}"',
    '({{SUB_KONTEKS_NON_TEKNIS}})',
    '',
    'Yth. {{SAPAAN_RESPONDEN}},',
    '{{PARAGRAF_PENGANTAR}}',
    '',
    'Panduan Ringkas Sistem (Opsional / Drive Link):',
    '{{LINK_BOOKLET_OPSIONAL}}',
    '',
    'A. Tujuan Penelitian',
    '1. {{TUJUAN_1}}',
    '2. {{TUJUAN_2}}',
    '',
    'Rujukan Standar Mutu (Opsional / Drive Link):',
    '{{LINK_STANDAR_OPSIONAL}}',
    '',
    'B. Manfaat Penelitian',
    '1. Bagi Peneliti: {{MANFAAT_PENELITI}}',
    '2. Bagi Mitra / Organisasi: {{MANFAAT_ORGANISASI_NON_TEKNIS}}',
    '',
    'D. Profil Peneliti',
    '• Nama: {{NAMA_PENELITI}}',
    '• NIM: {{NIM_PENELITI}}',
    '• Program Studi: {{PRODI}}',
    '• Fakultas / Universitas: Fakultas Ilmu Komputer, Universitas Brawijaya',
    '• Surel Akademik: {{EMAIL_PENELITI}}',
    '',
    'Partisipasi bersifat sukarela. Seluruh data dijaga kerahasiaannya dan hanya diolah sebagai data agregat untuk keperluan akademik.'
  ].join('\n');

  form.setDescription(deskripsiSurat);
  form.setCollectEmail(false);
  form.setConfirmationMessage('Terima kasih atas partisipasi dan penilaian objektif Bapak/Ibu.');

  // ================= BAGIAN 1: PROFIL RESPONDEN =================
  form.addSectionHeaderItem()
    .setTitle('C. Profil Responden')
    .setHelpText('Seluruh data dijaga kerahasiaannya dan dicatat tanpa nama pribadi.');

  form.addTextItem()
    .setTitle('1. Kode / Inisial Anonim Responden')
    .setHelpText('Contoh: R-01 (atau inisial singkat Anda).')
    .setRequired(true);

  form.addTextItem()
    .setTitle('2. Bidang Tugas / Peran Utama')
    .setRequired(true);

  form.addMultipleChoiceItem()
    .setTitle('3. Pengalaman Memakai Sistem Serupa / AI Generatif Sebelumnya')
    .setChoiceValues([
      'Belum pernah',
      'Jarang (kurang dari 1 kali per minggu)',
      'Cukup sering (1–3 kali per minggu)',
      'Rutin (lebih dari 3 kali per minggu)'
    ])
    .setRequired(true);

  // Variabel kontrol keterlibatan demo/uji coba (M04-02)
  form.addMultipleChoiceItem()
    .setTitle('4. Bentuk Keterlibatan dalam Sesi Demo / Uji Coba Sistem')
    .setHelpText('Pilih kondisi yang paling sesuai dengan keikutsertaan Bapak/Ibu pada sesi ini.')
    .setChoiceValues([
      'Mengikuti demo penuh dan mencoba langsung fitur sistem',
      'Mengikuti demo penuh namun hanya melihat tayangan/paparan',
      'Hanya mengikuti/melihat sebagian sesi demo (parsial)',
      'Belum pernah melihat demo secara langsung (hanya membaca panduan/penjelasan)'
    ])
    .setRequired(true);

  // ================= BAGIAN 2: INSTRUMEN PENILAIAN (TANPA KODE KONSTRUK) =================
  form.addPageBreakItem()
    .setTitle('Penilaian Penggunaan Sistem')
    .setHelpText('Skala 1 = Sangat Tidak Setuju, 2 = Tidak Setuju, 3 = Netral, 4 = Setuju, 5 = Sangat Setuju.');

  var butirPernyataan = [
    '{{BUTIR_01}}',
    '{{BUTIR_02}}',
    '{{BUTIR_03}}'
  ];

  for (var i = 0; i < butirPernyataan.length; i++) {
    form.addScaleItem()
      .setTitle((i + 1) + '. ' + butirPernyataan[i])
      .setBounds(1, 5)
      .setLabels('Sangat Tidak Setuju', 'Sangat Setuju')
      .setRequired(true);
  }

  // ================= BAGIAN 3: MASUKAN & KONTAK OPSIONAL =================
  form.addSectionHeaderItem()
    .setTitle('Masukan Tambahan (Opsional)');

  form.addParagraphTextItem()
    .setTitle('Kendala atau saran perbaikan yang paling dirasakan?')
    .setRequired(false);

  form.addTextItem()
    .setTitle('Alamat Email Responden (Opsional)')
    .setHelpText('Tidak wajib diisi.')
    .setRequired(false);

  Logger.log('Edit URL: ' + form.getEditUrl());
  Logger.log('Form URL: ' + form.getPublishedUrl());
}
