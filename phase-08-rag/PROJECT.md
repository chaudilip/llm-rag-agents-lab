# Mini-project: Chat with your documents

Do this after all four exercises in `exercises/` print `All checks passed!`.

## What you're building

A command-line RAG (Retrieval-Augmented Generation) tool that answers
questions about a folder of your **own real files** — PDFs (Portable
Document Format files), markdown notes, whatever you actually have lying
around (lecture notes, a resume, project READMEs, a manual). Unlike the
exercises, which all run against the invented
`knowledge.md` handbook, this project runs against documents *you* choose, so
retrieval quality and citations mean something real to you.

Build it as its own folder, `phase-08-rag/project/`, with (at least) two
scripts:

- **`ingest.py`** — walks a folder of source documents, extracts text (using
  `pypdf` — a library for reading text out of PDF files — for PDFs, and
  plain reads for markdown/text files), chunks it (reuse
  or adapt Exercise 1/2's chunking), embeds each chunk, and stores it in a
  ChromaDB (Chroma Database) collection. It must be **re-runnable**: running
  it again on the same folder should not create duplicate chunks. Do this by
  computing a content hash (e.g. `hashlib.sha256` of the chunk's text) and
  using it as (or as part of) the chunk's ID (identifier), then using ChromaDB's `upsert`
  (insert-or-update) instead of `add` — an unchanged chunk gets the same
  hash and is safely overwritten with itself; a changed chunk gets a new
  hash and old orphaned entries can be detected by comparing ID sets.
- **`chat.py`** — a CLI (Command-Line Interface) question/answer loop against
  that collection: embed the question, retrieve top-k chunks, build a prompt
  (reuse Exercise 3's "answer only from context, cite chunk IDs, say 'I don't
  know' otherwise" pattern), send it to Gemini or, with a `--local` flag, to
  Ollama, and print the answer **with its source citation** — which file and
  which chunk the answer came from, not just a bare chunk ID.

## Step 1: Pick your documents

Choose a real folder of files you actually care about — 3 to 10 documents is
plenty to start (more is fine once it works). Mixed PDFs and markdown is
encouraged, since it forces `ingest.py` to handle both extraction paths. Put
them in `phase-08-rag/project/source_docs/` (a new folder you create). Do
**not** commit large source documents to git if they're not yours to share —
this repo's `.gitignore` already excludes common data folders; add your
`source_docs/` there too if needed.

## Step 2: Build `ingest.py`

Requirements:

- Walk `source_docs/` for `.pdf` and `.md`/`.txt` files.
- Extract text: `pypdf.PdfReader(path).pages[i].extract_text()` for PDFs,
  plain `Path(path).read_text()` for markdown/text.
- Chunk each document's text (semantic/paragraph chunking, per `LESSON.md`
  section 3, is a better default here than fixed-size — real documents have
  real paragraph and heading structure worth respecting).
- For each chunk, compute `chunk_id = hashlib.sha256(chunk_text.encode()).hexdigest()[:16]`
  and store metadata including at least: `source_file` (the original
  filename), `chunk_index` (position within that file), and the hash itself.
- `upsert` (not `add`) every chunk into a ChromaDB `PersistentClient`
  collection, so re-running `ingest.py` after editing a source file updates
  only the chunks that actually changed.
- Print a summary when done: files processed, chunks created/updated, total
  chunks now in the collection.

## Step 3: Build `chat.py`

Requirements:

- A loop: prompt the user for a question, retrieve top-k (k=3 to 5) chunks,
  build the grounded prompt template, call the model, print the answer.
- Every answer must show its source: at minimum, the filename(s) and chunk
  index/indices the answer drew from — e.g. `[Source: handbook.pdf, chunk 4]`
  — so you can verify the citation by opening that file yourself.
- Support `--local` to route generation through Ollama instead of Gemini,
  exactly like Exercise 3, with the same "If this fails" guard behavior (no
  key / no Ollama running -> clear instructions, exit cleanly, no crash).
- Handle the "nothing relevant found" case explicitly — if no retrieved chunk
  clears a reasonable similarity bar, say so instead of forcing an answer from
  weak matches (see `LESSON.md` section 5).

## Step 4: Try it for real

Ask it at least 10 real questions about your own documents. For each one,
open the source file yourself and check: was the citation actually correct?
Did the answer actually come from the cited chunk, or did the model add
something from outside the context? Keep informal notes — this is the same
faithfulness check from `LESSON.md` section 6, just done on your own data
instead of the invented handbook.

## Acceptance criteria

- [ ] `ingest.py` processes both PDF and markdown/text files from
      `source_docs/` and stores chunks with metadata (source file, chunk
      index, content hash) in a ChromaDB `PersistentClient` collection.
- [ ] Running `ingest.py` a second time on unchanged files does not create
      duplicate chunks (verify by checking the collection's total chunk count
      stays the same across two consecutive runs).
- [ ] `chat.py` answers questions with retrieved context and prints a source
      citation (filename + chunk index) for every answer.
- [ ] `chat.py` supports `--local` and falls back gracefully (clear message,
      exit code 0, no traceback) if Ollama isn't running.
- [ ] You've asked at least 10 real questions against your own documents and
      manually verified the citations were accurate for each one.
- [ ] The tool demonstrably says "I don't know" (or equivalent) rather than
      guessing, for at least one question you deliberately asked that your
      documents don't cover.

## Stretch goals (optional)

- [ ] **Metadata filtering.** Add a `--file <filename>` flag to `chat.py`
      that restricts retrieval to chunks from one specific source file, using
      ChromaDB's `where` metadata filter (`LESSON.md` section 5).
- [ ] **A simple web UI (User Interface).** You already know the MERN
      (MongoDB, Express, React, Node.js) stack — build a small Flask backend
      exposing `chat.py`'s logic as an endpoint, with a minimal React front
      end for asking questions and displaying answers with citations. (If
      you'd rather not stand up a separate React app, `gradio` — a Python
      library that builds a simple web UI from a few lines of code — is a
      much faster alternative worth trying here.)
- [ ] **Streaming answers.** Stream the model's response token-by-token to
      the terminal instead of waiting for the full answer (both Gemini's and
      Ollama's SDKs, Software Development Kits, support streaming — you used
      this in Phase 06/07).
