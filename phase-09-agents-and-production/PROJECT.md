# Mini-project: Document Triage Agent

Do this after all three exercises in `exercises/` print `All checks passed!`.

## What you're building

A small agent, `triage_agent.py` (you write this file yourself -- it isn't
provided as a starter, the same as every mini-project in this repo), that
watches an `inbox/` folder for `.txt`/`.md` files and, for each one:

1. **Summarizes** it (a short, 1-3 sentence summary).
2. **Extracts action items** via structured output -- ask the model to
   return JSON (JavaScript Object Notation) matching a fixed shape (e.g.
   `{"action_items": ["...", "..."]}`) rather than free-form prose, so
   your code can reliably parse the result without regex-scraping a
   paragraph.
3. **Classifies urgency** using **model tiering** (Section 5 of
   `LESSON.md`): try a cheap/local classifier FIRST (a simple keyword
   heuristic, or a small local Ollama model from Phase 7 -- either is
   fine), and only escalate to Gemini (`gemini-2.5-flash` — model names
   rotate over time; check https://ai.google.dev/gemini-api/docs/models
   for current ones) if that first pass flags the document as possibly
   urgent. This mirrors a real cost-control pattern: most documents are
   routine, so paying for the expensive model on every single one is
   wasted spend.

Then it appends one row per processed file to `triage.csv` (columns:
filename, summary, action_items, urgency, processed_at) and moves the
source file from `inbox/` to `processed/`. All of Exercise 3's production
hardening applies here too: retries (429/5xx only), a timeout, and
JSON-Lines logging of every model call this script makes.

## Requirements

- **`--dry-run` flag.** When passed, the script does everything EXCEPT
  move files and write to `triage.csv` -- it prints what it WOULD do. This
  is the same "preview before you commit" pattern as `git commit --dry-run`
  equivalents, or a database migration's `--check` mode; always build it
  for anything that moves/deletes files.
- **Two pure functions, unit-tested with `pytest`:**
  - A **chunk-prompt builder**: given a document's raw text, returns the
    exact prompt string sent to the model for summarization + action-item
    extraction. Pure function: same input text always produces the same
    output prompt, no I/O (Input/Output), no model call inside it.
  - A **classify-prompt builder**: given a document's raw text, returns
    the exact prompt string sent to the urgency classifier. Same
    pure-function contract.

  Testing these as pure functions (no mocking an LLM required) is the
  same reason you'd unit-test a SQL (Structured Query Language) query
  builder or a URL (Uniform Resource Locator) builder separately from the
  network call that uses it -- the string you build is deterministic and
  cheap to test; the network call is not.
- Uses `GEMINI_API_KEY` from the environment (never hardcoded), same
  guard pattern as the exercises: missing key -> clear message, no
  traceback.
- Handles an empty `inbox/` gracefully (prints "nothing to process",
  exits 0 -- not an error).

## Suggested shape

```
phase-09-agents-and-production/
  triage_agent.py
  inbox/            # drop .txt/.md files here to be processed
  processed/        # triage_agent.py moves files here once done
  triage.csv        # one row appended per processed file
  test_triage_agent.py   # pytest tests for the two pure prompt-builder functions
```

## Acceptance criteria

- [ ] Running `python triage_agent.py` with at least one `.txt`/`.md` file
      in `inbox/` produces: a new row in `triage.csv` for that file, the
      file itself moved to `processed/`, and a new JSON-Lines entry per
      model call made (reusing the logging approach from Exercise 3).
- [ ] `triage.csv` has a header row and one data row per processed file,
      with all five columns (filename, summary, action_items, urgency,
      processed_at) populated -- `action_items` may be stored as a
      JSON-encoded string within the CSV (Comma-Separated Values) cell,
      since CSV itself has no native concept of a list.
- [ ] `python triage_agent.py --dry-run` processes nothing (no file
      moves, no `triage.csv` writes) but prints what it would have done
      for each file in `inbox/`.
- [ ] Urgency classification demonstrably tries the cheap/local check
      first -- add a print or log line showing "cheap check: not urgent,
      skipping Gemini escalation" vs. "cheap check flagged possible
      urgency, escalating to Gemini" so the tiering is visible, not just
      implied.
- [ ] `pytest test_triage_agent.py` passes, covering both pure
      prompt-builder functions with at least 2-3 cases each (including an
      edge case like empty text).
- [ ] Running against an empty `inbox/` prints a clear "nothing to
      process" message and exits 0.
- [ ] Retries only happen for 429/5xx errors (reuse `_is_retryable_error`
      from Exercise 3's pattern), and every model call is logged whether
      it succeeds or fails.

## Stretch goals (optional)

- [ ] **FastAPI endpoint.** Wrap the triage logic behind a small FastAPI
      app with a `POST /triage` endpoint that accepts a document's text
      in the request body and returns the summary/action-items/urgency as
      JSON -- turning the CLI (Command-Line Interface) tool into the
      "web service" deployment shape from `LESSON.md` Section 6.
- [ ] **A simple React dashboard.** This is the MERN (MongoDB, Express,
      React, Node.js) payoff -- you already know React. Build a minimal
      frontend that lists rows from `triage.csv` (or calls the FastAPI
      endpoint above) in a table, with urgency shown as a colored badge.
      No build tooling required if you don't want it -- a single HTML
      (HyperText Markup Language) file with React loaded from a CDN
      (Content Delivery Network) and a `fetch()` call is enough to prove
      the end-to-end pipeline works.
