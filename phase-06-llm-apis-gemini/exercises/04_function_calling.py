"""
Exercise 4: Function calling
====================================

What this teaches:
    The full function-calling round trip, built by hand once so the
    mechanics are visible before Phase 09 (Agents) hides them behind a
    framework:

      1. You describe a function to the model as a "tool" (name,
         description, parameters).
      2. You send a prompt. If the model decides it needs the tool, it
         does NOT answer directly -- it returns a `function_call` part
         naming the function and the arguments it wants to call it with.
      3. YOUR code executes the real function (here, a stub that returns
         canned data -- pretend it calls a real weather API).
      4. You send the function's result back to the model as a new turn,
         and only then does it produce a final, natural-language answer.

    The model never runs code. It only ever asks; your code is the only
    thing with hands.

How to run it:
    python phase-06-llm-apis-gemini/exercises/04_function_calling.py

What success looks like:
    - A line showing the tool call the model requested (function name +
      arguments).
    - A line showing the stub's canned result.
    - A final natural-language answer from the model that mentions the
      temperature.
    - A final line: "All checks passed!"

If this fails:
    - GEMINI_API_KEY is not set -> this script prints setup instructions
      and exits cleanly (exit code 0) -- see phase-00-setup/LESSON.md,
      section 4.
    - HTTP (HyperText Transfer Protocol) 429 / "RESOURCE_EXHAUSTED" ->
      free-tier rate limit. This exercise makes 2 API (Application
      Programming Interface) calls (ask, then send the tool result back).
      Wait a minute and re-run. See
      https://ai.google.dev/gemini-api/docs/rate-limits
    - The model answers directly without requesting a tool call -> rare
      for this exact prompt, but LLMs (Large Language Models) don't call
      tools with 100% reliability. Try re-running, or make the prompt more
      explicit ("Use the get_weather tool to check...").
    - "model not found" for "gemini-2.5-flash" -> model names rotate;
      check https://ai.google.dev/gemini-api/docs/models and update
      MODEL_NAME.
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


# Canned "weather API" responses, keyed by lowercase city name. This stub
# stands in for a real HTTP (HyperText Transfer Protocol) call to a
# weather service -- the point of this exercise is the function-calling
# round trip, not weather data itself.
_CANNED_WEATHER = {
    "mumbai": {"city": "Mumbai", "temperature_celsius": 31, "condition": "humid, partly cloudy"},
    "london": {"city": "London", "temperature_celsius": 14, "condition": "light rain"},
    "tokyo": {"city": "Tokyo", "temperature_celsius": 22, "condition": "clear"},
}


def get_weather(city: str) -> dict:
    """
    The real function the model will ask us to call. In a production app
    this would call an actual weather API; here it returns canned data so
    the exercise doesn't depend on a second network service.
    """
    return _CANNED_WEATHER.get(
        city.lower(), {"city": city, "temperature_celsius": 20, "condition": "unknown"}
    )


def build_weather_tool() -> types.Tool:
    """
    TODO 1: Build and return a `types.Tool` describing `get_weather` to
    the model, so it knows the tool exists and what arguments it takes.

    Steps:
      - Build a `types.FunctionDeclaration` with:
          name="get_weather"
          description="Get the current weather for a given city."
          parameters=types.Schema(
              type=types.Type.OBJECT,
              properties={
                  "city": types.Schema(
                      type=types.Type.STRING,
                      description="The city to get weather for, e.g. 'Mumbai'.",
                  ),
              },
              required=["city"],
          )
      - Wrap it: `types.Tool(function_declarations=[<your FunctionDeclaration>])`
      - Return the Tool.
    """
    raise NotImplementedError("TODO 1: build and return a types.Tool wrapping get_weather")


def ask_about_weather(client: genai.Client, tool: types.Tool, question: str) -> str:
    """
    TODO 2-4: Run the full function-calling round trip and return the
    model's final natural-language answer as a string.

    Steps:
      2. Create a chat session: `client.chats.create(model=MODEL_NAME,
         config=types.GenerateContentConfig(tools=[tool]))`. Send `question`
         with `chat.send_message(question)`.
      3. Inspect `response.candidates[0].content.parts`. Find the part
         whose `.function_call` attribute is not None -- that's the
         model's request to call a tool. Read `part.function_call.name`
         and `part.function_call.args` (a dict; `args["city"]` is the
         city the model wants weather for).
      4. Call the real `get_weather(...)` stub with that city, then send
         the result back on the SAME chat session using:
             chat.send_message(
                 types.Part.from_function_response(
                     name=part.function_call.name,
                     response={"result": <the dict get_weather returned>},
                 )
             )
         Return the `.text` of that second response -- this is the
         model's final answer, generated using your function's result.

    Hints:
      - If `response.candidates[0].content.parts` has no part with a
        `function_call`, the model answered directly without using the
        tool -- for this exercise, treat that as unexpected and let it
        surface (don't silently swallow it), since the assert below
        checks for a temperature mention either way.
    """
    raise NotImplementedError(
        "TODO 2-4: send the question, detect the function_call part, "
        "execute get_weather, and send the result back for a final answer"
    )


def _is_rate_limit_error(exc: Exception) -> bool:
    text = str(exc)
    return "429" in text or "RESOURCE_EXHAUSTED" in text


if __name__ == "__main__":
    print("=== Function calling: weather round trip ===\n")

    try:
        client = genai.Client()
        weather_tool = build_weather_tool()

        question = "What's the weather in Mumbai?"
        print(f"Q: {question}\n")

        final_answer = ask_about_weather(client, weather_tool, question)
        print(f"Final answer: {final_answer}\n")

        assert isinstance(final_answer, str) and final_answer.strip(), (
            "ask_about_weather must return a non-empty string"
        )
        print("OK final answer is non-empty")

        assert "temperature" in final_answer.lower() or "°" in final_answer or "celsius" in final_answer.lower(), (
            "Expected the final answer to mention temperature -- got: "
            f"{final_answer!r}"
        )
        print("OK final answer mentions temperature")

        print("\nAll checks passed!")

    except NotImplementedError:
        raise
    except Exception as exc:  # noqa: BLE001
        if _is_rate_limit_error(exc):
            print(
                "\nHit the free tier's rate limit (HTTP 429 / RESOURCE_EXHAUSTED).\n"
                "This exercise makes 2 API calls in a row. Wait a minute and re-run.\n"
                "See https://ai.google.dev/gemini-api/docs/rate-limits"
            )
            sys.exit(0)
        raise
