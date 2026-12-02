from contextlib import contextmanager
from pathlib import Path

import pandas as pd
import streamlit as st

FOLDER = Path(__file__).resolve().parent

# warna
UTAMA = "#6A4FC0"
UTAMA_TUA = "#3B2A78"
UTAMA_MUDA = "#B9A7F0"
KONTEKS = "#DCD6EC"
GELAP = "#1C1430"
LATAR = "#ECEAF1"
SOROT = "#B42318"
SOROT_ISI = "#D92D20"
SOROT_LATAR = "#FEF3F2"
TEKS = "#1C1430"
TEKS_LEMAH = "#5C5470"
GARIS = "#E4E0EC"
KONTEKS_GELAP = "#4A3D72"
SOROT_GELAP = "#C9BCF5"

WARNA_TAMAN = {
    "Vista Kingdom": "#77AADD",
    "Vista Discovery": "#EE8866",
    "Vista Studios": "#44BB99",
    "Vista Wildlands": "#EEDD88",
}
TEKS_TAMAN = {k: TEKS for k in WARNA_TAMAN}
WARNA_KOMPONEN = {"Tiket": "#6A4FC0", "Hotel": "#B9A7F0", "Add-on": "#E9E2FB"}
TEKS_KOMPONEN = {"Tiket": "#FFFFFF", "Hotel": TEKS, "Add-on": TEKS}
SKALA = [[0, "#FFF6F4"], [0.2, "#FDDCD6"], [0.4, "#F9AFA2"], [0.6, "#F07A65"], [0.8, "#D92D20"],
         [1, "#7A1A12"]]

TOPIK = {
    "revenue": ("#4B3596", "#ECE6FB"),
    "promo": ("#93370D", "#FEF0C7"),
    "crowd": ("#1F4E8C", "#E0ECFA"),
    "tunggu": ("#0E6B57", "#DDF3EC"),
    "lain": ("#5C5470", "#EFEDF4"),
}

# label waktu
BULAN = ["Jan", "Feb", "Mar", "Apr", "Mei", "Jun", "Jul", "Agu", "Sep", "Okt", "Nov", "Des"]
HARI = {"Monday": "Senin", "Tuesday": "Selasa", "Wednesday": "Rabu", "Thursday": "Kamis",
        "Friday": "Jumat", "Saturday": "Sabtu", "Sunday": "Minggu"}

# huruf
HURUF = "'Plus Jakarta Sans', 'Segoe UI', sans-serif"
IKON = "'Material Symbols Rounded'"

GRID_KPI = "tw-grid-cols-[repeat(auto-fit,minmax(11rem,1fr))]"

# css
CSS = f"""
/* huruf */
@font-face {{ font-family: 'Plus Jakarta Sans'; src: url('app/static/jakarta.woff2') format('woff2');
              font-weight: 200 800; font-display: swap; }}
html, body, .stApp, .stApp p, .stApp li, .stApp input, .stApp button, .stApp label {{ font-family: {HURUF}; }}
.stApp {{ color: {TEKS};
  background:
    radial-gradient(26rem 22rem at 8% 4%, rgba(255,255,255,.95), transparent 70%),
    radial-gradient(30rem 24rem at 70% -8%, rgba(201,188,245,.55), transparent 70%),
    radial-gradient(28rem 26rem at 100% 55%, rgba(255,255,255,.9), transparent 70%),
    radial-gradient(34rem 26rem at 30% 105%, rgba(185,167,240,.40), transparent 70%),
    {LATAR};
  background-attachment: fixed; }}
header[data-testid="stHeader"] {{ background: transparent; }}
.block-container {{ padding-top: 2rem; padding-bottom: 4rem; max-width: 1300px; }}
div[data-testid="stMainBlockContainer"] > div > div[data-testid="stVerticalBlock"] {{ gap: 1.1rem; }}
.stApp a:hover {{ text-decoration: none; }}

/* komponen */
div[data-testid="stMarkdownContainer"]:has(> .komponen) {{ margin-bottom: 0; }}
.ikon {{ font-family: {IKON}; font-weight: normal; font-style: normal; line-height: 1; letter-spacing: normal;
         text-transform: none; white-space: nowrap; direction: ltr; -webkit-font-feature-settings: 'liga';
         font-feature-settings: 'liga'; -webkit-font-smoothing: antialiased; }}
.stApp div[data-testid="stSegmentedControl"] button, .stApp div[data-testid="stButtonGroup"] button {{ border-radius: 999px; }}
.stApp div[data-testid="stButtonGroup"] button[aria-checked="true"] {{ background: {GELAP}; border-color: {GELAP}; }}
.stApp div[data-testid="stButtonGroup"] button[aria-checked="true"] * {{ color: #FFFFFF !important; }}

/* sidebar */
section[data-testid="stSidebar"] {{ background: transparent; border: none; }}
section[data-testid="stSidebar"] > div:first-child {{ margin: 14px; width: calc(100% - 28px); height: calc(100% - 28px);
      border-radius: 28px; background: rgba(255,255,255,.6); backdrop-filter: blur(18px);
      -webkit-backdrop-filter: blur(18px); border: 1px solid rgba(255,255,255,.95);
      box-shadow: 0 10px 30px -18px rgba(28,20,48,.35); }}
a[data-testid="stSidebarNavLink"] {{ border-radius: 999px; padding-left: .9rem; }}
a[data-testid="stSidebarNavLink"][aria-current="page"] {{ background: {GELAP}; }}
a[data-testid="stSidebarNavLink"][aria-current="page"] span {{ color: #FFFFFF; }}

/* bilah filter */
div[class*="st-key-bilah_filter"] {{ position: sticky; top: 3.6rem; z-index: 50;
      background: rgba(255,255,255,.62); backdrop-filter: blur(16px); -webkit-backdrop-filter: blur(16px);
      border: 1px solid rgba(255,255,255,.95); border-radius: 26px; padding: 10px 20px 6px 20px;
      box-shadow: 0 8px 26px -16px rgba(28,20,48,.35); }}
div[class*="st-key-bilah_filter"] label p {{ font-weight: 600; color: {TEKS}; font-size: .86rem; }}

/* panel */
div[class*="st-key-panel"] {{ background: rgba(255,255,255,.78); backdrop-filter: blur(14px);
      -webkit-backdrop-filter: blur(14px); border: 1px solid rgba(255,255,255,.95); border-radius: 26px;
      padding: 20px 22px 14px 22px; height: 100%; gap: .6rem; }}
div[class*="st-key-panel_gelap"] {{ background: radial-gradient(40rem 20rem at 90% 0%, #3B2A78 0%, transparent 60%), {GELAP};
      border-color: {GELAP}; color: #FFFFFF; }}
div[class*="st-key-panel_gelap"] .tw-text-tinta, div[class*="st-key-panel_gelap"] p,
div[class*="st-key-panel_gelap"] label {{ color: #FFFFFF !important; }}
div[class*="st-key-panel_gelap"] .tw-text-tinta-lemah {{ color: #CFC6E8 !important; }}
div[class*="st-key-panel_gelap"] .tw-text-ungu-700 {{ color: #C9BCF5 !important; }}
div[class*="st-key-panel_gelap"] div[data-testid="stButtonGroup"] button {{ background: rgba(255,255,255,.08);
      border-color: rgba(255,255,255,.25); }}
div[class*="st-key-panel_gelap"] div[data-testid="stButtonGroup"] button[aria-checked="true"] {{ background: #FFFFFF;
      border-color: #FFFFFF; }}
div[class*="st-key-panel_gelap"] div[data-testid="stButtonGroup"] button[aria-checked="true"] * {{ color: {GELAP} !important; }}
div[class*="st-key-panel_gelap"] div[data-testid="stExpander"] details {{ background: rgba(255,255,255,.06);
      border-color: rgba(255,255,255,.2); }}
div[data-testid="stHorizontalBlock"]:has(div[class*="st-key-panel"]) {{ align-items: stretch; }}
div[data-testid="stHorizontalBlock"]:has(div[class*="st-key-panel"]) > div[data-testid="stColumn"] > div[data-testid="stVerticalBlock"],
div[data-testid="stHorizontalBlock"]:has(div[class*="st-key-panel"]) > div[data-testid="stColumn"] > div[data-testid="stVerticalBlock"] > div[data-testid="stLayoutWrapper"] {{
      height: 100%; }}

/* tabel */
div[data-testid="stDataFrame"] {{ border: 1px solid {GARIS}; border-radius: 14px; overflow: hidden; }}
div[data-testid="stTable"] table {{ font-size: .88rem; background: #FFFFFF; }}
div[data-testid="stTable"] th, div[data-testid="stTable"] td {{ border: 1px solid {GARIS} !important;
      vertical-align: top; color: {TEKS}; }}
div[data-testid="stTable"] thead th {{ background: #F1EDFB; font-weight: 600; }}
div[data-testid="stExpander"] details {{ border-color: {GARIS}; border-radius: 14px; background: #FFFFFF; }}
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


def label_bulan(ts):
    ts = pd.Timestamp(ts)
    return f"{BULAN[ts.month - 1]} {ts.year}"


_urut = {"panel": 0}


def atur_aksen(halaman):
    _urut["panel"] = 0


def panel(gelap=False):
    _urut["panel"] += 1
    awalan = "panel_gelap" if gelap else "panel"
    return st.container(key=f"{awalan}_{_urut['panel']}")


# header halaman
def spanduk(judul, untuk, menjawab, ikon_judul="dashboard"):
    html(
        '<div class="tw-flex tw-items-center tw-gap-4 tw-pt-1">'
        '<div class="tw-flex tw-h-14 tw-w-14 tw-shrink-0 tw-items-center tw-justify-center tw-rounded-full '
        f'tw-bg-[#1C1430] tw-text-white tw-shadow-kartu">{ikon(ikon_judul, "tw-text-[30px]")}</div>'
        '<div><div class="tw-text-[2.1rem] tw-font-bold tw-leading-tight tw-tracking-tight tw-text-tinta">'
        f'{judul}</div><div class="tw-mt-1 tw-text-[0.95rem] tw-leading-snug tw-text-tinta-lemah">Untuk '
        f'<span class="tw-font-semibold tw-text-tinta">{untuk}</span>. Menjawab {menjawab}.</div></div></div>')


@contextmanager
def bilah_filter(info, lebar):
    with st.container(key="bilah_filter"):
        kolom = st.columns(list(lebar) + [1.15], gap="medium", vertical_alignment="bottom")
        diperbarui = waktu_orlando(info.get("mart_diperbarui"))
        ekstra = (f'<div class="tw-text-[0.78rem] tw-leading-snug tw-text-rose-700">{info.get("catatan")}</div>'
                  if info.get("catatan") else "")
        with kolom[-1]:
            html('<div class="tw-flex tw-items-start tw-gap-2 tw-pb-3 tw-text-[0.8rem] tw-leading-snug tw-text-tinta-lemah">'
                 f'{ikon("update", "tw-text-[18px] tw-text-ungu-700")}<div>Data diperbarui<br>'
                 f'<span class="tw-font-semibold tw-text-tinta">{diperbarui}</span>{ekstra}</div></div>')
        yield kolom[:-1]


def subjudul(teks, ikon_judul=None):
    ik = ikon(ikon_judul, "tw-text-[22px] tw-text-ungu-700") if ikon_judul else ""
    html(f'<div class="tw-mt-3 tw-mb-1 tw-flex tw-items-center tw-gap-2 tw-text-[1.2rem] tw-font-bold tw-uppercase '
         f'tw-tracking-[0.05em] tw-text-tinta">{ik}<span>{teks}</span></div>')


_papan = {"aktif": False, "isi": []}


@contextmanager
def papan():
    _papan["aktif"], _papan["isi"] = True, []
    try:
        yield
    finally:
        _papan["aktif"] = False
        isi = _papan["isi"]
        if isi:
            html(f'<div class="tw-grid {GRID_KPI} tw-gap-4">{"".join(isi)}</div>')


# kartu kpi
def tiket(label, nilai, konteks="", sorot=False, tautan=None, nama_tautan="", ikon_kpi="insights",
          topik="lain", pesan_sorot="Perlu perhatian.", utama=False):
    warna, latar = TOPIK.get(topik, TOPIK["lain"])
    kelas_label, kelas_konteks, kelas_link = "tw-text-tinta-lemah", "tw-text-tinta-lemah", "tw-text-ungu-700"
    if utama and not sorot:
        kotak = "tw-border-[#1C1430] tw-bg-[#1C1430]"
        kelas_nilai = "tw-text-white"
        kelas_label, kelas_konteks, kelas_link = "tw-text-[#CFC6E8]", "tw-text-[#CFC6E8]", "tw-text-white"
        warna, latar = "#1C1430", "#FFFFFF"
    elif sorot:
        kotak = "tw-border-rose-200 tw-bg-rose-50"
        kelas_nilai = "tw-text-rose-700"
        warna, latar = SOROT, "#FEE4E2"
        konteks = (f'<span class="tw-inline-flex tw-items-center tw-gap-1 tw-font-semibold tw-text-rose-700">'
                   f'{ikon("warning", "tw-text-[16px]")}{pesan_sorot}</span> {konteks}')
    else:
        kotak = "tw-border-white tw-bg-white/80"
        kelas_nilai = "tw-text-tinta"
    bawah = ""
    tag, atribut = "div", ""
    if tautan:
        tag = "a"
        atribut = f' href="{tautan}" target="_self" title="Buka halaman {nama_tautan}"'
        bawah = (f'<div class="tw-mt-auto tw-flex tw-items-center tw-gap-1 tw-pt-4 tw-text-[0.82rem] '
                 f'tw-font-semibold {kelas_link} group-hover:tw-underline">Buka {nama_tautan}'
                 f'{ikon("chevron_right", "tw-text-[18px]")}</div>')
    kartu = (
        f'<{tag}{atribut} class="tw-group tw-flex tw-flex-col tw-rounded-[26px] tw-border tw-border-solid {kotak} '
        f'tw-p-5 tw-no-underline tw-transition tw-duration-150 hover:tw-shadow-kartu">'
        f'<div class="tw-flex tw-items-center tw-gap-2.5">'
        f'<span class="tw-flex tw-h-10 tw-w-10 tw-shrink-0 tw-items-center tw-justify-center tw-rounded-full" '
        f'style="background:{latar};color:{warna}">{ikon(ikon_kpi, "tw-text-[21px]")}</span>'
        f'<span class="tw-text-[0.86rem] tw-font-semibold tw-leading-snug {kelas_label}">{label}</span></div>'
        f'<div class="tw-mt-4 tw-text-[clamp(1.45rem,2vw,1.85rem)] tw-font-bold tw-leading-none tw-tracking-tight '
        f'tw-whitespace-nowrap tw-tabular-nums {kelas_nilai}">{nilai}</div>'
        f'<div class="tw-mt-2 tw-text-[0.84rem] tw-leading-normal {kelas_konteks}">{konteks}</div>'
        f'{bawah}</{tag}>')
    if _papan["aktif"]:
        _papan["isi"].append(kartu)
    else:
        html(kartu)


def judul_grafik(judul, temuan_utama="", keterangan=""):
    tm = (f'<div class="tw-mt-1 tw-flex tw-items-start tw-gap-1.5 tw-text-[0.92rem] tw-font-semibold '
          f'tw-leading-snug tw-text-ungu-700">{ikon("lightbulb", "tw-mt-[1px] tw-text-[17px]")}'
          f'<span>{temuan_utama}</span></div>' if temuan_utama else "")
    ket = (f'<div class="tw-mt-1 tw-text-[0.82rem] tw-leading-normal tw-text-tinta-lemah">{keterangan}</div>'
           if keterangan else "")
    html(f'<div><div class="tw-text-[1.02rem] tw-font-bold tw-uppercase tw-tracking-[0.05em] tw-leading-snug '
         f'tw-text-tinta">{judul}</div>'
         f'{tm}{ket}</div>')


def catatan(teks):
    html(f'<div class="tw-flex tw-items-start tw-gap-1.5 tw-text-[0.84rem] tw-leading-normal tw-text-tinta-lemah">'
         f'{ikon("info", "tw-mt-[2px] tw-text-[16px]")}<span>{teks}</span></div>')


def daftar_tindak(item):
    kartu = []
    for it in item:
        link = ""
        if it.get("tautan"):
            link = (f'<a href="{it["tautan"]}" target="_self" class="tw-inline-flex tw-items-center tw-gap-1 '
                    f'tw-text-[0.84rem] tw-font-semibold tw-text-rose-700 tw-no-underline hover:tw-underline">'
                    f'Buka {it["nama_tautan"]}{ikon("chevron_right", "tw-text-[18px]")}</a>')
        kartu.append(
            f'<div class="tw-flex tw-flex-col tw-rounded-[18px] tw-border tw-border-solid tw-border-rose-200 '
            f'tw-bg-rose-50 tw-p-4">'
            f'<div class="tw-flex tw-items-start tw-gap-2 tw-text-[0.98rem] tw-font-bold tw-leading-snug '
            f'tw-text-rose-800">{ikon("priority_high", "tw-mt-[1px] tw-text-[19px]")}<span>{it["judul"]}</span></div>'
            f'<div class="tw-pt-2 tw-text-[0.88rem] tw-leading-relaxed tw-text-tinta">{it["isi"]}</div>'
            f'<div class="tw-mt-3 tw-flex tw-flex-wrap tw-items-center tw-justify-between tw-gap-2 tw-border-0 '
            f'tw-border-t tw-border-solid tw-border-rose-200 tw-pt-3">'
            f'<span class="tw-text-[0.8rem] tw-text-tinta-lemah">Untuk <span class="tw-font-semibold '
            f'tw-text-tinta">{it.get("siapa", "-")}</span></span>{link}</div></div>')
    html(f'<div class="tw-flex tw-flex-col tw-gap-3">{"".join(kartu)}</div>')


def tabel_angka(df, judul="Lihat angka dalam tabel"):
    with st.expander(judul):
        st.dataframe(df, width="stretch")


def daftar_batang(seri, format_nilai, skala_maks=100, warna=None):
    seri = seri.sort_values(ascending=False)
    baris = []
    for nama, nilai in seri.items():
        w = max(0, min(100, nilai / skala_maks * 100))
        c = (warna or WARNA_TAMAN).get(nama, UTAMA)
        baris.append(
            f'<div><div class="tw-flex tw-items-baseline tw-justify-between tw-text-[0.92rem]">'
            f'<span class="tw-text-tinta">{nama}</span>'
            f'<span class="tw-font-bold tw-tabular-nums tw-text-tinta">{format_nilai(nilai)}</span></div>'
            f'<div class="tw-mt-2 tw-h-3 tw-rounded-full tw-bg-ungu-50">'
            f'<div class="tw-h-3 tw-rounded-full" style="width:{w:.1f}%;background:{c}"></div></div></div>')
    skala = (f'<div class="tw-flex tw-justify-between tw-text-[0.74rem] tw-tabular-nums tw-text-tinta-lemah">'
             f'<span>0</span><span>{angka(skala_maks)}</span></div>')
    html(f'<div class="tw-flex tw-flex-col tw-gap-4 tw-pt-2">{"".join(baris)}{skala}</div>')


def chip_taman(daftar):
    isi = "".join(
        f'<span class="tw-inline-flex tw-items-center tw-gap-1.5 tw-text-[0.82rem] tw-text-tinta">'
        f'<span class="tw-h-3 tw-w-3 tw-rounded" style="background:{WARNA_TAMAN.get(x, UTAMA)}"></span>{x}</span>'
        for x in daftar)
    html(f'<div class="tw-flex tw-flex-wrap tw-gap-x-4 tw-gap-y-1">{isi}</div>')


def legenda(item):
    isi = "".join(
        f'<span class="tw-inline-flex tw-items-center tw-gap-1.5 tw-text-[0.82rem] tw-text-tinta">{tanda}{nama}</span>'
        for tanda, nama in item)
    html(f'<div class="tw-flex tw-flex-wrap tw-gap-x-5 tw-gap-y-1">{isi}</div>')


# grafik
def gaya(fig, tinggi=330, x="", y="", legenda=True, sumbu_nilai="y", gelap=False):
    teks, lemah = ("#FFFFFF", "#CFC6E8") if gelap else (TEKS, TEKS_LEMAH)
    fig.update_layout(
        bargap=0.3,
        height=tinggi, margin=dict(l=4, r=12, t=8, b=4),
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Plus Jakarta Sans, Segoe UI, sans-serif", size=13, color=teks), separators=",.",
        showlegend=legenda,
        legend=dict(orientation="h", yanchor="bottom", y=1.0, x=0, title_text="", font=dict(color=teks, size=13)),
        hoverlabel=dict(bgcolor="#FFFFFF", font_size=13, font_family="Plus Jakarta Sans, sans-serif",
                        bordercolor=GARIS),
    )
    sumbu = dict(zeroline=False, automargin=True,
                 linecolor="rgba(255,255,255,.25)" if gelap else "#CFC7E3",
                 gridcolor="rgba(255,255,255,.08)" if gelap else "#EFEBF7",
                 tickfont=dict(color=lemah, size=12.5), title_font=dict(color=teks, size=13))
    fig.update_xaxes(title_text=x, showgrid=(sumbu_nilai == "x"), **sumbu)
    fig.update_yaxes(title_text=y, showgrid=(sumbu_nilai == "y"), **sumbu)
    return fig


def tampil(fig, **kwargs):
    return st.plotly_chart(fig, width="stretch", config={"displaylogo": False}, **kwargs)


def kosong():
    st.info("Tidak ada data untuk kombinasi filter ini. Tambah lagi pilihan pada bilah filter di atas.")


# kartu organisasi
def kartu_organisasi():
    st.sidebar.markdown(
        f'<div class="komponen"><div class="tw-rounded-2xl tw-border tw-border-solid tw-border-white '
        f'tw-bg-white/70 tw-p-4 tw-m-1"><div class="tw-flex tw-items-center tw-gap-3"><img src="app/static/ikon.png" '
        f'alt="" class="tw-h-9 tw-w-9 tw-rounded-xl"><div><div class="tw-text-[0.95rem] tw-font-bold '
        f'tw-leading-tight tw-text-tinta">Vistaland Theme Park</div>'
        f'<div class="tw-text-[0.8rem] tw-leading-snug tw-text-tinta-lemah">Orlando, Florida</div></div></div>'
        f'<div class="tw-mt-3 tw-text-[0.82rem] tw-leading-normal tw-text-tinta">Divisi Business Intelligence</div>'
        f'<div class="tw-text-[0.78rem] tw-leading-normal tw-text-tinta-lemah">Resort dengan 4 taman hiburan '
        f'dan 3 kategori hotel</div></div></div>',
        unsafe_allow_html=True)
