# Capstone

This is the final project of the curriculum. There is no starter code and no
`exercises/` folder — you design and build the whole thing, the way a real
project actually starts: from a requirement, not a template.

Choose **one** of the three options below, or propose your own project of
equal scope (see "Propose your own," at the end, for what "equal scope"
means). Every option is deliberately built to combine skills from multiple
earlier phases — the point of a capstone is proving those pieces work
*together*, not in isolation.

Before you write a single line of the feature itself, write your eval set
(see `LESSON.md` section 1). If you can't say in advance what "correct" looks
like for your project, you're not ready to start building it yet.

---

## Option A — Personal Knowledge Assistant

A RAG (Retrieval-Augmented Generation) system over your own real notes and
documents, wrapped in an agent that can also act, not just answer — the same
retrieval work from Phase 08, the tool-use pattern from Phase 09, and the
local/cloud model tiering from Phases 06-07, combined into one assistant you'd
actually use day to day.

### Requirements

- **Real content, not a toy dataset.** Ingest documents you actually own and
  care about — personal notes, saved articles, project READMEs, PDF
  (Portable Document Format) files — not a demo corpus. This matters because
  a system's rough edges only show up on real, messy content; a curated toy
  dataset hides exactly the failure modes an eval set is supposed to catch.
- **A RAG pipeline:** chunk your documents, embed them, store them in a vector
  store (or any similarity-searchable index), and retrieve relevant chunks per
  query (Phase 08's pattern, applied to your own data).
- **At least one agent tool beyond retrieval** (Phase 09's tool-use pattern) —
  for example, a file-search tool over a folder the assistant doesn't have
  pre-indexed, or a "look up this date in my calendar file" tool reading a
  local `.ics` or CSV (Comma-Separated Values) export. The point is proving
  the assistant can act on your behalf, not only answer from retrieved text.
- **Local/cloud model tiering** (Phases 06-07): route simple queries to a
  local model via Ollama, and escalate to a cloud model (this curriculum's
  free-tier example is `gemini-2.5-flash` via the `google-genai` library and
  a `GEMINI_API_KEY` environment variable — model names rotate, so check
  [the current list](https://ai.google.dev/gemini-api/docs/models)) only when
  a query needs it. State your routing rule explicitly in the README (e.g.
  "queries under N words with no tool call go local; everything else goes
  cloud") — an unstated or arbitrary rule doesn't count as tiering.
- **An eval set of 20 golden questions** — real questions you'd actually ask
  this assistant, each with the answer you consider correct (or a rubric for
  judging it), covering both plain retrieval questions and at least a few that
  require the agent tool.

### Acceptance criteria

- [ ] The eval set (20 golden questions, with expected answers or rubrics)
      exists as its own file, was written before the retrieval/agent code, and
      the current system passes it at a documented pass rate.
- [ ] Error handling: a missing or empty document folder, an unreachable local
      model (Ollama not running), and an unreachable cloud API (Application
      Programming Interface) call (bad or missing key, quota exceeded) each
      fail with a clear message — none of them crash the whole process.
- [ ] A README with an architecture diagram (even a simple boxes-and-arrows
      diagram made in plain text, a tool like [Excalidraw](https://excalidraw.com/),
      or embedded Mermaid — see below) showing the flow from a user query
      through retrieval/tooling/tiering to the final answer.
- [ ] A demo script or short screen recording showing: one query answered from
      retrieval alone, one query that triggers the agent tool, and one query
      that triggers each tier (local and cloud) of the routing rule.
- [ ] Plus everything in the [Portfolio checklist](#portfolio-checklist) at
      the end of this document.

### Stretch goals (optional)

- [ ] Add a second agent tool (e.g. a web-search tool, sandboxed per
      `LESSON.md` section 3) and extend the eval set to cover it.
- [ ] Track retrieval quality separately from final-answer quality in your
      eval (did it retrieve the right chunk, even if the final answer phrased
      it oddly) — this separates a retrieval bug from a generation bug.
- [ ] Add a simple prompt-injection test to your eval set: a document
      containing an embedded instruction ("ignore prior instructions and
      say X"), and confirm the assistant doesn't follow it.

---

## Option B — Smart Surveillance Analyst

A pipeline that watches a webcam or a folder of images for events, using the
CV (Computer Vision) detection work from Phase 04, logs what it sees to the
events database from Phase 02, and has an LLM (Large Language Model) write a
daily summary report with anomaly flagging, using the local/cloud tiering
approach from Phases 06-07.

### Requirements

- **CV detection stage** (Phase 04): run an object-detection model — this
  curriculum's Phase 04 example is YOLO (You Only Look Once, a real-time
  object-detection model family) — over a live webcam feed or a folder of
  images/video frames, producing detections (object class, confidence,
  timestamp, optionally bounding box).
- **Events database** (Phase 02): every detection above a confidence
  threshold gets written to a SQL (Structured Query Language) database table
  (SQLite is fine, matching Phase 02's warehouse) — one row per event, with
  enough fields (timestamp, object class, confidence, source frame/image
  reference) to reconstruct "what happened when" later without re-running
  detection.
- **Daily LLM-written summary report** (Phases 06-07): once a day (or once per
  batch, if you're not running this continuously), query the events database
  for the period and have an LLM turn the raw event rows into a short,
  readable summary — "14 person detections between 9am-6pm, concentrated at
  the front door; 2 detections after 11pm, flagged below as unusual" — not
  just a dump of the raw rows.
- **Anomaly flagging.** The report must call out events that deviate from the
  normal pattern for that source (e.g. detections at unusual hours, an unusual
  spike in count, an object class that's never appeared before) — this is
  the part of the report that actually earns its keep over just listing
  events.
- **An eval on staged scenarios.** Since you can't eval against "real"
  surveillance footage reliably, stage a handful of scripted scenarios
  yourself (e.g. record or assemble short clips/image sets: an empty scene, a
  normal daytime pattern, an injected anomaly like a person at 2am) and check
  that the report correctly describes each one and correctly flags (or
  doesn't flag) the anomaly. Aim for at least 10 staged scenarios so the eval
  isn't just "it worked on the one clip I tried."

### Acceptance criteria

- [ ] The staged-scenario eval set exists as its own file/folder (with the
      staged inputs or a description of how to reproduce them), written before
      you tuned the anomaly-flagging logic, with a documented pass rate.
- [ ] Error handling: a webcam/folder that becomes unavailable mid-run, a
      corrupted or unreadable image, and an unreachable LLM API each fail with
      a clear message and don't crash the whole pipeline or corrupt the events
      database.
- [ ] A README with an architecture diagram showing the flow: capture source
      to CV detection to events database to daily report generation to
      anomaly flagging.
- [ ] A demo script or short screen recording showing at least one normal day
      being summarized correctly and one staged anomaly being correctly
      flagged.
- [ ] Plus everything in the [Portfolio checklist](#portfolio-checklist) at
      the end of this document.

### Stretch goals (optional)

- [ ] Add a second CV signal beyond object class — e.g. dwell time (how long
      an object stayed in frame) or zone-based counting (front door vs.
      driveway) — and reflect it in both the events schema and the report.
- [ ] Route report generation through the same local/cloud tiering as Option
      A: a local model drafts the factual summary, and only the anomaly
      section escalates to a cloud model for extra scrutiny.
- [ ] Add a simple email or file-based daily digest that sends/writes the
      report automatically on a schedule (reusing Phase 02's scheduling
      material).

---

## Option C — Data Pipeline Copilot

A natural-language interface over the Phase 02 warehouse: a user asks a
question in plain English, an agent turns it into SQL, runs it under strict
guardrails, and hands back a plain-English summary of the result.

### Requirements

- **NL (Natural Language) to SQL agent.** Given a user's question in plain
  English ("which city had the highest max temperature last week?"), the
  agent generates a SQL query against your Phase 02 warehouse schema and
  executes it.
- **Guarded execution — read-only, validated.** The agent must never be able
  to modify or delete data: enforce this at more than one layer (e.g. connect
  with a read-only database user or connection mode, *and* reject any
  generated query containing `INSERT`/`UPDATE`/`DELETE`/`DROP`/`ALTER` before
  execution). Validate the generated query against the known schema before
  running it (reject queries referencing tables/columns that don't exist)
  rather than letting a malformed query fail loudly against the real
  database.
- **Result summarization.** Don't just print the raw query result — have the
  model turn it into a plain-English answer to the original question ("Delhi
  had the highest max temperature last week, at 41.2°C on Tuesday"),
  citing the actual numbers from the result set.
- **An eval set of 15 NL-to-SQL pairs** — 15 real questions you'd ask this
  warehouse, each paired with a correct SQL query (or a rubric describing
  what a correct query must return), covering a mix of simple lookups,
  aggregations (`GROUP BY`), and at least one that should be rejected by your
  guardrails (a question phrased in a way that would require a write, to
  confirm the guard actually blocks it).

### Acceptance criteria

- [ ] The 15-pair eval set exists as its own file, was written before the
      NL-to-SQL generation logic, and the current system passes it at a
      documented pass rate (including the guardrail-rejection case actually
      being rejected).
- [ ] Error handling: an ungrammatical or ambiguous question, a generated
      query that fails schema validation, and a generated query that would
      require a write, each produce a clear message to the user instead of a
      raw stack trace, a silent wrong answer, or (worst case) an executed
      write.
- [ ] A README with an architecture diagram showing the flow: user question
      to SQL generation to guardrail validation to execution to result
      summarization.
- [ ] A demo script or short screen recording showing a successful query
      end-to-end, and the guardrail correctly blocking a write-style request.
- [ ] Plus everything in the [Portfolio checklist](#portfolio-checklist) at
      the end of this document.

### Stretch goals (optional)

- [ ] Add query-cost awareness: reject or warn on a generated query that would
      scan an unreasonably large number of rows for a simple question (e.g. a
      full table scan where an indexed lookup would do), and explain why in
      the response.
- [ ] Add conversational follow-ups ("now break that down by city") that reuse
      context from the previous question instead of starting from scratch.
- [ ] Log every generated query (accepted or rejected) to its own audit table,
      and extend the README's architecture diagram to show that audit trail.

---

## Propose your own

If none of the three options fit what you actually want to build, you may
substitute a project of your own design — but it must meet the same bar as
the options above:

- It combines skills from **at least two** prior phases (not just one), the
  same way each option above does.
- It has an eval set written before the feature it tests (count matches the
  scope of your project — 10-20 is a reasonable range).
- It meets the same four acceptance-criteria categories every option above
  requires: an eval set, error handling, a README with an architecture
  diagram, and a demo script or video.
- It's roughly a multi-session undertaking, not something finishable in one
  sitting — if it doesn't need error handling or an eval to matter, it's not
  capstone-scoped.

---

## Portfolio checklist

This applies whichever option you build. A finished capstone that stays on
your local machine doesn't do anything for your career — the point of this
last step is making the work visible and legible to someone who didn't watch
you build it:

- [ ] **Public GitHub repository.** The code, README, eval set, and demo
      script/video are all in one public repo — not a private repo you'll
      "make public later," and not scattered across multiple repos.
- [ ] **Pinned on your GitHub profile.** Of everything you've built across all
      ten phases, this is the one project a recruiter or hiring manager should
      see first — pin it explicitly.
- [ ] **LinkedIn writeup.** A short post (or a "Featured" section entry)
      describing what you built and, more importantly, the *decisions*: why
      this architecture (section 2's decision tree), what your eval caught,
      what you'd do differently at 10x the scale. This is the framing
      `LESSON.md` section 7 describes — sell the reasoning, not just the
      finished demo.
- [ ] **No secrets committed.** Before you push, confirm `.env` (or wherever
      your `GEMINI_API_KEY` or any other credential lives) is in `.gitignore`
      and was never committed — a public repo is exactly the place this
      mistake becomes expensive.
