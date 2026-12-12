# 6. Go offline

Run your chatbot and your document Q&A entirely on your own machine with Ollama.
No API key, no quota, no data leaving the laptop.

**Tasks:** 6.1 to 6.5 in [`tasks.csv`](../../tasks.csv)

## What you learn

- How to run open models locally, and what model size costs you in speed and memory.
- How to write code that does not care which model provider is behind it.
- An honest view of the quality gap between a small local model and a cloud model,
  measured on your own test set.

## Your machine

32 GB of RAM, no graphics card. Models run on the CPU: 3 to 4 billion parameters is
fast, 8 billion is usable, anything larger is slow.

## Finished when

- `chat.py --provider ollama` works with Wi-Fi off.
- Project 4 runs fully offline with local embeddings and a local model.
- `notes.md` has a side-by-side table: hit rate, answer accuracy, seconds per answer.

## Stretch

- Try the same model at two quantisation levels and compare speed and quality.
- Run project 5's agent on a local model and see how tool calling holds up.
