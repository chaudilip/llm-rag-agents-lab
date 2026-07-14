"""
Exercise 2: Vector store — ChromaDB, embed, and retrieve
======================================================================

What this teaches:
    LESSON.md section 4 (what a vector database does) and section 2 (the
    ingest half of the RAG, Retrieval-Augmented Generation, pipeline), made
    real: split `data/knowledge.md` into one chunk per section header, embed
    every chunk, store it in ChromaDB (Chroma Database), then run three test
    questions through it and inspect what comes back.

    This exercise chunks by markdown section header (`## `) rather than by
    a fixed character count -- a "semantic" boundary, per LESSON.md section
    3 -- which is why each chunk here is one self-contained handbook topic
    (Paid Time Off, Remote Work, and so on), not an arbitrary character
    slice.

    ChromaDB's DEFAULT embedding function downloads a small ONNX (Open
    Neural Network Exchange, a portable model file format) model called
    `all-MiniLM-L6-v2` from Hugging Face the FIRST time you run this --
    about 80 MB, one-time only, cached afterward. This requires internet
    access once; every run after that is fully offline and fast.

How to run it:
    python phase-08-rag/exercises/02_vector_store.py

    This creates/reuses a ChromaDB database on disk at
    `phase-08-rag/exercises/chroma_db/` (gitignored -- don't commit it).
    Delete that folder any time to start fresh.

What success looks like:
    Prints how many chunks were stored, then for each of 3 test questions
    prints the top-3 retrieved chunk IDs (identifiers) with their distances
    (lower distance = more similar), then:
        All checks passed!

If this fails:
    - `NotImplementedError: TODO ...` -> implement the TODO functions below,
      in order.
    - Hangs or fails on first run with a network error -> the ONNX model
      download needs internet access; try again with a working connection.
      Once `~/.cache/chroma/onnx_models/` is populated, no network is needed.
    - `ModuleNotFoundError: No module named 'chromadb'` -> run
      `pip install -r requirements.txt` from `phase-08-rag/` first.
    - `AssertionError` on the final "known question" check -> your chunking
      (TODO 1) probably split the sections differently than expected --
      print `chunk_ids` and compare against the section headers in
      `data/knowledge.md` to see where the split went wrong.
"""

import re
import shutil
from pathlib import Path

import chromadb

HERE = Path(__file__).parent
DATA_FILE = HERE / "data" / "knowledge.md"
DB_DIR = HERE / "chroma_db"
COLLECTION_NAME = "knowledge_base"


def chunk_by_section(text):
    """
    TODO 1: Split `text` into one chunk per top-level section, where a new
    section starts at every line beginning with `"## "` (a markdown level-2
    header). Return a list of strings, in order.

    Rules:
      - The very first chunk is everything BEFORE the first `"## "` line
        (the document's intro paragraph, under the `"# "` title) -- keep it
        as its own chunk, chunk 0.
      - Every `"## "` header starts a new chunk that includes the header
        line itself and everything until the next `"## "` header (or end of
        document).
      - Strip leading/trailing whitespace from each chunk. Drop any chunk
        that's empty after stripping.

    Hints:
      - `re.split(r"\\n(?=## )", text)` splits right before every `"## "`
        line, using a lookahead so the header itself stays attached to the
        text that follows it (rather than being consumed by the split).
      - The document's `"# Title"` line and intro paragraph will end up
        together in the first piece from that split -- that's intended,
        it becomes chunk 0.
    """
    raise NotImplementedError(
        "TODO 1: implement chunk_by_section(text) -- split before every '## ' header line"
    )


def build_collection(client, chunks):
    """
    TODO 2: Create (or reset) a ChromaDB collection named `COLLECTION_NAME`
    and add every chunk to it with an id and metadata. Return the collection.

    Rules:
      - Chunk ids must be `"chunk_0"`, `"chunk_1"`, ... in the same order as
        `chunks` (index-based ids, so they're stable and predictable).
      - Metadata for each chunk must include at least `{"source":
        "knowledge.md", "chunk_index": i}`.
      - Use `client.get_or_create_collection(name=COLLECTION_NAME)`, then
        `.add(documents=..., ids=..., metadatas=...)`. `.add()` will error if
        you re-add the SAME ids twice in one run -- this script deletes any
        existing collection with this name first (see the bottom of the
        file) so you always start from empty.

    Hints:
      - `ids = [f"chunk_{i}" for i in range(len(chunks))]`
      - `metadatas = [{"source": "knowledge.md", "chunk_index": i} for i in range(len(chunks))]`
      - `collection.add(documents=chunks, ids=ids, metadatas=metadatas)`
    """
    raise NotImplementedError(
        "TODO 2: implement build_collection(client, chunks) -- add all chunks with ids chunk_0..chunk_N"
    )


def query(collection, question, n_results=3):
    """
    TODO 3: Query the collection for the `n_results` chunks most similar to
    `question`. Return a tuple `(ids, documents, distances)` -- three
    parallel lists, one entry per result, in ranked order (closest first).

    Rules:
      - Use `collection.query(query_texts=[question], n_results=n_results)`.
        ChromaDB's `query()` takes a LIST of questions (so you could batch
        several at once) and returns a result for EACH one, nested one level
        deep -- since we only pass one question, everything you want is at
        index `[0]` of each returned list.

    Hints:
      - `result = collection.query(query_texts=[question], n_results=n_results)`
      - `return result["ids"][0], result["documents"][0], result["distances"][0]`
    """
    raise NotImplementedError(
        "TODO 3: implement query(collection, question, n_results) -- see docstring for the [0]-indexing rule"
    )


if __name__ == "__main__":
    print("=== Vector store self-check ===\n")

    if DB_DIR.exists():
        shutil.rmtree(DB_DIR)

    handbook_text = DATA_FILE.read_text(encoding="utf-8")
    chunks = chunk_by_section(handbook_text)
    print(f"OK split knowledge.md into {len(chunks)} chunks (chunk_0..chunk_{len(chunks) - 1})")
    for i, c in enumerate(chunks):
        header = c.split("\n")[0][:60]
        print(f"  chunk_{i}: {len(c):4d} chars | {header}")

    print("\nBuilding ChromaDB collection (downloads the embedding model on first run)...")
    client = chromadb.PersistentClient(path=str(DB_DIR))
    collection = build_collection(client, chunks)
    print(f"OK stored {collection.count()} chunks in ChromaDB\n")

    # PTO (Paid Time Off) is knowledge.md's own term, defined in its "Paid
    # Time Off Policy" section -- these questions deliberately reuse the
    # handbook's own vocabulary, the way a real user's question would.
    test_questions = [
        "How many days of PTO do full-time employees accrue per month?",
        "What is the daily meal cap for business travel expenses?",
        "Where is the Meridian Dynamics headquarters located?",
    ]

    for q in test_questions:
        ids, documents, distances = query(collection, q, n_results=3)
        print(f"Q: {q}")
        for cid, dist in zip(ids, distances):
            print(f"    {cid}  (distance={dist:.4f})")
        print()

    # Known question -> known chunk id, with a wide similarity margin: this
    # question's keywords (PTO, accrue, days, month) appear almost verbatim
    # in chunk_1's opening sentence and nowhere else in the handbook.
    known_question = "How many days of PTO do full-time employees accrue per month?"
    known_ids, _, known_distances = query(collection, known_question, n_results=3)
    assert known_ids[0] == "chunk_1", (
        f"Expected the top result for {known_question!r} to be chunk_1 (Paid Time Off "
        f"Policy), got {known_ids[0]!r} -- check your chunk_by_section split"
    )
    print(f"OK known question retrieves chunk_1 as the top result (distance={known_distances[0]:.4f})")

    print("\nAll checks passed!")
