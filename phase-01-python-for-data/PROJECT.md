# Mini-project: Log Analyzer CLI

Do this after all four exercises in `exercises/` print `All checks passed!`.

## What you're building

A command-line tool (a CLI, short for Command-Line Interface), `log_analyzer.py`
(you write this file yourself — it isn't
provided as a starter), that reads a server log file and reports: how many log
lines fall at each severity level, which modules log the most, and how many errors
happened per hour. It's a smaller version of what every real backend team builds to
answer "is production on fire, and where" — the same question a MERN dev asks of
`pm2 logs` or a hosted logging dashboard, just answered here with pandas instead of
a SaaS tool.

## Step 1: Generate sample data

Save the script below as `generate_log.py` (anywhere convenient — it's a one-off
tool, not something this repo needs to keep), then run it:

```powershell
python generate_log.py
```

It writes `sample.log` — 500 lines in the format `timestamp level module message`
(space-separated, one entry per line), e.g.:

```
2024-03-01 08:15:42 INFO auth Login successful for user 4821
2024-03-01 08:16:10 WARNING cache Cache miss for key user:4821:profile
2024-03-01 08:17:03 ERROR database Connection pool exhausted, retrying
```

```python
"""Generates sample.log: 500 lines of "timestamp level module message"."""
import random
from datetime import datetime, timedelta

random.seed(42)  # reproducible output -- everyone gets the same sample.log

LEVELS = ["DEBUG", "INFO", "WARNING", "ERROR"]
LEVEL_WEIGHTS = [15, 65, 15, 5]  # mostly INFO, errors are rare -- like real traffic
MODULES = ["auth", "database", "api", "cache", "worker"]
MESSAGES = {
    "auth": ["Login successful for user {n}", "Login failed for user {n}", "Token refreshed for user {n}"],
    "database": ["Query completed in {n}ms", "Connection pool exhausted, retrying", "Slow query detected ({n}ms)"],
    "api": ["GET /users/{n} 200 OK", "POST /orders 201 Created", "GET /health 200 OK"],
    "cache": ["Cache hit for key user:{n}", "Cache miss for key user:{n}:profile", "Cache evicted {n} keys"],
    "worker": ["Job {n} completed", "Job {n} started", "Job {n} failed, retrying"],
}

start = datetime(2024, 3, 1, 8, 0, 0)
lines = []
current = start
for _ in range(500):
    current += timedelta(seconds=random.randint(5, 90))
    level = random.choices(LEVELS, weights=LEVEL_WEIGHTS)[0]
    module = random.choice(MODULES)
    template = random.choice(MESSAGES[module])
    message = template.format(n=random.randint(1, 9999))
    lines.append(f"{current:%Y-%m-%d %H:%M:%S} {level} {module} {message}")

with open("sample.log", "w") as f:
    f.write("\n".join(lines) + "\n")

print(f"Wrote {len(lines)} lines to sample.log")
```

## Step 2: Build the CLI

Write `log_analyzer.py` using `argparse` (Python's standard library command-line
argument parser — the same job Node's `commander` or `yargs` does). It must
support:

```powershell
python log_analyzer.py sample.log
python log_analyzer.py sample.log --json
```

**Required output** (default, human-readable):
1. **Counts by level** — how many DEBUG / INFO / WARNING / ERROR lines total.
2. **Top 5 modules** — the 5 modules with the most log lines, most-active first.
3. **Errors per hour** — a table: for each hour that has at least one ERROR line,
   how many ERROR lines occurred in that hour (parse the hour from each line's
   timestamp).

**Required `--json` flag:** when passed, print the same three pieces of
information as a single JSON object to stdout instead of the human-readable
report — this is what makes the tool scriptable (pipeable into `jq`, or read by
another program), the same reason a real API offers a JSON response instead of
only an HTML (HyperText Markup Language) page.

## Acceptance criteria

- [ ] `log_analyzer.py` takes the log file path as a positional `argparse` argument
      (not hardcoded, not manual `sys.argv` indexing).
- [ ] Default (no `--json`) output is human-readable and includes all three
      required sections: level counts, top-5 modules, errors-per-hour table.
- [ ] `--json` output is valid JSON (parses with `json.loads`) and contains the
      same three pieces of information, keyed clearly (e.g. `"level_counts"`,
      `"top_modules"`, `"errors_per_hour"`).
- [ ] Running it against a missing file prints a clear error message (e.g.
      `"Error: log file not found: sample.log"`) instead of a raw Python
      traceback — wrap the file read in `try`/`except FileNotFoundError`.
- [ ] Running it against your generated `sample.log` produces sensible numbers:
      level counts sum to 500, top modules are a subset of
      `auth/database/api/cache/worker`, and every hour in the errors-per-hour
      table actually appears in the log.

## Stretch goals (optional)

- [ ] **Regex parsing.** Replace simple `line.split(maxsplit=3)` parsing with a
      `re` pattern that validates the timestamp format and captures each field
      by name (`re.match(r"(?P<timestamp>...)...", line)`) — more robust against
      malformed lines, and a good excuse to practice regex groups.
- [ ] **pandas version.** Reimplement the analysis by loading the log into a
      pandas DataFrame (one column per field, parsed from each line) and using
      `.value_counts()` / `.groupby()` instead of manual dict counting — compare
      how much shorter the aggregation logic gets.
