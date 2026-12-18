import csv
from collections import Counter
from datetime import date
from pathlib import Path

source = Path(__file__).resolve().parent / "input" / "retail-sales-raw.csv"

with source.open(newline="", encoding="utf-8-sig") as f:
    rows = list(csv.DictReader(f))

exact_counts = Counter(tuple(row.values()) for row in rows)
id_counts = Counter(row["order_id"] for row in rows)

invalid_dates = []
missing_prices = []

for line_number, row in enumerate(rows, start=2):
    try:
        date.fromisoformat(row["date"])
    except ValueError:
        invalid_dates.append((line_number, row["order_id"], row["date"]))

    if not row["unit_price"].strip():
        missing_prices.append((line_number, row["order_id"]))

print(f"Input rows: {len(rows)}")
print(f"Exact duplicate rows beyond first copy: {sum(n - 1 for n in exact_counts.values() if n > 1)}")
print(f"Order IDs appearing more than once: {sum(n > 1 for n in id_counts.values())}")
print(f"Rows beyond first copy for repeated order IDs: {sum(n - 1 for n in id_counts.values() if n > 1)}")
print(f"Invalid dates: {len(invalid_dates)}")
print(f"Missing unit prices: {len(missing_prices)}")
print(f"Invalid date details: {invalid_dates}")
print(f"Missing price details: {missing_prices}")
