# Mini-project: Weather Warehouse

Do this after all three exercises in `exercises/` print `All checks passed!`.

## What you're building

A small but real ETL (Extract, Transform, Load) pipeline, `weather_etl.py` (you
write this file yourself — it isn't provided as a starter), that pulls a 7-day
weather forecast for 3 cities from the Open-Meteo API (Application Programming
Interface) and stores it in a SQLite database, `warehouse.sqlite`, in a `forecast`
table keyed by city + date. Alongside it, `report.py` reads that table and prints a
"today vs. yesterday" comparison per city. This is Exercise 3's pattern (extract,
transform, load, idempotent re-runs) scaled up to something you'd actually want to
run every morning.

## Step 1: Design the `forecast` table

Columns: `city` (TEXT), `date` (TEXT, "YYYY-MM-DD"), `temp_max_c` (REAL),
`temp_min_c` (REAL). The **primary key is the pair `(city, date)`** — not an
auto-incrementing ID — because that's the natural identity of a row here: "Mumbai's
forecast for 2024-06-01" only ever needs to exist once. Create the table with:

```sql
CREATE TABLE IF NOT EXISTS forecast (
    city TEXT NOT NULL,
    date TEXT NOT NULL,
    temp_max_c REAL,
    temp_min_c REAL,
    PRIMARY KEY (city, date)
)
```

`IF NOT EXISTS` makes table creation itself idempotent — safe to call at the start
of every run, whether the table already exists or not.

## Step 2: Write `weather_etl.py`

**Cities** (use these exact coordinates — no API key needed for Open-Meteo):

| City | Latitude | Longitude |
|---|---|---|
| Mumbai | 19.07 | 72.87 |
| Delhi | 28.61 | 77.23 |
| Bengaluru | 12.97 | 77.59 |

**Extract:** for each city, call:

```
https://api.open-meteo.com/v1/forecast
    ?latitude=<lat>&longitude=<lon>
    &daily=temperature_2m_max,temperature_2m_min
    &past_days=1&forecast_days=7&timezone=auto
```

`past_days=1` is what makes `report.py`'s "today vs. yesterday" comparison possible
after a single run — it includes yesterday's actual high/low alongside the 7-day
forecast, so you don't need to wait a day for a second run to have something to
compare. The response's `"daily"` object has parallel arrays: `"time"` (a list of
date strings), `"temperature_2m_max"`, `"temperature_2m_min"` — zip them together to
get one row per date.

**Transform:** reshape each city's response into rows of
`(city, date, temp_max_c, temp_min_c)`.

**Load — upsert, not replace:** unlike Exercise 3's `if_exists="replace"` (which
recomputes everything from scratch every run), this pipeline runs daily against
data that's genuinely new each time, so use an **upsert**: insert a row for
`(city, date)` if it doesn't exist yet, or update it if it does (a forecast for a
future date gets more accurate as that date approaches, so you want later runs to
overwrite earlier guesses for the same date). SQLite's syntax for this is
`INSERT ... ON CONFLICT (city, date) DO UPDATE SET ...`:

```sql
INSERT INTO forecast (city, date, temp_max_c, temp_min_c)
VALUES (?, ?, ?, ?)
ON CONFLICT (city, date) DO UPDATE SET
    temp_max_c = excluded.temp_max_c,
    temp_min_c = excluded.temp_min_c
```

`excluded.temp_max_c` refers to the value that was about to be inserted — this is
how you say "if this (city, date) already exists, overwrite it with the new
numbers" in one statement, instead of a separate `SELECT` to check existence first.

**Offline fallback:** same pattern as Exercise 3 — if a city's request fails, log it
and skip that city for this run rather than crashing the whole pipeline; the other
cities should still load successfully.

## Step 3: Write `report.py`

Reads `warehouse.sqlite` and, for each city, prints today's forecast vs. yesterday's
actual (the two most recent dates present for that city), e.g.:

```
Mumbai:     today 32.1°C / 26.4°C   yesterday 31.0°C / 25.8°C   (+1.1°C max)
Delhi:      today 38.4°C / 27.9°C   yesterday 39.2°C / 28.1°C   (-0.8°C max)
Bengaluru:  today 27.3°C / 19.5°C   yesterday 26.9°C / 19.2°C   (+0.4°C max)
```

Query the two most recent rows per city with `ORDER BY date DESC LIMIT 2`, ordered
back into chronological order before computing the difference.

## Step 4: Write `README.md` — scheduling

Write a short `README.md` (in this project's own folder — a new file, separate from
this `PROJECT.md`) explaining how you'd schedule `weather_etl.py` to run daily
without you starting it by hand:

- **Windows Task Scheduler:** Open Task Scheduler → Create Basic Task → set a daily
  trigger (e.g. 7:00 AM) → action "Start a program" → program
  `C:\path\to\.venv\Scripts\python.exe`, arguments
  `C:\path\to\weather_etl.py`. Cover this in your README with the actual commands/
  clicks for your machine.
- **The cron equivalent (Linux/Mac), for context:** a crontab entry like
  `0 7 * * * /path/to/.venv/bin/python /path/to/weather_etl.py` — same idea, five
  time fields (minute, hour, day-of-month, month, day-of-week) instead of a GUI
  (Graphical User Interface) wizard.

You don't have to actually leave a scheduled task running after you verify it once
— the goal is being able to explain and set up the scheduling, not to keep a
personal machine running a job forever.

## Acceptance criteria

- [ ] `weather_etl.py` creates `forecast` (if it doesn't exist) and populates it for
      all 3 cities via an upsert (`ON CONFLICT ... DO UPDATE`), not a full
      `if_exists="replace"` rewrite.
- [ ] Running `weather_etl.py` twice in a row does not create duplicate
      `(city, date)` rows — re-running only updates existing rows and/or adds truly
      new dates.
- [ ] If one city's API call fails, the other two cities still load successfully
      (simulate this by temporarily using a bad coordinate or unplugging the
      network for one call, and confirm the run doesn't crash).
- [ ] `report.py` prints a today-vs-yesterday max/min comparison for all 3 cities,
      reading from `warehouse.sqlite` (not making its own API calls).
- [ ] `README.md` documents the Windows Task Scheduler steps (and the cron
      equivalent) to run `weather_etl.py` daily.

## Stretch goals (optional)

- [ ] **SQLite view.** Create a `CREATE VIEW latest_per_city AS ...` view that
      always returns the most recent forecast row per city (e.g. via a `MAX(date)`
      subquery per city), and have `report.py` query the view instead of
      hand-rolling that logic in Python.
- [ ] **Chart.** Use `matplotlib` to plot each city's `temp_max_c` over the 7-day
      forecast window as a line chart, one line per city, saved to a PNG (Portable
      Network Graphics) file instead of (or in addition to) `report.py`'s text
      output.
