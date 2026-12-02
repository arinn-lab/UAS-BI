import shutil
import sys

import pandas as pd
from sqlalchemy import text

import config

CADANGAN = config.RAW_DIR / "_cadangan" / config.BOOKING_FILE.name
JUMLAH = 60


def buat():
    if CADANGAN.exists():
        print(f"Cadangan sudah ada ({CADANGAN}). Jalankan 'pulihkan' dulu.")
        return 1
    CADANGAN.parent.mkdir(exist_ok=True)
    shutil.copyfile(config.BOOKING_FILE, CADANGAN)

    df = pd.read_excel(config.BOOKING_FILE)
    rusak = df.head(JUMLAH).copy()
    rusak["BookingID"] = [f"TST{i:03d}" for i in range(1, JUMLAH + 1)]
    pdate = pd.to_datetime(rusak["PurchaseDate"])
    rusak["ArrivalDate"] = pdate - pd.to_timedelta(5, unit="D")
    pd.concat([df, rusak], ignore_index=True).to_excel(config.BOOKING_FILE, index=False)

    print(f"OK: {JUMLAH} baris rusak ditambahkan ke {config.BOOKING_FILE.name} "
          f"({JUMLAH}/{len(df) + JUMLAH} = {JUMLAH / (len(df) + JUMLAH):.2%}).")
    print("Sekarang trigger DAG vistaland_etl di Airflow.")
    return 0


def pulihkan():
    if CADANGAN.exists():
        shutil.copyfile(CADANGAN, config.BOOKING_FILE)
        CADANGAN.unlink()
        try:
            CADANGAN.parent.rmdir()
        except OSError:
            pass
        print("File booking asli dikembalikan.")
    else:
        print("Tidak ada cadangan; file booking dianggap sudah asli.")

    with config.get_engine().begin() as conn:
        n = conn.execute(text(
            "DELETE FROM stg.stg_booking WHERE \"BookingID\" LIKE 'TST%'")).rowcount
        conn.execute(text(
            "DELETE FROM stg.stg_rejected WHERE source_name = 'booking' "
            "AND record_key LIKE 'TST%'"))
    print(f"{n} baris uji dihapus dari stg.stg_booking.")
    print("Sekarang trigger DAG vistaland_etl lagi sampai semua hijau.")
    return 0


if __name__ == "__main__":
    perintah = sys.argv[1] if len(sys.argv) > 1 else ""
    if perintah == "buat":
        sys.exit(buat())
    if perintah == "pulihkan":
        sys.exit(pulihkan())
    print("Pakai: python etl/uji_ambang.py buat | pulihkan")
    sys.exit(1)
