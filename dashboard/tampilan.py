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
    "Vista Kingdom": "#8FB3D9",
    "Vista Discovery": "#E8A285",
    "Vista Studios": "#7FC3AE",
    "Vista Wildlands": "#E6D58E",
}
WARNA_KOMPONEN = {"Tiket": UTAMA, "Hotel": UTAMA_MUDA, "Add-on": KONTEKS}
TEKS_KOMPONEN = {"Tiket": "#FFFFFF", "Hotel": TEKS, "Add-on": TEKS}
SKALA = [[0, "#FBF6F9"], [0.2, "#F3DCE6"], [0.4, "#E7B3C4"], [0.6, "#D17F9C"], [0.8, "#A3264A"],
         [1, "#6A1530"]]

# label kpi
LABEL = {
    "Total Revenue": ("Total pendapatan", "Total Revenue"),
    "Revenue Mix (tiket)": ("Porsi pendapatan tiket", "Revenue Mix"),
    "Revenue Mix": ("Komposisi pendapatan", "Revenue Mix"),
    "Average Revenue per Booking": ("Pendapatan rata-rata per booking", "Average Revenue per Booking"),
    "Revenue per Tamu": ("Pendapatan per tamu", "Revenue per Tamu"),
    "Promo Validity Rate": ("Tingkat promo valid", "Promo Validity Rate"),
    "Valid khusus Florida Resident": ("Promo Florida Resident yang valid", ""),
    "Revenue booking perlu ditinjau": ("Pendapatan dari booking yang perlu ditinjau", ""),
    "Average Crowd Level": ("Rata-rata kepadatan", "Average Crowd Level"),
    "Rainy-Day Crowd Difference": ("Selisih kepadatan saat hujan", "Rainy-Day Crowd Difference"),
    "Operating Minutes": ("Lama taman buka", "Operating Minutes"),
    "Average Wait Time": ("Rata-rata waktu tunggu", "Average Wait Time"),
    "Max Wait Time": ("Waktu tunggu terlama", "Max Wait Time"),
}


def nama_kpi(label):
    utama, resmi = LABEL.get(label, (label, ""))
    kecil = (f'<span class="tw-block tw-text-[0.72rem] tw-font-medium tw-italic tw-text-tinta-lemah">{resmi}</span>'
             if resmi else "")
    return utama, kecil


# label waktu
BULAN = ["Jan", "Feb", "Mar", "Apr", "Mei", "Jun", "Jul", "Agu", "Sep", "Okt", "Nov", "Des"]
HARI = {"Monday": "Senin", "Tuesday": "Selasa", "Wednesday": "Rabu", "Thursday": "Kamis",
        "Friday": "Jumat", "Saturday": "Sabtu", "Sunday": "Minggu"}
URUTAN_HARI = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"]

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
@keyframes buka {{ from {{ clip-path: inset(0 100% 0 0); }} to {{ clip-path: inset(0 0 0 0); }} }}
@keyframes denyut {{ 0%,100% {{ box-shadow: 0 0 0 0 rgba(107,47,160,0); }} 50% {{ box-shadow: 0 0 0 8px rgba(107,47,160,.12); }} }}
.muncul {{ animation: muncul .6s cubic-bezier(.2,.7,.2,1) both; }}
div[class*="st-key-bagian"], div[class*="st-key-atas"] {{ animation: muncul .6s cubic-bezier(.2,.7,.2,1) both; }}
div[class*="st-key-bagian"] div[data-testid="stPlotlyChart"] {{ animation: buka 1s cubic-bezier(.3,.7,.2,1) .25s both; }}
div[data-testid="stTabs"] [role="tabpanel"] {{ animation: muncul .45s ease both; }}
@media (prefers-reduced-motion: reduce) {{ *, .stApp::before {{ animation: none !important; transition: none !important; }} }}
header[data-testid="stHeader"] {{ background: transparent; }}
.block-container {{ padding-top: 2.2rem; padding-bottom: 4rem; max-width: 1240px; }}
div[data-testid="stMainBlockContainer"] > div > div[data-testid="stVerticalBlock"] {{ gap: 1.6rem; }}
.stApp a:hover {{ text-decoration: none; }}
*::-webkit-scrollbar {{ width: 8px; height: 8px; }}
*::-webkit-scrollbar-thumb {{ background: #D6D1DE; border-radius: 99px; }}

/* sidebar */
div:has(> div[data-testid="stSidebarResizeHandle"]) {{ display: none !important; }}
section[data-testid="stSidebar"] {{ background: transparent; border: none; }}
section[data-testid="stSidebar"][data-collapsed="false"] {{ min-width: 318px !important; max-width: 318px !important; }}
section[data-testid="stSidebar"] > div:first-child {{ margin: 16px; width: calc(100% - 32px); height: calc(100% - 32px);
      border-radius: 26px; background: linear-gradient(170deg, rgba(237,228,250,.72) 0%, rgba(251,245,234,.62) 100%); backdrop-filter: blur(26px) saturate(150%);
      -webkit-backdrop-filter: blur(26px) saturate(150%); border: 1px solid rgba(107,47,160,.14);
      box-shadow: 0 1px 2px rgba(60,30,90,.06), 0 12px 32px -12px rgba(60,30,90,.22); }}
div[data-testid="stSidebarNav"] header, div[data-testid="stNavSectionHeader"] {{ font-size: .68rem !important;
      letter-spacing: .08em; color: #5E5A6B !important; text-transform: uppercase; }}
a[data-testid="stSidebarNavLink"] {{ border-radius: 10px; margin: 1px 0; }}
a[data-testid="stSidebarNavLink"][aria-current="page"] {{ background: #F2F1F5; box-shadow: inset 3px 0 0 {UTAMA}; }}
a[data-testid="stSidebarNavLink"][aria-current="page"] span {{ color: {TEKS}; font-weight: 700; }}

/* komponen */
.rapi, .isi-tip, .stApp div[data-testid="stMarkdownContainer"] p {{ text-wrap: pretty; }}
.seimbang {{ text-wrap: balance; }}
div[data-testid="stMarkdownContainer"]:has(> .komponen) {{ margin-bottom: 0; }}
.ikon {{ font-family: {IKON}; font-weight: normal; font-style: normal; line-height: 1; letter-spacing: normal;
         text-transform: none; white-space: nowrap; direction: ltr; -webkit-font-feature-settings: 'liga';
         font-feature-settings: 'liga'; -webkit-font-smoothing: antialiased; }}
.kpi {{ transition: transform .15s ease, box-shadow .15s ease; }}
.kpi:hover {{ transform: translateY(-3px); box-shadow: 0 2px 4px rgba(60,30,90,.08), 0 20px 40px -14px rgba(60,30,90,.32) !important; }}
.tip {{ position: relative; }}
.tip .isi-tip {{ text-transform: none; visibility: hidden; opacity: 0; position: absolute; z-index: 30; right: 0; top: calc(100% + 6px);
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
div[class*="st-key-atas"] div[data-testid="stSelectbox"] {{ max-width: 190px; margin-left: auto; }}
div[class*="st-key-atas"] div[data-testid="stSelectbox"] > div > div {{ border-color: rgba(107,47,160,.35) !important; }}
div[class*="st-key-atas"] div[data-testid="stSelectbox"] > div > div::before {{ content: "calendar_month"; font-family: {IKON};
      font-size: 18px; line-height: 1; align-self: center; color: {UTAMA}; padding-left: .75rem; -webkit-font-feature-settings: 'liga'; font-feature-settings: 'liga'; }}
div[class*="st-key-atas"] div[data-testid="stSelectbox"] > div > div * {{ font-weight: 600; color: {UTAMA}; }}
div[class*="st-key-atas"] div[data-testid="stPopover"] button {{ border-radius: 999px; background: #FFFFFF;
      border: 1px solid rgba(107,47,160,.35); justify-content: flex-start !important; padding-left: .9rem; }}
div[class*="st-key-atas"] div[data-testid="stPopover"] button * {{ font-weight: 600; color: {UTAMA}; }}
div[class*="st-key-atas"] div[data-testid="stPopover"] button > div {{ width: 100%; justify-content: flex-start !important; gap: .4rem; }}
div[class*="st-key-atas"] div[data-testid="stPopover"] button > div > div:first-child {{ flex: 1; justify-content: flex-start !important; }}

/* slider */
div[data-testid="stSliderTickBar"] {{ display: none; }}
div[data-testid="stSliderThumbValue"] {{ display: flex; justify-content: center; }}
div[data-testid="stSliderThumbValue"] * {{ white-space: nowrap !important; word-break: normal !important;
      overflow-wrap: normal !important; overflow: visible !important; }}
.stApp div[data-testid="stButtonGroup"] div {{ flex-wrap: wrap; gap: .45rem; }}
.stApp div[data-testid="stButtonGroup"] button[data-selected="true"] {{ background: {UTAMA}; border-color: {UTAMA} !important; }}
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
      border-radius: 999px; padding: 10px 14px 10px 26px; box-shadow: 0 1px 2px rgba(60,30,90,.06), 0 12px 32px -12px rgba(60,30,90,.22); }}
.kaca {{ background: linear-gradient(150deg, rgba(237,228,250,.78) 0%, rgba(251,245,234,.72) 100%); backdrop-filter: blur(26px) saturate(150%);
      -webkit-backdrop-filter: blur(26px) saturate(150%); border: 1px solid rgba(107,47,160,.14) !important;
      box-shadow: 0 1px 2px rgba(60,30,90,.06), 0 12px 32px -12px rgba(60,30,90,.22); }}
.sorot-denyut {{ animation: denyut 1.6s ease-in-out .8s 2; }}
div[class*="st-key-bagian"] div[data-testid="stVerticalBlockBorderWrapper"] {{ border: none; }}

/* tabel */

.stDataFrameGlideDataEditor {{ position: relative; }}
.stDataFrameGlideDataEditor::before {{ content: ""; position: absolute; top: 0; right: 0; width: 18px; height: 36px;
      background: #EDE4F7; pointer-events: none; }}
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
    return s.replace(",", "#").replace(".", ",").replace("#", ".")


def uang(x, des=0):
    return "-" if x is None or pd.isna(x) else f"${angka(x, des)}"


def uang_ringkas(x):
    if x is None or pd.isna(x):
        return "-"
    if abs(x) >= 1e6:
        return f"${angka(x / 1e6, 2)} jt"
    if abs(x) >= 1e4:
        return f"${angka(x / 1e3, 0)} rb"
    return uang(x)


def persen(x, des=1):
    return "-" if x is None or pd.isna(x) else f"{angka(x, des)}%"


def poin(x, des=1):
    if x is None or pd.isna(x):
        return "-"
    tanda = "+" if x > 0 else ""
    return f"{tanda}{angka(x, des)} poin"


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
    return f"{ts.day} {BULAN[ts.month - 1]} {ts.year}, {ts:%H:%M} waktu Orlando"


def sumbu_bulan(daftar):
    hasil, th_lalu = [], None
    for ts in daftar:
        ts = pd.Timestamp(ts)
        hasil.append(f"{BULAN[ts.month - 1]}<br><b>{ts.year}</b>" if ts.year != th_lalu else BULAN[ts.month - 1])
        th_lalu = ts.year
    return hasil


def label_bulan(ts):
    ts = pd.Timestamp(ts)
    return f"{BULAN[ts.month - 1]} {ts.year}"


_urut = {"bagian": 0}


def atur_aksen(halaman):
    _urut["bagian"] = 0
    st.markdown(f"<style>.stApp {{ background: linear-gradient(rgba(238,237,241,.35), rgba(238,237,241,.35)), "
                f"url('app/static/latar.jpg') center / cover fixed, {LATAR}; }}</style>",
                unsafe_allow_html=True)


def aksen_pink(*nomor):
    aturan = []
    for n in nomor:
        s = f'div.st-key-bagian_{n}'
        aturan.append(
            f'{s} div[data-testid="stTabs"] [role="tablist"] {{ background: #FBE3EB; }}'
            f'{s} div[data-testid="stTabs"] [role="tab"] p {{ color: #8A4560; }}'
            f'{s} div[data-testid="stTabs"] [role="tab"][aria-selected="true"] p {{ color: {TEKS}; }}'
            f'{s} div[data-testid="stButtonGroup"] button[data-selected="true"] {{ background: {SOROT}; border-color: {SOROT} !important; }}'
            f'{s} div[data-testid="stButtonGroup"] button:hover {{ border-color: {SOROT} !important; }}'
            f'{s} div[data-testid="stCheckbox"][data-selected="true"] label > div:not([data-testid]) {{ background: {SOROT} !important; }}'
            f'{s} .tw-text-ungu-700 {{ color: {SOROT} !important; }}'
            f'{s} .tw-bg-ungu-50 {{ background: #FBE3EB !important; }}'
            f'{s} div[data-testid="stSlider"] > div:not([data-testid="stWidgetLabel"]) {{ filter: hue-rotate(68deg) saturate(.9); }}')
    st.markdown(f"<style>{''.join(aturan)}</style>", unsafe_allow_html=True)


# bar atas
@contextmanager
def bar_atas(halaman, info, filter_lain=True):
    wadah = st.container(key="atas")
    if filter_lain:
        kiri, tengah, kanan = wadah.columns([4, 1.5, 1.5], vertical_alignment="center")
    else:
        kiri, tengah = wadah.columns([4.4, 2.1], vertical_alignment="center")
        kanan = None
    with kiri:
        html(f'<div class="tw-text-[0.9rem] tw-text-tinta-lemah">Vistaland BI / '
             f'<span class="tw-font-bold tw-text-tinta">{halaman}</span></div>'
             f'<div class="tw-mt-1 tw-flex tw-items-center tw-gap-1 tw-text-[0.78rem] tw-text-tinta-lemah">'
             f'{ikon("history", "tw-text-[16px]")}Data diperbarui {waktu_orlando(info.get("mart_diperbarui"))}</div>')
    wadah_lain = kanan.popover("Filter lain", icon=":material/tune:", width="stretch") if filter_lain else None
    yield tengah, wadah_lain


# kartu ringkasan
def ringkasan_atas(label, nilai, status, judul, aksen, kalimat, chip, untuk, menjawab, sorot=False, catatan=""):
    warna_nilai = "tw-text-rose-700" if sorot else "tw-text-tinta"
    chip_html = "".join(
        f'<span class="tw-rounded-full tw-border tw-border-solid tw-px-3 tw-py-1 tw-text-[0.8rem] '
        f'{"tw-border-rose-200 tw-bg-rose-50 tw-text-rose-700" if c[1] else "tw-border-garis tw-bg-white tw-text-tinta"}">'
        f'{c[0]}</span>' for c in chip)
    blok_catatan = (f'<div class="rapi tw-mt-4 tw-rounded-xl tw-bg-white/60 tw-px-4 tw-py-3 tw-text-[0.8rem] '
                    f'tw-leading-relaxed tw-text-tinta-lemah"><span class="tw-font-bold tw-text-tinta">Catatan: </span>'
                    f'{catatan}</div>' if catatan else "")
    status_html = (f'<span class="tw-mt-2 tw-inline-block tw-rounded-full tw-px-3 tw-py-0.5 tw-text-[0.78rem] '
                   f'tw-font-semibold {"tw-bg-rose-50 tw-text-rose-700" if sorot else "tw-bg-ungu-50 tw-text-ungu-700"}">'
                   f'{status}</span>' if status else "")
    gradasi = 'style="background:linear-gradient(150deg,rgba(226,210,248,.85) 0%,rgba(244,226,240,.78) 60%,rgba(252,240,222,.82) 100%)"'
    html(
        '<div class="muncul tw-grid tw-grid-cols-1 md:tw-grid-cols-[minmax(0,17rem)_minmax(0,1fr)] tw-gap-4">'
        f'<div class="kaca tw-flex tw-flex-col tw-justify-center tw-rounded-[26px] tw-border tw-border-solid tw-px-8 tw-py-7" {gradasi}>'
        f'<div class="tw-text-[0.88rem] tw-font-semibold tw-text-tinta-lemah">{nama_kpi(label)[0]}{nama_kpi(label)[1]}</div>'
        f'<div class="tw-mt-2 tw-text-[2.6rem] tw-font-extrabold tw-leading-none tw-tracking-tight tw-tabular-nums '
        f'{warna_nilai}">{nilai}</div><div>{status_html}</div></div>'
        f'<div class="kaca tw-rounded-[26px] tw-border tw-border-solid tw-px-8 tw-py-7" {gradasi}>'
        f'<div class="seimbang tw-text-[1.5rem] tw-font-bold tw-leading-snug tw-text-tinta">{judul} '
        f'<span class="tw-text-ungu-700">{aksen}</span></div>'
        f'<div class="rapi tw-mt-2 tw-text-[0.95rem] tw-leading-relaxed tw-text-tinta-lemah">{kalimat}</div>'
        f'<div class="tw-mt-4 tw-flex tw-flex-wrap tw-gap-2">{chip_html}</div>'
        f'{blok_catatan}'
        f'<div class="tw-mt-4 tw-border-0 tw-border-t tw-border-solid tw-border-[#B9A3CF] tw-pt-3 tw-text-[0.8rem] '
        f'tw-text-tinta-lemah">Untuk <span class="tw-font-semibold tw-text-tinta">{untuk}</span>. Menjawab {menjawab}.</div>'
        f'</div></div>')


_papan = {"aktif": False, "isi": []}
NADA = [
    ("rgba(226,210,248,.88)", "rgba(246,238,252,.8)", "#6B2FA0"),
    ("rgba(248,214,228,.88)", "rgba(253,240,245,.8)", "#C2557A"),
    ("rgba(214,226,248,.88)", "rgba(240,245,253,.8)", "#4F6FB0"),
    ("rgba(250,224,206,.88)", "rgba(253,244,236,.8)", "#B8683A"),
]


@contextmanager
def papan():
    _papan["aktif"], _papan["isi"] = True, []
    try:
        yield
    finally:
        _papan["aktif"] = False
        if _papan["isi"]:
            html(f'<div class="muncul tw-grid tw-grid-cols-1 sm:tw-grid-cols-2 lg:tw-grid-cols-4 tw-auto-rows-fr tw-gap-4" '
                 f'style="animation-delay:.12s">{"".join(_papan["isi"])}</div>')


# kartu kpi
def tiket(label, nilai, konteks="", sorot=False, tautan=None, nama_tautan="", ikon_kpi="insights",
          definisi="", pesan_sorot="Perlu perhatian."):
    kelas_nilai = "tw-text-rose-700" if sorot else "tw-text-tinta"
    n = len(_papan["isi"]) if _papan["aktif"] else 0
    awal, akhir, aksen = NADA[n % len(NADA)]
    if sorot:
        awal, akhir, aksen = "rgba(248,206,220,.9)", "rgba(253,238,243,.85)", SOROT
    if sorot:
        konteks = (f'<span class="tw-inline-flex tw-items-center tw-gap-1 tw-font-bold tw-text-rose-700">'
                   f'{ikon("warning", "tw-text-[15px]")}{pesan_sorot}</span> {konteks}')
    tip = (f'<span class="tip tw-flex tw-h-6 tw-w-6 tw-shrink-0 tw-cursor-help tw-items-center tw-justify-center '
           f'tw-rounded-full tw-text-tinta-lemah hover:tw-bg-white/70">{ikon("info", "tw-text-[17px]")}'
           f'<span class="isi-tip">{definisi}</span></span>') if definisi else ""
    tag, atribut, bawah = "div", "", ""
    if tautan:
        tag = "a"
        atribut = f' href="{tautan}" target="_self" title="Buka halaman {nama_tautan}"'
        bawah = (f'<div class="tw-mt-3 tw-flex tw-items-center tw-gap-1 tw-text-[0.8rem] tw-font-bold '
                 f'group-hover:tw-underline" style="color:{aksen}">Buka {nama_tautan}{ikon("arrow_outward", "tw-text-[16px]")}</div>')
    kartu = (
        f'<{tag}{atribut} class="kpi tw-group tw-flex tw-h-full tw-flex-col tw-rounded-[16px] tw-border tw-border-solid '
        f'kaca {"sorot-denyut" if sorot else ""} tw-p-5 tw-no-underline" '
        f'style="background:linear-gradient(150deg,{awal} 0%,{akhir} 100%)">'
        f'<div class="tw-flex tw-items-start tw-justify-between tw-gap-2">'
        f'<span class="tw-flex tw-h-10 tw-w-10 tw-shrink-0 tw-items-center tw-justify-center tw-rounded-xl tw-text-white" '
        f'style="background:{aksen};box-shadow:0 6px 14px -6px {aksen}">{ikon(ikon_kpi, "tw-text-[21px]")}</span>{tip}</div>'
        f'<div class="seimbang tw-mt-3 tw-text-[0.92rem] tw-font-semibold tw-leading-snug tw-text-tinta">{nama_kpi(label)[0]}'
        f'{nama_kpi(label)[1]}</div>'
        f'<div class="tw-mt-3 tw-text-[1.75rem] tw-font-extrabold tw-leading-none tw-tracking-tight tw-whitespace-nowrap '
        f'tw-tabular-nums {kelas_nilai}">{nilai}</div>'
        f'<div class="rapi tw-mt-2 tw-text-[0.84rem] tw-leading-normal tw-text-tinta-lemah">{konteks}</div>'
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
         f'{ikon("info", "tw-text-[16px]")}Keterangan<span class="isi-tip" style="left:0;right:auto">{teks}</span></span>')


def kartu_tindak(it):
    link = ""
    if it.get("tautan"):
        link = (f'<a href="{it["tautan"]}" target="_self" class="tw-inline-flex tw-items-center tw-gap-1 '
                f'tw-text-[0.82rem] tw-font-bold tw-text-rose-700 tw-no-underline hover:tw-underline">'
                f'Buka {it["nama_tautan"]}{ikon("arrow_outward", "tw-text-[16px]")}</a>')
    return (f'<div class="kpi tw-flex tw-h-full tw-flex-col tw-rounded-[16px] tw-border tw-border-solid tw-border-rose-200 '
            f'tw-bg-rose-50/90 tw-p-5"><div class="tw-flex tw-items-start tw-gap-2 tw-text-[0.98rem] tw-font-bold '
            f'tw-leading-snug tw-text-rose-800">{ikon("error", "tw-mt-[1px] tw-text-[19px]")}<span>{it["judul"]}</span></div>'
            f'<div class="rapi tw-pb-4 tw-pt-2 tw-text-[0.88rem] tw-leading-relaxed tw-text-tinta">{it["isi"]}</div>'
            f'<div class="tw-mt-auto tw-flex tw-flex-col tw-gap-2 tw-border-0 tw-border-t tw-border-solid tw-border-[#E7A9BE] tw-pt-3">'
            f'<span class="tw-text-[0.8rem] tw-text-tinta-lemah">Untuk <span class="tw-font-semibold tw-text-tinta">'
            f'{it.get("siapa", "-")}</span></span>{link}</div></div>')


def daftar_tindak(item):
    html(f'<div class="tw-grid tw-grid-cols-1 md:tw-grid-cols-3 tw-auto-rows-fr tw-gap-4">'
         f'{"".join(kartu_tindak(it) for it in item)}</div>')


def tabel_angka(df, judul="Lihat angka dalam tabel"):
    with st.expander(judul, icon=":material/table_view:"):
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
    isi = "".join(
        f'<div class="kpi kaca tw-flex tw-gap-3 tw-rounded-[16px] tw-border tw-border-solid tw-p-4" '
        f'style="background:linear-gradient(150deg,{NADA[i % 4][0]} 0%,{NADA[i % 4][1]} 100%)">'
        f'<span class="tw-flex tw-h-9 tw-w-9 tw-shrink-0 tw-items-center tw-justify-center tw-rounded-xl tw-text-white" '
        f'style="background:{NADA[i % 4][2]}">{ikon(nama_ikon, "tw-text-[19px]")}</span>'
        f'<div><div class="tw-text-[0.92rem] tw-font-bold tw-leading-snug tw-text-tinta">{judul}</div>'
        f'<div class="tw-mt-1 tw-text-[0.84rem] tw-leading-relaxed tw-text-tinta-lemah">{teks}</div></div></div>'
        for i, (nama_ikon, judul, teks) in enumerate(item))
    html(f'<div class="tw-grid tw-grid-cols-1 sm:tw-grid-cols-2 lg:tw-grid-cols-3 tw-gap-3">{isi}</div>')


# grafik
def gaya(fig, tinggi=330, x="", y="", legenda=True, sumbu_nilai="y"):
    fig.update_layout(
        bargap=0.35, height=tinggi, margin=dict(l=4, r=14, t=10, b=4),
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Plus Jakarta Sans, Segoe UI, sans-serif", size=13, color=TEKS), separators=",.",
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
    st.info("Tidak ada data untuk kombinasi filter ini. Ubah pilihan tahun atau Filter lain di kanan atas.",
            icon=":material/filter_alt_off:")


# kartu organisasi
def kartu_organisasi():
    st.sidebar.markdown(
        '<div class="komponen"><div class="tw-mt-2 tw-rounded-[14px] tw-border tw-border-solid tw-border-garis '
        'tw-bg-[#F7F6F9] tw-p-3"><div class="tw-flex tw-items-center tw-gap-2.5"><img src="app/static/ikon.png" '
        'alt="" class="tw-h-8 tw-w-8 tw-rounded-lg"><div><div class="tw-text-[0.85rem] tw-font-bold tw-text-tinta">'
        'Vistaland Theme Park</div><div class="tw-text-[0.75rem] tw-text-tinta-lemah">Divisi Business Intelligence'
        '</div></div></div></div></div>', unsafe_allow_html=True)
