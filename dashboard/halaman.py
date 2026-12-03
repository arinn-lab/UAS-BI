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
    nilai = wadah.selectbox("Tahun", pilihan, index=pilihan.index(awal), key=key, label_visibility="collapsed",
                            format_func=lambda x: "Semua tahun" if x == "Semua" else f"Tahun {x}")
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


def enam_bulan(df, kolom_tgl, kolom_nilai, agg="sum"):
    g = df.groupby(df[kolom_tgl].dt.to_period("M"))[kolom_nilai].agg(agg).tail(6)
    return [float(v) for v in g.values], [t.label_bulan(p.to_timestamp()) for p in g.index]


CATATAN_LABA = ("Data hanya mencatat pendapatan. Biaya operasional tidak tersedia, jadi laba atau rugi tidak "
                "bisa dihitung. Naik atau turunnya pendapatan dibandingkan dengan periode yang sama tahun sebelumnya.")


def pertumbuhan(df, th):
    tahun = sorted(df["arrival_year"].unique())
    akhir = th if th is not None else tahun[-1]
    if akhir - 1 not in tahun:
        return ("Belum ada tahun sebelumnya untuk dibandingkan", False)
    bln = lambda y: set(df.loc[df["arrival_year"] == y, "arrival_date"].dt.month)
    sama = sorted(bln(akhir) & bln(akhir - 1))
    if not sama:
        return ("Belum ada periode yang bisa dibandingkan", False)
    ini = df[(df["arrival_year"] == akhir) & df["arrival_date"].dt.month.isin(sama)]["total_revenue"].sum()
    lalu = df[(df["arrival_year"] == akhir - 1) & df["arrival_date"].dt.month.isin(sama)]["total_revenue"].sum()
    pct = (ini - lalu) / lalu * 100
    rentang = f"{t.BULAN[sama[0] - 1]} sampai {t.BULAN[sama[-1] - 1]}"
    arah = "naik" if pct >= 0 else "turun"
    return (f"{rentang} {akhir} {arah} {t.angka(abs(pct), 1)}% dari {akhir - 1}", pct < 0)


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
    sales, ops, wait = d["sales"], d["ops"], d["wait"]
    with t.bar_atas("Ringkasan Eksekutif", info, filter_lain=False) as (tengah, _):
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
    bln = (s.assign(bulan=s["arrival_date"].dt.to_period("M").dt.to_timestamp())
            .groupby("bulan").agg(revenue=("total_revenue", "sum"), booking=("booking_id", "count")).reset_index())
    puncak_rev = bln.loc[bln["revenue"].idxmax()]

    t.ringkasan_atas(
        "Total Revenue", t.uang_ringkas(total), f"{t.angka(len(s))} booking",
        "Bagaimana kondisi Vistaland,", "dan apa yang perlu ditindaklanjuti?",
        f"Pendapatan tertinggi pada {t.label_bulan(puncak_rev['bulan'])}. {crowd_taman.idxmax()} paling padat, "
        f"dan promo Florida Resident paling banyak dipakai tidak sesuai aturan.",
        [pertumbuhan(sales, th),
         (f"Promo valid {t.persen(pvr)}", pvr is not None and pvr < 90),
         (f"Kepadatan rata-rata {t.persen(o['crowd_level_pct'].mean())}", False),
         (f"Tunggu rata-rata {t.angka(w['avg_wait_minutes'].mean())} menit" if not w.empty else "Tunggu -", False)],
        "Executive Leadership", "gambaran umum pendapatan, promo, kepadatan, dan waktu tunggu",
        catatan=CATATAN_LABA)

    with t.papan():
        t.tiket("Revenue Mix (tiket)", t.persen(mix_tiket, 0),
                f"Hotel {t.persen(s['hotel_revenue'].sum() / total * 100, 0)}, "
                f"add-on {t.persen(s['addon_revenue'].sum() / total * 100, 0)}.",
                tautan="penjualan", nama_tautan="Penjualan", ikon_kpi="donut_large", definisi=DEF["Revenue Mix"])
        t.tiket("Promo Validity Rate", t.persen(pvr), f"{t.angka(tinjau)} booking perlu ditinjau.",
                sorot=pvr is not None and pvr < 90, tautan="promo", nama_tautan="Validitas Promo",
                ikon_kpi="sell", definisi=DEF["Promo Validity Rate"], pesan_sorot="Di bawah 90%.")
        t.tiket("Average Crowd Level", t.persen(o["crowd_level_pct"].mean()),
                f"Terpadat {crowd_taman.idxmax()}.", tautan="crowd", nama_tautan="Kepadatan",
                ikon_kpi="groups", definisi=DEF["Average Crowd Level"])
        if w.empty:
            t.tiket("Average Wait Time", "-", "Tidak ada data.", ikon_kpi="schedule")
        else:
            lama = w.loc[w["avg_wait_minutes"].idxmax()]
            t.tiket("Average Wait Time", f"{t.angka(w['avg_wait_minutes'].mean())} menit",
                    f"Wahana terlama {t.angka(lama['avg_wait_minutes'])} menit.",
                    tautan="waktu-tunggu", nama_tautan="Waktu Tunggu", ikon_kpi="schedule",
                    definisi=DEF["Average Wait Time"])

    with t.bagian("Bagaimana tren penjualan dari bulan ke bulan?"):
        tab1, tab2 = st.tabs(["Pendapatan", "Jumlah booking"])
        for tab, kolom in [(tab1, "revenue"), (tab2, "booking")]:
            with tab:
                g, teks = t.isi_bagian(True)
                puncak = bln.loc[bln[kolom].idxmax()]
                nilai = bln[kolom] / (1e6 if kolom == "revenue" else 1)
                with g:
                    warna = [t.UTAMA if b == puncak["bulan"] else t.KONTEKS for b in bln["bulan"]]
                    fig = go.Figure(go.Bar(
                        x=bln["bulan"], y=nilai, marker_color=warna, marker_cornerradius=5,
                        customdata=[[t.label_bulan(b), t.uang(r) if kolom == "revenue" else f"{t.angka(r)} booking"]
                                    for b, r in zip(bln["bulan"], bln[kolom])],
                        hovertemplate="%{customdata[0]}: %{customdata[1]}<extra></extra>"))
                    fig = t.gaya(fig, 320, y="Pendapatan (juta USD)" if kolom == "revenue" else "Jumlah booking",
                                 legenda=False)
                    fig.update_xaxes(tickvals=bln["bulan"], ticktext=t.sumbu_bulan(bln["bulan"]))
                    t.tampil(fig)
                with teks:
                    t.judul_grafik(f"{'Pendapatan' if kolom == 'revenue' else 'Jumlah booking'} per bulan")
                    if kolom == "revenue":
                        t.temuan(f"Puncak pada {t.label_bulan(puncak['bulan'])}, {t.uang(puncak['revenue'])}")
                    else:
                        t.temuan(f"Puncak pada {t.label_bulan(puncak['bulan'])}, {t.angka(puncak['booking'])} booking")
                    t.catatan("Batang ungu adalah bulan tertinggi. Arahkan kursor ke batang untuk melihat angka "
                              "tiap bulan. Bulan yang dipakai adalah bulan kedatangan tamu.")

    item = []
    fr = s[s["promotion"] == "Florida Resident"]
    fr_bad = fr[fr["promo_valid_flag"] == 0]
    if len(fr):
        item.append(dict(
            judul="Promo Florida Resident dipakai tamu luar Florida",
            isi=f"{t.angka(len(fr_bad))} dari {t.angka(len(fr))} booking promo ini berasal dari tamu di luar "
                f"Florida, dengan pendapatan {t.uang(fr_bad['total_revenue'].sum())}.",
            siapa="Revenue Management dan Marketing", tautan="promo", nama_tautan="Validitas Promo"))
    cb = o.groupby(o["full_date"].dt.month)["crowd_level_pct"].mean()
    item.append(dict(
        judul=f"Kepadatan memuncak di bulan {t.BULAN[cb.idxmax() - 1]}",
        isi=f"Rata-rata kepadatan tertinggi pada bulan {t.BULAN[cb.idxmax() - 1]} ({t.persen(cb.max())}) dan "
            f"terendah pada bulan {t.BULAN[cb.idxmin() - 1]} ({t.persen(cb.min())}). Bisa dipakai untuk "
            f"menyusun jadwal staf.",
        siapa="Park Operations", tautan="crowd", nama_tautan="Kepadatan"))
    if not w.empty:
        n60 = int((w["avg_wait_minutes"] >= 60).sum())
        item.append(dict(
            judul=f"{n60} wahana antre 60 menit atau lebih",
            isi="Wahana dengan rata-rata tunggu 60 menit atau lebih jadi prioritas pengaturan antrean.",
            siapa="Guest Experience", tautan="waktu-tunggu", nama_tautan="Waktu Tunggu"))
    with t.bagian("Apa yang perlu ditindaklanjuti?", "Klik tautan di setiap kartu untuk membuka rinciannya."):
        t.daftar_tindak(item)

    tabel = tabel_taman(o, w)
    daftar = tabel["Taman"].tolist()
    if st.session_state.get("rk_pilih") not in daftar:
        st.session_state["rk_pilih"] = daftar[0]
    with t.bagian("Bagaimana kondisi tiap taman?",
                  "Klik batang taman atau baris tabel untuk mengganti taman yang dirinci."):
        tab1, tab2 = st.tabs(["Kepadatan per taman", "Tabel ringkasan"])
        with tab1:
            teks, g = t.isi_bagian(False)
            pilih = st.session_state["rk_pilih"]
            with g:
                ct = crowd_taman.sort_values()
                fig = go.Figure(go.Bar(
                    x=ct.values, y=ct.index, orientation="h", marker_cornerradius=8,
                    marker_color=[t.UTAMA if k == pilih else t.KONTEKS for k in ct.index],
                    text=[t.persen(v) for v in ct.values], textposition="outside", cliponaxis=False,
                    textfont_color=t.TEKS, hovertemplate="%{y}: %{x:.1f}%<br>Klik untuk merinci<extra></extra>"))
                fig = t.gaya(fig, 300, x="Rata-rata kepadatan (%)", legenda=False, sumbu_nilai="x")
                fig.update_xaxes(range=[0, 100])
                t.tampil(fig, key="rk_grafik_taman", on_select=_pilih_taman_grafik, selection_mode="points")
            with teks:
                t.judul_grafik("rata-rata kepadatan per taman")
                t.temuan(f"{teratas(crowd_taman.round(1))} paling padat")
                t.catatan(f"Batang ungu adalah taman yang sedang dirinci ({pilih}). Rata-rata semua taman "
                          f"{t.persen(o['crowd_level_pct'].mean())}. Skala tetap 0 sampai 100.")
        with tab2:
            st.dataframe(
                tabel.drop(columns=["crowd_angka"]), hide_index=True, width="stretch",
                on_select=lambda: _pilih_taman_tabel(daftar), selection_mode="single-row", key="rk_tabel_taman",
                column_config={
                    "Rata-rata kepadatan": st.column_config.ProgressColumn("Kepadatan", min_value=0, max_value=100,
                                                                       format="%.1f%%"),
                    "Antrean rata-rata terlama": st.column_config.TextColumn("Wahana antrean terlama"),
                })
            t.catatan("Selisih hujan adalah rata-rata kepadatan hari hujan dikurangi hari tidak hujan, bukan bukti "
                      "sebab-akibat. Klik judul kolom untuk mengurutkan.")
        rincian_taman(st.session_state["rk_pilih"], o, w)


def tabel_taman(o, w):
    kepadatan = o.groupby("park_name")["crowd_level_pct"].mean().sort_values(ascending=False)
    baris = []
    for taman, nilai in kepadatan.items():
        ot = o[o["park_name"] == taman]
        per_bln = ot.groupby(ot["full_date"].dt.to_period("M"))["crowd_level_pct"].mean()
        hujan = ot.loc[ot["is_rainy"], "crowd_level_pct"].mean() - ot.loc[~ot["is_rainy"], "crowd_level_pct"].mean()
        wt = w[w["park_name"] == taman]
        lama = "-" if wt.empty else wt.loc[wt["avg_wait_minutes"].idxmax(), "ride_name"]
        baris.append({
            "Taman": taman,
            "Rata-rata kepadatan": round(nilai, 1),
            "crowd_angka": nilai,
            "Bulan terpadat": t.label_bulan(per_bln.idxmax().to_timestamp()),
            "Selisih saat hujan": t.poin(hujan),
            "Jam buka per hari": f"{t.angka(ot['operating_minutes_observed'].mean() / 60, 1)} jam",
            "Rata-rata tunggu": "-" if wt.empty else f"{t.angka(wt['avg_wait_minutes'].mean())} menit",
            "Antrean rata-rata terlama": lama,
        })
    return pd.DataFrame(baris)


def rincian_taman(taman, o, w):
    ot = o[o["park_name"] == taman]
    wt = w[w["park_name"] == taman]
    html_judul = (f'<div class="tw-mt-2 tw-flex tw-items-center tw-gap-2 tw-text-[1rem] tw-font-bold tw-text-tinta">'
                  f'Rincian <span class="tw-rounded-full tw-bg-ungu-50 tw-px-3 tw-py-0.5 tw-text-ungu-700">{taman}</span></div>')
    t.html(html_judul)
    kiri, kanan = st.container(), st.container()
    sub = '<div class="tw-mt-2 tw-text-[0.9rem] tw-font-semibold tw-text-tinta-lemah">{}</div>'
    with kiri:
        t.html(sub.format("Kepadatan per bulan"))
        cb = ot.groupby(ot["full_date"].dt.to_period("M"))["crowd_level_pct"].mean()
        fig = go.Figure(go.Bar(x=[t.label_bulan(p.to_timestamp()) for p in cb.index], y=cb.values,
                               marker_color=[t.UTAMA if v == cb.max() else t.UTAMA_MUDA for v in cb.values],
                               marker_cornerradius=4, hovertemplate="%{x}: %{y:.1f}%<extra></extra>"))
        fig = t.gaya(fig, 260, legenda=False)
        fig.update_yaxes(range=[0, 100], title_text="Kepadatan (%)")
        fig.update_xaxes(tickvals=[t.label_bulan(p.to_timestamp()) for p in cb.index],
                         ticktext=t.sumbu_bulan([p.to_timestamp() for p in cb.index]), tickangle=0)
        t.tampil(fig)
    with kanan:
        t.html(sub.format("5 wahana dengan antrean terlama"))
        if wt.empty:
            t.catatan("Tidak ada data waktu tunggu untuk taman ini.")
        else:
            top = wt.groupby("ride_name")["avg_wait_minutes"].mean().nlargest(5).sort_values()
            fig = go.Figure(go.Bar(x=top.values, y=top.index, orientation="h", marker_cornerradius=6,
                                   marker_color=[t.UTAMA if v == top.max() else t.KONTEKS for v in top.values],
                                   text=[f"{t.angka(v)} menit" for v in top.values], textposition="outside",
                                   cliponaxis=False, textfont_color=t.TEKS,
                                   hovertemplate="%{y}: %{x:.0f} menit<extra></extra>"))
            fig = t.gaya(fig, 260, legenda=False, sumbu_nilai="x", x="Rata-rata waktu tunggu (menit)")
            fig.update_xaxes(range=[0, top.max() * 1.45])
            t.tampil(fig)


# penjualan dan pendapatan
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
    sales = d["sales"]
    ch_all = sorted(sales["sales_channel"].unique())
    rs_all = sorted(sales["resort_category"].unique())
    with t.bar_atas("Penjualan & Pendapatan", info) as (tengah, lain):
        th = filter_tahun(tengah, "pj_tahun", sorted(sales["arrival_year"].unique()))
        with lain:
            ch = st.multiselect("Sales channel", ch_all, default=ch_all, key="pj_ch")
            rs = st.multiselect("Kategori resort", rs_all, default=rs_all, key="pj_rs")
    s = saring_tahun(sales, "arrival_year", th)
    s = s[s["sales_channel"].isin(ch) & s["resort_category"].isin(rs)]
    if s.empty:
        t.kosong()
        return

    total = s["total_revenue"].sum()
    seg = s.groupby("customer_segment")["total_revenue"].mean()
    ch_sum = s.groupby("sales_channel")["total_revenue"].sum()
    t.ringkasan_atas(
        "Total Revenue", t.uang_ringkas(total), f"{t.angka(len(s))} booking",
        "Dari mana pendapatan Vistaland berasal,", "dan kapan paling tinggi?",
        f"{ch_sum.idxmax()} menyumbang pendapatan terbesar ({t.persen(ch_sum.max() / total * 100)}). "
        f"Rata-rata per booking tertinggi ada di segmen {seg.idxmax()}.",
        [pertumbuhan(sales[sales["sales_channel"].isin(ch) & sales["resort_category"].isin(rs)], th),
         (f"Tiket {t.persen(s['ticket_revenue'].sum() / total * 100, 0)}", False),
         (f"Hotel {t.persen(s['hotel_revenue'].sum() / total * 100, 0)}", False),
         (f"Add-on {t.persen(s['addon_revenue'].sum() / total * 100, 0)}", False)],
        "Revenue Management & Sales, Finance, Resort",
        "Analisis 1 (tren dan komposisi pendapatan) dan Analisis 2 (channel, segmen, paket)",
        catatan=CATATAN_LABA)

    with t.papan():
        t.tiket("Total Revenue", t.uang_ringkas(total), f"Dari {t.angka(len(s))} booking.",
                ikon_kpi="payments", definisi=DEF["Total Revenue"])
        t.tiket("Average Revenue per Booking", t.uang(total / len(s)),
                f"Tertinggi segmen {seg.idxmax()} ({t.uang(seg.max())}).", ikon_kpi="receipt_long",
                definisi=DEF["Average Revenue per Booking"])
        t.tiket("Revenue per Tamu", t.uang(total / s["total_guests"].sum()),
                f"Rata-rata {t.angka(s['total_guests'].mean(), 1)} tamu per booking.", ikon_kpi="person",
                definisi=DEF["Revenue per Tamu"])
        t.tiket("Revenue Mix", f"{t.persen(s['ticket_revenue'].sum() / total * 100, 0)} tiket",
                f"Hotel {t.persen(s['hotel_revenue'].sum() / total * 100, 0)}, "
                f"add-on {t.persen(s['addon_revenue'].sum() / total * 100, 0)}.", ikon_kpi="donut_large",
                definisi=DEF["Revenue Mix"])

    with t.bagian("Kapan pendapatan paling tinggi?"):
        tab1, tab2 = st.tabs(["Per bulan", "Per kuartal"])
        for tab, kode, per in [(tab1, "M", "Bulan"), (tab2, "Q", "Kuartal")]:
            with tab:
                g = (s.assign(periode=s["arrival_date"].dt.to_period(kode))
                      .groupby("periode")[["ticket_revenue", "hotel_revenue", "addon_revenue"]].sum())
                tgl = [p.to_timestamp() for p in g.index]
                g.index = [(t.label_bulan(p.to_timestamp()) if kode == "M" else f"K{p.quarter} {p.year}")
                           for p in g.index]
                g.columns = ["Tiket", "Hotel", "Add-on"]
                jml = g.sum(axis=1)
                gr, teks = t.isi_bagian(True)
                with teks:
                    t.judul_grafik(f"Pendapatan per {per.lower()}")
                    t.temuan(f"Tertinggi pada {jml.idxmax()}, {t.uang(jml.max())}")
                    bentuk = st.segmented_control("Bentuk grafik", ["Total", "Komponen"], default="Total",
                                                  key=f"pj_bentuk_{kode}") or "Total"
                    if bentuk == "Komponen":
                        tampak = st.pills("Tampilkan komponen", ["Tiket", "Hotel", "Add-on"], selection_mode="multi",
                                          default=["Tiket", "Hotel", "Add-on"], key=f"pj_komp_{kode}") or ["Tiket"]
                    t.catatan("Pilih Komponen untuk melihat tiket, hotel, dan add-on.")
                with gr:
                    if bentuk == "Komponen":
                        panjang = g.reset_index(names="periode").melt("periode", var_name="komponen",
                                                                      value_name="revenue")
                        panjang = panjang[panjang["komponen"].isin(tampak)]
                        t.legenda([(t.kotak_warna(t.WARNA_KOMPONEN[k]), k) for k in ["Tiket", "Hotel", "Add-on"] if k in tampak])
                        fig = px.bar(panjang, x="periode", y="revenue", color="komponen",
                                     color_discrete_map=t.WARNA_KOMPONEN,
                                     category_orders={"komponen": ["Tiket", "Hotel", "Add-on"]})
                        fig.update_traces(hovertemplate="%{x}<br>%{fullData.name}: $%{y:,.0f}<extra></extra>")
                        fig = t.gaya(fig, 340, y="Pendapatan (USD)", legenda=False)
                    else:
                        fig = go.Figure(go.Bar(x=jml.index, y=jml.values, marker_cornerradius=5,
                                               marker_color=[t.UTAMA if v == jml.max() else t.KONTEKS for v in jml.values],
                                               hovertemplate="%{x}: $%{y:,.0f}<extra></extra>"))
                        fig = t.gaya(fig, 340, y="Pendapatan (USD)", legenda=False)
                    if kode == "M":
                        fig.update_xaxes(tickvals=list(g.index), ticktext=t.sumbu_bulan(tgl), tickangle=0)
                    t.tampil(fig)
                    t.tabel_angka(g.assign(Total=jml).map(t.uang))

    with t.bagian("Siapa penyumbang pendapatan terbesar?"):
        teks, gr = t.isi_bagian(False)
        with teks:
            dim = st.pills("Bandingkan menurut", list(DIMENSI), default=list(DIMENSI)[0],
                           key="pj_dim") or list(DIMENSI)[0]
            ukuran = st.pills("Ukuran", ["Total pendapatan", "Rata-rata per booking"], default="Total pendapatan",
                              key="pj_uk") or "Total pendapatan"
            kol = DIMENSI[dim]
            agg = "sum" if ukuran == "Total pendapatan" else "mean"
            b = s.groupby(kol)["total_revenue"].agg(agg).reset_index()
            b[kol] = b[kol].astype(str)
            atas = b.loc[b["total_revenue"].idxmax()]
            t.judul_grafik(f"{ukuran} menurut {dim.lower()}")
            if agg == "sum":
                t.temuan(f"{atas[kol]} menyumbang {t.persen(atas['total_revenue'] / total * 100)} dari total")
            else:
                t.temuan(f"Tertinggi: {atas[kol]}, {t.uang(atas['total_revenue'])} per booking")
        with gr:
            fig = bar_urut(b, kol, "total_revenue",
                           teks=[t.uang(v) for v in b.sort_values("total_revenue")["total_revenue"]],
                           tinggi=max(300, 46 * len(b) + 70))
            fig.update_xaxes(title_text=f"{ukuran} (USD)")
            t.tampil(fig)

    with t.bagian("Bagaimana komposisi pendapatan tiap kategori resort?"):
        gr, teks = t.isi_bagian(True)
        m = s.groupby("resort_category")[["ticket_revenue", "hotel_revenue", "addon_revenue"]].sum()
        m.columns = ["Tiket", "Hotel", "Add-on"]
        mp = m.div(m.sum(axis=1), axis=0) * 100
        with teks:
            t.judul_grafik("komposisi pendapatan per kategori resort")
            t.temuan(f"Porsi hotel paling besar di kategori {mp['Hotel'].idxmax()} ({t.persen(mp['Hotel'].max(), 0)})")
            mode = st.segmented_control("Tampilkan sebagai", ["Persen", "USD"], default="Persen",
                                        key="pj_mix") or "Persen"
        with gr:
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
            t.legenda([(t.kotak_warna(t.WARNA_KOMPONEN[k]), k) for k in ["Tiket", "Hotel", "Add-on"]])
            fig = t.gaya(fig, 300, x="Porsi pendapatan (%)" if mode == "Persen" else "Pendapatan (USD)",
                         legenda=False, sumbu_nilai="x")
            if mode == "Persen":
                fig.update_xaxes(range=[0, 100])
            t.tampil(fig)

    with t.bagian("Dari state mana tamu berasal?"):
        teks, gr = t.isi_bagian(False)
        with teks:
            uk_state = st.segmented_control("Ukuran", ["Pendapatan", "Jumlah booking"], default="Pendapatan",
                                            key="pj_state") or "Pendapatan"
            if uk_state == "Pendapatan":
                per_state = s.groupby("customer_state")["total_revenue"].sum().sort_values(ascending=False)
                label = [t.uang_ringkas(v) for v in per_state.values]
                t.judul_grafik("Pendapatan menurut state asal tamu")
                t.temuan(f"Tamu asal {teratas(per_state)} menghasilkan pendapatan terbesar")
            else:
                per_state = s.groupby("customer_state").size().sort_values(ascending=False)
                label = [t.angka(v) for v in per_state.values]
                t.judul_grafik("Jumlah booking menurut state asal tamu")
                t.temuan(f"Tamu asal {teratas(per_state)} paling banyak memesan")
            t.catatan(f"{per_state.size} state, urut dari yang terbesar. Mata uang diasumsikan USD.")
        with gr:
            fig = go.Figure(go.Bar(x=per_state.index, y=per_state.values, marker_cornerradius=6,
                                   marker_color=[t.UTAMA if v == per_state.max() else t.KONTEKS for v in per_state],
                                   text=label, textposition="outside", cliponaxis=False, textfont_color=t.TEKS,
                                   hovertemplate="%{x}: %{y:,.0f}<extra></extra>"))
            fig.update_traces(textangle=-40, textfont_size=11)
            fig = t.gaya(fig, 340, legenda=False)
            fig.update_layout(uniformtext_minsize=10, uniformtext_mode="show")
            fig.update_yaxes(range=[0, per_state.max() * 1.35], showticklabels=False)
            t.tampil(fig)


# validitas promo
def promo(d, info):
    t.atur_aksen("promo")
    t.aksen_pink(1, 2)
    sales = d["sales"]
    ch_all = sorted(sales["sales_channel"].unique())
    with t.bar_atas("Validitas Promo", info) as (tengah, lain):
        th = filter_tahun(tengah, "pr_tahun", sorted(sales["arrival_year"].unique()))
        with lain:
            ch = st.multiselect("Sales channel", ch_all, default=ch_all, key="pr_ch")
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
        "Promo Validity Rate", t.persen(pvr), "Di bawah 90%" if pvr < 90 else "Aman",
        "Berapa booking promo yang valid,", "dan mana yang perlu ditinjau?",
        f"{t.angka(len(bad))} booking berpromo tidak sesuai aturan, dengan pendapatan "
        f"{t.uang(bad['total_revenue'].sum())}. Semuanya berasal dari promo Florida Resident.",
        [(f"{t.angka(len(bad))} perlu ditinjau", len(bad) > 0),
         (f"Florida Resident valid {t.persen(fr_rate)}", fr_rate is not None and fr_rate < 90)],
        "Revenue Management, Marketing & CRM",
        "Analisis 3 (berapa booking promo yang valid dan berapa yang perlu ditinjau)", sorot=pvr < 90)

    with t.papan():
        t.tiket("Promo Validity Rate", t.persen(pvr),
                f"{t.angka(len(p) - len(bad))} dari {t.angka(len(p))} booking berpromo valid.", sorot=pvr < 90,
                ikon_kpi="verified", definisi=DEF["Promo Validity Rate"], pesan_sorot="Di bawah 90%.")
        t.tiket("Valid khusus Florida Resident", t.persen(fr_rate),
                f"{t.angka(int(fr['promo_valid_flag'].sum()))} dari {t.angka(len(fr))} booking.",
                sorot=fr_rate is not None and fr_rate < 90, ikon_kpi="location_on",
                definisi="Tingkat promo valid yang dihitung khusus untuk promo Florida Resident.",
                pesan_sorot="Di bawah 90%.")
        t.tiket("Booking perlu ditinjau", t.angka(len(bad)), "Promo tidak sesuai aturan.",
                sorot=len(bad) > 0, ikon_kpi="fact_check",
                definisi="Booking berpromo yang tidak memenuhi aturan promo (promo_valid_flag = 0).")
        t.tiket("Revenue booking perlu ditinjau", t.uang_ringkas(bad["total_revenue"].sum()),
                f"{t.persen(bad['total_revenue'].sum() / s['total_revenue'].sum() * 100)} dari total pendapatan.",
                ikon_kpi="payments", definisi="Jumlah total pendapatan dari booking yang perlu ditinjau.")

    with t.bagian("Promo mana yang bermasalah?"):
        gr, teks = t.isi_bagian(True)
        v = (p.assign(status=p["promo_valid_flag"].map({1: "Valid", 0: "Perlu ditinjau"}))
              .groupby(["promotion", "status"]).size().reset_index(name="booking"))
        v["persen"] = v["booking"] / v.groupby("promotion")["booking"].transform("sum") * 100
        bad_promo = v[v["status"] == "Perlu ditinjau"]["promotion"].unique()
        with teks:
            t.judul_grafik("Status validitas per jenis promosi")
            t.temuan("Semua yang perlu ditinjau berasal dari promo " + ", ".join(bad_promo)
                     if len(bad_promo) else "Semua booking berpromo valid", negatif=len(bad_promo) > 0)
            mode = st.segmented_control("Tampilkan sebagai", ["Jumlah booking", "Persen"],
                                        default="Jumlah booking", key="pr_mode") or "Jumlah booking"
            tampak = st.pills("Tampilkan status", ["Valid", "Perlu ditinjau"], selection_mode="multi",
                              default=["Valid", "Perlu ditinjau"], key="pr_status") or ["Perlu ditinjau"]
        with gr:
            kolom = "booking" if mode == "Jumlah booking" else "persen"
            label = (v["booking"].map(lambda x: t.angka(x) if x >= 150 else "") if kolom == "booking"
                     else v["persen"].map(lambda x: t.persen(x, 0) if x >= 8 else ""))
            t.legenda([(t.kotak_warna(w), k) for k, w in [("Valid", t.KONTEKS), ("Perlu ditinjau", t.SOROT)] if k in tampak])
            fig = px.bar(v[v["status"].isin(tampak)], x=kolom, y="promotion", color="status", orientation="h",
                         color_discrete_map={"Valid": t.KONTEKS, "Perlu ditinjau": t.SOROT}, text=label[v["status"].isin(tampak)],
                         category_orders={"status": ["Valid", "Perlu ditinjau"]})
            fig.update_traces(hovertemplate="%{y} %{fullData.name}: %{x:,.1f}<extra></extra>",
                              textposition="inside", insidetextanchor="middle", textangle=0)
            fig.for_each_trace(lambda tr: tr.update(textfont_color="#FFFFFF" if tr.name == "Perlu ditinjau" else t.TEKS))
            fig = t.gaya(fig, 300, x="Jumlah booking" if kolom == "booking" else "Persen booking (%)", legenda=False,
                         sumbu_nilai="x")
            if kolom == "persen":
                fig.update_xaxes(range=[0, 100])
            t.tampil(fig)

    with t.bagian("Dari state mana tamu yang promonya perlu ditinjau?"):
        teks, gr = t.isi_bagian(False)
        if bad.empty:
            with teks:
                t.temuan("Tidak ada booking yang perlu ditinjau")
        else:
            hit = bad.groupby("customer_state").size()
            with teks:
                t.judul_grafik("Booking perlu ditinjau menurut state asal tamu")
                t.temuan(f"Terbanyak dari {teratas(hit)}, {t.angka(hit.max())} booking", negatif=True)
                n = st.slider("Jumlah state yang ditampilkan", 3, int(hit.size), min(10, int(hit.size)),
                              key="pr_n") if hit.size > 3 else hit.size
                t.catatan("Booking promo Florida Resident dari tamu di luar Florida.")
            with gr:
                urut = hit.nlargest(n).sort_values()
                fig = go.Figure(go.Bar(x=urut.values, y=urut.index, orientation="h", marker_cornerradius=6,
                                       marker_color=[t.SOROT if v == hit.max() else t.SOROT_MUDA for v in urut.values],
                                       text=[t.angka(x) for x in urut.values], textposition="outside",
                                       cliponaxis=False, textfont_color=t.TEKS,
                                       hovertemplate="%{y}: %{x} booking<extra></extra>"))
                fig = t.gaya(fig, max(280, 30 * n + 60), x="Jumlah booking", legenda=False, sumbu_nilai="x")
                fig.update_xaxes(range=[0, hit.max() * 1.2])
                t.tampil(fig)

    with t.bagian("Booking mana saja yang perlu ditinjau?",
                  "Cari menurut state atau Booking ID, lalu unduh untuk ditindaklanjuti tim terkait."):
        k1, k2 = st.columns([3, 1], vertical_alignment="bottom")
        cari = k1.text_input("Cari", placeholder="Contoh: CA atau B01210", key="pr_cari", icon=":material/search:")
        tabel = (bad.sort_values("total_revenue", ascending=False)
                    [["booking_id", "purchase_date", "arrival_date", "customer_state", "promotion",
                      "sales_channel", "resort_category", "total_revenue"]])
        if cari:
            q = cari.strip().upper()
            tabel = tabel[tabel["customer_state"].str.upper().eq(q) | tabel["booking_id"].str.upper().str.contains(q)]
        k2.download_button("Unduh CSV", tabel.to_csv(index=False).encode("utf-8"), "booking_perlu_ditinjau.csv",
                           "text/csv", icon=":material/download:", width="stretch")
        tampil_tabel = tabel.assign(total_revenue=tabel["total_revenue"].map(lambda v: t.uang(v, 2)))
        st.dataframe(tampil_tabel, hide_index=True, width="stretch", height=320, column_config={
            "booking_id": "Booking ID",
            "purchase_date": st.column_config.DateColumn("Tanggal beli", format="DD/MM/YYYY"),
            "arrival_date": st.column_config.DateColumn("Tanggal datang", format="DD/MM/YYYY"),
            "customer_state": "State",
            "promotion": "Promo",
            "sales_channel": "Channel",
            "resort_category": "Resort",
            "total_revenue": st.column_config.TextColumn("Pendapatan (USD)"),
        })
        t.catatan("Aturan validitas (T06 pada ETL): promo Florida Resident hanya valid kalau state asal tamu "
                  "adalah FL. Promo lain tidak punya syarat state sehingga dianggap valid.")


# kepadatan dan operasional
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
    t.aksen_pink(1)
    ops = d["ops"]
    tm_all = sorted(ops["park_name"].unique())
    with t.bar_atas("Kepadatan & Operasional", info) as (tengah, lain):
        th = filter_tahun(tengah, "cr_tahun", sorted(ops["year"].unique()))
        with lain:
            tm = st.multiselect("Taman", tm_all, default=tm_all, key="cr_taman")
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
    ct = o.groupby("park_name")["crowd_level_pct"].mean()
    t.ringkasan_atas(
        "Average Crowd Level", t.persen(o["crowd_level_pct"].mean()), f"{t.angka(len(o))} hari-taman",
        "Taman mana yang paling padat,", "dan kapan?",
        f"{ct.idxmax()} paling padat hampir sepanjang periode. Saat hujan, kepadatan berubah "
        f"{t.poin(hujan - kering)} dibanding hari biasa.",
        [(f"Bulan terpadat {t.label_bulan(tgl.idxmax().to_timestamp())}", False),
         (f"Jam buka {t.angka(jam, 1)} jam/hari", False),
         (f"Hujan {t.poin(hujan - kering)}", (hujan - kering) < 0)],
        "Park Operations, Guest Experience",
        "Analisis 4 (taman mana yang paling padat dan bagaimana kondisi hari memengaruhi kepadatan)")

    with t.papan():
        t.tiket("Average Crowd Level", t.persen(o["crowd_level_pct"].mean()),
                f"{t.angka(len(o))} hari-taman diamati.", ikon_kpi="groups", definisi=DEF["Average Crowd Level"])
        t.tiket("Rainy-Day Crowd Difference", t.poin(hujan - kering),
                f"Hujan {t.persen(hujan)}, tidak hujan {t.persen(kering)}.", ikon_kpi="rainy",
                definisi=DEF["Rainy-Day Crowd Difference"])
        t.tiket("Operating Minutes", f"{t.angka(jam, 1)} jam/hari",
                f"{t.angka(n_kosong)} hari tanpa data jam tidak dihitung.", ikon_kpi="timer",
                definisi=DEF["Operating Minutes"])
        t.tiket("Bulan terpadat", t.label_bulan(tgl.idxmax().to_timestamp()),
                f"Rata-rata {t.persen(tgl.max())}.", ikon_kpi="calendar_month",
                definisi="Bulan dengan rata-rata kepadatan tertinggi pada filter ini.")

    urut = ct.sort_values().index.tolist()
    with t.bagian("Taman mana yang paling padat?"):
        tab1, tab2 = st.tabs(["Per bulan", "Per hari"])
        for tab, sumbu in [(tab1, "Bulan"), (tab2, "Hari")]:
            with tab:
                if sumbu == "Bulan":
                    hm = (o.assign(k=o["full_date"].dt.to_period("M").dt.to_timestamp())
                           .groupby(["park_name", "k"])["crowd_level_pct"].mean().reset_index())
                    piv = hm.pivot(index="park_name", columns="k", values="crowd_level_pct").reindex(urut)
                    label_x = [t.label_bulan(c) for c in piv.columns]
                    tik = t.sumbu_bulan(piv.columns)
                    gr, teks = t.isi_bagian(True, (3, 1))
                else:
                    hm = (o.assign(k=o["day_of_week"].map(t.HARI).fillna(o["day_of_week"]))
                           .groupby(["park_name", "k"])["crowd_level_pct"].mean().reset_index())
                    piv = (hm.pivot(index="park_name", columns="k", values="crowd_level_pct").reindex(urut)
                             .reindex(columns=[h for h in t.URUTAN_HARI if h in set(hm["k"])]))
                    label_x = list(piv.columns)
                    tik = label_x
                    gr, teks = t.isi_bagian(True, (2, 1))
                with teks:
                    t.judul_grafik(f"Kepadatan per taman per {sumbu.lower()}")
                    t.temuan(f"{urut[-1]} paling padat")
                    angka_on = st.toggle("Tampilkan angka di kotak", value=True, key=f"cr_angka_{sumbu}")
                    skala = "".join(f'<span class="tw-h-2.5 tw-flex-1" style="background:{c}"></span>'
                                    for _, c in t.SKALA)
                    t.html('<div class="tw-text-[0.8rem] tw-text-tinta-lemah">Keterangan warna</div>'
                           f'<div class="tw-mt-1 tw-flex tw-overflow-hidden tw-rounded-full">{skala}</div>'
                           '<div class="tw-mt-1 tw-flex tw-justify-between tw-text-[0.78rem] tw-text-tinta-lemah">'
                           '<span>0 sepi</span><span>100 padat</span></div>')
                with gr:
                    fig = go.Figure(go.Heatmap(
                        z=piv.values, x=label_x, y=piv.index, colorscale=t.SKALA, zmin=0, zmax=100, xgap=3, ygap=3,
                        showscale=False, texttemplate="%{z:.0f}" if angka_on else "", textfont=dict(size=11),
                        hovertemplate="%{y}<br>%{x}: kepadatan %{z:.1f}<extra></extra>"))
                    fig = t.gaya(fig, 120 + 56 * len(urut), legenda=False, sumbu_nilai="none")
                    fig.update_xaxes(tickvals=label_x, ticktext=tik, tickangle=0)
                    t.tampil(fig)

    with t.bagian("Apa pengaruh kondisi hari terhadap kepadatan?"):
        tab1, tab2 = st.tabs(["Kondisi hari", "Hujan per taman"])
        with tab1:
            teks, gr = t.isi_bagian(False)
            with teks:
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
                    t.temuan("Pilih minimal satu kondisi")
                else:
                    kd["selisih"] = kd["Ya"] - kd["Tidak"]
                    besar = kd.loc[kd["selisih"].abs().idxmax()]
                    arah = "naik" if besar["selisih"] > 0 else "turun"
                    t.judul_grafik("Kepadatan saat kondisi terjadi (Ya) dan tidak (Tidak)")
                    t.temuan(f"Saat {besar['kondisi'].lower()}, kepadatan {arah} {t.angka(abs(besar['selisih']), 1)} poin",
                             negatif=besar["selisih"] < 0)
                    t.catatan("Perbandingan rata-rata, bukan bukti sebab-akibat.")
            with gr:
                if not kd.empty:
                    kl = kd.melt("kondisi", ["Ya", "Tidak"], var_name="terjadi", value_name="crowd")
                    fig = px.bar(kl, x="crowd", y="kondisi", color="terjadi", barmode="group", orientation="h",
                                 color_discrete_map={"Ya": t.UTAMA, "Tidak": t.KONTEKS},
                                 text=kl["crowd"].map(lambda v: t.persen(v)),
                                 category_orders={"kondisi": kd.sort_values("selisih")["kondisi"].tolist()[::-1],
                                                  "terjadi": ["Ya", "Tidak"]})
                    fig.update_traces(hovertemplate="%{y} (%{fullData.name}): %{x:.1f}%<extra></extra>",
                                      textposition="outside", cliponaxis=False, textfont_size=11,
                                      textfont_color=t.TEKS, marker_cornerradius=4)
                    t.legenda([(t.kotak_warna(t.UTAMA), "Ya"), (t.kotak_warna(t.KONTEKS), "Tidak")])
                    fig = t.gaya(fig, 60 * len(kd) + 60, x="Rata-rata kepadatan (%)", legenda=False, sumbu_nilai="x")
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
                    t.temuan("Tidak ada hari hujan pada filter ini")
            else:
                low = rd.iloc[0]
                with gr:
                    fig = go.Figure(go.Bar(
                        x=rd["selisih"], y=rd["park_name"], orientation="h", marker_cornerradius=6,
                        marker_color=[t.SOROT if v == rd["selisih"].min() else (t.SOROT_MUDA if v < 0 else t.UTAMA_MUDA)
                                      for v in rd["selisih"]],
                        text=[t.poin(v) for v in rd["selisih"]], textposition="outside", cliponaxis=False,
                        textfont_color=t.TEKS, hovertemplate="%{y}: %{x:+.1f} poin<br>Klik untuk angka lengkap<extra></extra>"))
                    fig = t.gaya(fig, 300, x="Selisih kepadatan hujan dan tidak hujan (poin)", legenda=False, sumbu_nilai="x")
                    batas = rd["selisih"].abs().max() * 1.5
                    fig.update_xaxes(range=[min(0, rd["selisih"].min()) - batas * 0.25 if rd["selisih"].min() < 0 else 0,
                                            max(0, rd["selisih"].max()) + batas * 0.25 if rd["selisih"].max() > 0 else 0])
                    t.tampil(fig, key="cr_hujan", on_select="rerun", selection_mode="points")
                with teks:
                    t.judul_grafik("selisih kepadatan saat hujan per taman")
                    t.temuan(f"{low['park_name']} paling turun saat hujan ({t.poin(low['selisih'])})", negatif=True)
                    dipilih = titik("cr_hujan", "y")
                    if dipilih:
                        r = rd[rd["park_name"] == dipilih].iloc[0]
                        t.html(f'<div class="tw-rounded-xl tw-bg-[#F7F6F9] tw-px-3 tw-py-2 tw-text-[0.86rem] tw-text-tinta">'
                               f'<b>{dipilih}</b>: hujan {t.persen(r[True])}, tidak hujan {t.persen(r[False])}.</div>')
                    else:
                        t.catatan("Klik batang taman untuk melihat kepadatan saat hujan dan tidak hujan.")

    with t.bagian("Bagaimana operasional hariannya?"):
        tab1, tab2 = st.tabs(["Hari dalam minggu", "Jam buka"])
        with tab1:
            teks, gr = t.isi_bagian(False)
            with teks:
                taman_hari = st.selectbox("Taman", ["Semua taman"] + sorted(o["park_name"].unique()),
                                          key="cr_hari_taman")
                oh = o if taman_hari == "Semua taman" else o[o["park_name"] == taman_hari]
                hr = (oh.assign(hari=oh["day_of_week"].map(t.HARI).fillna(oh["day_of_week"]))
                        .groupby("hari")["crowd_level_pct"].mean().reindex(t.URUTAN_HARI).dropna())
                t.judul_grafik("Kepadatan menurut hari")
                t.temuan(f"Paling tinggi pada hari {teratas(hr.round(1))}")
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
                satuan = st.segmented_control("Satuan", ["Jam", "Menit"], default="Jam", key="cr_satuan") or "Jam"
            if om.empty:
                with teks:
                    t.temuan("Tidak ada data jam operasional asli")
            else:
                bagi, akhiran, des = (60, "jam", 1) if satuan == "Jam" else (1, "menit", 0)
                om["nilai"] = om["operating_minutes_observed"] / bagi
                atas = om.loc[om["nilai"].idxmax()]
                with teks:
                    t.judul_grafik("lama taman buka per taman")
                    t.temuan(f"{atas['park_name']} buka paling lama, {t.angka(atas['nilai'], des)} {akhiran}/hari")
                    t.catatan("Hanya data asli. Hari yang jamnya kosong di sumber tidak dihitung.")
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
    with t.bar_atas("Waktu Tunggu Wahana", info) as (tengah, lain):
        th = filter_tahun(tengah, "wt_tahun", tahun, boleh_semua=False, default=str(tahun[0]))
        with lain:
            tm = st.multiselect("Taman", tm_all, default=tm_all, key="wt_taman")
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
    lama = w.loc[w["avg_wait_minutes"].idxmax()]
    t.ringkasan_atas(
        "Average Wait Time", f"{t.angka(w['avg_wait_minutes'].mean())} menit", f"{t.angka(len(w))} wahana, tahun {th}",
        "Wahana mana yang antreannya paling lama,", "dan di taman mana?",
        f"{lama['ride_name']} paling lama dengan rata-rata {t.angka(lama['avg_wait_minutes'])} menit. "
        f"Waktu tunggu maksimum tertinggi {t.angka(mx['max_wait_minutes'])} menit di {mx['ride_name']}.",
        [(f"{n60} wahana 60 menit atau lebih", n60 > 0), (f"Terlama: {per_taman.idxmax()}", False)],
        "Guest Experience, Park Operations",
        "Analisis 5 (wahana dengan average dan maximum wait time tertinggi per taman dan tahun)")

    with t.papan():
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

    with t.bagian("Wahana mana yang antreannya paling lama?"):
        gr, teks = t.isi_bagian(True, (2.3, 1))
        with teks:
            urut_by = st.segmented_control("Urutkan menurut", ["Rata-rata", "Maksimum"], default="Rata-rata",
                                           key="wt_urut") or "Rata-rata"
            n = st.slider("Jumlah wahana", 5, min(20, len(w)), min(10, len(w)), key="wt_n") if len(w) > 5 else len(w)
            kolom = "avg_wait_minutes" if urut_by == "Rata-rata" else "max_wait_minutes"
            top = w.nlargest(n, kolom).sort_values(kolom)
            satu = top.iloc[-1]
            t.judul_grafik(f"{n} wahana dengan {urut_by.lower()} terlama")
            t.temuan(f"{satu['ride_name']}, {urut_by.lower()} {t.angka(satu[kolom])} menit")
            t.legenda([(t.kotak_warna(t.WARNA_TAMAN.get(x, t.UTAMA)), x) for x in sorted(top["park_name"].unique())]
                      + [(t.kotak_warna(t.TEKS, "tw-h-3.5 tw-w-[3px] tw-rounded"), "Maksimum")])
            t.catatan("Batang adalah rata-rata, garis tegak gelap adalah waktu tunggu maksimum.")
        with gr:
            fig = go.Figure()
            fig.add_bar(x=top["avg_wait_minutes"], y=top["ride_name"], orientation="h", name="Rata-rata",
                        marker_color=[t.WARNA_TAMAN.get(k, t.UTAMA) for k in top["park_name"]],
                        marker_cornerradius=6, customdata=top["park_name"], showlegend=False,
                        text=[f"{t.angka(v)}" for v in top["avg_wait_minutes"]], textposition="inside",
                        insidetextanchor="end", textfont=dict(color=t.TEKS),
                        hovertemplate="%{y} (%{customdata})<br>rata-rata %{x} menit<extra></extra>")
            for _, b in top.iterrows():
                fig.add_shape(type="line", x0=b["avg_wait_minutes"], x1=b["max_wait_minutes"], y0=b["ride_name"],
                              y1=b["ride_name"], line=dict(color="#C9C4D2", width=1.5, dash="dot"))
            fig.add_scatter(x=top["max_wait_minutes"], y=top["ride_name"], mode="markers+text", name="Maksimum",
                            marker=dict(color=t.TEKS, size=18, symbol="line-ns", line=dict(width=3, color=t.TEKS)),
                            text=[f"maks {t.angka(v)}" for v in top["max_wait_minutes"]], textposition="middle right",
                            textfont=dict(size=11.5, color=t.TEKS), cliponaxis=False, showlegend=False,
                            hovertemplate="%{y}<br>maksimum %{x} menit<extra></extra>")
            fig = t.gaya(fig, 80 + 38 * n, x="Waktu tunggu (menit)", legenda=False, sumbu_nilai="x")
            fig.update_xaxes(range=[0, top["max_wait_minutes"].max() * 1.18])
            fig.update_layout(uniformtext_minsize=11, uniformtext_mode="show", bargap=0.3)
            t.tampil(fig)

    pilih = st.session_state.get("wt_pilih")
    with t.bagian("Taman mana yang antreannya paling lama?",
                  "Klik batang taman untuk menyaring daftar wahana di bagian berikutnya."):
        teks, gr = t.isi_bagian(False)
        with gr:
            urut = per_taman.sort_values()
            fig = go.Figure(go.Bar(x=urut.values, y=urut.index, orientation="h", marker_cornerradius=6,
                                   marker_color=[t.UTAMA if (k == pilih or (not pilih and v == urut.max())) else t.KONTEKS
                                                 for k, v in urut.items()],
                                   text=[f"{t.angka(v)} menit" for v in urut.values], textposition="outside",
                                   cliponaxis=False, textfont_color=t.TEKS,
                                   hovertemplate="%{y}: %{x:.0f} menit<br>Klik untuk menyaring<extra></extra>"))
            fig = t.gaya(fig, 280, x="Rata-rata waktu tunggu (menit)", legenda=False, sumbu_nilai="x")
            fig.update_xaxes(range=[0, urut.max() * 1.4])
            t.tampil(fig, key="wt_grafik_taman", on_select=_pilih_taman_tunggu, selection_mode="points")
        with teks:
            t.judul_grafik("Rata-rata waktu tunggu per taman")
            t.temuan(f"{per_taman.idxmax()} paling lama, {t.angka(per_taman.max())} menit")
            if pilih:
                t.catatan(f"Daftar wahana di bawah sedang disaring untuk {pilih}.")
                st.button("Tampilkan semua taman", icon=":material/restart_alt:", key="wt_reset",
                          on_click=lambda: st.session_state.update(wt_pilih=None))

    with t.bagian("Bagaimana daftar lengkap wahananya?",
                  "Ketik nama wahana untuk mencari. Klik judul kolom untuk mengurutkan."):
        cari = st.text_input("Cari wahana", placeholder="Contoh: Slinky", key="wt_cari", icon=":material/search:")
        tb = w if not pilih else w[w["park_name"] == pilih]
        if cari:
            tb = tb[tb["ride_name"].str.contains(cari, case=False)]
        st.dataframe(tb.sort_values("avg_wait_minutes", ascending=False)
                      [["park_name", "ride_name", "ride_status", "avg_wait_minutes", "max_wait_minutes"]],
                     hide_index=True, width="stretch", height=340, column_config={
                         "park_name": "Taman", "ride_name": "Wahana", "ride_status": "Status",
                         "avg_wait_minutes": st.column_config.ProgressColumn(
                             "Rata-rata (menit)", min_value=0, max_value=int(w["max_wait_minutes"].max()), format="%d"),
                         "max_wait_minutes": st.column_config.NumberColumn("Maksimum (menit)", format="%d"),
                     })
        t.catatan("Waktu tunggu di sumber hanya satu nilai per wahana per tahun. Data 2026 belum satu tahun "
                  "penuh. Wahana arsip adalah wahana yang sudah tidak beroperasi menurut sumber.")


# kamus kpi dan data
def kamus(d, info):
    t.atur_aksen("kamus")
    with t.bar_atas("Bantuan", info, filter_lain=False) as (tengah, _):
        cari = tengah.text_input("Cari KPI", placeholder="Contoh: kepadatan, pendapatan, tunggu", key="km_cari",
                                 icon=":material/search:", label_visibility="collapsed")
    t.ringkasan_atas(
        "Jumlah KPI", str(len(KAMUS)), "5 halaman analisis",
        "Bingung membaca angka?", "Cari artinya di sini.",
        f"Semua KPI dihitung dari data mart. Data terakhir diperbarui {t.waktu_orlando(info.get('mart_diperbarui'))}.",
        [(info["keterangan"], False)], "semua pengguna dashboard",
        "arti setiap angka, asal datanya, dan kapan data terakhir diperbarui")
    with t.bagian("Apa definisi setiap KPI?", "Klik nama KPI untuk membuka cara hitung dan sumbernya."):
        df = pd.DataFrame(KAMUS, columns=["KPI", "Arti", "Cara hitung", "Sumber", "Halaman"])
        if cari:
            df = df[df.apply(lambda r: cari.lower() in " ".join(r.astype(str)).lower(), axis=1)]
        if df.empty:
            t.catatan("Tidak ada KPI yang cocok dengan kata kunci itu.")
        kiri, kanan = st.columns(2, gap="large")
        for i, (_, r) in enumerate(df.iterrows()):
            with (kiri if i % 2 == 0 else kanan):
                with st.expander(f"**{t.LABEL.get(r['KPI'], (r['KPI'],))[0]}** ({r['KPI']})", icon=":material/insights:"):
                    st.markdown(f"{r['Arti']}.  \n**Cara hitung:** `{r['Cara hitung']}`  \n"
                                f"**Sumber:** {r['Sumber']}  \n**Dipakai di halaman:** {r['Halaman']}")
    with t.bagian("Apa yang perlu diketahui tentang datanya?"):
        teks, tabel = t.isi_bagian(True, (1, 1))
        with teks:
            t.kartu_info([
                ("database", "Tiga sumber data", "Booking (5.000 baris), kalender kepadatan harian, dan statistik waktu "
                 "tunggu tahunan, sudah lewat ETL dan validasi."),
                ("payments", "Mata uang USD", "Mata uang tidak tercantum di sumber, jadi diasumsikan USD."),
                ("groups", "Kepadatan berupa indeks", "Angka kepadatan adalah indeks dari sumber, bukan jumlah pengunjung."),
                ("badge", "Nama asli taman", "Nama taman di sumber disimpan di kolom source_park_name untuk audit."),
                ("schedule", "Jam buka yang kosong", "Diisi median saat ETL, tetapi tidak dihitung pada KPI lama taman buka."),
                ("hourglass_top", "Waktu tunggu tahunan", "Satu nilai per wahana per tahun, dan data 2026 belum satu tahun penuh."),
            ])
        with tabel:
            s, o, w = d["sales"], d["ops"], d["wait"]
            status = pd.DataFrame([
                ("Sumber data dashboard", info["keterangan"]),
                ("Data mart terakhir diperbarui", t.waktu_orlando(info.get("mart_diperbarui"))),
                ("Hasil validasi terakhir", {"SUCCESS": "Berhasil", "FAILED": "Gagal"}.get(info.get("status_validasi"), info.get("status_validasi") or "-")),
                ("Booking", f"{t.angka(len(s))} baris, {s['arrival_date'].min():%d/%m/%Y} sampai "
                            f"{s['arrival_date'].max():%d/%m/%Y}"),
                ("Kepadatan harian", f"{t.angka(len(o))} baris, {o['full_date'].min():%d/%m/%Y} sampai "
                                 f"{o['full_date'].max():%d/%m/%Y}"),
                ("Waktu tunggu", f"{t.angka(len(w))} baris, tahun "
                                 f"{' dan '.join(str(x) for x in sorted(w['year'].unique()))}"),
            ], columns=["Keterangan", "Nilai"])
            st.dataframe(status, hide_index=True, width="stretch", height=240)
