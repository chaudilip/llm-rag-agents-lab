"""
Exercise 1: The agent loop (hand-rolled)
==========================================

What this teaches:
    An "agent" is not a magic framework object -- it's an LLM (Large Language
    Model) running inside a plain `for` loop, given a list of tools (Python
    functions) it's allowed to ask you to call. Each turn of the loop:

        1. Send the conversation so far to the model, plus the tools it can use.
        2. The model either answers directly, OR asks to call one or more
           tools (a "function_call" part in its response).
        3. If it asked for a tool call: you run the real Python function,
           package the result, and send it back as a "function_response" --
           then loop again.
        4. If it didn't ask for a tool call: that's the final answer. Stop.

    This file hand-rolls that loop with Gemini's function-calling API so you
    see every moving part, before Phase 10 points you at frameworks
    (LangChain/LangGraph, CrewAI) that do the same loop for you. You can't
    debug a framework's agent loop if you've never built one yourself.

    You also implement a SAFE arithmetic evaluator for the `calculator` tool.
    Never hand a model's output (or any untrusted string) to Python's bare
    `eval()` -- that would let anything the model produces run arbitrary code
    on your machine. Instead you walk the expression's AST (Abstract Syntax
    Tree -- Python's own parsed representation of the code) and only allow
    the handful of node types a calculator actually needs.

How to run it:
    python phase-09-agents-and-production/exercises/01_agent_loop.py

What success looks like:
    The offline checks (safe calculator, `today`) run first and need no API
    key. Then, if `GEMINI_API_KEY` is set, the script asks the agent:
    "What is 17% of the number of days between Jan 1 and today?" -- watch
    the printed turn-by-turn trace as it calls `today()`, does the day-count
    math itself or via `calculator`, and returns a final answer. Ends with:
        All checks passed!

If this fails:
    - `GEMINI_API_KEY` is not set -> the script prints setup instructions
      and exits cleanly (exit code 0, no traceback) after the offline
      checks. This is expected, not a bug -- get a free key at
      https://aistudio.google.com/apikey and set it (see instructions
      printed by the script, or the LESSON.md "GEMINI_API_KEY guard" note).
    - `429 RESOURCE_EXHAUSTED` / rate limit error -> you've hit the free
      tier's requests-per-minute limit. Wait 60 seconds and re-run. Exercise
      3 (`03_robust_calls.py`) automates retrying this kind of error.
    - `404` model-not-found, or a deprecation notice -> Google rotates model
      names over time. Check https://ai.google.dev/gemini-api/docs/models
      for the current fast/cheap model name and update `MODEL_NAME` below.
    - `AssertionError` on "turns_used <= MAX_TURNS" -> your loop isn't
      detecting the "no more function calls" stop condition correctly, or
      the model got stuck re-requesting a tool. Print `response` each turn
      to see what it's asking for.
    - `NotImplementedError: TODO ...` -> implement that function; read its
      docstring for the exact rules.
"""

import ast
import operator
import os
import sys
from datetime import date

from google import genai
from google.genai import types

# Model names rotate over time -- if this one 404s, check
# https://ai.google.dev/gemini-api/docs/models for the current
# fast/cheap tier and swap it in here.
MODEL_NAME = "gemini-2.5-flash"

MAX_TURNS = 5  # safety cap -- an agent loop must never be allowed to spin forever


# ---------------------------------------------------------------------------
# Tool 1: calculator -- a SAFE arithmetic evaluator
# ---------------------------------------------------------------------------

# Only these AST node types are allowed through. Anything else (function
# calls, attribute access, name lookups, comprehensions, ...) is rejected.
# Deliberately NOT included: exponentiation (**) -- the exercise only asks
# for +, -, *, /, %, and parentheses (parentheses don't need special
# handling: they just control how the AST nests BinOp nodes).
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
    """
    TODO 1: Recursively evaluate an AST node, allowing ONLY:
      - `ast.Expression` (the top-level wrapper `ast.parse(..., mode="eval")`
        produces) -- recurse into its `.body`.
      - `ast.Constant` holding an `int` or `float` -- return `.value`.
      - `ast.BinOp` whose `.op` type is a key in `_ALLOWED_BINOPS` -- return
        `_ALLOWED_BINOPS[type(node.op)](left, right)` where `left`/`right`
        are `_safe_eval(node.left)` / `_safe_eval(node.right)`.
      - `ast.UnaryOp` whose `.op` type is a key in `_ALLOWED_UNARYOPS` --
        same idea, applied to `_safe_eval(node.operand)`.

    Anything else (a name, a function call, a subscript, a comprehension,
    an attribute access like `__class__`, ...) must raise `ValueError` --
    that's what makes this "safe": there is no path from an arbitrary
    string to arbitrary code execution, unlike `eval(expression)`.

    Hints:
      - `type(node.op)` gives you the operator's class, e.g. `ast.Add`.
      - Raise with a clear message:
        `raise ValueError(f"unsupported expression: {ast.dump(node)}")`
    """
    raise NotImplementedError(
        "TODO 1: implement _safe_eval by walking the allowed AST node types"
    )


def calculator(expression: str) -> dict:
    """
    TODO 2: Evaluate `expression` (e.g. "(3 + 4) * 2") using the safe
    evaluator above and return a dict the model can read back.

    Rules:
      - Parse with `tree = ast.parse(expression, mode="eval")`.
      - Evaluate with `_safe_eval(tree.body)`.
      - On success, return `{"result": <the number>}`.
      - On ANY failure (a `SyntaxError` from a malformed expression, a
        `ValueError` from a disallowed node, a `ZeroDivisionError`, ...)
        catch it and return `{"error": <str(exception)>}` instead of
        letting the exception propagate. A tool should hand errors back
        to the model as data, not crash the whole agent loop over a bad
        expression.

    This is the ONLY function in this file allowed to touch `ast.parse` /
    `_safe_eval` -- never call Python's bare `eval()` or `exec()` on a
    string that came from a model or a user. That is a remote-code-execution
    hole waiting to happen, even though it looks convenient.
    """
    raise NotImplementedError(
        "TODO 2: implement calculator using ast.parse(..., mode='eval') and _safe_eval"
    )


# ---------------------------------------------------------------------------
# Tool 2: today -- trivial, but every agent needs at least one "ground truth"
# tool, since the model itself has no reliable idea what today's date is.
# ---------------------------------------------------------------------------


def today() -> dict:
    """
    TODO 3: Return `{"date": <ISO 8601 date string for today>}`, e.g.
    `{"date": "2026-07-14"}`.

    Hint: `date.today().isoformat()`.
    """
    raise NotImplementedError("TODO 3: implement today using date.today().isoformat()")


# Dispatch table the loop uses to call the right Python function for a
# given `function_call.name` coming back from the model.
TOOL_FUNCTIONS = {
    "calculator": lambda args: calculator(args["expression"]),
    "today": lambda args: today(),
}

# The tool declarations are the model's ONLY documentation for what these
# functions do and how to call them -- exactly like an OpenAPI/Swagger spec
# is the only "docs" a frontend has for a REST (Representational State
# Transfer) API it didn't write. A vague description here means a model
# that misuses your tool, the same way a vague REST endpoint description
# means integration bugs.
TOOLS = types.Tool(
    function_declarations=[
        types.FunctionDeclaration(
            name="calculator",
            description=(
                "Evaluate a basic arithmetic expression using +, -, *, /, "
                "%, and parentheses. Returns the numeric result. Use this "
                "for any arithmetic instead of computing it yourself."
            ),
            parameters=types.Schema(
                type="OBJECT",
                properties={
                    "expression": types.Schema(
                        type="STRING",
                        description='The arithmetic expression to evaluate, e.g. "(3 + 4) * 2".',
                    ),
                },
                required=["expression"],
            ),
        ),
        types.FunctionDeclaration(
            name="today",
            description=(
                "Return today's date in ISO 8601 format (YYYY-MM-DD). Use "
                "this whenever you need to know the current date -- never "
                "guess it."
            ),
            parameters=types.Schema(type="OBJECT", properties={}),
        ),
    ]
)


def run_agent(client: genai.Client, question: str, max_turns: int = MAX_TURNS) -> tuple[str, int]:
    """
    TODO 4: Implement the agent while-loop.

    `client` is a `genai.Client()` the caller already created (it reads
    `GEMINI_API_KEY` from the environment automatically) -- takes it as a
    parameter rather than creating its own, so tests can pass in a fake
    client instead of hitting the real API.

    Rules:
      - Build the conversation as a list of `types.Content`, starting with
        one user turn: `types.Content(role="user", parts=[types.Part(text=question)])`.
      - Loop up to `max_turns` times. Each iteration:
          a. Call:
                 client.models.generate_content(
                     model=MODEL_NAME,
                     contents=contents,
                     config=types.GenerateContentConfig(tools=[TOOLS]),
                 )
          b. Append the model's turn to `contents`:
             `contents.append(response.candidates[0].content)`.
          c. Collect every `function_call` part from that turn:
             `[p.function_call for p in response.candidates[0].content.parts if p.function_call]`.
          d. If there are NO function calls: the model gave its final
             answer. Return `(response.text, turn + 1)` where `turn` is
             the current loop index (so a single-turn answer reports 1).
          e. If there ARE function calls: for each one, look it up in
             `TOOL_FUNCTIONS` by `call.name`, call it with `call.args`
             (a dict), and build a response part with
             `types.Part.from_function_response(name=call.name, response=result)`.
             Collect all these response parts and append ONE new turn:
             `contents.append(types.Content(role="user", parts=response_parts))`
             (yes, role="user" -- that's the convention Gemini's function
             calling protocol uses for "here are your tool results").
             Then continue the loop.
      - If the loop runs `max_turns` times without the model stopping,
        return the last response's text anyway (don't hang forever --
        this is the safety cap in action) along with `max_turns`.

    Print a one-line trace each turn (e.g. "Turn 1: calling today()") so
    a human watching stdout can see the loop working -- this is exactly
    the kind of visibility production logging (Exercise 3) formalizes.
    """
    raise NotImplementedError(
        "TODO 4: implement the agent while-loop using client.models.generate_content"
    )


def _print_setup_instructions() -> None:
    print("GEMINI_API_KEY is not set.\n")
    print("This part of the exercise needs a free Gemini API key to run the live agent loop.")
    print("Setup:")
    print("  1. Get a free key: https://aistudio.google.com/apikey")
    print("  2. Set it for this PowerShell session:")
    print('       $env:GEMINI_API_KEY = "your-key-here"')
    print("  3. Re-run:")
    print("       python phase-09-agents-and-production/exercises/01_agent_loop.py")


if __name__ == "__main__":
    print("=== Agent loop self-check ===\n")

    # --- Offline checks: no API key needed for any of this. ---
    assert calculator("2 + 2") == {"result": 4}
    assert calculator("10 / 4") == {"result": 2.5}
    assert calculator("(3 + 4) * 2") == {"result": 14}
    assert calculator("17 % 5") == {"result": 2}
    assert calculator("-3 + 5") == {"result": 2}
    bad = calculator("__import__('os').system('echo pwned')")
    assert "error" in bad, "expected the safe evaluator to reject this, not run it"
    print("OK calculator handles arithmetic and rejects unsafe input")

    today_result = today()
    assert list(today_result.keys()) == ["date"]
    assert today_result["date"] == date.today().isoformat()
    print(f"OK today() returned {today_result['date']}")

    # --- Live check: needs GEMINI_API_KEY. ---
    if not os.environ.get("GEMINI_API_KEY"):
        _print_setup_instructions()
        sys.exit(0)

    client = genai.Client()
    question = "What is 17% of the number of days between Jan 1 and today?"
    print(f"\nAsking the agent: {question!r}\n")

    answer, turns_used = run_agent(client, question, max_turns=MAX_TURNS)

    print(f"\nFinal answer: {answer}")
    assert turns_used <= MAX_TURNS, f"loop ran {turns_used} turns, expected <= {MAX_TURNS}"
    print(f"OK agent loop terminated within {MAX_TURNS} turns (used {turns_used})")

    print("\nAll checks passed!")
