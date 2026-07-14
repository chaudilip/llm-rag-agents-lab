# Phase 00 — Setup & AI landscape

**Prerequisites:** None — this is the first phase. · **Est. effort:** 1 session (~2-3 hours, including account signups and installs)

## What you'll learn

- Where "AI", "machine learning (ML)", "deep learning", and "generative AI / LLMs (large language models)" sit relative to each other, and where the "AI engineer" role sits versus data engineer and ML engineer/researcher.
- Why this repo's 11 phases are ordered the way they are, and what each one hands you.
- How to set up this repo's Python tooling: a virtual environment, `pip`, VS Code, and the git basics you'll use every phase.
- How to get a free Google Gemini API key and store it safely as an environment variable — never in code.
- How to install Ollama (a tool for running LLMs locally) so it's ready when Phase 7 needs it.

## 1. The AI landscape map

"AI" gets used for everything from spreadsheet autocomplete to chatbots, so first, the nesting:

```
Artificial Intelligence (AI)
└─ Machine Learning (ML)          — systems that learn patterns from data instead of hand-written rules
   └─ Deep Learning               — ML using neural networks with many layers
      └─ Generative AI / LLMs    — deep learning models that generate new content (text, images, code);
                                    LLMs (Large Language Models) generate text/code specifically
```

Each ring is a subset of the one around it. Every LLM is deep learning, every deep learning system is ML, every ML system is AI — but not every AI system is an LLM. A rule-based chess engine or a hand-coded spam filter with `if/else` rules is "AI" in the broad sense but has no ML in it at all.

This repo lives mostly in the two inner rings (ML fundamentals in Phases 1-3, then generative AI / LLMs from Phase 5 onward), because that's where the "AI engineer" role operates.

**Where does "AI engineer" sit?** Three related roles get confused constantly:

- **Data engineer** — builds the pipelines that move and clean data (think: ETL — Extract, Transform, Load — jobs, warehouses, schemas). You touch this in Phase 2.
- **ML engineer / ML researcher** — builds and trains models from scratch (chooses architectures, tunes hyperparameters, runs training loops). You get a taste of this in Phase 3-4, but it's not this repo's main destination.
- **AI engineer** — builds products **with** already-trained models (mostly LLMs) via APIs and local runtimes: prompting, retrieval, tool/function calling, agents, evals, and production hardening. This is the role this repo is training you for, and it's the fastest-growing of the three because it needs API-and-product skills (which you already have as a web developer) more than it needs deep ML math.

Web-dev analogy: an ML researcher is like someone who writes a new database engine from scratch; an AI engineer is like someone who builds a great product on top of Postgres. You're training to be the second kind — and this repo assumes you already know how to "use a database," you're learning to use models the same way.

## 2. The journey ahead

Here's the full map (also in the repo root [`README.md`](../README.md)):

| Phase | Gives you |
|---|---|
| 00 — Setup | Working dev environment, free API key, Ollama installed |
| 01 — Python for Data | Comfort wrangling data in Python (pandas) — the raw material every later phase needs |
| 02 — Data Engineering | How to build a small, scheduled pipeline (ETL) — most AI systems sit on top of a data pipeline |
| 03 — ML Fundamentals | How models actually learn, so LLMs stop feeling like magic |
| 04 — Computer Vision | A second, visual data modality — most AI engineers touch this at least once |
| 05 — How LLMs Work | Tokens, embeddings, attention, sampling — the internals behind every LLM API call |
| 06 — LLM APIs (Gemini) | Calling a hosted LLM well: streaming, structured output, function calling |
| 07 — Local/Offline LLMs | Running models with no internet, no API key, no cost — via Ollama |
| 08 — RAG (Retrieval-Augmented Generation) | Answering questions from *your* documents instead of the model's training data |
| 09 — Agents & Production | LLMs that use tools in a loop, hardened for real users |
| 10 — Capstone & Senior Track | A portfolio project plus senior-level literacy (evals, security, MLOps) |

**Why this order?** Phases 1-4 build the data/ML foundation most bootcamp-style "just call an API" tutorials skip — and skipping it is exactly what caps someone's career at "prompt engineer" instead of "AI engineer." You can't reason about hallucination, evals, or fine-tuning if you've never trained anything or cleaned a messy dataset. Phases 5-7 build up from how LLMs work internally to calling them (hosted, then local). Phases 8-9 combine those skills into the two things real AI products are made of: retrieval and agents. Phase 10 forces you to build something end-to-end and to speak the vocabulary a senior AI engineer is expected to know, even in areas you won't master immediately.

## 3. Tooling setup

You already did the repo-wide setup in the root `README.md` — this section is a checkpoint plus the git basics you'll use in every phase.

**Virtual environment (venv)** — Python's equivalent of a project-local `node_modules`: it keeps this repo's packages separate from every other Python project on your machine. From the repo root, in PowerShell:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

Your prompt should now start with `(.venv)`. Do the `Activate.ps1` step every time you open a new terminal to work in this repo — it doesn't persist across terminal sessions the way `nvm use` might feel like it does.

**pip** is Python's `npm`: `pip install -r requirements.txt` reads a phase's dependency list the same way `npm install` reads `package.json`. Phase 00 needs nothing (see `requirements.txt` — stdlib only), so there's nothing to install yet.

**VS Code + Python extension** — if you don't have it already, install the official "Python" extension (publisher: Microsoft, extension ID `ms-python.python`) from the Extensions panel (`Ctrl+Shift+X`). It gives you IntelliSense, a "Run Python File" button, and a status-bar interpreter picker — point that picker at `.venv` so VS Code uses the same environment as your terminal.

**Git basics for this repo** — you'll use a small, repeating loop every phase:

```powershell
git status                 # see what changed
git add <files>            # stage specific files (avoid `git add .` until you trust what's in it)
git commit -m "message"    # commit with a clear message
```

Commit at natural checkpoints (e.g. "exercises passing", "mini-project done") rather than one giant commit per phase — it gives you a readable history to look back on later.

## 4. Getting your free Gemini API key

Phase 6 onward uses Google's Gemini models via a free-tier API key — no credit card, no paid plan. Get it now so it's ready when you need it.

1. Go to **[Google AI Studio](https://aistudio.google.com)** and sign in with a Google account.
2. Click **"Get API key"** and create a new key (it can attach to a fresh, free Google Cloud project — you don't need to configure billing).
3. Copy the key. You will **not** paste it into any file in this repo.

**Store it as an environment variable, never in code.** On Windows, `setx` sets a variable permanently for your user account (future terminals will see it — the *current* terminal window needs to be closed and reopened first):

```powershell
setx GEMINI_API_KEY "paste-your-key-here"
```

Open a **new** PowerShell window, then confirm it's visible:

```powershell
echo $env:GEMINI_API_KEY
```

Why never hardcode it: a key committed to git history is compromised forever, even if you delete it in a later commit — anyone with repo access (or a public GitHub fork) can read the old commit. This repo's `.gitignore` also blocks `.env` files as a second layer of protection. Exercise `01_env_check.py` checks that the variable is set (it prints only `SET` / `NOT SET`, never the value — get in the habit of never printing secrets, even to your own terminal, in case of shared screens or logs).

A note on model names: this repo uses `gemini-2.5-flash` as its running example model in later phases. Google renames/retires model versions over time — if a name in this repo stops working, check [the current model list](https://ai.google.dev/gemini-api/docs/models) for its replacement.

## 5. Installing Ollama (for later)

[Ollama](https://ollama.com/download) is a tool that downloads, runs, and serves open-weight LLMs entirely on your own machine — no API key, no internet required once a model is downloaded, no per-token cost. Web-dev analogy: it's like running a local dev server, except the "app" it serves is a language model, and `ollama pull <model>` is your `npm install` for model weights.

**Install it now; don't pull any models yet** — you'll do that as part of Phase 7, once you know which model sizes fit your machine. Installing early just means one less setup step blocking you later.

Since this repo may run on different machines over time, `02_hardware_check.py` in this phase's exercises checks the actual hardware in front of you (RAM, CPU, GPU, free disk) and recommends model sizes to try in Phase 7. For reference, the machine this repo was designed against is a Windows 11 laptop with an Intel 6-core/12-thread CPU (8th-gen i7 class), Intel UHD 630 **integrated** graphics (no discrete GPU), 32GB RAM, and 157GB free disk. That means **local inference runs entirely on the CPU** — there's no GPU to offload onto. In practice: 3-4B-parameter models feel snappy, 8B models are workable, and 14B models are slow but usable for one-off questions. If your machine differs, the exercise will tell you where you land.

## Exercises

Work through `exercises/` in order. Each file tells you what to do at the top.

- `01_env_check.py` — confirms your Python version is new enough and checks (without printing) whether `GEMINI_API_KEY` is set.
- `02_hardware_check.py` — reads your machine's RAM/CPU/GPU/disk and recommends which local model sizes to try later.

## Mini-project

See `PROJECT.md`. Do it only after all exercises pass.

## Resources

### Must (do these)
- [Google AI Studio quickstart — get your key](https://ai.google.dev/gemini-api/docs/api-key) — the official, safe way to create and manage a free Gemini API key.
- [Ollama download page](https://ollama.com/download) — install it now; you'll pull models with it in Phase 7.
- [Andrej Karpathy — "Intro to Large Language Models"](https://www.youtube.com/watch?v=zjkBMFhNj_g) — the best single hour for the big picture of what you're about to spend the next 10 phases learning.

### Optional (go deeper)
- [a16z — "Emerging Architectures for LLM Applications"](https://a16z.com/emerging-architectures-for-llm-applications/) — a map of the field (RAG, agents, orchestration) you'll build across Phases 6-9.

## Done when…

- [ ] `.venv` is created and you know how to activate it (`.venv\Scripts\Activate.ps1`).
- [ ] VS Code is pointed at the `.venv` interpreter (or you're using another editor you're equally comfortable in).
- [ ] `GEMINI_API_KEY` is set via `setx` and shows as `SET` when you run `01_env_check.py` in a **new** terminal.
- [ ] Ollama is installed (no models pulled yet — that's Phase 7).
- [ ] Both `python phase-00-setup/exercises/01_env_check.py` and `python phase-00-setup/exercises/02_hardware_check.py` print `All checks passed!`.
- [ ] `MACHINE.md` exists at the repo root, per `PROJECT.md`.
