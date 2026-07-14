"""
Exercise 2: CSV -> JSON (stdlib csv + json)
==============================================

What this teaches:
    Reading tabular data with the standard library's `csv.DictReader` (no
    pandas yet -- that's Exercise 4), aggregating it into a plain dict, and
    writing that dict out as JSON with `json.dump`. JSON <-> dict is your
    MERN home turf: this is the same shape of work as parsing a fetch()
    response body, just on the Python/backend side of an API instead of
    the frontend. It also covers handling messy real-world rows: a row
    with a missing (empty) number should be skipped, not crash the script.

How to run it:
    python phase-01-python-for-data/exercises/02_csv_json.py

What success looks like:
    Prints the computed per-region revenue totals, writes
    outputs/summary.json (created next to this script), and prints:
        All checks passed!

If this fails:
    - `NotImplementedError: TODO ...` -> implement the TODO functions below
      in order; each one's docstring has the exact rules and hints.
    - `FileNotFoundError` for sales.csv -> run the script from anywhere,
      it locates `data/sales.csv` relative to this file automatically
      (via `Path(__file__).parent`) -- you don't need to `cd` anywhere
      first.
    - `AssertionError` on a totals check -> re-read TODO 2's rule about
      skipping rows where `units` or `unit_price` is missing/non-numeric
      (two rows in sales.csv are deliberately messy this way) -- if you
      count them as zero instead of skipping them, or crash on them, your
      totals will be off.
"""

import csv
import json
from pathlib import Path

DATA_PATH = Path(__file__).parent / "data" / "sales.csv"
OUTPUT_PATH = Path(__file__).parent / "outputs" / "summary.json"


def read_sales_rows(csv_path: Path) -> list[dict[str, str]]:
    """
    TODO 1: Read `csv_path` with `csv.DictReader` and return a list of rows,
    where each row is the dict `DictReader` gives you (all values are
    still raw strings at this point -- e.g. "10", not 10; "" for an empty
    cell, never None).

    Hints:
      - Open the file with `open(csv_path, newline="")` -- the `newline=""`
        is required by the csv module on all platforms, including Windows,
        so line endings inside quoted fields aren't mangled.
      - `csv.DictReader(f)` uses the first row as field names automatically.
      - `list(reader)` turns the reader into a list of dicts.
    """
    raise NotImplementedError("TODO 1: implement read_sales_rows using csv.DictReader")


def revenue_by_region(rows: list[dict[str, str]]) -> dict[str, float]:
    """
    TODO 2: Given the rows from `read_sales_rows`, compute total revenue
    (units * unit_price) per region, and return a dict like
    {"North": 931.67, "South": 1114.03, ...}.

    Rules:
      - revenue for a row = int(row["units"]) * float(row["unit_price"])
      - Some rows in sales.csv are messy: a row may have an empty string
        for "units" or "unit_price" (missing data). Converting an empty
        string with `int()` or `float()` raises `ValueError` -- catch that
        with try/except and SKIP the row entirely (don't add anything to
        any region's total for it). This is the "Errors & logging" pattern
        from LESSON.md section 5 applied to real messy data.
      - Round each region's final total to 2 decimal places with
        `round(total, 2)` before returning it (currency values shouldn't
        carry binary floating-point noise like 931.6699999999999).
      - The "date" column's exact format doesn't matter for this function
        -- one row uses "01/12/2024" instead of "2024-01-12" and you can
        ignore that difference entirely; it isn't used in this calculation.

    Hints:
      - Start with an empty dict, and for each valid row do
        `totals[region] = totals.get(region, 0.0) + revenue`.
    """
    raise NotImplementedError(
        "TODO 2: implement revenue_by_region, skipping rows with missing units/unit_price"
    )


def write_summary_json(summary: dict[str, float], out_path: Path) -> None:
    """
    TODO 3: Write `summary` to `out_path` as JSON (indent=2 for readability).

    Rules:
      - Create the parent directory first if it doesn't exist:
        `out_path.parent.mkdir(exist_ok=True)`. `exist_ok=True` means this
        won't raise an error if the folder is already there (idempotent --
        safe to call every time you run this script).
      - Use `json.dump(summary, f, indent=2)` to write it.

    Hints:
      - Open the file for writing with `open(out_path, "w")`.
    """
    raise NotImplementedError("TODO 3: implement write_summary_json")


if __name__ == "__main__":
    print("=== CSV -> JSON self-check ===\n")

    rows = read_sales_rows(DATA_PATH)
    assert len(rows) == 30, f"Expected 30 rows in sales.csv, got {len(rows)}"
    print(f"OK read {len(rows)} rows from {DATA_PATH.name}")

    totals = revenue_by_region(rows)
    print(f"Revenue by region: {totals}")

    expected = {
        "North": 931.67,
        "South": 1114.03,
        "East": 1101.46,
        "West": 1231.47,
    }
    assert totals == expected, f"Expected {expected}, got {totals}"
    print("OK region totals match expected values")

    grand_total = round(sum(totals.values()), 2)
    assert grand_total == 4378.63, f"Expected grand total 4378.63, got {grand_total}"
    print(f"OK grand total revenue: {grand_total}")

    write_summary_json(totals, OUTPUT_PATH)
    assert OUTPUT_PATH.exists(), f"Expected {OUTPUT_PATH} to exist after writing"
    with open(OUTPUT_PATH) as f:
        reloaded = json.load(f)
    assert reloaded == totals, "outputs/summary.json contents don't match the computed totals"
    print(f"OK wrote and verified {OUTPUT_PATH}")

    print("\nAll checks passed!")
