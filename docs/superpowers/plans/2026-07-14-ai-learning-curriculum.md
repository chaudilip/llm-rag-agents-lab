# AI Engineer Journey — Curriculum Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build the complete learning-repo content: README, GLOSSARY, and 11 phase folders (`phase-00` … `phase-10`), each with `LESSON.md`, `exercises/` starter Python files, and `PROJECT.md`, per `docs/superpowers/specs/2026-07-14-ai-learning-curriculum-design.md`.

**Architecture:** Pure content repo — markdown lessons + runnable Python starter files with `# TODO` blocks. No shared code between phases; each phase folder is self-contained with its own `requirements.txt`. Free-tier only (Gemini free keys, Ollama local, open datasets).

**Tech Stack:** Python 3.13, pandas, scikit-learn, OpenCV, ultralytics (YOLO), tiktoken, sentence-transformers, chromadb, google-genai, Ollama, sqlite3 (stdlib).

## Global Constraints

- Target runtime: **Python 3.13** on Windows 11 (PowerShell commands in docs).
- **No paid services.** Cloud exercises use `google-genai` with env var `GEMINI_API_KEY` (free tier). Local LLMs via Ollama. No OpenAI/Anthropic paid keys.
- Every starter `.py` must be **syntactically valid** (TODOs raise `NotImplementedError` or print guidance) — verify with `python -m py_compile`.
- Every exercise has a **self-check**: asserts after the TODO section, or expected output documented in comments.
- Every exercise touching Gemini or Ollama includes an "If this fails" troubleshooting comment block (key missing, quota, ollama not running).
- API keys only via environment variables; `.gitignore` must block `.env`.
- Each `LESSON.md` ends with **Resources** (each link gets a one-line "why") and a **Done when…** checklist.
- Each `LESSON.md` starts with **Prerequisites** (which phases) and **What you'll learn**.
- Tone: written for a MERN + Python web developer new to AI; use web-dev analogies (HTTP, JSON, npm ↔ pip) where they help.
- Writing style: plain English, short sections, no fluff. Explain every acronym at first use.
- Model names in text: use `gemini-2.5-flash` as the running example, with a note that model names rotate — check https://ai.google.dev/gemini-api/docs/models for current ones.

## Style Template (applies to every LESSON.md)

```markdown
# Phase NN — <Title>

**Prerequisites:** Phase NN-1 (<name>) · **Est. effort:** <n> sessions

## What you'll learn
<3-6 bullets>

## <Concept sections — 3-7 of them, each: plain-English explanation,
##  small code/diagram where useful, web-dev analogy where natural>

## Exercises
Work through `exercises/` in order. Each file tells you what to do at the top.
<one line per exercise: filename — what it teaches>

## Mini-project
See `PROJECT.md`. Do it only after all exercises pass.

## Resources
### Must (do these)
- [Title](url) — why it's worth your time
### Optional (go deeper)
- [Title](url) — why

## Done when…
- [ ] <objective, checkable criteria>
```

---

### Task 0: Repo scaffolding (README, GLOSSARY, .gitignore)

**Files:**
- Create: `README.md`
- Create: `GLOSSARY.md`
- Create: `.gitignore`

**Interfaces:**
- Produces: README phase table + progress checkboxes matching folder names `phase-00-setup` … `phase-10-capstone-senior-track` exactly (later tasks' folders must match).

- [ ] **Step 1: Write `.gitignore`** — entries: `.venv/`, `venv/`, `__pycache__/`, `.env`, `*.pt`, `*.gguf`, `chroma_db/`, `outputs/`, `.ipynb_checkpoints/`, `*.sqlite`, `data/downloads/`.
- [ ] **Step 2: Write `README.md`** containing: journey map table (phase, topic, what you build), how-to-use instructions (one phase at a time → exercises → project → tick checkbox), global setup (create venv `python -m venv .venv`, activate on PowerShell `.venv\Scripts\Activate.ps1`, per-phase `pip install -r requirements.txt`), progress checklist (11 checkboxes), and "rules of the road" (don't skip phases; type code yourself, don't paste; when stuck 20+ min, check the lesson's resources).
- [ ] **Step 3: Write `GLOSSARY.md`** — ~40 terms, one-line plain-English each, grouped: Data/ML (dataset, feature, label, training, model, overfitting, accuracy/precision/recall, regression, classification, epoch), LLM (token, tokenizer, embedding, transformer, attention, parameter, context window, temperature, prompt, system prompt, hallucination, inference), Local (quantization, GGUF, VRAM, Ollama), RAG/Agents (vector database, chunking, retrieval, RAG, semantic search, agent, tool/function calling, MCP), Production (eval, latency, rate limit, fine-tuning, LoRA, prompt injection).
- [ ] **Step 4: Verify** — README phase names match spec folder names exactly.
- [ ] **Step 5: Commit** — `git add README.md GLOSSARY.md .gitignore && git commit -m "feat: repo scaffolding - README, glossary, gitignore"`

---

### Task 1: Phase 00 — Setup & AI landscape

**Files:**
- Create: `phase-00-setup/LESSON.md`, `phase-00-setup/PROJECT.md`, `phase-00-setup/requirements.txt` (empty placeholder comment — stdlib only)
- Create: `phase-00-setup/exercises/01_env_check.py`, `phase-00-setup/exercises/02_hardware_check.py`

**LESSON.md outline:** (1) The AI landscape map — AI ⊃ ML ⊃ deep learning ⊃ generative AI/LLMs; where "AI engineer" sits vs data engineer vs ML engineer/researcher (build WITH models vs build models). (2) The journey ahead — what each phase gives you and why this order. (3) Tooling setup — venv, pip, VS Code + Python extension, git basics for this repo. (4) Getting your free keys — Google AI Studio (https://aistudio.google.com) → API key → set `GEMINI_API_KEY` env var on Windows (`setx`), never hardcode. (5) Installing Ollama for later (https://ollama.com/download) — install now, pull models in Phase 7.

**Exercises:**
- `01_env_check.py` — TODO: complete `check_python(min_major=3, min_minor=11)` returning bool using `sys.version_info`; script asserts True and prints ✅. Also prints whether `GEMINI_API_KEY` is set (via `os.environ.get`, prints only SET/NOT SET, never the value).
- `02_hardware_check.py` — mostly-complete script printing RAM (ctypes `GlobalMemoryStatusEx`), CPU (`platform.processor()`, `os.cpu_count()`), GPU (`subprocess` → `wmic path win32_VideoController get Name` with graceful failure), free disk (`shutil.disk_usage`). TODO: complete `recommend_models(ram_gb)` returning list per table: <8GB → ["qwen3:1.7b", "gemma3:1b"], 8-15 → ["llama3.2:3b", "qwen3:4b"], 16-31 → ["llama3.1:8b", "qwen3:8b", "gemma3:12b"], ≥32 → ["qwen3:14b", "gemma3:27b"]. Self-check asserts on sample inputs.

**PROJECT.md:** "Machine dossier" — run hardware check, create `MACHINE.md` at repo root documenting specs, chosen local-model plan, and confirmations (venv works, key set, Ollama installed). Acceptance criteria listed.

**Resources (Must):** Google AI Studio quickstart (https://ai.google.dev/gemini-api/docs/api-key) — get your key safely; Ollama download page (https://ollama.com/download) — install for Phase 7; Karpathy "Intro to Large Language Models" (https://www.youtube.com/watch?v=zjkBMFhNj_g) — best 1-hour big-picture of what you're getting into. **(Optional):** a16z "Emerging Architectures for LLM Applications" (https://a16z.com/emerging-architectures-for-llm-applications/) — the map of the field you'll build across phases 6-9.

- [ ] Steps: write files → `python -m py_compile phase-00-setup/exercises/*.py` passes → commit `feat: phase 00 - setup and AI landscape`.

---

### Task 2: Phase 01 — Python for Data

**Files:**
- Create: `phase-01-python-for-data/LESSON.md`, `PROJECT.md`, `requirements.txt` (`pandas`, `requests`)
- Create: `exercises/01_file_wrangler.py`, `exercises/02_csv_json.py`, `exercises/03_api_client.py`, `exercises/04_pandas_basics.py`, `exercises/data/sales.csv` (30 rows: date,region,product,units,unit_price with a few messy rows)

**LESSON.md outline:** (1) pathlib & files — Path, glob, read/write text; why not string paths. (2) CSV & JSON in stdlib — csv.DictReader, json load/dump; JSON ↔ dict is your MERN home turf. (3) Calling APIs with requests — GET, params, status codes, `raise_for_status`, timeouts (like fetch/axios but sync). (4) pandas core — DataFrame, read_csv, filtering, groupby/agg, to_csv; think "SQL table + Excel in Python". (5) Errors & logging — try/except patterns for data code, `logging` basics.

**Exercises:**
- `01_file_wrangler.py` — TODO: `group_by_extension(folder: Path) -> dict[str, list[str]]`; self-check builds temp files with `tempfile` and asserts grouping.
- `02_csv_json.py` — TODO: read `data/sales.csv` with csv.DictReader, compute revenue per region into dict, write `outputs/summary.json`; asserts known totals.
- `03_api_client.py` — TODO: call Open-Meteo (no key: https://api.open-meteo.com/v1/forecast?latitude=19.07&longitude=72.87&current_weather=true), parse temp, handle timeout/HTTP errors; self-check asserts float returned. "If this fails" block: no internet → skip flag.
- `04_pandas_basics.py` — TODOs: load sales.csv, add revenue column, filter region, groupby product agg sum/mean, find top product; asserts on each.

**PROJECT.md:** "Log Analyzer CLI" — given generated `sample.log` (script included in spec: 500 lines `timestamp level module message`), build argparse CLI: counts by level, top-5 modules, errors-per-hour table, `--json` output flag. Acceptance criteria + stretch (regex parsing, pandas version).

**Resources (Must):** 10 minutes to pandas (https://pandas.pydata.org/docs/user_guide/10min.html) — official quick tour; Corey Schafer pandas playlist (https://www.youtube.com/playlist?list=PL-osiE80TeTsWmV9i9c58mdDCSskIFdDS) — best free pandas video series; Real Python "Python's pathlib" (https://realpython.com/python-pathlib/) — modern file handling. **(Optional):** Kaggle Learn Pandas (https://www.kaggle.com/learn/pandas) — hands-on drills in browser.

- [ ] Steps: write files → py_compile all → run `02` and `04` to confirm asserts pass on sample data (implement solutions mentally to design asserts; starters raise NotImplementedError before asserts) → commit `feat: phase 01 - python for data`.

---

### Task 3: Phase 02 — Data Engineering basics

**Files:**
- Create: `phase-02-data-engineering/LESSON.md`, `PROJECT.md`, `requirements.txt` (`pandas`, `requests`)
- Create: `exercises/01_sqlite_basics.py`, `exercises/02_data_cleaning.py`, `exercises/03_etl_pipeline.py`, `exercises/data/customers_dirty.csv` (40 rows with dupes, missing emails, mixed-case names, bad dates)

**LESSON.md outline:** (1) What data engineering is — pipelines feed AI; garbage in → garbage out. (2) SQL with sqlite3 — CREATE/INSERT/SELECT/JOIN/GROUP BY from Python; parameterized queries (SQL injection = the backend lesson you already know). (3) Data cleaning playbook — missing values, dedupe, dtype fixes, date parsing, validation. (4) ETL — extract/transform/load pattern, idempotency (safe re-runs), incremental loads. (5) Scheduling — Windows Task Scheduler + cron concept; where Airflow/Prefect fit (concept only).

**Exercises:**
- `01_sqlite_basics.py` — TODOs: create `products`/`orders` tables, insert rows, JOIN query for revenue per product; asserts on query results. Uses `:memory:` DB.
- `02_data_cleaning.py` — TODOs: load dirty CSV, drop exact dupes, normalize names to title-case, fill/flag missing emails, parse dates with `pd.to_datetime(errors="coerce")`; asserts final shape + no NaT.
- `03_etl_pipeline.py` — TODOs: extract (read CSV + fetch one Open-Meteo day), transform (join into daily summary DataFrame), load (`to_sql` into `pipeline.sqlite`, `if_exists="replace"` then discuss append); assert row count; re-run safe.

**PROJECT.md:** "Weather warehouse" — ETL pulling 7-day forecast daily for 3 cities into SQLite (`forecast` table keyed city+date, upsert), plus `report.py` printing latest vs yesterday comparison; README explaining how to schedule with Task Scheduler. Stretch: SQLite view + matplotlib chart.

**Resources (Must):** SQLBolt (https://sqlbolt.com/) — interactive SQL in an hour; sqlite3 docs tutorial (https://docs.python.org/3/library/sqlite3.html) — the stdlib API you'll use; pandas "Working with missing data" (https://pandas.pydata.org/docs/user_guide/missing_data.html) — the cleaning bible. **(Optional):** Kaggle Learn Data Cleaning (https://www.kaggle.com/learn/data-cleaning); "The Rise of the Data Engineer" by Maxime Beauchemin (https://maximebeauchemin.medium.com/the-rise-of-the-data-engineer-91be18f1e603) — why this role exists, by Airflow's creator.

- [ ] Steps: write files → py_compile → commit `feat: phase 02 - data engineering basics`.

---

### Task 4: Phase 03 — ML Fundamentals

**Files:**
- Create: `phase-03-ml-fundamentals/LESSON.md`, `PROJECT.md`, `requirements.txt` (`scikit-learn`, `pandas`, `matplotlib`)
- Create: `exercises/01_first_model.py`, `exercises/02_regression.py`, `exercises/03_classification_metrics.py`, `exercises/04_overfitting.py`

**LESSON.md outline:** (1) What "learning" means — features X, labels y, fit/predict; a model is a function tuned from examples, not rules you wrote. (2) The golden rule — train/test split; why testing on training data lies to you. (3) Two problem shapes — regression (number) vs classification (category). (4) Metrics that matter — accuracy trap on imbalanced data; precision/recall/F1, MAE/R²; confusion matrix reading. (5) Overfitting/underfitting — model complexity, the bias-variance intuition. (6) The sklearn recipe — same 5 lines for every model; try several, compare honestly.

**Exercises:**
- `01_first_model.py` — iris + KNeighborsClassifier; TODOs: split, fit, predict, accuracy; assert acc > 0.9.
- `02_regression.py` — California housing (sklearn built-in, subsampled) + LinearRegression; TODOs: fit, MAE, R²; assert R² > 0.5; print 3 sample predictions vs actual.
- `03_classification_metrics.py` — synthetic imbalanced data via `make_classification(weights=[0.9,0.1])`; TODOs: compute accuracy of always-majority baseline vs LogisticRegression precision/recall; asserts demonstrate the accuracy trap.
- `04_overfitting.py` — DecisionTree depth sweep 1..15 on train/test; TODO: collect both accuracy curves, print table, identify best depth; assert train_acc[14] > test_acc[14].

**PROJECT.md:** "Titanic end-to-end" — download Kaggle Titanic train.csv (or included fallback synthetic passengers.csv), clean → engineer 2+ features → try 3 models → pick by cross-validation → write `FINDINGS.md` (what worked, honest metrics, what you'd try next). Acceptance criteria include: no test-set leakage in preprocessing.

**Resources (Must):** StatQuest "Machine Learning Fundamentals: Bias and Variance" (https://www.youtube.com/watch?v=EuBBz3bI-aA) — clearest overfitting explanation on the internet; Google ML Crash Course (https://developers.google.com/machine-learning/crash-course) — free, interactive, the industry-standard intro; scikit-learn "Getting Started" (https://scikit-learn.org/stable/getting_started.html) — the recipe you'll reuse forever. **(Optional):** StatQuest confusion-matrix video (https://www.youtube.com/watch?v=Kdsp6soqA7o); Kaggle Learn Intro to ML (https://www.kaggle.com/learn/intro-to-machine-learning).

- [ ] Steps: write files → py_compile → commit `feat: phase 03 - ml fundamentals`.

---

### Task 5: Phase 04 — Computer Vision

**Files:**
- Create: `phase-04-computer-vision/LESSON.md`, `PROJECT.md`, `requirements.txt` (`opencv-python`, `ultralytics`)
- Create: `exercises/01_opencv_basics.py`, `exercises/02_face_detect.py`, `exercises/03_yolo_detect.py`, `exercises/data/README.md` (tells learner to drop any 2-3 `.jpg` photos here; suggests https://unsplash.com)

**LESSON.md outline:** (1) Images are arrays — height×width×BGR, dtype uint8; a pixel is just numbers. (2) OpenCV basics — imread/imshow/imwrite, resize, grayscale, blur, Canny edges. (3) Classical detection — Haar cascades: fast, free, no GPU; limitations. (4) Deep detection — what YOLO ("You Only Look Once") does, pretrained weights = someone else's training, COCO's 80 classes; detection vs classification vs segmentation. (5) Reading results — boxes, confidence, class ids; drawing annotations. (6) Where this connects — CV pipelines feed data systems (Phase 2) and LLM reports (Phase 9).

**Exercises:**
- `01_opencv_basics.py` — TODOs: load image from `data/`, print shape/dtype, grayscale, Canny, save both to `outputs/`; asserts on shapes and output-file existence.
- `02_face_detect.py` — Haar cascade (`cv2.data.haarcascades + "haarcascade_frontalface_default.xml"`); TODOs: detectMultiScale, draw rectangles, save; prints count found.
- `03_yolo_detect.py` — `from ultralytics import YOLO; model = YOLO("yolo11n.pt")` (auto-downloads ~5MB); TODOs: run on image, iterate boxes, print class/conf table, save annotated image via `results[0].save()`; "If this fails" block for download/firewall.

**PROJECT.md:** "Watchdog detector" — script watching `inbox/` folder; each new image → YOLO detect → append row per detection (timestamp, filename, class, confidence) to `detections.csv` → move image to `processed/`. Ties CV to Phase-1/2 data skills. Stretch: webcam mode (`cv2.VideoCapture(0)`), only-log-people filter.

**Resources (Must):** OpenCV-Python official tutorials (https://docs.opencv.org/4.x/d6/d00/tutorial_py_root.html) — canonical, free; Ultralytics quickstart (https://docs.ultralytics.com/quickstart/) — YOLO in 10 lines. **(Optional):** PyImageSearch OpenCV tutorial (https://pyimagesearch.com/2018/07/19/opencv-tutorial-a-guide-to-learn-opencv/) — gentle guided tour; 3Blue1Brown "But what is a convolution?" (https://www.youtube.com/watch?v=KuXjwB4LzSA) — the math intuition behind CNNs.

- [ ] Steps: write files → py_compile → commit `feat: phase 04 - computer vision`.

---

### Task 6: Phase 05 — How LLMs Work

**Files:**
- Create: `phase-05-how-llms-work/LESSON.md`, `PROJECT.md`, `requirements.txt` (`tiktoken`, `sentence-transformers`, `numpy`)
- Create: `exercises/01_tokens.py`, `exercises/02_embeddings.py`, `exercises/03_attention_toy.py`, `exercises/04_temperature.py`

**LESSON.md outline (the conceptual heart of the journey — longest lesson):** (1) The one-sentence truth — an LLM predicts the next token, repeatedly; everything else is scaffolding. (2) Tokens — subword pieces, why "strawberry" trips models, context window = token budget = cost. (3) Embeddings — meaning as coordinates; similar meaning → nearby vectors; this powers RAG later. (4) Attention & transformers — every token looks at every other token and decides what's relevant; layers refine meaning (plain-English walk-through of the Illustrated Transformer diagrams). (5) Training pipeline — pretraining (internet-scale next-token) → fine-tuning (instruction following) → RLHF/preference tuning (helpfulness); why models hallucinate (they complete plausibly, they don't "look up"). (6) Sampling — temperature/top-p; why the same prompt gives different answers. (7) Model anatomy vocabulary — parameters (7B/70B), weights, inference vs training, open-weights vs closed.

**Exercises:**
- `01_tokens.py` — tiktoken `cl100k_base`; TODOs: `count_tokens(text)`, compare tokens for English sentence vs code vs Hindi transliteration; assert known count for fixed string; print token strings to *see* subwords.
- `02_embeddings.py` — sentence-transformers `all-MiniLM-L6-v2` (~90MB download, then offline); TODOs: embed 6 given sentences, implement `cosine(a,b)` in numpy, find most-similar pair; assert the two cat-related sentences win.
- `03_attention_toy.py` — numpy toy: 4 word-vectors given; TODOs: implement `softmax(x)` and `attention(q,K,V)` (dot scores → softmax → weighted sum); asserts on known output; comments narrate what just happened.
- `04_temperature.py` — given toy next-token logits dict; TODOs: implement `sample_with_temperature(logits, t)`; run 100 samples at t=0.1/1.0/2.0, print distribution table; assert t=0.1 picks argmax >90% of runs.

**PROJECT.md:** "The Explainer" — write `EXPLAINER.md` teaching a fellow web dev how an LLM answers "What is the capital of France?" end-to-end (tokenize → embed → attention layers → next-token loop → sampling), using outputs from your four exercises as illustrations. Feynman technique: if you can't explain it, you don't know it yet. Acceptance: a named friend/colleague reads it and can answer 3 quiz questions you set.

**Resources (Must):** 3Blue1Brown "But what is a GPT?" + attention chapters (https://www.youtube.com/playlist?list=PLZHQObOWTQDNU6R1_67000Dx_ZCJB-3pi) — the best visual explanation ever made; Karpathy "Deep Dive into LLMs like ChatGPT" (https://www.youtube.com/watch?v=7xTGNNLPyMI) — full pipeline from data to RLHF, general-audience; Jay Alammar "The Illustrated Transformer" (https://jalammar.github.io/illustrated-transformer/) — the classic diagrams. **(Optional):** Karpathy "Let's build GPT" (https://www.youtube.com/watch?v=kCc8FmEb1nY) — code one from scratch (advanced, rewarding); Wolfram "What Is ChatGPT Doing… and Why Does It Work?" (https://writings.stephenwolfram.com/2023/02/what-is-chatgpt-doing-and-why-does-it-work/) — long-form intuition.

- [ ] Steps: write files → py_compile → commit `feat: phase 05 - how llms work`.

---

### Task 7: Phase 06 — LLM APIs with Gemini

**Files:**
- Create: `phase-06-llm-apis-gemini/LESSON.md`, `PROJECT.md`, `requirements.txt` (`google-genai`, `pydantic`)
- Create: `exercises/01_first_call.py`, `exercises/02_prompt_lab.py`, `exercises/03_structured_output.py`, `exercises/04_function_calling.py`

**LESSON.md outline:** (1) API keys & security — env vars, `setx GEMINI_API_KEY`, never commit keys, what leaked keys cost; free-tier limits (rate limits per model — check https://ai.google.dev/gemini-api/docs/rate-limits). (2) The request anatomy — model, contents, system instruction, generation config (temperature, max tokens); it's just HTTPS + JSON under the SDK. (3) Prompting techniques that actually matter — be specific, give examples (few-shot), ask for steps (chain-of-thought), assign a role, delimit input data; iterating on prompts is debugging. (4) Structured output — response schemas → guaranteed JSON → pydantic validation; this is how LLMs become backend components. (5) Function calling — model requests a tool call, *your code* executes it, you return results; foundation of agents (Phase 9). (6) Streaming & chat — multi-turn history, why the API is stateless (you resend history — like HTTP sessions).

**Exercises (all read `GEMINI_API_KEY` from env, all have "If this fails" blocks):**
- `01_first_call.py` — TODOs: create `genai.Client()`, call `client.models.generate_content(model="gemini-2.5-flash", contents=...)`, print text; then add config temperature=0 vs 1.5 comparison; self-check: response text non-empty.
- `02_prompt_lab.py` — fixed task ("extract action items from this messy meeting note" — note included); TODOs: write 4 prompt variants (zero-shot, few-shot, role+format, chain-of-thought), print side-by-side; deliverable: comment block ranking them and why.
- `03_structured_output.py` — TODOs: pydantic `Invoice(vendor, date, total, line_items[])`, pass as `response_schema` with `response_mime_type="application/json"`, parse messy invoice text (included), validate with pydantic; assert total parses as float.
- `04_function_calling.py` — TODOs: declare `get_weather(city)` tool (stub returns canned dict), send "What's the weather in Mumbai?", detect function_call part, execute stub, send result back, print final answer; assert final text mentions temperature.

**PROJECT.md:** "Terminal chatbot" — multi-turn CLI chat: streaming responses, persistent history in `chat_history.json`, system-prompt personality flag (`--persona pirate`), `/save`, `/clear`, `/quit` commands, graceful rate-limit handling (catch 429, wait, retry). Acceptance criteria + stretch (token counting per session, conversation summarization when history > N tokens).

**Resources (Must):** Gemini API quickstart (https://ai.google.dev/gemini-api/docs/quickstart) — official, matches the SDK we use; Gemini structured-output docs (https://ai.google.dev/gemini-api/docs/structured-output) — the JSON-mode reference; Prompt Engineering Guide (https://www.promptingguide.ai/) — comprehensive, free. **(Optional):** Gemini function-calling docs (https://ai.google.dev/gemini-api/docs/function-calling); Anthropic prompt-engineering docs (https://docs.anthropic.com/en/docs/build-with-claude/prompt-engineering/overview) — provider-agnostic advice, excellently written.

- [ ] Steps: write files → py_compile → commit `feat: phase 06 - llm apis with gemini`.

---

### Task 8: Phase 07 — Local / Offline LLMs

**Files:**
- Create: `phase-07-local-llms/LESSON.md`, `PROJECT.md`, `requirements.txt` (`requests`, `ollama`)
- Create: `exercises/01_ollama_api.py`, `exercises/02_local_chat.py`, `exercises/03_model_bakeoff.py`

**LESSON.md outline:** (1) Why local — privacy, zero cost, offline, learning; tradeoff: your 4-8B model vs a datacenter's 1T model. (2) How a model fits in your RAM — parameters × bytes; quantization (Q4 ≈ half brain cells removed, surprisingly fine); GGUF format; VRAM vs RAM (GPU offload). (3) Choosing a model — the size table from Phase 0's hardware check; instruct vs base; where models live (https://ollama.com/library, Hugging Face). (4) Ollama hands-on — `ollama pull llama3.2:3b`, `ollama run`, `ollama list`, the local REST API on `localhost:11434` (OpenAI-compatible endpoint too). (5) Realistic expectations — latency, quality gaps, when local wins (drafts, classification, private data) vs when to call Gemini.

**Exercises:**
- `01_ollama_api.py` — raw `requests` to `http://localhost:11434/api/generate` (see the HTTP, no SDK magic); TODOs: POST prompt with `"stream": False`, parse response, print `eval_count`/duration → compute tokens/sec; "If this fails": is `ollama serve` running? did you `ollama pull`?
- `02_local_chat.py` — `ollama` python lib; TODOs: multi-turn chat loop with history list, streaming print; works fully offline — try airplane mode for the aha-moment.
- `03_model_bakeoff.py` — TODOs: same 3 prompts (a summary, a code task, a reasoning puzzle — provided) to 2 local models + optional Gemini; collect latency + your 1-5 quality rating into a results table printed + saved `bakeoff.csv`.

**PROJECT.md:** "Offline assistant" — fully-offline CLI assistant: chosen model per your hardware, system prompt defining an assistant persona, conversation memory persisted to disk, `/model` command to hot-swap models, README documenting your model choice & measured tokens/sec. Acceptance: demonstrably works with Wi-Fi off. Stretch: expose via tiny Flask endpoint on your LAN (you're a MERN dev — build a React chat UI on top).

**Resources (Must):** Ollama GitHub README (https://github.com/ollama/ollama) — commands + API reference; Ollama model library (https://ollama.com/library) — browse what to pull. **(Optional):** "Which quantization method?" discussions — search r/LocalLLaMA (https://www.reddit.com/r/LocalLLaMA/) — the community where local-LLM knowledge lives; Hugging Face GGUF docs (https://huggingface.co/docs/hub/gguf) — the file format explained.

- [ ] Steps: write files → py_compile → commit `feat: phase 07 - local llms`.

---

### Task 9: Phase 08 — RAG

**Files:**
- Create: `phase-08-rag/LESSON.md`, `PROJECT.md`, `requirements.txt` (`chromadb`, `sentence-transformers`, `google-genai`, `pypdf`)
- Create: `exercises/01_chunking.py`, `exercises/02_vector_store.py`, `exercises/03_rag_pipeline.py`, `exercises/04_rag_eval.py`, `exercises/data/knowledge.md` (~2 pages of invented "Gateway Corp internal handbook" facts the model can't know)

**LESSON.md outline:** (1) The problem RAG solves — models don't know your data and hallucinate when asked; fine-tuning ≠ knowledge injection; RAG = open-book exam. (2) The pipeline — ingest → chunk → embed → store; query → embed → retrieve top-k → stuff into prompt → generate with citations. (3) Chunking — why size matters, fixed+overlap vs semantic/paragraph; the 80% of RAG quality nobody talks about. (4) Vector databases — what ChromaDB does (store vectors + metadata, cosine search); when you'd use pgvector/Pinecone/etc. (concept). (5) Retrieval quality — top-k, similarity thresholds, metadata filtering; garbage retrieval → confident garbage answers. (6) Evaluating RAG — hit-rate on a golden Q→chunk set; faithfulness (did the answer come from the context?); LLM-as-judge intro.

**Exercises:**
- `01_chunking.py` — TODOs: `chunk_fixed(text, size, overlap)` and `chunk_paragraphs(text, max_chars)`; asserts on counts/overlap for a fixed input; run both on `knowledge.md` and eyeball the difference.
- `02_vector_store.py` — chromadb `PersistentClient`; TODOs: add `knowledge.md` chunks with ids+metadata, `query()` 3 questions, print top-3 with distances; assert known question retrieves the right chunk id.
- `03_rag_pipeline.py` — TODOs: `retrieve(question, k=3)` → build prompt template ("Answer ONLY from context, cite chunk ids, say 'I don't know' otherwise") → Gemini or Ollama (flag `--local`); demo: same question with and without context — watch hallucination vs grounded answer.
- `04_rag_eval.py` — 8 golden (question → expected chunk id) pairs provided; TODOs: compute retrieval hit-rate@3; then answer-quality spot-check loop printing question/context/answer for manual 1-5 scoring into `eval_results.csv`; assert hit-rate ≥ 0.75 achievable with the provided chunker settings.

**PROJECT.md:** "Chat with your documents" — index a folder of your real PDFs/markdown (pypdf for extraction), CLI Q&A with source citations (file + chunk), `--local` flag for fully-offline mode, `ingest.py` re-runnable (upsert by content hash). Acceptance criteria + stretch (metadata filter by filename, simple Flask + React UI — your MERN skills, gradio alternative mentioned).

**Resources (Must):** ChromaDB getting started (https://docs.trychroma.com/getting-started) — the store you'll use; Anthropic "Contextual Retrieval" post (https://www.anthropic.com/news/contextual-retrieval) — modern RAG quality techniques, readable; Jay Alammar "The Illustrated Word2vec" (https://jalammar.github.io/illustrated-word2vec/) — embeddings intuition deepened. **(Optional):** "Five Levels of Text Splitting" by Greg Kamradt (https://www.youtube.com/watch?v=8OJC21T2SL4) — chunking deep-dive; Hugging Face MTEB leaderboard (https://huggingface.co/spaces/mteb/leaderboard) — how embedding models are compared.

- [ ] Steps: write files → py_compile → commit `feat: phase 08 - rag`.

---

### Task 10: Phase 09 — Agents & Production

**Files:**
- Create: `phase-09-agents-and-production/LESSON.md`, `PROJECT.md`, `requirements.txt` (`google-genai`, `tenacity`)
- Create: `exercises/01_agent_loop.py`, `exercises/02_multi_tool_agent.py`, `exercises/03_robust_calls.py`

**LESSON.md outline:** (1) What an agent is — LLM in a loop with tools + a goal; the while-loop is the whole secret (model proposes tool call → you execute → feed result back → repeat until final answer). (2) Tools design — small, typed, well-described functions; the description IS the API docs the model reads. (3) Frameworks map — LangChain/LangGraph, CrewAI, MCP (Model Context Protocol — the "USB standard" for tools): what they add, why we hand-roll first (you can't debug what you don't understand). (4) Production hardening — retries with backoff (tenacity), timeouts, rate-limit handling, response caching, structured logging of every call (prompt, tokens, latency, cost), graceful degradation (Gemini down → Ollama fallback). (5) Cost & latency thinking — tokens = money+time; prompt caching, model tiering (cheap model first, escalate). (6) Deployment shapes — CLI → cron/Task Scheduler → Flask/FastAPI service → queue worker; env-based config.

**Exercises:**
- `01_agent_loop.py` — hand-rolled: tools `calculator(expression)` and `today()`; TODOs: the agent while-loop with Gemini function calling until no more function_call parts; test question "What is 17% of the number of days between Jan 1 and today?"; assert loop terminates ≤ 5 turns.
- `02_multi_tool_agent.py` — add `search_files(keyword)` (greps `./notes/` — 3 sample notes provided) and `read_file(name)`; TODOs: agent answers "Which note mentions the Q3 deadline and what is it?"; observe multi-step tool chains; log each step.
- `03_robust_calls.py` — TODOs: wrap a Gemini call with tenacity retry (exponential backoff, 3 attempts, retry only on 429/5xx), add 30s timeout, add JSON-lines logging (`calls.log`: timestamp, model, latency_ms, input/output tokens from `usage_metadata`, ok/error); simulate failure by temporarily bad key; assert log line written per call.

**PROJECT.md:** "Document triage agent" — watches `inbox/` for .txt/.md files; agent (a) summarizes, (b) extracts action items via structured output, (c) classifies urgency with a cheap/local model first and escalates to Gemini only if urgent (model tiering), appends everything to `triage.csv`, moves file to `processed/`; full production hardening from exercise 03; `--dry-run` flag; unit tests for the two pure functions (chunk/classify prompt builders) with pytest. Acceptance criteria + stretch (FastAPI endpoint + simple React dashboard — MERN payoff).

**Resources (Must):** Anthropic "Building Effective Agents" (https://www.anthropic.com/research/building-effective-agents) — THE agents article; provider-agnostic patterns; Lilian Weng "LLM Powered Autonomous Agents" (https://lilianweng.github.io/posts/2023-06-23-agent/) — the canonical deep survey; MCP introduction (https://modelcontextprotocol.io/) — the emerging tools standard. **(Optional):** LangGraph docs (https://langchain-ai.github.io/langgraph/) — when you outgrow hand-rolling; OpenAI "A practical guide to building agents" (https://cdn.openai.com/business-guides-and-resources/a-practical-guide-to-building-agents.pdf) — another provider's view, converges on the same patterns.

- [ ] Steps: write files → py_compile → commit `feat: phase 09 - agents and production`.

---

### Task 11: Phase 10 — Capstone & Senior Track

**Files:**
- Create: `phase-10-capstone-senior-track/LESSON.md`, `phase-10-capstone-senior-track/CAPSTONE.md`

**LESSON.md outline (senior-track topics — concepts + reading, no exercises):** (1) Evals — the #1 senior skill: golden sets, regression testing prompts, LLM-as-judge with rubrics, why "it looks good" doesn't scale; build an eval before you build the feature. (2) AI system design — the standard interview/architecture question: RAG vs fine-tune vs long-context decision tree; caching layers; model tiering; sync vs async/queue; multi-tenant key management. (3) Security — prompt injection (untrusted text is code now), OWASP Top 10 for LLM Apps, data exfiltration via tool calls, why you sandbox agent tools. (4) Fine-tuning literacy — what LoRA/QLoRA do conceptually, when fine-tuning beats prompting (style/format/domain-classification), when it doesn't (knowledge injection — that's RAG), pointers to Unsloth/Hugging Face if curious. (5) MLOps/LLMOps basics — versioning prompts like code, experiment tracking, monitoring drift, shadow deployments. (6) Staying current — Simon Willison's blog (https://simonwillison.net/), Latent Space (https://www.latent.space/), Hugging Face daily papers (https://huggingface.co/papers), r/LocalLLaMA; how to evaluate hype. (7) The senior AI engineer profile — what interviews test (system design + evals + tradeoff reasoning), portfolio positioning of your 10 phase projects.

**CAPSTONE.md:** Choose ONE (or propose your own of equal scope, criteria given):
- **Option A "Personal Knowledge Assistant":** RAG over your real notes/docs + agent tools (search, calendar-file lookup) + local/cloud model tiering + eval set of 20 golden questions + README with architecture diagram.
- **Option B "Smart Surveillance Analyst":** webcam/folder CV detection (Phase 4) → events DB (Phase 2) → daily LLM-written summary report with anomaly flagging (Phases 6-7) + eval of report accuracy on staged scenarios.
- **Option C "Data Pipeline Copilot":** natural-language → SQL agent over your Phase-2 warehouse with guarded execution (read-only, query validation), result summarization, and an eval set of 15 NL→SQL pairs.
Each option: requirements, acceptance criteria (must include: an eval set, error handling, README with architecture diagram, demo script/video), stretch goals, portfolio checklist (public GitHub, pinned repo, LinkedIn writeup).

**Resources (Must):** Hamel Husain "Your AI Product Needs Evals" (https://hamel.dev/blog/posts/evals/) — the essay that defines the senior skill; OWASP Top 10 for LLM Applications (https://owasp.org/www-project-top-10-for-large-language-model-applications/) — security literacy; Chip Huyen "Building LLM applications for production" (https://huyenchip.com/2023/04/11/llm-engineering.html) — production tradeoffs. **(Optional):** Chip Huyen's *AI Engineering* book (paid — the one book worth buying for this role); Simon Willison "Prompt injection" series (https://simonwillison.net/series/prompt-injection/); Hugging Face LLM course (https://huggingface.co/learn/llm-course) — if you want the training-side depth.

- [ ] Steps: write files → commit `feat: phase 10 - capstone and senior track`.

---

### Task 12: Final review & polish

- [ ] **Step 1:** `python -m py_compile` every `exercises/*.py` across all phases — all pass.
- [ ] **Step 2:** Cross-check README phase table ↔ actual folder names ↔ spec. Fix drift.
- [ ] **Step 3:** Scan all LESSON.md files: every one has Prerequisites, What you'll learn, Exercises list matching actual files, Resources (Must/Optional), Done-when checklist.
- [ ] **Step 4:** Update README "Start here" pointer → `phase-00-setup/LESSON.md`.
- [ ] **Step 5:** Commit `docs: final curriculum polish` and report file tree to user.
