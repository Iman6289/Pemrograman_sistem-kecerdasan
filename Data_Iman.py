
import streamlit as st
import pandas as pd
import plotly.express as px

# ==========================================
# 1. PENGATURAN HALAMAN
# ==========================================

st.set_page_config(
    page_title="Dashboard Suhu Australia",
    page_icon="🌡️",
    layout="wide"
)

# ==========================================
# 2. MEMBACA DATASET
# ==========================================

@st.cache_data
def load_data():
    df = pd.read_csv("Australian_AverageMax_Temp.csv")
    return df

df = load_data()

# ==========================================
# 3. JUDUL DASHBOARD
# ==========================================

st.title("🌡️ Dashboard Analisis Suhu Australia")

st.write("""
Aplikasi ini digunakan untuk menganalisis dan
memvisualisasikan data suhu maksimum rata-rata
di berbagai wilayah Australia dari tahun 1975–2019.
""")

st.divider()

# ==========================================
# 4. FILTER DATA
# ==========================================

st.sidebar.title("⚙️ Pengaturan Data")

st.sidebar.write("Pilih data yang ingin ditampilkan.")

tahun_awal, tahun_akhir = st.sidebar.slider(
    "Pilih Rentang Tahun",
    min_value=int(df["Year"].min()),
    max_value=int(df["Year"].max()),
    value=(
        int(df["Year"].min()),
        int(df["Year"].max())
    )
)

daftar_lokasi = ["Semua Lokasi"] + sorted(
    df["name"].unique().tolist()
)

lokasi = st.sidebar.selectbox(
    "Pilih Wilayah",
    daftar_lokasi
)

# ==========================================
# 5. PROSES FILTER
# ==========================================

data = df[
    (df["Year"] >= tahun_awal) &
    (df["Year"] <= tahun_akhir)
]

if lokasi != "Semua Lokasi":
    data = data[data["name"] == lokasi]

# ==========================================
# 6. RINGKASAN DATA
# ==========================================

st.subheader("📊 Ringkasan Data")

kolom1, kolom2, kolom3, kolom4 = st.columns(4)

kolom1.metric(
    "Jumlah Data",
    f"{len(data):,}"
)

kolom2.metric(
    "Jumlah Wilayah",
    data["name"].nunique()
)

kolom3.metric(
    "Rata-rata Suhu",
    f"{data['Temp'].mean():.2f} °C"
)

kolom4.metric(
    "Suhu Tertinggi",
    f"{data['Temp'].max():.2f} °C"
)

st.divider()

# ==========================================
# 7. GRAFIK GARIS
# PERUBAHAN SUHU SETIAP TAHUN
# ==========================================

st.subheader("📈 1. Perubahan Suhu Setiap Tahun")

suhu_tahunan = (
    data.groupby("Year")["Temp"]
    .mean()
    .reset_index()
)

fig1 = px.line(
    suhu_tahunan,
    x="Year",
    y="Temp",
    markers=True,
    title="Rata-rata Suhu Australia Berdasarkan Tahun",
    labels={
        "Year": "Tahun",
        "Temp": "Suhu (°C)"
    }
)

fig1.update_layout(
    xaxis_title="Tahun",
    yaxis_title="Suhu (°C)"
)

st.plotly_chart(
    fig1,
    use_container_width=True
)

st.info(
    "Grafik ini menunjukkan perubahan rata-rata "
    "suhu dari tahun ke tahun."
)

# ==========================================
# 8. GRAFIK BATANG
# PERBANDINGAN SUHU WILAYAH
# ==========================================

st.subheader("📊 2. Perbandingan Suhu Antarwilayah")

suhu_wilayah = (
    data.groupby("name")["Temp"]
    .mean()
    .reset_index()
    .sort_values("Temp", ascending=False)
    .head(10)
)

fig2 = px.bar(
    suhu_wilayah,
    x="name",
    y="Temp",
    color="Temp",
    title="10 Wilayah dengan Rata-rata Suhu Tertinggi",
    labels={
        "name": "Nama Wilayah",
        "Temp": "Suhu (°C)"
    }
)

st.plotly_chart(
    fig2,
    use_container_width=True
)

st.info(
    "Grafik ini membandingkan 10 wilayah "
    "dengan rata-rata suhu tertinggi."
)

# ==========================================
# 9. HISTOGRAM
# DISTRIBUSI SUHU
# ==========================================

st.subheader("📉 3. Distribusi Suhu")

fig3 = px.histogram(
    data,
    x="Temp",
    nbins=30,
    title="Persebaran Suhu Maksimum Rata-rata",
    labels={
        "Temp": "Suhu (°C)",
        "count": "Jumlah Data"
    }
)

st.plotly_chart(
    fig3,
    use_container_width=True
)

st.info(
    "Histogram digunakan untuk melihat "
    "rentang suhu yang paling sering muncul."
)

# ==========================================
# 10. PETA PERSEBARAN SUHU
# ==========================================

st.subheader("🗺️ 4. Peta Persebaran Suhu Australia")

peta_data = (
    data.groupby("name")
    .agg(
        lat=("lat", "first"),
        long=("long", "first"),
        Temp=("Temp", "mean")
    )
    .reset_index()
)

fig4 = px.scatter_geo(
    peta_data,
    lat="lat",
    lon="long",
    color="Temp",
    hover_name="name",
    hover_data={
        "Temp": ":.2f",
        "lat": False,
        "long": False
    },
    color_continuous_scale="Turbo",
    projection="natural earth",
    title="Lokasi dan Rata-rata Suhu Setiap Wilayah"
)

fig4.update_geos(
    lataxis_range=[-45, -9],
    lonaxis_range=[112, 155]
)

st.plotly_chart(
    fig4,
    use_container_width=True
)

st.info(
    "Peta menunjukkan lokasi pengamatan dan "
    "rata-rata suhu pada setiap wilayah."
)

# ==========================================
# 11. TABEL DATA
# ==========================================

st.subheader("📋 5. Tabel Data Suhu Australia")

st.dataframe(
    data,
    use_container_width=True,
    hide_index=True
)

# Tombol download
csv = data.to_csv(index=False).encode("utf-8")

st.download_button(
    label="📥 Download Data CSV",
    data=csv,
    file_name="hasil_filter_suhu_australia.csv",
    mime="text/csv"
)

# ==========================================
# 12. ANALISIS DAN KESIMPULAN
# ==========================================

st.divider()

st.subheader("📝 6. Kesimpulan Analisis")

st.write(f"""
Berdasarkan data yang dipilih:

- Jumlah data yang dianalisis adalah {len(data):,} baris.
- Jumlah wilayah yang dianalisis adalah {data['name'].nunique()}.
- Rata-rata suhu adalah {data['Temp'].mean():.2f} °C.
- Suhu tertinggi adalah {data['Temp'].max():.2f} °C.
- Suhu terendah adalah {data['Temp'].min():.2f} °C.

Visualisasi ini membantu kita memahami perubahan
suhu, perbedaan suhu antarwilayah, dan persebaran
suhu di Australia.
""")

st.caption(
    "Dibuat menggunakan Python, Streamlit, Pandas, dan Plotly."
)

