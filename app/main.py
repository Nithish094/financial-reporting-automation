import streamlit as st
from google.cloud import bigquery
import pandas as pd
import os

# --------------------------------------------------
# PAGE CONFIG
# --------------------------------------------------
st.set_page_config(
    page_title="Financial Analytics Platform",
    layout="wide",
    page_icon="📈"
)

st.markdown("""
# 📈 Financial Analytics Platform  
### Executive Cloud-Based Reporting System
""")

st.markdown("---")

# --------------------------------------------------
# GCP CONFIG
# --------------------------------------------------
os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = "config/gcp_key.json"

PROJECT_ID = "financial-reporting-dw"
DATASET_ID = "financial_dw"

client = bigquery.Client()

# --------------------------------------------------
# LOAD DATA
# --------------------------------------------------
@st.cache_data
def load_financial_data():
    query = f"""
    SELECT 
        f.company_id,
        c.Company,
        c.Category,
        d.year,
        d.report_date,
        m.metric_name,
        f.metric_value
    FROM `{PROJECT_ID}.{DATASET_ID}.fact_financials` f
    JOIN `{PROJECT_ID}.{DATASET_ID}.dim_company` c
        ON f.company_id = c.company_id
    JOIN `{PROJECT_ID}.{DATASET_ID}.dim_date` d
        ON f.date_id = d.date_id
    JOIN `{PROJECT_ID}.{DATASET_ID}.dim_metric` m
        ON f.metric_id = m.metric_id
    """
    df = client.query(query).to_dataframe()
    df["metric_value"] = pd.to_numeric(df["metric_value"], errors="coerce")
    return df


@st.cache_data
def load_stock_data():
    query = f"""
    SELECT 
        s.company_id,
        c.Company,
        d.report_date,
        s.Close
    FROM `{PROJECT_ID}.{DATASET_ID}.fact_stock_prices` s
    JOIN `{PROJECT_ID}.{DATASET_ID}.dim_company` c
        ON s.company_id = c.company_id
    JOIN `{PROJECT_ID}.{DATASET_ID}.dim_date` d
        ON s.date_id = d.date_id
    """
    return client.query(query).to_dataframe()


df = load_financial_data()
stock_df = load_stock_data()

# --------------------------------------------------
# SIDEBAR FILTERS
# --------------------------------------------------
st.sidebar.header("Filters")

company_list = sorted(df["Company"].unique())
selected_company = st.sidebar.selectbox("Select Company", company_list)

company_df = df[df["Company"] == selected_company]

year_list = sorted(company_df["year"].unique())
selected_year = st.sidebar.selectbox("Select Year", year_list)

filtered_df = company_df[company_df["year"] == selected_year]

# --------------------------------------------------
# CREATE TABS
# --------------------------------------------------
tab1, tab2, tab3 = st.tabs([
    "📊 Executive Overview",
    "🏢 Company Deep Dive",
    "📈 Market Insights"
])

# --------------------------------------------------
# HELPER FUNCTION
# --------------------------------------------------
def format_number(num):
    if abs(num) >= 1_000_000:
        return f"${num/1_000_000:.1f}M"
    elif abs(num) >= 1_000:
        return f"${num/1_000:.1f}K"
    else:
        return f"${num:.0f}"

# --------------------------------------------------
# KPI CALCULATIONS
# --------------------------------------------------
revenue = filtered_df[
    filtered_df["metric_name"].str.contains("Revenue", case=False)
]["metric_value"].sum()

net_profit = filtered_df[
    filtered_df["metric_name"].str.contains("Net", case=False)
]["metric_value"].sum()

market_cap = filtered_df[
    filtered_df["metric_name"].str.contains("Market", case=False)
]["metric_value"].sum()

profit_margin = (net_profit / revenue * 100) if revenue != 0 else 0

previous_year = selected_year - 1
prev_df = company_df[company_df["year"] == previous_year]

prev_revenue = prev_df[
    prev_df["metric_name"].str.contains("Revenue", case=False)
]["metric_value"].sum()

revenue_growth = (
    (revenue - prev_revenue) / prev_revenue * 100
    if prev_revenue != 0 else 0
)

# --------------------------------------------------
# TAB 1 — EXECUTIVE OVERVIEW
# --------------------------------------------------
with tab1:

    st.subheader("📌 Executive KPI Summary")

    k1, k2, k3, k4 = st.columns(4)

    k1.metric("Revenue", format_number(revenue), f"{revenue_growth:.1f}% YoY")
    k2.metric("Net Profit", format_number(net_profit))
    k3.metric("Market Cap", format_number(market_cap))
    k4.metric("Profit Margin", f"{profit_margin:.1f}%")

    st.markdown("---")

    st.subheader("📈 Revenue Trend")
    rev_trend = company_df[
        company_df["metric_name"].str.contains("Revenue", case=False)
    ].groupby("year")["metric_value"].sum()

    st.line_chart(rev_trend)

# --------------------------------------------------
# TAB 2 — COMPANY DEEP DIVE
# --------------------------------------------------
with tab2:

    st.subheader("📊 Net Profit Trend")
    profit_trend = company_df[
        company_df["metric_name"].str.contains("Net", case=False)
    ].groupby("year")["metric_value"].sum()

    st.bar_chart(profit_trend)

    st.markdown("---")

    st.subheader("📊 Revenue vs Net Profit Comparison")

    compare_df = company_df[
        company_df["metric_name"].str.contains("Revenue|Net", case=False)
    ]

    pivot = compare_df.pivot_table(
        index="year",
        columns="metric_name",
        values="metric_value",
        aggfunc="sum"
    )

    st.line_chart(pivot)

    st.markdown("---")

    st.subheader("📉 Stock Price Trend")

    stock_company = stock_df[stock_df["Company"] == selected_company]

    if not stock_company.empty:
        stock_company = stock_company.sort_values("report_date")
        st.line_chart(stock_company.set_index("report_date")["Close"])
    else:
        st.info("No stock data available.")

# --------------------------------------------------
# TAB 3 — MARKET INSIGHTS
# --------------------------------------------------
with tab3:

    import matplotlib.pyplot as plt

    st.subheader("🏆 Top 5 Companies by Revenue Share")

    top5 = df[
        (df["year"] == selected_year) &
        (df["metric_name"].str.contains("Revenue", case=False))
    ]

    top5 = top5.groupby("Company")["metric_value"].sum().sort_values(ascending=False).head(5)

    if not top5.empty:

        # Corporate color palette
        colors = ["#00BFFF", "#1f77b4", "#2ca02c", "#ff7f0e", "#9467bd"]

        fig, ax = plt.subplots(figsize=(4, 4), facecolor="#0E1117")
        ax.set_facecolor("#0E1117")

        wedges, texts, autotexts = ax.pie(
            top5,
            labels=top5.index,
            autopct="%1.1f%%",
            startangle=90,
            colors=colors,
            wedgeprops=dict(width=0.35),  # thinner = more elegant
            textprops=dict(color="white", fontsize=10)
        )

        # Center Total Revenue
        total_revenue = top5.sum()
        ax.text(
            0, 0,
            f"${total_revenue:,.0f}",
            ha="center",
            va="center",
            fontsize=16,
            fontweight="bold",
            color="white"
        )

        ax.set_title("Revenue Market Share (%)", color="white", fontsize=12)
        ax.axis("equal")

        col1, col2, col3 = st.columns([1,2,1])
        with col2:
            st.pyplot(fig)

    else:
        st.info("No revenue data available for selected year.")


# --------------------------------------------------
# DOWNLOAD + TABLE (GLOBAL SECTION)
# --------------------------------------------------
st.markdown("---")

st.subheader("📋 Detailed Financial Data")
st.dataframe(filtered_df)

st.subheader("⬇ Download Financial Data")

csv = filtered_df.to_csv(index=False).encode("utf-8")

st.download_button(
    label="Download CSV",
    data=csv,
    file_name=f"{selected_company}_{selected_year}_financial_data.csv",
    mime="text/csv"
)

st.markdown("---")