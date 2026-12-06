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
    t.tr("Ikhtisar", "Overview"): [
        hal(halaman.ringkasan, t.tr("Ringkasan Eksekutif", "Executive Summary"),
            ":material/space_dashboard:", "ringkasan", True),
    ],
    t.tr("Analisis", "Analysis"): [
        hal(halaman.penjualan, t.tr("Penjualan & Pendapatan", "Sales & Revenue"),
            ":material/payments:", "penjualan"),
        hal(halaman.promo, t.tr("Validitas Promo", "Promo Validity"),
            ":material/sell:", "promo"),
        hal(halaman.crowd, t.tr("Kepadatan & Operasional", "Crowd & Operations"),
            ":material/groups:", "crowd"),
        hal(halaman.waktu_tunggu, t.tr("Waktu Tunggu Wahana", "Ride Wait Times"),
            ":material/schedule:", "waktu-tunggu"),
    ],
    t.tr("Lainnya", "Other"): [
        hal(halaman.kamus, t.tr("Bantuan", "Help"), ":material/help:", "bantuan"),
    ],
})

with st.sidebar:
    t.pemilih_bahasa()
    t.kartu_organisasi()

nav.run()
