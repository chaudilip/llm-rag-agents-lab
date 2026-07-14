"""
Exercise 2: Prompt lab
====================================

What this teaches:
    The same task, run through four different prompting techniques, so you
    can see the differences with your own eyes instead of taking them on
    faith: zero-shot (just ask), few-shot (show examples), role + format
    (assign a persona and a strict output shape), and chain-of-thought (ask
    the model to reason step by step first). This is section 3 of
    LESSON.md turned into code.

    The fixed task for all four variants: extract the action items from a
    messy meeting note (MEETING_NOTE below).

How to run it:
    python phase-06-llm-apis-gemini/exercises/02_prompt_lab.py

What success looks like:
    - Four sections printed, one per prompt variant, each showing the
      prompt technique's name and the model's response.
    - A final line: "All checks passed!"
    - You've filled in the TODO 5 ranking comment block at the bottom of
      this file with your own opinion, based on what you actually saw
      printed -- that's the real deliverable of this exercise, not the
      code passing.

If this fails:
    - GEMINI_API_KEY is not set -> this script prints setup instructions
      and exits cleanly (exit code 0) -- see phase-00-setup/LESSON.md,
      section 4.
    - HTTP (HyperText Transfer Protocol) 429 / "RESOURCE_EXHAUSTED" ->
      free-tier rate limit. This exercise makes four separate API
      (Application Programming Interface) calls, so it burns through a
      per-minute quota faster than Exercise 1. Wait a minute and re-run.
      See https://ai.google.dev/gemini-api/docs/rate-limits
    - "model not found" for "gemini-2.5-flash" -> model names rotate; check
      https://ai.google.dev/gemini-api/docs/models and update MODEL_NAME.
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


# A deliberately messy, realistic meeting note -- run-on sentences, no
# structure, action items buried inside chatter. This is the fixed input
# every prompt variant below has to work with.
MEETING_NOTE = """
ok so recap of the sync -- Priya said the staging deploy is still broken,
she thinks it's the env var rename from last sprint, someone (maybe Dev?)
needs to go check the pipeline config before end of day tomorrow. also
we spent way too long debating the pricing page copy again, marketing
wants "starting at $9" and eng thinks that's misleading given usage caps,
punting that to Thursday's meeting with Marketing lead. Raj mentioned the
Q3 numbers deck is due to leadership Friday morning and he hasn't started
it, he's going to block out time Wednesday afternoon for it. also a
reminder (not really an action, just fyi) that the office is closed
Monday for the holiday. last thing -- Priya also asked if someone could
review her PR #482 before it gets stale, no specific deadline mentioned
but she said "soon-ish".
""".strip()


def zero_shot_prompt(note: str) -> str:
    """
    TODO 1: Return a prompt string that plainly asks the model to extract
    the action items from `note`, with no examples and no format
    instructions. This is the baseline every other variant is compared
    against.
    """
    raise NotImplementedError("TODO 1: build a plain zero-shot prompt")


def few_shot_prompt(note: str) -> str:
    """
    TODO 2: Return a prompt that shows 1-2 worked examples (a short
    example meeting note, followed by its correct action-item extraction)
    before asking the model to do the same for `note`.

    Hints:
      - Keep your example note short (2-3 sentences) so the prompt stays
        readable -- the point is showing the *pattern* of input -> output,
        not writing a second essay.
    """
    raise NotImplementedError("TODO 2: build a few-shot prompt with 1-2 worked examples")


def role_and_format_prompt(note: str) -> str:
    """
    TODO 3: Return a prompt that assigns the model a role (e.g. "You are
    an executive assistant who never misses a follow-up") AND specifies an
    exact output format, for example:
        Owner: <name or 'unassigned'>
        Task: <one line>
        Due: <date or 'not specified'>
    for each action item found in `note`.
    """
    raise NotImplementedError("TODO 3: build a role + strict-format prompt")


def chain_of_thought_prompt(note: str) -> str:
    """
    TODO 4: Return a prompt that asks the model to reason step by step
    before giving its final answer -- for example: "First, list every
    sentence in the note that implies someone needs to do something.
    Second, for each one, identify who owns it and any deadline mentioned.
    Third, write the final action item list." Ask it to show that
    reasoning, then give a clearly labeled final list.
    """
    raise NotImplementedError("TODO 4: build a chain-of-thought prompt")


def _is_rate_limit_error(exc: Exception) -> bool:
    text = str(exc)
    return "429" in text or "RESOURCE_EXHAUSTED" in text


if __name__ == "__main__":
    print("=== Prompt lab: extracting action items, 4 ways ===\n")

    try:
        client = genai.Client()

        variants = {
            "1. Zero-shot": zero_shot_prompt(MEETING_NOTE),
            "2. Few-shot": few_shot_prompt(MEETING_NOTE),
            "3. Role + format": role_and_format_prompt(MEETING_NOTE),
            "4. Chain-of-thought": chain_of_thought_prompt(MEETING_NOTE),
        }

        # Every variant's prompt must actually be a non-empty, distinct
        # string -- catches "just returned the note itself" or "copy-pasted
        # the same prompt for every variant" bugs before spending API quota.
        prompt_texts = list(variants.values())
        assert all(isinstance(p, str) and p.strip() for p in prompt_texts), (
            "Every prompt-building function must return a non-empty string"
        )
        assert len(set(prompt_texts)) == len(prompt_texts), (
            "Each of the 4 prompt variants should be textually different -- "
            "double check you didn't reuse one prompt for multiple variants"
        )
        print("OK all 4 prompt variants are non-empty and distinct\n")

        responses = {}
        for label, prompt in variants.items():
            config = types.GenerateContentConfig(temperature=0)
            response = client.models.generate_content(
                model=MODEL_NAME, contents=prompt, config=config
            )
            responses[label] = response.text
            print(f"--- {label} ---")
            print(response.text)
            print()

        assert all(isinstance(r, str) and r.strip() for r in responses.values()), (
            "Every variant should produce a non-empty response"
        )
        print("OK all 4 variants produced a non-empty response")

        print("\nAll checks passed!")

    except NotImplementedError:
        raise
    except Exception as exc:  # noqa: BLE001
        if _is_rate_limit_error(exc):
            print(
                "\nHit the free tier's rate limit (HTTP 429 / RESOURCE_EXHAUSTED).\n"
                "This exercise makes 4 API calls back to back, so it's an easy way\n"
                "to hit a per-minute quota. Wait a minute and re-run.\n"
                "See https://ai.google.dev/gemini-api/docs/rate-limits"
            )
            sys.exit(0)
        raise


# ============================================================================
# TODO 5 (deliverable): after running this file and reading all four
# responses above, fill in your own ranking below, best to worst, for THIS
# specific task (extracting action items from a messy meeting note) -- not
# a general ranking of prompting techniques. One sentence of "why" each.
#
# My ranking:
#   1. <variant name> -- <why it worked best for this task>
#   2. <variant name> -- <why>
#   3. <variant name> -- <why>
#   4. <variant name> -- <why>
#
# Note: for a well-defined extraction task like this one, it's common for
# "role + format" or "few-shot" to win, and for chain-of-thought to add
# little value (it shines more on tasks that need multi-step arithmetic or
# logic, not simple extraction) -- but confirm that against what you
# actually saw printed above, don't just assume it.
# ============================================================================
