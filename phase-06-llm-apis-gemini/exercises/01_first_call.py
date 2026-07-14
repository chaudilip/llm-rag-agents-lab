"""
Exercise 1: Your first Gemini call
====================================

What this teaches:
    The smallest possible round trip to a hosted LLM (Large Language Model):
    create a client, send a prompt, read the text back. Then you'll send the
    same prompt twice more with different `temperature` settings (see
    Phase 05 for what temperature means) to see how it changes the output.

    Under the hood this is just an HTTPS (HyperText Transfer Protocol
    Secure) POST request with a JSON (JavaScript Object Notation) body --
    the `google-genai` SDK (Software Development Kit) just builds that
    request and parses the response for you, the same way `axios` or
    `fetch` wraps a raw HTTP (HyperText Transfer Protocol) call in
    JavaScript.

How to run it:
    python phase-06-llm-apis-gemini/exercises/01_first_call.py

What success looks like:
    - A one-sentence answer to "Explain what an API is in one sentence."
    - Two more answers to a creative prompt, one generated at
      temperature=0 and one at temperature=1.5 -- notice they may differ,
      and running the temperature=1.5 one twice may give two different
      answers, while temperature=0 tends to be far more repeatable.
    - A final line: "All checks passed!"

If this fails:
    - GEMINI_API_KEY is not set -> this script prints setup instructions
      and exits cleanly (exit code 0) -- see phase-00-setup/LESSON.md,
      section 4, "Getting your free Gemini API key."
    - HTTP 429 / "RESOURCE_EXHAUSTED" -> you've hit the free tier's rate
      limit (requests per minute or per day). This is expected on a free
      key, not a bug. Wait a minute (rate limits reset on a rolling
      window) and re-run. Check current limits at
      https://ai.google.dev/gemini-api/docs/rate-limits
    - "model not found" / 404 for "gemini-2.5-flash" -> Google rotates
      model names over time. Check the current list at
      https://ai.google.dev/gemini-api/docs/models and update MODEL_NAME
      below.
"""

import os
import sys

from google import genai
from google.genai import types

MODEL_NAME = "gemini-2.5-flash"

GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY")

if not GEMINI_API_KEY:
    print("GEMINI_API_KEY is not set.\n")
    print("This exercise needs a free Gemini API key to call the model.")
    print("Set it up once (see phase-00-setup/LESSON.md, section 4):")
    print('  1. Get a free key at https://aistudio.google.com')
    print('  2. In PowerShell:  setx GEMINI_API_KEY "your-key-here"')
    print("  3. Close and reopen your terminal, then re-run this script.")
    sys.exit(0)


def make_client() -> genai.Client:
    """
    TODO 1: Create and return a `genai.Client()`.

    Hints:
      - No arguments needed -- `genai.Client()` reads the GEMINI_API_KEY
        environment variable for you automatically. Never pass the key as
        a literal string here.
    """
    raise NotImplementedError("TODO 1: return genai.Client()")


def ask(client: genai.Client, prompt: str) -> str:
    """
    TODO 2: Call `client.models.generate_content(...)` with:
      - model=MODEL_NAME
      - contents=prompt
    and return the response's `.text` attribute (a plain string).
    """
    raise NotImplementedError("TODO 2: call client.models.generate_content and return .text")


def ask_with_temperature(client: genai.Client, prompt: str, temperature: float) -> str:
    """
    TODO 3: Same as `ask`, but pass a `config=types.GenerateContentConfig(
    temperature=temperature)` argument so you can control randomness.

    Hints:
      - `types.GenerateContentConfig` takes keyword arguments; you only
        need `temperature` for this exercise.
    """
    raise NotImplementedError(
        "TODO 3: call generate_content with a GenerateContentConfig(temperature=...)"
    )


def _is_rate_limit_error(exc: Exception) -> bool:
    """Best-effort check for a free-tier rate limit (HTTP 429) error."""
    text = str(exc)
    return "429" in text or "RESOURCE_EXHAUSTED" in text


if __name__ == "__main__":
    print("=== First Gemini call ===\n")

    try:
        client = make_client()

        answer = ask(client, "Explain what an API is in one sentence.")
        print(f"Q: Explain what an API is in one sentence.\nA: {answer}\n")

        assert isinstance(answer, str) and answer.strip(), (
            "Expected a non-empty string response from ask()"
        )
        print("OK response text is non-empty\n")

        creative_prompt = "Write a one-line tagline for a neighborhood coffee shop."
        cold = ask_with_temperature(client, creative_prompt, temperature=0)
        warm = ask_with_temperature(client, creative_prompt, temperature=1.5)

        print(f"Prompt: {creative_prompt}")
        print(f"  temperature=0.0  -> {cold}")
        print(f"  temperature=1.5  -> {warm}\n")

        assert isinstance(cold, str) and cold.strip(), "temperature=0 response was empty"
        assert isinstance(warm, str) and warm.strip(), "temperature=1.5 response was empty"
        print("OK both temperature variants returned non-empty text")

        print("\nAll checks passed!")

    except NotImplementedError:
        raise
    except Exception as exc:  # noqa: BLE001 -- top-level self-check, want to classify any failure
        if _is_rate_limit_error(exc):
            print(
                "\nHit the free tier's rate limit (HTTP 429 / RESOURCE_EXHAUSTED).\n"
                "This is expected behavior on a free key, not a bug -- wait a\n"
                "minute for the rolling window to reset, then re-run this script.\n"
                "See https://ai.google.dev/gemini-api/docs/rate-limits for current limits."
            )
            sys.exit(0)
        raise
