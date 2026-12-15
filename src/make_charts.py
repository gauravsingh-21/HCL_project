"""Create dashboard charts from SQL result CSVs."""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "reports" / "sql_results"
CHARTS = ROOT / "charts"


def main():
    CHARTS.mkdir(parents=True, exist_ok=True)

    top = pd.read_csv(RESULTS / "top_10_products.csv").iloc[::-1]
    fig, ax = plt.subplots(figsize=(9, 5))
    ax.barh(top["product"], top["total_sales"], color="#2E75B6")
    ax.set_title("Top 10 products by sales (INR)")
    ax.set_xlabel("Total sales (INR)")
    for y, value in enumerate(top["total_sales"]):
        ax.text(value, y, f" {value:,.0f}", va="center", fontsize=8)
    fig.tight_layout()
    fig.savefig(CHARTS / "top_10_products.png", dpi=140)
    plt.close(fig)

    trend = pd.read_csv(RESULTS / "monthly_trend.csv")
    fig, ax = plt.subplots(figsize=(9, 4.5))
    ax.plot(trend["year_month"], trend["total_sales"], marker="o", color="#C55A11")
    ax.set_title("Monthly sales trend (INR)")
    ax.set_ylabel("Total sales (INR)")
    ax.tick_params(axis="x", rotation=60)
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(CHARTS / "monthly_trend.png", dpi=140)
    plt.close(fig)

    regions = pd.read_csv(RESULTS / "sales_by_region.csv")
    fig, ax = plt.subplots(figsize=(7, 4.5))
    ax.bar(regions["region"], regions["total_sales"], color="#548235")
    ax.set_title("Sales by region (INR)")
    ax.set_ylabel("Total sales (INR)")
    for x, value in zip(regions["region"], regions["total_sales"]):
        ax.text(x, value, f"{value:,.0f}", ha="center", va="bottom", fontsize=9)
    fig.tight_layout()
    fig.savefig(CHARTS / "sales_by_region.png", dpi=140)
    plt.close(fig)
    print(f"Charts saved in: {CHARTS}")


if __name__ == "__main__":
    main()
