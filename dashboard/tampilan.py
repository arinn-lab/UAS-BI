from contextlib import contextmanager
from pathlib import Path

import pandas as pd
import streamlit as st

FOLDER = Path(__file__).resolve().parent

# warna
UTAMA = "#8A6CD1"
UTAMA_TUA = "#5B3FA0"
UTAMA_MUDA = "#C9B8F2"
PINK = "#E58FB8"
PINK_MUDA = "#F7CFE1"
KONTEKS = "#E7DEF6"
SOROT = "#C0344D"
SOROT_MUDA = "#F2A7B4"
TEKS = "#2E2640"
TEKS_LEMAH = "#6D6484"
GARIS = "#EADFF5"

WARNA_TAMAN = {
    "Vista Kingdom": "#77AADD",
    "Vista Discovery": "#EE8866",
    "Vista Studios": "#44BB99",
    "Vista Wildlands": "#EEDD88",
}
WARNA_KOMPONEN = {"Tiket": UTAMA, "Hotel": PINK, "Add-on": "#F3E3A6"}
TEKS_KOMPONEN = {"Tiket": "#FFFFFF", "Hotel": TEKS, "Add-on": TEKS}
SKALA = [[0, "#FFF4F5"], [0.2, "#FCD7DD"], [0.4, "#F5A9B6"], [0.6, "#E57388"], [0.8, "#C0344D"],
         [1, "#7D1C2F"]]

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
.stApp {{ color: {TEKS};
  background:
    radial-gradient(42rem 34rem at 6% 0%, #E3D3FF 0%, transparent 62%),
    radial-gradient(38rem 30rem at 96% 8%, #FFD6E7 0%, transparent 60%),
    radial-gradient(40rem 32rem at 70% 60%, #EADCFF 0%, transparent 62%),
    radial-gradient(36rem 30rem at 8% 85%, #FFE1EC 0%, transparent 60%),
    #F8F3FC;
  background-attachment: fixed; }}
header[data-testid="stHeader"] {{ background: rgba(255,255,255,.55); backdrop-filter: blur(18px);
      -webkit-backdrop-filter: blur(18px); border-bottom: 1px solid rgba(255,255,255,.8); }}
.block-container {{ padding-top: 6rem; padding-bottom: 5rem; max-width: 1320px; }}
div[data-testid="stMainBlockContainer"] > div > div[data-testid="stVerticalBlock"] {{ gap: 2.2rem; }}
div[data-testid="stHorizontalBlock"] {{ gap: 1.8rem; }}
.stApp a:hover {{ text-decoration: none; }}
*::-webkit-scrollbar {{ width: 8px; height: 8px; }}
*::-webkit-scrollbar-thumb {{ background: {UTAMA_MUDA}; border-radius: 99px; }}
*::-webkit-scrollbar-track {{ background: transparent; }}

/* navigasi atas */
div[data-testid="stTopNavLink"], a[data-testid="stTopNavLink"] {{ border-radius: 999px; }}
header a[aria-current="page"] {{ background: linear-gradient(120deg, {UTAMA} 0%, {PINK} 100%); }}
header a[aria-current="page"] span, header a[aria-current="page"] p {{ color: #FFFFFF !important; }}

/* komponen */
div[data-testid="stMarkdownContainer"]:has(> .komponen) {{ margin-bottom: 0; }}
.ikon {{ font-family: {IKON}; font-weight: normal; font-style: normal; line-height: 1; letter-spacing: normal;
         text-transform: none; white-space: nowrap; direction: ltr; -webkit-font-feature-settings: 'liga';
         font-feature-settings: 'liga'; -webkit-font-smoothing: antialiased; }}
.kaca {{ background: rgba(255,255,255,.58); backdrop-filter: blur(22px) saturate(140%);
         -webkit-backdrop-filter: blur(22px) saturate(140%); border: 1px solid rgba(255,255,255,.85);
         box-shadow: 0 10px 34px -18px rgba(110,70,160,.35); }}
.kartu-kpi {{ transition: transform .18s ease, box-shadow .18s ease; }}
.kartu-kpi:hover {{ transform: translateY(-4px); box-shadow: 0 18px 38px -18px rgba(110,70,160,.5); }}
.tip {{ position: relative; }}
.tip .isi-tip {{ visibility: hidden; opacity: 0; position: absolute; z-index: 30; right: 0; top: calc(100% + 8px);
      width: 15rem; padding: .7rem .85rem; border-radius: 14px; background: {TEKS}; color: #FFFFFF;
      font-size: .8rem; line-height: 1.45; font-weight: 500; text-transform: none; letter-spacing: normal;
      transition: opacity .15s ease; }}
.tip:hover .isi-tip {{ visibility: visible; opacity: 1; }}
.stApp div[data-testid="stButtonGroup"] button {{ border-radius: 999px; background: rgba(255,255,255,.7); }}
.stApp div[data-testid="stButtonGroup"] button[aria-checked="true"] {{
      background: linear-gradient(120deg, {UTAMA} 0%, {PINK} 100%); border-color: transparent; }}
.stApp div[data-testid="stButtonGroup"] button[aria-checked="true"] * {{ color: #FFFFFF !important; }}
.stApp div[data-baseweb="select"] > div, .stApp div[data-baseweb="input"] {{ background: rgba(255,255,255,.75);
      border-radius: 14px; }}
.stApp span[data-baseweb="tag"] {{ background: {UTAMA_MUDA}; }}
.stApp span[data-baseweb="tag"] * {{ color: {UTAMA_TUA} !important; }}

/* bilah filter */
div[class*="st-key-bilah_filter"] {{ position: sticky; top: 4.4rem; z-index: 60;
      background: rgba(255,255,255,.66); backdrop-filter: blur(22px) saturate(140%);
      -webkit-backdrop-filter: blur(22px) saturate(140%); border: 1px solid rgba(255,255,255,.9);
      border-radius: 24px; padding: 14px 26px 10px 26px; box-shadow: 0 12px 30px -20px rgba(110,70,160,.45); }}
div[class*="st-key-bilah_filter"] label p {{ font-weight: 700; color: {TEKS}; font-size: .84rem; }}

/* panel */
div[class*="st-key-panel"] {{ background: rgba(255,255,255,.58); backdrop-filter: blur(22px) saturate(140%);
      -webkit-backdrop-filter: blur(22px) saturate(140%); border: 1px solid rgba(255,255,255,.85);
      border-radius: 28px; padding: 28px 30px 22px 30px; height: 100%; gap: 1rem;
      box-shadow: 0 10px 34px -18px rgba(110,70,160,.35); }}
div[class*="st-key-panelsorot"] {{ background: linear-gradient(135deg, rgba(214,196,255,.62) 0%, rgba(255,214,231,.62) 100%); }}
div[data-testid="stHorizontalBlock"]:has(div[class*="st-key-panel"]) {{ align-items: stretch; }}
div[data-testid="stHorizontalBlock"]:has(div[class*="st-key-panel"]) > div[data-testid="stColumn"] > div[data-testid="stVerticalBlock"],
div[data-testid="stHorizontalBlock"]:has(div[class*="st-key-panel"]) > div[data-testid="stColumn"] > div[data-testid="stVerticalBlock"] > div[data-testid="stLayoutWrapper"] {{
      height: 100%; }}
div[class*="st-key-panel"] div[data-testid="stVerticalBlockBorderWrapper"] {{ border: none; }}

/* tabel */
div[data-testid="stDataFrame"] {{ border: 1px solid {GARIS}; border-radius: 16px; overflow: hidden; }}
div[data-testid="stTable"] table {{ font-size: .88rem; background: rgba(255,255,255,.8); }}
div[data-testid="stTable"] th, div[data-testid="stTable"] td {{ border: 1px solid {GARIS} !important;
      vertical-align: top; color: {TEKS}; }}
div[data-testid="stTable"] thead th {{ background: #F1E9FB; font-weight: 700; }}
div[data-testid="stExpander"] details {{ border-color: rgba(255,255,255,.9); border-radius: 18px;
      background: rgba(255,255,255,.6); }}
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


def panel(sorot=False):
    _urut["panel"] += 1
    return st.container(key=f"{'panelsorot' if sorot else 'panel'}_{_urut['panel']}")


# header halaman
def spanduk(judul, untuk, menjawab, ikon_judul="dashboard"):
    html(
        '<div class="tw-flex tw-flex-wrap tw-items-end tw-justify-between tw-gap-6">'
        '<div class="tw-max-w-3xl">'
        '<div class="tw-inline-flex tw-items-center tw-gap-2 tw-rounded-full tw-bg-white/70 tw-px-3 tw-py-1 '
        f'tw-text-[0.8rem] tw-font-semibold tw-text-ungu-700">{ikon(ikon_judul, "tw-text-[18px]")}'
        'Vistaland Theme Park, Orlando</div>'
        f'<div class="tw-mt-3 tw-text-[2.6rem] tw-font-extrabold tw-leading-[1.1] tw-tracking-tight tw-text-tinta">{judul}</div>'
        f'<div class="tw-mt-3 tw-text-[1rem] tw-leading-relaxed tw-text-tinta-lemah">Untuk '
        f'<span class="tw-font-semibold tw-text-tinta">{untuk}</span>. Menjawab {menjawab}.</div></div></div>')


@contextmanager
def bilah_filter(info, lebar):
    with st.container(key="bilah_filter"):
        kolom = st.columns(list(lebar) + [1.25], gap="large", vertical_alignment="bottom")
        diperbarui = waktu_orlando(info.get("mart_diperbarui"))
        ekstra = (f'<div class="tw-text-[0.78rem] tw-leading-snug tw-text-rose-700">{info.get("catatan")}</div>'
                  if info.get("catatan") else "")
        with kolom[-1]:
            html('<div class="tw-flex tw-items-start tw-gap-2 tw-pb-2 tw-text-[0.8rem] tw-leading-snug tw-text-tinta-lemah">'
                 f'{ikon("history", "tw-text-[20px] tw-text-ungu-700")}<div>Data diperbarui<br>'
                 f'<span class="tw-font-semibold tw-text-tinta">{diperbarui}</span>{ekstra}</div></div>')
        yield kolom[:-1]


def subjudul(teks, ikon_judul=None):
    ik = (f'<span class="tw-flex tw-h-9 tw-w-9 tw-items-center tw-justify-center tw-rounded-full '
          f'tw-bg-white/80 tw-text-ungu-700">{ikon(ikon_judul, "tw-text-[20px]")}</span>') if ikon_judul else ""
    html(f'<div class="tw-flex tw-items-center tw-gap-3 tw-text-[1.15rem] tw-font-extrabold tw-uppercase '
         f'tw-tracking-[0.06em] tw-text-tinta">{ik}<span>{teks}</span></div>')


_papan = {"aktif": False, "isi": [], "kolom": 4}


@contextmanager
def papan(kolom=4):
    _papan["aktif"], _papan["isi"], _papan["kolom"] = True, [], kolom
    try:
        yield
    finally:
        _papan["aktif"] = False
        isi = _papan["isi"]
        if isi:
            grid = {4: "lg:tw-grid-cols-4", 5: "lg:tw-grid-cols-5"}.get(kolom, "lg:tw-grid-cols-4")
            html(f'<div class="tw-grid tw-grid-cols-1 sm:tw-grid-cols-2 {grid} tw-auto-rows-fr tw-gap-6">'
                 f'{"".join(isi)}</div>')


# kartu kpi
def mini_batang(nilai, label, warna_akhir=None):
    if not nilai:
        return ""
    maks = max(nilai) or 1
    w, gap, tinggi = 12, 6, 40
    lebar = len(nilai) * (w + gap) - gap
    batang = []
    for i, v in enumerate(nilai):
        h = max(4, v / maks * tinggi)
        akhir = i == len(nilai) - 1
        warna = (warna_akhir or UTAMA) if akhir else KONTEKS
        batang.append(f'<rect x="{i * (w + gap)}" y="{tinggi - h:.1f}" width="{w}" height="{h:.1f}" rx="5" '
                      f'fill="{warna}"><title>{label[i]}</title></rect>')
    teks = (f'<text x="0" y="{tinggi + 14}" font-size="10" fill="{TEKS_LEMAH}">{label[0]}</text>'
            f'<text x="{lebar}" y="{tinggi + 14}" text-anchor="end" font-size="10" fill="{TEKS_LEMAH}">{label[-1]}</text>')
    return (f'<svg width="{lebar}" height="{tinggi + 18}" viewBox="0 0 {lebar} {tinggi + 18}" aria-hidden="true" '
            f'class="tw-shrink-0">{"".join(batang)}{teks}</svg>')


def tiket(label, nilai, konteks="", sorot=False, tautan=None, nama_tautan="", ikon_kpi="insights",
          definisi="", pesan_sorot="Perlu perhatian.", mini=None, mini_label=None):
    if sorot:
        latar = "tw-bg-rose-50/80"
        kelas_nilai = "tw-text-rose-700"
        lingkar = f"background:{SOROT};color:#FFFFFF"
        konteks = (f'<span class="tw-inline-flex tw-items-center tw-gap-1 tw-font-bold tw-text-rose-700">'
                   f'{ikon("warning", "tw-text-[16px]")}{pesan_sorot}</span> {konteks}')
    else:
        latar = ""
        kelas_nilai = "tw-text-tinta"
        lingkar = f"background:linear-gradient(135deg,{UTAMA} 0%,{PINK} 100%);color:#FFFFFF"
    tip = (f'<span class="tip tw-flex tw-h-7 tw-w-7 tw-shrink-0 tw-cursor-help tw-items-center '
           f'tw-justify-center tw-rounded-full tw-bg-white/80 tw-text-ungu-700">{ikon("info", "tw-text-[17px]")}'
           f'<span class="isi-tip">{definisi}</span></span>') if definisi else ""
    bawah = ""
    tag, atribut = "div", ""
    if tautan:
        tag = "a"
        atribut = f' href="{tautan}" target="_self" title="Buka halaman {nama_tautan}"'
        bawah = (f'<div class="tw-mt-4 tw-flex tw-items-center tw-gap-1 tw-border-0 tw-border-t tw-border-solid '
                 f'tw-border-white tw-pt-3 tw-text-[0.82rem] tw-font-bold tw-text-ungu-700 group-hover:tw-underline">'
                 f'Buka {nama_tautan}{ikon("arrow_forward", "tw-text-[17px]")}</div>')
    grafik = (f'<div class="tw-mt-4">{mini_batang(mini, mini_label or [""] * len(mini), SOROT if sorot else None)}</div>'
              if mini else "")
    kartu = (
        f'<{tag}{atribut} class="kaca kartu-kpi tw-group tw-flex tw-h-full tw-flex-col tw-rounded-[26px] {latar} '
        f'tw-p-6 tw-no-underline">'
        f'<div class="tw-flex tw-items-center tw-justify-between tw-gap-3">'
        f'<span class="tw-flex tw-h-11 tw-w-11 tw-shrink-0 tw-items-center tw-justify-center tw-rounded-2xl" '
        f'style="{lingkar}">{ikon(ikon_kpi, "tw-text-[22px]")}</span>{tip}</div>'
        f'<div class="tw-mt-4 tw-min-h-[2.6em] tw-text-[0.92rem] tw-font-bold tw-leading-snug tw-text-tinta">{label}</div>'
        f'<div class="tw-mt-2 tw-text-[clamp(1.55rem,2.1vw,2.05rem)] tw-font-extrabold tw-leading-none tw-tracking-tight '
        f'tw-whitespace-nowrap tw-tabular-nums {kelas_nilai}">{nilai}</div>'
        f'<div class="tw-mt-2 tw-text-[0.86rem] tw-leading-normal tw-text-tinta-lemah">{konteks}</div>'
        f'{grafik}<div class="tw-mt-auto">{bawah}</div></{tag}>')
    if _papan["aktif"]:
        _papan["isi"].append(kartu)
    else:
        html(kartu)


def judul_grafik(judul, temuan_utama="", keterangan=""):
    tm = (f'<div class="tw-mt-2 tw-inline-flex tw-items-start tw-gap-1.5 tw-rounded-2xl tw-bg-white/70 tw-px-3 '
          f'tw-py-1.5 tw-text-[0.9rem] tw-font-semibold tw-leading-snug tw-text-ungu-700">'
          f'{ikon("auto_awesome", "tw-mt-[1px] tw-text-[17px]")}<span>{temuan_utama}</span></div>'
          if temuan_utama else "")
    ket = (f'<div class="tw-mt-2 tw-text-[0.84rem] tw-leading-relaxed tw-text-tinta-lemah">{keterangan}</div>'
           if keterangan else "")
    html(f'<div><div class="tw-text-[1rem] tw-font-extrabold tw-uppercase tw-tracking-[0.06em] tw-leading-snug '
         f'tw-text-tinta">{judul}</div>{tm}{ket}</div>')


def catatan(teks):
    html(f'<div class="tw-flex tw-items-start tw-gap-2 tw-text-[0.84rem] tw-leading-relaxed tw-text-tinta-lemah">'
         f'{ikon("info", "tw-mt-[2px] tw-text-[17px]")}<span>{teks}</span></div>')


def kartu_tindak(it):
    link = ""
    if it.get("tautan"):
        link = (f'<a href="{it["tautan"]}" target="_self" class="tw-inline-flex tw-items-center tw-gap-1 '
                f'tw-rounded-full tw-bg-white tw-px-3 tw-py-1 tw-text-[0.8rem] tw-font-bold tw-text-rose-700 '
                f'tw-no-underline hover:tw-bg-rose-100">Buka {it["nama_tautan"]}{ikon("arrow_forward", "tw-text-[16px]")}</a>')
    html(f'<div class="kartu-kpi tw-flex tw-flex-col tw-rounded-[22px] tw-border tw-border-solid tw-border-rose-200 '
         f'tw-bg-rose-50/90 tw-p-5">'
         f'<div class="tw-flex tw-items-start tw-gap-2 tw-text-[0.98rem] tw-font-bold tw-leading-snug '
         f'tw-text-rose-800">{ikon("error", "tw-mt-[1px] tw-text-[20px]")}<span>{it["judul"]}</span></div>'
         f'<div class="tw-pt-2 tw-text-[0.88rem] tw-leading-relaxed tw-text-tinta">{it["isi"]}</div>'
         f'<div class="tw-mt-4 tw-flex tw-flex-wrap tw-items-center tw-justify-between tw-gap-2">'
         f'<span class="tw-text-[0.8rem] tw-text-tinta-lemah">Untuk <span class="tw-font-semibold '
         f'tw-text-tinta">{it.get("siapa", "-")}</span></span>{link}</div></div>')


def tabel_angka(df, judul="Lihat angka dalam tabel"):
    with st.expander(judul, icon=":material/table_view:"):
        st.dataframe(df, width="stretch", height=260)


def legenda(item):
    isi = "".join(
        f'<span class="tw-inline-flex tw-items-center tw-gap-1.5 tw-text-[0.82rem] tw-text-tinta">{tanda}{nama}</span>'
        for tanda, nama in item)
    html(f'<div class="tw-flex tw-flex-wrap tw-gap-x-5 tw-gap-y-1">{isi}</div>')


def kotak_warna(warna, bentuk="tw-h-3 tw-w-3 tw-rounded"):
    return f'<span class="{bentuk}" style="background:{warna}"></span>'


# grafik
def gaya(fig, tinggi=340, x="", y="", legenda=True, sumbu_nilai="y"):
    fig.update_layout(
        bargap=0.35,
        height=tinggi, margin=dict(l=6, r=16, t=10, b=6),
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Plus Jakarta Sans, Segoe UI, sans-serif", size=13, color=TEKS), separators=",.",
        showlegend=legenda,
        legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0, title_text="", font=dict(color=TEKS, size=13),
                    itemclick="toggle", itemdoubleclick="toggleothers"),
        hoverlabel=dict(bgcolor="#FFFFFF", font_size=13, font_family="Plus Jakarta Sans, sans-serif",
                        bordercolor=UTAMA_MUDA),
        dragmode=False,
    )
    sumbu = dict(zeroline=False, automargin=True, linecolor="#D9CCEB", gridcolor="rgba(160,130,200,.16)",
                 tickfont=dict(color=TEKS_LEMAH, size=12.5), title_font=dict(color=TEKS, size=13))
    fig.update_xaxes(title_text=x, showgrid=(sumbu_nilai == "x"), **sumbu)
    fig.update_yaxes(title_text=y, showgrid=(sumbu_nilai == "y"), **sumbu)
    return fig


def tampil(fig, **kwargs):
    return st.plotly_chart(fig, width="stretch",
                           config={"displaylogo": False, "modeBarButtonsToRemove": ["select2d", "lasso2d"]},
                           **kwargs)


def kosong():
    st.info("Tidak ada data untuk kombinasi filter ini. Tambah lagi pilihan pada bilah filter di atas.",
            icon=":material/filter_alt_off:")


# kaki halaman
def kaki():
    html('<div class="kaca tw-mt-2 tw-flex tw-flex-wrap tw-items-center tw-justify-between tw-gap-4 tw-rounded-[24px] '
         'tw-px-7 tw-py-5"><div class="tw-flex tw-items-center tw-gap-3"><img src="app/static/ikon.png" alt="" '
         'class="tw-h-10 tw-w-10 tw-rounded-xl"><div><div class="tw-text-[0.95rem] tw-font-bold tw-text-tinta">'
         'Vistaland Theme Park</div><div class="tw-text-[0.8rem] tw-text-tinta-lemah">Divisi Business Intelligence, '
         'Orlando, Florida</div></div></div><div class="tw-text-[0.8rem] tw-text-tinta-lemah">Resort dengan 4 taman '
         'hiburan dan 3 kategori hotel</div></div>')
