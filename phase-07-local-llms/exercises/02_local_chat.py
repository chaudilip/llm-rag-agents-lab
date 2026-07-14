"""
Exercise 2: A multi-turn local chat loop (streaming)
========================================================

What this teaches:
    The `ollama` Python library wraps the raw REST (Representational State
    Transfer) calls from Exercise 1 into a small SDK (Software Development
    Kit) -- the same way `google-genai` wraps Gemini's API (Application
    Programming Interface) in Phase 6. You'll build a real multi-turn chat
    loop: a growing list of {"role": ..., "content": ...} messages (the same
    message-list shape used by Gemini's chat history and by OpenAI-style
    chat APIs generally), sent to `ollama.chat(..., stream=True)` so tokens
    print as they're generated instead of all at once at the end.

    Because everything runs on your own machine, this is also the "aha"
    moment for what "local" really means: turn on Windows' Airplane mode (or
    disable Wi-Fi/unplug Ethernet) and this script still works. There is no
    network call anywhere in it once Ollama and the model are already on
    your disk.

How to run it:
    1. Make sure Ollama is running and you've pulled the model:
           ollama pull llama3.2:3b
    2. Run:
           python phase-07-local-llms/exercises/02_local_chat.py
    3. Type messages at the "You:" prompt; type "exit" to quit.
    4. For the aha-moment: turn off Wi-Fi and run it again. Same experience.

What success looks like:
    - The scripted self-check (a fixed message list, no live model call, no
      user input) prints "All checks passed!".
    - Then a working interactive chat loop: you type, the model streams a
      reply token by token, and it remembers earlier turns -- try a
      follow-up like "what did I just ask you?" to confirm memory works.

If this fails:
    - "Ollama not reachable" -> is `ollama serve` (or the desktop app)
      running?
    - An error mentioning "model ... not found" -> run
      `ollama pull llama3.2:3b` first.
    - The reply takes several seconds to start streaming -> normal on CPU
      (Central Processing Unit)-only hardware; the model must read your
      whole prompt (and all prior turns) before writing its first token.
      Later turns in the same session should feel faster, since the model
      stays loaded in RAM (Random-Access Memory) between calls.
"""

import sys

import ollama
import requests

MODEL = "llama3.2:3b"
OLLAMA_BASE_URL = "http://localhost:11434"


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


def add_message(history: list, role: str, content: str) -> list:
    """
    TODO 1: Append {"role": role, "content": content} to `history` and
    return `history`. This message-list shape (a list of role/content
    dicts) is the same one used by Gemini's chat history in Phase 6 and by
    OpenAI-style chat APIs generally -- learn it once, reuse it everywhere.
    """
    raise NotImplementedError("TODO 1: append the message dict and return history")


def stream_reply(history: list, model: str = MODEL) -> str:
    """
    TODO 2: Call ollama.chat(model=model, messages=history, stream=True).
    That call returns an iterator of chunks; each chunk is shaped like
    {"message": {"content": "...piece of text..."}, ...}.

    For every chunk in that iterator:
        - print(chunk["message"]["content"], end="", flush=True) so text
          appears incrementally instead of all at once
        - append that same piece of text to a running string

    After the loop ends: print a newline (so the next prompt starts on its
    own line), then return the full accumulated reply string (the caller
    will store it in history as the assistant's turn).
    """
    raise NotImplementedError("TODO 2: stream chunks, print them as they arrive, return full text")


def run_self_check() -> None:
    """
    Fixed, non-interactive check: builds a 2-message history using
    add_message and verifies its exact shape. No live model call here, so
    this passes even before Ollama is running -- it only checks the
    pure list-building logic.
    """
    history = []
    history = add_message(history, "user", "hello")
    history = add_message(history, "assistant", "hi there")
    assert history == [
        {"role": "user", "content": "hello"},
        {"role": "assistant", "content": "hi there"},
    ]
    print("All checks passed!")


if __name__ == "__main__":
    if not is_ollama_running():
        print(f"Ollama not reachable at {OLLAMA_BASE_URL}\n")
        print("To fix this:")
        print("  1. Install Ollama:   https://ollama.com/download")
        print("  2. Start it:         run the Ollama app, or `ollama serve` in a terminal")
        print("  3. Pull the model:   ollama pull llama3.2:3b")
        print("\nThen re-run this script for the interactive chat loop.")
        sys.exit(0)

    print("=== Self-check (message-list logic, no live model call) ===")
    run_self_check()

    print(f"\n=== Local chat with {MODEL} (fully offline once the model is pulled) ===")
    print("Type 'exit' to quit.\n")

    history = []
    system_prompt = "You are a concise, friendly assistant running locally on the user's machine."
    history = add_message(history, "system", system_prompt)

    while True:
        user_input = input("You: ").strip()
        if user_input.lower() == "exit":
            break
        if not user_input:
            continue
        history = add_message(history, "user", user_input)
        print("Assistant: ", end="", flush=True)
        reply = stream_reply(history)
        history = add_message(history, "assistant", reply)
