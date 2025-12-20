import streamlit as st
import pandas as pd

st.set_page_config(page_title="Informasi Dataset", layout="wide")

st.title("📊 Informasi Dataset")
st.markdown("Halaman ini berisi informasi dan cuplikan dari dataset yang digunakan untuk melatih model.")

try:
    # Ganti dengan path ke file CSV Anda
    df = pd.read_csv("hasil_prediksi_realtime.csv") 
    
    st.subheader("Cuplikan Data")
    st.dataframe(df.head(10))

    st.subheader("Deskripsi Statistik")
    st.write(df.describe())

    st.subheader("Informasi Kolom")
    st.write(df.info())

except FileNotFoundError:
    st.error("File dataset tidak ditemukan. Pastikan path file CSV sudah benar.")
except Exception as e:
    st.error(f"Terjadi error saat membaca data: {e}")