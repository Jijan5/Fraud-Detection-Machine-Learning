import streamlit as st
import requests
import pandas as pd
import altair as alt
import os

st.set_page_config(page_title="Admin Fraud Check", layout="centered")

st.title("🛡️ Admin - Fraud Detection Tool")
st.markdown("Halaman ini digunakan oleh Admin untuk memverifikasi transaksi dan menguji model secara manual.")

# --- BAGIAN 1: LOG TRANSAKSI DARI SIMULASI ---
st.subheader("📋 Log Transaksi Masuk (Real-time)")

csv_file = 'hasil_prediksi_realtime.csv'

if os.path.exists(csv_file):
    df = pd.read_csv(csv_file)
    # Tampilkan tabel log
    st.dataframe(df, use_container_width=True)

    st.subheader("📊 Statistik Deteksi Fraud")
    if 'prediction' in df.columns:
        # Mapping angka 0/1 ke label teks untuk visualisasi
        df['Status'] = df['prediction'].map({0: 'Not Fraud', 1: 'Fraud'})
        
        chart_data = df['Status'].value_counts().reset_index()
        chart_data.columns = ['Status', 'Jumlah']

        chart = alt.Chart(chart_data).mark_bar().encode(
            x='Status',
            y='Jumlah',
            # Pastikan domain warna sesuai dengan label hasil mapping
            color=alt.Color('Status', scale=alt.Scale(domain=['Fraud', 'Not Fraud'], range=['red', 'green'])) 
        )
        st.altair_chart(chart, use_container_width=True)
else:
    st.info("Belum ada transaksi yang masuk dari halaman Simulasi.")

st.markdown("---")

# --- BAGIAN 2: PENGUJIAN MANUAL (FITUR LAMA) ---
st.subheader("🛠️ Pengujian Model Manual")

# Pilihan model
model_options = ["5NN7030", "5NN8020", "5NN9010", "10NN7030", "10NN8020", "10NN9010"]
model_name = st.selectbox("Pilih Model untuk Uji Manual:", model_options)

# Input transaksi manual
col1, col2 = st.columns(2)
with col1:
    amount = st.number_input("Amount", value=100000.0)
    oldbalanceOrg = st.number_input("Old Balance Origin", value=200000.0)
    newbalanceOrig = st.number_input("New Balance Origin", value=100000.0)
with col2:
    oldbalanceDest = st.number_input("Old Balance Destination", value=0.0)
    newbalanceDest = st.number_input("New Balance Destination", value=100000.0)
    type_input = st.selectbox("Apakah ini TRANSFER?", ["YA", "TIDAK"])
    step = st.number_input("Step", value=1)

type_val = 1 if type_input == "YA" else 0

# Tombol prediksi manual
if st.button("🔍 Cek Fraud (Manual)"):
    payload = {
        "model_name": model_name,
        "amount": amount,
        "oldbalanceOrg": oldbalanceOrg,
        "newbalanceOrig": newbalanceOrig,
        "oldbalanceDest": oldbalanceDest,
        "newbalanceDest": newbalanceDest,
        "type": type_val,
        "step": step,
        "role": None # Manual check tidak pakai role simulasi
    }

    try:
        response = requests.post("http://127.0.0.1:8000/predict", json=payload)
        result = response.json()
        
        st.success(f"Hasil Prediksi: **{result['result']}**")
        st.json(result)
    except Exception as e:
        st.error(f"Error: {e}")
