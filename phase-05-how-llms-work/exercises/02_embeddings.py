"""
Exercise 2: Embeddings — meaning as coordinates
==================================================================

What this teaches:
    LESSON.md section 3 describes an embedding as a list of numbers (a
    vector) representing the *meaning* of a piece of text, where similar
    meaning means nearby vectors. This exercise makes that concrete: you'll
    embed six sentences (two about cats, two about unrelated everyday
    topics, and two more single-topic sentences) using a real, small,
    open-weights sentence-embedding model, implement cosine similarity from
    scratch in numpy, and confirm the two cat-related sentences land closer
    together than every other pair -- a small, hands-on preview of the
    semantic search mechanic that powers RAG (Retrieval-Augmented
    Generation) in a later phase.

One-time download:
    The FIRST time you run this file, `SentenceTransformer("all-MiniLM-L6-v2")`
    downloads the model's weights (~90 MB) from the Hugging Face Hub and
    caches them locally (by default under `~/.cache/huggingface/hub` on
    Windows, `C:\\Users\\<you>\\.cache\\huggingface\\hub`). This requires
    internet access ONCE. Every run after that loads entirely from the local
    cache and works fully offline.

How to run it:
    python phase-05-how-llms-work/exercises/02_embeddings.py

What success looks like:
    Prints the embedding shape, a full pairwise similarity table, and the
    most-similar pair, then:
        All checks passed!

If this fails:
    - `NotImplementedError: TODO ...` -> implement the TODO functions below
      in order; `find_most_similar_pair` depends on `cosine`.
    - `ModuleNotFoundError: No module named 'sentence_transformers'` -> run
      `pip install -r phase-05-how-llms-work/requirements.txt` first (this
      pulls in `torch` too, which is a large download -- be patient, and
      make sure you have a few GB of free disk space).
    - Download fails / times out (no internet, corporate proxy blocking
      Hugging Face) -> set `HF_HUB_OFFLINE=0` off / retry on a network
      without a blocking proxy, or download the model on another machine and
      copy the `~/.cache/huggingface/hub/models--sentence-transformers--
      all-MiniLM-L6-v2` folder over to this machine's cache directory.
    - Disk space errors -> the model + torch together need roughly 1-2 GB
      free; free up space and retry, the download resumes/retries files
      rather than needing a full restart.
    - `AssertionError` on the cat-pair check -> double-check you didn't
      reorder SENTENCES; the assert specifically expects indices 0 and 1
      (the two cat sentences) to be the winning pair.
"""

import numpy as np
from sentence_transformers import SentenceTransformer

MODEL_NAME = "all-MiniLM-L6-v2"

# Six sentences: indices 0 and 1 are both about a cat napping -- they should
# end up as the most-similar pair. The rest are each about a different,
# unrelated everyday topic, so no other pair should compete.
SENTENCES = [
    "The cat curled up and fell asleep on the sofa.",       # 0: cat
    "A fluffy kitten was sleeping peacefully on the couch.",  # 1: cat
    "The quarterly earnings report exceeded analyst expectations.",  # 2: finance
    "She learned to play the guitar over the summer.",       # 3: hobby
    "The chef seasoned the soup with fresh herbs.",           # 4: cooking
    "Heavy rain is expected across the region tomorrow.",     # 5: weather
]

# The pair we expect to win, as a set of two indices (order doesn't matter).
EXPECTED_TOP_PAIR = {0, 1}


def load_model():
    """
    TODO 1: Load and return a SentenceTransformer for MODEL_NAME.

    Rules:
      - `SentenceTransformer(MODEL_NAME)` downloads (first run only, see the
        module docstring) and loads the model.
      - Return the model object directly.

    Hints:
      - `return SentenceTransformer(MODEL_NAME)`
    """
    raise NotImplementedError("TODO 1: implement load_model using SentenceTransformer(MODEL_NAME)")


def embed_sentences(model, sentences):
    """
    TODO 2: Return the embeddings for `sentences` as a 2D numpy array of
    shape (len(sentences), embedding_dim).

    Rules:
      - `model.encode(sentences)` embeds a whole list of sentences at once
        and returns a 2D numpy array, one row per sentence -- exactly the
        shape this function should return.

    Hints:
      - `return model.encode(sentences)`
    """
    raise NotImplementedError("TODO 2: implement embed_sentences using model.encode")


def cosine(a, b):
    """
    TODO 3: Return the cosine similarity between 1D numpy vectors `a` and
    `b`, as a float between -1.0 and 1.0.

    Rules:
      - Cosine similarity = (a . b) / (||a|| * ||b||) -- the dot product of
        the two vectors, divided by the product of their lengths (norms).
      - Use `np.dot(a, b)` for the dot product and `np.linalg.norm(v)` for a
        vector's length.
      - 1.0 means the vectors point in exactly the same direction (very
        similar meaning); 0 means unrelated; -1.0 means opposite.

    Hints:
      - `return float(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b)))`
    """
    raise NotImplementedError("TODO 3: implement cosine using np.dot and np.linalg.norm")


def find_most_similar_pair(embeddings):
    """
    TODO 4: Given a 2D array of embeddings (one row per sentence), find and
    return `(i, j, similarity)` for the pair of DIFFERENT sentences (i < j)
    with the highest cosine similarity.

    Rules:
      - Compare every pair of DIFFERENT rows exactly once (i < j) -- a
        nested loop over `range(len(embeddings))` works fine at this small
        scale; don't compare a sentence to itself.
      - Use your `cosine` function above for each comparison.
      - Track and return the (i, j, similarity) with the highest similarity
        seen.

    Hints:
      - Start `best = (None, None, -2.0)` (any real cosine similarity is
        <= 1.0, so -2.0 is guaranteed to be beaten immediately).
      - `for i in range(len(embeddings)): for j in range(i + 1,
        len(embeddings)): ...`
      - Inside the loop: `sim = cosine(embeddings[i], embeddings[j])`, then
        update `best` if `sim` is bigger than `best`'s current similarity.
    """
    raise NotImplementedError(
        "TODO 4: implement find_most_similar_pair using cosine over all i < j pairs"
    )


if __name__ == "__main__":
    print("=== Embeddings self-check: all-MiniLM-L6-v2 ===\n")
    print("(First run downloads ~90 MB once, then works offline -- see the "
          "module docstring if this is slow or fails.)\n")

    model = load_model()
    print(f"OK loaded model: {MODEL_NAME}")

    embeddings = embed_sentences(model, SENTENCES)
    print(f"OK embedded {len(SENTENCES)} sentences, shape {embeddings.shape}")

    print("\n--- Full pairwise cosine similarity table ---")
    for i in range(len(SENTENCES)):
        for j in range(i + 1, len(SENTENCES)):
            sim = cosine(embeddings[i], embeddings[j])
            print(f"  [{i}] vs [{j}]: {sim:.4f}")

    i, j, sim = find_most_similar_pair(embeddings)
    print(f"\nMost similar pair: [{i}] and [{j}]  (similarity {sim:.4f})")
    print(f"  [{i}]: {SENTENCES[i]!r}")
    print(f"  [{j}]: {SENTENCES[j]!r}")
    print(
        "\nBoth sentences are about a cat/kitten napping, worded completely "
        "differently -- no shared keywords required. That's the whole "
        "point of an embedding: it captures meaning, not exact wording "
        "(LESSON.md section 3)."
    )

    assert {i, j} == EXPECTED_TOP_PAIR, (
        f"Expected the most-similar pair to be indices {EXPECTED_TOP_PAIR} "
        f"(the two cat sentences), got {{{i}, {j}}}"
    )
    print(f"\nOK most-similar pair is {EXPECTED_TOP_PAIR}, the two cat sentences")

    assert sim > 0.5, f"Expected the cat pair's similarity to be > 0.5, got {sim:.4f}"
    print(f"OK cat pair similarity ({sim:.4f}) is comfortably above 0.5")

    print("\nAll checks passed!")
