const TUGAS = "1. Buka halaman Ringkasan Eksekutif. Lihat kartu Tingkat promo valid: berapa persen promo yang valid dan berapa booking yang perlu ditinjau? Lalu klik kartu itu untuk membuka halaman rinciannya.\n\n2. Buka halaman Penjualan & Pendapatan, lalu ubah pilihan tahun di kanan atas menjadi Tahun 2025. Di bagian nomor 2, sales channel mana yang menyumbang pendapatan terbesar, dan berapa persen dari total?\n\n3. Buka halaman Waktu Tunggu Wahana, ubah pilihan tahun menjadi Tahun 2026, lalu klik Filter lain dan matikan sakelar Ikutkan wahana arsip. Wahana mana yang rata-rata waktu tunggunya paling lama, dan berapa waktu tunggu maksimum tertinggi?\n\n4. Kembali ke Ringkasan Eksekutif. Di bagian nomor 3, klik tab Tabel ringkasan, lalu klik baris Vista Studios. Wahana apa di taman itu yang rata-rata antreannya paling lama?";
const HEUR = "H1 Visibilitas status sistem (Visibility of system status): Sistem selalu memberi tahu pengguna apa yang sedang terjadi, dengan umpan balik yang cepat.\nH2 Kesesuaian dengan dunia nyata (Match between system and the real world): Memakai bahasa, istilah, dan urutan yang akrab bagi pengguna, bukan istilah teknis sistem.\nH3 Kendali dan kebebasan pengguna (User control and freedom): Pengguna mudah membatalkan atau kembali kalau salah langkah, tanpa proses yang panjang.\nH4 Konsistensi dan standar (Consistency and standards): Istilah, warna, posisi, dan tindakan yang sama punya arti yang sama di semua halaman, dan mengikuti kebiasaan umum.\nH5 Pencegahan kesalahan (Error prevention): Desain mencegah kesalahan sejak awal, misalnya membatasi pilihan yang menghasilkan hasil kosong atau keliru.\nH6 Mengenali daripada mengingat (Recognition rather than recall): Informasi dan pilihan terlihat di layar, jadi pengguna tidak perlu mengingat sesuatu dari halaman lain.\nH7 Fleksibilitas dan efisiensi (Flexibility and efficiency of use): Ada jalan pintas untuk pengguna yang sudah terbiasa, tanpa membingungkan pengguna baru.\nH8 Desain estetis dan minimalis (Aesthetic and minimalist design): Hanya menampilkan informasi yang penting. Elemen tambahan bersaing dengan informasi utama dan membuatnya sulit terlihat.\nH9 Membantu mengenali dan memulihkan kesalahan (Help users recognize, diagnose, and recover from errors): Pesan kesalahan memakai bahasa biasa, menjelaskan masalahnya dengan tepat, dan memberi jalan keluar.\nH10 Bantuan dan dokumentasi (Help and documentation): Sebaiknya sistem bisa dipakai tanpa penjelasan. Kalau bantuan diperlukan, bantuan itu mudah ditemukan, singkat, dan sesuai tugas.";
const HEURISTIK = ["H1 Visibilitas status sistem (Visibility of system status)", "H2 Kesesuaian dengan dunia nyata (Match between system and the real world)", "H3 Kendali dan kebebasan pengguna (User control and freedom)", "H4 Konsistensi dan standar (Consistency and standards)", "H5 Pencegahan kesalahan (Error prevention)", "H6 Mengenali daripada mengingat (Recognition rather than recall)", "H7 Fleksibilitas dan efisiensi (Flexibility and efficiency of use)", "H8 Desain estetis dan minimalis (Aesthetic and minimalist design)", "H9 Membantu mengenali dan memulihkan kesalahan (Help users recognize, diagnose, and recover from errors)", "H10 Bantuan dan dokumentasi (Help and documentation)", "Tidak yakin (peneliti yang menentukan)"];
const MAKS_TEMUAN = 8;

function buatFormHEIterasi2() {
  const form = FormApp.create("Evaluasi Heuristik Dashboard Vistaland (Iterasi 2)");
  form.setDescription(
    "Terima kasih sudah membantu lagi. Ini iterasi kedua. Dashboard sudah diperbaiki berdasarkan temuan iterasi pertama. " +
    "Yang dinilai dashboard-nya, bukan Anda. Waktunya sekitar 15 sampai 20 menit.\n\n" +
    "Dashboard: https://vistaland-dwh.streamlit.app (lebih enak dibuka di laptop).\n\n" +
    "Caranya: coba 4 tugas singkat di bawah sambil melihat semua halaman. Lalu tulis masalah yang Anda temui, satu masalah per halaman form. " +
    "Masalah yang sama seperti iterasi pertama boleh ditulis lagi kalau menurut Anda belum beres. " +
    "Mohon kerjakan sendiri tanpa diskusi dengan evaluator lain.");
  form.setProgressBar(true);
  form.setCollectEmail(false);

  form.addTextItem().setTitle("Kode evaluator (diberikan peneliti, contoh E1)").setRequired(true);
  form.addSectionHeaderItem().setTitle("4 tugas singkat")
    .setHelpText("Menu halaman ada di kiri. Pilihan tahun dan tombol Filter lain ada di kanan atas setiap halaman. Jawaban tugas tidak perlu ditulis, cukup perhatikan bagian yang bikin ragu, salah klik, atau lama dicari.\n\n" + TUGAS);
  form.addSectionHeaderItem().setTitle("10 prinsip heuristik (untuk memilih jenis masalah)").setHelpText(HEUR);
  form.addSectionHeaderItem().setTitle("Tingkat keparahan")
    .setHelpText("0 = bukan masalah\n1 = kosmetik, hanya soal tampilan\n2 = minor, sedikit mengganggu\n3 = mayor, cukup mengganggu dan penting diperbaiki\n4 = katastrofik, membuat tugas tidak bisa diselesaikan");
  const adaTemuan = form.addMultipleChoiceItem().setTitle("Apakah Anda menemukan masalah?").setRequired(true);

  const halamanTemuan = [];
  const pertanyaanLagi = [];
  for (let i = 1; i <= MAKS_TEMUAN; i++) {
    halamanTemuan.push(form.addPageBreakItem().setTitle("Temuan " + i));
    form.addTextItem().setTitle("Di mana masalahnya? (nama halaman dan bagiannya, contoh: Penjualan & Pendapatan, bagian nomor 2)").setRequired(true);
    form.addParagraphTextItem().setTitle("Apa masalahnya?").setRequired(true);
    form.addListItem().setTitle("Prinsip heuristik yang paling cocok")
      .setHelpText("Penjelasan ada di halaman pertama. Kalau ragu, pilih Tidak yakin.")
      .setChoiceValues(HEURISTIK).setRequired(true);
    form.addScaleItem().setTitle("Tingkat keparahan").setBounds(0, 4)
      .setLabels("Bukan masalah", "Katastrofik").setRequired(true);
    form.addParagraphTextItem().setTitle("Saran perbaikan (opsional)");
    if (i < MAKS_TEMUAN) {
      pertanyaanLagi.push(form.addMultipleChoiceItem().setTitle("Ada temuan lain?").setRequired(true));
    }
  }
  const penutup = form.addPageBreakItem().setTitle("Selesai");
  form.addParagraphTextItem().setTitle("Komentar umum (opsional)");

  adaTemuan.setChoices([adaTemuan.createChoice("Ya", halamanTemuan[0]), adaTemuan.createChoice("Tidak", penutup)]);
  pertanyaanLagi.forEach(function (q, i) {
    q.setChoices([q.createChoice("Ya", halamanTemuan[i + 1]), q.createChoice("Tidak", penutup)]);
  });

  const ss = SpreadsheetApp.create("Jawaban Evaluasi Heuristik Dashboard Vistaland (Iterasi 2)");
  form.setDestination(FormApp.DestinationType.SPREADSHEET, ss.getId());
  form.setConfirmationMessage("Terima kasih, temuan Anda sudah tersimpan.");

  Logger.log("Link untuk evaluator: " + form.getPublishedUrl());
  Logger.log("Link untuk mengedit form: " + form.getEditUrl());
  Logger.log("Spreadsheet jawaban: " + ss.getUrl());
}
