# Retail transaction cleaning

This project cleans the supplied fictional retail transactions using Python 3 and its standard library. The raw CSV is preserved in `input/`. The data dictionary is provided as an Excel workbook for reference.

## Run in VS Code

Open this folder in VS Code and open its integrated terminal. With Python 3.12 available as `python`, run the following commands from this folder.

```powershell
python .\inspect_data.py
python .\clean_data.py
python .\make_quality_log.py
python .\validate_project.py
```

The commands regenerate the cleaned CSV, quarantine CSV, quality log, validation results and evidence. Three validation cases should report PASS. The empty input case intentionally exits with code 1 inside the validator.

## Cleaning rules

1. Compare all original fields to identify exact duplicate rows and retain the first copy. Distinct rows are not removed solely because their order IDs or amounts match.
2. Trim leading and trailing whitespace from category labels. Parse dates with Python's ISO date parser. Quarantine invalid dates and missing prices. Prices must be numeric, finite and nonnegative.
3. For nonreturned rows, calculate `net_sales` as quantity multiplied by unit price. Returned rows receive zero net sales. The script assumes quantities are numeric and `returned` is 0 or 1 in the supplied file.
4. Include `source_row` in both outputs to trace records to the original CSV. A row with multiple problems appears once in quarantine with all reasons.

## Results

The supplied file has 525 data rows. The script removes 25 exact duplicate copies, quarantines 17 unique rows and retains 483 clean rows. Of the quarantined rows, 10 have invalid dates and 8 have missing prices, with 1 row having both issues. The row counts reconcile to 525.

## Files and evidence

- `input/retail-sales-raw.csv` contains the original practice data.
- `output/retail-sales-clean.csv` contains accepted rows and calculated net sales.
- `output/quarantine.csv` records rejected rows and reasons.
- `output/quality-log.csv` summarizes the counts and rules.
- `output/validation-results.csv` follows the supplied validation template.
- `validation-evidence/` contains synthetic test inputs, outputs and captured logs.

The validator covers a normal row, an empty file and a negative price. The project is designed for the supplied schema and does not infer missing prices or dates. Review the quality log and validation results before submission.
