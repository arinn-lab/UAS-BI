const VERSI = 1;
const TUGAS = [["T1", "Di halaman Ringkasan Eksekutif, cari berapa Promo Validity Rate untuk seluruh periode dan berapa booking promo yang perlu ditinjau. Lalu buka halaman rinciannya dengan mengklik kartu KPI tersebut."], ["T2", "Buka halaman Penjualan & Revenue, lalu pilih tahun 2025. Sales channel mana yang menyumbang revenue terbesar, dan berapa persen dari total?"], ["T3", "Ubah 'Bandingkan menurut' menjadi Segmen tamu dan 'Ukuran' menjadi Rata-rata per booking. Segmen mana yang paling tinggi?"], ["T4", "Cari state asal tamu yang paling banyak memakai promo Florida Resident padahal bukan dari Florida, lalu unduh daftar booking yang perlu ditinjau."], ["T5", "Buka halaman Crowd & Operasional, lalu pilih tahun 2025. Taman mana yang paling padat, dan berapa selisih crowd saat hari hujan dibanding tidak hujan?"], ["T6", "Buka halaman Waktu Tunggu Wahana, pilih tahun 2026, dan matikan sakelar 'Ikutkan wahana arsip'. Wahana mana yang rata-rata tunggunya paling lama, dan berapa waktu tunggu maksimum tertinggi?"], ["T7", "Cari arti KPI Operating Minutes dan kapan data terakhir diperbarui."], ["T8", "Kembali ke Ringkasan Eksekutif. Pada tabel Ringkasan per taman, klik baris Vista Studios. Wahana apa di taman itu yang antreannya rata-rata paling lama?"]];
const SUS = ["1. Saya berpikir akan menggunakan dashboard ini lagi.", "2. Saya merasa dashboard ini rumit untuk digunakan.", "3. Saya merasa dashboard ini mudah digunakan.", "4. Saya membutuhkan bantuan dari orang lain atau teknisi dalam menggunakan dashboard ini.", "5. Saya merasa fitur-fitur dashboard ini berjalan dengan semestinya.", "6. Saya merasa ada banyak hal yang tidak konsisten (tidak serasi) pada dashboard ini.", "7. Saya merasa orang lain akan memahami cara menggunakan dashboard ini dengan cepat.", "8. Saya merasa dashboard ini membingungkan.", "9. Saya merasa tidak ada hambatan dalam menggunakan dashboard ini.", "10. Saya perlu membiasakan diri terlebih dahulu sebelum menggunakan dashboard ini."];

function buatFormSUS() {
  const form = FormApp.create("Uji Kemudahan Dashboard Vistaland (Putaran " + VERSI + ")");
  form.setDescription(
    "Terima kasih sudah bersedia membantu tugas UAS Kecerdasan Bisnis saya. Yang dinilai adalah dashboard-nya, bukan kemampuan Anda. " +
    "Tidak ada jawaban benar atau salah. Waktu sekitar 15 sampai 20 menit.\n\n" +
    "Dashboard: https://vistaland-dwh.streamlit.app (sebaiknya dibuka di laptop atau komputer).\n\n" +
    (VERSI === 1
      ? "Penelitian ini ada dua putaran. Sekitar 3 hari lagi Anda akan diminta mengisi form yang sama untuk dashboard versi perbaikan, dengan kode responden yang sama."
      : "Ini putaran kedua. Dashboard sudah diperbaiki dari putaran sebelumnya. Mohon isi dengan kode responden yang sama seperti putaran 1."));
  form.setProgressBar(true);
  form.setCollectEmail(false);

  // identitas
  form.addTextItem().setTitle("Kode responden (diberikan peneliti, contoh R01)")
    .setHelpText("Pakai kode yang sama di putaran 1 dan putaran 2.").setRequired(true);
  form.addCheckboxItem().setTitle("Persetujuan").setChoiceValues(["Saya berusia minimal 18 tahun dan bersedia mengisi form ini"]).setRequired(true);
  form.addMultipleChoiceItem().setTitle("Status Anda saat ini")
    .setChoiceValues(["Mahasiswa Teknologi Informasi atau Ilmu Komputer", "Mahasiswa jurusan lain", "Bekerja", "Lainnya"]).setRequired(true);
  form.addMultipleChoiceItem().setTitle("Seberapa sering Anda membaca grafik atau dashboard?")
    .setChoiceValues(["Hampir tidak pernah", "Kadang-kadang", "Sering"]).setRequired(true);

  // tugas
  for (let i = 0; i < TUGAS.length; i += 2) {
    form.addPageBreakItem().setTitle("Tugas " + (i + 1) + " dan " + (i + 2))
      .setHelpText("Kerjakan di dashboard, lalu tulis jawabannya di sini. Muat ulang halaman dashboard sebelum tiap tugas supaya filter kembali ke awal. " +
                   "Kalau tidak menemukan jawabannya, tulis \"tidak tahu\".");
    for (let j = i; j < Math.min(i + 2, TUGAS.length); j++) {
      form.addSectionHeaderItem().setTitle(TUGAS[j][0]).setHelpText(TUGAS[j][1]);
      form.addTextItem().setTitle("Jawaban " + TUGAS[j][0]).setRequired(true);
      form.addScaleItem().setTitle("Seberapa mudah " + TUGAS[j][0] + "?").setBounds(1, 5)
        .setLabels("Sangat sulit", "Sangat mudah").setRequired(true);
    }
  }

  // sus
  form.addPageBreakItem().setTitle("Kuesioner System Usability Scale (SUS)")
    .setHelpText("Berikan penilaian Anda terhadap dashboard secara keseluruhan. 1 = sangat tidak setuju, 5 = sangat setuju.");
  SUS.forEach(function (p) {
    form.addScaleItem().setTitle(p).setBounds(1, 5).setLabels("Sangat tidak setuju", "Sangat setuju").setRequired(true);
  });

  // saran
  form.addPageBreakItem().setTitle("Saran");
  form.addParagraphTextItem().setTitle("Bagian atau tugas mana yang paling membingungkan? Tuliskan halamannya bila ada.");
  form.addParagraphTextItem().setTitle("Bagian mana yang paling membantu?");
  form.addParagraphTextItem().setTitle("Saran perbaikan untuk dashboard ini");

  const ss = SpreadsheetApp.create("Jawaban Uji Kemudahan Dashboard Vistaland (Putaran " + VERSI + ")");
  form.setDestination(FormApp.DestinationType.SPREADSHEET, ss.getId());
  form.setConfirmationMessage("Terima kasih banyak, jawaban Anda sudah tersimpan.");

  Logger.log("Link untuk responden: " + form.getPublishedUrl());
  Logger.log("Link untuk mengedit form: " + form.getEditUrl());
  Logger.log("Spreadsheet jawaban: " + ss.getUrl());
}
