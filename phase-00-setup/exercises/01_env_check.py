"""
Exercise 1: Environment check
==============================

What this teaches:
    How to check a program's runtime environment defensively, the way real
    tools do: verifying the interpreter version before relying on newer
    language features, and checking whether a required secret (an API key)
    is configured — without ever printing the secret's value.

How to run it:
    python phase-00-setup/exercises/01_env_check.py

What success looks like:
    - A line confirming your Python version is new enough, prefixed with a
      checkmark: "OK Python version: 3.13.x"
    - A line showing "GEMINI_API_KEY: SET" or "GEMINI_API_KEY: NOT SET"
      (NOT SET is fine at this point if you haven't done the "Getting your
      free Gemini API key" section of LESSON.md yet).
    - A final line: "All checks passed!"

If this fails:
    - "Python version too old" -> install Python 3.11+ (this repo targets
      3.13) and make sure your activated .venv was created with that
      interpreter: `python --version` should show 3.11 or newer.
    - GEMINI_API_KEY prints "NOT SET" -> that's expected until you complete
      LESSON.md section 4 ("Getting your free Gemini API key"). Run
      `setx GEMINI_API_KEY "your-key"` in PowerShell, then open a NEW
      terminal window and re-run this script.
"""

import os
import sys


def check_python(min_major=3, min_minor=11) -> bool:
    """
    TODO 1: Return True if the currently running Python interpreter is at
    least version `min_major`.`min_minor`, otherwise return False.

    Hints:
      - `sys.version_info` is a named tuple: (major, minor, micro, ...).
      - Tuples compare element-by-element, so you can compare
        `sys.version_info` directly against `(min_major, min_minor)`
        without unpacking anything yourself.
    """
    try:
        currSys = sys.version_info
        if(currSys.major >= min_major and currSys.minor >= min_minor):
            return True
        else:
            return False
    except Exception as e:
        raise NotImplementedError("TODO 1: implement check_python using sys.version_info")


def gemini_key_status():
    """
    Returns the string "SET" if the GEMINI_API_KEY environment variable is
    present and non-empty, otherwise "NOT SET". Never returns or prints the
    key's actual value — that's the whole point of this check.
    """
    return "SET" if os.environ.get("GEMINI_API_KEY") else "NOT SET"


if __name__ == "__main__":
    print("=== Environment check ===\n")

    version_ok = check_python(3, 11)
    assert version_ok is True, (
        f"Python version too old: {sys.version.split()[0]}. "
        "This repo targets Python 3.11+ (3.13 recommended)."
    )
    print(f"OK Python version: {sys.version.split()[0]}")

    status = gemini_key_status()
    print(f"GEMINI_API_KEY: {status}")
    if status == "NOT SET":
        print(
            "  (Not set yet is fine for now -- see LESSON.md section 4, "
            "'Getting your free Gemini API key'.)"
        )

    print("\nAll checks passed!")
