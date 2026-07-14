# AI Engineer Journey

A self-study curriculum that takes you from "I can code, but I know nothing about AI"
to senior-AI-engineer-ready — one phase at a time, all on free-tier tools.

You're a MERN + Python web developer. You already know HTTP, JSON, and how to ship
software. This repo builds AI skills on top of that foundation: every lesson leans on
web-dev analogies (an LLM API call is just HTTPS + JSON; a vector database is a table
you query by "meaning" instead of an exact match; an agent loop is like a `while` loop
around a `fetch` call).

No paid services are required anywhere in this repo. Cloud LLM exercises use a free
Google Gemini API key (`google-genai` SDK). Everything else either runs locally
(Ollama, scikit-learn, OpenCV) or uses free, open datasets and APIs.

## Start here

New to this repo? Start at [`phase-00-setup/LESSON.md`](phase-00-setup/LESSON.md).

## The journey map

| Phase | Topic | What you build |
|---|---|---|
| [`phase-00-setup`](phase-00-setup/) | Setup & AI landscape | Machine dossier — hardware check, local-model plan, confirmed dev environment |
| [`phase-01-python-for-data`](phase-01-python-for-data/) | Python for Data | Log Analyzer CLI — parses logs, aggregates with pandas, JSON output |
| [`phase-02-data-engineering`](phase-02-data-engineering/) | Data Engineering basics | Weather Warehouse — scheduled ETL pipeline into SQLite |
| [`phase-03-ml-fundamentals`](phase-03-ml-fundamentals/) | ML Fundamentals | Titanic end-to-end — cleaning, feature engineering, model comparison |
| [`phase-04-computer-vision`](phase-04-computer-vision/) | Computer Vision | Watchdog Detector — folder-watching YOLO object detector |
| [`phase-05-how-llms-work`](phase-05-how-llms-work/) | How LLMs Work | The Explainer — a teach-back doc on tokens, embeddings, attention, sampling |
| [`phase-06-llm-apis-gemini`](phase-06-llm-apis-gemini/) | LLM APIs (Gemini) | Terminal Chatbot — streaming, persona, structured output, function calling |
| [`phase-07-local-llms`](phase-07-local-llms/) | Local / Offline LLMs | Offline Assistant — fully-offline CLI chat assistant via Ollama |
| [`phase-08-rag`](phase-08-rag/) | RAG | Chat With Your Documents — cited Q&A over your own files |
| [`phase-09-agents-and-production`](phase-09-agents-and-production/) | Agents & Production | Document Triage Agent — production-hardened tool-using agent |
| [`phase-10-capstone-senior-track`](phase-10-capstone-senior-track/) | Capstone & Senior Track | Capstone project + senior-engineer literacy (evals, security, MLOps) |

## How to use this repo

1. **One phase at a time, in order.** Each phase assumes the skills from the ones
   before it. Open `phase-NN-*/LESSON.md` and read it top to bottom.
2. **Work through the exercises.** Each phase (except the capstone, Phase 10) has an
   `exercises/` folder with numbered starter files. Open each one, read the `# TODO`
   instructions at the top, and fill them in. Run the file — it will tell you (via
   `assert` or printed output) whether you got it right.
3. **Do the mini-project.** Each phase folder has a `PROJECT.md`. Do it only after all
   the exercises in that phase pass — the project is where the skills come together
   into something portfolio-worthy.
4. **Tick the checkbox below** in this README once the project is done, then move to
   the next phase.

## Global setup

You'll do this once, from the repo root, in PowerShell.

Create a virtual environment:

```powershell
python -m venv .venv
```

Activate it (do this every time you open a new terminal to work in this repo):

```powershell
.venv\Scripts\Activate.ps1
```

Each phase has its own `requirements.txt` with only the packages that phase needs.
Install a phase's dependencies right before you start it:

```powershell
pip install -r phase-NN-*\requirements.txt
```

(Replace `phase-NN-*` with the actual phase folder name, e.g. `phase-01-python-for-data`.)

## Progress checklist

- [ ] `phase-00-setup` — Setup & AI landscape
- [ ] `phase-01-python-for-data` — Python for Data
- [ ] `phase-02-data-engineering` — Data Engineering basics
- [ ] `phase-03-ml-fundamentals` — ML Fundamentals
- [ ] `phase-04-computer-vision` — Computer Vision
- [ ] `phase-05-how-llms-work` — How LLMs Work
- [ ] `phase-06-llm-apis-gemini` — LLM APIs (Gemini)
- [ ] `phase-07-local-llms` — Local / Offline LLMs
- [ ] `phase-08-rag` — RAG
- [ ] `phase-09-agents-and-production` — Agents & Production
- [ ] `phase-10-capstone-senior-track` — Capstone & Senior Track

## Rules of the road

- **Don't skip phases.** Later exercises assume earlier concepts without re-explaining
  them. If you're tempted to jump to "the fun part" (Phase 5+), resist — the data and
  ML fundamentals in Phases 1-3 are what separate an AI engineer from someone who can
  only paste API calls.
- **Type the code yourself. Don't paste it.** Typing forces you to notice every line.
  Copy-pasting a working solution feels like progress but teaches you nothing — you'll
  feel the difference the first time you have to debug something similar without a
  reference.
- **Stuck for 20+ minutes? Check the lesson's Resources section.** Every `LESSON.md`
  ends with a curated list of free articles and videos for that exact topic. Read or
  watch the one that matches your specific confusion before searching randomly.

## Glossary

New term you don't recognize? Check [`GLOSSARY.md`](GLOSSARY.md) — a plain-English,
no-fluff dictionary of every AI term used across all 11 phases.
