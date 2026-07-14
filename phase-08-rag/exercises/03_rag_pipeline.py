"""
Exercise 3: The full RAG (Retrieval-Augmented Generation) pipeline
======================================================================

What this teaches:
    LESSON.md section 2's query-time pipeline, wired up end to end:
    question -> retrieve top-k chunks -> stuff them into a prompt that says
    "answer ONLY from this context, cite chunk ids (identifiers), say
    'I don't know' otherwise" -> send to an LLM (Large Language Model) ->
    print the answer.

    The main event is a side-by-side demo: the SAME question asked twice --
    once with NO context (the model answers from memory alone) and once
    WITH retrieved context (the model answers from the handbook). Since
    Meridian Dynamics is an invented company, the model has never seen its
    policies during training -- so the no-context answer is either a
    hallucination (a confident, invented policy number) or a vague hedge,
    while the with-context answer is specific, correct, and cites its
    source. That contrast IS retrieval-augmented generation, made visible.

    Works with either backend:
      - Gemini (`gemini-2.5-flash`), the default -- same SDK (Software
        Development Kit) as Phase 06.
      - Ollama, with the `--local` flag -- same library as Phase 07,
        fully offline.

How to run it:
    python phase-08-rag/exercises/03_rag_pipeline.py
    python phase-08-rag/exercises/03_rag_pipeline.py --local

What success looks like:
    Prints the retrieved chunks for a fixed question, then the no-context
    vs. with-context answer pair, then:
        All checks passed!
    (If neither GEMINI_API_KEY nor `--local` + a running Ollama is
    available, the script prints setup instructions and exits cleanly
    with code 0 instead of crashing -- see the guard blocks below.)

If this fails:
    - `NotImplementedError: TODO ...` -> implement the TODO functions below,
      in order.
    - `GEMINI_API_KEY is not set` -> this needs a free API (Application
      Programming Interface) key; see phase-00-setup/LESSON.md, section 4,
      or add `--local` to use Ollama instead.
    - `Ollama not reachable` (when using `--local`) -> is `ollama serve` (or
      the desktop app) running, and have you run
      `ollama pull llama3.2:3b`? See Phase 07's LESSON.md.
    - HTTP (HyperText Transfer Protocol) 429 / "RESOURCE_EXHAUSTED" from
      Gemini -> free-tier rate limit, not a bug. Wait a minute and re-run,
      or use `--local`. See
      https://ai.google.dev/gemini-api/docs/rate-limits
    - "model not found" / 404 for "gemini-2.5-flash" -> Google rotates
      model names over time. Check the current list at
      https://ai.google.dev/gemini-api/docs/models and update
      GEMINI_MODEL_NAME below.
    - `ModuleNotFoundError` -> run `pip install -r requirements.txt` from
      `phase-08-rag/`.
"""

import argparse
import os
import re
import sys
from pathlib import Path

import chromadb

HERE = Path(__file__).parent
DATA_FILE = HERE / "data" / "knowledge.md"
DB_DIR = HERE / "chroma_db"
COLLECTION_NAME = "knowledge_base"
GEMINI_MODEL_NAME = "gemini-2.5-flash"
OLLAMA_MODEL = "llama3.2:3b"
OLLAMA_BASE_URL = "http://localhost:11434"


def load_or_build_collection():
    """
    Already implemented -- not a TODO. Reuses Exercise 2's chunk-by-section
    logic so this script can run standalone even if you haven't run
    02_vector_store.py yet (and reuses its database if you have).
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


def retrieve(collection, question, k=3):
    """
    TODO 1: Query `collection` for the `k` chunks most similar to `question`.
    Return a list of `(chunk_id, document_text)` tuples, ranked closest
    first.

    Hints:
      - `result = collection.query(query_texts=[question], n_results=k)`
      - `ids = result["ids"][0]`, `docs = result["documents"][0]`
      - `return list(zip(ids, docs))`
    """
    raise NotImplementedError("TODO 1: implement retrieve(collection, question, k)")


def build_prompt(question, retrieved_chunks):
    """
    TODO 2: Build and return a single prompt string that:
      1. Includes each retrieved chunk, labeled with its chunk id, e.g.:
             [chunk_1]
             Full-time employees accrue Paid Time Off ...
      2. Ends with clear instructions: answer ONLY using the information in
         the context above, cite the chunk id(s) used (e.g. "(chunk_1)"),
         and say "I don't know" if the context doesn't contain the answer.
      3. Includes the actual question.

    Rules:
      - `retrieved_chunks` is a list of `(chunk_id, document_text)` tuples,
        exactly what `retrieve()` returns.
      - The exact wording is up to you, but the three pieces above (labeled
        context, grounding instructions, question) must all be present --
        this is the "open-book exam" prompt from LESSON.md section 1.

    Hints:
      - Build the context block with a loop:
        `"\\n\\n".join(f"[{cid}]\\n{text}" for cid, text in retrieved_chunks)`
    """
    raise NotImplementedError("TODO 2: implement build_prompt(question, retrieved_chunks)")


def ask_gemini(client, prompt):
    """
    TODO 3: Call `client.models.generate_content(model=GEMINI_MODEL_NAME,
    contents=prompt)` and return the response's `.text`.
    """
    raise NotImplementedError("TODO 3: implement ask_gemini(client, prompt)")


def ask_ollama(prompt):
    """
    TODO 4: Call `ollama.chat(model=OLLAMA_MODEL, messages=[{"role": "user",
    "content": prompt}])` and return `response["message"]["content"]`.

    Hints:
      - `import ollama` at the top of this function (or move the import to
        the top of the file -- either is fine, it's only used with --local).
    """
    raise NotImplementedError("TODO 4: implement ask_ollama(prompt)")


def _is_rate_limit_error(exc: Exception) -> bool:
    text = str(exc)
    return "429" in text or "RESOURCE_EXHAUSTED" in text


def _is_ollama_running(base_url: str = OLLAMA_BASE_URL, timeout: float = 2.0) -> bool:
    import requests

    try:
        resp = requests.get(f"{base_url}/api/tags", timeout=timeout)
        return resp.status_code == 200
    except requests.exceptions.RequestException:
        return False


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--local", action="store_true",
        help="Use a local Ollama model instead of Gemini (fully offline).",
    )
    args = parser.parse_args()

    # --- Guard: check the chosen backend is actually usable BEFORE doing
    # any retrieval work, so failures are fast and instructions are clear. ---
    if args.local:
        if not _is_ollama_running():
            print(f"Ollama not reachable at {OLLAMA_BASE_URL}\n")
            print("To fix this:")
            print("  1. Install Ollama:   https://ollama.com/download")
            print("  2. Start it:         run the Ollama app, or `ollama serve` in a terminal")
            print(f"  3. Pull the model:   ollama pull {OLLAMA_MODEL}")
            print("\nThen re-run: python 03_rag_pipeline.py --local")
            sys.exit(0)
        ask = ask_ollama
        backend_label = f"Ollama ({OLLAMA_MODEL}, local)"
        client = None
    else:
        gemini_api_key = os.environ.get("GEMINI_API_KEY")
        if not gemini_api_key:
            print("GEMINI_API_KEY is not set.\n")
            print("This exercise needs a free Gemini API key, or use --local for Ollama instead.")
            print("Set it up once (see phase-00-setup/LESSON.md, section 4):")
            print('  1. Get a free key at https://aistudio.google.com')
            print('  2. In PowerShell:  setx GEMINI_API_KEY "your-key-here"')
            print("  3. Close and reopen your terminal, then re-run this script.")
            print("\nOr run with --local to use Ollama instead (see Phase 07).")
            sys.exit(0)

        from google import genai

        client = genai.Client()
        ask = lambda prompt: ask_gemini(client, prompt)  # noqa: E731
        backend_label = f"Gemini ({GEMINI_MODEL_NAME})"

    print(f"=== RAG pipeline self-check (backend: {backend_label}) ===\n")

    try:
        collection = load_or_build_collection()
        print(f"OK loaded collection with {collection.count()} chunks\n")

        question = "How many weeks of paid parental leave does the primary caregiver get, and under what policy number?"

        retrieved = retrieve(collection, question, k=3)
        assert len(retrieved) == 3, f"Expected 3 retrieved chunks, got {len(retrieved)}"
        print(f"Q: {question}")
        print("Retrieved chunks:")
        for cid, text in retrieved:
            print(f"  [{cid}] {text[:70]}...")
        print()

        prompt_with_context = build_prompt(question, retrieved)
        assert question in prompt_with_context, "build_prompt must include the question text"
        assert any(cid in prompt_with_context for cid, _ in retrieved), (
            "build_prompt must include the retrieved chunks' text/ids as labeled context"
        )

        print("--- WITHOUT context (model answers from memory / training data alone) ---")
        no_context_answer = ask(question)
        print(no_context_answer)
        print()

        print("--- WITH retrieved context (grounded RAG answer, should cite a chunk id) ---")
        with_context_answer = ask(prompt_with_context)
        print(with_context_answer)
        print()

        print(
            "Compare the two answers above: the no-context answer is either a\n"
            "hallucinated policy number/name (Meridian Dynamics is invented, so\n"
            "nothing about it was in the model's training data) or a vague hedge,\n"
            "while the with-context answer should state '16 weeks' and 'Policy\n"
            "HR-122', citing chunk_5 -- exactly LESSON.md section 1's open-book-exam idea."
        )

        assert isinstance(with_context_answer, str) and with_context_answer.strip(), (
            "Expected a non-empty with-context answer"
        )
        print("\nAll checks passed!")

    except NotImplementedError:
        raise
    except Exception as exc:  # noqa: BLE001 -- top-level self-check, want to classify any failure
        if _is_rate_limit_error(exc):
            print(
                "\nHit the free tier's rate limit (HTTP 429 / RESOURCE_EXHAUSTED).\n"
                "This is expected on a free key, not a bug -- wait a minute and\n"
                "re-run, or try --local instead.\n"
                "See https://ai.google.dev/gemini-api/docs/rate-limits for current limits."
            )
            sys.exit(0)
        raise
