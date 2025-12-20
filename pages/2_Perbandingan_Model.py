import streamlit as st
import pandas as pd
import altair as alt

st.set_page_config(page_title="Perbandingan Performa Model", layout="wide")

st.title("📊 Perbandingan Performa Model")
st.markdown("""
Halaman ini menampilkan perbandingan metrik evaluasi untuk setiap model machine learning yang telah dilatih.
Anda dapat menggunakan informasi ini untuk memilih model mana yang paling sesuai dengan kebutuhan Anda.
""")

# --- DATA PERFORMA MODEL ---
# PENTING: Ganti data di bawah ini dengan hasil evaluasi (akurasi, presisi, dll.) dari model Anda yang sebenarnya.
# Data ini hanyalah contoh untuk visualisasi.
data = {
    'Model': ["5NN7030", "5NN8020", "5NN9010", "10NN7030", "10NN8020", "10NN9010"],
    'Accuracy': [0.9985, 0.9987, 0.9988, 0.9990, 0.9991, 0.9992],
    'Precision': [0.975, 0.978, 0.980, 0.982, 0.985, 0.987],
    'Recall': [0.85, 0.87, 0.88, 0.90, 0.91, 0.92],
    'F1-Score': [0.908, 0.921, 0.927, 0.939, 0.946, 0.953]
}
df_performance = pd.DataFrame(data)

st.subheader("Tabel Performa Model")
st.dataframe(df_performance.style.highlight_max(axis=0, subset=['Accuracy', 'Precision', 'Recall', 'F1-Score'], color='lightgreen'), use_container_width=True)

# --- VISUALISASI PERBANDINGAN ---
st.subheader("Visualisasi Perbandingan Metrik")

# Mengubah format data dari wide ke long untuk memudahkan plotting dengan Altair
df_melted = df_performance.melt(
    id_vars=['Model'],
    value_vars=['Accuracy', 'Precision', 'Recall', 'F1-Score'],
    var_name='Metrik',
    value_name='Skor'
)

chart = alt.Chart(df_melted).mark_bar().encode(
    x=alt.X('Model:N', sort=None, title='Model'),
    y=alt.Y('Skor:Q', scale=alt.Scale(domain=[0.1, 1.0]), title='Skor'),
    color=alt.Color('Model:N', title='Model'),
    column=alt.Column('Metrik:N', title='Metrik Evaluasi')
).properties(
    title='Perbandingan Kinerja Antar Model'
)

st.altair_chart(chart, use_container_width=False)

st.info("""
**Penjelasan Metrik:**
- **Accuracy:** Persentase prediksi yang benar dari total data. Baik untuk dataset seimbang.
- **Precision:** Dari semua yang diprediksi sebagai 'Fraud', berapa persen yang benar-benar 'Fraud'. Penting untuk meminimalkan *false positive*.
- **Recall (Sensitivity):** Dari semua transaksi 'Fraud' yang sebenarnya, berapa persen yang berhasil dideteksi oleh model. Penting untuk meminimalkan *false negative*.
- **F1-Score:** Rata-rata harmonik dari Precision dan Recall. Memberikan skor tunggal yang menyeimbangkan kedua metrik tersebut.
""")