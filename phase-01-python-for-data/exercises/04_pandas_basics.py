"""
Exercise 4: pandas basics
===========================

What this teaches:
    The core pandas workflow: load a CSV into a DataFrame, add a computed
    column, filter rows, and group-and-aggregate -- the same sales.csv from
    Exercise 2, but now with pandas instead of stdlib csv. Think of a
    DataFrame as a SQL table (or an Excel sheet) living in memory: filtering
    is a `WHERE` clause, `groupby().agg()` is `GROUP BY` + aggregate
    functions.

How to run it:
    python phase-01-python-for-data/exercises/04_pandas_basics.py

What success looks like:
    Prints the loaded data's shape, the North-region filter, the
    per-product summary, and the top product by revenue, then:
        All checks passed!

If this fails:
    - `NotImplementedError: TODO ...` -> implement the TODO functions below
      in order; each docstring has the exact rules and hints.
    - `ModuleNotFoundError: No module named 'pandas'` -> activate your
      venv and run `pip install -r requirements.txt` from
      `phase-01-python-for-data/` first.
    - `FileNotFoundError` for sales.csv -> this script locates
      `data/sales.csv` relative to this file via `Path(__file__).parent`,
      so it works no matter what directory you run it from.
    - AssertionError on the region-filter or product-summary checks ->
      two rows in sales.csv are deliberately messy (missing `units` or
      `unit_price`). pandas turns those missing cells into `NaN`
      automatically when it reads the CSV, and `.sum()` / `.mean()` skip
      `NaN` values by default -- you don't need to drop or fill them
      yourself for this exercise. If your numbers are off, check you
      multiplied `units * unit_price` (in that order doesn't matter, but
      both columns must be involved) rather than filtering the messy rows
      out yourself (that would double-count the "skip" behavior).
"""

from pathlib import Path

import pandas as pd

DATA_PATH = Path(__file__).parent / "data" / "sales.csv"


def load_sales_data(csv_path: Path) -> pd.DataFrame:
    """
    TODO 1: Load `csv_path` into a DataFrame with `pd.read_csv` and return
    it, unmodified.

    Hints:
      - `pd.read_csv(csv_path)` is the whole implementation. pandas infers
        column types automatically (you'll see `units` and `unit_price`
        come back as floats, not ints, because a missing cell forces the
        whole column to allow `NaN`, and `NaN` requires a float dtype).
    """
    raise NotImplementedError("TODO 1: implement load_sales_data using pd.read_csv")


def add_revenue_column(df: pd.DataFrame) -> pd.DataFrame:
    """
    TODO 2: Return a copy of `df` with a new "revenue" column equal to
    `units * unit_price` for every row.

    Rules:
      - `df["revenue"] = df["units"] * df["unit_price"]` works directly --
        pandas multiplies element-wise (like zipping two columns and
        multiplying each pair), and rows where either input is `NaN`
        automatically get `NaN` in the result. That's fine; leave those
        rows in the DataFrame as-is, don't drop them here.
      - Return the modified DataFrame.

    Hints:
      - Work on a copy (`df = df.copy()`) before adding the column, so
        this function doesn't surprise a caller by mutating the DataFrame
        they passed in.
    """
    raise NotImplementedError("TODO 2: implement add_revenue_column")


def filter_by_region(df: pd.DataFrame, region: str) -> pd.DataFrame:
    """
    TODO 3: Return only the rows of `df` where the "region" column equals
    `region` exactly (case-sensitive).

    Hints:
      - Boolean-mask filtering: `df[df["region"] == region]`. This is
        pandas' equivalent of a SQL `WHERE region = ?` clause.
    """
    raise NotImplementedError("TODO 3: implement filter_by_region")


def product_summary(df: pd.DataFrame) -> pd.DataFrame:
    """
    TODO 4: Group `df` by "product" and return a DataFrame with the sum
    and mean of "revenue" per product.

    Rules:
      - `df.groupby("product")["revenue"].agg(["sum", "mean"])` returns a
        DataFrame indexed by product name, with columns "sum" and "mean".
        Both aggregations skip `NaN` revenue rows by default -- exactly
        the behavior you want for the two messy rows in sales.csv.
      - Return that DataFrame as-is (don't round or reset the index).

    Hints:
      - This is the pandas equivalent of
        `SELECT product, SUM(revenue), AVG(revenue) FROM sales GROUP BY product`.
    """
    raise NotImplementedError("TODO 4: implement product_summary using groupby + agg")


def top_product(summary: pd.DataFrame) -> str:
    """
    TODO 5: Given the DataFrame returned by `product_summary`, return the
    product name (the index value) with the highest total ("sum") revenue.

    Hints:
      - `summary["sum"].idxmax()` returns the index label (product name)
        of the row with the maximum value in the "sum" column.
    """
    raise NotImplementedError("TODO 5: implement top_product using idxmax on the sum column")


if __name__ == "__main__":
    print("=== pandas basics self-check ===\n")

    df = load_sales_data(DATA_PATH)
    assert df.shape == (30, 5), f"Expected 30 rows x 5 columns, got {df.shape}"
    print(f"OK loaded {df.shape[0]} rows, {df.shape[1]} columns")

    df = add_revenue_column(df)
    assert "revenue" in df.columns, "Expected a 'revenue' column to exist"
    total_revenue = round(df["revenue"].sum(), 2)
    assert total_revenue == 4378.63, f"Expected total revenue 4378.63, got {total_revenue}"
    print(f"OK total revenue across all rows: {total_revenue}")

    north = filter_by_region(df, "North")
    assert len(north) == 8, f"Expected 8 North rows, got {len(north)}"
    north_revenue = round(north["revenue"].sum(), 2)
    assert north_revenue == 931.67, f"Expected North revenue 931.67, got {north_revenue}"
    print(f"OK North region: {len(north)} rows, revenue {north_revenue}")

    summary = product_summary(df)
    expected_sums = {"Widget": 1639.18, "Gadget": 1690.50, "Gizmo": 1048.95}
    expected_means = {"Widget": 163.92, "Gadget": 187.83, "Gizmo": 116.55}
    for product, expected_sum in expected_sums.items():
        actual_sum = round(summary.loc[product, "sum"], 2)
        assert actual_sum == expected_sum, (
            f"Expected {product} sum {expected_sum}, got {actual_sum}"
        )
        actual_mean = round(summary.loc[product, "mean"], 2)
        expected_mean = expected_means[product]
        assert actual_mean == expected_mean, (
            f"Expected {product} mean {expected_mean}, got {actual_mean}"
        )
    print(f"OK product summary matches expected sums and means:\n{summary.round(2)}")

    best = top_product(summary)
    assert best == "Gadget", f"Expected top product 'Gadget', got {best!r}"
    print(f"OK top product by total revenue: {best}")

    print("\nAll checks passed!")
