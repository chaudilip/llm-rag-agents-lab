# AI Engineer Journey — Curriculum Design

**Date:** 2026-07-14
**Learner:** MERN + Python developer, new to AI. Goal: senior AI engineer readiness.
**Constraints:** Free-tier only (Gemini API keys available, no paid services). Wants local/offline LLMs, image detection, data handling/engineering, ML basics, RAG, deep LLM understanding.
**Pacing:** Milestone-based, no calendar dates.

## Goal

A self-contained learning repo at `D:\Dilip\ai-learning` that takes the learner from
"can code, knows nothing about AI" to "senior-AI-engineer ready" through 11 sequential
phases, each with a lesson, hands-on exercises, and a portfolio mini-project.

## Repo Structure

```
ai-learning/
├── README.md                          journey map, progress checklist, how to use the repo
├── GLOSSARY.md                        plain-English AI dictionary
├── docs/superpowers/specs/            this design doc
├── phase-00-setup/
├── phase-01-python-for-data/
├── phase-02-data-engineering/
├── phase-03-ml-fundamentals/
├── phase-04-computer-vision/
├── phase-05-how-llms-work/
├── phase-06-llm-apis-gemini/
├── phase-07-local-llms/
├── phase-08-rag/
├── phase-09-agents-and-production/
└── phase-10-capstone-senior-track/
```

## Per-Phase Contents

Every `phase-NN-*/` folder contains:

- **`LESSON.md`** — concepts explained from scratch for a web developer new to AI;
  curated free resources (articles, videos, docs) with a one-line "why watch/read this"
  per link; a "Done when…" checklist.
- **`exercises/`** — numbered starter Python files (`01_*.py`, `02_*.py`, …) with
  `# TODO` blocks the learner completes, ordered easy → hard. Each has a self-check
  (asserts or expected-output comments) so correctness is verifiable without help.
- **`PROJECT.md`** — a mini-project spec (requirements, acceptance criteria, stretch
  goals) that proves phase mastery and doubles as a portfolio piece.

Exception: `phase-10` has `LESSON.md` (senior-track topics) and `CAPSTONE.md` instead
of exercises.

## Phase Outline

| Phase | Topic | Core skills |
|---|---|---|
| 00 | Setup & AI landscape | Env setup (venv, pip), hardware check, map of the AI field, how to use this repo |
| 01 | Python for Data | Scripting, pathlib/files, CSV/JSON, requests/APIs, pandas basics |
| 02 | Data Engineering basics | SQL/SQLite, data cleaning, building ETL pipelines, scheduling |
| 03 | ML Fundamentals | Train/test split, scikit-learn, regression/classification, overfitting, metrics |
| 04 | Computer Vision | OpenCV basics, image processing, detection with pretrained YOLO (ultralytics) |
| 05 | How LLMs Work | Tokens, embeddings, attention/transformers, temperature, context windows |
| 06 | LLM APIs (Gemini) | API keys & security, google-genai SDK, prompting, structured output, function calling |
| 07 | Local/Offline LLMs | Ollama, model sizes & quantization (GGUF), hardware fit, local API usage |
| 08 | RAG | Embeddings in practice, chunking, vector DBs (ChromaDB), retrieval, evaluation |
| 09 | Agents & Production | Tool use/agents, LangChain/LangGraph overview, error handling, cost/latency, deployment |
| 10 | Capstone & Senior Track | Capstone project; evals, AI system design, prompt security, fine-tuning overview, MLOps |

## Key Decisions

- **Free-tier only:** all cloud exercises use the learner's free Gemini API keys via the
  `google-genai` Python SDK. Local work uses Ollama with models sized to the learner's
  hardware (documented in Phase 0 after a hardware check).
- **Linear path:** phases must be done in order; each `LESSON.md` states its prerequisites.
- **Offline-first exercises** where feasible; network-dependent exercises are marked.
- **Python 3.13** is the target runtime (confirmed installed). Node/MERN knowledge is
  leveraged in analogies but not required by exercises.
- **Progress tracking:** README has a per-phase checkbox list the learner ticks off.

## Error Handling / Robustness of Materials

- Every exercise that calls an external service (Gemini, Ollama) includes a "if this
  fails" troubleshooting note (quota, key not set, ollama not running).
- API keys are read from environment variables only; `.gitignore` blocks `.env`.

## Testing / Verification

- Exercise self-checks: asserts or expected output in comments.
- Each phase's "Done when…" checklist defines milestone completion.
- Starter files must run (with TODOs raising `NotImplementedError` or printing guidance)
  so the learner never faces a syntax-broken starter.

## Out of Scope

- Paid APIs (OpenAI, Anthropic paid tiers), cloud infra costing money (AWS/GCP beyond free tiers).
- Deep-learning-from-scratch math track (linked as optional resources only).
- Training large models; fine-tuning is covered conceptually with a small optional lab.
