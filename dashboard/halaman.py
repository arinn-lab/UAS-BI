import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

import tampilan as t

# kamus kpi
KAMUS_ID = [
    ("Total Revenue", "Jumlah seluruh pendapatan booking", "SUM(total_revenue)", "v_sales_revenue",
     "Ringkasan Eksekutif, Penjualan & Pendapatan"),
    ("Average Revenue per Booking", "Pendapatan rata-rata satu booking", "SUM(total_revenue) / COUNT(booking_id)",
     "v_sales_revenue", "Penjualan & Pendapatan"),
    ("Revenue Mix", "Porsi tiket, hotel, dan add-on terhadap total pendapatan",
     "SUM(komponen) / SUM(total_revenue) x 100", "v_sales_revenue", "Ringkasan Eksekutif, Penjualan & Pendapatan"),
    ("Revenue per Tamu", "Pendapatan dibagi jumlah tamu", "SUM(total_revenue) / SUM(total_guests)",
     "v_sales_revenue", "Penjualan & Pendapatan"),
    ("Promo Validity Rate", "Booking berpromo yang memenuhi aturan dibagi seluruh booking berpromo",
     "SUM(promo_valid_flag) / COUNT(booking berpromo) x 100", "v_sales_revenue",
     "Ringkasan Eksekutif, Validitas Promo"),
    ("Average Crowd Level", "Rata-rata indeks kepadatan harian (0 sampai 100)", "AVG(crowd_level_pct)",
     "v_park_operations", "Ringkasan Eksekutif, Kepadatan & Operasional"),
    ("Rainy-Day Crowd Difference", "Selisih kepadatan hari hujan dan tidak hujan",
     "AVG(kepadatan | hujan) - AVG(kepadatan | tidak hujan)", "v_park_operations", "Kepadatan & Operasional"),
    ("Operating Minutes", "Rata-rata lama taman buka per hari, tanpa data hasil imputasi",
     "AVG(operating_minutes_observed)", "v_park_operations", "Kepadatan & Operasional"),
    ("Average Wait Time", "Rata-rata waktu tunggu tahunan wahana", "AVG(avg_wait_minutes)", "v_wait_time",
     "Ringkasan Eksekutif, Waktu Tunggu Wahana"),
    ("Max Wait Time", "Waktu tunggu maksimum tertinggi", "MAX(max_wait_minutes)", "v_wait_time",
     "Waktu Tunggu Wahana"),
]

KAMUS_EN = [
    ("Total Revenue", "Sum of all booking revenue", "SUM(total_revenue)", "v_sales_revenue",
     "Executive Summary, Sales & Revenue"),
    ("Average Revenue per Booking", "Average revenue per booking", "SUM(total_revenue) / COUNT(booking_id)",
     "v_sales_revenue", "Sales & Revenue"),
    ("Revenue Mix", "Share of ticket, hotel, and add-on out of total revenue",
     "SUM(component) / SUM(total_revenue) x 100", "v_sales_revenue", "Executive Summary, Sales & Revenue"),
    ("Revenue per Tamu", "Total revenue divided by total guests", "SUM(total_revenue) / SUM(total_guests)",
     "v_sales_revenue", "Sales & Revenue"),
    ("Promo Validity Rate", "Valid promotional bookings divided by all promotional bookings",
     "SUM(promo_valid_flag) / COUNT(promo bookings) x 100", "v_sales_revenue",
     "Executive Summary, Promo Validity"),
    ("Average Crowd Level", "Average daily crowd index (0 to 100)", "AVG(crowd_level_pct)",
     "v_park_operations", "Executive Summary, Crowd & Operations"),
    ("Rainy-Day Crowd Difference", "Difference in average crowd between rainy and non-rainy days",
     "AVG(crowd | rainy) - AVG(crowd | dry)", "v_park_operations", "Crowd & Operations"),
    ("Operating Minutes", "Average daily park operating hours, excluding imputed values",
     "AVG(operating_minutes_observed)", "v_park_operations", "Crowd & Operations"),
    ("Average Wait Time", "Average annual ride wait time", "AVG(avg_wait_minutes)", "v_wait_time",
     "Executive Summary, Ride Wait Times"),
    ("Max Wait Time", "Highest maximum ride wait time", "MAX(max_wait_minutes)", "v_wait_time",
     "Ride Wait Times"),
]


def kamus_aktif():
    return KAMUS_EN if t.bahasa() == "en" else KAMUS_ID


def definisi(kunci):
    lbl = t.tr("Cara hitung", "Formula")
    for k in kamus_aktif():
        if k[0] == kunci:
            return f"{k[1]}. {lbl}: {k[2]}."
    return ""


# filter
def filter_tahun(wadah, key, tahun, boleh_semua=True, default=None):
    pilihan = (["Semua"] if boleh_semua else []) + [str(x) for x in tahun]
    simpan = st.session_state.get(f"{key}_val")
    awal = simpan if simpan in pilihan else (default or pilihan[0])
    nilai = wadah.selectbox(
        t.tr("Tahun", "Year"), pilihan, index=pilihan.index(awal), key=f"{key}_{t.bahasa()}",
        label_visibility="collapsed",
        format_func=lambda x: t.tr("Semua tahun", "All years") if x == "Semua" else f"{t.tr('Tahun', 'Year')} {x}")
    st.session_state[f"{key}_val"] = nilai
    return None if nilai == "Semua" else int(nilai)


def saring_tahun(df, kolom, th):
    return df if th is None else df[df[kolom] == th]


# pembantu
def titik(key, sumbu="y"):
    ev = st.session_state.get(key)
    try:
        pts = ev["selection"]["points"]
    except (TypeError, KeyError):
        return None
    return pts[0].get(sumbu) if pts else None


def titik_xy(key):
    ev = st.session_state.get(key)
    try:
        pts = ev["selection"]["points"]
    except (TypeError, KeyError):
        return None
    if not pts:
        return None
    return pts[0].get("y"), pts[0].get("x")


def bar_urut(df, kat, nilai, sorot_atas=True, teks=None, tinggi=None, warna_sorot=None):
    df = df.sort_values(nilai, ascending=True)
    warna = [t.KONTEKS] * len(df)
    if sorot_atas and len(df):
        warna[-1] = warna_sorot or t.UTAMA
    fig = go.Figure(go.Bar(x=df[nilai], y=df[kat], orientation="h", marker_color=warna,
                           marker_cornerradius=8, text=teks if teks is not None else None,
                           textposition="outside", cliponaxis=False))
    fig.update_traces(hovertemplate="%{y}: %{x:,.0f}<extra></extra>", textfont_color=t.TEKS)
    fig = t.gaya(fig, tinggi or max(240, 40 * len(df) + 70), legenda=False, sumbu_nilai="x")
    if len(df) and teks is not None:
        fig.update_xaxes(range=[0, df[nilai].max() * 1.38])
    return fig


def catatan_laba():
    return t.tr(
        "Data hanya mencatat pendapatan. Biaya operasional tidak tersedia, jadi laba atau rugi tidak "
        "bisa dihitung. Naik atau turunnya pendapatan dibandingkan dengan periode yang sama tahun sebelumnya.",
        "Data records revenue only. Operating costs are unavailable, so profit or loss cannot be calculated. "
        "Revenue change is compared against the same months in the previous year.",
    )


def pertumbuhan(df, th):
    tahun = sorted(df["arrival_year"].unique())
    akhir = th if th is not None else tahun[-1]
    if akhir - 1 not in tahun:
        return (t.tr("Belum ada tahun sebelumnya untuk dibandingkan", "No prior year for comparison"), False)
    bln = lambda y: set(df.loc[df["arrival_year"] == y, "arrival_date"].dt.month)
    sama = sorted(bln(akhir) & bln(akhir - 1))
    if not sama:
        return (t.tr("Belum ada periode yang bisa dibandingkan", "No overlapping period to compare"), False)
    ini = df[(df["arrival_year"] == akhir) & df["arrival_date"].dt.month.isin(sama)]["total_revenue"].sum()
    lalu = df[(df["arrival_year"] == akhir - 1) & df["arrival_date"].dt.month.isin(sama)]["total_revenue"].sum()
    pct = (ini - lalu) / lalu * 100
    bl = t.bulan_list()
    rentang = f"{bl[sama[0] - 1]} {t.tr('sampai', 'to')} {bl[sama[-1] - 1]}"
    arah = t.tr("naik", "up") if pct >= 0 else t.tr("turun", "down")
    dari = t.tr("dari", "vs")
    return (f"{rentang} {akhir} {arah} {t.angka(abs(pct), 1)}% {dari} {akhir - 1}", pct < 0)


def teratas(seri):
    puncak = seri.max()
    nama = [str(x) for x in seri[seri == puncak].index]
    return t.tr(" dan ", " and ").join(nama)


# ringkasan eksekutif
def _pilih_taman_grafik():
    nilai = titik("rk_grafik_taman", "y")
    if nilai:
        st.session_state["rk_pilih"] = nilai


def _pilih_taman_tabel(daftar):
    ev = st.session_state.get("rk_tabel_taman")
    baris = ev.selection.rows if ev and ev.selection else []
    if baris:
        st.session_state["rk_pilih"] = daftar[baris[0]]


def ringkasan(d, info):
    t.atur_aksen("ringkasan")
    sales, ops, wait = d["sales"], d["ops"], d["wait"]
    with t.bar_atas(t.tr("Ringkasan Eksekutif", "Executive Summary"), info, filter_lain=False) as (tengah, _):
        th = filter_tahun(tengah, "rk_tahun", sorted(sales["arrival_year"].unique()))
    s = saring_tahun(sales, "arrival_year", th)
    o = saring_tahun(ops, "year", th)
    w = saring_tahun(wait, "year", th)
    if s.empty or o.empty:
        t.kosong()
        return

    total = s["total_revenue"].sum()
    promo = s[s["promotion"] != "Tanpa Promo"]
    pvr = promo["promo_valid_flag"].mean() * 100 if len(promo) else None
    tinjau = int((promo["promo_valid_flag"] == 0).sum())
    crowd_taman = o.groupby("park_name")["crowd_level_pct"].mean()
    mix_tiket = s["ticket_revenue"].sum() / total * 100
    mix_hotel = s["hotel_revenue"].sum() / total * 100
    mix_addon = s["addon_revenue"].sum() / total * 100
    bln = (s.assign(bulan=s["arrival_date"].dt.to_period("M").dt.to_timestamp())
            .groupby("bulan").agg(revenue=("total_revenue", "sum"), booking=("booking_id", "count")).reset_index())
    puncak_rev = bln.loc[bln["revenue"].idxmax()]
    sat = t.tr("menit", "min")

    t.ringkasan_atas(
        t.tr("Bagaimana kondisi Vistaland,", "How is Vistaland performing,"),
        t.tr("dan apa yang perlu ditindaklanjuti?", "and what needs follow-up?"),
        t.tr(
            f"Pendapatan tertinggi pada {t.label_bulan(puncak_rev['bulan'])}. {crowd_taman.idxmax()} paling padat, "
            f"dan promo Florida Resident paling banyak dipakai tidak sesuai aturan.",
            f"Peak revenue in {t.label_bulan(puncak_rev['bulan'])}. {crowd_taman.idxmax()} is the busiest park, "
            f"and Florida Resident promo has the most rule violations.",
        ),
        chip=[pertumbuhan(sales, th)],
        catatan=catatan_laba())

    with t.papan():
        t.tiket("Total Revenue", t.uang_ringkas(total),
                f"{t.tr('Dari', 'From')} {t.angka(len(s))} {t.tr('booking.', 'bookings.')}",
                tautan="penjualan", nama_tautan=t.tr("Penjualan", "Sales"),
                ikon_kpi="payments", definisi=definisi("Total Revenue"))
        t.tiket_donut("Revenue Mix (tiket)", mix_tiket, mix_hotel, mix_addon,
                      tautan="penjualan", nama_tautan=t.tr("Penjualan", "Sales"),
                      definisi=definisi("Revenue Mix"),
                      val_tiket=s["ticket_revenue"].sum(), val_hotel=s["hotel_revenue"].sum(),
                      val_addon=s["addon_revenue"].sum())
        t.tiket("Promo Validity Rate", t.persen(pvr),
                f"{t.angka(tinjau)} {t.tr('booking perlu ditinjau.', 'bookings to review.')}",
                sorot=pvr is not None and pvr < 90, tautan="promo",
                nama_tautan=t.tr("Validitas Promo", "Promo Validity"),
                ikon_kpi="sell", definisi=definisi("Promo Validity Rate"),
                pesan_sorot=t.tr("Di bawah 90%.", "Below 90%."))
        t.tiket("Average Crowd Level", t.persen(o["crowd_level_pct"].mean()),
                f"{t.tr('Terpadat', 'Busiest')} {crowd_taman.idxmax()}.",
                tautan="crowd", nama_tautan=t.tr("Kepadatan", "Crowd"),
                ikon_kpi="groups", definisi=definisi("Average Crowd Level"))
        if w.empty:
            t.tiket("Average Wait Time", "-", t.tr("Tidak ada data.", "No data."), ikon_kpi="schedule")
        else:
            lama = w.loc[w["avg_wait_minutes"].idxmax()]
            t.tiket("Average Wait Time", f"{t.angka(w['avg_wait_minutes'].mean())} {sat}",
                    f"{t.tr('Wahana terlama', 'Longest ride')} {t.angka(lama['avg_wait_minutes'])} {sat}.",
                    tautan="waktu-tunggu", nama_tautan=t.tr("Waktu Tunggu", "Wait Times"),
                    ikon_kpi="schedule", definisi=definisi("Average Wait Time"))

    with t.bagian(t.tr("Bagaimana tren penjualan dari bulan ke bulan?", "How do sales trend month by month?")):
        tab1, tab2 = st.tabs([t.tr("Pendapatan", "Revenue"), t.tr("Jumlah booking", "Bookings")])
        for tab, kolom in [(tab1, "revenue"), (tab2, "booking")]:
            with tab:
                g, teks = t.isi_bagian(True)
                puncak = bln.loc[bln[kolom].idxmax()]
                nilai = bln[kolom] / (1e6 if kolom == "revenue" else 1)
                with g:
                    warna = [t.UTAMA if b == puncak["bulan"] else t.KONTEKS for b in bln["bulan"]]
                    fig = go.Figure(go.Bar(
                        x=bln["bulan"], y=nilai, marker_color=warna, marker_cornerradius=5,
                        customdata=[[t.label_bulan(b),
                                     t.uang(r) if kolom == "revenue" else f"{t.angka(r)} {t.tr('booking', 'bookings')}"]
                                    for b, r in zip(bln["bulan"], bln[kolom])],
                        hovertemplate="%{customdata[0]}: %{customdata[1]}<extra></extra>"))
                    fig = t.gaya(fig, 320,
                                 y=t.tr("Pendapatan (juta USD)", "Revenue (USD M)") if kolom == "revenue"
                                 else t.tr("Jumlah booking", "Bookings"), legenda=False)
                    fig.update_xaxes(tickvals=bln["bulan"], ticktext=t.sumbu_bulan(bln["bulan"]))
                    t.tampil(fig)
                with teks:
                    if kolom == "revenue":
                        t.temuan(f"{t.tr('Puncak pada', 'Peak in')} {t.label_bulan(puncak['bulan'])}, "
                                 f"{t.uang(puncak['revenue'])}")
                    else:
                        t.temuan(f"{t.tr('Puncak pada', 'Peak in')} {t.label_bulan(puncak['bulan'])}, "
                                 f"{t.angka(puncak['booking'])} {t.tr('booking', 'bookings')}")
                    t.catatan(t.tr("Batang ungu adalah bulan tertinggi. Arahkan kursor ke batang untuk melihat angka "
                                   "tiap bulan. Bulan yang dipakai adalah bulan kedatangan tamu.",
                                   "Purple bar shows the peak month. Hover over bars for exact values based on arrival date."))

    item = []
    fr = s[s["promotion"] == "Florida Resident"]
    fr_bad = fr[fr["promo_valid_flag"] == 0]
    if len(fr):
        item.append(dict(
            judul=t.tr("Promo Florida Resident dipakai tamu luar Florida",
                       "Florida Resident promo used by out-of-state guests"),
            isi=t.tr(
                f"{t.angka(len(fr_bad))} dari {t.angka(len(fr))} booking promo ini berasal dari tamu di luar "
                f"Florida, dengan pendapatan {t.uang(fr_bad['total_revenue'].sum())}.",
                f"{t.angka(len(fr_bad))} of {t.angka(len(fr))} promo bookings came from outside Florida, "
                f"totaling {t.uang(fr_bad['total_revenue'].sum())}.",
            ),
            negatif=len(fr_bad) > 0,
            siapa=t.tr("Tim Manajemen Pendapatan & Pemasaran", "Revenue Management & Marketing"),
            tautan="promo", nama_tautan=t.tr("Validitas Promo", "Promo Validity")))
    cb = o.groupby(o["full_date"].dt.month)["crowd_level_pct"].mean()
    bl = t.bulan_list()
    item.append(dict(
        judul=t.tr(f"Kepadatan memuncak di bulan {bl[cb.idxmax() - 1]}",
                   f"Crowd peaks in {bl[cb.idxmax() - 1]}"),
        isi=t.tr(
            f"Rata-rata kepadatan tertinggi pada bulan {bl[cb.idxmax() - 1]} ({t.persen(cb.max())}) dan "
            f"terendah pada bulan {bl[cb.idxmin() - 1]} ({t.persen(cb.min())}). Bisa dipakai untuk "
            f"menyusun jadwal staf.",
            f"Average crowd peaks in {bl[cb.idxmax() - 1]} ({t.persen(cb.max())}) and is lowest in "
            f"{bl[cb.idxmin() - 1]} ({t.persen(cb.min())}). Useful for staff scheduling.",
        ),
        negatif=False,
        siapa=t.tr("Tim Operasional Taman", "Park Operations"),
        tautan="crowd", nama_tautan=t.tr("Kepadatan", "Crowd")))
    if not w.empty:
        n60 = int((w["avg_wait_minutes"] >= 60).sum())
        item.append(dict(
            judul=t.tr(f"{n60} wahana antre 60 menit atau lebih",
                       f"{n60} rides wait 60 minutes or more"),
            isi=t.tr("Wahana dengan rata-rata tunggu 60 menit atau lebih jadi prioritas pengaturan antrean.",
                     "Rides averaging 60+ minutes are top priorities for queue management."),
            negatif=n60 > 0,
            siapa=t.tr("Tim Pengalaman Pengunjung", "Guest Experience"),
            tautan="waktu-tunggu", nama_tautan=t.tr("Waktu Tunggu", "Wait Times")))
    with t.bagian(t.tr("Apa yang perlu ditindaklanjuti?", "What needs follow-up?"),
                  t.tr("Klik tautan di setiap kartu untuk membuka rinciannya.",
                       "Click the link on each card to open details.")):
        t.daftar_tindak(item)

    tabel = tabel_taman(o, w)
    kol_taman = t.tr("Taman", "Park")
    daftar = tabel[kol_taman].tolist()
    if st.session_state.get("rk_pilih") not in daftar:
        st.session_state["rk_pilih"] = daftar[0]
    with t.bagian(t.tr("Bagaimana kondisi tiap taman?", "How is each park performing?"),
                  t.tr("Klik batang taman atau baris tabel untuk mengganti taman yang dirinci.",
                       "Click a park bar or table row to switch the detailed park view.")):
        tab1, tab2 = st.tabs([t.tr("Kepadatan per taman", "Crowd by park"),
                              t.tr("Tabel ringkasan", "Summary table")])
        with tab1:
            teks, g = t.isi_bagian(False)
            pilih = st.session_state["rk_pilih"]
            with g:
                ct = crowd_taman.sort_values()
                fig = go.Figure(go.Bar(
                    x=ct.values, y=ct.index, orientation="h", marker_cornerradius=8,
                    marker_color=[t.UTAMA if k == pilih else t.KONTEKS for k in ct.index],
                    text=[t.persen(v) for v in ct.values], textposition="outside", cliponaxis=False,
                    textfont_color=t.TEKS,
                    hovertemplate=f"%{{y}}: %{{x:.1f}}%<br>{t.tr('Klik untuk merinci', 'Click for details')}<extra></extra>"))
                fig = t.gaya(fig, 300, x=t.tr("Rata-rata kepadatan (%)", "Average crowd (%)"),
                             legenda=False, sumbu_nilai="x")
                fig.update_xaxes(range=[0, 100])
                t.tampil(fig, key="rk_grafik_taman", on_select=_pilih_taman_grafik, selection_mode="points")
            with teks:
                t.temuan(f"{teratas(crowd_taman.round(1))} {t.tr('paling padat', 'is the busiest')}")
                t.catatan(t.tr(
                    f"Batang ungu adalah taman yang sedang dirinci ({pilih}). Rata-rata semua taman "
                    f"{t.persen(o['crowd_level_pct'].mean())}. Skala tetap 0 sampai 100.",
                    f"Purple bar shows the selected park ({pilih}). Overall average is "
                    f"{t.persen(o['crowd_level_pct'].mean())}. Fixed scale 0 to 100.",
                ))
        with tab2:
            kol_kpd = t.tr("Rata-rata kepadatan", "Avg crowd")
            kol_lama = t.tr("Antrean rata-rata terlama", "Longest avg wait ride")
            st.dataframe(
                tabel.drop(columns=["crowd_angka"]), hide_index=True, width="stretch",
                on_select=lambda: _pilih_taman_tabel(daftar), selection_mode="single-row", key="rk_tabel_taman",
                column_config={
                    kol_kpd: st.column_config.ProgressColumn(t.tr("Kepadatan", "Crowd"), min_value=0, max_value=100,
                                                             format="%.1f%%"),
                    kol_lama: st.column_config.TextColumn(t.tr("Wahana antrean terlama", "Longest wait ride")),
                })
            t.catatan(t.tr("Selisih hujan adalah rata-rata kepadatan hari hujan dikurangi hari tidak hujan, bukan bukti "
                           "sebab-akibat. Klik judul kolom untuk mengurutkan.",
                           "Rain difference is rainy-day minus dry-day average crowd, not proof of causation. "
                           "Click column headers to sort."))
        rincian_taman(st.session_state["rk_pilih"], o, w)


def tabel_taman(o, w):
    kepadatan = o.groupby("park_name")["crowd_level_pct"].mean().sort_values(ascending=False)
    baris = []
    sat_jam = t.tr("jam", "hrs")
    sat_mnt = t.tr("menit", "min")
    for taman, nilai in kepadatan.items():
        ot = o[o["park_name"] == taman]
        per_bln = ot.groupby(ot["full_date"].dt.to_period("M"))["crowd_level_pct"].mean()
        hujan = ot.loc[ot["is_rainy"], "crowd_level_pct"].mean() - ot.loc[~ot["is_rainy"], "crowd_level_pct"].mean()
        wt = w[w["park_name"] == taman]
        lama = "-" if wt.empty else wt.loc[wt["avg_wait_minutes"].idxmax(), "ride_name"]
        baris.append({
            t.tr("Taman", "Park"): taman,
            t.tr("Rata-rata kepadatan", "Avg crowd"): round(nilai, 1),
            "crowd_angka": nilai,
            t.tr("Bulan terpadat", "Busiest month"): t.label_bulan(per_bln.idxmax().to_timestamp()),
            t.tr("Selisih saat hujan", "Rain difference"): t.poin(hujan),
            t.tr("Jam buka per hari", "Hours per day"): f"{t.angka(ot['operating_minutes_observed'].mean() / 60, 1)} {sat_jam}",
            t.tr("Rata-rata tunggu", "Avg wait"): "-" if wt.empty else f"{t.angka(wt['avg_wait_minutes'].mean())} {sat_mnt}",
            t.tr("Antrean rata-rata terlama", "Longest avg wait ride"): lama,
        })
    return pd.DataFrame(baris)


def rincian_taman(taman, o, w):
    ot = o[o["park_name"] == taman]
    wt = w[w["park_name"] == taman]
    t.html(f'<div class="tw-mt-2 tw-flex tw-items-center tw-gap-2 tw-text-[1rem] tw-font-bold tw-text-tinta">'
           f'{t.tr("Rincian", "Details")} <span class="tw-rounded-full tw-bg-ungu-50 tw-px-3 tw-py-0.5 '
           f'tw-text-ungu-700">{taman}</span></div>')
    kiri, kanan = st.container(), st.container()
    sub = '<div class="tw-mt-2 tw-text-[0.9rem] tw-font-semibold tw-text-tinta-lemah">{}</div>'
    with kiri:
        t.html(sub.format(t.tr("Kepadatan per bulan", "Monthly crowd level")))
        cb = ot.groupby(ot["full_date"].dt.to_period("M"))["crowd_level_pct"].mean()
        fig = go.Figure(go.Bar(x=[t.label_bulan(p.to_timestamp()) for p in cb.index], y=cb.values,
                               marker_color=[t.UTAMA if v == cb.max() else t.UTAMA_MUDA for v in cb.values],
                               marker_cornerradius=4, hovertemplate="%{x}: %{y:.1f}%<extra></extra>"))
        fig = t.gaya(fig, 260, legenda=False)
        fig.update_yaxes(range=[0, 100], title_text=t.tr("Kepadatan (%)", "Crowd (%)"))
        fig.update_xaxes(tickvals=[t.label_bulan(p.to_timestamp()) for p in cb.index],
                         ticktext=t.sumbu_bulan([p.to_timestamp() for p in cb.index]), tickangle=0)
        t.tampil(fig)
    with kanan:
        t.html(sub.format(t.tr("5 wahana dengan antrean terlama", "Top 5 rides by average wait time")))
        if wt.empty:
            t.catatan(t.tr("Tidak ada data waktu tunggu untuk taman ini.", "No wait time data for this park."))
        else:
            sat = t.tr("menit", "min")
            top = wt.groupby("ride_name")["avg_wait_minutes"].mean().nlargest(5).sort_values()
            fig = go.Figure(go.Bar(x=top.values, y=top.index, orientation="h", marker_cornerradius=6,
                                   marker_color=[t.UTAMA if v == top.max() else t.KONTEKS for v in top.values],
                                   text=[f"{t.angka(v)} {sat}" for v in top.values], textposition="outside",
                                   cliponaxis=False, textfont_color=t.TEKS,
                                   hovertemplate=f"%{{y}}: %{{x:.0f}} {sat}<extra></extra>"))
            fig = t.gaya(fig, 260, legenda=False, sumbu_nilai="x",
                         x=t.tr("Rata-rata waktu tunggu (menit)", "Average wait time (min)"))
            fig.update_xaxes(range=[0, top.max() * 1.45])
            t.tampil(fig)


# penjualan dan pendapatan
def dimensi_map():
    if t.bahasa() == "en":
        return {
            "Channel": "sales_channel",
            "Guest segment": "customer_segment",
            "Resort": "resort_category",
            "Promotion": "promotion",
            "Special event": "event_name",
            "Ticket days": "ticket_days",
            "Season": "arrival_season",
        }
    return {
        "Via": "sales_channel",
        "Segmen tamu": "customer_segment",
        "Tipe hotel": "resort_category",
        "Promosi": "promotion",
        "Acara khusus": "event_name",
        "Lama tiket (hari)": "ticket_days",
        "Musim": "arrival_season",
    }


def penjualan(d, info):
    t.atur_aksen("penjualan")
    sales = d["sales"]
    ch_all = sorted(sales["sales_channel"].unique())
    rs_all = sorted(sales["resort_category"].unique())
    with t.bar_atas(t.tr("Penjualan & Pendapatan", "Sales & Revenue"), info) as (tengah, lain):
        th = filter_tahun(tengah, "pj_tahun", sorted(sales["arrival_year"].unique()))
        with lain:
            ch = st.multiselect(t.tr("Via", "Channel"), ch_all, default=ch_all, key="pj_ch")
            rs = st.multiselect(t.tr("Tipe hotel", "Resort"), rs_all, default=rs_all, key="pj_rs")
    s = saring_tahun(sales, "arrival_year", th)
    s = s[s["sales_channel"].isin(ch) & s["resort_category"].isin(rs)]
    if s.empty:
        t.kosong()
        return

    total = s["total_revenue"].sum()
    seg = s.groupby("customer_segment")["total_revenue"].mean()
    nama_seg = t.nilai_kolom("customer_segment", seg.idxmax())
    ch_sum = s.groupby("sales_channel")["total_revenue"].sum()
    mix_tiket = s["ticket_revenue"].sum() / total * 100
    mix_hotel = s["hotel_revenue"].sum() / total * 100
    mix_addon = s["addon_revenue"].sum() / total * 100
    t.ringkasan_atas(
        t.tr("Dari mana pendapatan Vistaland berasal,", "Where does Vistaland revenue come from,"),
        t.tr("dan kapan paling tinggi?", "and when is it highest?"),
        t.tr(
            f"{ch_sum.idxmax()} menyumbang pendapatan terbesar ({t.persen(ch_sum.max() / total * 100)}). "
            f"Rata-rata per booking tertinggi ada di segmen {nama_seg}.",
            f"{ch_sum.idxmax()} contributes the largest share ({t.persen(ch_sum.max() / total * 100)}). "
            f"Highest average per booking is in the {nama_seg} segment.",
        ),
        chip=[pertumbuhan(sales[sales["sales_channel"].isin(ch) & sales["resort_category"].isin(rs)], th)],
        catatan=catatan_laba())

    with t.papan():
        t.tiket("Total Revenue", t.uang_ringkas(total),
                f"{t.tr('Dari', 'From')} {t.angka(len(s))} {t.tr('booking.', 'bookings.')}",
                ikon_kpi="payments", definisi=definisi("Total Revenue"))
        t.tiket("Average Revenue per Booking", t.uang(total / len(s)),
                f"{t.tr('Tertinggi segmen', 'Highest segment')} {nama_seg} ({t.uang(seg.max())}).",
                ikon_kpi="receipt_long", definisi=definisi("Average Revenue per Booking"))
        t.tiket("Revenue per Tamu", t.uang(total / s["total_guests"].sum()),
                f"{t.tr('Rata-rata', 'Average')} {t.angka(s['total_guests'].mean(), 1)} "
                f"{t.tr('tamu per booking.', 'guests per booking.')}",
                ikon_kpi="person", definisi=definisi("Revenue per Tamu"))
        t.tiket_donut("Revenue Mix", mix_tiket, mix_hotel, mix_addon, definisi=definisi("Revenue Mix"),
                      val_tiket=s["ticket_revenue"].sum(), val_hotel=s["hotel_revenue"].sum(),
                      val_addon=s["addon_revenue"].sum())

    with t.bagian(t.tr("Kapan pendapatan paling tinggi?", "When is revenue highest?"),
                  t.tr("Klik salah satu batang periode untuk melihat bedah rincian periode tersebut.",
                       "Click any period bar to inspect its detailed breakdown.")):
        tab1, tab2 = st.tabs([t.tr("Per bulan", "Monthly"), t.tr("Per kuartal", "Quarterly")])
        nama_komp = [t.tr("Tiket", "Ticket"), "Hotel", "Add-on"]
        for tab, kode in [(tab1, "M"), (tab2, "Q")]:
            with tab:
                pref_q = "Q" if t.bahasa() == "en" else "K"
                s_per = s.assign(periode=s["arrival_date"].dt.to_period(kode))
                s_per["lbl_per"] = s_per["periode"].map(
                    lambda p: t.label_bulan(p.to_timestamp()) if kode == "M" else f"{pref_q}{p.quarter} {p.year}")
                g = s_per.groupby("periode")[["ticket_revenue", "hotel_revenue", "addon_revenue"]].sum()
                tgl = [p.to_timestamp() for p in g.index]
                g.index = [(t.label_bulan(p.to_timestamp()) if kode == "M" else f"{pref_q}{p.quarter} {p.year}")
                           for p in g.index]
                g.columns = nama_komp
                jml = g.sum(axis=1)
                kunci_tr = f"pj_tren_{kode}_{st.session_state.get(f'pj_tr_n_{kode}', 0)}"
                pilih_per = st.session_state.get(f"pj_pilih_{kode}")
                if pilih_per not in g.index:
                    pilih_per = None
                gr, teks = t.isi_bagian(True)
                with teks:
                    t.temuan(f"{t.tr('Tertinggi pada', 'Highest in')} {jml.idxmax()}, {t.uang(jml.max())}")
                    opsi_b = [t.tr("Total", "Total"), t.tr("Komponen", "Components")]
                    bentuk = st.segmented_control(t.tr("Bentuk grafik", "Chart mode"), opsi_b, default=opsi_b[0],
                                                  key=f"pj_bentuk_{kode}_{t.bahasa()}") or opsi_b[0]
                    if bentuk == opsi_b[1]:
                        tampak = st.pills(t.tr("Tampilkan komponen", "Show components"), nama_komp,
                                          selection_mode="multi", default=nama_komp,
                                          key=f"pj_komp_{kode}_{t.bahasa()}") or [nama_komp[0]]
                    if pilih_per:
                        sp = s_per[s_per["lbl_per"] == pilih_per]
                        rev_p = sp["total_revenue"].sum()
                        via_p = sp.groupby("sales_channel")["total_revenue"].sum()
                        seg_p = sp.groupby("customer_segment")["total_revenue"].mean()
                        nama_seg_p = t.nilai_kolom("customer_segment", seg_p.idxmax())
                        t.html(
                            f'<div class="kotak-rincian tw-mt-1 tw-text-[0.84rem] tw-leading-relaxed tw-text-tinta">'
                            f'<div class="tw-font-bold tw-text-ungu-700">{t.tr("Rincian periode", "Period breakdown")}: {pilih_per}</div>'
                            f'<div class="tw-mt-1"><b>{t.uang(rev_p)}</b> {t.tr("dari", "from")} <b>{t.angka(len(sp))}</b> '
                            f'{t.tr("booking", "bookings")} ({t.tr("rata-rata", "avg")} {t.uang(rev_p / len(sp))}).</div>'
                            f'<div>{t.tr("Via terbesar", "Top channel")}: <b>{via_p.idxmax()}</b> '
                            f'({t.persen(via_p.max() / rev_p * 100)}) · '
                            f'{t.tr("Segmen tertinggi", "Top segment")}: <b>{nama_seg_p}</b> ({t.uang(seg_p.max())}).</div></div>')
                        st.button(
                            t.tr("Tampilkan semua periode", "Reset selected period"),
                            icon=":material/restart_alt:", key=f"pj_rst_{kode}",
                            on_click=lambda k=kode: st.session_state.update({
                                f"pj_pilih_{k}": None,
                                f"pj_tr_n_{k}": st.session_state.get(f"pj_tr_n_{k}", 0) + 1,
                            }))
                    else:
                        t.catatan(t.tr("Klik salah satu batang periode pada grafik untuk membedah rincian periode itu, "
                                       "atau pilih Komponen untuk melihat tiket, hotel, dan add-on.",
                                       "Click any period bar on the chart to inspect its breakdown, or select "
                                       "Components to view ticket, hotel, and add-on."))
                with gr:
                    if bentuk == opsi_b[1]:
                        panjang = g.reset_index(names="periode").melt("periode", var_name="komponen",
                                                                      value_name="revenue")
                        panjang = panjang[panjang["komponen"].isin(tampak)]
                        t.legenda([(t.kotak_warna(t.WARNA_KOMPONEN[k]), k) for k in nama_komp if k in tampak])
                        fig = px.bar(panjang, x="periode", y="revenue", color="komponen",
                                     color_discrete_map=t.WARNA_KOMPONEN,
                                     category_orders={"komponen": nama_komp})
                        fig.update_traces(hovertemplate="%{x}<br>%{fullData.name}: $%{y:,.0f}<extra></extra>")
                        fig = t.gaya(fig, 340, y=t.tr("Pendapatan (USD)", "Revenue (USD)"), legenda=False)
                    else:
                        warna_bar = [
                            t.UTAMA if (pilih_per and k_per == pilih_per) or (not pilih_per and v == jml.max()) else t.KONTEKS
                            for k_per, v in jml.items()
                        ]
                        fig = go.Figure(go.Bar(
                            x=jml.index, y=jml.values, marker_cornerradius=5, marker_color=warna_bar,
                            hovertemplate=f"%{{x}}: $%{{y:,.0f}}<br>{t.tr('Klik untuk rincian', 'Click for details')}<extra></extra>"))
                        fig = t.gaya(fig, 340, y=t.tr("Pendapatan (USD)", "Revenue (USD)"), legenda=False)
                    if kode == "M":
                        fig.update_xaxes(tickvals=list(g.index), ticktext=t.sumbu_bulan(tgl), tickangle=0)
                    t.tampil(
                        fig, key=kunci_tr, selection_mode="points",
                        on_select=lambda k=kode, kt=kunci_tr: st.session_state.update({f"pj_pilih_{k}": titik(kt, "x")}))
                    t.tabel_angka(g.assign(Total=jml).map(t.uang))

    with t.bagian(t.tr("Siapa penyumbang pendapatan terbesar?", "Who contributes the most revenue?")):
        teks, gr = t.isi_bagian(False)
        with teks:
            dm = dimensi_map()
            dim = st.pills(t.tr("Bandingkan menurut", "Compare by"), list(dm), default=list(dm)[0],
                           key=f"pj_dim_{t.bahasa()}") or list(dm)[0]
            opsi_uk = [t.tr("Total pendapatan", "Total revenue"),
                       t.tr("Rata-rata per booking", "Average per booking")]
            ukuran = st.pills(t.tr("Ukuran", "Metric"), opsi_uk, default=opsi_uk[0],
                              key=f"pj_uk_{t.bahasa()}") or opsi_uk[0]
            kol = dm[dim]
            agg = "sum" if ukuran == opsi_uk[0] else "mean"
            b = s.groupby(kol)["total_revenue"].agg(agg).reset_index()
            b[kol] = b[kol].map(lambda x: t.nilai_kolom(kol, x))
            atas = b.loc[b["total_revenue"].idxmax()]
            if agg == "sum":
                t.temuan(t.tr(f"{atas[kol]} menyumbang {t.persen(atas['total_revenue'] / total * 100)} dari total",
                              f"{atas[kol]} contributes {t.persen(atas['total_revenue'] / total * 100)} of total"))
            else:
                t.temuan(t.tr(f"Tertinggi: {atas[kol]}, {t.uang(atas['total_revenue'])} per booking",
                              f"Highest: {atas[kol]}, {t.uang(atas['total_revenue'])} per booking"))
        with gr:
            fig = bar_urut(b, kol, "total_revenue",
                           teks=[t.uang(v) for v in b.sort_values("total_revenue")["total_revenue"]],
                           tinggi=max(300, 46 * len(b) + 70))
            fig.update_xaxes(title_text=f"{ukuran} (USD)")
            t.tampil(fig)

    with t.bagian(t.tr("Bagaimana komposisi pendapatan tiap tipe hotel?",
                       "How does revenue mix vary by resort?")):
        gr, teks = t.isi_bagian(True)
        nama_komp = [t.tr("Tiket", "Ticket"), "Hotel", "Add-on"]
        m = s.groupby("resort_category")[["ticket_revenue", "hotel_revenue", "addon_revenue"]].sum()
        m.columns = nama_komp
        mp = m.div(m.sum(axis=1), axis=0) * 100
        with teks:
            t.temuan(t.tr(f"Porsi hotel paling besar di tipe {mp['Hotel'].idxmax()} ({t.persen(mp['Hotel'].max(), 0)})",
                          f"Highest hotel share is in {mp['Hotel'].idxmax()} ({t.persen(mp['Hotel'].max(), 0)})"))
            opsi_m = [t.tr("Persen", "Percent"), "USD"]
            mode = st.segmented_control(t.tr("Tampilkan sebagai", "Display as"), opsi_m, default=opsi_m[0],
                                        key=f"pj_mix_{t.bahasa()}") or opsi_m[0]
        with gr:
            sumber = mp if mode == opsi_m[0] else m
            mm = sumber.reset_index().melt("resort_category", var_name="komponen", value_name="nilai")
            label = (mm["nilai"].map(lambda v: t.persen(v, 0) if v >= 8 else "") if mode == opsi_m[0]
                     else mm["nilai"].map(lambda v: t.uang_ringkas(v) if v >= sumber.values.max() * 0.08 else ""))
            fig = px.bar(mm, x="nilai", y="resort_category", color="komponen", orientation="h",
                         color_discrete_map=t.WARNA_KOMPONEN, text=label,
                         category_orders={"komponen": nama_komp})
            fig.update_traces(textposition="inside", insidetextanchor="middle", textangle=0,
                              hovertemplate="%{y} %{fullData.name}: %{x:,.1f}<extra></extra>")
            fig.for_each_trace(lambda tr_i: tr_i.update(textfont_color=t.TEKS_KOMPONEN.get(tr_i.name, t.TEKS)))
            t.legenda([(t.kotak_warna(t.WARNA_KOMPONEN[k]), k) for k in nama_komp])
            fig = t.gaya(fig, 300,
                         x=t.tr("Porsi pendapatan (%)", "Revenue share (%)") if mode == opsi_m[0]
                         else t.tr("Pendapatan (USD)", "Revenue (USD)"),
                         legenda=False, sumbu_nilai="x")
            if mode == opsi_m[0]:
                fig.update_xaxes(range=[0, 100])
            t.tampil(fig)

    with t.bagian(t.tr("Dari negara bagian mana tamu berasal?", "Which states do guests come from?")):
        teks, gr = t.isi_bagian(False)
        s_nama = s.assign(nama_negara=s["customer_state"].map(t.nama_state))
        with teks:
            opsi_st = [t.tr("Pendapatan", "Revenue"), t.tr("Jumlah booking", "Bookings")]
            uk_state = st.segmented_control(t.tr("Ukuran", "Metric"), opsi_st, default=opsi_st[0],
                                            key=f"pj_state_{t.bahasa()}") or opsi_st[0]
            if uk_state == opsi_st[0]:
                per_state = s_nama.groupby("nama_negara")["total_revenue"].sum().sort_values(ascending=False)
                label = [t.uang_ringkas(v) for v in per_state.values]
                t.temuan(t.tr(f"Tamu asal {teratas(per_state)} menghasilkan pendapatan terbesar",
                              f"Guests from {teratas(per_state)} generate the highest revenue"))
            else:
                per_state = s_nama.groupby("nama_negara").size().sort_values(ascending=False)
                label = [t.angka(v) for v in per_state.values]
                t.temuan(t.tr(f"Tamu asal {teratas(per_state)} paling banyak memesan",
                              f"Guests from {teratas(per_state)} make the most bookings"))
            t.catatan(t.tr(f"{per_state.size} negara bagian, urut dari yang terbesar. Mata uang diasumsikan USD.",
                           f"{per_state.size} states, sorted descending. Currency assumed USD."))
        with gr:
            urut_st = per_state.sort_values(ascending=True)
            fig = go.Figure(go.Bar(x=urut_st.values, y=urut_st.index, orientation="h", marker_cornerradius=6,
                                   marker_color=[t.UTAMA if v == urut_st.max() else t.KONTEKS for v in urut_st.values],
                                   text=label[::-1], textposition="outside", cliponaxis=False, textfont_color=t.TEKS,
                                   hovertemplate="%{y}: %{x:,.0f}<extra></extra>"))
            fig = t.gaya(fig, max(300, 32 * len(urut_st) + 50), legenda=False, sumbu_nilai="x")
            fig.update_xaxes(range=[0, urut_st.max() * 1.24], showticklabels=False, showgrid=False)
            t.tampil(fig)


# validitas promo
def promo(d, info):
    t.atur_aksen("promo")
    t.aksen_pink(1, 2)
    sales = d["sales"]
    ch_all = sorted(sales["sales_channel"].unique())
    with t.bar_atas(t.tr("Validitas Promo", "Promo Validity"), info) as (tengah, lain):
        th = filter_tahun(tengah, "pr_tahun", sorted(sales["arrival_year"].unique()))
        with lain:
            ch = st.multiselect(t.tr("Via", "Channel"), ch_all, default=ch_all, key="pr_ch")
    s = saring_tahun(sales, "arrival_year", th)
    s = s[s["sales_channel"].isin(ch)]
    p = s[s["promotion"] != "Tanpa Promo"]
    if p.empty:
        t.kosong()
        return

    bad = p[p["promo_valid_flag"] == 0]
    fr = p[p["promotion"] == "Florida Resident"]
    pvr = p["promo_valid_flag"].mean() * 100
    fr_rate = fr["promo_valid_flag"].mean() * 100 if len(fr) else None
    t.ringkasan_atas(
        t.tr("Berapa booking promo yang valid,", "How many promo bookings are valid,"),
        t.tr("dan mana yang perlu ditinjau?", "and which ones need review?"),
        t.tr(
            f'<span class="tw-font-extrabold tw-text-rose-700">{t.angka(len(bad))}</span> booking berpromo tidak sesuai aturan, '
            f'dengan pendapatan <span class="tw-font-bold tw-text-rose-700">{t.uang(bad["total_revenue"].sum())}</span>. '
            f'Semuanya berasal dari promo Florida Resident.',
            f'<span class="tw-font-extrabold tw-text-rose-700">{t.angka(len(bad))}</span> promotional bookings violate rules, '
            f'with revenue of <span class="tw-font-bold tw-text-rose-700">{t.uang(bad["total_revenue"].sum())}</span>. '
            f'All come from Florida Resident promo.',
        ),
        sorot=pvr < 90)

    with t.papan():
        t.tiket("Promo Validity Rate", t.persen(pvr),
                t.tr(f"{t.angka(len(p) - len(bad))} dari {t.angka(len(p))} booking berpromo valid.",
                     f"{t.angka(len(p) - len(bad))} of {t.angka(len(p))} promo bookings valid."),
                sorot=pvr < 90, ikon_kpi="verified", definisi=definisi("Promo Validity Rate"),
                pesan_sorot=t.tr("Di bawah 90%.", "Below 90%."))
        t.tiket("Valid khusus Florida Resident", t.persen(fr_rate),
                t.tr(f"{t.angka(int(fr['promo_valid_flag'].sum()))} dari {t.angka(len(fr))} booking.",
                     f"{t.angka(int(fr['promo_valid_flag'].sum()))} of {t.angka(len(fr))} bookings."),
                sorot=fr_rate is not None and fr_rate < 90, ikon_kpi="location_on",
                definisi=t.tr("Tingkat promo valid yang dihitung khusus untuk promo Florida Resident.",
                              "Promo validity rate specifically for Florida Resident."),
                pesan_sorot=t.tr("Di bawah 90%.", "Below 90%."))
        t.tiket("Booking perlu ditinjau", t.angka(len(bad)),
                t.tr("Promo tidak sesuai aturan.", "Promo violates rules."),
                sorot=len(bad) > 0, ikon_kpi="fact_check",
                definisi=t.tr("Booking berpromo yang tidak memenuhi aturan promo (promo_valid_flag = 0).",
                              "Promotional bookings failing eligibility rules (promo_valid_flag = 0)."))
        t.tiket("Revenue booking perlu ditinjau", t.uang_ringkas(bad["total_revenue"].sum()),
                t.tr(f"{t.persen(bad['total_revenue'].sum() / s['total_revenue'].sum() * 100)} dari total pendapatan.",
                     f"{t.persen(bad['total_revenue'].sum() / s['total_revenue'].sum() * 100)} of total revenue."),
                sorot=len(bad) > 0, ikon_kpi="payments",
                definisi=t.tr("Jumlah total pendapatan dari booking yang perlu ditinjau.",
                              "Total revenue from bookings requiring review."),
                pesan_sorot=t.tr("Perlu ditinjau.", "Needs review."))

    with t.bagian(t.tr("Promo mana yang bermasalah?", "Which promotion has issues?")):
        gr, teks = t.isi_bagian(True)
        lbl_v = t.tr("Valid", "Valid")
        lbl_t = t.tr("Perlu ditinjau", "To review")
        v = (p.assign(status=p["promo_valid_flag"].map({1: lbl_v, 0: lbl_t}))
              .groupby(["promotion", "status"]).size().reset_index(name="booking"))
        v["persen"] = v["booking"] / v.groupby("promotion")["booking"].transform("sum") * 100
        bad_promo = v[v["status"] == lbl_t]["promotion"].unique()
        with teks:
            t.temuan(t.tr("Semua yang perlu ditinjau berasal dari promo ", "All bookings to review come from ")
                     + ", ".join(bad_promo) if len(bad_promo) else t.tr("Semua booking berpromo valid",
                                                                        "All promo bookings are valid"),
                     negatif=len(bad_promo) > 0)
            opsi_m = [t.tr("Jumlah booking", "Bookings"), t.tr("Persen", "Percent")]
            mode = st.segmented_control(t.tr("Tampilkan sebagai", "Display as"), opsi_m,
                                        default=opsi_m[0], key=f"pr_mode_{t.bahasa()}") or opsi_m[0]
            tampak = st.pills(t.tr("Tampilkan status", "Show status"), [lbl_v, lbl_t], selection_mode="multi",
                              default=[lbl_v, lbl_t], key=f"pr_status_{t.bahasa()}") or [lbl_t]
        with gr:
            kolom = "booking" if mode == opsi_m[0] else "persen"
            label = (v["booking"].map(lambda x: t.angka(x) if x >= 150 else "") if kolom == "booking"
                     else v["persen"].map(lambda x: t.persen(x, 0) if x >= 8 else ""))
            t.legenda([(t.kotak_warna(w), k) for k, w in [(lbl_v, t.KONTEKS), (lbl_t, t.SOROT)] if k in tampak])
            fig = px.bar(v[v["status"].isin(tampak)], x=kolom, y="promotion", color="status", orientation="h",
                         color_discrete_map={lbl_v: t.KONTEKS, lbl_t: t.SOROT}, text=label[v["status"].isin(tampak)],
                         category_orders={"status": [lbl_v, lbl_t]})
            fig.update_traces(hovertemplate="%{y} %{fullData.name}: %{x:,.1f}<extra></extra>",
                              textposition="inside", insidetextanchor="middle", textangle=0)
            fig.for_each_trace(lambda tr_i: tr_i.update(textfont_color="#FFFFFF" if tr_i.name == lbl_t else t.TEKS))
            fig = t.gaya(fig, 300, x=t.tr("Jumlah booking", "Bookings") if kolom == "booking"
                         else t.tr("Persen booking (%)", "Booking share (%)"), legenda=False, sumbu_nilai="x")
            if kolom == "persen":
                fig.update_xaxes(range=[0, 100])
            t.tampil(fig)

    pilih_st = st.session_state.get("pr_pilih_state")
    with t.bagian(t.tr("Dari negara bagian mana tamu yang promonya perlu ditinjau?",
                       "Which states have the most invalid promo bookings?"),
                  t.tr("Klik batang negara bagian untuk langsung menyaring daftar booking di bagian berikutnya.",
                       "Click a state bar to directly filter the booking list below.")):
        teks, gr = t.isi_bagian(False)
        if bad.empty:
            pilih_st = None
            with teks:
                t.temuan(t.tr("Tidak ada booking yang perlu ditinjau", "No bookings need review"))
        else:
            bad_nama = bad.assign(nama_negara=bad["customer_state"].map(t.nama_state))
            hit = bad_nama.groupby("nama_negara").size()
            if pilih_st not in hit.index:
                pilih_st = None
            kunci_st = f"pr_grafik_state_{st.session_state.get('pr_st_n', 0)}"
            with teks:
                t.temuan(t.tr(f"Terbanyak dari {teratas(hit)}, {t.angka(hit.max())} booking",
                              f"Most from {teratas(hit)}, {t.angka(hit.max())} bookings"), negatif=True)
                n = st.slider(t.tr("Jumlah negara bagian yang ditampilkan", "Number of states shown"),
                              3, int(hit.size), min(10, int(hit.size)), key="pr_n") if hit.size > 3 else hit.size
                if pilih_st:
                    t.catatan(t.tr(f"Tabel booking di bawah sedang disaring khusus untuk tamu asal {pilih_st}.",
                                   f"Booking table below is currently filtered to guests from {pilih_st}."))
                    st.button(
                        t.tr("Tampilkan semua negara bagian", "Show all states"),
                        icon=":material/restart_alt:", key="pr_rst_st",
                        on_click=lambda: st.session_state.update({
                            "pr_pilih_state": None,
                            "pr_st_n": st.session_state.get("pr_st_n", 0) + 1,
                        }))
                else:
                    t.catatan(t.tr("Klik salah satu batang negara bagian untuk menyaring daftar booking di bawah.",
                                   "Click any state bar to filter the booking list below."))
            with gr:
                urut = hit.nlargest(n).sort_values()
                warna_st = [
                    t.SOROT if (pilih_st and nm == pilih_st) or (not pilih_st and v == hit.max()) else t.SOROT_MUDA
                    for nm, v in urut.items()
                ]
                fig = go.Figure(go.Bar(
                    x=urut.values, y=urut.index, orientation="h", marker_cornerradius=6,
                    marker_color=warna_st, text=[t.angka(x) for x in urut.values], textposition="outside",
                    cliponaxis=False, textfont_color=t.TEKS,
                    hovertemplate=f"%{{y}}: %{{x}} {t.tr('booking', 'bookings')}<br>{t.tr('Klik untuk menyaring tabel', 'Click to filter table')}<extra></extra>"))
                fig = t.gaya(fig, max(280, 30 * n + 60), x=t.tr("Jumlah booking", "Bookings"),
                             legenda=False, sumbu_nilai="x")
                fig.update_xaxes(range=[0, hit.max() * 1.24])
                t.tampil(
                    fig, key=kunci_st, selection_mode="points",
                    on_select=lambda kt=kunci_st: st.session_state.update({"pr_pilih_state": titik(kt, "y")}))

    with t.bagian(t.tr("Booking mana saja yang perlu ditinjau?", "Which bookings need review?"),
                  t.tr("Cari menurut negara bagian atau ID Booking, lalu klik Unduh CSV untuk menindaklanjuti.",
                       "Search by state or Booking ID, then click Download CSV to follow up.")):
        tabel = (bad.sort_values("total_revenue", ascending=False)
                    [["booking_id", "purchase_date", "arrival_date", "customer_state", "promotion",
                      "sales_channel", "resort_category", "total_revenue"]].copy())
        tabel["state_lengkap"] = tabel["customer_state"].map(t.nama_state)
        if pilih_st:
            tabel = tabel[tabel["state_lengkap"] == pilih_st]
            t.html(f'<div style="margin-bottom:.5rem"><span class="lencana-filter tw-border tw-border-solid tw-border-rose-200 '
                   f'tw-bg-rose-50 tw-text-rose-700">{t.ikon("filter_alt", "tw-text-[16px]")}'
                   f'{t.tr("Disaring dari grafik", "Filtered from chart")}: {pilih_st} '
                   f'({t.angka(len(tabel))} {t.tr("booking", "bookings")})</span></div>')
        k1, k2 = st.columns([3, 1.1], vertical_alignment="bottom")
        cari = k1.text_input(t.tr("Cari", "Search"),
                             placeholder=t.tr("Contoh: California, CA, atau B01210", "Example: California, CA, or B01210"),
                             key="pr_cari", icon=":material/search:")
        if cari:
            q = cari.strip().lower()
            tabel = tabel[tabel["customer_state"].str.lower().str.contains(q)
                          | tabel["state_lengkap"].str.lower().str.contains(q)
                          | tabel["booking_id"].str.lower().str.contains(q)]
        ekspor = tabel.drop(columns=["state_lengkap"])
        nama_file = (f"booking_perlu_ditinjau_{pilih_st.lower().replace(' ', '_')}.csv"
                     if pilih_st else "booking_perlu_ditinjau.csv")
        k2.download_button(t.tr("Unduh CSV", "Download CSV"), ekspor.to_csv(index=False).encode("utf-8"),
                           nama_file, "text/csv", icon=":material/download:", width="stretch")
        tampil_tabel = (tabel.assign(customer_state=tabel["state_lengkap"],
                                     total_revenue=tabel["total_revenue"].map(lambda v: t.uang(v, 2)))
                             .drop(columns=["state_lengkap"]))
        st.dataframe(tampil_tabel, hide_index=True, width="stretch", height=320, column_config={
            "booking_id": t.tr("ID Booking", "Booking ID"),
            "purchase_date": st.column_config.DateColumn(t.tr("Tanggal beli", "Purchase date"), format="DD/MM/YYYY"),
            "arrival_date": st.column_config.DateColumn(t.tr("Tanggal datang", "Arrival date"), format="DD/MM/YYYY"),
            "customer_state": t.tr("Negara bagian", "State"),
            "promotion": t.tr("Promo", "Promotion"),
            "sales_channel": t.tr("Via", "Channel"),
            "resort_category": t.tr("Tipe hotel", "Resort"),
            "total_revenue": st.column_config.TextColumn(t.tr("Pendapatan (USD)", "Revenue (USD)"), width="medium"),
        })
        t.catatan(t.tr("Aturan validitas (T06 pada ETL): promo Florida Resident hanya valid kalau negara bagian asal "
                       "tamu adalah Florida. Promo lain tidak punya syarat negara bagian sehingga dianggap valid.",
                       "Validity rule (ETL T06): Florida Resident promo is valid only for Florida guests. "
                       "Other promotions have no state restriction."))

    with t.bagian(t.tr("Bagaimana simulasi jika verifikasi promo diperketat?",
                       "What if promo verification is tightened?"),
                  t.tr("Geser persentase penertiban untuk melihat dampaknya terhadap target validitas 90%.",
                       "Slide the prevention rate to simulate its impact against the 90% validity target.")):
        cegah_pct = st.slider(
            t.tr("Booking promo tidak valid yang berhasil dicegah saat checkout (%)",
                 "Invalid promo bookings prevented at checkout (%)"),
            0, 100, 75, step=5, key="pr_sim")
        n_valid = int(len(p) - len(bad))
        n_cegah = int(round(len(bad) * cegah_pct / 100))
        sisa_bad = int(len(bad) - n_cegah)
        tot_sim = n_valid + sisa_bad
        pvr_sim = (n_valid / tot_sim * 100) if tot_sim > 0 else 100.0
        aman = pvr_sim >= 90.0
        if not aman:
            t.aksen_pink(4)
        nilai_cegah = bad["total_revenue"].sum() * (cegah_pct / 100)
        awal_s, akhir_s, aksen_s = t.NADA_UNGU if aman else t.NADA_MERAH
        kelas_s = "tw-text-ungu-700" if aman else "tw-text-rose-700"
        status_s = (t.tr("Target 90% tercapai", "Meets 90% target")
                    if aman else t.tr("Masih di bawah 90%", "Still below 90%"))
        u_awal, u_akhir, _ = t.NADA_UNGU
        t.html(
            f'<div class="tw-grid tw-grid-cols-1 md:tw-grid-cols-3 tw-gap-3">'
            f'<div class="kpi kaca tw-rounded-[16px] tw-border tw-border-solid tw-p-4" '
            f'style="background:linear-gradient(150deg,{awal_s} 0%,{akhir_s} 100%)">'
            f'<div class="tw-text-[0.88rem] tw-font-bold tw-text-tinta">{t.tr("Tingkat promo valid simulasi", "Simulated validity rate")}</div>'
            f'<div class="kpi-angka tw-mt-1 tw-font-extrabold tw-tabular-nums {kelas_s}">{t.persen(pvr_sim)}</div>'
            f'<div class="kpi-ket tw-mt-1 tw-text-tinta-lemah"><b>{status_s}</b> ({t.poin(pvr_sim - pvr)} {t.tr("dari", "from")} {t.persen(pvr)}).</div></div>'
            f'<div class="kpi kaca tw-rounded-[16px] tw-border tw-border-solid tw-p-4" '
            f'style="background:linear-gradient(150deg,{awal_s} 0%,{akhir_s} 100%)">'
            f'<div class="tw-text-[0.88rem] tw-font-bold tw-text-tinta">{t.tr("Sisa booking perlu ditinjau", "Remaining bookings to review")}</div>'
            f'<div class="kpi-angka tw-mt-1 tw-font-extrabold tw-tabular-nums {kelas_s}">{t.angka(sisa_bad)}</div>'
            f'<div class="kpi-ket tw-mt-1 tw-text-tinta-lemah">{t.tr("Tertangani", "Prevented")} <b>{t.angka(n_cegah)}</b> {t.tr("dari", "of")} {t.angka(len(bad))} {t.tr("booking.", "bookings.")}</div></div>'
            f'<div class="kpi kaca tw-rounded-[16px] tw-border tw-border-solid tw-p-4" '
            f'style="background:linear-gradient(150deg,{u_awal} 0%,{u_akhir} 100%)">'
            f'<div class="tw-text-[0.88rem] tw-font-bold tw-text-tinta">{t.tr("Nilai transaksi yang ditertibkan", "Revenue value addressed")}</div>'
            f'<div class="kpi-angka tw-mt-1 tw-font-extrabold tw-tabular-nums tw-text-tinta">{t.uang_ringkas(nilai_cegah)}</div>'
            f'<div class="kpi-ket tw-mt-1 tw-text-tinta-lemah">{t.tr("Dari total", "Out of")} {t.uang_ringkas(bad["total_revenue"].sum())} {t.tr("transaksi luar Florida.", "out-of-state bookings.")}</div></div>'
            f'</div>')
        lbl_kini = t.tr("Kondisi saat ini", "Current rate")
        lbl_sim = t.tr("Hasil simulasi", "Simulated rate")
        fig_sim = go.Figure(go.Bar(
            x=[pvr, pvr_sim], y=[lbl_kini, lbl_sim], orientation="h", marker_cornerradius=8,
            marker_color=[t.SOROT_MUDA, t.UTAMA if aman else t.SOROT],
            text=[t.persen(pvr), t.persen(pvr_sim)], textposition="outside", cliponaxis=False,
            textfont_color=t.TEKS, hovertemplate="%{y}: %{x:.1f}%<extra></extra>"))
        fig_sim.add_vline(x=90, line_dash="dash", line_color=aksen_s, line_width=2,
                          annotation_text=t.tr("Target 90%", "90% target"), annotation_position="top right",
                          annotation_font=dict(size=11.5, color=aksen_s))
        fig_sim = t.gaya(fig_sim, 175, x=t.tr("Tingkat promo valid (%)", "Promo validity rate (%)"),
                         legenda=False, sumbu_nilai="x")
        fig_sim.update_xaxes(range=[0, 112])
        t.tampil(fig_sim)


# kepadatan dan operasional
def kondisi_list():
    if t.bahasa() == "en":
        return [
            ("Weekend", "is_weekend"),
            ("Holiday", "is_holiday"),
            ("Rainy", "is_rainy"),
            ("Special event", "has_special_event"),
            ("Early entry", "has_early_entry"),
            ("Extended evening", "has_extended_evening"),
        ]
    return [
        ("Akhir pekan", "is_weekend"),
        ("Hari libur", "is_holiday"),
        ("Hujan", "is_rainy"),
        ("Ada acara khusus", "has_special_event"),
        ("Buka lebih awal", "has_early_entry"),
        ("Buka lebih malam", "has_extended_evening"),
    ]


def crowd(d, info):
    t.atur_aksen("crowd")
    t.aksen_pink(1)
    ops = d["ops"]
    tm_all = sorted(ops["park_name"].unique())
    with t.bar_atas(t.tr("Kepadatan & Operasional", "Crowd & Operations"), info) as (tengah, lain):
        th = filter_tahun(tengah, "cr_tahun", sorted(ops["year"].unique()))
        with lain:
            tm = st.multiselect(t.tr("Taman", "Park"), tm_all, default=tm_all, key="cr_taman")
    o = saring_tahun(ops, "year", th)
    o = o[o["park_name"].isin(tm)]
    if o.empty:
        t.kosong()
        return

    hujan = o.loc[o["is_rainy"], "crowd_level_pct"].mean()
    kering = o.loc[~o["is_rainy"], "crowd_level_pct"].mean()
    selisih_hujan = hujan - kering
    jam = o["operating_minutes_observed"].mean() / 60
    n_kosong = int(o["operating_minutes_missing"].sum())
    tgl = o.groupby(o["full_date"].dt.to_period("M"))["crowd_level_pct"].mean()
    ct = o.groupby("park_name")["crowd_level_pct"].mean()
    t.ringkasan_atas(
        t.tr("Taman mana yang paling padat,", "Which park is the busiest,"),
        t.tr("dan kapan?", "and when?"),
        t.tr(
            f"{ct.idxmax()} paling padat hampir sepanjang periode pengamatan, dan kepadatan harian cenderung "
            f"berubah saat turun hujan dibanding hari tidak hujan.",
            f"{ct.idxmax()} is the busiest park across the observed period, and daily crowd shifts "
            f"on rainy days compared to dry days.",
        ))

    with t.papan():
        t.tiket("Average Crowd Level", t.persen(o["crowd_level_pct"].mean()),
                f"{t.angka(len(o))} {t.tr('hari-taman diamati.', 'park-days observed.')}",
                ikon_kpi="groups", definisi=definisi("Average Crowd Level"))
        t.tiket("Rainy-Day Crowd Difference", t.poin(selisih_hujan),
                t.tr(f"Hujan {t.persen(hujan)}, tidak hujan {t.persen(kering)}.",
                     f"Rainy {t.persen(hujan)}, dry {t.persen(kering)}."),
                negatif=selisih_hujan < 0, ikon_kpi="rainy",
                definisi=definisi("Rainy-Day Crowd Difference"))
        t.tiket("Operating Minutes", f"{t.angka(jam, 1)} {t.tr('jam/hari', 'hrs/day')}",
                t.tr(f"{t.angka(n_kosong)} hari tanpa data jam tidak dihitung.",
                     f"{t.angka(n_kosong)} days with missing hours excluded."),
                ikon_kpi="timer", definisi=definisi("Operating Minutes"))
        t.tiket("Bulan terpadat", t.label_bulan(tgl.idxmax().to_timestamp()),
                f"{t.tr('Rata-rata', 'Average')} {t.persen(tgl.max())}.",
                ikon_kpi="calendar_month",
                definisi=t.tr("Bulan dengan rata-rata kepadatan tertinggi pada filter ini.",
                              "Month with highest average crowd under active filters."))

    urut = ct.sort_values().index.tolist()
    with t.bagian(t.tr("Taman mana yang paling padat?", "Which park is the busiest?"),
                  t.tr("Klik salah satu kotak warna untuk membedah rincian tanggal terpadat, hujan, dan jam buka.",
                       "Click any heatmap cell to inspect its peak date, rainy days, and operating hours.")):
        tab1, tab2 = st.tabs([t.tr("Per bulan", "By month"), t.tr("Per hari", "By day")])
        for tab, sumbu in [(tab1, "Bulan"), (tab2, "Hari")]:
            with tab:
                if sumbu == "Bulan":
                    o_sel = o.assign(lbl_k=o["full_date"].dt.to_period("M").map(lambda p: t.label_bulan(p.to_timestamp())))
                    hm = (o.assign(k=o["full_date"].dt.to_period("M").dt.to_timestamp())
                           .groupby(["park_name", "k"])["crowd_level_pct"].mean().reset_index())
                    piv = hm.pivot(index="park_name", columns="k", values="crowd_level_pct").reindex(urut)
                    label_x = [t.label_bulan(c) for c in piv.columns]
                    tik = t.sumbu_bulan(piv.columns)
                    gr, teks = t.isi_bagian(True, (3, 1))
                else:
                    o_sel = o.assign(lbl_k=o["day_of_week"].map(t.hari_map()).fillna(o["day_of_week"]))
                    hm = (o_sel.groupby(["park_name", "lbl_k"])["crowd_level_pct"].mean().reset_index())
                    piv = (hm.pivot(index="park_name", columns="lbl_k", values="crowd_level_pct").reindex(urut)
                             .reindex(columns=[h for h in t.urutan_hari() if h in set(hm["lbl_k"])]))
                    label_x = list(piv.columns)
                    tik = label_x
                    gr, teks = t.isi_bagian(True, (2, 1))
                kunci_hm = f"cr_hm_{sumbu}_{st.session_state.get(f'cr_hm_n_{sumbu}', 0)}"
                pil_hm = st.session_state.get(f"cr_pilih_hm_{sumbu}")
                if not (isinstance(pil_hm, tuple) and len(pil_hm) == 2
                        and pil_hm[0] in piv.index and pil_hm[1] in label_x):
                    pil_hm = None
                with teks:
                    t.temuan(f"{urut[-1]} {t.tr('paling padat', 'is the busiest')}")
                    angka_on = st.toggle(t.tr("Tampilkan angka di kotak", "Show numbers in cells"),
                                         value=True, key=f"cr_angka_{sumbu}")
                    skala = "".join(f'<span class="tw-h-2.5 tw-flex-1" style="background:{c}"></span>'
                                    for _, c in t.SKALA)
                    t.html(f'<div class="tw-text-[0.8rem] tw-text-tinta-lemah">{t.tr("Keterangan warna", "Color scale")}</div>'
                           f'<div class="tw-mt-1 tw-flex tw-overflow-hidden tw-rounded-full">{skala}</div>'
                           f'<div class="tw-mt-1 tw-flex tw-justify-between tw-text-[0.78rem] tw-text-tinta-lemah">'
                           f'<span>{t.tr("0 sepi", "0 quiet")}</span><span>{t.tr("100 padat", "100 busy")}</span></div>')
                    if pil_hm:
                        sub_o = o_sel[(o_sel["park_name"] == pil_hm[0]) & (o_sel["lbl_k"] == pil_hm[1])]
                        if not sub_o.empty:
                            puncak_h = sub_o.loc[sub_o["crowd_level_pct"].idxmax()]
                            jam_h = sub_o["operating_minutes_observed"].mean() / 60
                            jam_txt = f"{t.angka(jam_h, 1)} {t.tr('jam/hari', 'hrs/day')}" if pd.notna(jam_h) else "-"
                            t.html(
                                f'<div class="kotak-rincian tw-mt-1 tw-text-[0.84rem] tw-leading-relaxed tw-text-tinta">'
                                f'<div class="tw-font-bold tw-text-rose-700">{pil_hm[0]} · {pil_hm[1]} '
                                f'({t.persen(sub_o["crowd_level_pct"].mean())})</div>'
                                f'<div class="tw-mt-1">{t.tr("Tanggal terpadat", "Busiest date")}: '
                                f'<b>{puncak_h["full_date"]:%d/%m/%Y}</b> ({t.persen(puncak_h["crowd_level_pct"])}) · '
                                f'{t.tr("Hari hujan", "Rainy days")}: <b>{int(sub_o["is_rainy"].sum())}</b>/{len(sub_o)} '
                                f'{t.tr("hari", "days")} · {t.tr("Jam buka", "Hours")}: <b>{jam_txt}</b>.</div></div>')
                            st.button(
                                t.tr("Reset pilihan kotak", "Reset selected cell"),
                                icon=":material/restart_alt:", key=f"cr_rst_hm_{sumbu}",
                                on_click=lambda sb=sumbu: st.session_state.update({
                                    f"cr_pilih_hm_{sb}": None,
                                    f"cr_hm_n_{sb}": st.session_state.get(f"cr_hm_n_{sb}", 0) + 1,
                                }))
                    else:
                        t.catatan(t.tr("Klik salah satu kotak warna untuk membedah tanggal terpadat, hari hujan, "
                                       "dan jam buka pada sel tersebut.",
                                       "Click any heatmap cell to inspect its peak date, rainy days, and operating hours."))
                with gr:
                    xs, ys, zs = [], [], []
                    for y_nm in piv.index:
                        for j_x, x_nm in enumerate(label_x):
                            val_z = piv.loc[y_nm].iloc[j_x]
                            if pd.notna(val_z):
                                xs.append(x_nm)
                                ys.append(y_nm)
                                zs.append(float(val_z))
                    fig = go.Figure(go.Heatmap(
                        z=piv.values, x=label_x, y=piv.index, colorscale=t.SKALA, zmin=0, zmax=100, xgap=3, ygap=3,
                        showscale=False, texttemplate="%{z:.0f}" if angka_on else "", textfont=dict(size=11),
                        hoverinfo="skip"))
                    fig.add_scatter(
                        x=xs, y=ys, customdata=zs, mode="markers", showlegend=False,
                        marker=dict(size=28, color="rgba(0,0,0,0.001)"),
                        selected=dict(marker=dict(opacity=0.001)), unselected=dict(marker=dict(opacity=0.001)),
                        hovertemplate=f"%{{y}}<br>%{{x}}: {t.tr('kepadatan', 'crowd')} %{{customdata:.1f}}%<br>{t.tr('Klik untuk rincian', 'Click for details')}<extra></extra>")
                    if pil_hm:
                        ix = label_x.index(pil_hm[1])
                        iy = list(piv.index).index(pil_hm[0])
                        fig.add_shape(type="rect", x0=ix - 0.46, x1=ix + 0.46, y0=iy - 0.44, y1=iy + 0.44,
                                      line=dict(color=t.TEKS, width=2.5), fillcolor="rgba(0,0,0,0)")
                    fig = t.gaya(fig, 120 + 56 * len(urut), legenda=False, sumbu_nilai="none")
                    fig.update_xaxes(tickvals=label_x, ticktext=tik, tickangle=0)
                    t.tampil(
                        fig, key=kunci_hm, selection_mode="points",
                        on_select=lambda sb=sumbu, kh=kunci_hm: st.session_state.update({
                            f"cr_pilih_hm_{sb}": titik_xy(kh),
                        }))

    with t.bagian(t.tr("Apa pengaruh kondisi hari terhadap kepadatan?", "How do day conditions affect crowd levels?")):
        tab1, tab2 = st.tabs([t.tr("Kondisi hari", "Day conditions"), t.tr("Hujan per taman", "Rain by park")])
        with tab1:
            teks, gr = t.isi_bagian(False)
            with teks:
                kl_all = kondisi_list()
                pilih = st.pills(t.tr("Kondisi yang dibandingkan", "Conditions compared"),
                                 [k[0] for k in kl_all], selection_mode="multi",
                                 default=[k[0] for k in kl_all], key=f"cr_kondisi_{t.bahasa()}")
                lbl_ya, lbl_tdk = t.tr("Ya", "Yes"), t.tr("Tidak", "No")
                rows = []
                for label, kol in kl_all:
                    if label not in (pilih or []):
                        continue
                    ya, tidak = o[o[kol]], o[~o[kol]]
                    if len(ya) and len(tidak):
                        rows.append({"kondisi": label, lbl_ya: ya["crowd_level_pct"].mean(),
                                     lbl_tdk: tidak["crowd_level_pct"].mean()})
                kd = pd.DataFrame(rows)
                if kd.empty:
                    t.temuan(t.tr("Pilih minimal satu kondisi", "Select at least one condition"))
                else:
                    kd["selisih"] = kd[lbl_ya] - kd[lbl_tdk]
                    besar = kd.loc[kd["selisih"].abs().idxmax()]
                    arah = t.tr("naik", "rises") if besar["selisih"] > 0 else t.tr("turun", "drops")
                    sat_p = t.tr("poin", "pts")
                    t.temuan(t.tr(f"Saat {besar['kondisi'].lower()}, kepadatan {arah} {t.angka(abs(besar['selisih']), 1)} {sat_p}",
                                  f"With {besar['kondisi'].lower()}, crowd {arah} {t.angka(abs(besar['selisih']), 1)} {sat_p}"),
                             negatif=besar["selisih"] < 0)
                    t.catatan(t.tr("Perbandingan rata-rata, bukan bukti sebab-akibat.",
                                   "Comparison of averages, not proof of causation."))
            with gr:
                if not kd.empty:
                    kl = kd.melt("kondisi", [lbl_ya, lbl_tdk], var_name="terjadi", value_name="crowd")
                    fig = px.bar(kl, x="crowd", y="kondisi", color="terjadi", barmode="group", orientation="h",
                                 color_discrete_map={lbl_ya: t.UTAMA, lbl_tdk: t.KONTEKS},
                                 text=kl["crowd"].map(lambda v: t.persen(v)),
                                 category_orders={"kondisi": kd.sort_values("selisih")["kondisi"].tolist()[::-1],
                                                  "terjadi": [lbl_ya, lbl_tdk]})
                    fig.update_traces(hovertemplate="%{y} (%{fullData.name}): %{x:.1f}%<extra></extra>",
                                      textposition="outside", cliponaxis=False, textfont_size=11,
                                      textfont_color=t.TEKS, marker_cornerradius=4)
                    t.legenda([(t.kotak_warna(t.UTAMA), lbl_ya), (t.kotak_warna(t.KONTEKS), lbl_tdk)])
                    fig = t.gaya(fig, 60 * len(kd) + 60, x=t.tr("Rata-rata kepadatan (%)", "Average crowd (%)"),
                                 legenda=False, sumbu_nilai="x")
                    fig.update_xaxes(range=[0, kl["crowd"].max() * 1.25])
                    t.tampil(fig)
        with tab2:
            rd = o.groupby(["park_name", "is_rainy"])["crowd_level_pct"].mean().unstack()
            rd = rd.reindex(columns=[False, True])
            rd["selisih"] = rd[True] - rd[False]
            rd = rd.dropna(subset=["selisih"]).reset_index().sort_values("selisih")
            gr, teks = t.isi_bagian(True)
            if rd.empty:
                with teks:
                    t.temuan(t.tr("Tidak ada hari hujan pada filter ini", "No rainy days in this filter"))
            else:
                low = rd.iloc[0]
                with gr:
                    fig = go.Figure(go.Bar(
                        x=rd["selisih"], y=rd["park_name"], orientation="h", marker_cornerradius=6,
                        marker_color=[t.SOROT if v == rd["selisih"].min() else (t.SOROT_MUDA if v < 0 else t.UTAMA_MUDA)
                                      for v in rd["selisih"]],
                        text=[t.poin(v) for v in rd["selisih"]], textposition="outside", cliponaxis=False,
                        textfont_color=t.TEKS,
                        hovertemplate=f"%{{y}}: %{{x:+.1f}} {t.tr('poin', 'pts')}<extra></extra>"))
                    fig = t.gaya(fig, 300, x=t.tr("Selisih kepadatan hujan dan tidak hujan (poin)",
                                                  "Rainy vs dry crowd difference (pts)"),
                                 legenda=False, sumbu_nilai="x")
                    batas = rd["selisih"].abs().max() * 1.5
                    fig.update_xaxes(range=[min(0, rd["selisih"].min()) - batas * 0.25 if rd["selisih"].min() < 0 else 0,
                                            max(0, rd["selisih"].max()) + batas * 0.25 if rd["selisih"].max() > 0 else 0])
                    t.tampil(fig, key="cr_hujan", on_select="rerun", selection_mode="points")
                with teks:
                    t.temuan(t.tr(f"{low['park_name']} paling turun saat hujan ({t.poin(low['selisih'])})",
                                  f"{low['park_name']} drops most on rainy days ({t.poin(low['selisih'])})"),
                             negatif=True)
                    dipilih = titik("cr_hujan", "y")
                    if dipilih:
                        r = rd[rd["park_name"] == dipilih].iloc[0]
                        t.html(f'<div class="tw-rounded-xl tw-bg-[#F7F6F9] tw-px-3 tw-py-2 tw-text-[0.86rem] tw-text-tinta">'
                               f'<b>{dipilih}</b>: {t.tr("hujan", "rainy")} {t.persen(r[True])}, '
                               f'{t.tr("tidak hujan", "dry")} {t.persen(r[False])}.</div>')
                    else:
                        t.catatan(t.tr("Klik batang taman untuk melihat kepadatan saat hujan dan tidak hujan.",
                                       "Click a park bar to view rainy vs dry crowd levels."))

    with t.bagian(t.tr("Bagaimana operasional hariannya?", "How do daily operations look?")):
        tab1, tab2 = st.tabs([t.tr("Hari dalam minggu", "Day of week"), t.tr("Jam buka", "Operating hours")])
        with tab1:
            teks, gr = t.isi_bagian(False)
            with teks:
                semua_lbl = t.tr("Semua taman", "All parks")
                taman_hari = st.selectbox(t.tr("Taman", "Park"), [semua_lbl] + sorted(o["park_name"].unique()),
                                          key=f"cr_hari_taman_{t.bahasa()}")
                oh = o if taman_hari == semua_lbl else o[o["park_name"] == taman_hari]
                hr = (oh.assign(hari=oh["day_of_week"].map(t.hari_map()).fillna(oh["day_of_week"]))
                        .groupby("hari")["crowd_level_pct"].mean().reindex(t.urutan_hari()).dropna())
                t.temuan(t.tr(f"Paling tinggi pada hari {teratas(hr.round(1))}",
                              f"Highest on {teratas(hr.round(1))}"))
            with gr:
                fig = go.Figure(go.Bar(x=hr.index, y=hr.values, marker_cornerradius=6,
                                       marker_color=[t.UTAMA if v == hr.max() else t.KONTEKS for v in hr.values],
                                       text=[t.persen(v) for v in hr.values], textposition="outside",
                                       cliponaxis=False, textfont_color=t.TEKS,
                                       hovertemplate="%{x}: %{y:.1f}%<extra></extra>"))
                fig = t.gaya(fig, 300, legenda=False)
                fig.update_yaxes(range=[0, hr.max() * 1.22], showticklabels=False, showgrid=False)
                t.tampil(fig)
        with tab2:
            gr, teks = t.isi_bagian(True)
            om = o.groupby("park_name")["operating_minutes_observed"].mean().dropna().reset_index()
            with teks:
                opsi_sat = [t.tr("Jam", "Hours"), t.tr("Menit", "Minutes")]
                satuan = st.segmented_control(t.tr("Satuan", "Unit"), opsi_sat, default=opsi_sat[0],
                                              key=f"cr_satuan_{t.bahasa()}") or opsi_sat[0]
            if om.empty:
                with teks:
                    t.temuan(t.tr("Tidak ada data jam operasional asli", "No observed operating hours data"))
            else:
                bagi, akhiran, des = ((60, t.tr("jam", "hrs"), 1) if satuan == opsi_sat[0]
                                      else (1, t.tr("menit", "min"), 0))
                om["nilai"] = om["operating_minutes_observed"] / bagi
                atas = om.loc[om["nilai"].idxmax()]
                with teks:
                    t.temuan(t.tr(f"{atas['park_name']} buka paling lama, {t.angka(atas['nilai'], des)} {akhiran}/hari",
                                  f"{atas['park_name']} opens longest, {t.angka(atas['nilai'], des)} {akhiran}/day"))
                    t.catatan(t.tr("Hanya data asli. Hari yang jamnya kosong di sumber tidak dihitung.",
                                   "Observed data only. Days with missing hours in source are excluded."))
                with gr:
                    fig = bar_urut(om, "park_name", "nilai",
                                   teks=[f"{t.angka(v, des)} {akhiran}" for v in om.sort_values("nilai")["nilai"]],
                                   tinggi=280)
                    t.tampil(fig)


# waktu tunggu wahana
def _pilih_taman_tunggu():
    st.session_state["wt_pilih"] = titik("wt_grafik_taman", "y")


def waktu_tunggu(d, info):
    t.atur_aksen("tunggu")
    wait = d["wait"]
    tahun = sorted(wait["year"].unique())
    tm_all = sorted(wait["park_name"].unique())
    with t.bar_atas(t.tr("Waktu Tunggu Wahana", "Ride Wait Times"), info) as (tengah, lain):
        th = filter_tahun(tengah, "wt_tahun", tahun, boleh_semua=False, default=str(tahun[0]))
        with lain:
            tm = st.multiselect(t.tr("Taman", "Park"), tm_all, default=tm_all, key="wt_taman")
            arsip = st.toggle(t.tr("Ikutkan wahana arsip", "Include archived rides"), value=True, key="wt_arsip")
    w = wait[(wait["year"] == th) & wait["park_name"].isin(tm)]
    if not arsip:
        w = w[w["ride_status"] == "Active"]
    if w.empty:
        t.kosong()
        return

    mx = w.loc[w["max_wait_minutes"].idxmax()]
    n60 = int((w["avg_wait_minutes"] >= 60).sum())
    per_taman = w.groupby("park_name")["avg_wait_minutes"].mean()
    lama = w.loc[w["avg_wait_minutes"].idxmax()]
    sat = t.tr("menit", "min")
    t.ringkasan_atas(
        t.tr("Wahana mana yang antreannya paling lama,", "Which rides have the longest waits,"),
        t.tr("dan di taman mana?", "and in which park?"),
        t.tr(
            f"{lama['ride_name']} mencatat rata-rata antrean terlama ({t.angka(lama['avg_wait_minutes'])} {sat}), "
            f"sedangkan waktu tunggu puncak tertinggi berada di {mx['ride_name']} ({th}).",
            f"{lama['ride_name']} records the longest average wait ({t.angka(lama['avg_wait_minutes'])} {sat}), "
            f"while peak wait time is highest at {mx['ride_name']} ({th}).",
        ))

    with t.papan():
        t.tiket("Average Wait Time", f"{t.angka(w['avg_wait_minutes'].mean())} {sat}",
                t.tr(f"Rata-rata {t.angka(len(w))} wahana.", f"Average of {t.angka(len(w))} rides."),
                ikon_kpi="schedule", definisi=definisi("Average Wait Time"))
        t.tiket("Max Wait Time", f"{t.angka(mx['max_wait_minutes'])} {sat}",
                f"{mx['ride_name']} ({mx['park_name']}).", ikon_kpi="hourglass_top",
                definisi=definisi("Max Wait Time"))
        t.tiket("Wahana rata-rata 60 menit atau lebih", t.angka(n60),
                t.tr("Prioritas pengaturan antrean.", "Queue management priority."),
                sorot=n60 > 0, ikon_kpi="warning",
                definisi=t.tr("Jumlah wahana dengan rata-rata waktu tunggu 60 menit atau lebih.",
                              "Number of rides with an average wait time of 60 minutes or more."))
        t.tiket("Taman dengan tunggu terlama", per_taman.idxmax(),
                t.tr(f"Rata-rata {t.angka(per_taman.max())} {sat} per wahana.",
                     f"Average {t.angka(per_taman.max())} {sat} per ride."),
                ikon_kpi="attractions",
                definisi=t.tr("Taman dengan rata-rata waktu tunggu wahana paling tinggi.",
                              "Park with highest average ride wait time."))

    with t.bagian(t.tr("Wahana mana yang antreannya paling lama?", "Which rides have the longest waits?")):
        gr, teks = t.isi_bagian(True, (2.3, 1))
        with teks:
            opsi_u = [t.tr("Rata-rata", "Average"), t.tr("Maksimum", "Maximum")]
            urut_by = st.segmented_control(t.tr("Urutkan menurut", "Sort by"), opsi_u, default=opsi_u[0],
                                           key=f"wt_urut_{t.bahasa()}") or opsi_u[0]
            n = st.slider(t.tr("Jumlah wahana", "Number of rides"), 5, min(20, len(w)),
                          min(10, len(w)), key="wt_n") if len(w) > 5 else len(w)
            kolom = "avg_wait_minutes" if urut_by == opsi_u[0] else "max_wait_minutes"
            top = w.nlargest(n, kolom).sort_values(kolom)
            satu = top.iloc[-1]
            t.temuan(f"{satu['ride_name']}, {urut_by.lower()} {t.angka(satu[kolom])} {sat}",
                     negatif=satu["avg_wait_minutes"] >= 60)
            lbl_maks = t.tr("Maksimum", "Maximum")
            t.legenda([
                (t.kotak_warna(t.SOROT), t.tr("Rata-rata 60+ menit", "Avg 60+ min")),
                (t.kotak_warna(t.UTAMA_MUDA), t.tr("Rata-rata di bawah 60 menit", "Avg under 60 min")),
                (t.kotak_warna(t.TEKS, "tw-h-3.5 tw-w-[3px] tw-rounded"), lbl_maks),
            ])
            t.catatan(t.tr("Batang merah menandai wahana dengan rata-rata 60 menit atau lebih, sedangkan garis tegak "
                           "gelap adalah waktu tunggu maksimum. Arahkan kursor untuk melihat nama taman.",
                           "Burgundy bars mark rides averaging 60+ minutes; dark vertical markers show maximum wait. "
                           "Hover to view the park name."))
        with gr:
            warna_batang = [t.SOROT if v >= 60 else t.UTAMA_MUDA for v in top["avg_wait_minutes"]]
            warna_teks = ["#FFFFFF" if v >= 60 else t.TEKS for v in top["avg_wait_minutes"]]
            fig = go.Figure()
            fig.add_bar(x=top["avg_wait_minutes"], y=top["ride_name"], orientation="h", name=opsi_u[0],
                        marker_color=warna_batang,
                        marker_cornerradius=6, customdata=top["park_name"], showlegend=False,
                        text=[f"{t.angka(v)}" for v in top["avg_wait_minutes"]], textposition="inside",
                        insidetextanchor="end", textfont=dict(color=warna_teks),
                        hovertemplate=f"%{{y}} (%{{customdata}})<br>{opsi_u[0].lower()} %{{x}} {sat}<extra></extra>")
            for _, b in top.iterrows():
                fig.add_shape(type="line", x0=b["avg_wait_minutes"], x1=b["max_wait_minutes"], y0=b["ride_name"],
                              y1=b["ride_name"], line=dict(color="#C9C4D2", width=1.5, dash="dot"))
            pref_m = t.tr("maks", "max")
            fig.add_scatter(x=top["max_wait_minutes"], y=top["ride_name"], mode="markers+text", name=lbl_maks,
                            marker=dict(color=t.TEKS, size=18, symbol="line-ns", line=dict(width=3, color=t.TEKS)),
                            text=[f"{pref_m} {t.angka(v)}" for v in top["max_wait_minutes"]], textposition="middle right",
                            textfont=dict(size=11.5, color=t.TEKS), cliponaxis=False, showlegend=False,
                            hovertemplate=f"%{{y}}<br>{lbl_maks.lower()} %{{x}} {sat}<extra></extra>")
            fig = t.gaya(fig, 80 + 38 * n, x=t.tr("Waktu tunggu (menit)", "Wait time (minutes)"),
                         legenda=False, sumbu_nilai="x")
            fig.update_xaxes(range=[0, top["max_wait_minutes"].max() * 1.18])
            fig.update_layout(uniformtext_minsize=11, uniformtext_mode="show", bargap=0.3)
            t.tampil(fig)

    pilih = st.session_state.get("wt_pilih")
    with t.bagian(t.tr("Taman mana yang antreannya paling lama?", "Which park has the longest waits?"),
                  t.tr("Klik batang taman untuk menyaring daftar wahana di bagian berikutnya.",
                       "Click a park bar to filter the ride list below.")):
        teks, gr = t.isi_bagian(False)
        with gr:
            urut = per_taman.sort_values()
            fig = go.Figure(go.Bar(x=urut.values, y=urut.index, orientation="h", marker_cornerradius=6,
                                   marker_color=[t.UTAMA if (k == pilih or (not pilih and v == urut.max())) else t.KONTEKS
                                                 for k, v in urut.items()],
                                   text=[f"{t.angka(v)} {sat}" for v in urut.values], textposition="outside",
                                   cliponaxis=False, textfont_color=t.TEKS,
                                   hovertemplate=f"%{{y}}: %{{x:.0f}} {sat}<extra></extra>"))
            fig = t.gaya(fig, 280, x=t.tr("Rata-rata waktu tunggu (menit)", "Average wait time (min)"),
                         legenda=False, sumbu_nilai="x")
            fig.update_xaxes(range=[0, urut.max() * 1.4])
            t.tampil(fig, key="wt_grafik_taman", on_select=_pilih_taman_tunggu, selection_mode="points")
        with teks:
            t.temuan(f"{per_taman.idxmax()} {t.tr('paling lama', 'longest')}, {t.angka(per_taman.max())} {sat}")
            if pilih:
                t.catatan(t.tr(f"Daftar wahana di bawah sedang disaring untuk {pilih}.",
                               f"Ride list below is filtered to {pilih}."))
                st.button(t.tr("Tampilkan semua taman", "Show all parks"), icon=":material/restart_alt:", key="wt_reset",
                          on_click=lambda: st.session_state.update(wt_pilih=None))

    with t.bagian(t.tr("Bagaimana daftar lengkap wahananya?", "Full ride wait time list"),
                  t.tr("Ketik nama wahana untuk mencari. Klik judul kolom untuk mengurutkan.",
                       "Type a ride name to search. Click column headers to sort.")):
        cari = st.text_input(t.tr("Cari wahana", "Search ride"), placeholder=t.tr("Contoh: Slinky", "Example: Slinky"),
                             key="wt_cari", icon=":material/search:")
        tb = w if not pilih else w[w["park_name"] == pilih]
        if cari:
            tb = tb[tb["ride_name"].str.contains(cari, case=False)]
        tb_tampil = (tb.sort_values("avg_wait_minutes", ascending=False)
                       [["park_name", "ride_name", "ride_status", "avg_wait_minutes", "max_wait_minutes"]].copy())
        tb_tampil["ride_status"] = tb_tampil["ride_status"].map(lambda x: t.nilai_kolom("ride_status", x))
        st.dataframe(tb_tampil,
                     hide_index=True, width="stretch", height=340, column_config={
                         "park_name": t.tr("Taman", "Park"),
                         "ride_name": t.tr("Wahana", "Ride"),
                         "ride_status": t.tr("Status wahana", "Ride status"),
                         "avg_wait_minutes": st.column_config.ProgressColumn(
                             t.tr("Rata-rata (menit)", "Average (min)"), min_value=0,
                             max_value=int(w["max_wait_minutes"].max()), format="%d"),
                         "max_wait_minutes": st.column_config.NumberColumn(
                             t.tr("Maksimum (menit)", "Maximum (min)"), format="%d"),
                     })
        t.catatan(t.tr("Waktu tunggu di sumber hanya satu nilai per wahana per tahun. Data 2026 belum satu tahun "
                       "penuh. Wahana arsip adalah wahana yang sudah tidak beroperasi menurut sumber.",
                       "Source wait times have one value per ride per year. 2026 covers a partial year. "
                       "Archived rides are rides no longer operating according to source."))


# bantuan
def kamus(d, info):
    t.atur_aksen("kamus")
    with t.bar_atas(t.tr("Bantuan", "Help"), info, filter_lain=False) as (tengah, _):
        cari = tengah.text_input(
            t.tr("Cari KPI", "Search KPI"),
            placeholder=t.tr("Contoh: Operating Minutes, kepadatan, pendapatan",
                             "Example: Operating Minutes, crowd, revenue"),
            key="km_cari", icon=":material/search:", label_visibility="collapsed")
    ket_sumber = (t.tr("PostgreSQL (schema mart, akun vl_viewer)", "PostgreSQL (mart schema, vl_viewer)")
                  if info.get("mode") == "langsung"
                  else t.tr("Salinan data mart (hasil ekspor pipeline)", "Data mart snapshot (pipeline export)"))
    t.ringkasan_atas(
        t.tr("Bingung membaca angka?", "Need help reading the metrics?"),
        t.tr("Cari artinya di sini.", "Find definitions here."),
        t.tr(
            f"Semua KPI dihitung dari data mart. Data terakhir diperbarui {t.waktu_orlando(info.get('mart_diperbarui'))}.",
            f"All KPIs are computed from the data mart. Last updated {t.waktu_orlando(info.get('mart_diperbarui'))}.",
        ),
        chip=[(f"{len(kamus_aktif())} KPI", False),
              (t.tr("5 halaman analisis", "5 analysis pages"), False),
              (ket_sumber, False)])
    with t.bagian(t.tr("Apa definisi setiap KPI?", "What does each KPI mean?"),
                  t.tr("Klik nama KPI untuk membuka cara hitung dan sumbernya.",
                       "Click a KPI to view its formula and source.")):
        df = pd.DataFrame(kamus_aktif(), columns=["KPI", "Arti", "Cara hitung", "Sumber", "Halaman"])
        if cari:
            q = cari.lower()
            df = df[df.apply(lambda r: q in " ".join(r.astype(str)).lower()
                             or q in t.nama_kpi(r["KPI"])[0].lower()
                             or q in t.nama_kpi(r["KPI"])[1].lower(), axis=1)]
        if df.empty:
            t.catatan(t.tr("Tidak ada KPI yang cocok dengan kata kunci itu.", "No KPI matches that keyword."))
        kiri, kanan = st.columns(2, gap="large")
        lbl_hitung = t.tr("Cara hitung", "Formula")
        lbl_sumber = t.tr("Sumber", "Source")
        lbl_hal = t.tr("Dipakai di halaman", "Used on pages")
        for i, (_, r) in enumerate(df.iterrows()):
            nama_tampil, nama_resmi = t.nama_kpi(r["KPI"])
            judul_kpi = (f"**{nama_tampil}** (*{nama_resmi}*)"
                         if t.bahasa() == "id" and nama_tampil.lower() != nama_resmi.lower()
                         else f"**{nama_tampil}**")
            with (kiri if i % 2 == 0 else kanan):
                with st.expander(judul_kpi, icon=":material/insights:"):
                    st.markdown(f"{r['Arti']}.  \n**{lbl_hitung}:** `{r['Cara hitung']}`  \n"
                                f"**{lbl_sumber}:** {r['Sumber']}  \n**{lbl_hal}:** {r['Halaman']}")
    with t.bagian(t.tr("Apa yang perlu diketahui tentang datanya?", "What should you know about the data?")):
        teks, tabel = t.isi_bagian(True, (1, 1))
        with teks:
            t.kartu_info([
                ("database", t.tr("Tiga sumber data", "Three data sources"),
                 t.tr("Booking (5.000 baris), kalender kepadatan harian, dan statistik waktu tunggu tahunan, "
                      "sudah lewat ETL dan validasi.",
                      "Bookings (5,000 rows), daily crowd calendar, and annual wait time stats, all ETL-validated.")),
                ("payments", t.tr("Mata uang USD", "USD currency"),
                 t.tr("Mata uang tidak tercantum di sumber, jadi diasumsikan USD.",
                      "Currency is unspecified in source and assumed to be USD.")),
                ("groups", t.tr("Kepadatan berupa indeks", "Crowd is an index"),
                 t.tr("Angka kepadatan adalah indeks dari sumber, bukan jumlah pengunjung.",
                      "Crowd level is a source index, not visitor headcount.")),
                ("badge", t.tr("Nama asli taman", "Original park names"),
                 t.tr("Nama taman di sumber disimpan di kolom source_park_name untuk audit.",
                      "Original park names are preserved in source_park_name for audit.")),
                ("schedule", t.tr("Jam buka yang kosong", "Missing operating hours"),
                 t.tr("Diisi median saat ETL, tetapi tidak dihitung pada KPI lama taman buka.",
                      "Imputed with median in ETL, but excluded from the Operating Minutes KPI.")),
                ("hourglass_top", t.tr("Waktu tunggu tahunan", "Annual wait times"),
                 t.tr("Satu nilai per wahana per tahun, dan data 2026 belum satu tahun penuh.",
                      "One value per ride per year; 2026 covers a partial year.")),
            ])
        with tabel:
            s, o, w = d["sales"], d["ops"], d["wait"]
            status_val = ({"SUCCESS": t.tr("Berhasil", "Success"), "FAILED": t.tr("Gagal", "Failed")}
                          .get(info.get("status_validasi"), info.get("status_validasi") or "-"))
            status = pd.DataFrame([
                (t.tr("Sumber data dashboard", "Dashboard data source"), ket_sumber),
                (t.tr("Data mart terakhir diperbarui", "Data mart last updated"),
                 t.waktu_orlando(info.get("mart_diperbarui"))),
                (t.tr("Hasil validasi terakhir", "Latest validation"), status_val),
                ("Booking", f"{t.angka(len(s))} {t.tr('baris', 'rows')}, {s['arrival_date'].min():%d/%m/%Y} "
                            f"{t.tr('sampai', 'to')} {s['arrival_date'].max():%d/%m/%Y}"),
                (t.tr("Kepadatan harian", "Daily crowd"), f"{t.angka(len(o))} {t.tr('baris', 'rows')}, "
                            f"{o['full_date'].min():%d/%m/%Y} {t.tr('sampai', 'to')} {o['full_date'].max():%d/%m/%Y}"),
                (t.tr("Waktu tunggu", "Wait times"), f"{t.angka(len(w))} {t.tr('baris', 'rows')}, "
                            f"{t.tr('tahun', 'years')} {t.tr(' dan ', ' and ').join(str(x) for x in sorted(w['year'].unique()))}"),
            ], columns=[t.tr("Keterangan", "Item"), t.tr("Nilai", "Value")])
            st.dataframe(status, hide_index=True, width="stretch", height=240)
