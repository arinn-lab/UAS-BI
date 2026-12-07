const VERSI = 2;
const TUGAS = [["T1", "Buka halaman Ringkasan Eksekutif (menu paling atas di kiri). Lihat kartu Tingkat promo valid. Berapa persen promo yang valid, dan berapa booking yang perlu ditinjau? Setelah itu, klik kartu tersebut untuk membuka halaman rinciannya."], ["T2", "Buka halaman Penjualan & Pendapatan. Di kanan atas, ubah pilihan tahun menjadi Tahun 2025. Lalu lihat bagian nomor 2 (Siapa penyumbang pendapatan terbesar?). Sales channel mana yang menyumbang pendapatan terbesar, dan berapa persen dari total?"], ["T3", "Masih di bagian nomor 2 halaman Penjualan & Pendapatan, klik tombol Segmen tamu (di baris Bandingkan menurut), lalu klik tombol Rata-rata per booking (di baris Ukuran). Segmen tamu mana yang rata-ratanya paling tinggi?"], ["T4", "Buka halaman Validitas Promo. Cari state asal tamu yang paling banyak memakai promo Florida Resident padahal bukan dari Florida. Setelah itu, unduh daftar booking yang perlu ditinjau dengan tombol Unduh CSV."], ["T5", "Buka halaman Kepadatan & Operasional. Di kanan atas, ubah pilihan tahun menjadi Tahun 2025. Taman mana yang paling padat, dan berapa selisih kepadatan saat hari hujan dibanding tidak hujan?"], ["T6", "Buka halaman Waktu Tunggu Wahana. Di kanan atas, ubah pilihan tahun menjadi Tahun 2026, lalu klik tombol Filter lain dan matikan sakelar Ikutkan wahana arsip. Wahana mana yang rata-rata waktu tunggunya paling lama, dan berapa menit waktu tunggu maksimum tertinggi?"], ["T7", "Buka halaman Bantuan (menu paling bawah di kiri). Cari arti KPI Lama taman buka (Operating Minutes). Lalu cari kapan data terakhir diperbarui."], ["T8", "Kembali ke halaman Ringkasan Eksekutif. Di bagian nomor 3 (Bagaimana kondisi tiap taman?), klik tab Tabel ringkasan, lalu klik baris Vista Studios. Di rincian taman yang muncul di bawahnya, wahana apa yang rata-rata antreannya paling lama?"]];
const SUS = ["1. Saya berpikir akan menggunakan dashboard ini lagi.", "2. Saya merasa dashboard ini rumit untuk digunakan.", "3. Saya merasa dashboard ini mudah digunakan.", "4. Saya membutuhkan bantuan dari orang lain atau teknisi dalam menggunakan dashboard ini.", "5. Saya merasa fitur-fitur dashboard ini berjalan dengan semestinya.", "6. Saya merasa ada banyak hal yang tidak konsisten (tidak serasi) pada dashboard ini.", "7. Saya merasa orang lain akan memahami cara menggunakan dashboard ini dengan cepat.", "8. Saya merasa dashboard ini membingungkan.", "9. Saya merasa tidak ada hambatan dalam menggunakan dashboard ini.", "10. Saya perlu membiasakan diri terlebih dahulu sebelum menggunakan dashboard ini."];

function buatFormSUS() {
  const form = FormApp.create("Uji Kemudahan Dashboard Vistaland (Putaran " + VERSI + ")");
  form.setDescription(
    "Terima kasih sudah membantu lagi. Ini putaran kedua. Dashboard sudah diperbaiki berdasarkan masukan dari putaran pertama. " +
    "Yang dinilai adalah dashboard-nya, bukan Anda. Tidak ada jawaban benar atau salah. Waktunya sekitar 15 sampai 20 menit.\n\n" +
    "Dashboard: https://vistaland-dwh.streamlit.app (sebaiknya dibuka di laptop atau komputer).\n\n" +
    "Mohon pakai kode responden yang sama seperti di putaran pertama.");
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

  // cara pakai
  form.addPageBreakItem().setTitle("Sebelum mulai")
    .setHelpText("Beberapa hal yang perlu diketahui:\n\n" +
      "1. Menu halaman ada di sebelah kiri.\n" +
      "2. Pilihan tahun dan tombol Filter lain ada di kanan atas setiap halaman.\n" +
      "3. Setiap halaman dibagi menjadi beberapa bagian bernomor (1, 2, 3). Tugas akan menyebut nomor bagiannya.\n" +
      "4. Arahkan kursor ke ikon i untuk melihat penjelasan singkat.");

  // tugas
  for (let i = 0; i < TUGAS.length; i += 2) {
    form.addPageBreakItem().setTitle("Tugas " + (i + 1) + " dan " + (i + 2))
      .setHelpText("Kerjakan tugas di dashboard, lalu tulis jawabannya di sini. Sebelum mulai tiap tugas, muat ulang halaman dashboard dengan menekan tombol F5 di keyboard (di Mac: Cmd + R) supaya semua pilihan kembali ke awal. " +
                   "Kalau jawabannya tidak ketemu, tulis \"tidak tahu\". Itu juga jawaban yang membantu.");
    for (let j = i; j < Math.min(i + 2, TUGAS.length); j++) {
      form.addSectionHeaderItem().setTitle(TUGAS[j][0]).setHelpText(TUGAS[j][1]);
      form.addTextItem().setTitle("Jawaban " + TUGAS[j][0]).setRequired(true);
      form.addScaleItem().setTitle("Seberapa mudah " + TUGAS[j][0] + "?").setBounds(1, 5)
        .setLabels("Sangat sulit", "Sangat mudah").setRequired(true);
    }
  }

  // sus
  form.addPageBreakItem().setTitle("Penilaian dashboard secara keseluruhan")
    .setHelpText("Pilih angka yang paling sesuai dengan pendapat Anda. 1 = sangat tidak setuju, 5 = sangat setuju. Tidak perlu dipikir terlalu lama.");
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
