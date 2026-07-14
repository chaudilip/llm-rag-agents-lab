# Ideas Backlog

Random ideas worth revisiting later — not commitments, just a scratchpad.

- Could we cache embeddings across runs instead of recomputing them every
  time? Would speed up the RAG (Retrieval-Augmented Generation) exercises a
  lot.
- A "dark mode" toggle for the internal admin tool — low effort, people keep
  asking for it.
- Look into whether a queue worker (instead of a cron job) would simplify
  the nightly report generation.
- Maybe write a small CLI (Command-Line Interface) that scaffolds a new
  phase folder from a template, since we keep doing it by hand.
- Revisit whether SQLite is enough for the local cache or if we actually
  need something heavier.
