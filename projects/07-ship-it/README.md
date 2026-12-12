# 7. Ship it

Turn project 4 into a real web app: a FastAPI back end, a React front end, document
upload, request logging, and an evaluation script. This is the one you show people.

**Tasks:** 7.1 to 7.6 in [`tasks.csv`](../../tasks.csv)

## What you learn

- How to put an LLM pipeline behind an API, including streaming responses.
- What to log so you can debug a bad answer after the fact.
- That an AI feature is finished when you can measure it, and not before.

## Suggested layout

```
07-ship-it/
  backend/    FastAPI app; imports your chunk, index and ask code
  frontend/   React app
  eval/       golden.csv and the script that scores the running API
```

## Finished when

- You can upload a document in the browser, ask about it, and get a streamed answer with clickable sources.
- Every request is logged with its retrieved chunks, latency and token counts.
- One command scores the running app against `golden.csv`.
- The README explains how to run it and reports the scores.

## Stretch

- A provider switch in the UI: Gemini or local Ollama.
- A thumbs up/down on each answer, saved to the log, and a page listing the thumbs-down ones.
- Deploy the back end somewhere with a free tier.
