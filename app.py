"""Optional interactive Streamlit dashboard. Run: streamlit run app.py"""
from pathlib import Path
import sqlite3
import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parent
DB = ROOT / "data" / "clean" / "sales.db"

st.set_page_config(page_title="Sales Performance Dashboard", page_icon="📊", layout="wide")
st.title("📊 Sales Performance Dashboard")
st.caption("Retail sales analysis | Python • pandas • SQL • SQLite")

if not DB.exists():
    st.warning("Database not found. First run `python run_project.py` in the project terminal.")
    st.stop()

with sqlite3.connect(DB) as conn:
    data = pd.read_sql_query("SELECT * FROM sales", conn, parse_dates=["order_date"])

regions = ["All"] + sorted(data["region"].dropna().unique().tolist())
categories = ["All"] + sorted(data["category"].dropna().unique().tolist())
c1, c2 = st.columns(2)
selected_region = c1.selectbox("Region", regions)
selected_category = c2.selectbox("Category", categories)

filtered = data.copy()
if selected_region != "All":
    filtered = filtered[filtered["region"] == selected_region]
if selected_category != "All":
    filtered = filtered[filtered["category"] == selected_category]

orders = len(filtered)
units = int(filtered["quantity"].sum())
sales = float(filtered["amount"].sum())
aov = sales / orders if orders else 0

k1, k2, k3, k4 = st.columns(4)
k1.metric("Orders", f"{orders:,}")
k2.metric("Units sold", f"{units:,}")
k3.metric("Total sales", f"₹{sales:,.2f}")
k4.metric("Average order value", f"₹{aov:,.2f}")

left, right = st.columns(2)
with left:
    st.subheader("Top 10 products by sales")
    top = (filtered.groupby("product", as_index=False)["amount"].sum()
           .sort_values("amount", ascending=False).head(10).sort_values("amount"))
    st.bar_chart(top.set_index("product"))
with right:
    st.subheader("Monthly sales trend")
    monthly = filtered.assign(month=filtered["order_date"].dt.strftime("%Y-%m"))
    monthly = monthly.groupby("month")["amount"].sum().sort_index()
    st.line_chart(monthly)

left, right = st.columns(2)
with left:
    st.subheader("Sales by region")
    region_data = filtered.groupby("region")["amount"].sum().sort_values(ascending=False)
    st.bar_chart(region_data)
with right:
    st.subheader("Sales by category")
    category_data = filtered.groupby("category")["amount"].sum().sort_values(ascending=False)
    st.bar_chart(category_data)

st.subheader("Filtered order data")
st.dataframe(filtered, use_container_width=True, hide_index=True)
st.download_button("Download filtered data as CSV",
                   filtered.to_csv(index=False).encode("utf-8"),
                   file_name="filtered_sales.csv", mime="text/csv")
