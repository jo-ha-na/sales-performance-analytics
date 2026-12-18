
import streamlit as st
import pandas as pd
import plotly.express as px

# PAGE CONFIGURATION
st.set_page_config(
    page_title="Galaxy Planet Store Analytics",
    page_icon="🪐",
    layout="wide"
)

# LOAD DATA
@st.cache_data
def load_data():
    df = pd.read_csv("sales_data_planets.csv")
    df["Order_Date"] = pd.to_datetime(df["Order_Date"])
    return df

df = load_data()

# TITLE
st.title("🪐 Galaxy Planet Store")
st.subheader("Planet Sales Performance Analytics")
st.caption("Business Intelligence Dashboard | 2025 | Simulated data")

# SIDEBAR FILTERS
st.sidebar.header("Dashboard Filters")

regions = ["All"] + sorted(df["Region"].unique().tolist())
selected_region = st.sidebar.selectbox("Select Region", regions)

planets = ["All"] + sorted(df["Planet"].unique().tolist())
selected_planet = st.sidebar.selectbox("Select Planet", planets)

# FILTER DATA
filtered_df = df.copy()

if selected_region != "All":
    filtered_df = filtered_df[
        filtered_df["Region"] == selected_region
    ]

if selected_planet != "All":
    filtered_df = filtered_df[
        filtered_df["Planet"] == selected_planet
    ]

# KPI CALCULATIONS
revenue = filtered_df["Revenue_USD"].sum()
profit = filtered_df["Profit_USD"].sum()
orders = filtered_df["Order_ID"].nunique()
quantity = filtered_df["Quantity"].sum()

margin = (profit / revenue * 100) if revenue else 0

# KPI DISPLAY
st.header("📊 Business Performance")

col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Revenue", f"${revenue:,.0f}")
col2.metric("Total Profit", f"${profit:,.0f}")
col3.metric("Total Orders", f"{orders:,}")
col4.metric("Profit Margin", f"{margin:.2f}%")

st.divider()

# REVENUE BY PLANET
st.header("🪐 Sales Performance by Planet")

planet_sales = (
    filtered_df.groupby("Planet", as_index=False)
    .agg(
        Revenue=("Revenue_USD", "sum"),
        Profit=("Profit_USD", "sum"),
        Quantity=("Quantity", "sum")
    )
)

fig1 = px.bar(
    planet_sales.sort_values("Revenue", ascending=False),
    x="Planet",
    y="Revenue",
    color="Planet",
    title="Revenue by Planet",
    template="plotly_dark"
)

st.plotly_chart(fig1, use_container_width=True)

# REGIONAL PERFORMANCE
st.header("🌍 Regional Performance")

region_sales = (
    filtered_df.groupby("Region", as_index=False)
    ["Revenue_USD"].sum()
)

fig2 = px.pie(
    region_sales,
    names="Region",
    values="Revenue_USD",
    title="Revenue Distribution by Region",
    template="plotly_dark"
)

st.plotly_chart(fig2, use_container_width=True)

# MONTHLY SALES TREND
st.header("📈 Monthly Revenue Trend")

filtered_df["Month"] = (
    filtered_df["Order_Date"].dt.to_period("M").astype(str)
)

monthly_sales = (
    filtered_df.groupby("Month", as_index=False)
    ["Revenue_USD"].sum()
)

fig3 = px.line(
    monthly_sales,
    x="Month",
    y="Revenue_USD",
    markers=True,
    title="Monthly Revenue Evolution",
    template="plotly_dark"
)

st.plotly_chart(fig3, use_container_width=True)

# PROFITABILITY
st.header("💰 Planet Profitability")

profitability = (
    filtered_df.groupby("Planet")
    .agg(
        Revenue=("Revenue_USD", "sum"),
        Profit=("Profit_USD", "sum")
    )
)

profitability["Profit_Margin"] = (
    profitability["Profit"] /
    profitability["Revenue"] * 100
)

st.dataframe(
    profitability.sort_values(
        "Profit_Margin", ascending=False
    ).round(2),
    use_container_width=True
)

# FOOTER
st.divider()
st.caption(
    "Galaxy Planet Store | Portfolio Data Analytics Project | "
    "Dataset: Simulated commercial transactions"
)
