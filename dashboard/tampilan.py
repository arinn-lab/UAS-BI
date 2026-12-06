from contextlib import contextmanager
from pathlib import Path

import pandas as pd
import streamlit as st

FOLDER = Path(__file__).resolve().parent

# warna
UTAMA = "#6B2FA0"
UTAMA_MUDA = "#B9A3CF"
KONTEKS = "#E3DCEB"
PINK = "#C2557A"
SOROT = "#A3264A"
SOROT_MUDA = "#E7B3C4"
LATAR = "#EEEDF1"
TEKS = "#1E1B26"
TEKS_LEMAH = "#433F50"
GARIS = "#E6E4EA"

WARNA_TAMAN = {
    "Vista Kingdom": UTAMA,
    "Vista Discovery": UTAMA_MUDA,
    "Vista Studios": PINK,
    "Vista Wildlands": KONTEKS,
}
WARNA_TIKET = "#7C3AED"
WARNA_HOTEL = "#06B6D4"
WARNA_ADDON = "#FF6B00"
WARNA_KOMPONEN = {"Tiket": WARNA_TIKET, "Ticket": WARNA_TIKET, "Hotel": WARNA_HOTEL, "Add-on": WARNA_ADDON}
TEKS_KOMPONEN = {"Tiket": "#FFFFFF", "Ticket": "#FFFFFF", "Hotel": TEKS, "Add-on": TEKS}
SKALA = [[0, "#FBF6F9"], [0.2, "#F3DCE6"], [0.4, "#E7B3C4"], [0.6, "#D17F9C"], [0.8, "#A3264A"],
         [1, "#6A1530"]]

# bahasa dan label kpi
NEGARA_BAGIAN = {
    "AL": "Alabama",
    "CA": "California",
    "FL": "Florida",
    "GA": "Georgia",
    "IL": "Illinois",
    "LA": "Louisiana",
    "NC": "North Carolina",
    "NY": "New York",
    "TN": "Tennessee",
    "TX": "Texas",
}

SEGMEN_ID = {
    "Couple": "Pasangan",
    "Solo": "Sendiri",
    "Group": "Rombongan",
    "Family": "Keluarga",
}

MUSIM_ID = {
    "Spring": "Musim semi",
    "Summer": "Musim panas",
    "Fall": "Musim gugur",
    "Winter": "Musim dingin",
}

STATUS_WAHANA_ID = {
    "Active": "Aktif",
    "Archived": "Arsip",
}

LABEL = {
    "Total Revenue": ("Total pendapatan", "Total Revenue"),
    "Revenue Mix (tiket)": ("Rasio pendapatan", "Revenue Ratio"),
    "Revenue Mix": ("Rasio pendapatan", "Revenue Ratio"),
    "Average Revenue per Booking": ("Pendapatan rata-rata per booking", "Average Revenue per Booking"),
    "Revenue per Tamu": ("Pendapatan per tamu", "Revenue per Guest"),
    "Promo Validity Rate": ("Tingkat promo valid", "Promo Validity Rate"),
    "Valid khusus Florida Resident": ("Promo Florida Resident yang valid", "Valid Florida Resident Promo"),
    "Booking perlu ditinjau": ("Booking perlu ditinjau", "Bookings to Review"),
    "Revenue booking perlu ditinjau": ("Pendapatan dari booking yang perlu ditinjau", "Revenue from Bookings to Review"),
    "Average Crowd Level": ("Rata-rata kepadatan", "Average Crowd Level"),
    "Rainy-Day Crowd Difference": ("Selisih kepadatan saat hujan", "Rainy-Day Crowd Difference"),
    "Operating Minutes": ("Lama taman buka", "Operating Minutes"),
    "Bulan terpadat": ("Bulan terpadat", "Busiest Month"),
    "Average Wait Time": ("Rata-rata waktu tunggu", "Average Wait Time"),
    "Max Wait Time": ("Waktu tunggu terlama", "Max Wait Time"),
    "Wahana rata-rata 60 menit atau lebih": ("Wahana rata-rata 60 menit atau lebih", "Rides Averaging 60+ Minutes"),
    "Taman dengan tunggu terlama": ("Taman dengan tunggu terlama", "Park with Longest Wait"),
    "Jumlah KPI": ("Jumlah KPI", "Total KPIs"),
}


def bahasa():
    return "en" if st.session_state.get("bahasa") == "en" else "id"


def tr(teks_id, teks_en):
    return teks_en if bahasa() == "en" else teks_id


def nama_state(kode):
    return NEGARA_BAGIAN.get(str(kode).strip().upper(), str(kode))


def nilai_kolom(kolom, nilai):
    s = str(nilai)
    if kolom == "customer_state":
        return nama_state(s)
    if bahasa() == "en":
        if kolom == "promotion" and s == "Tanpa Promo":
            return "No Promo"
        if kolom == "event_name" and s == "Tanpa Event":
            return "No Special Event"
        return s
    if kolom == "customer_segment":
        return SEGMEN_ID.get(s, s)
    if kolom == "arrival_season":
        return MUSIM_ID.get(s, s)
    if kolom == "ride_status":
        return STATUS_WAHANA_ID.get(s, s)
    if kolom == "event_name" and s == "Tanpa Event":
        return "Tanpa acara khusus"
    return s


def nama_kpi(label):
    pasangan = LABEL.get(label)
    if pasangan:
        return (pasangan[1] if bahasa() == "en" else pasangan[0]), pasangan[1]
    return label, label


# label waktu
BULAN = ["Jan", "Feb", "Mar", "Apr", "Mei", "Jun", "Jul", "Agu", "Sep", "Okt", "Nov", "Des"]
BULAN_EN = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
HARI = {"Monday": "Senin", "Tuesday": "Selasa", "Wednesday": "Rabu", "Thursday": "Kamis",
        "Friday": "Jumat", "Saturday": "Sabtu", "Sunday": "Minggu"}
HARI_EN = {"Monday": "Mon", "Tuesday": "Tue", "Wednesday": "Wed", "Thursday": "Thu",
           "Friday": "Fri", "Saturday": "Sat", "Sunday": "Sun"}
URUTAN_HARI = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"]
URUTAN_HARI_EN = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]


def bulan_list():
    return BULAN_EN if bahasa() == "en" else BULAN


def hari_map():
    return HARI_EN if bahasa() == "en" else HARI


def urutan_hari():
    return URUTAN_HARI_EN if bahasa() == "en" else URUTAN_HARI


# huruf
HURUF = "'Plus Jakarta Sans', 'Segoe UI', sans-serif"
IKON = "'Material Symbols Rounded'"

# css
CSS = f"""
/* huruf */
@font-face {{ font-family: 'Plus Jakarta Sans'; src: url('app/static/jakarta.woff2') format('woff2');
              font-weight: 200 800; font-display: swap; }}
html, body, .stApp, .stApp p, .stApp li, .stApp input, .stApp button, .stApp label {{ font-family: {HURUF}; }}
.stApp {{ color: {TEKS}; background: linear-gradient(135deg, #E9E1F7 0%, #F6E3EC 48%, #FAF3E6 100%) fixed; isolation: isolate; }}
.stApp::before {{ content: ""; position: fixed; inset: -20%; pointer-events: none; z-index: -1;
      background: radial-gradient(34rem 28rem at 22% 18%, rgba(196,170,240,.55), transparent 70%),
                  radial-gradient(30rem 26rem at 82% 30%, rgba(250,196,218,.50), transparent 70%),
                  radial-gradient(36rem 28rem at 55% 92%, rgba(255,232,200,.60), transparent 70%);
      animation: hanyut 28s ease-in-out infinite alternate; }}
@keyframes hanyut {{ from {{ transform: translate(-3%, -2%); }} to {{ transform: translate(4%, 3%); }} }}
@keyframes muncul {{ from {{ opacity: 0; transform: translateY(14px); }} to {{ opacity: 1; transform: none; }} }}
@keyframes masukTombol {{ from {{ opacity: 0; transform: scale(.88); }} to {{ opacity: 1; transform: none; }} }}
@keyframes buka {{ from {{ clip-path: inset(0 100% 0 0); }} to {{ clip-path: inset(0 0 0 0); }} }}
@keyframes denyut {{ 0%,100% {{ box-shadow: 0 0 0 0 rgba(107,47,160,0); }} 50% {{ box-shadow: 0 0 0 8px rgba(107,47,160,.12); }} }}
.muncul {{ animation: muncul .6s cubic-bezier(.2,.7,.2,1) both; }}
div[class*="st-key-bagian"], div[class*="st-key-atas"] {{ animation: muncul .6s cubic-bezier(.2,.7,.2,1) both; }}
div[class*="st-key-bagian"] div[data-testid="stPlotlyChart"] {{ animation: buka 1s cubic-bezier(.3,.7,.2,1) .25s both; }}
div[data-testid="stTabs"] [role="tabpanel"] {{ animation: muncul .45s ease both; }}
@media (prefers-reduced-motion: reduce) {{ *, .stApp::before {{ animation: none !important; transition: none !important; }} }}
header[data-testid="stHeader"] {{ background: transparent; pointer-events: none; z-index: 1000001 !important; }}
header[data-testid="stHeader"] button, header[data-testid="stHeader"] a, header[data-testid="stHeader"] [data-testid="stMainMenu"] {{ pointer-events: auto; }}
div[data-testid="stHeaderLogoContainer"] {{ display: none !important; }}
.block-container {{ padding-top: 2.2rem; padding-bottom: 4rem; max-width: 1240px; }}
div[data-testid="stMainBlockContainer"] > div > div[data-testid="stVerticalBlock"] {{ gap: 1.4rem; }}
.stApp a:hover {{ text-decoration: none; }}
*::-webkit-scrollbar {{ width: 8px; height: 8px; }}
*::-webkit-scrollbar-thumb {{ background: #D6D1DE; border-radius: 99px; }}

/* sidebar */
div:has(> div[data-testid="stSidebarResizeHandle"]) {{ display: none !important; }}
section[data-testid="stSidebar"] {{ background: transparent; border: none; transform: none !important;
      transition: width .34s cubic-bezier(.22,1,.36,1), min-width .34s cubic-bezier(.22,1,.36,1), max-width .34s cubic-bezier(.22,1,.36,1) !important;
      will-change: width, min-width, max-width; }}
section[data-testid="stSidebar"][data-collapsed="false"] {{ width: 318px !important; min-width: 318px !important; max-width: 318px !important; }}
section[data-testid="stSidebar"] > div:first-child {{ position: relative; margin: 16px !important; width: calc(100% - 32px) !important; height: calc(100% - 32px) !important;
      overflow-x: hidden !important; scrollbar-gutter: auto !important;
      border-radius: 26px; background: linear-gradient(170deg, rgba(237,228,250,.72) 0%, rgba(251,245,234,.62) 100%); backdrop-filter: blur(26px) saturate(150%);
      -webkit-backdrop-filter: blur(26px) saturate(150%); border: 1px solid rgba(107,47,160,.14);
      box-shadow: 0 1px 2px rgba(60,30,90,.06), 0 12px 32px -12px rgba(60,30,90,.22);
      transition: padding .34s cubic-bezier(.22,1,.36,1), border-radius .34s cubic-bezier(.22,1,.36,1), background .34s ease, border-color .3s ease, box-shadow .34s ease; }}
section[data-testid="stSidebar"] > div:first-child::after {{ content: ""; position: absolute;
      left: 14px; right: 14px; bottom: 68px; height: 1px; background: rgba(107,47,160,.18);
      opacity: 0; transition: opacity .24s ease; pointer-events: none; }}
section[data-testid="stSidebar"] div[data-testid="stSidebarHeader"] {{ border-bottom: 1px solid transparent;
      transition: padding .32s cubic-bezier(.22,1,.36,1), margin .32s cubic-bezier(.22,1,.36,1), border-color .25s ease; }}
section[data-testid="stSidebar"] img[data-testid="stSidebarLogo"] {{
      transition: width .3s cubic-bezier(.22,1,.36,1), height .3s cubic-bezier(.22,1,.36,1), padding .3s ease, background-color .25s ease, border-radius .3s ease, box-shadow .25s ease; }}
header[data-testid="stNavSectionHeader"], div[data-testid="stNavSectionHeader"] {{
      max-height: 26px; opacity: 1; overflow: hidden; white-space: nowrap;
      transition: max-height .3s cubic-bezier(.22,1,.36,1), opacity .18s ease, margin .3s cubic-bezier(.22,1,.36,1), padding .3s cubic-bezier(.22,1,.36,1); }}
div[data-testid="stSidebarNavSeparator"] {{ display: none !important; }}
div[data-testid="stSidebarUserContent"] {{ padding-top: 12px !important; max-height: 320px; opacity: 1; overflow: hidden;
      transition: opacity .18s ease, max-height .32s cubic-bezier(.22,1,.36,1), padding .32s cubic-bezier(.22,1,.36,1); }}
div[data-testid="stSidebarUserContent"] div[data-testid="stWidgetLabel"] {{ min-height: 0 !important; margin-bottom: 5px !important; padding: 0 !important; }}
div[data-testid="stSidebarUserContent"] div[data-testid="stWidgetLabel"] p {{ font-size: .875rem !important; font-weight: 500 !important; line-height: 1.5 !important; color: #433F50 !important; margin: 0 !important; }}
section[data-testid="stSidebar"] div[data-testid="stSidebarNavItems"] > * {{
      transition: margin .32s cubic-bezier(.22,1,.36,1), padding .32s cubic-bezier(.22,1,.36,1), gap .32s cubic-bezier(.22,1,.36,1); }}
a[data-testid="stSidebarNavLink"] {{ border-radius: 10px; margin: 1px 0; overflow: hidden; white-space: nowrap;
      transition: width .32s cubic-bezier(.22,1,.36,1), height .32s cubic-bezier(.22,1,.36,1), padding .32s cubic-bezier(.22,1,.36,1), margin .32s cubic-bezier(.22,1,.36,1), gap .28s cubic-bezier(.22,1,.36,1), border-radius .3s ease, background-color .22s ease, box-shadow .22s ease; }}
a[data-testid="stSidebarNavLink"] > span:first-child {{ flex-shrink: 0; transition: transform .28s cubic-bezier(.22,1,.36,1); }}
a[data-testid="stSidebarNavLink"] > span:nth-child(2) {{ max-width: 210px; opacity: 1; overflow: hidden; white-space: nowrap;
      transition: max-width .28s cubic-bezier(.22,1,.36,1), opacity .16s ease; }}
a[data-testid="stSidebarNavLink"] span {{ transition: color .22s ease, font-size .25s ease; }}
a[data-testid="stSidebarNavLink"][aria-current="page"] {{ background: #F2F1F5; box-shadow: inset 3px 0 0 {UTAMA}; }}
a[data-testid="stSidebarNavLink"][aria-current="page"] span {{ color: {TEKS}; font-weight: 700; }}

/* sidebar tertutup */
section[data-testid="stSidebar"][data-collapsed="true"] {{ width: 96px !important; min-width: 96px !important; max-width: 96px !important; }}
section[data-testid="stSidebar"][data-collapsed="true"] > div:first-child {{
      padding: 16px 11px 76px 11px !important; border-radius: 32px !important; overflow: hidden !important;
      background: linear-gradient(180deg, rgba(209,190,240,.88) 0%, rgba(228,214,247,.84) 65%, rgba(243,232,244,.82) 100%) !important;
      border: 1px solid rgba(107,47,160,.20) !important;
      box-shadow: 0 1px 2px rgba(60,30,90,.06), 0 12px 32px -12px rgba(60,30,90,.24) !important; }}
section[data-testid="stSidebar"][data-collapsed="true"] > div:first-child::after {{ opacity: 1; transition-delay: .12s; }}
section[data-testid="stSidebar"][data-collapsed="true"] div[data-testid="stSidebarHeader"],
section[data-testid="stSidebar"][data-collapsed="true"] div[data-testid="stSidebarHeader"] > * {{ padding-left: 0 !important; padding-right: 0 !important;
      padding-top: 0 !important; margin-left: 0 !important; margin-right: 0 !important; margin-top: 0 !important; width: 100% !important; }}
section[data-testid="stSidebar"][data-collapsed="true"] div[data-testid="stSidebarHeader"] {{ padding-bottom: 14px !important;
      margin-bottom: 14px !important; border-bottom-color: rgba(107,47,160,.18) !important; }}
section[data-testid="stSidebar"][data-collapsed="true"] img[data-testid="stSidebarLogo"] {{ width: 36px !important; min-width: 36px !important;
      height: 36px !important; max-height: 36px !important; margin: 0 3px !important; padding: 0 !important;
      border-radius: 0 !important; background: transparent !important; border: none !important;
      box-shadow: none !important; object-fit: contain !important; }}
section[data-testid="stSidebar"][data-collapsed="true"] header[data-testid="stNavSectionHeader"],
section[data-testid="stSidebar"][data-collapsed="true"] div[data-testid="stNavSectionHeader"] {{
      max-height: 0 !important; opacity: 0 !important; margin: 0 !important; padding: 0 !important; pointer-events: none !important; }}
section[data-testid="stSidebar"][data-collapsed="true"] div[data-testid="stSidebarUserContent"] {{
      max-height: 0 !important; opacity: 0 !important; padding-top: 0 !important; padding-bottom: 0 !important; pointer-events: none !important; }}
section[data-testid="stSidebar"][data-collapsed="true"] div[data-testid="stSidebarNav"],
section[data-testid="stSidebar"][data-collapsed="true"] div[data-testid="stSidebarNav"] ul,
section[data-testid="stSidebar"][data-collapsed="true"] div[data-testid="stSidebarNav"] li,
section[data-testid="stSidebar"][data-collapsed="true"] div[data-testid="stSidebarNavItems"] > * {{ padding: 0 !important; margin: 0 !important;
      display: flex !important; flex-direction: column !important; gap: 8px !important; width: 100% !important; }}
section[data-testid="stSidebar"][data-collapsed="true"] div[data-testid="stSidebarNavLinkContainer"] {{ width: 100% !important; margin: 0 !important; padding: 0 !important; }}
section[data-testid="stSidebar"][data-collapsed="true"] a[data-testid="stSidebarNavLink"] {{ width: 42px !important; height: 42px !important;
      padding: 0 13px !important; margin: 0 !important; gap: 0 !important; border-radius: 13px !important;
      background: transparent !important; box-shadow: none !important; }}
section[data-testid="stSidebar"][data-collapsed="true"] a[data-testid="stSidebarNavLink"] > span:nth-child(2) {{
      max-width: 0 !important; opacity: 0 !important; pointer-events: none !important; }}
section[data-testid="stSidebar"][data-collapsed="true"] a[data-testid="stSidebarNavLink"]:hover {{ background: rgba(107,47,160,.13) !important; }}
section[data-testid="stSidebar"][data-collapsed="true"] a[data-testid="stSidebarNavLink"][aria-current="page"] {{ background: {UTAMA} !important;
      box-shadow: 0 6px 14px -6px {UTAMA} !important; }}
section[data-testid="stSidebar"][data-collapsed="true"] a[data-testid="stSidebarNavLink"] span {{ color: #54337A !important;
      font-size: 21px !important; }}
section[data-testid="stSidebar"][data-collapsed="true"] a[data-testid="stSidebarNavLink"][aria-current="page"] span {{ color: #FFFFFF !important; }}
button[data-testid="stExpandSidebarButton"] {{ position: fixed !important; left: 27px !important; bottom: 26px !important;
      margin: 0 !important; padding: 0 !important;
      width: 42px !important; height: 42px !important; min-height: 42px !important; border-radius: 13px !important;
      display: flex !important; align-items: center !important; justify-content: center !important;
      background: transparent !important; z-index: 1000002 !important;
      animation: masukTombol .26s cubic-bezier(.22,1,.36,1) .12s both;
      transition: background-color .2s ease, transform .2s ease !important; }}
button[data-testid="stExpandSidebarButton"]:hover {{ background: rgba(107,47,160,.13) !important; }}
button[data-testid="stExpandSidebarButton"] span {{ color: #54337A !important; font-size: 21px !important; }}

/* komponen */
.rapi, .isi-tip, .stApp div[data-testid="stMarkdownContainer"] p {{ text-wrap: pretty; }}
.seimbang {{ text-wrap: balance; }}
div[data-testid="stMarkdownContainer"]:has(> .komponen) {{ margin-bottom: 0; }}
.ikon {{ font-family: {IKON}; font-weight: normal; font-style: normal; line-height: 1; letter-spacing: normal;
         text-transform: none; white-space: nowrap; direction: ltr; -webkit-font-feature-settings: 'liga';
         font-feature-settings: 'liga'; -webkit-font-smoothing: antialiased; }}
.kpi {{ transition: transform .15s ease, box-shadow .15s ease; min-width: 0; }}
.kpi:hover {{ transform: translateY(-3px); box-shadow: 0 2px 4px rgba(60,30,90,.08), 0 20px 40px -14px rgba(60,30,90,.32) !important; }}
.stApp a.kpi, .stApp a.kpi *, .stApp a.kpi:hover, .stApp a.kpi:hover * {{ text-decoration: none !important; }}
.kpi-grid {{ display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 1rem; align-items: stretch; }}
.kpi-grid.kpi-grid-5 {{ grid-template-columns: repeat(5, minmax(0, 1fr)); gap: .85rem; }}
.kpi-grid.kpi-grid-5 .kpi {{ padding: 1.1rem 1rem !important; }}
@media (max-width: 1350px) {{
  .kpi-grid.kpi-grid-5 {{ grid-template-columns: repeat(auto-fit, minmax(205px, 1fr)); gap: 1rem; }}
}}
@media (max-width: 1180px) {{
  .kpi-grid:not(.kpi-grid-5) {{ grid-template-columns: repeat(2, minmax(0, 1fr)); }}
}}
@media (max-width: 600px) {{
  .kpi-grid, .kpi-grid.kpi-grid-5 {{ grid-template-columns: 1fr; }}
}}
.kpi-judul {{ font-size: clamp(0.96rem, 1.05vw, 1.03rem); line-height: 1.3; }}
.kpi-angka {{ font-size: clamp(1.26rem, 1.65vw, 1.52rem); line-height: 1.15; overflow-wrap: break-word; }}
.kpi-ket {{ font-size: .82rem; line-height: 1.45; }}
.kartu-ringkasan {{ border-radius: 24px; padding: 20px 26px;
      background: linear-gradient(150deg, rgba(226,210,248,.85) 0%, rgba(244,226,240,.78) 60%, rgba(252,240,222,.82) 100%); }}
.judul-ringkasan {{ font-size: clamp(1.18rem, 1.45vw, 1.34rem); line-height: 1.32; }}
.judul-tabel {{ margin-top: .75rem; margin-bottom: .4rem; font-size: .86rem; }}
.titik-donut {{ width: 10px; height: 10px; border-radius: 3px; flex-shrink: 0; display: inline-block; transition: transform .16s ease; }}
.seg-donut {{ transition: stroke-width .18s ease, opacity .18s ease; cursor: pointer; }}
.seg-donut:hover {{ stroke-width: 6.5; }}
.baris-donut {{ position: relative; border-radius: 6px; padding: 1px 4px; margin: 0 -4px; transition: background-color .15s ease; }}
.baris-donut:hover {{ background: rgba(107,47,160,.09); }}
.baris-donut:hover .titik-donut {{ transform: scale(1.25); }}
.baris-donut .isi-tip {{ left: 0; right: auto; top: calc(100% + 4px); width: max-content; max-width: 13rem; padding: .4rem .65rem; font-size: .75rem; pointer-events: none; }}
.baris-donut:hover .isi-tip {{ visibility: visible; opacity: 1; }}
.kotak-rincian {{ border-radius: 16px; padding: 14px 16px; background: rgba(255,255,255,.78); border: 1px solid rgba(107,47,160,.18); }}
.lencana-filter {{ display: inline-flex; align-items: center; gap: .4rem; border-radius: 999px; padding: .25rem .75rem; font-size: .8rem; font-weight: 600; }}
section[data-testid="stSidebar"] div[data-testid="stSegmentedControl"] div {{ flex-wrap: nowrap !important; width: 100%; }}
section[data-testid="stSidebar"] div[data-testid="stSegmentedControl"] button {{ flex: 1; padding: 4px 10px !important; font-size: .8rem !important; font-weight: 700 !important; }}
.tip {{ position: relative; }}
.tip .isi-tip, .baris-donut .isi-tip {{ text-transform: none; visibility: hidden; opacity: 0; position: absolute; z-index: 30; right: 0; top: calc(100% + 6px);
      width: 15rem; padding: .65rem .8rem; border-radius: 12px; background: {TEKS}; color: #FFFFFF;
      font-size: .78rem; line-height: 1.45; font-weight: 500; transition: opacity .15s ease; }}
.tip:hover .isi-tip {{ visibility: visible; opacity: 1; }}
.stApp div[data-testid="stButtonGroup"] button {{ border-radius: 999px; background: #FFFFFF; border: 1px solid #CDBFDD !important; }}
.stApp div[data-testid="stButtonGroup"] button * {{ color: {TEKS}; }}
.stApp div[data-testid="stButtonGroup"] button:hover {{ border-color: {UTAMA} !important; }}
.stApp div[data-testid="stSelectbox"] > div > div,
.stApp div[data-testid="stMultiSelect"] > div > div {{ background: #FFFFFF !important; border-radius: 999px !important;
      border: 1px solid #CDBFDD !important; box-shadow: none !important; }}
.stApp div[data-testid="stTextInput"] div[data-baseweb="input"] {{ border-radius: 999px !important; background: #FFFFFF !important;
      border: 1px solid #CDBFDD !important; }}
.stApp div[data-testid="stTextInput"] input, .stApp div[data-testid="stTextInputRootElement"] {{ background: #FFFFFF !important; }}
.stApp span[data-tag] {{ background: #FFFFFF !important; border: 1px solid #CDBFDD; border-radius: 999px; }}
.stApp span[data-tag] * {{ color: {TEKS} !important; }}

/* bar atas */
div[class*="st-key-atas"] div[data-testid="stSelectbox"] {{ width: 100%; min-width: 176px; margin-left: auto; }}
div[class*="st-key-atas"] div[data-testid="stSelectbox"] > div > div {{ border-color: rgba(107,47,160,.35) !important; }}
div[class*="st-key-atas"] div[data-testid="stSelectbox"] > div > div::before {{ content: "calendar_month"; font-family: {IKON};
      font-size: 18px; line-height: 1; align-self: center; color: {UTAMA}; padding-left: .7rem; -webkit-font-feature-settings: 'liga'; font-feature-settings: 'liga'; }}
div[class*="st-key-atas"] div[data-testid="stSelectbox"] > div > div * {{ font-weight: 600; color: {UTAMA}; white-space: nowrap; }}
div[class*="st-key-atas"] div[data-testid="stPopover"] button {{ border-radius: 999px; background: #FFFFFF;
      border: 1px solid rgba(107,47,160,.35); justify-content: flex-start !important; padding-left: .85rem; white-space: nowrap; }}
div[class*="st-key-atas"] div[data-testid="stPopover"] button * {{ font-weight: 600; color: {UTAMA}; white-space: nowrap; }}
div[class*="st-key-atas"] div[data-testid="stPopover"] button > div {{ width: 100%; justify-content: flex-start !important; gap: .4rem; }}
div[class*="st-key-atas"] div[data-testid="stPopover"] button > div > div:first-child {{ flex: 1; justify-content: flex-start !important; }}

/* slider */
div[data-testid="stSliderTickBar"] {{ display: none; }}
div[data-testid="stSliderThumbValue"] {{ display: flex; justify-content: center; }}
div[data-testid="stSliderThumbValue"] * {{ white-space: nowrap !important; word-break: normal !important;
      overflow-wrap: normal !important; overflow: visible !important; }}
.stApp div[data-testid="stButtonGroup"] div {{ flex-wrap: wrap; gap: .45rem; }}
.stApp div[data-testid="stButtonGroup"] button[data-selected="true"] {{ background: {UTAMA} !important; border-color: {UTAMA} !important; }}
.stApp div[data-testid="stButtonGroup"] button[data-selected="true"] * {{ color: #FFFFFF !important; }}

/* tab */
.stApp div[data-testid="stTabs"] [role="tablist"] {{ gap: 2px; background: #E9E3F1; padding: 4px; border-radius: 999px;
      width: fit-content; border: none; }}
.stApp div[data-testid="stTabs"] [role="tab"] {{ border-radius: 999px; padding: 6px 16px; height: auto; margin: 0;
      background: transparent; border: none; }}
.stApp div[data-testid="stTabs"] [role="tab"][aria-selected="true"] {{ background: #FFFFFF; box-shadow: 0 1px 4px rgba(60,30,90,.2); }}
.stApp div[data-testid="stTabs"] [role="tab"] p {{ font-size: .86rem; font-weight: 600; color: #5C4D72; }}
.stApp div[data-testid="stTabs"] [role="tab"][aria-selected="true"] p {{ color: {TEKS}; }}
.stApp div[data-testid="stTabs"] .react-aria-SelectionIndicator,
.stApp div[data-testid="stTabs"] div[data-baseweb="tab-highlight"],
.stApp div[data-testid="stTabs"] div[data-baseweb="tab-border"] {{ display: none; }}

/* bagian */
div[class*="st-key-bagian"] {{ background: linear-gradient(160deg, rgba(255,255,255,.88) 55%, rgba(251,243,230,.85) 100%); backdrop-filter: blur(24px) saturate(140%);
      -webkit-backdrop-filter: blur(24px) saturate(140%); border: 1px solid rgba(107,47,160,.14);
      border-radius: 24px; padding: 22px 26px 16px 26px; gap: .8rem; box-shadow: 0 1px 2px rgba(60,30,90,.06), 0 12px 32px -12px rgba(60,30,90,.22); }}
div[class*="st-key-atas"] {{ background: linear-gradient(100deg, rgba(237,228,250,.7) 0%, rgba(251,245,234,.6) 100%); backdrop-filter: blur(26px) saturate(150%);
      -webkit-backdrop-filter: blur(26px) saturate(150%); border: 1px solid rgba(107,47,160,.14);
      border-radius: 999px; padding: 10px 14px 10px 22px; box-shadow: 0 1px 2px rgba(60,30,90,.06), 0 12px 32px -12px rgba(60,30,90,.22); }}
.kaca {{ background: linear-gradient(150deg, rgba(237,228,250,.78) 0%, rgba(251,245,234,.72) 100%); backdrop-filter: blur(26px) saturate(150%);
      -webkit-backdrop-filter: blur(26px) saturate(150%); border: 1px solid rgba(107,47,160,.14) !important;
      box-shadow: 0 1px 2px rgba(60,30,90,.06), 0 12px 32px -12px rgba(60,30,90,.22); }}
.sorot-denyut {{ animation: denyut 1.6s ease-in-out .8s 2; }}
div[class*="st-key-bagian"] div[data-testid="stVerticalBlockBorderWrapper"] {{ border: none; }}

/* tabel */
div[data-testid="stTable"] table {{ font-size: .88rem; background: #FFFFFF; }}
div[data-testid="stTable"] th, div[data-testid="stTable"] td {{ border: 1px solid {GARIS} !important;
      vertical-align: top; color: {TEKS}; }}
div[data-testid="stTable"] thead th {{ background: #F7F6F9; font-weight: 700; }}
div[data-testid="stExpander"] details {{ border: 1px solid #E0DAE8; border-radius: 16px; background: #FFFFFF; overflow: hidden; }}
div[data-testid="stExpander"] summary {{ border-radius: 0; }}
div[data-testid="stExpanderDetails"] p, div[data-testid="stExpanderDetails"] li {{ font-size: .88rem; line-height: 1.6; }}
div[data-testid="stExpanderDetails"] code {{ font-size: .8rem; }}
div[data-testid="stPopoverBody"] {{ border-radius: 14px; }}
"""


def pasang_css():
    tailwind = (FOLDER / "static" / "tailwind.css").read_text(encoding="utf-8")
    st.markdown(f"<style>{CSS}\n{tailwind}</style>", unsafe_allow_html=True)


def html(isi):
    st.markdown(f'<div class="komponen">{isi}</div>', unsafe_allow_html=True)


def ikon(nama, kelas=""):
    return f'<span class="ikon {kelas}" aria-hidden="true">{nama}</span>'


# format angka
def angka(x, des=0):
    if x is None or pd.isna(x):
        return "-"
    s = f"{x:,.{des}f}"
    if bahasa() == "en":
        return s
    return s.replace(",", "#").replace(".", ",").replace("#", ".")


def uang(x, des=0):
    return "-" if x is None or pd.isna(x) else f"${angka(x, des)}"


def uang_ringkas(x):
    if x is None or pd.isna(x):
        return "-"
    if abs(x) >= 1e6:
        return f"${angka(x / 1e6, 2)}M" if bahasa() == "en" else f"${angka(x / 1e6, 2)} jt"
    if abs(x) >= 1e4:
        return f"${angka(x / 1e3, 0)}K" if bahasa() == "en" else f"${angka(x / 1e3, 0)} rb"
    return uang(x)


def persen(x, des=1):
    return "-" if x is None or pd.isna(x) else f"{angka(x, des)}%"


def poin(x, des=1):
    if x is None or pd.isna(x):
        return "-"
    tanda = "+" if x > 0 else ""
    satuan = "pts" if bahasa() == "en" else "poin"
    return f"{tanda}{angka(x, des)} {satuan}"


def waktu_orlando(v):
    try:
        ts = pd.Timestamp(v)
    except (TypeError, ValueError):
        return "-"
    if pd.isna(ts):
        return "-"
    if ts.tzinfo is None:
        ts = ts.tz_localize("UTC")
    ts = ts.tz_convert("America/New_York")
    zona = "Orlando time" if bahasa() == "en" else "waktu Orlando"
    return f"{ts.day} {bulan_list()[ts.month - 1]} {ts.year}, {ts:%H:%M} {zona}"


def sumbu_bulan(daftar):
    bln = bulan_list()
    hasil, th_lalu = [], None
    for ts in daftar:
        ts = pd.Timestamp(ts)
        hasil.append(f"{bln[ts.month - 1]}<br><b>{ts.year}</b>" if ts.year != th_lalu else bln[ts.month - 1])
        th_lalu = ts.year
    return hasil


def label_bulan(ts):
    ts = pd.Timestamp(ts)
    return f"{bulan_list()[ts.month - 1]} {ts.year}"


_urut = {"bagian": 0}


def atur_aksen(halaman):
    _urut["bagian"] = 0
    st.markdown(f"<style>.stApp {{ background: linear-gradient(rgba(238,237,241,.35), rgba(238,237,241,.35)), "
                f"url('app/static/latar.jpg') center / cover fixed, {LATAR}; }}</style>",
                unsafe_allow_html=True)


def aksen_pink(*nomor):
    aturan = []
    for n in nomor:
        s = f'.stApp div.st-key-bagian_{n}'
        aturan.append(
            f'{s} div[data-testid="stTabs"] [role="tablist"] {{ background: #FBE3EB !important; }}'
            f'{s} div[data-testid="stTabs"] [role="tab"] p {{ color: #8A4560 !important; }}'
            f'{s} div[data-testid="stTabs"] [role="tab"][aria-selected="true"] p {{ color: {TEKS} !important; }}'
            f'{s} div[data-testid="stButtonGroup"] button {{ border-color: #E5BAC9 !important; }}'
            f'{s} div[data-testid="stButtonGroup"] button[data-selected="true"] {{ background: {SOROT} !important; border-color: {SOROT} !important; }}'
            f'{s} div[data-testid="stButtonGroup"] button:hover {{ border-color: {SOROT} !important; }}'
            f'{s} div[data-testid="stTextInput"] div[data-baseweb="input"] {{ border-color: #E5BAC9 !important; }}'
            f'{s} div[data-testid="stCheckbox"][data-selected="true"] label > div:not([data-testid]) {{ background: {SOROT} !important; }}'
            f'{s} .tw-text-ungu-700 {{ color: {SOROT} !important; }}'
            f'{s} .tw-bg-ungu-50 {{ background: #FBE3EB !important; }}'
            f'{s} div[data-testid="stSlider"] > div:not([data-testid="stWidgetLabel"]) {{ filter: hue-rotate(68deg) saturate(.9); }}')
    st.markdown(f"<style>{''.join(aturan)}</style>", unsafe_allow_html=True)


def _ganti_bahasa(key):
    pilih = st.session_state.get(key)
    if pilih in ("ID", "EN"):
        st.session_state["bahasa"] = pilih.lower()
    else:
        st.session_state["bhs_n"] = st.session_state.get("bhs_n", 0) + 1


def pemilih_bahasa():
    awal = "EN" if bahasa() == "en" else "ID"
    kunci = f"bhs_sidebar_{st.session_state.get('bhs_n', 0)}"
    st.sidebar.segmented_control(tr("Bahasa", "Language"), ["ID", "EN"], default=awal, key=kunci,
                                 on_change=_ganti_bahasa, args=(kunci,))


# bar atas
@contextmanager
def bar_atas(halaman, info, filter_lain=True):
    wadah = st.container(key="atas")
    if filter_lain:
        kiri, tengah, kanan = wadah.columns([2.5, 1.9, 1.55], vertical_alignment="center")
    else:
        kiri, tengah = wadah.columns([2.9, 1.9], vertical_alignment="center")
        kanan = None
    with kiri:
        diperbarui = tr("Data diperbarui", "Data updated")
        html(f'<div class="tw-text-[1.05rem] tw-font-bold tw-text-tinta">{halaman}</div>'
             f'<div class="tw-flex tw-items-center tw-gap-1 tw-text-[0.78rem] tw-text-tinta-lemah" style="margin-top:2px">'
             f'{ikon("history", "tw-text-[16px]")}{diperbarui} {waktu_orlando(info.get("mart_diperbarui"))}</div>')
    wadah_lain = kanan.popover(tr("Filter lain", "More filters"), icon=":material/tune:",
                               width="stretch") if filter_lain else None
    yield tengah, wadah_lain


# kartu ringkasan
def ringkasan_atas(judul, aksen, kalimat, chip=None, sorot=False, catatan=""):
    warna_aksen = "tw-text-rose-700" if sorot else "tw-text-ungu-700"
    daftar_chip = chip or []
    chip_html = "".join(
        f'<span class="tw-rounded-full tw-border tw-border-solid tw-px-3 tw-py-1 tw-text-[0.8rem] '
        f'{"tw-border-rose-200 tw-bg-rose-50 tw-text-rose-700" if c[1] else "tw-border-garis tw-bg-white tw-text-tinta"}">'
        f'{c[0]}</span>' for c in daftar_chip)
    blok_chip = f'<div class="tw-mt-3 tw-flex tw-flex-wrap tw-gap-2">{chip_html}</div>' if chip_html else ""
    blok_catatan = (f'<div class="rapi tw-mt-3 tw-rounded-xl tw-bg-white/60 tw-px-4 tw-py-3 tw-text-[0.8rem] '
                    f'tw-leading-relaxed tw-text-tinta-lemah"><span class="tw-font-bold tw-text-tinta">'
                    f'{tr("Catatan: ", "Note: ")}</span>{catatan}</div>' if catatan else "")
    html(
        f'<div class="muncul kaca kartu-ringkasan tw-flex tw-flex-col tw-justify-center tw-border tw-border-solid">'
        f'<div class="seimbang judul-ringkasan tw-font-bold tw-text-tinta">{judul} '
        f'<span class="{warna_aksen}">{aksen}</span></div>'
        f'<div class="rapi tw-mt-2 tw-text-[0.95rem] tw-leading-relaxed tw-text-tinta-lemah">{kalimat}</div>'
        f'{blok_chip}{blok_catatan}</div>')


_papan = {"aktif": False, "isi": []}
NADA_UNGU = ("rgba(232,220,250,.88)", "rgba(248,243,253,.82)", UTAMA)
NADA_MERAH = ("rgba(248,206,220,.90)", "rgba(253,238,243,.85)", SOROT)


@contextmanager
def papan():
    _papan["aktif"], _papan["isi"] = True, []
    try:
        yield
    finally:
        _papan["aktif"] = False
        if _papan["isi"]:
            kelas_lima = " kpi-grid-5" if len(_papan["isi"]) == 5 else ""
            html(f'<div class="muncul kpi-grid{kelas_lima}" style="animation-delay:.12s">{"".join(_papan["isi"])}</div>')


# kartu kpi
def tiket(label, nilai, konteks="", sorot=False, negatif=False, tautan=None, nama_tautan="", ikon_kpi="insights",
          definisi="", pesan_sorot=None):
    merah = sorot or negatif
    kelas_nilai = "tw-text-rose-700" if merah else "tw-text-tinta"
    awal, akhir, aksen = NADA_MERAH if merah else NADA_UNGU
    if sorot:
        pesan = pesan_sorot if pesan_sorot is not None else tr("Perlu perhatian.", "Needs attention.")
        konteks = (f'<span class="tw-font-bold tw-text-rose-700">'
                   f'<span class="ikon tw-text-[15px]" style="vertical-align:-2.5px;margin-right:3px" aria-hidden="true">warning</span>'
                   f'{pesan}</span> {konteks}')
    tip = (f'<span class="tip tw-flex tw-h-6 tw-w-6 tw-shrink-0 tw-cursor-help tw-items-center tw-justify-center '
           f'tw-rounded-full tw-text-tinta-lemah hover:tw-bg-white/70">{ikon("info", "tw-text-[17px]")}'
           f'<span class="isi-tip">{definisi}</span></span>') if definisi else ""
    tag, atribut, bawah = "div", "", ""
    if tautan:
        tag = "a"
        buka = tr("Buka", "Open")
        atribut = f' href="{tautan}" target="_self" title="{buka} {nama_tautan}"'
        bawah = (f'<div class="tw-mt-3 tw-text-[0.8rem] tw-font-bold group-hover:tw-underline" '
                 f'style="color:{aksen}">{buka} {nama_tautan}\u00a0'
                 f'<span class="ikon tw-text-[15px]" style="vertical-align:-2px" aria-hidden="true">arrow_outward</span></div>')
    kartu = (
        f'<{tag}{atribut} class="kpi tw-group tw-flex tw-h-full tw-flex-col tw-rounded-[16px] tw-border tw-border-solid '
        f'kaca {"sorot-denyut" if sorot else ""} tw-p-5 tw-no-underline" '
        f'style="background:linear-gradient(150deg,{awal} 0%,{akhir} 100%)">'
        f'<div class="tw-flex tw-items-start tw-justify-between tw-gap-2">'
        f'<span class="tw-flex tw-h-10 tw-w-10 tw-shrink-0 tw-items-center tw-justify-center tw-rounded-xl tw-text-white" '
        f'style="background:{aksen};box-shadow:0 6px 14px -6px {aksen}">{ikon(ikon_kpi, "tw-text-[21px]")}</span>{tip}</div>'
        f'<div class="seimbang kpi-judul tw-mt-3 tw-font-bold tw-text-tinta">{nama_kpi(label)[0]}</div>'
        f'<div class="kpi-angka tw-mt-2 tw-font-extrabold tw-tracking-tight '
        f'tw-tabular-nums {kelas_nilai}">{nilai}</div>'
        f'<div class="rapi kpi-ket tw-mt-2 tw-text-tinta-lemah">{konteks}</div>'
        f'<div class="tw-mt-auto">{bawah}</div></{tag}>')
    if _papan["aktif"]:
        _papan["isi"].append(kartu)
    else:
        html(kartu)


# kartu donut komposisi
def tiket_donut(label, pct_tiket, pct_hotel, pct_addon, tautan=None, nama_tautan="", definisi="",
                val_tiket=None, val_hotel=None, val_addon=None):
    awal, akhir, aksen = NADA_UNGU
    kel = 87.96
    celah = 1.2 if sum(x > 0.5 for x in (pct_tiket, pct_hotel, pct_addon)) > 1 else 0.0
    s1 = max(0.0, kel * pct_tiket / 100 - celah) if pct_tiket > 0 else 0.0
    s2 = max(0.0, kel * pct_hotel / 100 - celah) if pct_hotel > 0 else 0.0
    s3 = max(0.0, kel * pct_addon / 100 - celah) if pct_addon > 0 else 0.0
    o2 = kel * pct_tiket / 100
    o3 = kel * (pct_tiket + pct_hotel) / 100
    lbl_tiket = tr("Tiket", "Ticket")
    tip_t = f"{lbl_tiket}: {uang_ringkas(val_tiket)} ({persen(pct_tiket)})" if val_tiket is not None else f"{lbl_tiket}: {persen(pct_tiket)}"
    tip_h = f"Hotel: {uang_ringkas(val_hotel)} ({persen(pct_hotel)})" if val_hotel is not None else f"Hotel: {persen(pct_hotel)}"
    tip_a = f"Add-on: {uang_ringkas(val_addon)} ({persen(pct_addon)})" if val_addon is not None else f"Add-on: {persen(pct_addon)}"
    svg = (
        f'<svg width="56" height="56" viewBox="0 0 36 36" class="tw-shrink-0" style="overflow:visible">'
        f'<circle cx="18" cy="18" r="14" fill="none" stroke="rgba(255,255,255,.90)" stroke-width="5.3"></circle>'
        f'<circle class="seg-donut" cx="18" cy="18" r="14" fill="none" stroke="{WARNA_TIKET}" stroke-width="5" '
        f'stroke-dasharray="{s1:.2f} {kel:.2f}" transform="rotate(-90 18 18)"><title>{tip_t}</title></circle>'
        f'<circle class="seg-donut" cx="18" cy="18" r="14" fill="none" stroke="{WARNA_HOTEL}" stroke-width="5" '
        f'stroke-dasharray="{s2:.2f} {kel:.2f}" stroke-dashoffset="{-o2:.2f}" transform="rotate(-90 18 18)"><title>{tip_h}</title></circle>'
        f'<circle class="seg-donut" cx="18" cy="18" r="14" fill="none" stroke="{WARNA_ADDON}" stroke-width="5" '
        f'stroke-dasharray="{s3:.2f} {kel:.2f}" stroke-dashoffset="{-o3:.2f}" transform="rotate(-90 18 18)"><title>{tip_a}</title></circle>'
        f'<text x="18" y="20" text-anchor="middle" font-size="7.5" font-weight="800" fill="{TEKS}" style="pointer-events:none">{persen(pct_tiket, 0)}</text>'
        f'</svg>')
    leg = (
        f'<div class="tw-flex tw-flex-col tw-gap-1 tw-text-[0.78rem] tw-text-tinta-lemah" style="min-width:0;white-space:nowrap">'
        f'<div class="baris-donut tw-flex tw-items-center tw-gap-1.5"><span class="titik-donut" style="background:{WARNA_TIKET}"></span>'
        f'<span>{lbl_tiket} <b class="tw-text-tinta">{persen(pct_tiket, 0)}</b></span><span class="isi-tip">{tip_t}</span></div>'
        f'<div class="baris-donut tw-flex tw-items-center tw-gap-1.5"><span class="titik-donut" style="background:{WARNA_HOTEL}"></span>'
        f'<span>Hotel <b class="tw-text-tinta">{persen(pct_hotel, 0)}</b></span><span class="isi-tip">{tip_h}</span></div>'
        f'<div class="baris-donut tw-flex tw-items-center tw-gap-1.5"><span class="titik-donut" style="background:{WARNA_ADDON}"></span>'
        f'<span>Add-on <b class="tw-text-tinta">{persen(pct_addon, 0)}</b></span><span class="isi-tip">{tip_a}</span></div></div>')
    tip = (f'<span class="tip tw-flex tw-h-6 tw-w-6 tw-shrink-0 tw-cursor-help tw-items-center tw-justify-center '
           f'tw-rounded-full tw-text-tinta-lemah hover:tw-bg-white/70">{ikon("info", "tw-text-[17px]")}'
           f'<span class="isi-tip">{definisi}</span></span>') if definisi else ""
    tag, atribut, bawah = "div", "", ""
    if tautan:
        tag = "a"
        buka = tr("Buka", "Open")
        atribut = f' href="{tautan}" target="_self" title="{buka} {nama_tautan}"'
        bawah = (f'<div class="tw-mt-3 tw-text-[0.8rem] tw-font-bold group-hover:tw-underline" '
                 f'style="color:{aksen}">{buka} {nama_tautan}\u00a0'
                 f'<span class="ikon tw-text-[15px]" style="vertical-align:-2px" aria-hidden="true">arrow_outward</span></div>')
    kartu = (
        f'<{tag}{atribut} class="kpi tw-group tw-flex tw-h-full tw-flex-col tw-rounded-[16px] tw-border tw-border-solid '
        f'kaca tw-p-5 tw-no-underline" style="background:linear-gradient(150deg,{awal} 0%,{akhir} 100%)">'
        f'<div class="tw-flex tw-items-start tw-justify-between tw-gap-2">'
        f'<span class="tw-flex tw-h-10 tw-w-10 tw-shrink-0 tw-items-center tw-justify-center tw-rounded-xl tw-text-white" '
        f'style="background:{aksen};box-shadow:0 6px 14px -6px {aksen}">{ikon("donut_large", "tw-text-[21px]")}</span>{tip}</div>'
        f'<div class="seimbang kpi-judul tw-mt-3 tw-font-bold tw-text-tinta">{nama_kpi(label)[0]}</div>'
        f'<div class="tw-mt-2 tw-flex tw-items-center tw-gap-2.5">{svg}{leg}</div>'
        f'<div class="tw-mt-auto">{bawah}</div></{tag}>')
    if _papan["aktif"]:
        _papan["isi"].append(kartu)
    else:
        html(kartu)


# bagian bernomor
@contextmanager
def bagian(pertanyaan, keterangan=""):
    _urut["bagian"] += 1
    n = _urut["bagian"]
    with st.container(key=f"bagian_{n}"):
        ket = (f'<span class="tip tw-ml-auto tw-flex tw-h-7 tw-w-7 tw-shrink-0 tw-cursor-help tw-items-center '
               f'tw-justify-center tw-rounded-full tw-bg-white/70 tw-text-tinta-lemah">{ikon("info", "tw-text-[18px]")}'
               f'<span class="isi-tip">{keterangan}</span></span>' if keterangan else "")
        html(f'<div class="tw-flex tw-items-center tw-gap-3"><span class="tw-flex tw-h-7 tw-w-7 tw-shrink-0 '
             f'tw-items-center tw-justify-center tw-rounded-full tw-bg-ungu-50 tw-text-[0.85rem] tw-font-bold '
             f'tw-text-ungu-700">{n}</span><span class="tw-text-[1.15rem] tw-font-bold tw-leading-snug tw-text-tinta">'
             f'{pertanyaan}</span>{ket}</div>')
        yield


def isi_bagian(grafik_kiri=True, rasio=(2, 1)):
    teks = st.container()
    grafik = st.container()
    return (grafik, teks) if grafik_kiri else (teks, grafik)


def judul_grafik(judul):
    return None


def temuan(teks, negatif=False):
    warna = "tw-text-rose-700" if negatif else "tw-text-ungu-700"
    html(f'<div class="tw-text-[1.05rem] tw-font-bold tw-leading-snug {warna}">{teks}</div>')


def catatan(teks):
    html(f'<span class="tip tw-inline-flex tw-cursor-help tw-items-center tw-gap-1 tw-text-[0.8rem] tw-text-tinta-lemah">'
         f'{ikon("info", "tw-text-[16px]")}{tr("Keterangan", "Info")}<span class="isi-tip" style="left:0;right:auto">{teks}</span></span>')


def kartu_tindak(it):
    buka = tr("Buka", "Open")
    untuk = tr("Untuk", "For")
    merah = it.get("negatif", True)
    awal, akhir, aksen = NADA_MERAH if merah else NADA_UNGU
    warna_judul = "tw-text-rose-800" if merah else "tw-text-ungu-700"
    warna_garis = "#E7A9BE" if merah else "#D5C6E8"
    nama_ikon = "error" if merah else "event_note"
    link = ""
    if it.get("tautan"):
        link = (f'<a href="{it["tautan"]}" target="_self" class="tw-inline-flex tw-items-center tw-gap-1 '
                f'tw-text-[0.82rem] tw-font-bold tw-no-underline hover:tw-underline" style="color:{aksen}">'
                f'{buka} {it["nama_tautan"]}{ikon("arrow_outward", "tw-text-[16px]")}</a>')
    return (f'<div class="kpi kaca tw-flex tw-h-full tw-flex-col tw-rounded-[16px] tw-border tw-border-solid tw-p-5" '
            f'style="background:linear-gradient(150deg,{awal} 0%,{akhir} 100%)">'
            f'<div class="tw-flex tw-items-start tw-gap-2 tw-text-[0.98rem] tw-font-bold '
            f'tw-leading-snug {warna_judul}">{ikon(nama_ikon, "tw-mt-[1px] tw-text-[19px]")}<span>{it["judul"]}</span></div>'
            f'<div class="rapi tw-pb-4 tw-pt-2 tw-text-[0.88rem] tw-leading-relaxed tw-text-tinta">{it["isi"]}</div>'
            f'<div class="tw-mt-auto tw-flex tw-flex-col tw-gap-2 tw-border-0 tw-border-t tw-border-solid tw-pt-3" '
            f'style="border-top-color:{warna_garis}">'
            f'<span class="tw-text-[0.8rem] tw-text-tinta-lemah">{untuk} <span class="tw-font-semibold tw-text-tinta">'
            f'{it.get("siapa", "-")}</span></span>{link}</div></div>')


def daftar_tindak(item):
    html(f'<div class="tw-grid tw-grid-cols-1 md:tw-grid-cols-3 tw-auto-rows-fr tw-gap-4">'
         f'{"".join(kartu_tindak(it) for it in item)}</div>')


def tabel_angka(df, judul=None):
    lbl = judul or tr("Angka dalam tabel", "Data table")
    html(f'<div class="judul-tabel tw-flex tw-items-center tw-gap-1.5 tw-font-bold tw-text-tinta">'
         f'{ikon("table_view", "tw-text-[17px] tw-text-ungu-700")}{lbl}</div>')
    st.dataframe(df, width="stretch", height=240)


def tinggi_tabel(df):
    return 35 * (len(df) + 1) + 3


def legenda(item):
    isi = "".join(
        f'<span class="tw-inline-flex tw-items-center tw-gap-1.5 tw-text-[0.82rem] tw-text-tinta">{tanda}{nama}</span>'
        for tanda, nama in item)
    html(f'<div class="tw-flex tw-flex-wrap tw-gap-x-4 tw-gap-y-1">{isi}</div>')


def kotak_warna(warna, bentuk="tw-h-3 tw-w-3 tw-shrink-0 tw-rounded"):
    return f'<span class="{bentuk}" style="background:{warna};box-shadow:inset 0 0 0 1px rgba(107,47,160,.35)"></span>'


def kartu_info(item):
    awal, akhir, aksen = NADA_UNGU
    isi = "".join(
        f'<div class="kpi kaca tw-flex tw-gap-3 tw-rounded-[16px] tw-border tw-border-solid tw-p-4" '
        f'style="background:linear-gradient(150deg,{awal} 0%,{akhir} 100%)">'
        f'<span class="tw-flex tw-h-9 tw-w-9 tw-shrink-0 tw-items-center tw-justify-center tw-rounded-xl tw-text-white" '
        f'style="background:{aksen}">{ikon(nama_ikon, "tw-text-[19px]")}</span>'
        f'<div><div class="tw-text-[0.92rem] tw-font-bold tw-leading-snug tw-text-tinta">{judul}</div>'
        f'<div class="tw-mt-1 tw-text-[0.84rem] tw-leading-relaxed tw-text-tinta-lemah">{teks}</div></div></div>'
        for nama_ikon, judul, teks in item)
    html(f'<div class="tw-grid tw-grid-cols-1 sm:tw-grid-cols-2 lg:tw-grid-cols-3 tw-gap-3">{isi}</div>')


# grafik
def gaya(fig, tinggi=330, x="", y="", legenda=True, sumbu_nilai="y"):
    sep = ".," if bahasa() == "en" else ",."
    fig.update_layout(
        bargap=0.35, height=tinggi, margin=dict(l=4, r=14, t=10, b=4),
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Plus Jakarta Sans, Segoe UI, sans-serif", size=13, color=TEKS), separators=sep,
        showlegend=legenda,
        legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0, title_text="", font=dict(color=TEKS, size=12.5),
                    itemclick="toggle", itemdoubleclick="toggleothers"),
        hoverlabel=dict(bgcolor=TEKS, font_size=12.5, font_color="#FFFFFF",
                        font_family="Plus Jakarta Sans, sans-serif", bordercolor=TEKS),
        dragmode=False,
    )
    sumbu = dict(zeroline=False, automargin=True, linecolor="#B9B2C6", gridcolor="#DDD7E5", gridwidth=1,
                 tickfont=dict(color=TEKS_LEMAH, size=12), title_font=dict(color=TEKS_LEMAH, size=12.5))
    fig.update_xaxes(title_text=x, showgrid=(sumbu_nilai == "x"), **sumbu)
    fig.update_yaxes(title_text=y, showgrid=(sumbu_nilai == "y"), **sumbu)
    return fig


def tampil(fig, **kwargs):
    return st.plotly_chart(fig, width="stretch",
                           config={"displaylogo": False, "modeBarButtonsToRemove": ["select2d", "lasso2d"]},
                           **kwargs)


def kosong():
    st.info(tr("Tidak ada data untuk kombinasi filter ini. Ubah pilihan tahun atau Filter lain di kanan atas.",
               "No data for this filter combination. Adjust the year or More filters at the top right."),
            icon=":material/filter_alt_off:")


# kartu organisasi
def kartu_organisasi():
    divisi = tr("Divisi Kecerdasan Bisnis", "Business Intelligence Division")
    st.sidebar.markdown(
        '<div class="komponen"><div class="tw-mt-2 tw-rounded-[14px] tw-border tw-border-solid tw-border-garis '
        'tw-bg-[#F7F6F9] tw-p-3"><div class="tw-flex tw-items-center tw-gap-2.5"><img src="app/static/ikon.png" '
        'alt="" class="tw-h-8 tw-w-8 tw-rounded-lg"><div><div class="tw-text-[0.85rem] tw-font-bold tw-text-tinta">'
        f'Vistaland Theme Park</div><div class="tw-text-[0.75rem] tw-text-tinta-lemah">{divisi}'
        '</div></div></div></div></div>', unsafe_allow_html=True)
