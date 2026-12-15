"""Clean the generated sales CSV and write a data-quality report."""
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw" / "sales_raw.csv"
CLEAN = ROOT / "data" / "clean" / "sales_clean.csv"
REPORT = ROOT / "reports" / "data_quality_report.md"


def main():
    if not RAW.exists():
        raise FileNotFoundError("Raw CSV not found. Run src/generate_data.py first.")

    log = []
    def record(check, count, action):
        log.append((check, int(count), action))

    df = pd.read_csv(RAW, dtype=str, keep_default_na=False)
    record("Rows in raw file", len(df), "Starting point")

    duplicates = df.duplicated(subset="order_id", keep="first")
    record("Duplicate order_id", duplicates.sum(), "Dropped (kept first copy)")
    df = df.loc[~duplicates].copy()

    iso = pd.to_datetime(df["order_date"], format="%Y-%m-%d", errors="coerce")
    dmy = pd.to_datetime(df["order_date"], format="%d/%m/%Y", errors="coerce")
    record("Date written as dd/mm/yyyy", (iso.isna() & dmy.notna()).sum(),
           "Converted to a real date")
    df["order_date"] = iso.fillna(dmy)

    bad_date = df["order_date"].isna()
    record("Date could not be read", bad_date.sum(), "Dropped")
    df = df.loc[~bad_date].copy()

    df["quantity"] = pd.to_numeric(df["quantity"], errors="coerce")
    df["unit_price"] = pd.to_numeric(df["unit_price"], errors="coerce")
    df["discount"] = pd.to_numeric(df["discount"], errors="coerce").fillna(0)
    bad_numbers = df["quantity"].isna() | df["unit_price"].isna()
    record("Missing quantity or unit_price", bad_numbers.sum(), "Dropped")
    df = df.loc[~bad_numbers].copy()

    invalid_quantity = df["quantity"] <= 0
    record("Quantity zero or negative", invalid_quantity.sum(),
           "Dropped (returns out of scope)")
    df = df.loc[~invalid_quantity].copy()

    for column in ["product", "region"]:
        blank = df[column].astype(str).str.strip().eq("")
        record(f"Blank {column}", blank.sum(), 'Set to "Unknown"')
        df[column] = df[column].astype(str).str.strip().where(~blank, "Unknown")

    calculated = (df["quantity"] * df["unit_price"] * (1 - df["discount"])).round(2)
    old_amount = pd.to_numeric(df["amount"], errors="coerce")
    changed = old_amount.isna() | ((calculated - old_amount).abs() > 0.01)
    record("Amount differs from formula", changed.sum(), "Replaced with formula result")
    df["amount"] = calculated

    df["year_month"] = df["order_date"].dt.strftime("%Y-%m")
    df["order_date"] = df["order_date"].dt.strftime("%Y-%m-%d")
    df = df[["order_id", "order_date", "year_month", "product", "category",
             "region", "quantity", "unit_price", "discount", "amount"]]
    record("Rows in clean file", len(df), "Final result")

    CLEAN.parent.mkdir(parents=True, exist_ok=True)
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(CLEAN, index=False)

    lines = ["# Data-Quality Report", "",
             "| Check | Rows affected | Action |", "|---|---:|---|"]
    lines += [f"| {check} | {count} | {action} |" for check, count, action in log]
    REPORT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(f"{name}: {count} -> {action}" for name, count, action in log))
    print(f"Clean data saved: {CLEAN}")


if __name__ == "__main__":
    main()
