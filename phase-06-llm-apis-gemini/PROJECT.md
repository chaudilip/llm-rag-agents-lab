# Mini-project: Terminal chatbot

Do this after all four exercises in `exercises/` print `All checks passed!`.

## What you're building

A command-line chat client that talks to Gemini (Google's Large Language Model, LLM, family) over multiple turns, streams its responses like a real chat app, remembers the conversation across runs, and doesn't crash the moment the free tier rate-limits you. Put it at `phase-06-llm-apis-gemini/chatbot.py` (a new file — there's no starter for the mini-project, unlike the exercises).

This pulls together everything in `LESSON.md`: request anatomy (section 2), stateless chat history (section 6), and graceful 429 handling (section 1).

## Requirements

**Streaming responses.** Use `chat.send_message_stream(...)` (or `generate_content_stream`) and print each chunk as it arrives, instead of waiting for the whole answer — this is the visible payoff of section 6.

**Persistent history.** On every turn, append the user message and the model's reply to an in-memory list, and persist it to `chat_history.json` next to `chatbot.py`. On startup, if `chat_history.json` exists, load it and replay it into a new chat session so the conversation picks up where it left off (remember: the Gemini API itself is stateless — *you* are responsible for resending the history, exactly as section 6 explains).

**Personality flag.** Accept a command-line flag `--persona <name>` (e.g. `--persona pirate`). Map a small set of personas (at least 2-3, e.g. `pirate`, `formal`, `default`) to different `system_instruction` strings, so the same code produces a noticeably different voice depending on the flag.

**In-chat commands**, typed at the prompt instead of a message to the model:
- `/save` — write the current history to `chat_history.json` immediately (don't wait for exit).
- `/clear` — wipe the in-memory history and start a fresh conversation (and clear the persisted file too).
- `/quit` — save and exit cleanly.

**Graceful rate-limit handling.** Wrap the actual API call in a `try`/`except` that detects a 429 ("Too Many Requests" / `RESOURCE_EXHAUSTED`) response, prints a clear message telling the user it's a free-tier rate limit (not a bug), waits a few seconds, and retries a small, bounded number of times before giving up with a clear error — never a raw traceback in the user's face. Free-tier limits reset on a rolling window, so a short wait-and-retry is usually enough (check current limits at the URL (Uniform Resource Locator) in `LESSON.md` section 1 if you want to tune the wait).

## Acceptance criteria

- [ ] Running `python phase-06-llm-apis-gemini/chatbot.py` starts an interactive chat loop.
- [ ] Responses print token-by-token / chunk-by-chunk (streaming), not all at once.
- [ ] Closing the chatbot and reopening it resumes the same conversation, loaded from `chat_history.json`.
- [ ] `--persona pirate` (or your chosen persona names) visibly changes the model's tone.
- [ ] `/save`, `/clear`, and `/quit` all work as described above.
- [ ] Manually forcing several rapid requests to trigger a 429 (or simulating one) shows a friendly wait-and-retry message, not a crash.
- [ ] No API key ever appears in `chat_history.json` or in anything printed to the terminal.

## Stretch goals (optional)

- **Token counting per session.** Use the SDK's token-counting call (or `response.usage_metadata`) to print a running total of tokens used in the session, so you can see the "resend the whole history every turn" cost from section 6 add up in real time.
- **Conversation summarization.** When the history grows past some threshold *N* tokens, replace the oldest turns with a single short model-generated summary turn before continuing — the same pattern production chat apps use to stay under a model's context window (Phase 05) without losing early context entirely.
