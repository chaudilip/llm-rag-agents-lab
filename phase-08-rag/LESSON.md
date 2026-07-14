# Phase 08 — RAG (Retrieval-Augmented Generation)

**Prerequisites:** Phase 07 (Local LLMs) · **Est. effort:** 4-5 sessions (~2-3 hours each)

You've already met the two ideas this phase glues together: embeddings (Phase
05 — meaning as coordinates in space) and calling an LLM (Large Language
Model) through an API (Application Programming Interface) (Phase 06, plus
Phase 07's local option). RAG (Retrieval-Augmented Generation) is what you get
when you wire those two things together on purpose: search your own documents
with embeddings, then hand the results to an LLM as context. It is, by a wide
margin, the most common way real companies put an LLM in front of their own
data — more common in production than fine-tuning, and far cheaper.

## What you'll learn

- Why a model answers confidently about things it can't possibly know, and why
  RAG — not fine-tuning — is the fix for "the model doesn't know my data."
- The full RAG pipeline, ingest-time and query-time, as one repeatable shape.
- Chunking: why splitting your documents well matters more than which
  embedding model or vector database you pick.
- What a vector database actually does under the hood, using ChromaDB
  (Chroma Database) as the hands-on example.
- Retrieval quality controls — top-k, similarity thresholds, metadata
  filtering — and why bad retrieval produces confident, well-written garbage.
- How to actually evaluate a RAG system instead of eyeballing a few answers:
  hit-rate on a golden set, faithfulness, and LLM-as-judge.

## 1. The problem RAG solves

An LLM's knowledge is frozen at whatever point its training data was
collected, and it only knows what showed up in that training data — which
never included your company's internal handbook, your product's latest
changelog, or last week's support tickets. Ask it a question about any of
those and, as Phase 05 covered, it doesn't have an "I don't know" reflex by
default: it produces the most *plausible-sounding* continuation, which for
data it's never seen means a confident, fluent, completely made-up answer.
This is a **hallucination**, and it's the single biggest reason "just use an
LLM" projects fail in the real world.

The tempting fix — "fine-tune the model on our documents" — mostly doesn't
work for this problem. Fine-tuning (Phase 05, section 5) teaches a model a
*style* or a *behavior pattern* by showing it many examples; it's a poor
mechanism for injecting exact, precise, individually-retrievable facts, and
it doesn't give you a way to point at *which* document an answer came from.
Fine-tuning also means retraining every time your documents change — hardly
practical for a handbook or knowledge base that updates weekly.

**RAG (Retrieval-Augmented Generation)** takes a completely different
approach: instead of trying to bake facts into the model's weights, you leave
the model as-is and, at question time, *hand it the relevant facts as text*,
right there in the prompt. It's the difference between a closed-book exam
(fine-tuning, or an untouched base model — answer from memory only) and an
**open-book exam** (RAG — the model is smart enough to read a passage and
answer from it, so give it the right passage). You are not upgrading the
model's memory; you're changing what's in front of it when it answers.

## 2. The pipeline: ingest, then query

Every RAG system, regardless of the tools involved, is the same two-phase
shape:

**Ingest time (done once, or whenever documents change):**

```
documents -> chunk -> embed each chunk -> store (vector + text + metadata)
```

**Query time (done every time a user asks something):**

```
question -> embed the question -> retrieve top-k most similar chunks
         -> stuff those chunks into a prompt -> generate an answer, with citations
```

Read that query-time line again: the model never sees your entire document
collection. It sees your question, plus the handful of chunks your retrieval
step decided were most relevant, plus instructions to answer *from those
chunks* and cite which one(s) it used. If retrieval hands the model the wrong
chunks, no amount of prompt cleverness saves the answer — which is why
section 5 (retrieval quality) matters as much as section 6 (evaluation).

If you've built a search feature before, this should feel familiar:
"ingest" is indexing, "query" is search — except instead of matching literal
keywords, you're matching *meaning* (Phase 05's embeddings), and instead of
returning a list of links, you hand the results to an LLM to synthesize into
one answer.

## 3. Chunking — the unglamorous 80% of RAG quality

Before anything can be embedded or stored, a document has to be cut into
**chunks** — smaller pieces short enough to embed meaningfully and to fit
several of them into a prompt at once. This step gets far less attention than
"which embedding model" or "which vector database," but in practice it's
where most RAG quality is won or lost: retrieve the wrong-sized or
wrong-boundaried chunk and the fanciest model in the world can't answer well.

Two chunking sizes fail in opposite ways:

- **Chunks too large** — a chunk that spans several unrelated topics gets a
  "blurry" embedding (an average of several different meanings), so it
  doesn't match *any* specific question well, and even when retrieved, it
  buries the one relevant sentence in a wall of irrelevant text competing for
  the model's attention.
- **Chunks too small** — a chunk that's a sentence fragment loses the
  surrounding context that gave it meaning ("it must begin within 60 days" —
  60 days of *what*?), so it embeds and reads ambiguously even when it's
  exactly the right piece of text.

Exercise 1 has you implement two chunking strategies, so you feel the tradeoff
directly instead of taking it on faith:

- **Fixed-size with overlap** — cut the text every `N` characters, with a
  small overlap between consecutive chunks (e.g. the last 50 characters of
  chunk 1 are repeated as the first 50 of chunk 2). Simple, works on any
  text, but the cut points are arbitrary and can land mid-sentence. The
  overlap exists specifically to reduce the damage from an arbitrary cut —
  if the fact you need got split across a boundary, there's a decent chance
  the overlap still keeps it inside one chunk.
- **Paragraph/semantic chunking** — split on natural boundaries (paragraphs,
  headers, sentences) and merge small ones up to a size cap, so a chunk
  always ends at a meaningful boundary, never mid-thought. This usually
  retrieves better because each chunk is a coherent, self-contained idea —
  which is exactly why Exercise 2 chunks `knowledge.md` by its markdown
  section headers rather than by a fixed character count.

There's no universally "correct" chunk size — it depends on your documents
and your questions — which is exactly why section 6 gives you a way to
*measure* it instead of guessing.

## 4. Vector databases — what ChromaDB actually does

A **vector database** stores each chunk as three things bundled together: the
embedding (a vector — Phase 05's list of numbers representing meaning), the
original text, and any **metadata** (source filename, chunk position, date,
tags — anything you might want to filter or cite by later). At query time, it
takes your question's embedding and returns the stored chunks whose vectors
are closest to it, ranked by similarity — almost always **cosine similarity**,
the same metric Phase 05, section 3 had you implement by hand in numpy.

Think of it like a database index, but instead of an exact-match lookup
("find the row where `id = 42`"), it's a *nearest-neighbor* lookup ("find the
rows whose vector is closest to this one"). **ChromaDB** (the tool this
phase's exercises use) is a lightweight, open-source vector database that
runs embedded in your own Python process — no separate server to stand up,
similar to how SQLite runs in-process instead of needing a hosted database
server. A `PersistentClient` writes its data to a folder on disk, so your
index survives between runs, the same way a SQLite `.db` file does.

ChromaDB is a great tool for learning and for small-to-medium personal
projects, which is exactly this phase's scope. In production, at larger scale
or when you already run a database, teams often reach for **pgvector** (a
vector-search extension for Postgres — good if you already run Postgres and
want one fewer moving part) or a managed service like **Pinecone** or
**Weaviate** (hosted vector databases, no infrastructure to run yourself, at a
cost). The concept is identical everywhere: store vector + text + metadata,
query by similarity. Swapping ChromaDB for pgvector later is a storage-layer
change, not a rethink of the pipeline in section 2.

## 5. Retrieval quality — garbage in, confident garbage out

Retrieval has a few knobs, and getting them wrong produces a very specific
failure mode worth naming: the model doesn't say "I couldn't find anything
relevant" — it takes whatever chunks it was handed, however irrelevant, and
still writes a fluent, confident-sounding answer from them. **Garbage
retrieval doesn't produce an obviously-wrong answer; it produces a
confidently-wrong one**, which is more dangerous because it's harder to
catch.

- **Top-k** — how many chunks to retrieve per question (Exercise 2 and 3 both
  use `k=3`). Too low and you might miss the one chunk with the actual
  answer; too high and you dilute the prompt with irrelevant chunks the
  model has to wade through (and pay for, in tokens).
- **Similarity threshold** — a minimum similarity score below which you
  discard a result entirely, rather than handing the model a "best available"
  chunk that isn't actually relevant. Without a threshold, a vector search
  *always* returns your top-k, even if the closest match is still a bad
  match — there's no built-in "none of these are good enough" signal unless
  you add one yourself.
- **Metadata filtering** — narrowing the search to a subset before (or after)
  the similarity ranking, e.g. "only search chunks where `source =
  handbook.md`" or "only chunks tagged `2026`." This is the vector-search
  equivalent of a `WHERE` clause, and it's how `PROJECT.md`'s stretch goal
  (filter by filename) works.

## 6. Evaluating RAG — measure it, don't eyeball it

"I tried a few questions and the answers looked fine" is not evaluation — it
doesn't tell you whether retrieval is reliable, and it definitely doesn't
survive you changing the chunk size next month. Three concrete techniques,
in increasing order of effort:

- **Retrieval hit-rate** — build a small **golden set**: questions paired
  with the chunk ID (identifier) you already know contains the answer. For each question,
  check whether the correct chunk ID appears anywhere in the top-k retrieved
  results. `hit-rate@3 = (questions where the right chunk was in the top 3) /
  (total questions)`. This measures retrieval *alone*, with no LLM involved —
  cheap, fast, fully automatable, and Exercise 4 has you compute it for real.
- **Faithfulness** — given the context that was actually retrieved, did the
  model's answer *only* use information present in that context, or did it
  add outside claims? This is a different question from "is the answer
  correct" — a faithful answer can still be wrong if the retrieved context
  itself was wrong, and an unfaithful answer can accidentally be right. You
  check this by reading the context and the answer side by side (which is
  exactly what Exercise 4's manual scoring loop has you do).
- **LLM-as-judge** — once you have many question/answer pairs and manual
  scoring becomes too slow, you can ask a *second* LLM call to grade the
  first one's answer against the retrieved context (e.g. "rate faithfulness
  1-5, and explain why"). This scales far better than a human reading every
  answer, but it's only a proxy for human judgment, not a replacement for
  spot-checking it — introduced here as a concept; Exercise 4 uses the human
  version.

## Exercises

Work through `exercises/` in order. Each file tells you what to do at the top.

- `01_chunking.py` — implement `chunk_fixed` (fixed-size with overlap) and
  `chunk_paragraphs` (merge-up-to-a-cap), with fully deterministic asserts on
  a fixed sample string, then run both on `data/knowledge.md` and eyeball how
  differently they cut the same document.
- `02_vector_store.py` — stand up a ChromaDB `PersistentClient`, chunk and
  store `knowledge.md` by its section headers, run three test queries, and
  assert a known question retrieves its known chunk.
- `03_rag_pipeline.py` — a full retrieve-then-generate pipeline against
  Gemini (`gemini-2.5-flash` — model names rotate over time; check
  https://ai.google.dev/gemini-api/docs/models for current ones) or, with
  `--local`, Ollama; includes a side-by-side demo of the same question
  answered with and without retrieved context, so you watch hallucination
  turn into a grounded, cited answer.
- `04_rag_eval.py` — 8 golden question/chunk-ID pairs; compute retrieval
  hit-rate@3, then a manual spot-check loop that scores answer quality 1-5
  into `eval_results.csv` (CSV, Comma-Separated Values — a plain-text
  spreadsheet format).

## Mini-project

See `PROJECT.md`. Do it only after all exercises pass.

## Resources

### Must (do these)
- [ChromaDB — Getting Started](https://docs.trychroma.com/getting-started) —
  official docs for the exact vector database section 4 and every exercise
  here uses.
- [Anthropic — "Contextual Retrieval"](https://www.anthropic.com/news/contextual-retrieval) —
  a readable, modern look at where RAG quality actually comes from beyond the
  basics in section 3 — read this once the exercises are working, not before.
- [Jay Alammar — "The Illustrated Word2vec"](https://jalammar.github.io/illustrated-word2vec/) —
  deepens the embeddings intuition from Phase 05 that section 4's vector
  search leans on directly.

### Optional (go deeper)
- [Greg Kamradt — "Five Levels of Text Splitting"](https://www.youtube.com/watch?v=8OJC21T2SL4) —
  a full deep-dive into chunking strategies beyond section 3's two, if you
  want to go further than this phase requires.
- [Hugging Face — MTEB Leaderboard](https://huggingface.co/spaces/mteb/leaderboard) —
  Massive Text Embedding Benchmark; how embedding models actually get
  compared against each other, useful context for picking one beyond
  ChromaDB's bundled default.

## Done when…

- [ ] `python -m py_compile` succeeds on all four files in `exercises/`.
- [ ] All four exercises print `All checks passed!` when you run them (the
      Gemini/Ollama-dependent parts of Exercise 3 may instead print setup
      instructions and exit cleanly if you have neither configured yet).
- [ ] You can explain why fine-tuning is a poor fix for "the model doesn't
      know my documents," and why RAG is, in one or two sentences.
- [ ] You can explain, without notes, all four steps of the query-time
      pipeline in section 2, in order.
- [ ] You can point to a concrete example (yours or one from this lesson) of
      a chunk that's too big or too small, and say why it would retrieve
      poorly.
- [ ] You've watched Exercise 3's with-context vs. without-context demo and
      can describe, in your own words, what changed and why.
- [ ] You can state your own RAG system's hit-rate@3 from Exercise 4 and
      explain what that number does and doesn't tell you.
- [ ] `PROJECT.md`'s "Chat with your documents" project is done and meets its
      acceptance criteria.
