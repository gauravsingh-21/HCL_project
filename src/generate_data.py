"""Generate repeatable sample retail sales data with realistic data-quality issues."""
import csv
import random
from datetime import date, timedelta
from pathlib import Path

random.seed(42)
ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "raw" / "sales_raw.csv"

PRODUCTS = [
    ("Laptop", "Electronics", 52000),
    ("Smartphone", "Electronics", 18000),
    ("Headphones", "Electronics", 2500),
    ("Smart Watch", "Electronics", 6000),
    ("Office Chair", "Furniture", 7500),
    ("Study Table", "Furniture", 9000),
    ("Backpack", "Accessories", 1200),
    ("Water Bottle", "Accessories", 450),
    ("Notebook Pack", "Stationery", 180),
    ("Pen Set", "Stationery", 250),
    ("Desk Lamp", "Furniture", 1600),
    ("Wireless Mouse", "Electronics", 800),
]
REGIONS = ["North", "South", "East", "West"]
DISCOUNTS = [0, 0, 0, 0.05, 0.10, 0.20]
START = date(2024, 1, 1)
DAYS = 546  # through 30 June 2025


def make_row(i):
    product, category, price = random.choice(PRODUCTS)
    order_day = START + timedelta(days=random.randint(0, DAYS - 1))
    quantity = random.randint(1, 5)
    discount = random.choice(DISCOUNTS)
    amount = round(quantity * price * (1 - discount), 2)
    return {
        "order_id": f"O{i:05d}",
        "order_date": order_day.isoformat(),
        "product": product,
        "category": category,
        "region": random.choice(REGIONS),
        "quantity": quantity,
        "unit_price": price,
        "discount": discount,
        "amount": amount,
    }


def main():
    rows = [make_row(i) for i in range(1, 2001)]
    for _ in range(40):
        rows.append(dict(random.choice(rows)))

    for row in random.sample(rows, 30):
        parsed = date.fromisoformat(row["order_date"])
        row["order_date"] = parsed.strftime("%d/%m/%Y")

    for row in random.sample(rows, 25):
        row["region"] = ""
    for row in random.sample(rows, 15):
        row["quantity"] = -abs(int(row["quantity"]))
    for row in random.sample(rows, 10):
        row["product"] = ""

    random.shuffle(rows)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    columns = ["order_id", "order_date", "product", "category", "region",
               "quantity", "unit_price", "discount", "amount"]
    with OUT.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=columns)
        writer.writeheader()
        writer.writerows(rows)
    print(f"Generated {len(rows):,} raw rows: {OUT}")


if __name__ == "__main__":
    main()
