"""
Exercise 4: Evaluating RAG (Retrieval-Augmented Generation)
======================================================================

What this teaches:
    LESSON.md section 6, made concrete: instead of eyeballing a handful of
    answers, measure retrieval with a **golden set** -- 8 question/expected-
    chunk-id (identifier) pairs where you already know the right answer -- and compute
    **hit-rate@3**: the fraction of questions where the correct chunk shows
    up anywhere in the top-3 retrieved results.

    This part is 100% deterministic and needs no LLM (Large Language Model)
    call at all -- it's pure retrieval, the same ChromaDB (Chroma Database)
    collection from Exercise 2/3. The self-check asserts hit-rate@3 >= 0.75
    (at least 6 of 8), which the provided chunker settings (chunking by
    section header, same as Exercise 2) are built to satisfy.

    After that, an OPTIONAL manual spot-check loop (needs Gemini or
    `--local` Ollama, same as Exercise 3) walks through each golden
    question, shows you the retrieved context and the model's answer, and
    asks you to rate it 1-5 for quality -- results get saved to
    `eval_results.csv` (CSV, Comma-Separated Values). This is the human half of LESSON.md section 6's
    faithfulness check: did the answer actually stick to the context you
    can see printed right above it?

How to run it:
    python phase-08-rag/exercises/04_rag_eval.py
    python phase-08-rag/exercises/04_rag_eval.py --local

What success looks like:
    - A table of all 8 golden questions with hit/miss and the retrieved
      chunk ids, a computed hit-rate@3, and "All checks passed!" -- this
      part always runs, no API (Application Programming Interface) key or
      Ollama needed.
    - If a backend is available (or --local + Ollama running), an
      interactive loop follows: for each question you see the context and
      the model's answer, and you type a 1-5 score. `eval_results.csv` is
      written at the end. If no backend is available, this part is skipped
      with a short explanation instead of crashing.

If this fails:
    - `NotImplementedError: TODO ...` -> implement the TODO functions below,
      in order.
    - `AssertionError` on hit-rate -> your collection wasn't built with the
      same chunk-by-section logic as Exercise 2 (chunk_1..chunk_8 must
      correspond to the same handbook sections). Delete
      `phase-08-rag/exercises/chroma_db/` and re-run to rebuild from scratch.
    - No API key / no Ollama -> the deterministic hit-rate check still runs
      and still prints "All checks passed!"; only the optional manual
      scoring loop is skipped.
"""

import argparse
import csv
import os
import re
import sys
from pathlib import Path

import chromadb

HERE = Path(__file__).parent
DATA_FILE = HERE / "data" / "knowledge.md"
DB_DIR = HERE / "chroma_db"
COLLECTION_NAME = "knowledge_base"
RESULTS_FILE = HERE / "eval_results.csv"
GEMINI_MODEL_NAME = "gemini-2.5-flash"
OLLAMA_MODEL = "llama3.2:3b"
OLLAMA_BASE_URL = "http://localhost:11434"

# 8 golden question -> expected chunk id pairs, consistent with Exercise 2's
# chunk_by_section split of data/knowledge.md (chunk_0 is the intro; each
# numbered chunk after that is one "## " section, in document order).
# PTO (Paid Time Off) below is knowledge.md's own term, from its "Paid Time
# Off Policy" section.
GOLDEN_SET = [
    ("How many days of PTO do full-time employees accrue per month?", "chunk_1"),
    ("Which days are on-site for engineering teams under the hybrid work policy?", "chunk_2"),
    ("What is the daily meal cap for business travel expenses?", "chunk_3"),
    ("How often must passwords be rotated under the information security policy?", "chunk_4"),
    ("How many weeks of paid parental leave does the primary caregiver get?", "chunk_5"),
    ("What rating on the 5-point performance review scale means \"meets expectations\"?", "chunk_6"),
    ("Where is the Meridian Dynamics headquarters located?", "chunk_7"),
    ("Where is the designated outdoor assembly point for a fire alarm at headquarters?", "chunk_8"),
]


def load_or_build_collection():
    """
    Already implemented -- not a TODO. Same chunk-by-section logic as
    Exercise 2/3, so this script can run standalone.
    """
    client = chromadb.PersistentClient(path=str(DB_DIR))
    collection = client.get_or_create_collection(name=COLLECTION_NAME)
    if collection.count() > 0:
        return collection

    text = DATA_FILE.read_text(encoding="utf-8")
    parts = re.split(r"\n(?=## )", text.strip())
    chunks = [p.strip() for p in parts if p.strip()]
    ids = [f"chunk_{i}" for i in range(len(chunks))]
    metadatas = [{"source": "knowledge.md", "chunk_index": i} for i in range(len(chunks))]
    collection.add(documents=chunks, ids=ids, metadatas=metadatas)
    return collection


def compute_hit_rate_at_k(collection, golden_set, k=3):
    """
    TODO 1: For every `(question, expected_chunk_id)` pair in `golden_set`,
    retrieve the top-`k` chunk ids for `question` and check whether
    `expected_chunk_id` is anywhere in that list. Return a tuple
    `(hit_rate, per_question_results)` where:
      - `hit_rate` is `(number of hits) / len(golden_set)`, a float.
      - `per_question_results` is a list of dicts, one per golden pair, each
        shaped like `{"question": ..., "expected": ..., "retrieved_ids":
        [...], "hit": True/False}`, in the same order as `golden_set`.

    Hints:
      - `result = collection.query(query_texts=[question], n_results=k)`
      - `retrieved_ids = result["ids"][0]`
      - `hit = expected_chunk_id in retrieved_ids`
    """
    raise NotImplementedError("TODO 1: implement compute_hit_rate_at_k(collection, golden_set, k)")


def build_prompt(question, retrieved_ids, retrieved_docs):
    """
    TODO 2: Build and return the same style of grounded prompt as
    Exercise 3's `build_prompt`: labeled context chunks (id + text), an
    instruction to answer ONLY from that context and cite chunk ids, say
    "I don't know" if the context doesn't cover it, then the question.

    Hints:
      - `context = "\\n\\n".join(f"[{cid}]\\n{doc}" for cid, doc in zip(retrieved_ids, retrieved_docs))`
      - Reuse the same instruction wording you wrote for Exercise 3 --
        consistent prompts make it fair to compare answer quality across
        questions.
    """
    raise NotImplementedError("TODO 2: implement build_prompt(question, retrieved_ids, retrieved_docs)")


def _is_ollama_running(base_url: str = OLLAMA_BASE_URL, timeout: float = 2.0) -> bool:
    import requests

    try:
        resp = requests.get(f"{base_url}/api/tags", timeout=timeout)
        return resp.status_code == 200
    except requests.exceptions.RequestException:
        return False


def _make_ask_function(use_local: bool):
    """
    Returns (ask_fn, backend_label) if a usable backend is found, or
    (None, reason) if not -- already implemented, not a TODO.
    """
    if use_local:
        if not _is_ollama_running():
            return None, (
                f"Ollama not reachable at {OLLAMA_BASE_URL}. Install it "
                f"(https://ollama.com/download), run it, and "
                f"`ollama pull {OLLAMA_MODEL}`, then re-run with --local."
            )
        import ollama

        def ask(prompt):
            response = ollama.chat(model=OLLAMA_MODEL, messages=[{"role": "user", "content": prompt}])
            return response["message"]["content"]

        return ask, f"Ollama ({OLLAMA_MODEL}, local)"

    gemini_api_key = os.environ.get("GEMINI_API_KEY")
    if not gemini_api_key:
        return None, (
            "GEMINI_API_KEY is not set, and --local was not passed. Set up a "
            "free key (see phase-00-setup/LESSON.md, section 4) or re-run "
            "with --local for Ollama instead."
        )
    from google import genai

    client = genai.Client()

    def ask(prompt):
        response = client.models.generate_content(model=GEMINI_MODEL_NAME, contents=prompt)
        return response.text

    return ask, f"Gemini ({GEMINI_MODEL_NAME})"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--local", action="store_true", help="Use Ollama instead of Gemini for the optional manual scoring loop.")
    args = parser.parse_args()

    print("=== Part 1: Retrieval hit-rate@3 (deterministic, no LLM needed) ===\n")

    collection = load_or_build_collection()
    print(f"OK loaded collection with {collection.count()} chunks\n")

    hit_rate, per_question = compute_hit_rate_at_k(collection, GOLDEN_SET, k=3)

    print(f"{'question':<70} {'expected':>10} {'hit':>5}")
    for r in per_question:
        mark = "HIT" if r["hit"] else "MISS"
        print(f"{r['question'][:68]:<70} {r['expected']:>10} {mark:>5}  retrieved={r['retrieved_ids']}")

    print(f"\nhit-rate@3 = {hit_rate:.2f} ({sum(r['hit'] for r in per_question)}/{len(GOLDEN_SET)})")

    assert hit_rate >= 0.75, (
        f"Expected hit-rate@3 >= 0.75 with these chunker settings, got {hit_rate:.2f}. "
        f"Delete phase-08-rag/exercises/chroma_db/ and re-run to rebuild the collection."
    )
    print("OK hit-rate@3 >= 0.75\n")
    print("All checks passed!")

    # --- Part 2 (optional): manual answer-quality spot-check ---
    print("\n=== Part 2: Manual answer-quality spot-check (optional, needs a backend) ===\n")

    ask, info = _make_ask_function(args.local)
    if ask is None:
        print(f"Skipping manual scoring loop: {info}")
        sys.exit(0)

    print(f"Backend: {info}")
    print("For each question, you'll see the retrieved context and the model's")
    print("answer, then type a 1-5 quality score (5 = fully correct and grounded\n"
          "in the shown context, 1 = wrong or made something up).\n")

    rows = []
    for question, expected_chunk_id in GOLDEN_SET:
        result = collection.query(query_texts=[question], n_results=3)
        retrieved_ids = result["ids"][0]
        retrieved_docs = result["documents"][0]
        prompt = build_prompt(question, retrieved_ids, retrieved_docs)

        print(f"\nQ: {question}")
        print(f"Context: {retrieved_ids}")
        answer = ask(prompt)
        print(f"A: {answer}")

        score = input("Your 1-5 quality score: ").strip()
        rows.append({
            "question": question,
            "expected_chunk_id": expected_chunk_id,
            "retrieved_ids": ";".join(retrieved_ids),
            "answer": answer,
            "score": score,
        })

    with open(RESULTS_FILE, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["question", "expected_chunk_id", "retrieved_ids", "answer", "score"])
        writer.writeheader()
        writer.writerows(rows)

    print(f"\nWrote {len(rows)} scored rows to {RESULTS_FILE}")
