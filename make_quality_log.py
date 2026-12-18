import csv
from collections import Counter
from pathlib import Path

project = Path(__file__).resolve().parent
output = project / "output"


def read_csv(path):
    with path.open(newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


raw = read_csv(project / "input" / "retail-sales-raw.csv")
clean = read_csv(output / "retail-sales-clean.csv")
quarantine = read_csv(output / "quarantine.csv")
counts = Counter(tuple(row.items()) for row in raw)
duplicates = sum(n - 1 for n in counts.values() if n > 1)
reasons = [set(row["quarantine_reason"].split(";")) for row in quarantine]

checks = [
    ("Input rows", len(raw), "Original CSV data rows"),
    ("Exact duplicate copies removed", duplicates, "First copy retained"),
    ("Rows after deduplication", len(raw) - duplicates, "Before quarantine"),
    ("Unique rows with invalid dates", sum("invalid_date" in r for r in reasons), "After deduplication"),
    ("Unique rows with missing prices", sum("missing_unit_price" in r for r in reasons), "After deduplication"),
    ("Rows with both issues", sum({"invalid_date", "missing_unit_price"} <= r for r in reasons), "Counted once in quarantine"),
    ("Quarantined unique rows", len(quarantine), "See quarantine.csv"),
    ("Clean output rows", len(clean), "See retail-sales-clean.csv"),
    ("Reconciliation", len(clean) + len(quarantine) + duplicates, "Should equal input rows"),
    ("Net sales rule", "quantity * unit_price for nonreturned rows; 0 for returned rows", "Unit cost retained separately"),
    ("Category rule", "Trim leading and trailing whitespace", "Raw CSV unchanged"),
]

with (output / "quality-log.csv").open("w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(["check", "result", "notes"])
    writer.writerows(checks)

print(f"Quality log: {output / 'quality-log.csv'}")
print(f"Reconciliation: {len(clean) + len(quarantine) + duplicates} of {len(raw)}")
