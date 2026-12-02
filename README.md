# Vistaland Data Warehouse dan Dashboard BI

Proyek UAS Kecerdasan Bisnis bidang Manajemen Teknologi Informasi (MTI), yang menjalankan rancangan UTS *Data Warehouse Vistaland Theme Park*.

- Nama: Arinda Dita Pratiwi
- NIM: 2410817120018
- Dashboard online: https://vistaland-dwh.streamlit.app
- Metode MTI: Nielsen Heuristic Evaluation dan System Usability Scale (SUS), dua iterasi

Vistaland adalah studi kasus fiktif. Data booking adalah data simulasi, sedangkan data crowd dan waktu tunggu adalah data nyata dari Queue-Times (lewat Kaggle).

```
Sumber (xlsx/csv) ─► Extract ─► stg ─► Transform dan validasi ─► dw (9 dimensi, 3 fakta)
      │                                                            │
      └─► object storage (arsip file sumber)                        ▼
                         mart (view) ─► Dashboard Streamlit di laptop (PostgreSQL, akun vl_viewer)
                              └─► dashboard/data (salinan) ─► Streamlit Community Cloud
Airflow: jadwal, retry, callback, email (Mailpit). Audit: etl_log, data_quality_log.
Backup 23:00: pg_dump terenkripsi ─► folder backups/ dan object storage (retensi 30 hari).
```

Langkah uji lengkap beserta daftar bukti ada di [PANDUAN_UJI.md](PANDUAN_UJI.md).

## Komponen

| Komponen | Versi | Fungsi | Alamat |
|---|---|---|---|
| PostgreSQL | 17 | schema `stg`, `dw`, `mart`, `audit` dan RBAC | `localhost:5433` |
| Apache Airflow | 3.3.0 (standalone) | orkestrasi ETL, backup, notifikasi | http://localhost:8081 |
| Object storage (`pgsty/silo`, kompatibel S3) | latest | arsip file sumber dan backup | http://localhost:9001 |
| Mailpit | latest | penampung email notifikasi | http://localhost:8025 |
| Streamlit | 1.50 ke atas | dashboard BI | http://localhost:8501 |
| Streamlit Community Cloud | | dashboard online dari salinan `dashboard/data` | https://vistaland-dwh.streamlit.app |

## Struktur folder

| Lokasi | Isi |
|---|---|
| `airflow/Dockerfile` | image Airflow dengan pg_dump 17 dan library ETL |
| `airflow/dags/vistaland_etl.py` | 8 DAG terjadwal dan 1 DAG manual |
| `etl/` | extract, transform, load, validasi, backup, retensi, notifikasi, ekspor salinan mart |
| `sql/01_schema.sql` | schema, 9 dimensi, 3 fakta, indeks, tabel audit |
| `sql/02_mart_dan_validasi.sql` | view data mart dan query validasi sumber ke mart |
| `sql/03_rbac.sh` | peran viewer, analyst, engineer, admin |
| `sql/04_explain_analyze.sql` | uji performa query |
| `sql/05_uji_rbac.sql` | uji hak akses per user |
| `dashboard/` | `app.py` (navigasi), `halaman.py` (isi halaman), `tampilan.py` (warna dan komponen), `sumber_data.py` (PostgreSQL atau salinan) |
| `dashboard/data/` | salinan data mart untuk dashboard online |
| `docs/kamus_data.md` | kamus data, definisi KPI, aturan kualitas data |
| `docs/hasil_explain.txt` | hasil EXPLAIN ANALYZE |
| `docs/mti/` | instrumen HE dan SUS, skrip Google Form |
| `data/raw/` | tiga file sumber |

## Menjalankan dari nol (Windows PowerShell)

Salin `.env.example` menjadi `.env`, lalu isi semua nilai `GANTI_...` dengan password yang berbeda untuk setiap peran. File `.env` tidak boleh di-push ke GitHub.

```powershell
cd C:\Users\USER\Downloads\vistaland-dwh
copy .env.example .env
notepad .env
```

Kunci enkripsi backup dibuat sekali dengan perintah berikut. Hasilnya ditempel ke `BACKUP_ENCRYPTION_KEY` di `.env`. Simpan kunci ini di tempat aman, karena tanpa kunci ini file backup tidak bisa dipulihkan.

```powershell
pip install cryptography
python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
```

Jalankan semua container, lalu ambil password login Airflow (user `admin`).

```powershell
docker compose up -d --build
docker compose ps
docker compose exec airflow cat /opt/airflow/simple_auth_manager_passwords.json.generated
```

Buka Airflow, pilih DAG `vistaland_etl`, lalu klik Trigger. DAG ini menjalankan seluruh pipeline sekali jalan. DAG lain berjalan sendiri sesuai jadwal.

### Dashboard di laptop

```powershell
python -m venv .venv-dashboard
.\.venv-dashboard\Scripts\Activate.ps1
pip install -r dashboard\requirements.txt
streamlit run dashboard\app.py
```

Kalau `Activate.ps1` diblokir, jalankan dulu `Set-ExecutionPolicy -Scope Process Bypass`.

### ETL tanpa Airflow (opsional)

```powershell
pip install -r requirements.txt
python etl\run_etl.py
```

## Dashboard

| Halaman | Isi |
|---|---|
| Ringkasan Eksekutif | Total Revenue, Revenue Mix, Promo Validity Rate, Average Crowd Level, Average Wait Time, tren revenue atau jumlah booking, crowd per taman, tiga hal yang perlu ditindaklanjuti, ringkasan per taman dengan rincian |
| Penjualan & Revenue | revenue per bulan atau kuartal per komponen, perbandingan menurut dimensi pilihan, Revenue Mix per kategori resort, revenue per state |
| Validitas Promo | Promo Validity Rate, validitas Florida Resident, daftar booking yang perlu ditinjau (bisa diunduh) |
| Crowd & Operasional | heatmap taman per bulan, Rainy-Day Crowd Difference, kondisi hari, hari dalam minggu, Operating Minutes |
| Waktu Tunggu Wahana | Average dan Max Wait Time, 10 wahana terlama, rata-rata per taman, tabel semua wahana |
| Kamus KPI & Data | definisi KPI, catatan data, status data |

Interaksi yang tersedia: filter per halaman di bilah filter atas, kartu KPI di Ringkasan yang bisa diklik untuk membuka halaman rincian, pilihan tampilan revenue atau jumlah booking pada grafik tren, baris tabel ringkasan per taman yang bisa dipilih untuk melihat rincian taman, tooltip di semua grafik, tabel yang bisa diurutkan, dan unduh CSV.

Acuan desain dashboard ada di laporan subbab 2.12. Komponen HTML (kepala halaman, kartu KPI, kartu tindak lanjut) memakai Tailwind CSS yang sudah dikompilasi ke `dashboard/static/tailwind.css`, jadi Node.js tidak diperlukan untuk menjalankan dashboard. Kalau kelas Tailwind di file `.py` diubah, kompilasi ulang dari folder proyek:

```powershell
npx tailwindcss@3 -c dashboard/tailwind/tailwind.config.js -i dashboard/tailwind/input.css -o dashboard/static/tailwind.css --minify
```

Huruf Plus Jakarta Sans berlisensi SIL Open Font License (file lisensi ada di `dashboard/static`). Foto latar halaman berasal dari Pexels (Pexels License) dan sudah dipotong, diburamkan, serta diberi warna: Ringkasan oleh talharesitoglu (ID 37008204), Penjualan oleh isaias-espinosa (ID 14264847), Validitas Promo oleh didsss (ID 37210741), Crowd dan Kamus oleh danacetojevic1 (ID 3888315), Waktu Tunggu oleh tony-rojas (ID 30109956). Sumber logo dicantumkan di laporan.

### Versi dashboard

Versi 1 (yang dinilai evaluator heuristik dan responden SUS putaran 1) disimpan di branch dan tag `v1-evaluasi`. Versi 2 adalah hasil perbaikan dan ada di branch `main`. Untuk menjalankan versi 1 di laptop tanpa mengganggu versi 2:

```bash
git worktree add ../vistaland-v1 v1-evaluasi
cd ../vistaland-v1
streamlit run dashboard/app.py --server.port 8502
```

### Dashboard online

Server Streamlit Community Cloud tidak bisa menjangkau PostgreSQL di laptop. Karena itu task `ekspor_snapshot` menyalin isi view mart ke `dashboard/data` memakai akun `vl_viewer` setelah validasi mart berhasil. Folder ini ikut di-push ke GitHub dan dibaca oleh dashboard online. Di laptop, dashboard tetap membaca PostgreSQL langsung. Mode bisa dipaksa dengan variabel `DASHBOARD_MODE=db` atau `DASHBOARD_MODE=snapshot`.

Deploy dilakukan di https://share.streamlit.io dengan memilih repository ini, branch `main`, dan file `dashboard/app.py`. Tidak perlu mengisi secrets. Perubahan kode cukup di-push ke GitHub, aplikasi online akan memperbarui dirinya sendiri.

## Jadwal (zona waktu America/New_York)

| DAG | Jadwal | Isi | Menunggu |
|---|---|---|---|
| `vistaland_extract_booking` | harian 02:00 | extract booking, full load pertama lalu incremental per BookingID | |
| `vistaland_extract_calendar` | harian 03:00 | extract calendar, upsert per park_id dan tanggal | |
| `vistaland_extract_ridestats` | tanggal 1 setiap bulan 04:00 | extract ridestats, upsert | |
| `vistaland_transform_validasi` | harian 04:30 | aturan kualitas, `stg_rejected`, ambang 1% | semua extract |
| `vistaland_load_dimensi` | harian 05:00 | 9 dimensi | transform |
| `vistaland_load_fakta` | harian 05:15 | 3 fakta | dimensi |
| `vistaland_refresh_mart` | harian 05:30 | view mart, validasi, cek siap sebelum 06:00, ringkasan Data Steward, salinan mart | fakta |
| `vistaland_backup` | harian 23:00 | backup terenkripsi dan retensi | |
| `vistaland_etl` | manual | seluruh pipeline berurutan | |

Urutan antartahap dijaga sensor yang membaca `audit.etl_log`. Kalau satu tahap gagal, tahap berikutnya tidak berjalan dan data lama di DWH tetap dipakai.

## Error handling, logging, notifikasi

| Kejadian | Penanganan | Email |
|---|---|---|
| File sumber tidak ada atau rusak | retry 3 kali dengan jeda 10 menit, tahap berikutnya tertahan | Data Engineer |
| Baris melanggar aturan | ditahan di `stg.stg_rejected`, baris valid tetap dimuat | ringkasan harian ke Data Steward |
| Baris ditolak lebih dari 1% | transform gagal tanpa retry, load fakta tidak berjalan | darurat ke Data Engineer dan Data Steward |
| Koneksi database putus | transaksi di-rollback, retry otomatis | DBA dan Data Engineer |
| Job dijalankan dua kali | load idempoten (upsert) | |
| Data mart belum siap pukul 06:00 | dicatat sebagai WARN | Data Engineer |

Log tersimpan di `logs/etl.log`, `logs/notifikasi_gagal.log`, tabel `audit.etl_log`, dan tabel `audit.data_quality_log`.

## Keamanan (RBAC)

| User | Peran | Hak akses |
|---|---|---|
| `vl_viewer` | viewer | baca `mart` (dipakai dashboard) |
| `vl_analyst` | analyst | baca `dw` dan `mart` |
| `vl_engineer` | engineer | tulis `stg`, `dw`, `audit`, membuat view `mart` (dipakai Airflow) |
| `vistaland` | admin (DBA) | superuser: backup, restore, kelola peran |

## Backup dan disaster recovery

- RPO 24 jam: `vistaland_backup` berjalan setiap pukul 23:00. Hasil `pg_dump` dienkripsi (Fernet), lalu disimpan di `backups/` dan bucket `vistaland-backup`. Backup yang lebih tua dari 30 hari dihapus otomatis.
- RTO 4 jam: uji restore dilakukan ke database terpisah dan waktunya diukur. Hasilnya tercatat di `audit.etl_log` dengan step `uji_restore`.
- Pemulihan sungguhan: restore ke database baru, arahkan `DB_NAME` ke database tersebut, lalu jalankan `vistaland_etl` untuk mengejar data terakhir. File sumber asli tersimpan permanen di bucket `vistaland-raw`.

```powershell
docker compose exec airflow python /opt/airflow/project/etl/backup.py backup
docker compose exec airflow python /opt/airflow/project/etl/backup.py restore
```

## Catatan

- `docker compose down` aman karena data tetap ada di volume. `docker compose down -v` menghapus semua data dan hanya dipakai kalau memang ingin membangun database dari nol.
- `sql/01_schema.sql` dan `sql/03_rbac.sh` hanya dijalankan saat volume database pertama kali dibuat. File `03_rbac.sh` harus berakhiran baris LF.
- Nama taman ditampilkan sebagai alias Vistaland (Vista Kingdom, Vista Discovery, Vista Studios, Vista Wildlands). Nama asli dari sumber tetap disimpan di `dim_park.source_park_name`.

## Sumber data

- Kramer, K. *Walt Disney World Mock Data* (judul halaman: *Theme Park Resort Ticket Sales Analytics Dataset*). Kaggle. https://www.kaggle.com/datasets/katykramer/walt-disney-world-mock-data. Data simulasi booking.
- Wambles, C. *Walt Disney World Wait Times and Crowd Calendar*. Kaggle. https://www.kaggle.com/datasets/chadwambles/walt-disney-world-wait-times. Data nyata crowd level dan waktu tunggu dari Queue-Times.
