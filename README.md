# csv-cleaner

Clean up messy CSV or Excel files with one command.

- Detects `;` or `,` separators and common encodings (UTF-8, Windows-1252)
- Normalises column names (`" Customer Name "` → `customer_name`)
- Trims spaces, removes empty rows and empty columns
- Removes duplicates (case-insensitive), on all columns or the ones you choose
- Converts date columns to `YYYY-MM-DD` (German `03.12.2026` or US `12/03/2026`)
- Works with `.csv` and `.xlsx`

## Install

```bash
pip install pandas openpyxl
```

## Usage

```bash
python csv_cleaner.py sales.csv
python csv_cleaner.py customers.xlsx -o customers_clean.xlsx --dedupe-on email --date-cols signup_date
python csv_cleaner.py us_orders.csv --date-cols order_date --monthfirst
```

Example output:

```
Saved sales_clean.csv
  rows before: 12480
  empty rows removed: 214
  empty columns removed: 2
  dates unparseable: 0
  duplicates removed: 3154
  rows after: 9112
```

## Tests

```bash
pip install pytest
pytest
```

## Need something custom?

Merging many files, special formats or a fully automated report? I build custom Python scripts:

- [Python automation for Excel, CSV and file tasks](https://www.fiverr.com/dominikschuller/automate-your-repetitive-tasks-with-a-custom-python-script)
- [Fix, debug or update your Python script](https://www.fiverr.com/dominikschuller/fix-debug-or-update-your-python-script)

## License

MIT
