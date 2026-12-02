const DASHBOARD = "https://vistaland-dwh.streamlit.app";
const TEMUAN = [
  ["Temuan 1", "Waktu Tunggu Wahana, diagram", "Kombinasi grafik batang warna-warni untuk kategori taman dan simbol wajik untuk waktu maksimum sempat menimbulkan kebingungan visual saat pertama kali dilihat, sehingga pengguna memerlukan waktu sejenak untuk memahami keterkaitan antara data rata-rata dan nilai maksimum."],
  ["Temuan 2", "Semua halaman yang menampilkan card statistik (grafik batang, tabel, dan sebagainya)", "Beberapa card statistik memiliki tampilan visual yang relatif serupa, padahal masing-masing card menyajikan informasi dengan tujuan yang berbeda. Hal ini berpotensi membuat pengguna kesulitan membedakan informasi yang disajikan oleh setiap card."],
  ["Temuan 3", "Filter tahun", "Navigasi filter tahun terlalu jauh dari dashboard, apalagi jika pengguna memakai monitor lebar, sehingga perlu menggeser kursor jauh hanya untuk meraih sidebar."],
  ["Temuan 4", "Heading teks", "Heading teks tidak ditulis dengan huruf kapital semua (capslock)."],
  ["Temuan 5", "Informasi card", "Tidak proporsional."],
  ["Temuan 6", "Penulisan sub informasi di card", "Tidak memakai huruf kapital di awal kalimat informasi yang ditampilkan."],
  ["Temuan 7", "Crowd & Operasional, grafik \"Vista Discovery paling padat hampir sepanjang periode\"", "Pewarnaan untuk crowd level."],
  ["Temuan 8", "Ringkasan Eksekutif, bagian Perlu ditindaklanjuti", "Teks \"perlu ditindaklanjuti\" (sebaiknya kapital semua) dan warna yang digunakan untuk card."],
  ["Temuan 9", "Validitas Promo, warna chart", "Warna merah di chart tidak sama dengan yang ada di card."],
  ["Temuan 10", "Penjualan & Revenue, chart", "Konsistensi pewarnaan ungu."]
];
const SKALA = [
  "0 = Bukan masalah usability",
  "1 = Kosmetik, diperbaiki kalau ada waktu",
  "2 = Minor, prioritas rendah",
  "3 = Mayor, penting diperbaiki",
  "4 = Katastrofik, wajib diperbaiki sebelum dipakai"
];

function buatFormSeverity() {
  const form = FormApp.create("Penilaian Tingkat Keparahan Temuan Dashboard Vistaland (Revisi)");
  form.setDescription(
    "Terima kasih sudah mengisi evaluasi heuristik sebelumnya. Berikut daftar seluruh temuan dari semua evaluator, ditulis sesuai jawaban asli evaluator. " +
    "Mohon beri tingkat keparahan untuk setiap temuan, termasuk temuan yang bukan dari Anda. " +
    "Kerjakan sendiri tanpa berdiskusi dengan evaluator lain. Waktu sekitar 5 sampai 10 menit.\n\n" +
    "Buka dashboard untuk melihat lokasi temuan: " + DASHBOARD + "\n\n" +
    "Skala menurut Nielsen (1994):\n" + SKALA.join("\n"));
  form.setProgressBar(true);
  form.setCollectEmail(false);

  // identitas
  form.addTextItem().setTitle("Kode evaluator (contoh E1)")
    .setHelpText("Pakai kode yang sama seperti pada evaluasi sebelumnya.").setRequired(true);

  // penilaian
  form.addPageBreakItem().setTitle("Penilaian temuan")
    .setHelpText("Untuk setiap temuan, lihat lokasinya di dashboard lalu pilih tingkat keparahannya.");
  TEMUAN.forEach(function (t) {
    form.addMultipleChoiceItem()
      .setTitle(t[0] + ". " + t[2])
      .setHelpText("Lokasi: " + t[1])
      .setChoiceValues(SKALA)
      .setRequired(true);
  });

  // catatan
  form.addParagraphTextItem().setTitle("Catatan (opsional)")
    .setHelpText("Misalnya alasan memberi nilai tertentu, atau temuan yang menurut Anda sama dengan temuan lain.");

  const ss = SpreadsheetApp.create("Jawaban Penilaian Tingkat Keparahan Dashboard Vistaland (Revisi)");
  form.setDestination(FormApp.DestinationType.SPREADSHEET, ss.getId());
  form.setConfirmationMessage("Terima kasih banyak, penilaian Anda sudah tersimpan.");

  Logger.log("Link untuk evaluator: " + form.getPublishedUrl());
  Logger.log("Link untuk mengedit form: " + form.getEditUrl());
  Logger.log("Spreadsheet jawaban: " + ss.getUrl());
}
