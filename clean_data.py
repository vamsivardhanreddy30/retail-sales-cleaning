import csv
import sys
from datetime import date
from decimal import Decimal
from pathlib import Path

project = Path(__file__).resolve().parent
source = Path(sys.argv[1]) if len(sys.argv) > 1 else project / "input" / "retail-sales-raw.csv"
output = Path(sys.argv[2]) if len(sys.argv) > 2 else project / "output"
output.mkdir(parents=True, exist_ok=True)

with source.open(newline="", encoding="utf-8-sig") as f:
    reader = csv.DictReader(f)
    fields = reader.fieldnames
    rows = [
        {"source_row": str(line_number), **row}
        for line_number, row in enumerate(reader, start=2)
    ]

if not fields or not rows:
    raise SystemExit("ERROR: input CSV must have a header and at least one data row.")

# Remove exact copies only, keeping their first occurrence.
seen = set()
unique_rows = []
duplicate_rows = []

for row in rows:
    fingerprint = tuple(row[field] for field in fields)
    if fingerprint in seen:
        duplicate_rows.append(row)
    else:
        seen.add(fingerprint)
        unique_rows.append(row)

clean_rows = []
quarantine_rows = []

for row in unique_rows:
    row["category"] = row["category"].strip()
    problems = []

    try:
        date.fromisoformat(row["date"].strip())
    except ValueError:
        problems.append("invalid_date")

    price_text = row["unit_price"].strip()
    if not price_text:
        problems.append("missing_unit_price")
    else:
        try:
            price = Decimal(price_text)
            if not price.is_finite() or price < 0:
                problems.append("unit_price_must_be_nonnegative")
        except Exception:
            problems.append("unit_price_not_numeric")

    if problems:
        quarantine_rows.append({
            **row,
            "quarantine_reason": ";".join(problems),
        })
        continue

    quantity = Decimal(row["quantity"].strip())
    price = Decimal(price_text)
    net_sales = Decimal("0") if row["returned"].strip() == "1" else quantity * price

    clean_rows.append({
        **row,
        "net_sales": f"{net_sales:.2f}",
    })

clean_fields = ["source_row", *fields, "net_sales"]
quarantine_fields = ["source_row", *fields, "quarantine_reason"]

with (output / "retail-sales-clean.csv").open("w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=clean_fields)
    writer.writeheader()
    writer.writerows(clean_rows)

with (output / "quarantine.csv").open("w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=quarantine_fields)
    writer.writeheader()
    writer.writerows(quarantine_rows)

print(f"Input rows: {len(rows)}")
print(f"Exact duplicate rows removed: {len(duplicate_rows)}")
print(f"Rows after exact deduplication: {len(unique_rows)}")
print(f"Quarantined unique rows: {len(quarantine_rows)}")
print(f"Clean output rows: {len(clean_rows)}")
print(f"Reconciliation (clean + quarantine + duplicates): "
      f"{len(clean_rows) + len(quarantine_rows) + len(duplicate_rows)}")
print(f"Clean CSV: {output / 'retail-sales-clean.csv'}")
print(f"Quarantine CSV: {output / 'quarantine.csv'}")


