# Mini-project: Offline Assistant

Do this after all three exercises in `exercises/` print `All checks passed!`.

## What you're building

A fully-offline CLI (Command-Line Interface) chat assistant, built on the Ollama patterns from this phase's exercises, that:

- Uses a model you've chosen deliberately for your own hardware (not just copied from the lesson — justify it in your README, per the size guidance in `LESSON.md` section 3).
- Has a **system prompt** defining an assistant persona (a name, a tone, maybe a specialty — e.g. "a terse code-review assistant" or "a patient writing coach"). This is the same system-prompt idea from Phase 6's Gemini chatbot, just running locally now.
- Persists **conversation memory to disk** (a JSON — JavaScript Object Notation — file is simplest) so a conversation survives you closing and reopening the terminal. On startup, load any existing history before the first prompt.
- Supports a `/model` command mid-conversation to hot-swap which Ollama model answers the next message (e.g. typing `/model qwen3:8b` switches from `llama3.2:3b` without restarting the program). Keep the same conversation history across the swap.
- Comes with a `README.md` (inside this project's own folder) documenting: which model(s) you chose and why, and the tokens/sec you actually measured for each (reuse the measuring approach from `03_model_bakeoff.py`).

## Suggested structure

```
phase-07-local-llms/
  project/
    assistant.py        # the CLI loop: load history, chat, /model command, save history
    history.json         # conversation memory (created at runtime -- don't hand-write this)
    README.md            # your model choice + measured tokens/sec
```

(`history.json` is runtime output, not something to commit carefully-crafted — a fresh run should be able to recreate it from nothing.)

## Steps

1. Pick your primary model based on `LESSON.md`'s hardware table and your own `02_hardware_check.py` output from Phase 0. Pull it (and, if you want a `/model` swap target, a second one).
2. Write `assistant.py`: on startup, check Ollama is reachable (same pattern as the exercises — clear instructions and a clean exit if it isn't), load `history.json` if it exists (else start with just your system prompt), then loop: read user input, handle `/model <name>` as a special command (switch which model answers next, print a confirmation, and `continue` the loop without sending anything to the model), otherwise send the message with streaming output like `02_local_chat.py`, then save the updated history to `history.json` after every turn (so a crash mid-conversation doesn't lose everything before it).
3. Measure tokens/sec for at least one real exchange with each model you support, using the same `eval_count` / `eval_duration` math from `01_ollama_api.py` (or the word-count approximation from `03_model_bakeoff.py` if you're using the `ollama.chat()` library call instead of raw `/api/generate`).
4. Write `README.md`: your chosen model(s), why (tie it back to your actual RAM — Random-Access Memory — and CPU — Central Processing Unit — from Phase 0), and the tokens/sec you measured.
5. **Prove it's actually offline:** turn off Wi-Fi (or unplug Ethernet), run a full conversation including a `/model` swap, and confirm it works exactly the same as with a connection.

## Acceptance criteria

- [ ] `assistant.py` runs as a CLI loop and holds a multi-turn conversation with a defined persona (system prompt).
- [ ] Conversation history persists to disk and reloads correctly after closing and reopening the program.
- [ ] `/model <name>` switches the active model mid-conversation without losing history.
- [ ] **Demonstrably works with Wi-Fi off** — this is the acceptance bar for "offline assistant," not optional polish.
- [ ] `README.md` documents your model choice, your reasoning, and measured tokens/sec.

## Stretch goal

You're a MERN (MongoDB, Express, React, Node.js) developer — put that to use. Expose the assistant via a small Flask endpoint on your local network (LAN — Local Area Network) instead of only a terminal loop, then build a React chat UI (User Interface) on top of it, calling your Flask endpoint the same way you'd call any REST (Representational State Transfer) API (Application Programming Interface) from a React app. This isn't required to finish the phase, but it's a natural way to turn this exercise into something demo-able.
