# Panduan Uji Vistaland DWH

Panduan ini berisi urutan uji yang dipakai untuk menghasilkan bukti di laporan. Semua perintah dijalankan di PowerShell dari folder proyek.

```powershell
cd C:\Users\USER\Downloads\vistaland-dwh
```

## 1. Menyalakan layanan

```powershell
docker compose up -d --build
docker compose ps
```

Hasil yang diharapkan: empat container berstatus `Up` dan `vistaland_db` berstatus `healthy`.

## 2. Menjalankan pipeline

Ambil password login Airflow, buka http://localhost:8081, login sebagai `admin`, lalu trigger DAG `vistaland_etl`.

```powershell
docker compose exec airflow cat /opt/airflow/simple_auth_manager_passwords.json.generated
```

Hasil yang diharapkan: semua task berwarna hijau, termasuk `ekspor_snapshot`.

## 3. Validasi hasil load

```powershell
docker exec vistaland_db psql -U vistaland -d vistaland_dwh -c "SELECT 'fact_booking' tabel, count(*) FROM dw.fact_booking UNION ALL SELECT 'fact_crowd_daily', count(*) FROM dw.fact_crowd_daily UNION ALL SELECT 'fact_wait_time', count(*) FROM dw.fact_wait_time UNION ALL SELECT 'dim_date', count(*) FROM dw.dim_date UNION ALL SELECT 'dim_park', count(*) FROM dw.dim_park UNION ALL SELECT 'dim_ride', count(*) FROM dw.dim_ride UNION ALL SELECT 'dim_customer', count(*) FROM dw.dim_customer UNION ALL SELECT 'dim_package', count(*) FROM dw.dim_package UNION ALL SELECT 'dim_channel_promo', count(*) FROM dw.dim_channel_promo UNION ALL SELECT 'dim_event', count(*) FROM dw.dim_event UNION ALL SELECT 'dim_day_condition', count(*) FROM dw.dim_day_condition UNION ALL SELECT 'dim_year', count(*) FROM dw.dim_year;"
docker exec vistaland_db psql -U vistaland -d vistaland_dwh -c "SELECT status, message FROM audit.etl_log WHERE step='validasi_source_mart' ORDER BY finished_at DESC LIMIT 1;"
docker exec vistaland_db psql -U vistaland -d vistaland_dwh -c "SELECT step, status, rows_in, rows_out, rows_rejected FROM audit.etl_log ORDER BY log_id DESC LIMIT 25;"
Get-Content sql\02_mart_dan_validasi.sql | docker exec -i vistaland_db psql -U vl_engineer -d vistaland_dwh
Get-Content dashboard\data\status.json
```

Hasil yang diharapkan:

- jumlah baris 5000, 2552, 174, 730, 4, 97, 80, 144, 12, 4, 9, 2
- validasi berstatus SUCCESS dengan revenue sumber dan mart sama-sama 21633888.40
- selisih per channel dan per taman semuanya 0
- `status.json` berisi jumlah baris 5000, 2552, 174

## 4. Notifikasi dan object storage

- Buka http://localhost:8025. Harus ada email "Ringkasan kualitas data harian".
- Buka http://localhost:9001, login dengan `MINIO_ROOT_USER` dan `MINIO_ROOT_PASSWORD`. Bucket `vistaland-raw` harus berisi arsip ketiga file sumber.

Email di Mailpit hilang kalau container dinyalakan ulang, jadi ambil screenshot lebih dulu.

## 5. Hak akses (RBAC)

```powershell
Get-Content sql\05_uji_rbac.sql | docker exec -i vistaland_db psql -U vl_viewer -d vistaland_dwh
Get-Content sql\05_uji_rbac.sql | docker exec -i vistaland_db psql -U vl_analyst -d vistaland_dwh
Get-Content sql\05_uji_rbac.sql | docker exec -i vistaland_db psql -U vl_engineer -d vistaland_dwh
```

Hasil yang diharapkan: viewer hanya bisa membaca mart, analyst ditolak di staging dan tidak bisa menulis, engineer bisa membaca semua schema dan menulis ke dw. Semua user ditolak saat membuat tabel di schema public.

## 6. Backup dan restore

```powershell
docker compose exec airflow python /opt/airflow/project/etl/backup.py backup
docker compose exec airflow python /opt/airflow/project/etl/backup.py restore
```

Hasil yang diharapkan: file `.dump.enc` muncul di `backups/` dan bucket `vistaland-backup`, restore berstatus SUCCESS, "target RTO 4 jam: TERPENUHI", dan jumlah baris serta revenue hasil restore "COCOK".

## 7. Performa query

```powershell
Get-Content sql\04_explain_analyze.sql | docker exec -i vistaland_db psql -U vistaland -d vistaland_dwh > docs\hasil_explain.txt
```

Bandingkan baris `Execution Time` pada bagian A (tanpa indeks) dan B (dengan indeks).

## 8. Uji kegagalan file sumber

Ubah `RETRY_DELAY_MINUTES=1` di `.env`, jalankan `docker compose up -d`, lalu sembunyikan satu file sumber.

```powershell
Rename-Item data\raw\ridestats.csv ridestats_hilang.csv
```

Trigger `vistaland_etl`. Hasil yang diharapkan: `extract_ridestats` dicoba empat kali lalu gagal, task setelahnya berstatus upstream_failed, email "Task gagal: extract_ridestats" masuk ke Mailpit, dan `logs\notifikasi_gagal.log` bertambah satu baris.

```powershell
Get-Content logs\notifikasi_gagal.log -Tail 2
Rename-Item data\raw\ridestats_hilang.csv ridestats.csv
```

## 9. Uji ambang kualitas 1%

```powershell
docker compose exec airflow python /opt/airflow/project/etl/uji_ambang.py buat
```

Trigger `vistaland_etl`. Hasil yang diharapkan: `transform_validasi` gagal tanpa retry dan email "DARURAT: ambang kualitas data terlampaui" (60 dari 5060 baris, 1,19%) masuk ke Mailpit.

```powershell
docker compose exec airflow python /opt/airflow/project/etl/uji_ambang.py pulihkan
```

Trigger `vistaland_etl` lagi sampai semua hijau, lalu ulangi langkah 3. Jumlah baris harus tetap 5000, 2552, 174. Setelah selesai, kembalikan `RETRY_DELAY_MINUTES=10` dan jalankan `docker compose up -d`.

## 10. Dashboard

```powershell
.\.venv-dashboard\Scripts\Activate.ps1
pip install -r dashboard\requirements.txt
streamlit run dashboard\app.py
```

Buka http://localhost:8501 dan coba keenam halaman, pemilih bahasa (ID/EN), serta filternya. Arsip versi evaluasi sebelumnya tersimpan di `dashboard_v2\app.py` (iterasi 2) dan `dashboard_v1\app.py` (iterasi 1). Versi online ada di https://vistaland-dwh.streamlit.app.

## 11. Evaluasi MTI

Alur evaluasi terdiri dari dua iterasi:

1. Dashboard versi 1 dinilai oleh evaluator Heuristic Evaluation (form dari `docs/mti/Buat_Form_HE.gs`) dan oleh responden SUS putaran 1 (form dari `docs/mti/Buat_Form_SUS.gs` dengan `VERSI = 1`).
2. Temuan dari kedua evaluasi dipakai untuk membuat dashboard versi 2.
3. Dashboard versi 2 dinilai lagi oleh evaluator HE yang sama dan responden SUS yang sama (putaran 2, `VERSI = 2`).
4. Karena aturan berhenti di laporan belum terpenuhi pada iterasi 2, dibuat versi 3 di folder `dashboard/` sebagai versi final, sedangkan versi 2 diarsipkan ke `dashboard_v2/`.

Cara membuat form: buka https://script.google.com, buat proyek baru, tempel isi file `.gs`, simpan, lalu jalankan fungsi `buatFormHE` atau `buatFormSUS`. Tautan form dan spreadsheet jawaban muncul di Log eksekusi. Skor SUS dihitung di `docs/mti/instrumen_MTI.xlsx`.

## Uji dashboard online dengan Neon

1. Jalankan `sql/06_salin_ke_neon.sh` sesuai README bagian Dashboard online. Hasil yang diharapkan: 5000 booking dan pendapatan 21633888.40.
2. Isi Secrets di Streamlit Cloud, lalu Reboot app.
3. Buka https://vistaland-dwh.streamlit.app, halaman Bantuan. Hasil yang diharapkan: sumber data tertulis "PostgreSQL cloud Neon (schema mart, akun vl_viewer)".
