"""
Exercise 3: ETL (Extract, Transform, Load) pipeline
======================================================

What this teaches:
    The Extract-Transform-Load pattern that shows up in almost every data
    engineering pipeline, built here as a small, real, end-to-end example:

      - Extract: pull signup counts out of `data/customers_dirty.csv`
        (re-applying the dedupe + date-parsing lessons from Exercise 2,
        written independently in this file so it stands alone), AND
        separately fetch today's live weather for one city from the
        Open-Meteo API (Application Programming Interface) -- two
        completely different sources, which is normal: a real pipeline
        almost always combines data pulled from more than one place.
      - Transform: combine both extracted pieces into one "daily summary"
        DataFrame -- one row per signup date, with a signup count and
        today's temperature attached for context.
      - Load: write that DataFrame into a SQLite database file,
        `pipeline.sqlite`, using `if_exists="replace"` so the script is
        IDEMPOTENT -- safe to run again and again without the table
        growing or duplicating rows. (`if_exists="append"` is the other
        common option; see the note in `load_daily_summary`'s docstring
        for when you'd reach for that instead.)

    This file also builds a resilient extract step: if the live weather
    call fails (no internet, API down), it falls back to a hardcoded
    value instead of crashing -- a real pipeline that runs unattended on a
    schedule (LESSON.md section 5) can't afford to go down just because
    one external API had a bad moment.

How to run it:
    python phase-02-data-engineering/exercises/03_etl_pipeline.py

    Safe to run multiple times in a row -- `pipeline.sqlite` (created next
    to this file, and already excluded from git via the repo's root
    .gitignore, which ignores *.sqlite) gets fully rewritten each time via
    `if_exists="replace"`, so re-running never doubles the row count.

What success looks like:
    Prints the extracted signup counts, the fetched (or fallback)
    temperature, and confirms the row count in `pipeline.sqlite` is
    correct and stays correct after a second load, then:
        All checks passed!

If this fails:
    - `NotImplementedError: TODO ...` -> implement the TODO functions
      below in order; each docstring has the exact rules and hints.
    - `ModuleNotFoundError: No module named 'pandas'` (or 'requests') ->
      activate your venv and run `pip install -r requirements.txt` from
      `phase-02-data-engineering/` first.
    - No internet connection / the live weather call fails -> this is
      EXPECTED to still work: `extract_current_weather` should catch the
      connection failure and return `FALLBACK_TEMP_C` instead of raising.
      You'll see "Live weather call failed, using fallback temperature"
      printed instead of a real reading, and the script still reaches
      "All checks passed!" -- the offline fallback path IS the thing being
      tested here, not an excuse to skip the check.
    - `AssertionError` on the signup-count check -> `customers_dirty.csv`
      has an exact, known distribution of valid signup dates across 8
      distinct days (after deduplication and dropping unparseable dates)
      -- re-read TODO 1's rules on dedup-before-grouping order.
"""

import sqlite3
from pathlib import Path

import pandas as pd
import requests

DATA_PATH = Path(__file__).parent / "data" / "customers_dirty.csv"
DB_PATH = Path(__file__).parent / "pipeline.sqlite"

# Mumbai, India -- same coordinates and endpoint as Phase 1's API client
# exercise. No API key needed.
LATITUDE = 19.07
LONGITUDE = 72.87
WEATHER_URL = "https://api.open-meteo.com/v1/forecast"

# Used when the live API call fails -- a plausible Mumbai temperature, so
# the rest of the pipeline (and its asserts) behaves identically whether
# the value came from a live call or this fallback.
FALLBACK_TEMP_C = 27.0


def extract_signup_counts(csv_path: Path) -> pd.DataFrame:
    """
    TODO 1: Extract step (part 1). Read `csv_path`, and return a DataFrame
    of signup counts per calendar date, with columns
    ["signup_date", "signup_count"], sorted by "signup_date" ascending.
    "signup_date" values must be strings in "YYYY-MM-DD" format.

    Rules:
      - Load with `pd.read_csv(csv_path)`.
      - Drop exact duplicate rows FIRST, with `.drop_duplicates()` --
        otherwise a duplicated row would be counted twice in the signup
        totals below (this file has its own copy of that step; it does
        not import Exercise 2, by design -- each exercise file in this
        repo is self-contained).
      - Parse "signup_date" with `pd.to_datetime(df["signup_date"],
        errors="coerce")` (same reasoning as Exercise 2: bad strings like
        "not_a_date" become `NaT` -- Not a Time, pandas' missing-value
        marker for datetimes -- instead of crashing the load).
      - Keep only rows where the parsed date is not null
        (`df["signup_date"].notna()`) -- a row with no valid date can't be
        grouped by date.
      - Format the parsed dates back to "YYYY-MM-DD" strings with
        `.dt.strftime("%Y-%m-%d")` -- this keeps the value simple and
        portable once it lands in SQLite, which has no native date type.
      - Group by "signup_date" and count rows per group:
        `df.groupby("signup_date").size().reset_index(name="signup_count")`.
      - Sort by "signup_date" ascending and reset the index
        (`.sort_values("signup_date").reset_index(drop=True)`).

    Hints:
      - This is the same shape as Phase 1's `revenue_by_region`, just
        grouping by date instead of region, and counting rows instead of
        summing revenue.
    """
    raise NotImplementedError(
        "TODO 1: implement extract_signup_counts (dedupe, parse dates, drop NaT, group + count)"
    )


def extract_current_weather(latitude: float, longitude: float, timeout: float = 10) -> float:
    """
    TODO 2: Extract step (part 2). Call the Open-Meteo forecast endpoint
    for the given coordinates and return the current temperature in
    Celsius as a float. If the call fails for ANY connection-related
    reason, log a message and return `FALLBACK_TEMP_C` instead of raising
    -- this is what makes the pipeline safe to run offline.

    Rules:
      - GET `WEATHER_URL` with query params
        `{"latitude": latitude, "longitude": longitude, "current_weather": True}`
        and `timeout=timeout`, exactly like Phase 1 Exercise 3.
      - Wrap the request in
        `try: ... except requests.exceptions.RequestException as exc: ...`
        -- `RequestException` is the base class for every error `requests`
        can raise (timeout, connection refused, a DNS (Domain Name System)
        lookup failure, bad status after `raise_for_status()`), so this
        one `except` catches all of them without swallowing unrelated
        bugs.
      - On success: `response.raise_for_status()`, then return
        `response.json()["current_weather"]["temperature"]` as a float.
      - On failure: print a short message (e.g. "Live weather call
        failed, using fallback temperature") and `return FALLBACK_TEMP_C`.
        Don't re-raise -- the whole point is the pipeline keeps going.

    Hints:
      - Structure:
            try:
                response = requests.get(WEATHER_URL, params={...}, timeout=timeout)
                response.raise_for_status()
                return float(response.json()["current_weather"]["temperature"])
            except requests.exceptions.RequestException as exc:
                print(f"Live weather call failed ({exc}), using fallback temperature")
                return FALLBACK_TEMP_C
    """
    raise NotImplementedError(
        "TODO 2: implement extract_current_weather with a try/except RequestException fallback"
    )


def build_daily_summary(signup_counts: pd.DataFrame, current_temp_c: float) -> pd.DataFrame:
    """
    TODO 3: Transform step. Return a copy of `signup_counts` with a new
    column "current_temp_c" set to `current_temp_c` for every row --
    attaching the single weather reading as context to every row of the
    daily summary.

    Rules:
      - Work on a copy (`df = signup_counts.copy()`).
      - `df["current_temp_c"] = current_temp_c` -- assigning a single
        scalar to a new column broadcasts it to every row automatically
        (pandas fills the whole column with that one value; you don't
        need a loop or `.apply()`).
      - Return the modified copy, with columns
        ["signup_date", "signup_count", "current_temp_c"].

    Hints:
      - Two lines: copy, then assign the new column.
    """
    raise NotImplementedError("TODO 3: implement build_daily_summary by broadcasting a scalar column")


def load_daily_summary(df: pd.DataFrame, db_path: Path) -> None:
    """
    TODO 4: Load step. Write `df` to a table named "daily_summary" in the
    SQLite database at `db_path`, replacing whatever was there before.

    Rules:
      - Open a connection: `conn = sqlite3.connect(db_path)`.
      - `df.to_sql("daily_summary", conn, if_exists="replace", index=False)`
        -- `if_exists="replace"` drops and recreates the table every call,
        which is what makes re-running this whole script idempotent (the
        table never accumulates duplicate rows across runs).
      - Close the connection when done: `conn.close()`.

      Why not `if_exists="append"`? Append is the right choice for a
      pipeline that adds NEW rows each run without touching old ones --
      e.g. yesterday's log lines, or a new day's rows added to a growing
      history table. It's the WRONG choice here because this script
      recomputes the ENTIRE signup-counts summary from the same source
      CSV (Comma-Separated Values) file every time; appending would
      duplicate every row on the second run. `PROJECT.md`'s Weather Warehouse project uses a third pattern
      -- an "upsert" (update-or-insert) keyed by city + date -- for a
      pipeline that runs daily against genuinely new data, where you want
      to add today's row without disturbing yesterday's.

    Hints:
      - Three lines: connect, `to_sql(...)`, close.
    """
    raise NotImplementedError(
        "TODO 4: implement load_daily_summary using df.to_sql(..., if_exists=\"replace\")"
    )


if __name__ == "__main__":
    print("=== ETL pipeline self-check ===\n")

    # --- Extract ---
    signup_counts = extract_signup_counts(DATA_PATH)
    assert signup_counts.shape == (8, 2), f"Expected 8 distinct signup dates, got shape {signup_counts.shape}"
    assert signup_counts["signup_count"].sum() == 29, (
        f"Expected 29 total valid signups, got {signup_counts['signup_count'].sum()}"
    )
    expected_counts = {
        "2024-01-05": 4, "2024-01-10": 4, "2024-01-15": 4, "2024-01-20": 4,
        "2024-01-25": 4, "2024-01-30": 4, "2024-02-02": 3, "2024-02-05": 2,
    }
    actual_counts = dict(zip(signup_counts["signup_date"], signup_counts["signup_count"]))
    assert actual_counts == expected_counts, f"Expected {expected_counts}, got {actual_counts}"
    print(f"OK extracted signup counts for {signup_counts.shape[0]} distinct dates:\n{signup_counts}")

    current_temp = extract_current_weather(LATITUDE, LONGITUDE)
    assert isinstance(current_temp, float), f"Expected a float, got {type(current_temp).__name__}"
    assert -10.0 < current_temp < 55.0, f"Temperature {current_temp} is outside a plausible range"
    print(f"OK current temperature (Mumbai): {current_temp}°C")

    # --- Transform ---
    summary = build_daily_summary(signup_counts, current_temp)
    assert summary.shape == (8, 3), f"Expected 8 rows x 3 columns, got {summary.shape}"
    assert list(summary.columns) == ["signup_date", "signup_count", "current_temp_c"], (
        f"Expected columns [signup_date, signup_count, current_temp_c], got {list(summary.columns)}"
    )
    assert (summary["current_temp_c"] == current_temp).all(), "Expected current_temp_c broadcast to every row"
    print(f"OK built daily summary: {summary.shape[0]} rows, {summary.shape[1]} columns")

    # --- Load (run twice to prove it's safe to re-run / idempotent) ---
    load_daily_summary(summary, DB_PATH)
    load_daily_summary(summary, DB_PATH)
    assert DB_PATH.exists(), f"Expected {DB_PATH} to exist after loading"

    conn = sqlite3.connect(DB_PATH)
    row_count = conn.execute("SELECT COUNT(*) FROM daily_summary").fetchone()[0]
    conn.close()
    assert row_count == 8, f"Expected 8 rows in pipeline.sqlite after loading twice, got {row_count}"
    print(f"OK pipeline.sqlite has {row_count} rows after loading twice -- re-running doesn't duplicate data")

    print("\nAll checks passed!")
