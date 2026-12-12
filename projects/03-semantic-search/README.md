# 3. Semantic search over a CSV

Search a CSV by meaning instead of exact words. Searching "something to stop the car"
should find brake parts even if no row contains those words.

**Tasks:** 3.1 to 3.6 in [`tasks.csv`](../../tasks.csv)

## Data

Any CSV with 200 or more rows and a column of descriptive text. A product or parts
list you already work with is the best choice, because you will know when a result
is wrong. Keep the file in a `data/` folder; it is ignored by git.

## What you learn

- An embedding is a list of numbers that places text on a map of meaning.
- Similar meaning means nearby vectors; cosine similarity measures "nearby".
- A vector database stores those vectors and finds the nearest ones fast.
- Where embeddings beat keyword search, and where they lose (exact codes, part numbers).

## Finished when

- `search.py` returns the top 5 rows for a query from a persistent Chroma collection.
- `notes.md` compares vector search with keyword search on your 10 queries, and the
  Gemini embedding model with a local one.
- `app.py` gives it a small web UI.

## Stretch

- Hybrid search: combine keyword and vector results into one ranked list.
- Add metadata filters (for example, only rows in one category).
