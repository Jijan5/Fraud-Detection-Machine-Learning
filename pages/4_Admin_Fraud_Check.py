import streamlit as st
import requests
import pandas as pd
import altair as alt
import os
import plotly.graph_objects as go

st.set_page_config(page_title="Admin Fraud Check", layout="centered")

st.title("🛡️ Admin - Fraud Detection Tool")
st.markdown("Halaman ini digunakan oleh Admin untuk memverifikasi transaksi dan menguji model secara manual.")

# Inisialisasi history manual session
if 'manual_history' not in st.session_state:
    st.session_state.manual_history = []

# --- BAGIAN 1: LOG TRANSAKSI DARI SIMULASI ---
st.subheader("📋 Log Transaksi Masuk (Real-time)")

csv_file = 'hasil_prediksi_realtime.csv'

if os.path.exists(csv_file):
    df = pd.read_csv(csv_file)
    # Pindahkan kolom row_number ke depan agar mudah dilihat
    if 'row_number' in df.columns:
        cols = ['row_number'] + [col for col in df.columns if col != 'row_number']
        df = df[cols]

    # Fitur Pencarian Baris
    st.markdown("#### 🔍 Cari Transaksi")
    search_row = st.number_input("Masukkan Nomor Baris (Row Number) untuk melihat detail:", min_value=0, value=0, step=1)
    
    if search_row > 0:
        filtered_df = df[df['row_number'] == search_row]
        if not filtered_df.empty:
            st.success(f"Ditemukan Transaksi pada Baris {search_row}:")
            st.dataframe(filtered_df, use_container_width=True)
        else:
            st.warning(f"Tidak ada transaksi pada baris {search_row}.")

    st.markdown("#### 📋 Semua Data Transaksi")
    # Tampilkan tabel log
    st.dataframe(df, use_container_width=True)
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
        
        # --- CEK REFERENSI BARIS CSV ---
        if os.path.exists(csv_file):
            try:
                df_ref = pd.read_csv(csv_file)
                # Mencari data yang cocok dengan input manual (menggunakan toleransi float)
                matched = df_ref[
                    (abs(df_ref['amount'] - amount) < 0.01) &
                    (abs(df_ref['oldbalanceOrg'] - oldbalanceOrg) < 0.01) &
                    (abs(df_ref['newbalanceOrig'] - newbalanceOrig) < 0.01) &
                    (abs(df_ref['oldbalanceDest'] - oldbalanceDest) < 0.01) &
                    (abs(df_ref['newbalanceDest'] - newbalanceDest) < 0.01) &
                    (df_ref['type'] == type_val)
                ]
                if not matched.empty:
                    rows = matched['row_number'].tolist()
                    st.info(f"📌 Data transaksi ini ditemukan pada file CSV di **Baris ke-{rows}**")
            except Exception:
                pass
        
        # Simpan hasil ke history sesi untuk visualisasi
        st.session_state.manual_history.append(result['result'])
        
         # --- METER AKURASI MODEL ---
        model_accuracies = {
            "5NN7030": 0.9985,
            "5NN8020": 0.9987,
            "5NN9010": 0.9988,
            "10NN7030": 0.9990,
            "10NN8020": 0.9991,
            "10NN9010": 0.9992
        }
        
        if model_name in model_accuracies:
            acc = model_accuracies[model_name]
            # Membuat Gauge Chart (Speedometer) dengan Plotly
            fig = go.Figure(go.Indicator(
                mode = "gauge+number",
                value = acc * 100, # Konversi ke persen
                title = {'text': f"Akurasi Model {model_name}"},
                number = {'suffix': "%", 'valueformat': ".4f"}, # Format presisi tinggi
                gauge = {
                    'axis': {'range': [0, 100]},
                    'bar': {'color': "darkblue"},
                    'steps': [
                        {'range': [0, 50], 'color': "#ff6961"}, # Merah
                        {'range': [50, 90], 'color': "#fdfd96"}, # Kuning
                        {'range': [90, 100], 'color': "#77dd77"} # Hijau
                    ],
                }
            ))
            st.plotly_chart(fig, use_container_width=True)
            
        # Tampilkan grafik statistik di bawah hasil prediksi manual
        st.subheader("📊 Statistik Pengujian Manual (Sesi Ini)")
        if st.session_state.manual_history:
            df_manual = pd.DataFrame(st.session_state.manual_history, columns=['Status'])
            chart_data = df_manual['Status'].value_counts().reset_index()
            chart_data.columns = ['Status', 'Jumlah']

            chart = alt.Chart(chart_data).mark_bar().encode(
                x='Status',
                y='Jumlah',
                color=alt.Color('Status', scale=alt.Scale(domain=['Fraud', 'Not Fraud'], range=['red', 'green'])) 
            )
            st.altair_chart(chart, use_container_width=True)
            
    except Exception as e:
        st.error(f"Error: {e}")