import csv
import subprocess
import sys
from pathlib import Path

project = Path(__file__).resolve().parent
evidence = project / "validation-evidence"
evidence.mkdir(exist_ok=True)
script = project / "clean_data.py"

normal = evidence / "normal-input.csv"
normal.write_text(
    "order_id,date,region,category,quantity,unit_price,unit_cost,returned\n"
    "SYN-NORMAL-01,2026-01-10,North,Office,6,80,50,0\n",
    encoding="utf-8"
)

empty = evidence / "empty-input.csv"
empty.write_bytes(b"")
negative = evidence / "negative-price-input.csv"
negative.write_text(
    "order_id,date,region,category,quantity,unit_price,unit_cost,returned\n"
    "SYN-NEG-01,2026-01-10,North,Office,2,-10,5,0\n",
    encoding="utf-8"
)

cases = [
    ("T01", "Normal input", normal, "One clean row with net_sales 480.00"),
    ("T02", "Empty input", empty,
     "Reject input with a nonzero exit code and clear error"),
    ("T03", "Negative price", negative,
     "Quarantine the row for a negative price"),
]

results = []

for test_id, name, source, expected in cases:
    output = evidence / test_id
    run = subprocess.run(
        [sys.executable, str(script), str(source), str(output)],
        capture_output=True, text=True
    )

    log = evidence / f"{test_id}.txt"
    # Keep local machine paths out of logs intended for sharing.
    stdout = run.stdout.replace(str(project), "<project>")
    stderr = run.stderr.replace(str(project), "<project>")
    log.write_text(
        f"Exit code: {run.returncode}\n"
        f"STDOUT:\n{stdout}\nSTDERR:\n{stderr}",
        encoding="utf-8"
    )

    if test_id == "T01":
        with (output / "retail-sales-clean.csv").open(
            newline="", encoding="utf-8"
        ) as f:
            rows = list(csv.DictReader(f))
        observed = f"{len(rows)} clean rows"
        passed = run.returncode == 0 and len(rows) == 1 and rows[0]["net_sales"] == "480.00"
        if rows:
            observed += f"; net_sales={rows[0]['net_sales']}"

    elif test_id == "T02":
        observed = f"Exit code {run.returncode}; {run.stderr.strip()}"
        passed = run.returncode != 0 and "ERROR:" in run.stderr

    else:
        with (output / "quarantine.csv").open(
            newline="", encoding="utf-8"
        ) as f:
            rows = list(csv.DictReader(f))
        reason = rows[0]["quarantine_reason"] if rows else "none"
        observed = f"{len(rows)} quarantined; reason={reason}"
        passed = run.returncode == 0 and len(rows) == 1 and reason == "unit_price_must_be_nonnegative"

    results.append({
        "test_id": test_id,
        "test_case": name,
        "expected": expected,
        "observed": observed,
        "pass_fail": "PASS" if passed else "FAIL",
        "evidence": f"validation-evidence/{test_id}.txt",
    })
    print(test_id, name, "PASS" if passed else "FAIL", observed)

with (project / "output/validation-results.csv").open(
    "w", newline="", encoding="utf-8"
) as f:
    writer = csv.DictWriter(f, fieldnames=results[0].keys())
    writer.writeheader()
    writer.writerows(results)
