# Mini-project: Machine dossier

Do this after both exercises in `exercises/` print `All checks passed!`.

## What you're building

A one-page `MACHINE.md` file at the **repo root** (`D:\Dilip\ai-learning\MACHINE.md`, i.e. one level above this `phase-00-setup/` folder) that documents your actual machine, your local-model plan for Phase 7, and confirmation that your dev environment works. Future-you (and Phase 7) will read this instead of re-running the hardware check from scratch.

## Steps

1. Run the hardware check and read its output carefully:

   ```powershell
   python phase-00-setup/exercises/02_hardware_check.py
   ```

2. Create `MACHINE.md` at the repo root with these sections:

   - **Specs** — RAM, CPU, GPU, free disk, exactly as reported by the script (copy the printed values).
   - **Local-model plan** — the model list `recommend_models()` returned for your RAM, plus one sentence on what you expect performance to feel like (snappy / workable / slow-but-usable) based on this lesson's guidance.
   - **Confirmations** — a small checklist, checked off:
     - [ ] `.venv` created and activates without error
     - [ ] `GEMINI_API_KEY` set (confirmed `SET` via `01_env_check.py` in a new terminal)
     - [ ] Ollama installed (`ollama --version` runs without error)
     - [ ] Both exercises in `phase-00-setup/exercises/` print `All checks passed!`

3. Double-check `MACHINE.md` does **not** contain your actual API key — only the word `SET` or `NOT SET`.

## Acceptance criteria

- [ ] `MACHINE.md` exists at the repo root (not inside `phase-00-setup/`).
- [ ] It has all three sections: Specs, Local-model plan, Confirmations.
- [ ] The model list in "Local-model plan" matches what `recommend_models()` actually returned for your RAM — not copied from the lesson's example.
- [ ] All four confirmation checkboxes are checked.
- [ ] No API key value appears anywhere in the file.
