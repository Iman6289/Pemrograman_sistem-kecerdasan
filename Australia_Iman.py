from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler


DATA_PATH = Path(__file__).parent / "AustralianAverageMaxTemp.csv"
REQUIRED_COLUMNS = {"lat", "long", "name", "Year", "Temp"}


@st.cache_data
def load_default_data():
    return pd.read_csv(DATA_PATH)


st.set_page_config(page_title="Australian Temperature Explorer", page_icon="🌡️", layout="wide")
st.title("Eksplorasi Suhu Maksimum Australia")
st.write("Jelajahi data suhu, lokasi, dan hasil clustering K-Means.")

uploaded_file = st.file_uploader("Unggah CSV lain (opsional)", type="csv")

try:
    data = pd.read_csv(uploaded_file) if uploaded_file else load_default_data()
except (OSError, pd.errors.ParserError, UnicodeDecodeError) as error:
    st.error(f"Dataset tidak dapat dibaca: {error}")
    st.stop()

missing_columns = REQUIRED_COLUMNS.difference(data.columns)
if missing_columns:
    st.error("Kolom dataset tidak lengkap. Kolom yang diperlukan: " + ", ".join(sorted(REQUIRED_COLUMNS)))
    st.stop()

data = data.copy()
data["Temp"] = pd.to_numeric(data["Temp"], errors="coerce")
data["Year"] = pd.to_numeric(data["Year"], errors="coerce")
data["lat"] = pd.to_numeric(data["lat"], errors="coerce")
data["long"] = pd.to_numeric(data["long"], errors="coerce")
data = data.dropna(subset=["Temp", "Year"])

if data.empty:
    st.error("Dataset tidak memiliki baris dengan nilai suhu dan tahun yang valid.")
    st.stop()

col1, col2, col3 = st.columns(3)
col1.metric("Jumlah data", f"{len(data):,}")
col2.metric("Rata-rata suhu", f"{data['Temp'].mean():.2f} °C")
col3.metric("Rentang tahun", f"{int(data['Year'].min())}–{int(data['Year'].max())}")

st.subheader("Pratinjau dataset")
st.dataframe(data.head(20), use_container_width=True)

left, right = st.columns(2)
with left:
    st.subheader("Rata-rata suhu per tahun")
    yearly_temperature = data.groupby("Year", as_index=True)["Temp"].mean().sort_index()
    st.line_chart(yearly_temperature)

with right:
    st.subheader("Distribusi suhu")
    figure, axis = plt.subplots()
    axis.hist(data["Temp"].dropna(), bins=25, color="#e67e22", edgecolor="white")
    axis.set_xlabel("Suhu (°C)")
    axis.set_ylabel("Jumlah data")
    st.pyplot(figure)
    plt.close(figure)

location_data = data.dropna(subset=["lat", "long"])
if not location_data.empty:
    st.subheader("Lokasi pengamatan")
    st.map(location_data.rename(columns={"lat": "latitude", "long": "longitude"})[["latitude", "longitude"]])

st.subheader("Clustering K-Means")
features = [column for column in ("lat", "long", "elev", "Temp") if column in data.columns]
cluster_data = data[features].apply(pd.to_numeric, errors="coerce").dropna()

if len(cluster_data) < 2:
    st.info("Clustering memerlukan setidaknya dua baris data numerik yang lengkap.")
else:
    max_clusters = min(8, len(cluster_data))
    cluster_count = st.slider("Jumlah cluster", min_value=2, max_value=max_clusters, value=min(3, max_clusters))
    scaled_features = StandardScaler().fit_transform(cluster_data)
    labels = KMeans(n_clusters=cluster_count, random_state=42, n_init=10).fit_predict(scaled_features)
    clustered_data = data.loc[cluster_data.index].copy()
    clustered_data["Cluster"] = labels

    st.write("Jumlah data per cluster")
    st.bar_chart(clustered_data["Cluster"].value_counts().sort_index())

    clustered_locations = clustered_data.dropna(subset=["lat", "long"])
    if not clustered_locations.empty:
        figure, axis = plt.subplots()
        scatter = axis.scatter(
            clustered_locations["long"],
            clustered_locations["lat"],
            c=clustered_locations["Cluster"],
            cmap="viridis",
            s=18,
            alpha=0.7,
        )
        axis.set_xlabel("Longitude")
        axis.set_ylabel("Latitude")
        axis.set_title("Sebaran cluster")
        figure.colorbar(scatter, ax=axis, label="Cluster")
        st.pyplot(figure)
        plt.close(figure)
