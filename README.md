# Sales Performance Dashboard

A complete, beginner-friendly Python + pandas + SQLite + Matplotlib project based on the supplied project brief.

## Features
- Generates a repeatable retail sales dataset (2,040 raw rows).
- Cleans duplicate IDs, mixed date formats, invalid quantities, and blank product/region values.
- Recalculates `amount = quantity * unit_price * (1 - discount)`.
- Loads cleaned data into SQLite and runs KPI SQL queries.
- Reconciles pandas totals against SQL totals.
- Creates three PNG charts.
- Includes an optional interactive Streamlit dashboard.

## Requirements
- Python 3.10 or newer
- VS Code (or any Python IDE)

## Setup (VS Code terminal)

Open this folder in VS Code, then run:

### macOS / Linux
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python run_project.py
```

### Windows
```bat
py -m venv .venv
.venv\\Scripts\\activate
pip install -r requirements.txt
python run_project.py
```

The pipeline creates:
- `data/raw/sales_raw.csv`
- `data/clean/sales_clean.csv`
- `data/clean/sales.db`
- `reports/data_quality_report.md`
- `reports/reconciliation.md`
- `reports/sql_results/*.csv`
- `charts/*.png`

## Open the interactive dashboard (optional)
After running the pipeline:
```bash
streamlit run app.py
```
Then open the local URL shown in the terminal (usually http://localhost:8501).

## Run individual steps
Run from the project root:
```bash
python src/generate_data.py
python src/clean_sales.py
python src/build_database.py
python src/make_charts.py
```
Run them in that order. `python run_project.py` runs all steps automatically.

## Project structure
```text
Sales_Performance_Dashboard/
├── app.py
├── run_project.py
├── requirements.txt
├── README.md
├── src/
│   ├── generate_data.py
│   ├── clean_sales.py
│   ├── build_database.py
│   └── make_charts.py
├── sql/
│   ├── schema.sql
│   └── queries.sql
├── data/
│   ├── raw/
│   └── clean/
├── reports/
└── charts/
```

## Notes
- The dataset is generated sample data, not a live Kaggle download.
- Returns/negative quantities are excluded, matching the supplied brief.
- SQLite is used because it is included with Python. The SQL is intentionally basic and can be adapted for Oracle.
