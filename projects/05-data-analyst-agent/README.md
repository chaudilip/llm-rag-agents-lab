# 5. Data analyst agent

Ask a question about a dataset in plain English. The agent looks at the tables,
writes SQL, runs it, reads the result, and answers.

**Tasks:** 5.1 to 5.6 in [`tasks.csv`](../../tasks.csv)

## Data

Any CSV with numbers worth asking about (sales, orders, stock). The one from
project 3 works. Load it into a SQLite file.

## What you learn

- Function calling: the model asks for a function to be run; your code runs it.
- An agent is a loop around that: call the model, run its tools, feed results back, repeat.
- Tools are an attack surface. A model that can run SQL can run bad SQL.
- Why logging every step is the only way to debug an agent.

## Rules for this project

- No agent framework. The loop is about 30 lines; write it.

## Finished when

- `agent.py` answers multi-step questions using `list_tables`, `describe_table` and `run_sql`.
- It refuses writes, caps rows and steps, and logs every tool call.
- You have a pass rate on your 10 questions in `questions.csv`.

## Stretch

- Add a `make_chart` tool that saves a PNG.
- Add your project 4 search as a tool so one agent can use both documents and data.
