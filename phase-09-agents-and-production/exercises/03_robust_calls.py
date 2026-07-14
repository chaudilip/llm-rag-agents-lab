"""
Exercise 3: Robust calls (retries, timeouts, structured logging)
===================================================================

What this teaches:
    Exercises 1 and 2 called Gemini directly, with no safety net -- fine for
    learning, not fine for anything that runs unattended. This exercise
    wraps a Gemini call with the three things every production AI call
    needs:

      1. **Retries with exponential backoff**, via the `tenacity` library --
         but ONLY for errors worth retrying. A `429` (rate limit / quota
         exceeded) or a `5xx` (server-side failure) is often transient --
         retrying after a short wait can succeed. A `400` (bad request --
         your prompt or config was malformed) will fail identically every
         time; retrying it just wastes time and quota. Knowing which
         errors to retry is as important as retrying at all.
      2. **A timeout**, so a hung connection fails loudly after 30 seconds
         instead of blocking your program forever.
      3. **Structured logging**, one JSON (JavaScript Object Notation)
         object per call, written as a line to `exercises/outputs/calls.log`
         -- this file format is called JSON Lines (JSONL): one complete,
         independently-parseable JSON object per line, instead of one big
         JSON array. It's the standard shape for streaming/appendable logs,
         because you can append a new line without ever re-reading or
         re-writing the whole file. Every call logs: timestamp, model name,
         latency in milliseconds, input/output token counts (from the
         response's `usage_metadata`), and whether it succeeded or the
         error message if it didn't. This is the same discipline a backend
         team applies to every outbound API call in production -- you
         cannot debug "why did costs spike" or "why did users see errors at
         3pm" without a log like this.

How to run it:
    python phase-09-agents-and-production/exercises/03_robust_calls.py

What success looks like:
    Offline checks (the retry-vs-don't-retry decision, the log-line
    formatter) run first and need no API key or network access. Then, if
    `GEMINI_API_KEY` is set, the script makes one deliberately-broken call
    (a bad API key, to prove failures get logged and non-retryable errors
    don't waste 3 attempts) and one real call, and checks
    `exercises/outputs/calls.log` for one JSON line per call. Ends with:
        All checks passed!

If this fails:
    - `GEMINI_API_KEY` is not set -> the script prints setup instructions
      and exits cleanly (exit code 0, no traceback) after the offline
      checks. Get a free key at https://aistudio.google.com/apikey.
    - `429 RESOURCE_EXHAUSTED` on the REAL call (not the deliberately-broken
      one) -> you've hit the free tier's requests-per-minute limit for
      real. This is exactly what the retry logic is for -- it should wait
      and retry automatically, up to 3 attempts. If it still fails after
      3 attempts, wait 60 seconds and re-run the script.
    - `404` model-not-found -> model names rotate; check
      https://ai.google.dev/gemini-api/docs/models and update `MODEL_NAME`.
    - `exercises/outputs/` doesn't exist -> it's created automatically the
      first time a call is logged; if it's missing after a run, check
      `_log_call` was actually reached (not skipped by an earlier crash).
    - `NotImplementedError: TODO ...` -> implement that function first.
"""

import json
import os
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

from google import genai
from google.genai import errors, types
from tenacity import retry, retry_if_exception, stop_after_attempt, wait_exponential

MODEL_NAME = "gemini-2.5-flash"
TIMEOUT_MS = 30_000  # 30 seconds -- never let a hung connection block forever

OUTPUTS_DIR = Path(__file__).parent / "outputs"
LOG_PATH = OUTPUTS_DIR / "calls.log"


def _is_retryable_error(exc: BaseException) -> bool:
    """
    TODO 1: Return True only for errors worth retrying: HTTP 429 (rate
    limit / quota exceeded) or any 5xx (server-side failure). Return False
    for everything else -- in particular, a 400-series error (bad request,
    invalid argument, bad API key) must NOT be retried, since it will fail
    identically on every attempt and retrying just burns time and quota.

    Rules:
      - If `exc` is NOT an instance of `google.genai.errors.APIError`
        (imported above as `errors.APIError`), return False -- we only
        know how to classify Gemini API errors this way; anything else
        (a bug in our own code, for instance) should surface immediately,
        not be silently retried.
      - If it IS an `errors.APIError`, check `exc.code` (an int HTTP status
        code): return True if `exc.code == 429` or `exc.code >= 500`,
        otherwise False.

    Hint: this function should NOT be decorated with anything -- it's a
    plain predicate that `tenacity`'s `retry_if_exception(...)` calls for
    you (see `_generate_with_retry` below).
    """
    raise NotImplementedError(
        "TODO 1: implement _is_retryable_error checking exc.code against 429/5xx"
    )


@retry(
    stop=stop_after_attempt(3),
    wait=wait_exponential(multiplier=1, min=1, max=10),
    retry=retry_if_exception(_is_retryable_error),
    reraise=True,
)
def _generate_with_retry(client: genai.Client, prompt: str) -> types.GenerateContentResponse:
    """
    Given code -- not a TODO. This is the function `tenacity` wraps:
    up to 3 attempts total, waiting 1s/2s/4s (capped at 10s) between
    retries, but ONLY retrying when `_is_retryable_error` says so.
    `reraise=True` means that after the final failed attempt, the
    ORIGINAL exception is raised (not `tenacity`'s own wrapper exception)
    -- so callers see the real `errors.APIError` they'd expect.
    """
    return client.models.generate_content(
        model=MODEL_NAME,
        contents=prompt,
        config=types.GenerateContentConfig(
            http_options=types.HttpOptions(timeout=TIMEOUT_MS),
        ),
    )


def _log_call(entry: dict) -> None:
    """
    TODO 2: Append `entry` as one line of JSON to `LOG_PATH`, creating
    `OUTPUTS_DIR` first if it doesn't exist yet.

    Rules:
      - `OUTPUTS_DIR.mkdir(parents=True, exist_ok=True)` before writing.
      - Open `LOG_PATH` in append mode (`"a"`), UTF-8 (Unicode Transformation
        Format, 8-bit -- the standard text encoding) encoded.
      - Write `json.dumps(entry)` followed by a newline -- ONE call's data
        per line, no pretty-printing/indentation (that would break the
        "one JSON object per line" JSONL format).
    """
    raise NotImplementedError(
        "TODO 2: implement _log_call appending one JSON line to LOG_PATH"
    )


def call_gemini(client: genai.Client, prompt: str) -> str:
    """
    TODO 3: Call Gemini through `_generate_with_retry`, time it, and log
    exactly one entry to `calls.log` regardless of success or failure.

    Rules:
      - Record `start = time.monotonic()` before calling.
      - Call `response = _generate_with_retry(client, prompt)`.
      - On success:
          - `latency_ms = round((time.monotonic() - start) * 1000)`.
          - Read `usage = response.usage_metadata`; pull
            `usage.prompt_token_count` (input tokens) and
            `usage.candidates_token_count` (output tokens). These can be
            `None` on some responses -- fall back to `0` with
            `getattr(usage, "prompt_token_count", None) or 0` (same for
            the other field) so logging never crashes on a missing count.
          - Build an entry dict with keys: `"timestamp"` (use
            `datetime.now(timezone.utc).isoformat()`), `"model"`
            (`MODEL_NAME`), `"latency_ms"`, `"input_tokens"`,
            `"output_tokens"`, `"ok"` (`True`), `"error"` (`None`).
          - Call `_log_call(entry)`, then return `response.text`.
      - On failure (catch `Exception as exc` -- after 3 retries have
        already been exhausted by `_generate_with_retry`, whatever
        exception comes out is final):
          - Still compute `latency_ms` the same way.
          - Build an entry dict with the same keys, but
            `"input_tokens": None`, `"output_tokens": None`, `"ok": False`,
            `"error": str(exc)`.
          - Call `_log_call(entry)`, then RE-RAISE the exception (`raise`)
            -- logging a failure must never hide it from the caller.
    """
    raise NotImplementedError(
        "TODO 3: implement call_gemini wrapping _generate_with_retry with timing and logging"
    )


def _print_setup_instructions() -> None:
    print("GEMINI_API_KEY is not set.\n")
    print("This part of the exercise needs a free Gemini API key to run the live calls.")
    print("Setup:")
    print("  1. Get a free key: https://aistudio.google.com/apikey")
    print("  2. Set it for this PowerShell session:")
    print('       $env:GEMINI_API_KEY = "your-key-here"')
    print("  3. Re-run:")
    print("       python phase-09-agents-and-production/exercises/03_robust_calls.py")


if __name__ == "__main__":
    print("=== Robust calls self-check ===\n")

    # --- Offline checks: no API key or network needed. ---
    # Constructing these error objects directly exercises the classifier
    # without making any real HTTP call.
    rate_limited = errors.ClientError(429, {"error": {"message": "quota exceeded", "status": "RESOURCE_EXHAUSTED"}})
    bad_request = errors.ClientError(400, {"error": {"message": "invalid argument", "status": "INVALID_ARGUMENT"}})
    server_down = errors.ServerError(503, {"error": {"message": "unavailable", "status": "UNAVAILABLE"}})
    not_an_api_error = ValueError("some unrelated bug")

    assert _is_retryable_error(rate_limited) is True, "429 should be retryable"
    assert _is_retryable_error(server_down) is True, "503 should be retryable"
    assert _is_retryable_error(bad_request) is False, "400 should NOT be retryable"
    assert _is_retryable_error(not_an_api_error) is False, "non-APIError should NOT be retryable"
    print("OK _is_retryable_error retries only on 429/5xx, never on 400s or unrelated errors")

    if LOG_PATH.exists():
        LOG_PATH.unlink()  # start each run with a clean log for a deterministic check
    _log_call({"timestamp": "test", "model": MODEL_NAME, "latency_ms": 1, "ok": True, "error": None})
    assert LOG_PATH.exists(), "expected _log_call to create the outputs dir and log file"
    logged_line = LOG_PATH.read_text(encoding="utf-8").strip().splitlines()[-1]
    parsed = json.loads(logged_line)  # raises if this isn't valid JSON
    assert parsed["ok"] is True
    print("OK _log_call writes one valid JSON line per call")

    # --- Live checks: need GEMINI_API_KEY. ---
    if not os.environ.get("GEMINI_API_KEY"):
        _print_setup_instructions()
        sys.exit(0)

    lines_before = len(LOG_PATH.read_text(encoding="utf-8").splitlines())

    # Simulate a failure: an intentionally invalid API key. This should
    # fail fast (an auth error is a 400-series error, not retryable) and
    # still produce exactly one logged entry with ok=False.
    print("Simulating a failure with a deliberately invalid API key...")
    broken_client = genai.Client(api_key="invalid-key-for-testing-only")
    try:
        call_gemini(broken_client, "This call should fail.")
        raise AssertionError("expected the broken client's call to raise, but it succeeded")
    except AssertionError:
        raise
    except Exception as exc:  # noqa: BLE001 -- any failure here is expected and desired
        print(f"OK the broken-key call failed as expected: {exc}")

    # A real, successful call.
    print("\nMaking a real call with the real GEMINI_API_KEY...")
    client = genai.Client()
    answer = call_gemini(client, "Say 'hello' and nothing else.")
    print(f"Response: {answer!r}")

    lines_after = LOG_PATH.read_text(encoding="utf-8").splitlines()
    assert len(lines_after) == lines_before + 2, (
        f"expected 2 new log lines (1 failure + 1 success), got {len(lines_after) - lines_before}"
    )
    last_entry = json.loads(lines_after[-1])
    assert last_entry["ok"] is True
    assert last_entry["model"] == MODEL_NAME
    assert isinstance(last_entry["input_tokens"], int) and last_entry["input_tokens"] > 0
    print("OK one JSON log line was written per call, including token counts")

    print("\nAll checks passed!")
