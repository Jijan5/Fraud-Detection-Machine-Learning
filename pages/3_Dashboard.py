import streamlit as st
import pandas as pd
import altair as alt

st.set_page_config(page_title="Dashboard Analisis", layout="wide")

st.title("📈 Dashboard Analisis Transaksi")
st.markdown("Visualisasi mendalam mengenai distribusi data transaksi dan pola fitur keuangan.")

# --- FUNGSI LOAD DATA ---
@st.cache_data
def load_data():
    # Coba load data asli
    # PENTING: Ganti path ini dengan lokasi dataset CSV asli Anda (misal: data training)
    # Jika file tidak ditemukan, kita buat data dummy agar dashboard tetap tampil.
    file_path = "hasil_prediksi_realtime.csv" 
    
    try:
        df = pd.read_csv(file_path)
        # Ambil sampel jika data terlalu besar agar ringan
        if len(df) > 10000:
            df = df.sample(10000)
        return df
    except Exception:
        # Data Dummy (Fallback jika file tidak ada)
        st.warning("Dataset tidak ditemukan. Menampilkan data dummy sebagai contoh.")
        data = {
            'type': ['PAYMENT']*300 + ['TRANSFER']*200 + ['CASH_OUT']*300 + ['DEBIT']*100 + ['CASH_IN']*100,
            'amount': [x * 1000 for x in range(1000)],
            'oldbalanceOrg': [x * 500 for x in range(1000)],
            'newbalanceOrig': [x * 400 for x in range(1000)],
            'oldbalanceDest': [x * 200 for x in range(1000)],
            'newbalanceDest': [x * 300 for x in range(1000)],
            'isFraud': [0]*900 + [1]*100
        }
        return pd.DataFrame(data)

df = load_data()

# --- 1. PIE CHART TIPE TRANSAKSI ---
st.subheader("Distribusi Tipe Transaksi")

# Menambahkan keterangan referensi sesuai permintaan
st.info("""
**Keterangan Referensi Distribusi:**
- **DEBIT:** 0.7%
- **TRANSFER:** 8.4%
- **CASH_IN:** 22.0%
- **PAYMENT:** 33.8%
- **CASH_OUT:** 35.2%
""")

col1, col2 = st.columns([2, 1])

with col1:
    # Siapkan data untuk pie chart
    type_counts = df['type'].value_counts().reset_index()
    type_counts.columns = ['Tipe Transaksi', 'Jumlah']
    
    # Membuat Pie Chart dengan Altair
    base = alt.Chart(type_counts).encode(
        theta=alt.Theta("Jumlah", stack=True)
    )
    pie = base.mark_arc(outerRadius=120).encode(
        color=alt.Color("Tipe Transaksi", scale=alt.Scale(range=['red', 'blue', 'yellow', 'green', 'orange'])),
        order=alt.Order("Jumlah", sort="descending"),
        tooltip=["Tipe Transaksi", "Jumlah", alt.Tooltip("Jumlah", format=",")]
    )
    text = base.mark_text(radius=140).encode(
        text=alt.Text("Jumlah", format=","),
        order=alt.Order("Jumlah", sort="descending"),
        color=alt.value("black")  
    )
    
    st.altair_chart(pie + text, use_container_width=True)

with col2:
    st.write("Rincian Data:")
    st.dataframe(type_counts, use_container_width=True)

# --- 2. TABEL TRANSAKSI (MENGAMBANG) ---
st.subheader("📋 Data Transaksi")
st.markdown("Tabel di bawah ini dapat digulir (scroll) untuk melihat detail data.")
# Parameter height=400 membuat tabel memiliki tinggi tetap dan scrollable
st.dataframe(df, height=400, use_container_width=True)

# --- 2.5. TABEL TRANSAKSI MENGAMBANG ---
st.subheader("⚠️ Analisis Transaksi Mengambang (Floating)")
st.markdown("""
'Transaksi mengambang' adalah istilah yang kami gunakan untuk menggambarkan transaksi di mana saldo di rekening tujuan tidak bertambah (tetap nol), meskipun sejumlah dana telah dikirim. 
Ini bisa menjadi indikator adanya masalah atau potensi fraud, terlepas dari tipe transaksinya.
""")

# Filter untuk transaksi mengambang: jumlah > 0, dan saldo tujuan tetap 0 untuk semua tipe transaksi.
floating_transactions = df[
    (df['amount'] > 0) &
    (df['newbalanceDest'] == 0) &
    (df['oldbalanceDest'] == 0)
]

if not floating_transactions.empty:
    st.warning(f"Ditemukan **{len(floating_transactions)}** transaksi yang berpotensi mengambang:")
    st.dataframe(floating_transactions, height=300, use_container_width=True)
else:
    st.success("✅ Tidak ditemukan transaksi 'mengambang' pada data yang ditampilkan saat ini.")

# --- 3. DIAGRAM DISTRIBUSI FITUR ---
st.subheader("📊 Distribusi Fitur Keuangan")
st.markdown("Histogram di bawah menunjukkan sebaran nilai pada kolom saldo dan jumlah transaksi.")

features_to_plot = ['amount', 'oldbalanceOrg', 'newbalanceOrig', 'oldbalanceDest', 'newbalanceDest']

# Loop untuk menampilkan grafik dalam grid 2 kolom
for i in range(0, len(features_to_plot), 2):
    c1, c2 = st.columns(2)
    
    # Helper function untuk plot
    def plot_hist(col_name):
        chart = alt.Chart(df).mark_bar().encode(
            x=alt.X(col_name, bin=alt.Bin(maxbins=30), title=col_name),
            y=alt.Y('count()', title='Frekuensi'),
            color=alt.value('#4c78a8')
        ).properties(height=200)
        return chart

    with c1:
        if i < len(features_to_plot):
            st.altair_chart(plot_hist(features_to_plot[i]), use_container_width=True)
            
    with c2:
        if i + 1 < len(features_to_plot):
            st.altair_chart(plot_hist(features_to_plot[i+1]), use_container_width=True)