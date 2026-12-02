from functools import partial
from pathlib import Path

import streamlit as st

import halaman
import tampilan as t
from sumber_data import muat_data

# halaman
ASET = Path(__file__).resolve().parent / "aset"
st.set_page_config(page_title="Dashboard Vistaland", page_icon=str(ASET / "ikon.png"), layout="wide")
t.pasang_css()
st.logo(str(ASET / "logo.png"), size="large", icon_image=str(ASET / "ikon.png"))

# data
try:
    data, info = muat_data()
except Exception as exc:
    st.error("Data tidak bisa dimuat. Kalau dijalankan di laptop, pastikan container "
             "vistaland_db berjalan (docker compose ps) dan VIEWER_PASSWORD di .env sudah "
             "diisi. Kalau memakai salinan, pastikan folder dashboard/data berisi file hasil "
             "python etl/export_snapshot.py.")
    st.exception(exc)
    st.stop()


# navigasi
def hal(fungsi, judul, ikon, url, default=False):
    return st.Page(partial(fungsi, data, info), title=judul, icon=ikon,
                   url_path=url, default=default)


nav = st.navigation({
    "Ikhtisar": [hal(halaman.ringkasan, "Ringkasan Eksekutif", ":material/dashboard:", "ringkasan", True)],
    "Analisis": [
        hal(halaman.penjualan, "Penjualan & Revenue", ":material/payments:", "penjualan"),
        hal(halaman.promo, "Validitas Promo", ":material/sell:", "promo"),
        hal(halaman.crowd, "Crowd & Operasional", ":material/groups:", "crowd"),
        hal(halaman.waktu_tunggu, "Waktu Tunggu Wahana", ":material/schedule:", "waktu-tunggu"),
    ],
    "Informasi": [hal(halaman.kamus, "Kamus KPI & Data", ":material/menu_book:", "kamus")],
})

nav.run()

# sidebar
with st.sidebar:
    st.divider()
    t.kartu_organisasi()
