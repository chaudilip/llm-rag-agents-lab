# 8. Live pipeline with Kafka

Tickets arrive as a stream instead of a file. A worker picks each one up, sorts it
with the LLM, and passes the result on. Then the same idea indexes new documents
into your RAG app as they are uploaded.

**Tasks:** 8.1 to 8.8 in [`tasks.csv`](../../tasks.csv)

## What Kafka is, in web terms

With a REST call, the sender waits for the receiver and fails if it is down. With
Kafka, the sender writes a message to a log (a *topic*) and moves on. Receivers read
the log at their own pace and remember how far they got (their *offset*). The
messages stay in the log, so a receiver that crashes can pick up where it stopped,
and a second receiver can read the same messages for a different purpose.

That suits LLM work well: model calls are slow, rate-limited and sometimes fail, and
Kafka lets the rest of the system keep going while a worker catches up or retries.

```
producer.py ──> [tickets.raw] ──> worker.py (LLM) ──> [tickets.sorted]
                                        └── on error ──> [tickets.failed]
```

## What you learn

- Topics, partitions, offsets and consumer groups, by watching them behave.
- Committing an offset only after the work is done, and what goes wrong otherwise.
- Why messages can be delivered twice, and how to make that harmless.
- A dead-letter topic for messages that cannot be processed.
- Scaling by adding workers to a group.

## Setup

- Kafka runs in Docker. Docker Desktop is not installed on this machine yet; task 8.2
  starts with installing it. If this is a work laptop, check Docker Desktop's licence
  terms for your company first.
- Python client: `pip install "confluent-kafka>=2.16,<3"`. The pin keeps you off the
  4.x preview release.
- Kafka's own command-line scripts are `.sh` files. Run them inside the container
  with `docker exec`, not in PowerShell.

## Finished when

- `producer.py`, `worker.py` and the two topics run as a live pipeline.
- Killing and restarting the worker loses nothing and duplicates nothing in the final output.
- Two workers share three partitions, and one takes over when the other stops.
- The project 7 app indexes uploaded documents through a topic.

## Stretch

- Add a consumer that reads `tickets.sorted` and shows live counts per category in the terminal.
- Slow the worker down on purpose and measure consumer lag as the producer gets ahead.
- Put a retry topic between `tickets.raw` and `tickets.failed` for rate-limit errors.
