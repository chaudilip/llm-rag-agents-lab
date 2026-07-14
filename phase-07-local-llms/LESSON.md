# Phase 07 — Local / Offline LLMs

**Prerequisites:** Phase 06 (LLM APIs with Gemini) · **Est. effort:** 2 sessions (~3-4 hours, including model downloads)

## What you'll learn

- Why you'd run an LLM (Large Language Model) on your own machine instead of always calling a hosted API (Application Programming Interface) like Gemini.
- How a model's size in parameters translates into RAM (Random-Access Memory) usage, and how quantization shrinks that footprint.
- How to pick a model size that actually runs well on *your* hardware, using the same hardware check from Phase 0.
- The core Ollama workflow: pulling, running, listing, and calling models via its local REST (Representational State Transfer) API.
- What to realistically expect from a local model — latency, quality gaps, and when local wins over calling Gemini.

## 1. Why go local

Every phase so far that's touched an LLM has called Gemini over the internet: your prompt leaves your machine, Google's datacenter runs a model with (probably) somewhere around a trillion parameters on it, and a response comes back. That's usually the right trade — frontier hosted models are simply smarter than anything you can run on a laptop.

But there's a second mode worth having in your toolkit: **running a much smaller model (typically 3-14 billion parameters) entirely on your own machine**, via a tool called Ollama. Four reasons this matters:

- **Privacy.** Nothing leaves your machine. If you're processing anything sensitive — personal notes, client data, health records — a local model means that data never touches a third-party server.
- **Zero marginal cost.** Once a model is downloaded, every call is free, forever, no matter how many times you call it. Useful for batch jobs, experimentation loops, or anything you'd otherwise burn through a free-tier quota on.
- **Offline.** No internet connection required. Useful while traveling, on a plane, or anywhere connectivity is unreliable.
- **Learning.** Running a model locally forces you to understand what's actually happening underneath the API call — file formats, memory, and hardware limits stop being abstract.

The trade-off is real, though: your local 4-8B (billion)-parameter model is not going to write as well, reason as deeply, or know as much as a 1-trillion-parameter datacenter model. Think of it as the difference between a sharp, fast junior generalist (local) and a world-class expert with a huge library behind them (hosted) — both are useful, for different jobs.

## 2. How a model fits in your RAM

A model's raw size on disk (and in memory) comes down to one multiplication: **number of parameters × bytes per parameter**.

A "7B model" has 7 billion parameters — each one a number the model learned during training. At full precision (16-bit floating point, i.e. 2 bytes per parameter), that's `7,000,000,000 × 2 bytes ≈ 14 GB` just to hold the weights, before any working memory for the actual conversation. That's already a lot to ask of a laptop.

**Quantization** is how local models get practical: it lowers the precision each parameter is stored at, trading a little accuracy for a lot less memory. The common levels you'll see in Ollama model names are things like Q8, Q5, and Q4 (Ollama's default for most models is around Q4). Q4 stores each parameter in roughly 4 bits instead of 16 — about an 8x reduction, shrinking that same 7B model to roughly 4 GB.

A useful mental model: imagine cutting a model's "brain cells" roughly in half and finding it still does about as good a job. That's *roughly* the deal Q4 quantization makes — except nothing is actually being removed. Each parameter is being rounded to a coarser scale, the same way rounding $19.994 to $20 loses a little precision but rarely changes a real decision. LLMs tolerate this rounding surprisingly well, because meaning lives in the combined pattern of billions of approximate numbers working together, not in any single precise one.

**GGUF** is the file format this all gets packaged into. It's what Ollama (and the underlying engine, llama.cpp) actually downloads and runs — one file bundling the quantized weights, the tokenizer, and metadata about the model. Web-dev analogy: GGUF is to a local model what a Docker image is to a containerized app — one portable artifact, `pull` it once, run it anywhere that speaks the format.

**VRAM (Video RAM) vs. system RAM** matters for speed. VRAM is memory that lives on a discrete graphics card (GPU — Graphics Processing Unit); GPUs do the matrix multiplication at the heart of LLM inference far faster than a CPU (Central Processing Unit) can, *if* the model fits entirely in VRAM. Ollama automatically figures out how many of a model's layers to "offload" onto a GPU vs. keep on the CPU. On a machine with **no discrete GPU** — only integrated graphics, like an Intel UHD 630, which shares regular system RAM rather than having its own dedicated VRAM — that offload number is effectively zero: everything runs on the CPU, in ordinary RAM. That's slower than GPU inference, but it works, and it's exactly the situation this lesson's hardware example (and probably your own machine) is in.

## 3. Choosing a model for your machine

Phase 0's `02_hardware_check.py` already gave you a hardware-based recommendation. Here's that same general table, useful any time you're setting this up on a different machine:

| Total RAM | Recommended models |
|---|---|
| < 8 GB | `qwen3:1.7b`, `gemma3:1b` |
| 8-15 GB | `llama3.2:3b`, `qwen3:4b` |
| 16-31 GB | `llama3.1:8b`, `qwen3:8b`, `gemma3:12b` |
| ≥ 32 GB | `qwen3:14b`, `gemma3:27b` |

That table tells you what *fits in RAM*. It does **not** tell you what's pleasant to actually use — that second question depends on raw CPU compute speed, not RAM headroom, once you're CPU-only (no discrete GPU). Here's the worked example this repo was designed against: a Windows 11 machine with 32 GB RAM, an Intel 6-core/12-thread CPU (8th-gen i7 class), Intel UHD 630 integrated graphics (no discrete GPU), and 157 GB free disk — meaning every token is computed on the CPU. If your own `02_hardware_check.py` output looked similar, this is your table:

| Model size | Examples | How it feels, CPU-only |
|---|---|---|
| 3-4B | `llama3.2:3b`, `qwen3:4b` | **Snappy.** Near-instant first token, comfortable streaming speed — a good daily driver for chat and quick tasks. |
| 8B | `llama3.1:8b`, `qwen3:8b` | **Workable.** A noticeable pause before the first token, slower streaming than the 3-4B tier, but still usable for real work when quality matters more than speed. |
| ~14B | `qwen3:14b` | **Slow but usable.** Fine for a patient, offline "let it think" question where you don't mind waiting; not for a live back-and-forth conversation. |
| > 14B (e.g. 27B) | `gemma3:27b` | **Technically fits in 32 GB RAM, not worth it CPU-only.** Generation crawls. Skip this tier unless you add a discrete GPU. |

Rule of thumb on hardware like this: **3-4B models for anything you'll use daily, 8B when quality matters more than speed and you can tolerate a wait, ~14B only for one-off patient questions, and stop there** — bigger stops paying off once you're CPU-bound.

**Instruct vs. base models.** Almost every model you'll pull is an "instruct" (or "chat") variant — fine-tuned specifically to follow instructions and hold a conversation. A "base" model (sometimes tagged `-text` or `-base`) has only been trained to continue text statistically; ask it a question and it may just continue rambling instead of answering. Ollama's default tags (e.g. `llama3.2:3b`) point at the instruct-tuned version, so for this whole phase you don't need to think about this distinction — just know it exists so a stray `-base` tag doesn't confuse you later.

**Where models live:**
- [Ollama's model library](https://ollama.com/library) — the curated, easy path: browse by name, one command (`ollama pull <name>`) downloads a ready-to-run GGUF file.
- [Hugging Face](https://huggingface.co) — a much larger catalog of open-weight models, many of which have community-made GGUF conversions; more selection, more manual work to find a good quantized version. Worth knowing about, not required for this phase.

## 4. Ollama hands-on

Four commands cover most of what you'll do day to day:

```powershell
ollama pull llama3.2:3b   # download the model's GGUF weights (once per model)
ollama run llama3.2:3b    # a quick interactive chat REPL right in your terminal
ollama list                # show every model you've pulled locally -- like `npm ls -g`
```

(`ollama run` drops you into a simple back-and-forth prompt for quick manual testing; press `Ctrl+D` or type `/bye` to leave it. The exercises in this phase call the model from Python instead, which is what you'll actually build with.)

Under the hood, all of this is a local web server: Ollama listens on `http://localhost:11434` and exposes a REST API, the same shape of thing you've called over the internet for Gemini, just pointed at your own machine instead. The two endpoints you'll use directly in this phase's exercises are `/api/generate` (one-shot completion) and `/api/chat` (multi-turn, message-list based). Ollama also exposes an OpenAI-compatible endpoint at `/v1/chat/completions` — meaning any code written against OpenAI's SDK (Software Development Kit) can often point at Ollama just by changing the base URL, which is handy if you ever adapt an existing tutorial or library.

## 5. Realistic expectations

**Latency.** On CPU-only hardware, expect a noticeable pause before the *first* token appears (the model has to process your entire prompt before it can start writing), followed by a steady but modest stream of tokens after that — think "typing speed," not "instant." Both numbers get worse as model size goes up, which is exactly what Exercise 3 measures directly.

**Quality gap.** A 3-8B local model is genuinely useful for drafts, simple classification, quick rewrites, and answering questions about text you hand it directly. It is noticeably weaker than a frontier hosted model at deep multi-step reasoning, broad world knowledge, and long, tricky instructions — don't expect Gemini-level performance from a model 1/100th its size.

**When local wins:** private or sensitive data, throwaway experimentation where cost would add up, offline scenarios, and any task where "good enough, instantly, for free" beats "better, but online and metered."

**When to call Gemini instead:** anything requiring strong reasoning, up-to-date world knowledge, or where getting the answer right matters more than keeping the data local or the call free.

Knowing when to reach for which is itself an AI-engineer skill — Phase 8's RAG (Retrieval-Augmented Generation) project will actually let you pick, with a `--local` flag that switches between what you build here and Gemini.

## Exercises

Work through `exercises/` in order. Each file tells you what to do at the top.

- `01_ollama_api.py` — call `/api/generate` with raw `requests`, no SDK, and compute tokens/sec from the response.
- `02_local_chat.py` — build a real multi-turn, streaming chat loop with the `ollama` Python library; try it with Wi-Fi off.
- `03_model_bakeoff.py` — send the same 3 prompts to two local models (and optionally Gemini), rate quality yourself, and save a comparison table to CSV (Comma-Separated Values).

## Mini-project

See `PROJECT.md`. Do it only after all exercises pass.

## Resources

### Must (do these)
- [Ollama GitHub README](https://github.com/ollama/ollama) — the canonical command reference and REST API documentation; you'll come back to this repeatedly.
- [Ollama model library](https://ollama.com/library) — browse what's available to pull before you commit disk space to a download.

### Optional (go deeper)
- [r/LocalLLaMA](https://www.reddit.com/r/LocalLLaMA/) — search it for "which quantization method?" discussions; this is the community where local-LLM knowledge actually lives and gets debated in practice.
- [Hugging Face GGUF docs](https://huggingface.co/docs/hub/gguf) — a deeper explanation of the file format underneath every model you pull in this phase.

## Done when…

- [ ] Ollama is installed, running, and `ollama list` shows `llama3.2:3b` pulled.
- [ ] `python phase-07-local-llms/exercises/01_ollama_api.py` prints a response and a tokens/sec figure, ending with `All checks passed!`.
- [ ] `python phase-07-local-llms/exercises/02_local_chat.py` holds a multi-turn conversation that remembers earlier turns, and you've confirmed it works with Wi-Fi off.
- [ ] `python phase-07-local-llms/exercises/03_model_bakeoff.py` prints a results table and writes `exercises/outputs/bakeoff.csv`.
- [ ] You can explain, in your own words, why quantization makes local models practical and why your machine's CPU (not just its RAM) caps how large a model is worth running.
