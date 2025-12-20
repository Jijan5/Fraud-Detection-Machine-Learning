import streamlit as st
import requests
import pandas as pd
import os

st.set_page_config(page_title="Simulasi Transaksi", layout="centered")

st.title("📱 Simulasi Transaksi Keuangan")
st.markdown("---")

# --- SIDEBAR: PENGATURAN PERAN ---
st.sidebar.header("Pengaturan Simulasi")
role_options = {
    "Si Baik (User Normal)": "role_transaksi_baik",
    "Si Penipu (Fraudster)": "role_transaksi_fraud"
}
selected_role_label = st.sidebar.radio("Login Sebagai:", list(role_options.keys()))
role = role_options[selected_role_label]

st.sidebar.info(f"Anda sedang mensimulasikan: **{selected_role_label}**")
    
# --- FORM TRANSAKSI ---
st.subheader("Kirim Uang")

with st.form("transaction_form"):
    col1, col2 = st.columns(2)
    
    with col1:
        amount = st.number_input("Nominal Transfer (Rp)", min_value=0.0, value=100000.0, step=10000.0)
        oldbalanceOrg = st.number_input("Saldo Rekening Anda", min_value=0.0, value=5000000.0, step=10000.0)
    
    with col2:
        oldbalanceDest = st.number_input("Saldo Awal Penerima", min_value=0.0, value=0.0, step=10000.0)
        # Tipe transaksi simulasi
        trans_type = st.selectbox("Tipe Transaksi", ["TRANSFER", "CASH_OUT", "PAYMENT"])
    
    # Logika sederhana untuk menghitung saldo baru (Feature Engineering otomatis)
    # Jika Transfer/CashOut/Payment -> Saldo pengirim berkurang
    newbalanceOrig = oldbalanceOrg - amount
    if newbalanceOrig < 0:
        newbalanceOrig = 0 
        
    # Saldo penerima bertambah
    newbalanceDest = oldbalanceDest + amount

    # Mapping Tipe ke Integer (Sesuai backend/model: TRANSFER=1, Lainnya=0)
    type_int = 1 if trans_type == "TRANSFER" else 0
    
    submitted = st.form_submit_button("💸 Kirim Uang")

    if submitted:
        # Kita gunakan model default untuk simulasi user agar user tidak bingung memilih model
        default_model = "5NN7030"
    
        payload = {
            "model_name": default_model,
            "amount": amount,
            "oldbalanceOrg": oldbalanceOrg,
            "newbalanceOrig": newbalanceOrig,
            "oldbalanceDest": oldbalanceDest,
            "newbalanceDest": newbalanceDest,
            "type": type_int,
            "step": 1,
            "role": role
        }
        
        # Tampilkan data teknis untuk verifikasi (agar terlihat bahwa data lengkap dikirim)
        with st.expander("🔍 Lihat Data Teknis yang Dikirim ke Backend (JSON)"):
            st.json(payload)

        try:
            response = requests.post("http://127.0.0.1:8000/predict", json=payload)
            if response.status_code == 200:
                result = response.json()
                
                csv_file = 'hasil_prediksi_realtime.csv'
                
                # Hitung row_number otomatis
                if os.path.exists(csv_file):
                    try:
                        df_existing = pd.read_csv(csv_file)
                        next_row = len(df_existing) + 1
                    except:
                        next_row = 1
                else:
                    next_row = 1
                
                # Siapkan data baru
                new_data = {
                    "amount": amount,
                    "oldbalanceOrg": oldbalanceOrg,
                    "newbalanceOrig": newbalanceOrig,
                    "oldbalanceDest": oldbalanceDest,
                    "newbalanceDest": newbalanceDest,
                    "type": type_int, # Menyimpan nilai integer (0 atau 1)
                    "step": 1,
                    "prediction": result["prediction"], # Menyimpan nilai numerik (0 atau 1)
                    "model": result["model_used"],
                    "pending_flag": 0,
                    "timestamp": pd.Timestamp.now(),
                    "row_number": next_row
                }
                
                # Urutan kolom sesuai permintaan
                columns_order = [
                    "amount", "oldbalanceOrg", "newbalanceOrig", "oldbalanceDest", 
                    "newbalanceDest", "type", "step", "prediction", "model", 
                    "pending_flag", "timestamp", "row_number"
                ]
                
                # Simpan ke CSV (Append mode)
                df_new = pd.DataFrame([new_data])
                df_new = df_new[columns_order]
                
                if os.path.exists(csv_file):
                    df_new.to_csv(csv_file, mode='a', header=False, index=False)
                else:
                    df_new.to_csv(csv_file, mode='w', header=True, index=False)
                
                st.success(f"✅ Transaksi sebesar Rp {amount:,.0f} berhasil dikirim!")
                st.info("Status keamanan transaksi ini telah dicatat dan dapat diverifikasi oleh Admin.")
            else:
                st.error(f"Gagal memproses transaksi. Status: {response.status_code}")
        except Exception as e:
            st.error(f"Terjadi kesalahan koneksi: {e}")