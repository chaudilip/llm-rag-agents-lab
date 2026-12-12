# 4. Ask my documents

Ask questions about your own documents and get answers that cite where they came
from. This is RAG (retrieval-augmented generation): project 3's search, plus
project 1's chat, joined by a prompt.

**Tasks:** 4.1 to 4.6 in [`tasks.csv`](../../tasks.csv)

## Data

5 to 20 documents you know well enough to judge an answer: manuals, internal docs,
notes. Keep them in a `data/` folder.

## What you learn

- The pipeline: load, chunk, embed, store, retrieve, answer.
- Chunking is the part that decides quality, and there is no universal right size.
- Grounding: making the model answer only from what you gave it, and admit when it cannot.
- How to tell a retrieval failure (wrong chunks) from a generation failure (right chunks, wrong answer).

## Rules for this project

- Write `golden.csv` first (task 4.1). No exceptions.
- No LangChain or LlamaIndex yet. Write the pipeline yourself so you know what those
  libraries are doing when you use them later.

## Finished when

- `ask.py` answers with sources and says "I don't know" for the two unanswerable questions.
- `eval.py` reports retrieval hit rate and you have a hand-marked answer accuracy.
- `notes.md` has a table of at least four runs with different settings.

## Stretch

- Rewrite the user's question with the model before searching, and measure whether it helps.
- Add a re-ranking step: retrieve 20 chunks, ask the model to pick the best 4.
- Try Ragas for automatic scoring and compare it with your hand marks.
