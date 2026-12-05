from datetime import datetime
import streamlit as st

st.set_page_config(
    page_title="Kalkulator Populasi Tanaman",
    page_icon="🌱",
    layout="centered",
)

st.title("Kalkulator Populasi Tanaman")
st.caption("Hitung estimasi populasi per hektar dan total luasan berdasarkan jarak tanam.")

komoditas = st.text_input("Nama Komoditas / Blok", value="Tanaman Utama")

col_luas, col_sat_luas = st.columns([2, 1])
with col_luas:
    luas_input = st.number_input(
        "Luas Lahan", min_value=0.0001, value=1.0, step=0.5, format="%.4f"
    )
with col_sat_luas:
    satuan_luas = st.radio("Satuan Luas", ["Hektar (ha)", "Meter persegi (m2)"])

col_j1, col_j2, col_sat_j = st.columns([1.5, 1.5, 1])
with col_j1:
    jarak_1 = st.number_input(
        "Jarak Antar Baris", min_value=0.01, value=80.0, step=5.0, format="%.2f"
    )
with col_j2:
    jarak_2 = st.number_input(
        "Jarak Dalam Baris", min_value=0.01, value=40.0, step=5.0, format="%.2f"
    )
with col_sat_j:
    satuan_jarak = st.radio("Satuan Jarak", ["cm", "m"])

col_lubang, col_koreksi = st.columns(2)
with col_lubang:
    per_lubang = st.number_input(
        "Tanaman per Lubang", min_value=0.1, value=1.0, step=1.0, format="%.1f"
    )
with col_koreksi:
    koreksi_persen = st.number_input(
        "Faktor Koreksi (%)",
        min_value=0.0,
        max_value=99.9,
        value=0.0,
        step=1.0,
        format="%.1f",
    )

if satuan_luas == "Hektar (ha)":
    luas_ha = luas_input
    luas_m2 = luas_input * 10000.0
else:
    luas_m2 = luas_input
    luas_ha = luas_input / 10000.0

if satuan_jarak == "cm":
    j1_m = jarak_1 / 100.0
    j2_m = jarak_2 / 100.0
else:
    j1_m = jarak_1
    j2_m = jarak_2

luas_per_rumpun_m2 = j1_m * j2_m
faktor_efektif = 1.0 - (koreksi_persen / 100.0)

pop_per_m2_kotor = (1.0 / luas_per_rumpun_m2) * per_lubang
pop_per_ha_kotor = pop_per_m2_kotor * 10000.0
pop_total_kotor = pop_per_m2_kotor * luas_m2

pop_per_m2_efektif = pop_per_m2_kotor * faktor_efektif
pop_per_ha_efektif = pop_per_ha_kotor * faktor_efektif
pop_total_efektif = pop_total_kotor * faktor_efektif

st.divider()
st.subheader(f"Ringkasan Hasil — {komoditas}")

c1, c2 = st.columns(2)
c1.metric("Populasi / ha (Efektif)", f"{pop_per_ha_efektif:,.0f}")
c2.metric("Total Populasi Lahan (Efektif)", f"{pop_total_efektif:,.0f}")

c3, c4 = st.columns(2)
c3.metric("Populasi / m2 (Efektif)", f"{pop_per_m2_efektif:,.2f}")
c4.metric("Total Populasi Teoretis", f"{pop_total_kotor:,.0f}")

waktu = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
laporan = (
    f"Waktu Hitung   : {waktu}\n"
    f"Komoditas/Blok : {komoditas}\n"
    f"Luas Lahan     : {luas_ha:,.4f} ha ({luas_m2:,.2f} m2)\n"
    f"Jarak Tanam    : {j1_m:.2f} m x {j2_m:.2f} m (luas/titik = {luas_per_rumpun_m2:.4f} m2)\n"
    f"Tanaman/Lubang : {per_lubang:g} | Koreksi: {koreksi_persen:g}%\n"
    f"Teoretis / ha  : {pop_per_ha_kotor:,.0f} | Total: {pop_total_kotor:,.0f}\n"
    f"Efektif / ha   : {pop_per_ha_efektif:,.0f} | Total: {pop_total_efektif:,.0f}\n"
)

st.download_button(
    label="Download Ringkasan (.txt)",
    data=laporan,
    file_name="hasil_populasi_tanaman.txt",
    mime="text/plain",
)
