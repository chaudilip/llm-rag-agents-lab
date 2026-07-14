"""
Exercise 2: Multi-tool agent (search + read, with a path-traversal guard)
============================================================================

What this teaches:
    Exercise 1 gave the agent one "compute" tool (`calculator`) and one
    "ground truth" tool (`today`). Real agents usually also need
    "look things up" tools -- here, a tiny two-tool file-search system over
    `exercises/notes/` (3 sample Markdown notes are provided alongside this
    file):

      - `search_files(keyword)` -- like `grep -l` (list files whose content
        matches a keyword) -- tells the agent WHICH file has what it needs.
      - `read_file(name)` -- like `cat` -- returns that file's content so
        the agent can actually read it.

    This is the same two-step pattern a real retrieval tool uses (search,
    then fetch) -- Phase 8 (RAG, Retrieval-Augmented Generation) did this
    with embeddings and a vector database; here it's done with a plain
    keyword search, on purpose, so the AGENT LOOP is the thing you're
    practicing, not the retrieval technique.

    You'll also implement a path-traversal guard on `read_file`: it must
    refuse to open anything outside `exercises/notes/`, even if asked for
    `"../../secrets.txt"` or an absolute path. This is a real production
    concern, not academic -- any tool that turns a model-supplied string
    into a filesystem path is a potential path-traversal vulnerability if
    you don't constrain it. Treat every argument a model hands you as
    untrusted input, the same way you'd treat untrusted user input in a web
    app.

How to run it:
    python phase-09-agents-and-production/exercises/02_multi_tool_agent.py

What success looks like:
    Offline checks (search_files, read_file, the path-traversal guard) run
    first and need no API key. Then, if `GEMINI_API_KEY` is set, the agent
    is asked "Which note mentions the Q3 deadline and what is it?" -- watch
    the per-step trace as it calls `search_files`, then `read_file` on the
    match, then answers. Ends with:
        All checks passed!

If this fails:
    - `GEMINI_API_KEY` is not set -> the script prints setup instructions
      and exits cleanly (exit code 0, no traceback) after the offline
      checks. Get a free key at https://aistudio.google.com/apikey.
    - `429 RESOURCE_EXHAUSTED` / rate limit error -> free-tier
      requests-per-minute limit hit. Wait 60 seconds and re-run. See
      `03_robust_calls.py` for automated retry handling.
    - `404` model-not-found -> model names rotate; check
      https://ai.google.dev/gemini-api/docs/models and update `MODEL_NAME`.
    - The agent answers with the wrong note, or doesn't call `read_file`
      at all -> check your tool descriptions are specific enough (see
      `TOOLS` below) -- a vague description is the #1 cause of a model
      skipping or misusing a tool.
    - `NotImplementedError: TODO ...` -> implement that function first.
"""

import ast
import operator
import os
import sys
from datetime import date
from pathlib import Path

from google import genai
from google.genai import types

MODEL_NAME = "gemini-2.5-flash"
MAX_TURNS = 6  # one extra turn vs. Exercise 1 -- this agent needs search THEN read

NOTES_DIR = Path(__file__).parent / "notes"


# ---------------------------------------------------------------------------
# Tools carried over from Exercise 1 (calculator, today) -- same
# implementation, included so this file runs standalone.
# ---------------------------------------------------------------------------

_ALLOWED_BINOPS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Mod: operator.mod,
}
_ALLOWED_UNARYOPS = {
    ast.UAdd: operator.pos,
    ast.USub: operator.neg,
}


def _safe_eval(node: ast.AST) -> float:
    if isinstance(node, ast.Expression):
        return _safe_eval(node.body)
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
        return node.value
    if isinstance(node, ast.BinOp) and type(node.op) in _ALLOWED_BINOPS:
        left = _safe_eval(node.left)
        right = _safe_eval(node.right)
        return _ALLOWED_BINOPS[type(node.op)](left, right)
    if isinstance(node, ast.UnaryOp) and type(node.op) in _ALLOWED_UNARYOPS:
        return _ALLOWED_UNARYOPS[type(node.op)](_safe_eval(node.operand))
    raise ValueError(f"unsupported expression: {ast.dump(node)}")


def calculator(expression: str) -> dict:
    try:
        tree = ast.parse(expression, mode="eval")
        return {"result": _safe_eval(tree.body)}
    except Exception as exc:  # noqa: BLE001 -- tool errors go back to the model as data
        return {"error": str(exc)}


def today() -> dict:
    return {"date": date.today().isoformat()}


# ---------------------------------------------------------------------------
# New tools: search_files, read_file
# ---------------------------------------------------------------------------


def search_files(keyword: str) -> dict:
    """
    TODO 1: Search every `*.md` file directly inside `NOTES_DIR` (no
    subdirectories to worry about here) for a case-insensitive match of
    `keyword` anywhere in its text content, and return
    `{"matches": [<filenames that matched>, ...]}` (just the filenames,
    e.g. "project-status.md" -- not full paths, and sorted for a
    deterministic result).

    Rules:
      - Case-insensitive: searching "q3 deadline" must match a file
        containing "Q3 deadline".
      - If nothing matches, return `{"matches": []}` -- not an error. A
        keyword search finding zero results is a normal, valid outcome.

    Hints:
      - `NOTES_DIR.glob("*.md")` gives you each note file as a `Path`.
      - `path.read_text(encoding="utf-8")` reads a file's full text.
      - `keyword.lower() in content.lower()` is enough for this exercise.
    """
    raise NotImplementedError(
        "TODO 1: implement search_files using NOTES_DIR.glob('*.md') and a case-insensitive substring check"
    )


def read_file(name: str) -> dict:
    """
    TODO 2: Return `{"content": <full text of NOTES_DIR / name>}`.

    This function receives `name` from the MODEL -- treat it as untrusted
    input. Without a guard, a model (or a malicious prompt injected into
    a document it read earlier) could ask for `read_file("../../.env")` or
    `read_file("C:/Windows/System32/drivers/etc/hosts")` and your tool
    would happily hand back secrets or system files. Guard against this:

      - Build the candidate path: `candidate = (NOTES_DIR / name).resolve()`.
      - Confirm it's actually inside `NOTES_DIR`: resolve `NOTES_DIR` too
        (`notes_dir = NOTES_DIR.resolve()`) and check
        `candidate.is_relative_to(notes_dir)`. If that's `False`, return
        `{"error": "access denied: path escapes the notes directory"}`
        WITHOUT reading anything.
      - If the path is inside `NOTES_DIR` but the file doesn't exist,
        return `{"error": f"file not found: {name}"}`.
      - Otherwise read and return `{"content": candidate.read_text(encoding="utf-8")}`.

    Hints:
      - `Path.is_relative_to(other)` (Python 3.9+) is the modern, correct
        way to do this containment check -- do NOT just check
        `str(candidate).startswith(str(notes_dir))`, which can be fooled
        by sibling directories with a shared prefix (e.g. "notes-backup"
        vs "notes").
    """
    raise NotImplementedError(
        "TODO 2: implement read_file with a path-traversal guard using Path.resolve() and Path.is_relative_to()"
    )


TOOL_FUNCTIONS = {
    "calculator": lambda args: calculator(args["expression"]),
    "today": lambda args: today(),
    "search_files": lambda args: search_files(args["keyword"]),
    "read_file": lambda args: read_file(args["name"]),
}

TOOLS = types.Tool(
    function_declarations=[
        types.FunctionDeclaration(
            name="calculator",
            description="Evaluate a basic arithmetic expression using +, -, *, /, %, and parentheses.",
            parameters=types.Schema(
                type="OBJECT",
                properties={"expression": types.Schema(type="STRING", description="The expression to evaluate.")},
                required=["expression"],
            ),
        ),
        types.FunctionDeclaration(
            name="today",
            description="Return today's date in ISO 8601 format (YYYY-MM-DD).",
            parameters=types.Schema(type="OBJECT", properties={}),
        ),
        types.FunctionDeclaration(
            name="search_files",
            description=(
                "Search all notes for a keyword and return the filenames "
                "of notes whose content mentions it. Use this FIRST to "
                "find which note has the information you need -- it does "
                "not return file content, only filenames."
            ),
            parameters=types.Schema(
                type="OBJECT",
                properties={
                    "keyword": types.Schema(
                        type="STRING",
                        description='The word or phrase to search for, e.g. "Q3 deadline".',
                    ),
                },
                required=["keyword"],
            ),
        ),
        types.FunctionDeclaration(
            name="read_file",
            description=(
                "Read the full content of one note by filename (e.g. "
                '"project-status.md"). Use this AFTER search_files tells '
                "you which note to read. Only files inside the notes "
                "folder can be read."
            ),
            parameters=types.Schema(
                type="OBJECT",
                properties={
                    "name": types.Schema(
                        type="STRING",
                        description='The note filename, e.g. "project-status.md".',
                    ),
                },
                required=["name"],
            ),
        ),
    ]
)


def run_agent(client: genai.Client, question: str, max_turns: int = MAX_TURNS) -> tuple[str, int]:
    """
    TODO 3: Same agent while-loop as Exercise 1's `run_agent`, extended to
    print a clear per-step trace since this agent is expected to chain
    multiple tool calls (search, then read) before answering.

    `client` is a `genai.Client()` the caller already created -- takes it
    as a parameter rather than creating its own, so tests can pass in a
    fake client instead of hitting the real API.

    Rules (same core loop as Exercise 1):
      - Start `contents` with one user turn holding `question`.
      - Each turn: call `client.models.generate_content(model=MODEL_NAME,
        contents=contents, config=types.GenerateContentConfig(tools=[TOOLS]))`,
        append `response.candidates[0].content` to `contents`.
      - Collect `function_call` parts from that turn. If there are none,
        return `(response.text, turn + 1)` -- final answer reached.
      - Otherwise, for EACH function call: print a trace line, e.g.
        `f"  Turn {turn + 1}: calling {call.name}({dict(call.args)})"`,
        then look up and call the matching function from
        `TOOL_FUNCTIONS[call.name](call.args)`, print its result too, then
        build `types.Part.from_function_response(name=call.name, response=result)`.
        Collect all response parts from this turn into one new
        `types.Content(role="user", parts=response_parts)` and append it
        to `contents` before looping again.
      - If `max_turns` is reached with no final answer, return the last
        response's text anyway, paired with `max_turns` -- never spin
        forever.
    """
    raise NotImplementedError(
        "TODO 3: implement the agent while-loop with per-step tracing"
    )


def _print_setup_instructions() -> None:
    print("GEMINI_API_KEY is not set.\n")
    print("This part of the exercise needs a free Gemini API key to run the live agent loop.")
    print("Setup:")
    print("  1. Get a free key: https://aistudio.google.com/apikey")
    print("  2. Set it for this PowerShell session:")
    print('       $env:GEMINI_API_KEY = "your-key-here"')
    print("  3. Re-run:")
    print("       python phase-09-agents-and-production/exercises/02_multi_tool_agent.py")


if __name__ == "__main__":
    print("=== Multi-tool agent self-check ===\n")

    # --- Offline checks: no API key needed. ---
    q3_matches = search_files("Q3 deadline")
    assert q3_matches == {"matches": ["project-status.md"]}, q3_matches
    print("OK search_files finds exactly one note mentioning the Q3 deadline")

    no_matches = search_files("blockchain")
    assert no_matches == {"matches": []}, no_matches
    print("OK search_files returns an empty list for a keyword nobody mentions")

    content = read_file("project-status.md")
    assert "content" in content, content
    assert "September 15" in content["content"]
    print("OK read_file returns the note's content")

    missing = read_file("does-not-exist.md")
    assert "error" in missing, missing
    print("OK read_file reports a clear error for a missing file")

    escape_attempt = read_file("../../../../etc/passwd")
    assert "error" in escape_attempt, escape_attempt
    print("OK read_file's path-traversal guard rejects a '../' escape attempt")

    escape_attempt_2 = read_file(str(Path(__file__).resolve()))
    assert "error" in escape_attempt_2, escape_attempt_2
    print("OK read_file's path-traversal guard rejects an absolute path outside notes/")

    # --- Live check: needs GEMINI_API_KEY. ---
    if not os.environ.get("GEMINI_API_KEY"):
        _print_setup_instructions()
        sys.exit(0)

    client = genai.Client()
    question = "Which note mentions the Q3 deadline and what is it?"
    print(f"\nAsking the agent: {question!r}\n")

    answer, turns_used = run_agent(client, question, max_turns=MAX_TURNS)

    print(f"\nFinal answer: {answer}")
    assert turns_used <= MAX_TURNS, f"loop ran {turns_used} turns, expected <= {MAX_TURNS}"
    print(f"OK agent loop terminated within {MAX_TURNS} turns (used {turns_used})")

    print("\nAll checks passed!")
