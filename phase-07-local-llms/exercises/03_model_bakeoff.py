"""
Exercise 3: Model bakeoff -- local models vs. each other (and optionally Gemini)
====================================================================================

What this teaches:
    Numbers you can compare, instead of a vibe. This sends the same 3
    prompts (a summary, a code task, a reasoning puzzle) to two local Ollama
    models, times each response, and asks you to rate quality yourself
    (1-5). That turns "the bigger model feels slower" into an actual
    tokens/sec (tokens per second) figure, and turns "is the bigger model
    even worth it on my hardware?" into a table you can look at.
    Optionally, if you have a free Gemini API (Application Programming
    Interface) key set up (Phase 6), this also adds one hosted-model data
    point so you can see how far local is from the cloud.

How to run it:
    1. Make sure Ollama is running, then pull both models this file compares:
           ollama pull llama3.2:3b
           ollama pull qwen3:8b
    2. (Optional) set the GEMINI_API_KEY environment variable to also
       include Gemini in the comparison (see Phase 0's 01_env_check.py for
       how that variable gets set). If it's unset, this script skips the
       Gemini step automatically -- no error, no crash. This file uses
       gemini-2.5-flash; model names rotate over time -- check
       https://ai.google.dev/gemini-api/docs/models for current ones.
    3. Run:
           python phase-07-local-llms/exercises/03_model_bakeoff.py
    4. When prompted, rate each response from 1 (bad) to 5 (great).

What success looks like:
    - "All checks passed!" prints after the pure-logic self-check (table
      math and CSV -- Comma-Separated Values -- writing, tested against
      fixed fake data, no live model calls).
    - Then, if Ollama is reachable: a results table prints to the terminal
      -- one row per (model, prompt) pair, with latency in seconds,
      estimated tokens/sec, and your quality rating.
    - The same table is saved as exercises/outputs/bakeoff.csv next to this
      file. That outputs/ folder is git-ignored -- your bakeoff results are
      local scratch data, not repo content.

If this fails:
    - "Ollama not reachable" -> is `ollama serve` (or the desktop app)
      running?
    - An error mentioning "model ... not found" -> pull both models listed
      in MODELS below first.
    - The Gemini step is silently skipped -> expected if GEMINI_API_KEY
      isn't set; that comparison is optional.
    - qwen3:8b feels much slower than llama3.2:3b -> that's the point of
      this exercise. Larger models take longer per token on CPU (Central
      Processing Unit)-only hardware -- you're measuring that gap directly,
      not imagining it.
"""

import csv
import os
import sys
import time
from pathlib import Path

import ollama
import requests

MODELS = ["llama3.2:3b", "qwen3:8b"]
OLLAMA_BASE_URL = "http://localhost:11434"
OUTPUT_DIR = Path(__file__).parent / "outputs"
OUTPUT_CSV = OUTPUT_DIR / "bakeoff.csv"

# The 3 prompts every model answers: a summary, a code task, a reasoning
# puzzle. Provided as-is -- no TODO here, the exercise is in comparing
# answers, not writing prompts.
PROMPTS = {
    "summary": (
        "Summarize the following in one sentence: 'The transformer "
        "architecture, introduced in the 2017 paper Attention Is All You "
        "Need, replaced recurrent neural networks in most natural language "
        "processing tasks by letting every token attend to every other "
        "token directly, which parallelizes far better on modern hardware.'"
    ),
    "code": (
        "Write a Python function `is_palindrome(s: str) -> bool` that "
        "returns True if a string reads the same forwards and backwards, "
        "ignoring case and spaces. Only output the function."
    ),
    "reasoning": (
        "A farmer has 17 sheep. All but 9 die. How many sheep does the "
        "farmer have left? Answer with just the number and a one-sentence "
        "explanation."
    ),
}


def is_ollama_running(base_url: str = OLLAMA_BASE_URL, timeout: float = 2.0) -> bool:
    """
    Return True if Ollama's API answers at base_url, False otherwise.
    Already implemented -- not a TODO, see Exercise 1 for the same check.
    """
    try:
        resp = requests.get(f"{base_url}/api/tags", timeout=timeout)
        return resp.status_code == 200
    except requests.exceptions.RequestException:
        return False


def call_local_model(model: str, prompt: str) -> dict:
    """
    TODO 1: Call ollama.chat(model=model, messages=[{"role": "user",
    "content": prompt}]) and time it (use time.perf_counter() immediately
    before and immediately after the call, and subtract).

    Return a dict:
        {
            "text": <the reply string -- response["message"]["content"]>,
            "latency_sec": <float, end time minus start time>,
        }
    """
    raise NotImplementedError("TODO 1: call ollama.chat, time it, return text + latency")


def call_gemini(prompt: str) -> dict | None:
    """
    TODO 2: Optional Gemini call.

    If the GEMINI_API_KEY environment variable is NOT set, return None
    immediately -- and do not import google.genai at all in that case, so
    this stays fully optional (no import error if google-genai isn't
    installed and you never asked for the Gemini comparison).

    If GEMINI_API_KEY IS set:
        - import the SDK lazily, inside this function:
              from google import genai
        - create a client: client = genai.Client()  (it reads
          GEMINI_API_KEY from the environment itself)
        - time a call the same way as call_local_model:
              response = client.models.generate_content(
                  model="gemini-2.5-flash", contents=prompt
              )
        - return {"text": response.text, "latency_sec": <float>}

    If the import fails (google-genai not installed) or the API call raises
    any exception, print a one-line warning (e.g. "Skipping Gemini: <why>")
    and return None -- never let the optional step crash the whole bakeoff.
    """
    raise NotImplementedError("TODO 2: optionally call Gemini, or return None")


def tokens_per_second(text: str, latency_sec: float) -> float:
    """
    TODO 3: Estimate tokens/sec for a plain-text reply.

    Ollama's chat() response here doesn't hand you an exact token count the
    way /api/generate did in Exercise 1, so approximate: split `text` on
    whitespace, count the words, divide by latency_sec, and round to 1
    decimal place with round(..., 1).

    If latency_sec is 0, return 0.0 instead of dividing by zero.
    """
    raise NotImplementedError("TODO 3: approximate tokens/sec as word_count / latency_sec")


def write_csv(rows: list, path: Path = OUTPUT_CSV) -> None:
    """
    TODO 4: Write `rows` (a list of dicts, all sharing the same keys) to
    `path` as CSV (Comma-Separated Values).

    Steps:
        - path.parent.mkdir(parents=True, exist_ok=True) -- the outputs/
          folder won't exist on a fresh clone, so create it first.
        - Open `path` for writing (newline="", encoding="utf-8").
        - Use csv.DictWriter with fieldnames = list(rows[0].keys()).
        - Write the header row, then all data rows.
    """
    raise NotImplementedError("TODO 4: create outputs/ if needed, write rows as CSV")


def ask_quality_rating(model_name: str, prompt_name: str, text: str) -> int:
    """
    Already implemented -- not a TODO. Prints the response and asks the
    human at the keyboard for a 1-5 quality rating. This is I/O (Input/
    Output) plumbing, not the lesson's core skill.
    """
    print(f"\n--- {model_name} / {prompt_name} ---")
    print(text.strip())
    while True:
        raw = input("Your quality rating (1=bad ... 5=great): ").strip()
        if raw.isdigit() and 1 <= int(raw) <= 5:
            return int(raw)
        print("Please enter a whole number from 1 to 5.")


def print_table(rows: list) -> None:
    """
    Already implemented -- not a TODO. Prints `rows` as a simple aligned
    text table.
    """
    if not rows:
        print("(no results)")
        return
    headers = list(rows[0].keys())
    widths = {h: max(len(h), max(len(str(r[h])) for r in rows)) for h in headers}
    header_line = " | ".join(h.ljust(widths[h]) for h in headers)
    print(header_line)
    print("-" * len(header_line))
    for r in rows:
        print(" | ".join(str(r[h]).ljust(widths[h]) for h in headers))


def run_self_check() -> None:
    """
    Pure-logic self-check: no live model or network calls. Verifies
    tokens_per_second and write_csv against fixed fake data, then cleans up
    its own scratch file.
    """
    assert tokens_per_second("one two three four", 2.0) == 2.0
    assert tokens_per_second("one two three four", 0.0) == 0.0

    fake_rows = [
        {
            "model": "fake-model",
            "prompt": "summary",
            "latency_sec": 1.23,
            "tokens_per_sec": 4.5,
            "quality_1_to_5": 4,
        },
    ]
    selfcheck_path = OUTPUT_DIR / "_selfcheck_bakeoff.csv"
    write_csv(fake_rows, path=selfcheck_path)
    assert selfcheck_path.exists()
    with open(selfcheck_path, newline="", encoding="utf-8") as f:
        reader = list(csv.DictReader(f))
    assert reader[0]["model"] == "fake-model"
    selfcheck_path.unlink()  # clean up -- this file was only for the self-check

    print("All checks passed!")


if __name__ == "__main__":
    if not is_ollama_running():
        print(f"Ollama not reachable at {OLLAMA_BASE_URL}\n")
        print("To fix this:")
        print("  1. Install Ollama:    https://ollama.com/download")
        print("  2. Start it:          run the Ollama app, or `ollama serve` in a terminal")
        print("  3. Pull both models:")
        for m in MODELS:
            print(f"        ollama pull {m}")
        print("\nThen re-run this script for the live bakeoff.")
        sys.exit(0)

    print("=== Self-check (pure logic, no live model calls) ===")
    run_self_check()

    print("\n=== Model bakeoff ===")
    gemini_key_set = bool(os.environ.get("GEMINI_API_KEY"))
    if not gemini_key_set:
        print("(GEMINI_API_KEY not set -- skipping the optional Gemini comparison.)")

    results = []
    for prompt_name, prompt_text in PROMPTS.items():
        for model in MODELS:
            call = call_local_model(model, prompt_text)
            tps = tokens_per_second(call["text"], call["latency_sec"])
            rating = ask_quality_rating(model, prompt_name, call["text"])
            results.append({
                "model": model,
                "prompt": prompt_name,
                "latency_sec": round(call["latency_sec"], 2),
                "tokens_per_sec": tps,
                "quality_1_to_5": rating,
            })

        if gemini_key_set:
            gemini_call = call_gemini(prompt_text)
            if gemini_call is not None:
                tps = tokens_per_second(gemini_call["text"], gemini_call["latency_sec"])
                rating = ask_quality_rating("gemini-2.5-flash", prompt_name, gemini_call["text"])
                results.append({
                    "model": "gemini-2.5-flash",
                    "prompt": prompt_name,
                    "latency_sec": round(gemini_call["latency_sec"], 2),
                    "tokens_per_sec": tps,
                    "quality_1_to_5": rating,
                })

    print("\n=== Results ===")
    print_table(results)
    write_csv(results)
    print(f"\nSaved: {OUTPUT_CSV}")
