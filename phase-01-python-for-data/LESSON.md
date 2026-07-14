# Phase 01 — Python for Data

**Prerequisites:** Phase 00 (Setup) · **Est. effort:** 2-3 sessions (~2-3 hours each)

## What you'll learn

- How to work with files and folders using `pathlib.Path` instead of raw strings.
- How to read and write CSV (Comma-Separated Values) and JSON (JavaScript Object
  Notation) with nothing but the Python standard library.
- How to call a web API (Application Programming Interface) with the `requests`
  library: GET requests, query params, status codes, and timeouts.
- The core pandas workflow: loading a CSV into a DataFrame, adding columns, filtering
  rows, and grouping-and-aggregating.
- How to handle messy, real-world data defensively with `try`/`except` and basic
  logging, instead of letting one bad row crash your whole script.

This phase is the foundation every later phase leans on: Phase 2 (Data Engineering)
builds a scheduled pipeline out of the same pandas + `requests` skills you practice
here, and every phase after that assumes you can load, filter, and reshape data
without thinking hard about it.

## 1. Pathlib & files

Python has two ways to work with file paths: string concatenation (`folder + "/" +
filename`) and `pathlib.Path` objects. Always use `Path` — it's the modern,
recommended way, for reasons that matter in practice, not just style:

```python
from pathlib import Path

folder = Path("phase-01-python-for-data") / "exercises" / "data"
csv_file = folder / "sales.csv"

print(csv_file)                # phase-01-python-for-data\exercises\data\sales.csv
print(csv_file.exists())       # True/False — no need to open() and catch an error
print(csv_file.name)           # "sales.csv"
print(csv_file.suffix)         # ".csv"
print(csv_file.parent)         # the folder containing it
```

(That printed output is what you'll see on Windows — printing a `Path` always uses
the OS-native separator, so the same code prints forward slashes on Linux/Mac.)

Why not string paths:

- **Cross-platform separators.** Windows uses `\`, Linux/Mac use `/`. `Path` handles
  this for you — the `/` operator above builds a correct path on whatever OS
  (Operating System) you're on, so code you write on Windows still works if you
  ever run it elsewhere.
- **Built-in checks and operations.** `.exists()`, `.is_file()`, `.is_dir()`,
  `.mkdir()`, `.glob()` — these all read better and fail more predictably than
  wrapping `os.path` string functions.
- **Reading/writing text without manual `open()`/`close()` bookkeeping:**
  `path.read_text()` and `path.write_text("...")` do the whole open-read-close (or
  open-write-close) dance in one call.

`glob` finds files matching a pattern — the same idea as a shell wildcard:

```python
for py_file in Path(".").glob("*.py"):        # files directly in this folder
    print(py_file)

for py_file in Path(".").glob("**/*.py"):      # recursive — all subfolders too
    print(py_file)
```

One more habit worth building now: **always build paths relative to the script's own
location**, not relative to "wherever the terminal happens to be" (the current working
directory). `Path(__file__).parent` gives you the folder the currently-running
script lives in, so `python your_script.py` works the same whether you run it from
the repo root, from inside the phase folder, or from anywhere else. Every exercise
starter file in this repo does this — look for `DATA_PATH = Path(__file__).parent / ...`
near the top.

## 2. CSV & JSON in the standard library

**CSV (Comma-Separated Values)** is a plain-text table format — one line per row,
values separated by commas, a header row naming the columns. It's the closest thing
data work has to a universal file format, and Python's `csv` module reads it without
any third-party package:

```python
import csv

with open("sales.csv", newline="") as f:
    reader = csv.DictReader(f)      # first row becomes the dict keys
    for row in reader:
        print(row["region"], row["units"])   # every value is a string, always
```

`newline=""` in that `open()` call is required by the `csv` module on every platform
(including Windows) so it can handle line endings inside quoted fields correctly —
just always include it when opening a file for `csv.reader`/`csv.DictReader`.

Notice every value comes back as a **string** — `csv.DictReader` doesn't know
`"10"` should be an integer. You convert it yourself with `int(...)` or `float(...)`,
and — because real data is messy — you should expect that conversion to fail
sometimes (an empty cell, a stray "N/A") and handle it, which is exactly what section
5 below covers.

**JSON** is where this phase should feel like home turf: it's the same
`{"key": "value"}` format you already parse constantly in a MERN stack, just on the
Python side now. `json.load` / `json.dump` are the read/write pair, mirroring
`JSON.parse` / `JSON.stringify`:

```python
import json

data = {"North": 931.67, "South": 1114.03}

with open("summary.json", "w") as f:
    json.dump(data, f, indent=2)     # write it (indent=2 for readability)

with open("summary.json") as f:
    reloaded = json.load(f)          # read it back into a dict
```

A Python `dict` and a JSON object are structurally the same thing — `json.dump` just
serializes a dict (or list) to text, and `json.load` parses text back into a dict (or
list). No schema, no class definitions required for the basics.

## 3. Calling APIs with `requests`

Python's standard library *can* make HTTP (HyperText Transfer Protocol) requests
(`urllib`), but almost nobody
does that by hand — the third-party `requests` package is the de facto standard, the
same way `axios` (or `fetch`) is the standard way to call APIs from JavaScript.

```python
import requests

response = requests.get(
    "https://api.open-meteo.com/v1/forecast",
    params={"latitude": 19.07, "longitude": 72.87, "current_weather": True},
    timeout=10,
)
response.raise_for_status()     # raises an exception for 4xx/5xx status codes
data = response.json()          # parses the JSON body into a dict
print(data["current_weather"]["temperature"])
```

Mapping this onto what you already know from the frontend:

| requests (Python, sync) | fetch/axios (JS, async) |
|---|---|
| `requests.get(url, params=...)` | `fetch(url + "?" + queryString)` / `axios.get(url, { params })` |
| `response.status_code` | `response.status` |
| `response.raise_for_status()` | manually checking `response.ok` and throwing |
| `response.json()` | `await response.json()` (or automatic in axios) |
| `timeout=10` (seconds) | `AbortController` + `setTimeout`, or axios's `timeout` option |

The big difference: `requests.get(...)` **blocks** — it returns only once the
response has fully arrived, no `await`, no event loop, no Promise. That's fine for
scripts like the ones in this phase; Phase 9 (Agents & Production) is where async
HTTP starts to matter for concurrency.

**Status codes** work exactly like they do in the browser: 2xx means success, 4xx
means your request was wrong (404 not found, 401 unauthorized), 5xx means the
server broke. `raise_for_status()` turns a bad status directly into a Python
exception — never trust a response body without checking status first, the same
way you'd never trust a fetch response body without checking `response.ok`.

**Timeouts matter.** Without `timeout=...`, a `requests.get()` call can hang
forever if the server never responds. Always pass one — 10 seconds is a reasonable
default for a simple JSON API.

## 4. pandas core

pandas is a data-analysis library built around the **DataFrame** — think of it as a
SQL (Structured Query Language) table or an Excel sheet living in memory: rows,
named columns, and a rich set of operations for filtering, grouping, and
aggregating without writing a single loop.

```python
import pandas as pd

df = pd.read_csv("sales.csv")            # load a CSV straight into a DataFrame
print(df.shape)                          # (30, 5) -- 30 rows, 5 columns
print(df.head())                         # first 5 rows, for a quick look

df["revenue"] = df["units"] * df["unit_price"]   # new column, computed per row

north = df[df["region"] == "North"]              # filter -- like SQL's WHERE

by_product = (
    df.groupby("product")["revenue"]
    .agg(["sum", "mean"])                          # like SQL's GROUP BY + SUM/AVG
)

df.to_csv("output.csv", index=False)             # write a DataFrame back to CSV
```

A few things that trip up people coming from spreadsheets or SQL:

- **Column access is `df["column_name"]`**, not `df.column_name` (the dot form
  works too, but breaks if the column name has a space or matches a DataFrame
  method name — stick to bracket access).
- **Filtering is boolean masking.** `df["region"] == "North"` produces a column of
  `True`/`False`, and `df[that_column]` keeps only the `True` rows. You can combine
  conditions with `&` (and) / `|` (or) — but each condition needs its own
  parentheses, e.g. `df[(df["region"] == "North") & (df["units"] > 5)]`.
- **Missing values become `NaN`** (Not a Number), pandas' placeholder for "no data
  here." Critically, `.sum()` and `.mean()` **skip `NaN` by default** — a missing
  price in one row doesn't crash your aggregate or silently zero it out, it's just
  excluded from that row's contribution. This matters a lot once your CSV has messy
  rows, which sales.csv (used in Exercises 2 and 4) deliberately does.
- **`groupby(...).agg([...])`** is the single most useful pandas pattern for this
  kind of work: "for each distinct value in this column, compute these summary
  statistics over that group." It replaces what would otherwise be a manual loop
  with a dict accumulator (which is exactly what Exercise 2 has you build by hand
  with stdlib `csv`, before Exercise 4 shows you the pandas shortcut).

## 5. Errors & logging

Real data is messy: empty cells, malformed dates, unreachable APIs. The pattern for
handling this is always the same shape:

```python
try:
    units = int(row["units"])
    price = float(row["unit_price"])
except ValueError:
    continue   # skip this row -- don't let one bad row crash the whole run
```

Catch the **specific** exception you expect (`ValueError` for a bad number
conversion, `requests.exceptions.Timeout` / `requests.exceptions.HTTPError` for a
flaky API), not a bare `except:` — a bare `except` also swallows real bugs (typos,
logic errors) and makes them silently disappear, which is far worse than a crash.

For anything beyond a quick script, prefer the standard library's `logging` module
over scattering `print()` calls everywhere:

```python
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

logger.info("Loaded %d rows", len(rows))
logger.warning("Skipping row with missing unit_price: %r", row)
logger.error("Failed to reach API: %s", exc)
```

Why bother, when `print()` "works": `logging` gives you severity levels (DEBUG,
INFO, WARNING, ERROR) you can filter by, automatic timestamps, and an easy on/off
switch for verbosity — all things you'll want the moment a script runs unattended
(exactly what Phase 2's scheduled pipeline needs). This phase's exercises use plain
`print()` for simplicity, since they're short and interactive — but reach for
`logging` in the mini-project and beyond, where a script runs without you watching.

## Exercises

Work through `exercises/` in order. Each file tells you what to do at the top.

- `01_file_wrangler.py` — group files in a folder by extension, using `pathlib`.
- `02_csv_json.py` — read `sales.csv` with `csv.DictReader`, aggregate revenue per
  region, write the result as JSON.
- `03_api_client.py` — call a real weather API with `requests`, handling timeouts
  and HTTP errors.
- `04_pandas_basics.py` — the same `sales.csv`, redone with pandas: load, filter,
  group, aggregate.

## Mini-project

See `PROJECT.md`. Do it only after all exercises pass.

## Resources

### Must (do these)
- [10 minutes to pandas](https://pandas.pydata.org/docs/user_guide/10min.html) —
  the official quick tour; covers everything Section 4 above uses, and more.
- [Corey Schafer — pandas playlist](https://www.youtube.com/playlist?list=PL-osiE80TeTsWmV9i9c58mdDCSskIFdDS) —
  the best free video series on pandas; watch the first few videos if reading docs
  isn't clicking.
- [Real Python — "Python's pathlib"](https://realpython.com/python-pathlib/) —
  modern file handling in depth, beyond what Section 1 above covers.

### Optional (go deeper)
- [Kaggle Learn — Pandas](https://www.kaggle.com/learn/pandas) — free, hands-on
  drills you run directly in the browser, no local setup needed.

## Done when…

- [ ] `python -m py_compile` succeeds on all four files in `exercises/`.
- [ ] `01_file_wrangler.py`, `02_csv_json.py`, and `04_pandas_basics.py` each print
      `All checks passed!` when you run them.
- [ ] `03_api_client.py` prints `All checks passed!` with internet access (or with
      `SKIP_NETWORK_TESTS=1` set, if you're offline).
- [ ] `exercises/outputs/summary.json` exists and contains the per-region revenue
      totals after running `02_csv_json.py`.
- [ ] You can explain, in your own words, why `.sum()`/`.mean()` skipping `NaN` by
      default matters for messy real-world data.
- [ ] `PROJECT.md`'s Log Analyzer CLI is done and meets its acceptance criteria.
