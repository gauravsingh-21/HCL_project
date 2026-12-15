"""Load clean data into SQLite, run KPI queries, and reconcile pandas vs SQL."""
import sqlite3
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
CLEAN = ROOT / "data" / "clean" / "sales_clean.csv"
DB = ROOT / "data" / "clean" / "sales.db"
SCHEMA = ROOT / "sql" / "schema.sql"
QUERIES = ROOT / "sql" / "queries.sql"
RESULTS = ROOT / "reports" / "sql_results"
RECON = ROOT / "reports" / "reconciliation.md"


def read_named_queries(path):
    queries, name, body = {}, None, []
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("-- name:"):
            if name:
                queries[name] = "\n".join(body)
            name = line.split(":", 1)[1].strip()
            body = []
        elif name and not line.startswith("--"):
            body.append(line)
    if name:
        queries[name] = "\n".join(body)
    return queries


def main():
    if not CLEAN.exists():
        raise FileNotFoundError("Clean CSV not found. Run src/clean_sales.py first.")
    clean = pd.read_csv(CLEAN)
    DB.parent.mkdir(parents=True, exist_ok=True)
    if DB.exists():
        DB.unlink()

    connection = sqlite3.connect(DB)
    try:
        connection.executescript(SCHEMA.read_text(encoding="utf-8"))
        clean.to_sql("sales", connection, if_exists="append", index=False)

        RESULTS.mkdir(parents=True, exist_ok=True)
        results = {}
        for name, sql in read_named_queries(QUERIES).items():
            result = pd.read_sql_query(sql, connection)
            result.to_csv(RESULTS / f"{name}.csv", index=False)
            results[name] = result
            print(f"{name}: {len(result)} rows")

        pandas_total = round(clean["amount"].sum(), 2)
        sql_total = connection.execute(
            "SELECT ROUND(SUM(amount), 2) FROM sales"
        ).fetchone()[0]
        pandas_rows = len(clean)
        sql_rows = connection.execute("SELECT COUNT(*) FROM sales").fetchone()[0]

        pandas_top = (clean.groupby("product")["amount"].sum()
                      .round(2).sort_values(ascending=False).head(10))
        sql_top = results["top_10_products"].set_index("product")["total_sales"]
    finally:
        connection.close()

    difference = abs(pandas_total - sql_total) / pandas_total * 100 if pandas_total else 0
    rows_ok = pandas_rows == sql_rows
    total_ok = difference <= 0.1
    top_ok = list(pandas_top.index) == list(sql_top.index)

    report = [
        "# Reconciliation: pandas vs SQL", "",
        "| Check | pandas | SQL | Result |", "|---|---:|---:|---|",
        f"| Row count | {pandas_rows} | {sql_rows} | {'PASS' if rows_ok else 'FAIL'} |",
        f"| Total sales | {pandas_total:,.2f} | {sql_total:,.2f} | "
        f"{'PASS' if total_ok else 'FAIL'} (difference {difference:.4f}%, limit 0.1%) |",
        f"| Top 10 product order | same | same | {'PASS' if top_ok else 'FAIL'} |",
    ]
    RECON.parent.mkdir(parents=True, exist_ok=True)
    RECON.write_text("\n".join(report) + "\n", encoding="utf-8")
    print("\n".join(report))
    if not (rows_ok and total_ok and top_ok):
        raise RuntimeError("Pandas and SQL reconciliation failed.")
    print(f"SQLite database saved: {DB}")


if __name__ == "__main__":
    main()
