"""
Exercise 2: Data cleaning playbook (pandas)
==============================================

What this teaches:
    The five-step cleaning playbook from LESSON.md section 3, applied to a
    real messy CSV (Comma-Separated Values) file, `data/customers_dirty.csv`:
    dropping exact duplicate rows, normalizing inconsistent text casing,
    flagging + filling missing values, parsing dates defensively with
    `pd.to_datetime(errors="coerce")`, and validating the result by
    dropping rows that still failed to parse. This is "garbage in, garbage
    out" made concrete -- every later phase (starting with Phase 3's ML
    (Machine Learning) models) assumes the data reaching it looks like the
    OUTPUT of this pipeline, not the raw CSV.

How to run it:
    python phase-02-data-engineering/exercises/02_data_cleaning.py

What success looks like:
    Prints the shape of the data after each cleaning step, then:
        All checks passed!

If this fails:
    - `NotImplementedError: TODO ...` -> implement the TODO functions below
      in order; each docstring has the exact rules and hints.
    - `FileNotFoundError` for customers_dirty.csv -> this script locates
      `data/customers_dirty.csv` relative to this file via
      `Path(__file__).parent`, so it works no matter what directory you
      run it from.
    - `AssertionError` on a shape/count check -> re-read the relevant
      TODO's rules closely; `customers_dirty.csv` has an exact, known
      number of duplicate rows (6), missing emails (5), and unparseable
      dates (5) baked in on purpose, and the asserts below check those
      exact numbers survive each step correctly.
"""

from pathlib import Path

import pandas as pd

DATA_PATH = Path(__file__).parent / "data" / "customers_dirty.csv"


def load_dirty_customers(csv_path: Path) -> pd.DataFrame:
    """
    TODO 1: Load `csv_path` into a DataFrame with `pd.read_csv` and return
    it, unmodified.

    Hints:
      - `pd.read_csv(csv_path)` is the whole implementation. An empty
        `email` cell in the CSV becomes `NaN` ("Not a Number", pandas'
        marker for a missing value) automatically -- pandas' default
        missing-value handling, no extra arguments needed.
    """
    raise NotImplementedError("TODO 1: implement load_dirty_customers using pd.read_csv")


def drop_exact_duplicates(df: pd.DataFrame) -> pd.DataFrame:
    """
    TODO 2: Return a copy of `df` with fully-identical duplicate rows
    removed (keeping the first occurrence of each), with a fresh
    0..N-1 index.

    Rules:
      - "Exact duplicate" means every column matches another row exactly
        -- this is the simplest, safest form of deduplication (compare to
        "fuzzy" dedup, e.g. treating "Bob Johnson" and "bob johnson" as
        the same person, which needs a judgment call this function does
        NOT make).
      - `df.drop_duplicates()` does this in one call, keeping the first
        occurrence by default.
      - Chain `.reset_index(drop=True)` so the returned DataFrame has a
        clean sequential index (dropping rows leaves gaps otherwise).

    Hints:
      - `return df.drop_duplicates().reset_index(drop=True)`
    """
    raise NotImplementedError("TODO 2: implement drop_exact_duplicates using drop_duplicates")


def normalize_names(df: pd.DataFrame) -> pd.DataFrame:
    """
    TODO 3: Return a copy of `df` with the "name" column normalized to
    title case (e.g. "JANE DOE" -> "Jane Doe", "bob johnson" ->
    "Bob Johnson"), with surrounding whitespace stripped first.

    Rules:
      - Work on a copy (`df = df.copy()`) so this function doesn't mutate
        the DataFrame the caller passed in.
      - `df["name"].str.strip().str.title()` -- `.str.strip()` removes
        leading/trailing whitespace, `.str.title()` capitalizes the first
        letter of each word and lowercases the rest. `.str` is pandas'
        "vectorized string method" accessor -- it applies the string
        method to every value in the column in one call, instead of a
        Python loop.

    Hints:
      - `df["name"] = df["name"].str.strip().str.title()`
      - Return the modified copy.
    """
    raise NotImplementedError("TODO 3: implement normalize_names using .str.strip().str.title()")


def flag_and_fill_missing_emails(df: pd.DataFrame) -> pd.DataFrame:
    """
    TODO 4: Return a copy of `df` with two changes: a new boolean column
    "email_missing" that is `True` wherever "email" was originally missing
    (and `False` otherwise), and the "email" column itself with any
    missing values filled in with the placeholder string
    "missing@example.com".

    Rules:
      - Work on a copy (`df = df.copy()`).
      - Compute the flag BEFORE filling -- `df["email_missing"] =
        df["email"].isna()` -- so it correctly records which rows were
        originally missing, not which rows are missing after you've
        already filled them (that would always be all-`False`).
      - Then fill: `df["email"] = df["email"].fillna("missing@example.com")`.
      - This "flag AND fill" pattern (rather than just fill, or just drop)
        is deliberate: dropping a row loses a real customer record, but
        silently filling with a placeholder without a flag would make
        "missing@example.com" look like real data downstream. Keeping both
        lets a later step decide what to do (e.g. exclude flagged rows
        from an email marketing campaign, but still keep them for revenue
        analysis).

    Hints:
      - Two lines: compute `email_missing` first, then reassign `email`
        with `.fillna(...)`.
    """
    raise NotImplementedError(
        "TODO 4: implement flag_and_fill_missing_emails using isna() then fillna()"
    )


def parse_signup_dates(df: pd.DataFrame) -> pd.DataFrame:
    """
    TODO 5: Return a copy of `df` with the "signup_date" column converted
    from text to an actual datetime dtype, using `pd.to_datetime(...,
    errors="coerce")` so unparseable values become `NaT` (Not a Time --
    pandas' missing-value marker for datetimes, the datetime equivalent of
    `NaN`) instead of raising an exception and crashing the whole script.

    Rules:
      - Work on a copy (`df = df.copy()`).
      - `df["signup_date"] = pd.to_datetime(df["signup_date"],
        errors="coerce")`.
      - `errors="coerce"` is the key argument: the default,
        `errors="raise"`, would crash the entire pipeline the moment it
        hit ONE bad date string (like "not_a_date" or "N/A") -- exactly
        the "garbage in, garbage out" failure mode this whole exercise is
        about avoiding. `errors="coerce"` instead turns each unparseable
        value into `NaT`, so the good rows still parse correctly and the
        bad ones are clearly marked for the next step to handle.

    Hints:
      - One line: `df["signup_date"] = pd.to_datetime(df["signup_date"],
        errors="coerce")`.
    """
    raise NotImplementedError(
        "TODO 5: implement parse_signup_dates using pd.to_datetime(..., errors=\"coerce\")"
    )


def drop_invalid_dates(df: pd.DataFrame) -> pd.DataFrame:
    """
    TODO 6: Return a copy of `df` with every row where "signup_date" is
    `NaT` removed, with a fresh 0..N-1 index. This is the "validation"
    step of the cleaning playbook: a customer record with no usable
    signup date isn't safe to feed into anything date-based downstream
    (e.g. a "signups per day" report), so it gets dropped here rather than
    silently carrying a `NaT` forward.

    Rules:
      - `df["signup_date"].notna()` is a boolean mask (`True` for rows
        with a real, parsed date) -- use it to filter, the same
        boolean-masking pattern from Phase 1's `filter_by_region`.
      - Chain `.reset_index(drop=True)` on the result.

    Hints:
      - `return df[df["signup_date"].notna()].reset_index(drop=True)`
    """
    raise NotImplementedError("TODO 6: implement drop_invalid_dates using a notna() boolean mask")


if __name__ == "__main__":
    print("=== Data cleaning self-check ===\n")

    df = load_dirty_customers(DATA_PATH)
    assert df.shape == (40, 4), f"Expected 40 rows x 4 columns, got {df.shape}"
    raw_missing_emails = df["email"].isna().sum()
    assert raw_missing_emails == 6, f"Expected 6 raw missing emails (incl. a duplicated one), got {raw_missing_emails}"
    print(f"OK loaded {df.shape[0]} raw rows, {raw_missing_emails} with a missing email")

    df = drop_exact_duplicates(df)
    assert df.shape == (34, 4), f"Expected 34 rows after dedup, got {df.shape}"
    missing_emails = df["email"].isna().sum()
    assert missing_emails == 5, f"Expected 5 missing emails after dedup, got {missing_emails}"
    print(f"OK dropped exact duplicates -> {df.shape[0]} unique rows, {missing_emails} missing emails")

    df = normalize_names(df)
    jane = df.loc[df["customer_id"] == "C002", "name"].iloc[0]
    assert jane == "Jane Doe", f"Expected 'JANE DOE' normalized to 'Jane Doe', got {jane!r}"
    bob = df.loc[df["customer_id"] == "C003", "name"].iloc[0]
    assert bob == "Bob Johnson", f"Expected 'bob johnson' normalized to 'Bob Johnson', got {bob!r}"
    print("OK names normalized to title case (spot-checked C002, C003)")

    df = flag_and_fill_missing_emails(df)
    assert df["email_missing"].sum() == 5, f"Expected 5 flagged rows, got {df['email_missing'].sum()}"
    assert df["email"].isna().sum() == 0, "Expected no NaN emails remaining after fill"
    c004_email = df.loc[df["customer_id"] == "C004", "email"].iloc[0]
    assert c004_email == "missing@example.com", f"Expected placeholder email, got {c004_email!r}"
    c004_flag = bool(df.loc[df["customer_id"] == "C004", "email_missing"].iloc[0])
    assert c004_flag is True, "Expected C004's email_missing flag to be True"
    print("OK missing emails flagged (5) and filled with a placeholder")

    df = parse_signup_dates(df)
    nat_count = df["signup_date"].isna().sum()
    assert nat_count == 5, f"Expected 5 unparseable dates (NaT), got {nat_count}"
    print(f"OK parsed signup_date -> {nat_count} rows coerced to NaT (bad dates like 'not_a_date', 'N/A')")

    df = drop_invalid_dates(df)
    assert df.shape == (29, 5), f"Expected 29 rows x 5 columns after dropping invalid dates, got {df.shape}"
    assert df["signup_date"].isna().sum() == 0, "Expected zero NaT remaining in the final DataFrame"
    print(f"OK dropped rows with invalid dates -> final shape {df.shape}, no NaT remaining")

    print("\nAll checks passed!")
