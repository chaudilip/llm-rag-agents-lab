# Phase 02 — Data Engineering basics

**Prerequisites:** Phase 01 (Python for Data) · **Est. effort:** 2-3 sessions (~2-3 hours each)

## What you'll learn

- What data engineering is, and why every AI (Artificial Intelligence) system you'll
  build in later phases depends on it working well first.
- SQL (Structured Query Language) fundamentals via Python's built-in `sqlite3` module:
  creating tables, inserting rows, and querying with `JOIN` and `GROUP BY`.
- Why parameterized queries matter — the same "never trust raw user input in a query
  string" lesson you already know from backend web development, now applied to SQL.
- A repeatable playbook for cleaning messy real-world data: missing values,
  duplicates, wrong data types, bad dates, and validation.
- The ETL (Extract, Transform, Load) pattern, and what it means for a pipeline to be
  idempotent — safe to run again without corrupting or duplicating data.
- How scheduled jobs work conceptually (Windows Task Scheduler, cron), and where
  heavier tools like Airflow or Prefect fit in once a pipeline outgrows a single
  script.

## 1. What data engineering is

Data engineering is the plumbing that gets data from wherever it's produced (an API
(Application Programming Interface), a database, a spreadsheet someone emailed you)
into a shape and a place where it can actually be used — for a report, a dashboard,
or, starting in Phase 3, a machine learning model.

The phrase you'll hear constantly in this field is **"garbage in, garbage out"**: no
model, however clever, produces good predictions from bad data. A model trained on a
CSV (Comma-Separated Values) full of duplicate customers, missing values silently
treated as zero, and dates in three different formats will confidently learn the
wrong thing. Phase 1 already gave you the raw tools (`pathlib`, `csv`/`json`,
`requests`, pandas); this phase is about using them **systematically** — as a
pipeline with defined stages, not a one-off script — so that "garbage in" becomes
the exception you catch, not the normal case.

Concretely, this phase covers two skills that combine into that pipeline:

- **SQL** (section 2) — for when your data lives in, or needs to end up in, a table
  with relationships between other tables (customers who place orders, products that
  belong to categories).
- **Cleaning + ETL** (sections 3-4) — for turning messy source data into that
  well-structured table in the first place, on a repeatable schedule (section 5).

## 2. SQL with sqlite3

**SQL** is the standard language for talking to relational (table-based) databases —
if you've used MongoDB from a MERN (MongoDB, Express, React, Node.js) stack, think
of SQL as the equivalent for tables
instead of documents: `SELECT` is your query, `WHERE` is your filter, and a `JOIN` is
how you combine two collections/tables by a shared key (the same idea as a Mongoose
`.populate()`, made explicit).

Python's standard library ships `sqlite3` — a full SQL engine that reads and writes a
single file (or lives entirely in memory), no server or install required. It's the
same reason `:memory:` databases are perfect for exercises and tests: no setup, no
cleanup, gone the moment the process ends.

```python
import sqlite3

conn = sqlite3.connect(":memory:")   # or a filename, e.g. "shop.sqlite"

conn.execute("""
    CREATE TABLE products (
        product_id INTEGER PRIMARY KEY,
        name TEXT NOT NULL,
        price REAL NOT NULL
    )
""")

conn.execute(
    "INSERT INTO products (product_id, name, price) VALUES (?, ?, ?)",
    (1, "Widget", 9.99),
)
conn.commit()

rows = conn.execute("SELECT name, price FROM products").fetchall()
print(rows)   # [("Widget", 9.99)]
```

**Parameterized queries — the `?` placeholders above — are not optional style.** The
alternative, building a query string yourself:

```python
# NEVER do this:
name = "Widget'; DROP TABLE products; --"
conn.execute(f"SELECT * FROM products WHERE name = '{name}'")
```

lets anything in `name` become part of the SQL itself. This is a **SQL injection**
attack, and it's the exact same vulnerability class as building a MongoDB query from
unsanitized `req.body` in an Express (backend web development) route — you already
know not to do that; the fix here is identical: pass values as parameters
(`conn.execute("... WHERE name = ?", (name,))`) so the database engine always treats
them as data, never as code, no matter what they contain.

`JOIN` combines rows from two tables that share a key:

```python
conn.execute("""
    SELECT p.name, SUM(o.quantity * p.price) AS revenue
    FROM orders o
    JOIN products p ON o.product_id = p.product_id
    GROUP BY p.name
    ORDER BY revenue DESC
""")
```

Read that as: "for every order, look up its product's price (`JOIN`), multiply by
quantity, then total that up per product name (`GROUP BY`), highest revenue first
(`ORDER BY ... DESC`)." This is precisely what Exercise 1 asks you to build.

## 3. Data cleaning playbook

Real data is never clean. The playbook below is the same five moves, roughly in this
order, every time:

1. **Missing values.** Decide, per column, whether to drop the row, fill with a
   placeholder/default, or flag it (add a boolean column recording that it was
   missing) so a later step can decide. Silently treating "missing" as zero or an
   empty string is the single most common source of wrong aggregates.
2. **Duplicates.** Exact duplicate rows (`DataFrame.drop_duplicates()`) are the safe,
   easy case — remove them without a second thought. "Fuzzy" duplicates (the same
   person entered twice with slightly different spelling) need a judgment call this
   phase doesn't cover; know the difference so you don't conflate them.
3. **Dtype (Data Type) fixes.** A column that should be numeric but got loaded as
   text (because one row had a stray non-numeric value) silently breaks every
   arithmetic operation on it. Force the type explicitly and handle the values that
   don't convert.
4. **Date parsing.** Real-world dates arrive in every format imaginable
   ("2024-01-05", "01/05/2024", "not a date"). `pd.to_datetime(column,
   errors="coerce")` parses what it can and turns anything unparseable into `NaT`
   (Not a Time — the datetime equivalent of `NaN`, "Not a Number", pandas' marker for
   a missing value) instead of crashing your whole script the moment it hits one bad
   value.
5. **Validation.** After the above, check the result actually makes sense — no
   leftover `NaT`/`NaN` where you need a real value, row counts in a sane range,
   nothing you can't explain. This is the step people skip, and the step that
   catches everything the first four missed.

```python
import pandas as pd

df = pd.read_csv("customers_dirty.csv")

df = df.drop_duplicates()                                       # 2. duplicates
df["email_missing"] = df["email"].isna()                        # 1. flag missing
df["email"] = df["email"].fillna("missing@example.com")         #    fill missing
df["signup_date"] = pd.to_datetime(df["signup_date"],
                                    errors="coerce")             # 4. date parsing
df = df[df["signup_date"].notna()]                               # 5. validation
```

This is exactly the sequence Exercise 2 asks you to build, function by function,
against a CSV with duplicates, missing emails, mixed-case names, and bad dates baked
in on purpose.

## 4. ETL: Extract, Transform, Load

**ETL** names the three stages almost every data pipeline has, whether it's five
lines or five thousand:

- **Extract** — pull raw data from its source(s): a CSV file, a database, an API
  response. Nothing is cleaned or reshaped yet.
- **Transform** — clean it (section 3), reshape it, combine multiple sources into
  one structure.
- **Load** — write the result somewhere it can be used: a database table, a file, a
  dashboard's data source.

The property that separates a pipeline you can trust from one that quietly corrupts
data over time is **idempotency**: running the pipeline twice with the same input
produces the same result as running it once — no duplicated rows, no doubled totals.
pandas' `DataFrame.to_sql(..., if_exists="replace")` gets you idempotency the easy
way: every run wipes the table and rewrites it from scratch. That's the right choice
when you recompute the whole result from source data every time (what Exercise 3
does).

The other common pattern is an **incremental load**: instead of rewriting
everything, you add only the new rows since the last run
(`to_sql(..., if_exists="append")`), or you **upsert** (update-if-exists,
insert-if-not) rows keyed by something like city + date, so re-running with the same
day's data updates that day's row instead of creating a second one. Incremental loads
scale better (you're not rewriting years of history every night) but need more care
to stay idempotent — this is exactly what `PROJECT.md`'s Weather Warehouse asks you
to build: an upsert keyed by city and date.

## 5. Scheduling

A pipeline that only runs when you remember to run it isn't a pipeline — it's a
script. Turning `python etl.py` into something that runs automatically, every day,
without you, is what "scheduling" means here.

On Windows, the built-in tool is **Task Scheduler**: create a task, point it at
`python.exe` with your script's path as an argument, and set a trigger (daily at
7 AM, for example). On Linux/Mac, the equivalent is **cron**, configured with a
crontab entry like `0 7 * * * python /path/to/etl.py` (minute, hour, day-of-month,
month, day-of-week, then the command). Both do the same job: run a command on a
schedule, whether or not anyone's watching.

Once you have more than a handful of scheduled scripts — especially ones that depend
on each other ("run B only after A succeeds", "retry C three times before giving
up") — a plain scheduler stops being enough, and tools like **Apache Airflow** or
**Prefect** take over. These are workflow orchestrators: they let you define a
pipeline as a graph of steps with dependencies, retries, and a dashboard showing
what ran and what failed. You won't install either in this phase — just recognize
the names and know what problem they solve, so when a job posting or a teammate
mentions "we run this in Airflow," you know it means "a scheduled, dependency-aware
pipeline," not something exotic.

## Exercises

Work through `exercises/` in order. Each file tells you what to do at the top.

- `01_sqlite_basics.py` — create `products`/`orders` tables in an in-memory SQLite
  database, insert rows, and write a `JOIN` + `GROUP BY` query for revenue per
  product.
- `02_data_cleaning.py` — clean `data/customers_dirty.csv`: drop exact duplicates,
  normalize names, flag + fill missing emails, parse and validate dates.
- `03_etl_pipeline.py` — a full Extract-Transform-Load pipeline: read the same CSV
  plus a live weather API call, combine them, and load the result into
  `pipeline.sqlite`, safely re-runnable.

## Mini-project

See `PROJECT.md`. Do it only after all exercises pass.

## Resources

### Must (do these)
- [SQLBolt](https://sqlbolt.com/) — interactive SQL lessons you can finish in about
  an hour; the fastest way to get comfortable with `SELECT`/`JOIN`/`GROUP BY` before
  writing them in Python.
- [sqlite3 — Python docs tutorial](https://docs.python.org/3/library/sqlite3.html) —
  the standard library API this phase's exercises use directly; covers connections,
  cursors, and parameterized queries in depth.
- [pandas — Working with missing data](https://pandas.pydata.org/docs/user_guide/missing_data.html) —
  the definitive reference for `NaN`/`NaT` handling; the cleaning bible for section 3
  above.

### Optional (go deeper)
- [Kaggle Learn — Data Cleaning](https://www.kaggle.com/learn/data-cleaning) — free,
  hands-on drills covering missing values, scaling, and parsing dates, in the
  browser.
- ["The Rise of the Data Engineer"](https://maximebeauchemin.medium.com/the-rise-of-the-data-engineer-91be18f1e603) —
  by Maxime Beauchemin, creator of Apache Airflow; why this role exists and how it
  differs from data science.

## Done when…

- [ ] `python -m py_compile` succeeds on all three files in `exercises/`.
- [ ] `01_sqlite_basics.py` and `02_data_cleaning.py` print `All checks passed!`
      when you run them.
- [ ] `03_etl_pipeline.py` prints `All checks passed!`, whether or not you have
      internet access (the offline fallback path is part of what's being checked).
- [ ] Running `03_etl_pipeline.py` twice in a row leaves `pipeline.sqlite` with the
      same row count both times — you can explain why, in terms of idempotency.
- [ ] You can explain, in your own words, why a parameterized SQL query prevents SQL
      injection and an f-string-built query doesn't.
- [ ] `PROJECT.md`'s Weather Warehouse is done and meets its acceptance criteria.
