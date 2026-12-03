#!/usr/bin/env python3
"""csv-cleaner: clean up messy CSV or Excel files in one command.

Examples:
    python csv_cleaner.py sales.csv
    python csv_cleaner.py sales.xlsx -o clean.xlsx --dedupe-on email --date-cols order_date
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

import pandas as pd


def read_table(path: Path) -> pd.DataFrame:
    """Read a CSV (auto-detects ; or , and common encodings) or an Excel file."""
    if path.suffix.lower() in {".xlsx", ".xlsm", ".xls"}:
        return pd.read_excel(path, dtype=str)
    for encoding in ("utf-8-sig", "cp1252", "latin-1"):
        try:
            return pd.read_csv(path, sep=None, engine="python", dtype=str, encoding=encoding)
        except UnicodeDecodeError:
            continue
    raise ValueError(f"Could not read {path} with a known encoding")


def write_table(df: pd.DataFrame, path: Path) -> None:
    if path.suffix.lower() in {".xlsx", ".xlsm"}:
        df.to_excel(path, index=False)
    else:
        df.to_csv(path, index=False, encoding="utf-8")


def clean_column_name(name: str) -> str:
    name = str(name).strip().lower()
    name = re.sub(r"[^\w]+", "_", name)
    return name.strip("_") or "column"


def clean(
    df: pd.DataFrame,
    dedupe_on: list[str] | None = None,
    date_cols: list[str] | None = None,
    dayfirst: bool = True,
) -> tuple[pd.DataFrame, dict[str, int]]:
    """Return the cleaned table and a small report of what changed."""
    report: dict[str, int] = {"rows_before": len(df)}

    df = df.copy()
    df.columns = [clean_column_name(c) for c in df.columns]

    # Trim whitespace and turn empty strings into missing values
    for col in df.columns:
        df[col] = df[col].astype("string").str.strip().replace("", pd.NA)

    # Drop rows and columns that are completely empty
    before = len(df)
    df = df.dropna(how="all")
    report["empty_rows_removed"] = before - len(df)
    cols_before = df.shape[1]
    df = df.dropna(axis=1, how="all")
    report["empty_columns_removed"] = cols_before - df.shape[1]

    # Normalise date columns to ISO format (YYYY-MM-DD)
    report["dates_unparseable"] = 0
    for col in date_cols or []:
        col = clean_column_name(col)
        if col not in df.columns:
            raise KeyError(f"Date column '{col}' not found. Columns: {list(df.columns)}")
        parsed = pd.to_datetime(df[col], dayfirst=dayfirst, errors="coerce", format="mixed")
        report["dates_unparseable"] += int((parsed.isna() & df[col].notna()).sum())
        df[col] = parsed.dt.strftime("%Y-%m-%d").astype("string")

    # Remove duplicates (case-insensitive)
    subset = [clean_column_name(c) for c in dedupe_on] if dedupe_on else list(df.columns)
    missing = [c for c in subset if c not in df.columns]
    if missing:
        raise KeyError(f"Columns not found for de-duplication: {missing}")
    key = df[subset].apply(lambda s: s.str.lower())
    before = len(df)
    df = df[~key.duplicated(keep="first")]
    report["duplicates_removed"] = before - len(df)

    report["rows_after"] = len(df)
    return df.reset_index(drop=True), report


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Clean up a messy CSV or Excel file.")
    parser.add_argument("input", type=Path, help="CSV or Excel file to clean")
    parser.add_argument("-o", "--output", type=Path, help="output file (default: <input>_clean.<ext>)")
    parser.add_argument("--dedupe-on", nargs="+", metavar="COL", help="columns that identify a duplicate (default: all)")
    parser.add_argument("--date-cols", nargs="+", metavar="COL", help="columns to convert to YYYY-MM-DD")
    parser.add_argument("--monthfirst", action="store_true", help="read dates as MM/DD (US) instead of DD.MM")
    args = parser.parse_args(argv)

    if not args.input.exists():
        print(f"File not found: {args.input}", file=sys.stderr)
        return 1

    output = args.output or args.input.with_name(f"{args.input.stem}_clean{args.input.suffix}")
    df, report = clean(read_table(args.input), args.dedupe_on, args.date_cols, dayfirst=not args.monthfirst)
    write_table(df, output)

    print(f"Saved {output}")
    for name, value in report.items():
        print(f"  {name.replace('_', ' ')}: {value}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
