import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

import tampilan as t

# kamus kpi
KAMUS = [
    ("Total Revenue", "Jumlah seluruh revenue booking", "SUM(total_revenue)", "v_sales_revenue",
     "Ringkasan, Penjualan"),
    ("Average Revenue per Booking", "Revenue rata-rata satu booking", "SUM(total_revenue) / COUNT(booking_id)",
     "v_sales_revenue", "Penjualan"),
    ("Revenue Mix", "Porsi tiket, hotel, dan add-on terhadap total revenue",
     "SUM(komponen) / SUM(total_revenue) x 100", "v_sales_revenue", "Ringkasan, Penjualan"),
    ("Revenue per Tamu", "Revenue dibagi jumlah tamu", "SUM(total_revenue) / SUM(total_guests)",
     "v_sales_revenue", "Penjualan"),
    ("Promo Validity Rate", "Booking berpromo yang memenuhi aturan dibagi seluruh booking berpromo",
     "SUM(promo_valid_flag) / COUNT(booking berpromo) x 100", "v_sales_revenue", "Ringkasan, Promo"),
    ("Average Crowd Level", "Rata-rata indeks kepadatan harian (0 sampai 100)", "AVG(crowd_level_pct)",
     "v_park_operations", "Ringkasan, Crowd"),
    ("Rainy-Day Crowd Difference", "Selisih crowd hari hujan dan tidak hujan",
     "AVG(crowd | hujan) - AVG(crowd | tidak hujan)", "v_park_operations", "Crowd"),
    ("Operating Minutes", "Rata-rata lama taman buka per hari, tanpa data hasil imputasi",
     "AVG(operating_minutes_observed)", "v_park_operations", "Crowd"),
    ("Average Wait Time", "Rata-rata waktu tunggu tahunan wahana", "AVG(avg_wait_minutes)", "v_wait_time",
     "Ringkasan, Waktu Tunggu"),
    ("Max Wait Time", "Waktu tunggu maksimum tertinggi", "MAX(max_wait_minutes)", "v_wait_time",
     "Waktu Tunggu"),
]
DEF = {k[0]: f"{k[1]}. Cara hitung: {k[2]}." for k in KAMUS}


# filter
def filter_tahun(wadah, key, tahun, boleh_semua=True, default=None):
    pilihan = (["Semua"] if boleh_semua else []) + [str(x) for x in tahun]
    awal = default or pilihan[0]
    nilai = wadah.segmented_control("Tahun", pilihan, default=awal, key=key)
    nilai = nilai or awal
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


def bar_urut(df, kat, nilai, sorot_atas=True, teks=None, tinggi=None, warna_sorot=None):
    df = df.sort_values(nilai, ascending=True)
    if set(df[kat]).issubset(t.WARNA_TAMAN):
        warna = [t.WARNA_TAMAN[k] for k in df[kat]]
    else:
        warna = [t.KONTEKS] * len(df)
        if sorot_atas and len(df):
            warna[-1] = warna_sorot or t.UTAMA
    fig = go.Figure(go.Bar(x=df[nilai], y=df[kat], orientation="h", marker_color=warna,
                           marker_cornerradius=8, text=teks if teks is not None else None,
                           textposition="outside", cliponaxis=False))
    fig.update_traces(hovertemplate="%{y}: %{x:,.0f}<extra></extra>")
    fig = t.gaya(fig, tinggi or max(240, 40 * len(df) + 70), legenda=False, sumbu_nilai="x")
    if len(df) and teks is not None:
        fig.update_xaxes(range=[0, df[nilai].max() * 1.38])
    return fig


def enam_bulan(df, kolom_tgl, kolom_nilai, agg="sum"):
    g = df.groupby(df[kolom_tgl].dt.to_period("M"))[kolom_nilai].agg(agg).tail(6)
    return [float(v) for v in g.values], [t.label_bulan(p.to_timestamp()) for p in g.index]


def teratas(seri):
    puncak = seri.max()
    nama = [str(x) for x in seri[seri == puncak].index]
    return " dan ".join(nama)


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
    t.spanduk("Ringkasan Eksekutif", "Executive Leadership",
              "gambaran umum revenue, promo, crowd, dan waktu tunggu", "space_dashboard")
    sales, ops, wait = d["sales"], d["ops"], d["wait"]
    with t.bilah_filter(info, [2.2, 2]) as kol:
        th = filter_tahun(kol[0], "rk_tahun", sorted(sales["arrival_year"].unique()))
        with kol[1]:
            t.catatan("Arahkan kursor ke ikon (i) untuk melihat definisi. Klik kartu untuk membuka rinciannya.")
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
    mini_rev, lbl_rev = enam_bulan(s, "arrival_date", "total_revenue")
    mini_cr, lbl_cr = enam_bulan(o, "full_date", "crowd_level_pct", "mean")

    with t.papan(5):
        t.tiket("Total Revenue", t.uang_ringkas(total), f"Dari {t.angka(len(s))} booking.",
                tautan="penjualan", nama_tautan="Penjualan", ikon_kpi="payments", definisi=DEF["Total Revenue"],
                mini=mini_rev, mini_label=lbl_rev)
        t.tiket("Revenue Mix (tiket)", t.persen(mix_tiket, 0),
                f"Hotel {t.persen(s['hotel_revenue'].sum() / total * 100, 0)}, "
                f"add-on {t.persen(s['addon_revenue'].sum() / total * 100, 0)}.",
                tautan="penjualan", nama_tautan="Penjualan", ikon_kpi="donut_large", definisi=DEF["Revenue Mix"])
        t.tiket("Promo Validity Rate", t.persen(pvr), f"{t.angka(tinjau)} booking perlu ditinjau.",
                sorot=pvr is not None and pvr < 90, tautan="promo", nama_tautan="Validitas Promo",
                ikon_kpi="sell", definisi=DEF["Promo Validity Rate"], pesan_sorot="Di bawah 90%.")
        t.tiket("Average Crowd Level", t.persen(o["crowd_level_pct"].mean()),
                f"Terpadat {crowd_taman.idxmax()}.", tautan="crowd", nama_tautan="Crowd",
                ikon_kpi="groups", definisi=DEF["Average Crowd Level"], mini=mini_cr, mini_label=lbl_cr)
        if w.empty:
            t.tiket("Average Wait Time", "-", "Tidak ada data.", ikon_kpi="schedule")
        else:
            lama = w.loc[w["avg_wait_minutes"].idxmax()]
            t.tiket("Average Wait Time", f"{t.angka(w['avg_wait_minutes'].mean())} menit",
                    f"Wahana terlama {t.angka(lama['avg_wait_minutes'])} menit.",
                    tautan="waktu-tunggu", nama_tautan="Waktu Tunggu", ikon_kpi="schedule",
                    definisi=DEF["Average Wait Time"])

    item = []
    fr = s[s["promotion"] == "Florida Resident"]
    fr_bad = fr[fr["promo_valid_flag"] == 0]
    if len(fr):
        item.append(dict(
            judul="Promo Florida Resident dipakai tamu luar Florida",
            isi=f"{t.angka(len(fr_bad))} dari {t.angka(len(fr))} booking promo ini berasal dari tamu di luar "
                f"Florida, dengan revenue {t.uang(fr_bad['total_revenue'].sum())}. Aturan pemakaian promo "
                f"perlu ditinjau.",
            siapa="Revenue Management dan Marketing", tautan="promo", nama_tautan="Validitas Promo"))
    cb = o.groupby(o["full_date"].dt.month)["crowd_level_pct"].mean()
    item.append(dict(
        judul=f"Crowd memuncak di bulan {t.BULAN[cb.idxmax() - 1]}",
        isi=f"Rata-rata crowd tertinggi pada bulan {t.BULAN[cb.idxmax() - 1]} ({t.persen(cb.max())}) dan "
            f"terendah pada bulan {t.BULAN[cb.idxmin() - 1]} ({t.persen(cb.min())}). Pola ini bisa dipakai "
            f"untuk menyusun jadwal staf.",
        siapa="Park Operations", tautan="crowd", nama_tautan="Crowd"))
    if not w.empty:
        n60 = int((w["avg_wait_minutes"] >= 60).sum())
        item.append(dict(
            judul=f"{n60} wahana antre 60 menit atau lebih",
            isi="Wahana dengan rata-rata tunggu 60 menit atau lebih jadi prioritas pengaturan antrean.",
            siapa="Guest Experience", tautan="waktu-tunggu", nama_tautan="Waktu Tunggu"))

    kiri, kanan = st.columns([1.65, 1], gap="large")
    with kiri:
        with t.panel(sorot=True):
            judul = st.empty()
            ukuran = st.segmented_control("Tampilkan", ["Revenue", "Jumlah booking"], default="Revenue",
                                          key="rk_ukuran") or "Revenue"
            bln = (s.assign(bulan=s["arrival_date"].dt.to_period("M").dt.to_timestamp())
                    .groupby("bulan").agg(revenue=("total_revenue", "sum"), booking=("booking_id", "count"))
                    .reset_index())
            if ukuran == "Revenue":
                bln["nilai"] = bln["revenue"] / 1e6
                tampil_nilai, sumbu, fmt = [t.uang(v) for v in bln["revenue"]], "Revenue (juta USD)", ",.1f"
                label_puncak = t.uang_ringkas(bln.loc[bln["nilai"].idxmax(), "revenue"])
                puncak = bln.loc[bln["nilai"].idxmax()]
                kalimat = f"Revenue tertinggi pada {t.label_bulan(puncak['bulan'])} ({t.uang(puncak['revenue'])})"
                ket = "Total revenue menurut bulan kedatangan tamu."
            else:
                bln["nilai"] = bln["booking"]
                tampil_nilai, sumbu, fmt = [f"{t.angka(v)} booking" for v in bln["booking"]], "Jumlah booking", ",.0f"
                puncak = bln.loc[bln["nilai"].idxmax()]
                label_puncak = t.angka(puncak["booking"])
                kalimat = f"Booking terbanyak pada {t.label_bulan(puncak['bulan'])} ({t.angka(puncak['booking'])} booking)"
                ket = "Jumlah booking menurut bulan kedatangan tamu."
            with judul.container():
                t.judul_grafik(f"{ukuran} per bulan", kalimat, ket)
            fig = go.Figure(go.Scatter(x=bln["bulan"], y=bln["nilai"], mode="lines+markers",
                                       line=dict(color=t.UTAMA, width=3, shape="spline"),
                                       fill="tozeroy", fillcolor="rgba(138,108,209,.14)",
                                       marker=dict(size=7, color=t.UTAMA),
                                       customdata=[[t.label_bulan(b), v] for b, v in zip(bln["bulan"], tampil_nilai)],
                                       hovertemplate="%{customdata[0]}: %{customdata[1]}<extra></extra>"))
            fig.add_scatter(x=[puncak["bulan"]], y=[puncak["nilai"]], mode="markers+text",
                            marker=dict(size=15, color=t.PINK, line=dict(color="#FFFFFF", width=3)),
                            text=[label_puncak], textposition="top center",
                            textfont=dict(size=13, color=t.TEKS), showlegend=False, hoverinfo="skip")
            fig = t.gaya(fig, 340, x="Bulan kedatangan", y=sumbu, legenda=False)
            fig.update_yaxes(range=[0, bln["nilai"].max() * 1.22], tickformat=fmt)
            tik = bln["bulan"].iloc[::3]
            fig.update_xaxes(tickvals=tik, ticktext=[t.label_bulan(b) for b in tik])
            fig.update_layout(hovermode="x unified")
            t.tampil(fig)
    with kanan:
        with t.panel():
            t.subjudul("Perlu ditindaklanjuti", "notification_important")
            t.catatan(f"{len(item)} hal. Gulir untuk melihat semuanya.")
            with st.container(height=420, border=False):
                for it in item:
                    t.kartu_tindak(it)

    tabel = tabel_taman(o, w)
    daftar = tabel["Taman"].tolist()
    if st.session_state.get("rk_pilih") not in daftar:
        st.session_state["rk_pilih"] = daftar[0]

    with t.panel():
        t.judul_grafik("Ringkasan per taman", "Klik satu baris untuk melihat rincian taman itu di bawah",
                       "Urut dari crowd tertinggi. Selisih hujan adalah rata-rata crowd hari hujan dikurangi "
                       "hari tidak hujan, bukan bukti sebab-akibat. Klik judul kolom untuk mengurutkan.")
        st.dataframe(
            tabel.drop(columns=["crowd_angka"]), hide_index=True, width="stretch",
            on_select=lambda: _pilih_taman_tabel(daftar), selection_mode="single-row", key="rk_tabel_taman",
            column_config={
                "Taman": st.column_config.TextColumn(width=150),
                "Rata-rata crowd": st.column_config.ProgressColumn("Crowd", min_value=0, max_value=100,
                                                                   format="%.1f%%", width=150),
                "Bulan terpadat": st.column_config.TextColumn("Bulan terpadat", width=120),
                "Selisih saat hujan": st.column_config.TextColumn("Selisih hujan", width=110),
                "Jam buka per hari": st.column_config.TextColumn("Jam buka", width=90),
                "Rata-rata tunggu": st.column_config.TextColumn("Tunggu", width=90),
                "Antrean rata-rata terlama": st.column_config.TextColumn("Wahana antrean terlama"),
            })

    kiri, kanan = st.columns([1, 1.25], gap="large")
    with kiri:
        with t.panel():
            t.judul_grafik("Average Crowd Level per taman", f"{teratas(crowd_taman.round(1))} paling padat",
                           "Klik batang taman untuk melihat rinciannya di sebelah kanan. Skala tetap 0 sampai 100.")
            ct = crowd_taman.sort_values()
            pilih = st.session_state["rk_pilih"]
            fig = go.Figure(go.Bar(
                x=ct.values, y=ct.index, orientation="h", marker_cornerradius=10,
                marker_color=[t.WARNA_TAMAN.get(k, t.UTAMA) for k in ct.index],
                marker_line=dict(color=[t.TEKS if k == pilih else "rgba(0,0,0,0)" for k in ct.index], width=2.5),
                text=[t.persen(v) for v in ct.values], textposition="outside", cliponaxis=False,
                hovertemplate="%{y}: %{x:.1f}%<br>Klik untuk melihat rincian<extra></extra>"))
            fig = t.gaya(fig, 330, x="Average Crowd Level (%)", legenda=False, sumbu_nilai="x")
            fig.update_xaxes(range=[0, 100])
            t.tampil(fig, key="rk_grafik_taman", on_select=_pilih_taman_grafik, selection_mode="points")
            t.catatan(f"Rata-rata semua taman {t.persen(o['crowd_level_pct'].mean())}. Crowd level adalah "
                      f"indeks dari sumber, bukan jumlah pengunjung.")
    with kanan:
        with t.panel(sorot=True):
            rincian_taman(st.session_state["rk_pilih"], o, w)


def tabel_taman(o, w):
    crowd = o.groupby("park_name")["crowd_level_pct"].mean().sort_values(ascending=False)
    baris = []
    for taman, nilai in crowd.items():
        ot = o[o["park_name"] == taman]
        per_bln = ot.groupby(ot["full_date"].dt.to_period("M"))["crowd_level_pct"].mean()
        hujan = ot.loc[ot["is_rainy"], "crowd_level_pct"].mean() - ot.loc[~ot["is_rainy"], "crowd_level_pct"].mean()
        wt = w[w["park_name"] == taman]
        lama = "-" if wt.empty else wt.loc[wt["avg_wait_minutes"].idxmax(), "ride_name"]
        baris.append({
            "Taman": taman,
            "Rata-rata crowd": round(nilai, 1),
            "crowd_angka": nilai,
            "Bulan terpadat": t.label_bulan(per_bln.idxmax().to_timestamp()),
            "Selisih saat hujan": t.poin(hujan),
            "Jam buka per hari": f"{t.angka(ot['operating_minutes_observed'].mean() / 60, 1)} jam",
            "Rata-rata tunggu": "-" if wt.empty else f"{t.angka(wt['avg_wait_minutes'].mean())} menit",
            "Antrean rata-rata terlama": lama,
        })
    return pd.DataFrame(baris)


def rincian_taman(taman, o, w):
    warna = t.WARNA_TAMAN.get(taman, t.UTAMA)
    ot = o[o["park_name"] == taman]
    wt = w[w["park_name"] == taman]
    t.judul_grafik(f"Rincian {taman}", "Pilih tab untuk berpindah tampilan")
    tab1, tab2 = st.tabs([":material/calendar_month: Crowd per bulan", ":material/schedule: 5 wahana terlama"])
    with tab1:
        cb = ot.groupby(ot["full_date"].dt.to_period("M"))["crowd_level_pct"].mean()
        fig = go.Figure(go.Bar(x=[t.label_bulan(p.to_timestamp()) for p in cb.index], y=cb.values,
                               marker_color=warna, marker_cornerradius=6,
                               hovertemplate="%{x}: %{y:.1f}%<extra></extra>"))
        fig = t.gaya(fig, 300, legenda=False)
        fig.update_yaxes(range=[0, 100], title_text="Crowd (%)")
        fig.update_xaxes(tickangle=-45)
        t.tampil(fig)
    with tab2:
        if wt.empty:
            t.catatan("Tidak ada data waktu tunggu untuk taman ini.")
        else:
            top = wt.groupby("ride_name")["avg_wait_minutes"].mean().nlargest(5).sort_values()
            fig = go.Figure(go.Bar(x=top.values, y=top.index, orientation="h", marker_color=warna,
                                   marker_cornerradius=8, text=[f"{t.angka(v)} menit" for v in top.values],
                                   textposition="outside", cliponaxis=False,
                                   hovertemplate="%{y}: %{x:.0f} menit<extra></extra>"))
            fig = t.gaya(fig, 300, legenda=False, sumbu_nilai="x", x="Rata-rata waktu tunggu (menit)")
            fig.update_xaxes(range=[0, top.max() * 1.45])
            t.tampil(fig)


# penjualan dan revenue
DIMENSI = {
    "Sales channel": "sales_channel",
    "Segmen tamu": "customer_segment",
    "Kategori resort": "resort_category",
    "Promosi": "promotion",
    "Event": "event_name",
    "Lama tiket (hari)": "ticket_days",
    "Musim": "arrival_season",
}


def penjualan(d, info):
    t.atur_aksen("penjualan")
    t.spanduk("Penjualan & Revenue", "Revenue Management & Sales, Finance, Resort",
              "Analisis 1 (tren dan komposisi revenue) dan Analisis 2 (channel, segmen, paket)", "payments")
    sales = d["sales"]
    ch_all = sorted(sales["sales_channel"].unique())
    rs_all = sorted(sales["resort_category"].unique())
    with t.bilah_filter(info, [2, 1.7, 1.7]) as kol:
        th = filter_tahun(kol[0], "pj_tahun", sorted(sales["arrival_year"].unique()))
        ch = kol[1].multiselect("Sales channel", ch_all, default=ch_all, key="pj_ch")
        rs = kol[2].multiselect("Kategori resort", rs_all, default=rs_all, key="pj_rs")
    s = saring_tahun(sales, "arrival_year", th)
    s = s[s["sales_channel"].isin(ch) & s["resort_category"].isin(rs)]
    if s.empty:
        t.kosong()
        return

    total = s["total_revenue"].sum()
    seg = s.groupby("customer_segment")["total_revenue"].mean()
    mini_rev, lbl_rev = enam_bulan(s, "arrival_date", "total_revenue")
    mini_tamu, lbl_tamu = enam_bulan(s, "arrival_date", "total_guests")
    with t.papan(4):
        t.tiket("Total Revenue", t.uang_ringkas(total), f"Dari {t.angka(len(s))} booking.",
                ikon_kpi="payments", definisi=DEF["Total Revenue"], mini=mini_rev, mini_label=lbl_rev)
        t.tiket("Average Revenue per Booking", t.uang(total / len(s)),
                f"Tertinggi segmen {seg.idxmax()} ({t.uang(seg.max())}).", ikon_kpi="receipt_long",
                definisi=DEF["Average Revenue per Booking"])
        t.tiket("Revenue per Tamu", t.uang(total / s["total_guests"].sum()),
                f"Rata-rata {t.angka(s['total_guests'].mean(), 1)} tamu per booking.", ikon_kpi="person",
                definisi=DEF["Revenue per Tamu"], mini=mini_tamu, mini_label=lbl_tamu)
        t.tiket("Revenue Mix", f"{t.persen(s['ticket_revenue'].sum() / total * 100, 0)} tiket",
                f"Hotel {t.persen(s['hotel_revenue'].sum() / total * 100, 0)}, "
                f"add-on {t.persen(s['addon_revenue'].sum() / total * 100, 0)}.", ikon_kpi="donut_large",
                definisi=DEF["Revenue Mix"])

    with t.panel(sorot=True):
        atas_kiri, atas_kanan = st.columns([3, 2], vertical_alignment="top")
        with atas_kanan:
            c1, c2 = st.columns(2)
            per = c1.segmented_control("Periode", ["Bulan", "Kuartal"], default="Bulan", key="pj_per") or "Bulan"
            bentuk = c2.segmented_control("Bentuk", ["Komponen", "Total"], default="Komponen",
                                          key="pj_bentuk") or "Komponen"
        kode = "M" if per == "Bulan" else "Q"
        g = (s.assign(periode=s["arrival_date"].dt.to_period(kode))
              .groupby("periode")[["ticket_revenue", "hotel_revenue", "addon_revenue"]].sum())
        g.index = [(t.label_bulan(p.to_timestamp()) if kode == "M" else f"K{p.quarter} {p.year}")
                   for p in g.index]
        g.columns = ["Tiket", "Hotel", "Add-on"]
        jml = g.sum(axis=1)
        with atas_kiri:
            t.judul_grafik(f"Revenue per {per.lower()}",
                           f"Revenue tertinggi pada {jml.idxmax()} ({t.uang(jml.max())})",
                           "Klik nama komponen di legenda untuk menyembunyikan atau menampilkannya.")
        if bentuk == "Komponen":
            panjang = g.reset_index(names="periode").melt("periode", var_name="komponen", value_name="revenue")
            fig = px.bar(panjang, x="periode", y="revenue", color="komponen",
                         color_discrete_map=t.WARNA_KOMPONEN,
                         category_orders={"komponen": ["Tiket", "Hotel", "Add-on"]})
            fig.update_traces(marker_cornerradius=4,
                              hovertemplate="%{x}<br>%{fullData.name}: $%{y:,.0f}<extra></extra>")
            fig = t.gaya(fig, 380, x=f"{per} kedatangan", y="Revenue (USD)")
        else:
            warna = [t.PINK if v == jml.max() else t.UTAMA_MUDA for v in jml.values]
            fig = go.Figure(go.Bar(x=jml.index, y=jml.values, marker_color=warna, marker_cornerradius=6,
                                   hovertemplate="%{x}: $%{y:,.0f}<extra></extra>"))
            fig = t.gaya(fig, 380, x=f"{per} kedatangan", y="Revenue (USD)", legenda=False)
        t.tampil(fig)
        t.tabel_angka(g.assign(Total=jml).map(t.uang))

    kiri, kanan = st.columns(2, gap="large")
    with kiri:
        with t.panel():
            tempat_judul = st.empty()
            dim = st.pills("Bandingkan menurut", list(DIMENSI), default=list(DIMENSI)[0],
                           key="pj_dim") or list(DIMENSI)[0]
            ukuran = st.pills("Ukuran", ["Total revenue", "Rata-rata per booking"], default="Total revenue",
                              key="pj_uk") or "Total revenue"
            kol = DIMENSI[dim]
            agg = "sum" if ukuran == "Total revenue" else "mean"
            b = s.groupby(kol)["total_revenue"].agg(agg).reset_index()
            b[kol] = b[kol].astype(str)
            atas = b.loc[b["total_revenue"].idxmax()]
            if agg == "sum":
                judul = (f"{atas[kol]} menyumbang revenue terbesar "
                         f"({t.persen(atas['total_revenue'] / total * 100)} dari total)")
            else:
                judul = f"Rata-rata per booking tertinggi: {atas[kol]} ({t.uang(atas['total_revenue'])})"
            with tempat_judul.container():
                t.judul_grafik("Perbandingan revenue", judul, "Pilih cara membandingkan dan ukurannya di bawah.")
            fig = bar_urut(b, kol, "total_revenue",
                           teks=[t.uang(v) for v in b.sort_values("total_revenue")["total_revenue"]],
                           warna_sorot=t.UTAMA, tinggi=max(330, 44 * len(b) + 70))
            fig.update_xaxes(title_text=f"{ukuran} (USD)")
            t.tampil(fig)
    with kanan:
        with t.panel():
            tempat = st.empty()
            mode = st.segmented_control("Tampilkan sebagai", ["Persen", "USD"], default="Persen",
                                        key="pj_mix") or "Persen"
            m = s.groupby("resort_category")[["ticket_revenue", "hotel_revenue", "addon_revenue"]].sum()
            mp = m.div(m.sum(axis=1), axis=0) * 100
            m.columns = mp.columns = ["Tiket", "Hotel", "Add-on"]
            with tempat.container():
                t.judul_grafik("Revenue Mix per kategori resort",
                               f"Porsi hotel paling besar pada kategori {mp['Hotel'].idxmax()} "
                               f"({t.persen(mp['Hotel'].max(), 0)})",
                               "Persen dari revenue kategori itu, atau nilainya dalam USD.")
            sumber = mp if mode == "Persen" else m
            mm = sumber.reset_index().melt("resort_category", var_name="komponen", value_name="nilai")
            label = (mm["nilai"].map(lambda v: t.persen(v, 0) if v >= 8 else "") if mode == "Persen"
                     else mm["nilai"].map(lambda v: t.uang_ringkas(v) if v >= sumber.values.max() * 0.08 else ""))
            fig = px.bar(mm, x="nilai", y="resort_category", color="komponen", orientation="h",
                         color_discrete_map=t.WARNA_KOMPONEN, text=label,
                         category_orders={"komponen": ["Tiket", "Hotel", "Add-on"]})
            fig.update_traces(textposition="inside", insidetextanchor="middle", textangle=0,
                              hovertemplate="%{y} %{fullData.name}: %{x:,.1f}<extra></extra>")
            fig.for_each_trace(lambda tr: tr.update(textfont_color=t.TEKS_KOMPONEN.get(tr.name, t.TEKS)))
            fig = t.gaya(fig, 420, x="Porsi revenue (%)" if mode == "Persen" else "Revenue (USD)", sumbu_nilai="x")
            if mode == "Persen":
                fig.update_xaxes(range=[0, 100])
            t.tampil(fig)

    with t.panel():
        atas_kiri, atas_kanan = st.columns([3, 1.2], vertical_alignment="top")
        with atas_kanan:
            uk_state = st.segmented_control("Ukuran", ["Revenue", "Jumlah booking"], default="Revenue",
                                            key="pj_state") or "Revenue"
        if uk_state == "Revenue":
            per_state = s.groupby("customer_state")["total_revenue"].sum().sort_values(ascending=False)
            teks, sumbu = [t.uang(v) for v in per_state.values], "Revenue (USD)"
            temuan = f"Tamu asal {teratas(per_state)} menghasilkan revenue terbesar"
        else:
            per_state = s.groupby("customer_state").size().sort_values(ascending=False)
            teks, sumbu = [t.angka(v) for v in per_state.values], "Jumlah booking"
            temuan = f"Tamu asal {teratas(per_state)} paling banyak memesan"
        with atas_kiri:
            t.judul_grafik(f"{uk_state} menurut state asal tamu", temuan,
                           f"{per_state.size} state, urut dari yang terbesar. Arahkan kursor ke batang untuk angka pastinya.")
        warna = [t.UTAMA if v == per_state.max() else t.KONTEKS for v in per_state]
        fig = go.Figure(go.Bar(x=per_state.index, y=per_state.values, marker_color=warna, marker_cornerradius=8,
                               text=teks, textposition="outside", cliponaxis=False,
                               hovertemplate="%{x}: %{y:,.0f}<extra></extra>"))
        fig = t.gaya(fig, 340, x="State asal tamu", y=sumbu, legenda=False)
        fig.update_yaxes(range=[0, per_state.max() * 1.2])
        t.tampil(fig)
    t.catatan("Mata uang tidak tercantum di data sumber dan diasumsikan USD. "
              "Tanggal yang dipakai adalah tanggal kedatangan tamu.")


# validitas promo
def promo(d, info):
    t.atur_aksen("promo")
    t.spanduk("Validitas Promo", "Revenue Management, Marketing & CRM",
              "Analisis 3 (berapa booking promo yang valid dan berapa yang perlu ditinjau)", "sell")
    sales = d["sales"]
    ch_all = sorted(sales["sales_channel"].unique())
    with t.bilah_filter(info, [2, 2.4]) as kol:
        th = filter_tahun(kol[0], "pr_tahun", sorted(sales["arrival_year"].unique()))
        ch = kol[1].multiselect("Sales channel", ch_all, default=ch_all, key="pr_ch")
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
    mini_bad, lbl_bad = enam_bulan(bad.assign(n=1), "arrival_date", "n") if len(bad) else ([], [])
    with t.papan(4):
        t.tiket("Promo Validity Rate", t.persen(pvr),
                f"{t.angka(len(p) - len(bad))} dari {t.angka(len(p))} booking berpromo valid.", sorot=pvr < 90,
                ikon_kpi="verified", definisi=DEF["Promo Validity Rate"], pesan_sorot="Di bawah 90%.")
        t.tiket("Valid khusus Florida Resident", t.persen(fr_rate),
                f"{t.angka(int(fr['promo_valid_flag'].sum()))} dari {t.angka(len(fr))} booking.",
                sorot=fr_rate is not None and fr_rate < 90, ikon_kpi="location_on",
                definisi="Promo Validity Rate yang dihitung khusus untuk promo Florida Resident.",
                pesan_sorot="Di bawah 90%.")
        t.tiket("Booking perlu ditinjau", t.angka(len(bad)), "Promo tidak sesuai aturan.",
                sorot=len(bad) > 0, ikon_kpi="fact_check",
                definisi="Booking berpromo yang tidak memenuhi aturan promo (promo_valid_flag = 0).",
                mini=mini_bad, mini_label=lbl_bad)
        t.tiket("Revenue booking perlu ditinjau", t.uang_ringkas(bad["total_revenue"].sum()),
                f"{t.persen(bad['total_revenue'].sum() / s['total_revenue'].sum() * 100)} dari total revenue.",
                ikon_kpi="payments", definisi="Jumlah total revenue dari booking yang perlu ditinjau.")

    kiri, kanan = st.columns(2, gap="large")
    with kiri:
        with t.panel():
            tempat = st.empty()
            mode = st.segmented_control("Tampilkan sebagai", ["Jumlah booking", "Persen"],
                                        default="Jumlah booking", key="pr_mode") or "Jumlah booking"
            v = (p.assign(status=p["promo_valid_flag"].map({1: "Valid", 0: "Perlu ditinjau"}))
                  .groupby(["promotion", "status"]).size().reset_index(name="booking"))
            v["persen"] = v["booking"] / v.groupby("promotion")["booking"].transform("sum") * 100
            bad_promo = v[v["status"] == "Perlu ditinjau"]["promotion"].unique()
            judul = ("Semua booking yang perlu ditinjau berasal dari promo "
                     + ", ".join(bad_promo)) if len(bad_promo) else "Semua booking berpromo valid"
            with tempat.container():
                t.judul_grafik("Status validitas per jenis promosi", judul,
                               "Klik Valid atau Perlu ditinjau di legenda untuk menyembunyikannya.")
            kolom = "booking" if mode == "Jumlah booking" else "persen"
            teks = (v["booking"].map(lambda x: t.angka(x) if x >= 150 else "") if kolom == "booking"
                    else v["persen"].map(lambda x: t.persen(x, 0) if x >= 8 else ""))
            fig = px.bar(v, x=kolom, y="promotion", color="status", orientation="h",
                         color_discrete_map={"Valid": t.UTAMA_MUDA, "Perlu ditinjau": t.SOROT}, text=teks,
                         category_orders={"status": ["Valid", "Perlu ditinjau"]})
            fig.update_traces(hovertemplate="%{y} %{fullData.name}: %{x:,.1f}<extra></extra>",
                              textposition="inside", insidetextanchor="middle", textangle=0)
            fig.for_each_trace(lambda tr: tr.update(textfont_color="#FFFFFF" if tr.name == "Perlu ditinjau" else t.TEKS))
            fig = t.gaya(fig, 360, x="Jumlah booking" if kolom == "booking" else "Persen booking (%)", sumbu_nilai="x")
            if kolom == "persen":
                fig.update_xaxes(range=[0, 100])
            t.tampil(fig)
    with kanan:
        with t.panel():
            if bad.empty:
                t.judul_grafik("Booking perlu ditinjau menurut state asal tamu",
                               "Tidak ada booking yang perlu ditinjau")
            else:
                hit = bad.groupby("customer_state").size()
                tempat = st.empty()
                n = st.slider("Jumlah state yang ditampilkan", 5, min(20, hit.size), min(10, hit.size),
                              key="pr_n") if hit.size > 5 else hit.size
                st_bad = hit.nlargest(n).reset_index(name="booking")
                with tempat.container():
                    t.judul_grafik("Booking perlu ditinjau menurut state asal tamu",
                                   f"Terbanyak dari {teratas(hit)} ({t.angka(hit.max())} booking)",
                                   "Jumlah booking promo Florida Resident dari tamu di luar Florida. "
                                   "Geser untuk mengubah jumlah state.")
                urut = st_bad.sort_values("booking")
                fig = go.Figure(go.Bar(x=urut["booking"], y=urut["customer_state"], orientation="h",
                                       marker_cornerradius=8,
                                       marker_color=[t.SOROT if v == hit.max() else t.SOROT_MUDA for v in urut["booking"]],
                                       text=[t.angka(x) for x in urut["booking"]], textposition="outside",
                                       cliponaxis=False, hovertemplate="%{y}: %{x} booking<extra></extra>"))
                fig = t.gaya(fig, max(300, 30 * n + 60), x="Jumlah booking", legenda=False, sumbu_nilai="x")
                fig.update_xaxes(range=[0, hit.max() * 1.2])
                t.tampil(fig)

    with t.panel():
        t.judul_grafik("Daftar booking yang perlu ditinjau",
                       f"{t.angka(len(bad))} booking, urut dari revenue terbesar",
                       "Cari menurut state atau Booking ID, lalu unduh untuk ditindaklanjuti tim terkait.")
        cari = st.text_input("Cari", placeholder="Contoh: CA atau B01210", key="pr_cari",
                             label_visibility="collapsed", icon=":material/search:")
        tabel = (bad.sort_values("total_revenue", ascending=False)
                    [["booking_id", "purchase_date", "arrival_date", "customer_state", "promotion",
                      "sales_channel", "resort_category", "total_revenue"]])
        if cari:
            q = cari.strip().upper()
            tabel = tabel[tabel["customer_state"].str.upper().eq(q) | tabel["booking_id"].str.upper().str.contains(q)]
        st.dataframe(tabel, hide_index=True, width="stretch", height=320, column_config={
            "booking_id": "Booking ID",
            "purchase_date": st.column_config.DateColumn("Tanggal beli", format="DD/MM/YYYY"),
            "arrival_date": st.column_config.DateColumn("Tanggal datang", format="DD/MM/YYYY"),
            "customer_state": "State",
            "promotion": "Promo",
            "sales_channel": "Channel",
            "resort_category": "Resort",
            "total_revenue": st.column_config.NumberColumn("Revenue (USD)", format="%.2f"),
        })
        st.download_button("Unduh daftar (CSV)", tabel.to_csv(index=False).encode("utf-8"),
                           "booking_perlu_ditinjau.csv", "text/csv", icon=":material/download:")
    t.catatan("Aturan validitas (T06 pada ETL): promo Florida Resident hanya valid kalau state "
              "asal tamu adalah FL. Promo lain tidak punya syarat state sehingga dianggap valid.")


# crowd dan operasional
KONDISI = [
    ("Akhir pekan", "is_weekend"),
    ("Hari libur", "is_holiday"),
    ("Hujan", "is_rainy"),
    ("Ada special event", "has_special_event"),
    ("Ada early entry", "has_early_entry"),
    ("Ada extended evening", "has_extended_evening"),
]


def crowd(d, info):
    t.atur_aksen("crowd")
    t.spanduk("Crowd & Operasional Taman", "Park Operations, Guest Experience",
              "Analisis 4 (taman mana yang paling padat dan bagaimana kondisi hari memengaruhi crowd)", "groups")
    ops = d["ops"]
    tm_all = sorted(ops["park_name"].unique())
    with t.bilah_filter(info, [2, 3]) as kol:
        th = filter_tahun(kol[0], "cr_tahun", sorted(ops["year"].unique()))
        tm = kol[1].multiselect("Taman", tm_all, default=tm_all, key="cr_taman")
    o = saring_tahun(ops, "year", th)
    o = o[o["park_name"].isin(tm)]
    if o.empty:
        t.kosong()
        return

    hujan = o.loc[o["is_rainy"], "crowd_level_pct"].mean()
    kering = o.loc[~o["is_rainy"], "crowd_level_pct"].mean()
    jam = o["operating_minutes_observed"].mean() / 60
    n_kosong = int(o["operating_minutes_missing"].sum())
    tgl = o.groupby(o["full_date"].dt.to_period("M"))["crowd_level_pct"].mean()
    mini_cr, lbl_cr = enam_bulan(o, "full_date", "crowd_level_pct", "mean")
    with t.papan(4):
        t.tiket("Average Crowd Level", t.persen(o["crowd_level_pct"].mean()),
                f"{t.angka(len(o))} hari-taman diamati.", ikon_kpi="groups", definisi=DEF["Average Crowd Level"],
                mini=mini_cr, mini_label=lbl_cr)
        t.tiket("Rainy-Day Crowd Difference", t.poin(hujan - kering),
                f"Hujan {t.persen(hujan)}, tidak hujan {t.persen(kering)}.", ikon_kpi="rainy",
                definisi=DEF["Rainy-Day Crowd Difference"])
        t.tiket("Operating Minutes", f"{t.angka(jam, 1)} jam/hari",
                f"{t.angka(n_kosong)} hari tanpa data jam tidak dihitung.", ikon_kpi="timer",
                definisi=DEF["Operating Minutes"])
        t.tiket("Bulan terpadat", t.label_bulan(tgl.idxmax().to_timestamp()),
                f"Rata-rata {t.persen(tgl.max())}.", ikon_kpi="calendar_month",
                definisi="Bulan dengan Average Crowd Level tertinggi pada filter ini.")

    with t.panel(sorot=True):
        atas_kiri, atas_kanan = st.columns([3, 2], vertical_alignment="top")
        with atas_kanan:
            c1, c2 = st.columns([1.4, 1])
            sumbu = c1.segmented_control("Kelompokkan per", ["Bulan", "Hari"], default="Bulan",
                                         key="cr_sumbu") or "Bulan"
            angka_on = c2.toggle("Tampilkan angka", value=True, key="cr_angka")
        urut = o.groupby("park_name")["crowd_level_pct"].mean().sort_values().index.tolist()
        if sumbu == "Bulan":
            hm = (o.assign(k=o["full_date"].dt.to_period("M").dt.to_timestamp())
                   .groupby(["park_name", "k"])["crowd_level_pct"].mean().reset_index())
            piv = hm.pivot(index="park_name", columns="k", values="crowd_level_pct").reindex(urut)
            label_x = [t.label_bulan(c) for c in piv.columns]
        else:
            hm = (o.assign(k=o["day_of_week"].map(t.HARI).fillna(o["day_of_week"]))
                   .groupby(["park_name", "k"])["crowd_level_pct"].mean().reset_index())
            piv = (hm.pivot(index="park_name", columns="k", values="crowd_level_pct").reindex(urut)
                     .reindex(columns=[h for h in t.URUTAN_HARI if h in set(hm["k"])]))
            label_x = list(piv.columns)
        with atas_kiri:
            t.judul_grafik(f"Crowd level per taman per {sumbu.lower()}",
                           f"{urut[-1]} paling padat hampir sepanjang periode",
                           "Arahkan kursor ke kotak untuk melihat angka pastinya.")
        skala = "".join(f'<span class="tw-h-3 tw-flex-1" style="background:{c}"></span>' for _, c in t.SKALA)
        t.html('<div class="tw-flex tw-flex-wrap tw-items-center tw-gap-3 tw-text-[0.84rem] tw-text-tinta">'
               '<span class="tw-font-bold">Keterangan warna</span><span>0 sepi</span>'
               f'<span class="tw-flex tw-w-64 tw-overflow-hidden tw-rounded-full">{skala}</span>'
               '<span>100 padat</span></div>')
        fig = go.Figure(go.Heatmap(
            z=piv.values, x=label_x, y=piv.index, colorscale=t.SKALA, zmin=0, zmax=100, xgap=3, ygap=3,
            showscale=False, texttemplate="%{z:.0f}" if angka_on else "", textfont=dict(size=11),
            hovertemplate="%{y}<br>%{x}: crowd %{z:.1f}<extra></extra>"))
        t.tampil(t.gaya(fig, 130 + 60 * len(urut), x=sumbu, legenda=False, sumbu_nilai="none"))

    kiri, kanan = st.columns(2, gap="large")
    with kiri:
        with t.panel():
            tempat = st.empty()
            pilih = st.pills("Kondisi yang dibandingkan", [k[0] for k in KONDISI], selection_mode="multi",
                             default=[k[0] for k in KONDISI], key="cr_kondisi")
            rows = []
            for label, kol in KONDISI:
                if label not in (pilih or []):
                    continue
                ya, tidak = o[o[kol]], o[~o[kol]]
                if len(ya) and len(tidak):
                    rows.append({"kondisi": label, "Ya": ya["crowd_level_pct"].mean(),
                                 "Tidak": tidak["crowd_level_pct"].mean()})
            kd = pd.DataFrame(rows)
            if kd.empty:
                with tempat.container():
                    t.judul_grafik("Crowd menurut kondisi hari", "Pilih minimal satu kondisi di bawah")
            else:
                kd["selisih"] = kd["Ya"] - kd["Tidak"]
                besar = kd.loc[kd["selisih"].abs().idxmax()]
                arah = "lebih tinggi" if besar["selisih"] > 0 else "lebih rendah"
                with tempat.container():
                    t.judul_grafik("Crowd menurut kondisi hari",
                                   f"Saat {besar['kondisi'].lower()}, crowd {arah} "
                                   f"{t.angka(abs(besar['selisih']), 1)} poin",
                                   "Ya berarti kondisi terjadi, Tidak berarti tidak terjadi. Ini perbandingan "
                                   "rata-rata, bukan bukti sebab-akibat.")
                kl = kd.melt("kondisi", ["Ya", "Tidak"], var_name="terjadi", value_name="crowd")
                fig = px.bar(kl, x="crowd", y="kondisi", color="terjadi", barmode="group", orientation="h",
                             color_discrete_map={"Ya": t.UTAMA, "Tidak": t.PINK_MUDA},
                             text=kl["crowd"].map(lambda v: t.persen(v)),
                             category_orders={"kondisi": kd.sort_values("selisih")["kondisi"].tolist()[::-1]})
                fig.update_traces(hovertemplate="%{y} (%{fullData.name}): %{x:.1f}%<extra></extra>",
                                  textposition="outside", cliponaxis=False, textfont_size=11, marker_cornerradius=5)
                fig = t.gaya(fig, 90 + 62 * len(kd), x="Rata-rata crowd level (%)", sumbu_nilai="x")
                fig.update_xaxes(range=[0, kl["crowd"].max() * 1.25])
                t.tampil(fig)
    with kanan:
        with t.panel():
            rd = o.groupby(["park_name", "is_rainy"])["crowd_level_pct"].mean().unstack()
            rd = rd.reindex(columns=[False, True])
            rd["selisih"] = rd[True] - rd[False]
            rd = rd.dropna(subset=["selisih"]).reset_index()
            if rd.empty:
                t.judul_grafik("Rainy-Day Crowd Difference per taman", "Tidak ada hari hujan pada filter ini")
            else:
                low = rd.loc[rd["selisih"].idxmin()]
                t.judul_grafik("Rainy-Day Crowd Difference per taman",
                               f"Saat hujan, crowd {low['park_name']} paling jauh di bawah hari biasa "
                               f"({t.poin(low['selisih'])})",
                               "Klik batang taman untuk melihat angka crowd saat hujan dan tidak hujan.")
                rd = rd.sort_values("selisih")
                fig = go.Figure(go.Bar(x=rd["selisih"], y=rd["park_name"], orientation="h", marker_cornerradius=8,
                                       marker_color=[t.WARNA_TAMAN.get(k, t.UTAMA) for k in rd["park_name"]],
                                       text=[t.poin(v) for v in rd["selisih"]], textposition="outside",
                                       cliponaxis=False, textangle=0,
                                       hovertemplate="%{y}: %{x:+.1f} poin<extra></extra>"))
                fig = t.gaya(fig, 400, x="Selisih crowd (poin)", legenda=False, sumbu_nilai="x")
                batas = rd["selisih"].abs().max() * 1.45
                fig.update_xaxes(range=[min(0, rd["selisih"].min()) - batas * 0.3 if rd["selisih"].min() < 0 else 0,
                                        max(0, rd["selisih"].max()) + batas * 0.3 if rd["selisih"].max() > 0 else 0])
                t.tampil(fig, key="cr_hujan", on_select="rerun", selection_mode="points")
                dipilih = titik("cr_hujan", "y")
                if dipilih:
                    r = rd[rd["park_name"] == dipilih].iloc[0]
                    t.html(f'<div class="tw-rounded-2xl tw-bg-white/75 tw-px-4 tw-py-3 tw-text-[0.88rem] tw-text-tinta">'
                           f'<span class="tw-font-bold">{dipilih}</span>: crowd saat hujan {t.persen(r[True])}, '
                           f'saat tidak hujan {t.persen(r[False])}.</div>')
                else:
                    t.catatan("Belum ada taman yang diklik.")

    kiri2, kanan2 = st.columns(2, gap="large")
    with kiri2:
        with t.panel():
            tempat = st.empty()
            taman_hari = st.selectbox("Taman", ["Semua taman"] + sorted(o["park_name"].unique()), key="cr_hari_taman")
            oh = o if taman_hari == "Semua taman" else o[o["park_name"] == taman_hari]
            hr = (oh.assign(hari=oh["day_of_week"].map(t.HARI).fillna(oh["day_of_week"]))
                    .groupby("hari")["crowd_level_pct"].mean().reindex(t.URUTAN_HARI).dropna())
            with tempat.container():
                t.judul_grafik("Crowd menurut hari", f"Paling tinggi pada hari {teratas(hr.round(1))}",
                               f"Rata-rata crowd level menurut hari dalam minggu, "
                               f"{taman_hari.lower() if taman_hari == 'Semua taman' else taman_hari}.")
            warna = [t.UTAMA if v == hr.max() else t.KONTEKS for v in hr.values]
            fig = go.Figure(go.Bar(x=hr.index, y=hr.values, marker_color=warna, marker_cornerradius=8,
                                   text=[t.persen(v) for v in hr.values], textposition="outside",
                                   cliponaxis=False, hovertemplate="%{x}: %{y:.1f}%<extra></extra>"))
            fig = t.gaya(fig, 320, x="Hari", y="Rata-rata crowd (%)", legenda=False)
            fig.update_yaxes(range=[0, hr.max() * 1.22])
            t.tampil(fig)
    with kanan2:
        with t.panel():
            tempat = st.empty()
            satuan = st.segmented_control("Satuan", ["Jam", "Menit"], default="Jam", key="cr_satuan") or "Jam"
            om = o.groupby("park_name")["operating_minutes_observed"].mean().dropna().reset_index()
            if om.empty:
                with tempat.container():
                    t.judul_grafik("Operating Minutes per taman", "Tidak ada data jam operasional asli untuk filter ini")
            else:
                bagi, akhiran, des = (60, "jam", 1) if satuan == "Jam" else (1, "menit", 0)
                om["nilai"] = om["operating_minutes_observed"] / bagi
                atas = om.loc[om["nilai"].idxmax()]
                with tempat.container():
                    t.judul_grafik("Operating Minutes per taman",
                                   f"{atas['park_name']} buka paling lama ({t.angka(atas['nilai'], des)} {akhiran}/hari)",
                                   "Hanya data asli, tanpa hasil imputasi.")
                fig = bar_urut(om, "park_name", "nilai",
                               teks=[f"{t.angka(v, des)} {akhiran}" for v in om.sort_values("nilai")["nilai"]],
                               tinggi=320)
                fig.update_xaxes(title_text=f"Lama buka per hari ({akhiran})")
                t.tampil(fig)
    t.catatan("Crowd level adalah indeks 0 sampai 100 dari sumber, bukan jumlah pengunjung. "
              "Hari yang jam operasionalnya kosong di sumber diisi median saat ETL, tetapi tidak "
              "dihitung pada KPI Operating Minutes.")


# waktu tunggu wahana
def _pilih_taman_tunggu():
    nilai = titik("wt_grafik_taman", "y")
    st.session_state["wt_pilih"] = nilai


def waktu_tunggu(d, info):
    t.atur_aksen("tunggu")
    t.spanduk("Waktu Tunggu Wahana", "Guest Experience, Park Operations",
              "Analisis 5 (wahana dengan average dan maximum wait time tertinggi per taman dan tahun)", "schedule")
    wait = d["wait"]
    tahun = sorted(wait["year"].unique())
    tm_all = sorted(wait["park_name"].unique())
    with t.bilah_filter(info, [1.5, 2.8, 1.6]) as kol:
        th = filter_tahun(kol[0], "wt_tahun", tahun, boleh_semua=False, default=str(tahun[0]))
        tm = kol[1].multiselect("Taman", tm_all, default=tm_all, key="wt_taman")
        with kol[2]:
            arsip = st.toggle("Ikutkan wahana arsip", value=True, key="wt_arsip")
    w = wait[(wait["year"] == th) & wait["park_name"].isin(tm)]
    if not arsip:
        w = w[w["ride_status"] == "Active"]
    if w.empty:
        t.kosong()
        return

    mx = w.loc[w["max_wait_minutes"].idxmax()]
    n60 = int((w["avg_wait_minutes"] >= 60).sum())
    per_taman = w.groupby("park_name")["avg_wait_minutes"].mean()
    with t.papan(4):
        t.tiket("Average Wait Time", f"{t.angka(w['avg_wait_minutes'].mean())} menit",
                f"Rata-rata {t.angka(len(w))} wahana.", ikon_kpi="schedule", definisi=DEF["Average Wait Time"])
        t.tiket("Max Wait Time", f"{t.angka(mx['max_wait_minutes'])} menit",
                f"{mx['ride_name']} ({mx['park_name']}).", ikon_kpi="hourglass_top", definisi=DEF["Max Wait Time"])
        t.tiket("Wahana rata-rata 60 menit atau lebih", t.angka(n60),
                "Prioritas pengaturan antrean.", sorot=n60 > 0, ikon_kpi="warning",
                definisi="Jumlah wahana dengan rata-rata waktu tunggu 60 menit atau lebih.")
        t.tiket("Taman dengan tunggu terlama", per_taman.idxmax(),
                f"Rata-rata {t.angka(per_taman.max())} menit per wahana.", ikon_kpi="attractions",
                definisi="Taman dengan rata-rata waktu tunggu wahana paling tinggi.")

    with t.panel(sorot=True):
        atas_kiri, atas_kanan = st.columns([3, 2], vertical_alignment="top")
        with atas_kanan:
            c1, c2 = st.columns([1.2, 1])
            urut_by = c1.segmented_control("Urutkan menurut", ["Rata-rata", "Maksimum"], default="Rata-rata",
                                           key="wt_urut") or "Rata-rata"
            n = c2.slider("Jumlah wahana", 5, min(20, len(w)), min(10, len(w)), key="wt_n") if len(w) > 5 else len(w)
        kolom = "avg_wait_minutes" if urut_by == "Rata-rata" else "max_wait_minutes"
        top = w.nlargest(n, kolom).sort_values(kolom)
        satu = top.iloc[-1]
        with atas_kiri:
            t.judul_grafik(f"{n} wahana dengan antrean {urut_by.lower()} terlama",
                           f"{satu['ride_name']} paling lama, {urut_by.lower()} {t.angka(satu[kolom])} menit",
                           "Panjang batang adalah rata-rata waktu tunggu. Garis tegak gelap di ujung kanan adalah "
                           "waktu tunggu maksimum wahana itu.")
        t.legenda([(t.kotak_warna(t.WARNA_TAMAN.get(x, t.UTAMA)), x) for x in sorted(top["park_name"].unique())]
                  + [(t.kotak_warna(t.TEKS, "tw-h-3.5 tw-w-[3px] tw-rounded"), "Maksimum")])
        fig = go.Figure()
        fig.add_bar(x=top["avg_wait_minutes"], y=top["ride_name"], orientation="h", name="Rata-rata",
                    marker_color=[t.WARNA_TAMAN.get(k, t.UTAMA) for k in top["park_name"]],
                    marker_cornerradius=8, customdata=top["park_name"], showlegend=False,
                    text=[f"rata-rata {t.angka(v)}" for v in top["avg_wait_minutes"]], textposition="inside",
                    insidetextanchor="start", textfont=dict(color=t.TEKS),
                    hovertemplate="%{y} (%{customdata})<br>rata-rata %{x} menit<extra></extra>")
        for _, b in top.iterrows():
            fig.add_shape(type="line", x0=b["avg_wait_minutes"], x1=b["max_wait_minutes"], y0=b["ride_name"],
                          y1=b["ride_name"], line=dict(color="#B7A8D1", width=1.5, dash="dot"))
        fig.add_scatter(x=top["max_wait_minutes"], y=top["ride_name"], mode="markers+text", name="Maksimum",
                        marker=dict(color=t.TEKS, size=20, symbol="line-ns", line=dict(width=3, color=t.TEKS)),
                        text=[f"maks {t.angka(v)}" for v in top["max_wait_minutes"]], textposition="middle right",
                        textfont=dict(size=12, color=t.TEKS), cliponaxis=False, showlegend=False,
                        hovertemplate="%{y}<br>maksimum %{x} menit<extra></extra>")
        fig = t.gaya(fig, 90 + 40 * n, x="Waktu tunggu (menit)", legenda=False, sumbu_nilai="x")
        fig.update_xaxes(range=[0, top["max_wait_minutes"].max() * 1.15])
        fig.update_layout(uniformtext_minsize=11, uniformtext_mode="show", bargap=0.3)
        t.tampil(fig)

    pilih = st.session_state.get("wt_pilih")
    kiri, kanan = st.columns([1, 1.5], gap="large")
    with kiri:
        with t.panel():
            pt = per_taman.reset_index()
            t.judul_grafik("Rata-rata waktu tunggu per taman", f"{per_taman.idxmax()} paling lama",
                           "Klik batang taman untuk menyaring tabel di sebelah kanan.")
            urut = pt.sort_values("avg_wait_minutes")
            fig = go.Figure(go.Bar(x=urut["avg_wait_minutes"], y=urut["park_name"], orientation="h",
                                   marker_cornerradius=8,
                                   marker_color=[t.WARNA_TAMAN.get(k, t.UTAMA) for k in urut["park_name"]],
                                   marker_line=dict(color=[t.TEKS if k == pilih else "rgba(0,0,0,0)"
                                                           for k in urut["park_name"]], width=2.5),
                                   text=[f"{t.angka(v)} menit" for v in urut["avg_wait_minutes"]],
                                   textposition="outside", cliponaxis=False,
                                   hovertemplate="%{y}: %{x:.0f} menit<br>Klik untuk menyaring tabel<extra></extra>"))
            fig = t.gaya(fig, 340, x="Rata-rata waktu tunggu (menit)", legenda=False, sumbu_nilai="x")
            fig.update_xaxes(range=[0, urut["avg_wait_minutes"].max() * 1.4])
            t.tampil(fig, key="wt_grafik_taman", on_select=_pilih_taman_tunggu, selection_mode="points")
            if pilih:
                st.button("Tampilkan semua taman", icon=":material/restart_alt:", key="wt_reset",
                          on_click=lambda: st.session_state.update(wt_pilih=None))
    with kanan:
        with t.panel():
            t.judul_grafik("Semua wahana", f"Disaring: {pilih}" if pilih else "Menampilkan semua taman",
                           "Ketik nama wahana untuk mencari. Klik judul kolom untuk mengurutkan.")
            cari = st.text_input("Cari wahana", placeholder="Contoh: Slinky", key="wt_cari",
                                 label_visibility="collapsed", icon=":material/search:")
            tb = w if not pilih else w[w["park_name"] == pilih]
            if cari:
                tb = tb[tb["ride_name"].str.contains(cari, case=False)]
            st.dataframe(tb.sort_values("avg_wait_minutes", ascending=False)
                          [["park_name", "ride_name", "ride_status", "avg_wait_minutes", "max_wait_minutes"]],
                         hide_index=True, width="stretch", height=340, column_config={
                             "park_name": st.column_config.TextColumn("Taman", width="small"),
                             "ride_name": st.column_config.TextColumn("Wahana", width="medium"),
                             "ride_status": st.column_config.TextColumn("Status", width="small"),
                             "avg_wait_minutes": st.column_config.ProgressColumn(
                                 "Rata-rata (menit)", min_value=0, max_value=int(w["max_wait_minutes"].max()),
                                 format="%d"),
                             "max_wait_minutes": st.column_config.NumberColumn("Maksimum (menit)", format="%d"),
                         })
    t.catatan("Waktu tunggu di sumber hanya tersedia satu nilai per wahana per tahun, jadi tidak bisa "
              "dilihat per hari. Data 2026 belum satu tahun penuh. Wahana arsip adalah wahana yang "
              "sudah tidak beroperasi menurut sumber.")


# kamus kpi dan data
def kamus(d, info):
    t.atur_aksen("kamus")
    t.spanduk("Kamus KPI & Data", "semua pengguna dashboard",
              "arti setiap angka, asal datanya, dan kapan data terakhir diperbarui", "menu_book")
    with t.bilah_filter(info, [4]) as kol:
        cari = kol[0].text_input("Cari KPI", placeholder="Contoh: crowd, revenue, wait", key="km_cari",
                                 icon=":material/search:")
    with t.panel():
        t.subjudul("Definisi KPI", "function")
        df = pd.DataFrame(KAMUS, columns=["KPI", "Arti", "Cara hitung", "Sumber (schema mart)",
                                          "Dipakai di halaman"])
        if cari:
            df = df[df.apply(lambda r: cari.lower() in " ".join(r.astype(str)).lower(), axis=1)]
        if df.empty:
            t.catatan("Tidak ada KPI yang cocok dengan kata kunci itu.")
        for _, r in df.iterrows():
            with st.expander(f"**{r['KPI']}**: {r['Arti']}", icon=":material/insights:"):
                st.markdown(f"**Cara hitung:** `{r['Cara hitung']}`  \n**Sumber:** {r['Sumber (schema mart)']}  \n"
                            f"**Dipakai di halaman:** {r['Dipakai di halaman']}")

    kiri, kanan = st.columns(2, gap="large")
    with kiri:
        with t.panel():
            t.subjudul("Catatan tentang data", "sticky_note_2")
            st.markdown(
                "- Data berasal dari tiga sumber: booking (5.000 baris), kalender crowd harian, dan statistik "
                "waktu tunggu tahunan. Ketiganya sudah lewat proses ETL, validasi, dan dimuat ke data warehouse.\n"
                "- Mata uang tidak tercantum di sumber dan diasumsikan USD.\n"
                "- Crowd level adalah indeks dari sumber, bukan jumlah pengunjung.\n"
                "- Nama taman memakai nama Vistaland. Nama asli di sumber tetap disimpan di kolom "
                "source_park_name untuk keperluan audit.\n"
                "- Jam operasional yang kosong di sumber diisi median saat ETL (dengan penanda), tetapi tidak "
                "dihitung pada KPI Operating Minutes.\n"
                "- Waktu tunggu hanya ada satu nilai per wahana per tahun, dan data 2026 belum satu tahun penuh."
            )
    with kanan:
        with t.panel():
            t.subjudul("Status data", "database")
            s, o, w = d["sales"], d["ops"], d["wait"]
            status = pd.DataFrame([
                ("Sumber data dashboard", info["keterangan"]),
                ("Data mart terakhir diperbarui", t.waktu_orlando(info.get("mart_diperbarui"))),
                ("Hasil validasi source vs mart terakhir", info.get("status_validasi") or "-"),
                ("Booking (v_sales_revenue)", f"{t.angka(len(s))} baris, kedatangan "
                                               f"{s['arrival_date'].min():%d/%m/%Y} sampai {s['arrival_date'].max():%d/%m/%Y}"),
                ("Crowd harian (v_park_operations)", f"{t.angka(len(o))} baris, "
                                                     f"{o['full_date'].min():%d/%m/%Y} sampai {o['full_date'].max():%d/%m/%Y}"),
                ("Waktu tunggu (v_wait_time)", f"{t.angka(len(w))} baris, tahun "
                                               f"{', '.join(str(x) for x in sorted(w['year'].unique()))}"),
            ], columns=["Keterangan", "Nilai"])
            st.dataframe(status, hide_index=True, width="stretch")
