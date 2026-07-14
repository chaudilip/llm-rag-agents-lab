"""
Exercise 1: Talking to Ollama's raw REST API
================================================

What this teaches:
    Ollama runs a local REST (Representational State Transfer) API on your
    own machine at http://localhost:11434 -- no internet connection and no
    API (Application Programming Interface) key required. Before reaching
    for the `ollama` Python library (Exercise 2), this file has you call
    that API the same way you'd call any HTTP (HyperText Transfer Protocol)
    API from a web app: build a JSON (JavaScript Object Notation) request
    body with `requests`, POST it, parse the JSON response. Seeing the raw
    shape once makes every SDK (Software Development Kit) you use afterward
    feel a lot less like magic.

How to run it:
    1. Install Ollama if you haven't already: https://ollama.com/download
    2. Start it: run the Ollama desktop app, or `ollama serve` in a terminal.
    3. Pull the model this phase uses:
           ollama pull llama3.2:3b
    4. Run:
           python phase-07-local-llms/exercises/01_ollama_api.py

What success looks like:
    - If Ollama isn't running (or the model isn't pulled), you get clear
      printed instructions -- never a crash / traceback.
    - Once TODO 1-3 are implemented: the model's reply to a test prompt
      prints, followed by a tokens/sec (tokens per second) figure, followed
      by "All checks passed!".

If this fails:
    - "Ollama not reachable" -> is `ollama serve` (or the desktop app)
      running? Check with `ollama list` in a separate terminal.
    - An error mentioning 404 or "model not found" -> make sure MODEL below
      matches something you've actually pulled (`ollama list` shows what's
      installed locally).
    - The response takes several seconds to appear before anything prints ->
      normal on CPU (Central Processing Unit)-only hardware -- there's no
      streaming here (this exercise uses "stream": False on purpose, to keep
      the raw HTTP shape simple), so nothing prints until the *entire* reply
      is done generating. Exercise 2 adds streaming.
"""

import sys

import requests

MODEL = "llama3.2:3b"
OLLAMA_BASE_URL = "http://localhost:11434"


def is_ollama_running(base_url: str = OLLAMA_BASE_URL, timeout: float = 2.0) -> bool:
    """
    Return True if Ollama's API answers at base_url, False otherwise.
    Uses GET /api/tags (the list of locally-pulled models) as a cheap health
    check -- already implemented, not a TODO, since every exercise in this
    phase needs this same check.
    """
    try:
        resp = requests.get(f"{base_url}/api/tags", timeout=timeout)
        return resp.status_code == 200
    except requests.exceptions.RequestException:
        return False


def build_generate_payload(model: str, prompt: str) -> dict:
    """
    TODO 1: Build and return the JSON request body for a POST to
    /api/generate. Required keys:

        "model"  -> the model name, e.g. "llama3.2:3b"
        "prompt" -> the prompt text
        "stream" -> False (get one complete response back instead of a
                    stream of partial chunks -- streaming is Exercise 2's job)

    Reference: https://github.com/ollama/ollama/blob/main/docs/api.md#generate-a-completion
    """
    raise NotImplementedError("TODO 1: build and return the request payload dict")


def generate(prompt: str, model: str = MODEL, base_url: str = OLLAMA_BASE_URL) -> dict:
    """
    TODO 2: POST build_generate_payload(model, prompt) as JSON to
    f"{base_url}/api/generate" using requests.post(...). Call
    .raise_for_status() on the response (so HTTP errors raise instead of
    failing silently), then return response.json() -- a dict that includes
    "response" (the generated text), "eval_count" (tokens generated), and
    "eval_duration" (generation time in nanoseconds).
    """
    raise NotImplementedError("TODO 2: POST the payload and return the parsed JSON response")


def tokens_per_second(result: dict) -> float:
    """
    TODO 3: Given the dict returned by generate(), compute tokens per
    second.

    Ollama reports:
        eval_count    -> number of tokens generated
        eval_duration -> time spent generating them, in NANOSECONDS
                          (1 second = 1,000,000,000 nanoseconds)

    Return eval_count / (eval_duration converted to seconds), as a float.
    If eval_count is 0 (or eval_duration is 0), return 0.0 instead of
    dividing by zero.
    """
    raise NotImplementedError("TODO 3: compute tokens/sec from eval_count and eval_duration")


if __name__ == "__main__":
    if not is_ollama_running():
        print(f"Ollama not reachable at {OLLAMA_BASE_URL}\n")
        print("To fix this:")
        print("  1. Install Ollama:   https://ollama.com/download")
        print("  2. Start it:         run the Ollama app, or `ollama serve` in a terminal")
        print("  3. Pull the model:   ollama pull llama3.2:3b")
        print("\nThen re-run this script.")
        sys.exit(0)

    print(f"=== Calling {MODEL} via the raw REST API ===\n")
    prompt = "In one sentence, explain what a REST API is to a beginner."
    result = generate(prompt)
    print("Prompt:  ", prompt)
    print("Response:", result["response"].strip())

    tps = tokens_per_second(result)
    eval_count = result.get("eval_count", 0)
    eval_seconds = result.get("eval_duration", 0) / 1_000_000_000
    print(f"\nGenerated {eval_count} tokens in {eval_seconds:.2f}s -> {tps:.1f} tokens/sec")

    print("\n=== Self-check ===")
    fake_result = {"eval_count": 100, "eval_duration": 2_000_000_000}  # 100 tokens in 2s
    assert tokens_per_second(fake_result) == 50.0
    assert tokens_per_second({"eval_count": 0, "eval_duration": 0}) == 0.0

    payload = build_generate_payload("llama3.2:3b", "hello")
    assert payload["model"] == "llama3.2:3b"
    assert payload["prompt"] == "hello"
    assert payload["stream"] is False

    print("All checks passed!")
