# 2. Ticket sorter

A script that reads messy customer messages from a CSV and writes back a clean CSV
with a category, urgency, product and one-line summary for each.

**Tasks:** 2.1 to 2.5 in [`tasks.csv`](../../tasks.csv)

## What you learn

- How to make a model return data your code can trust (structured output).
- Few-shot prompting: showing examples instead of describing rules.
- Evaluation: a small hand-labelled set turns "seems better" into a number.

## Finished when

- `extract.py` turns `tickets.csv` into `results.csv`.
- `eval.py` prints accuracy per field against `labels.csv`.
- `notes.md` shows three prompt versions, their scores, and why each score moved.

## Stretch

- Add a `confidence` field and check whether low-confidence rows are the wrong ones.
- Label the remaining 10 tickets and see if your accuracy holds on rows you did not tune against.
