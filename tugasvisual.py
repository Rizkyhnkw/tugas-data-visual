import streamlit as st # type: ignore
import pandas as pd
import plotly.express as px # type: ignore
import numpy as np

# --- 1. KONFIGURASI HALAMAN ---
# Mengatur judul halaman, ikon, dan layout. Layout "wide" membuat dashboard memenuhi layar.
st.set_page_config(page_title="Superstore Sales Dashboard", 
                   page_icon="🛒", 
                   layout="wide")

# --- 2. MEMBACA DAN MEMBERSIHKAN DATA ---
# Membaca data langsung dari file CSV. Pastikan file CSV ada di folder yang sama.
@st.cache_data # Cache data untuk performa lebih baik
def load_data():
    return pd.read_csv("Sample-Superstore.csv", encoding="latin1")

try:
    df = load_data()
except FileNotFoundError:
    st.error("File 'Sample-Superstore.csv' tidak ditemukan.")
    st.stop()


# Konversi kolom tanggal dari object/string ke format datetime. Ini penting untuk analisis waktu.
df["Order Date"] = pd.to_datetime(df["Order Date"])

# --- 3. SIDEBAR UNTUK FILTER ---
st.sidebar.header("Filter Data di Sini:")

# Filter berdasarkan Region
region = st.sidebar.multiselect(
    "Pilih Region:",
    options=df["Region"].unique(),
    default=df["Region"].unique() # Defaultnya memilih semua region
)

# Filter berdasarkan Category
category = st.sidebar.multiselect(
    "Pilih Kategori Produk:",
    options=df["Category"].unique(),
    default=df["Category"].unique()
)
# Filter berdasarkan Rentang Tanggal
start_date, end_date = st.sidebar.date_input(
    "Rentang Tanggal:",
    [df["Order Date"].min(), df["Order Date"].max()]
)


# Terapkan filter ke DataFrame
df_selection = df.query(
    "Region in @region and Category in @category"
)

df_selection = df_selection[
    (df_selection["Order Date"] >= pd.Timestamp(start_date)) &
    (df_selection["Order Date"] <= pd.Timestamp(end_date))
]
# Cek jika dataframe kosong setelah difilter
if df_selection.empty:
    st.warning("Tidak ada data yang tersedia untuk filter yang dipilih.")
    st.stop()

# --- 4. HALAMAN UTAMA DASHBOARD ---
st.title("🛒 Dashboard Penjualan Superstore")
st.markdown("##") # Memberi spasi

# Menampilkan metrik utama (KPIs)
total_sales = int(df_selection["Sales"].sum())
total_profit = int(df_selection["Profit"].sum())
average_profit_ratio = round((df_selection["Profit"].sum() / df_selection["Sales"].sum()) * 100, 2)

kolom_kiri, kolom_tengah, kolom_kanan = st.columns(3)
with kolom_kiri:
    st.metric(label="Total Penjualan", value=f"US$ {total_sales:,}")
with kolom_tengah:
    st.metric(label="Total Keuntungan", value=f"US$ {total_profit:,}")
with kolom_kanan:
    st.metric(label="Rasio Keuntungan Rata-rata", value=f"{average_profit_ratio}%")

st.markdown("---") # Garis pemisah

# --- 5. VISUALISASI DATA ---

# Grafik 1: Penjualan per Sub-Kategori (Bar Chart)
sales_by_subcategory = df_selection.groupby(by=["Sub-Category"])[["Sales"]].sum().sort_values(by="Sales")

fig_sales_subcategory = px.bar(
    sales_by_subcategory,
    x="Sales",
    y=sales_by_subcategory.index,
    orientation="h",
    title="<b>Penjualan berdasarkan Sub-Kategori</b>",
    color="Sales",  # warna value sales
    color_continuous_scale=px.colors.sequential.Blues,  # gradasi biru
)
fig_sales_subcategory.update_layout(
    plot_bgcolor="rgba(0,0,0,0)",
    paper_bgcolor="rgba(0,0,0,0)",  # transparan
    font=dict(color="black"),
)

# Grafik 2: Tren Penjualan Tahunan (Line Chart)
# Resample data per bulan ('M') untuk melihat tren
df_selection = df_selection.copy()
df_selection['MonthYear'] = df_selection['Order Date'].dt.to_period('M').dt.to_timestamp()

sales_over_time = df_selection.groupby('MonthYear')['Sales'].sum().reset_index()

fig_sales_over_time = px.line(
    sales_over_time,
    x="MonthYear",
    y="Sales",
    title="<b>Tren Penjualan Tahunan</b>",
    template="plotly_white"
)
fig_sales_over_time.update_layout(plot_bgcolor="rgba(0,0,0,0)")

#grafik 3: Top 10 Kota dengan Penjualan Tertinggi (Bar Chart Horizontal)
# Mengelompokkan data berdasarkan kota dan menjumlahkan penjualan
sales_by_city = (
    df_selection.groupby("City")[["Sales"]]
    .sum()
    .sort_values(by="Sales", ascending=False)  # urutkan dari besar ke kecil
    .reset_index()
    .nlargest(10, "Sales")  # ambil hanya 10 kota dengan penjualan terbesar
)

fig_sales_city = px.bar(
    sales_by_city,
    x="Sales",
    y="City",
    orientation="h",  # horizontal biar label kota lebih mudah dibaca
    title="Top 10 Kota dengan Penjualan Tertinggi",
    text_auto='.2s',
    template="plotly_white"
)

fig_sales_city.update_layout(
    plot_bgcolor="rgba(0,0,0,0)",
    yaxis=dict(categoryorder="total ascending")  # urutkan dari kecil ke besar supaya bar terpanjang di atas
)

#grafik 4: Distribusi Penjualan berdasarkan Kategori (Pie Chart)
# Mengelompokkan data berdasarkan kategori dan menjumlahkan penjualan
sales_by_category = ( df_selection.groupby("Category")[["Sales"]]
    .sum()
    .reset_index()
    )

fig_sales_category = px.pie(
    sales_by_category,
    values='Sales',
    names='Category',
    title='Distribusi Penjualan berdasarkan Kategori',
    color='Category',
    color_discrete_map={'Furniture':'lightcyan',
                        'Office Supplies':'cyan',
                        'Technology':'royalblue'}
)
fig_sales_category.update_traces(pull=[0, 0, 0.2], textinfo='percent+label')
    
#grafik 5 : profit berdasarkan segment
# Mengelompokkan data berdasarkan segment dan menjumlahkan profit
profit_by_segment = ( df_selection.groupby("Segment")[["Profit"]]
    .sum()
    .reset_index()
    )
fig_profit_segment = px.pie(
    profit_by_segment,
    values='Profit',
    names='Segment',
    title='Distribusi Profit berdasarkan Segment',
    color='Segment',
    color_discrete_map={'Consumer':'lightcyan',
                        'Corporate':'cyan',
                        'Home Office':'royalblue'}
)
fig_profit_segment.update_traces(pull=[0, 0, 0.2], textinfo='percent+label')

#grafik  6 : korelasi diskon dengan profit

profit_by_discount = df_selection.groupby("Discount")[["Profit"]].sum().reset_index()
corr = df_selection["Discount"].corr(df_selection["Profit"])
fig_profit_discount = px.scatter(
    profit_by_discount,
    x="Discount",
    y="Profit",
    title=f"<b>Korelasi Diskon dengan Profit: {corr:.2f}</b>",
    trendline="ols",
    template="plotly_white"

)
fig_profit_discount.update_layout(plot_bgcolor="rgba(0,0,0,0)",
    paper_bgcolor="rgba(0,0,0,0)",
                                  yaxis_tickprefix="US$ ",
                                  xaxis_tickformat=",")
# Tampilkan grafik dalam dua kolom
kolom_grafik_1, kolom_grafik_2 = st.columns(2)
kolom_grafik_1.plotly_chart(fig_sales_subcategory, use_container_width=True)
kolom_grafik_2.plotly_chart(fig_sales_over_time, use_container_width=True)
kolom_grafik_3, kolom_grafik_4 = st.columns(2)
kolom_grafik_3.plotly_chart(fig_sales_city, use_container_width=True)
kolom_grafik_4.plotly_chart(fig_sales_category, use_container_width=True)
kolom_grafik_5, kolom_grafik_6 = st.columns(2)
kolom_grafik_5.plotly_chart(fig_profit_segment, use_container_width=True)
kolom_grafik_6.plotly_chart(fig_profit_discount, use_container_width=True)
# Menampilkan data mentah di akhir halaman
st.dataframe(df_selection)