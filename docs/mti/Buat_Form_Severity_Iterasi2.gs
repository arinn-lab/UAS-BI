const DASHBOARD = "https://vistaland-dwh.streamlit.app";
const TEMUAN = [
  ["Temuan 1", "Semua Card Statistik", "Ketika ukuran card statistik berubah, teks yang memiliki panjang tertentu justru keluar dari area card sehingga tampilan menjadi kurang rapi."],
  ["Temuan 2", "Ringkasan dashboard, penjualan pendapatan", "Border card sudah proporsional, tetapi isi teksnya tidak proporsional dan menyisakan gap yang lumayan banyak sehingga menimbulkan kesan tidak proporsional."],
  ["Temuan 3", "Informasi pada 4 card seperti total pendapatan, pendapatan per tamu, dll", "Menggunakan 2 bahasa untuk 1 card yang jadinya tidak efisien."],
  ["Temuan 4", "Sama seperti temuan 3", "Warna pada card terlalu bervariatif."],
  ["Temuan 5", "Pada card komposisi pendapatan", "Penyajian komposisi revenue yang berdasarkan teks."],
  ["Temuan 6", "Pada card yang memberikan informasi seperti di ringkasan yang gap-nya besar antar border dengan isinya", "Heading, sub heading lebih kecil dari isi teks informasi yang diberikan."],
  ["Temuan 7", "Pada card: Berapa booking promo yang valid, dan mana yang perlu ditinjau?", "Ada pengulangan informasi: 1.122 booking berpromo tidak sesuai aturan via teks dan juga bubble card."],
  ["Temuan 8", "Konsistensi bahasa pada heading tabel", "State - provinsi, channel - via, resort - tipe."]
];
const SKALA = [
  "0 = Bukan masalah",
  "1 = Kosmetik, hanya soal tampilan, diperbaiki kalau ada waktu",
  "2 = Minor, sedikit mengganggu",
  "3 = Mayor, cukup mengganggu dan penting diperbaiki",
  "4 = Katastrofik, membuat tugas tidak bisa diselesaikan"
];

function buatFormSeverityIterasi2() {
  const form = FormApp.create("Penilaian Tingkat Keparahan Temuan Dashboard Vistaland (Iterasi 2)");
  form.setDescription(
    "Terima kasih sudah mengisi evaluasi heuristik iterasi 2. Berikut seluruh temuan dari semua evaluator, ditulis sesuai jawaban asli evaluator. " +
    "Mohon beri tingkat keparahan untuk setiap temuan, termasuk temuan yang bukan dari Anda. " +
    "Kerjakan sendiri tanpa diskusi dengan evaluator lain. Waktunya sekitar 5 sampai 10 menit.\n\n" +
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

  const ss = SpreadsheetApp.create("Jawaban Penilaian Tingkat Keparahan Dashboard Vistaland (Iterasi 2)");
  form.setDestination(FormApp.DestinationType.SPREADSHEET, ss.getId());
  form.setConfirmationMessage("Terima kasih banyak, penilaian Anda sudah tersimpan.");

  Logger.log("Link untuk evaluator: " + form.getPublishedUrl());
  Logger.log("Link untuk mengedit form: " + form.getEditUrl());
  Logger.log("Spreadsheet jawaban: " + ss.getUrl());
}
