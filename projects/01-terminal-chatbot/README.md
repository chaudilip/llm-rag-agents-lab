# 1. Terminal chatbot

A chat program in your terminal that talks to Gemini, remembers the conversation,
and streams its replies.

**Tasks:** 1.1 to 1.6 in [`tasks.csv`](../../tasks.csv)

## What you learn

- An LLM API call is an HTTPS request with JSON in and JSON out.
- The model has no memory. "Memory" is your code re-sending the whole conversation.
- Tokens are what you are limited by and billed in.
- What a system instruction and temperature actually change.

## Finished when

- `chat.py` holds a multi-turn conversation with streamed replies.
- It prints token counts each turn and recovers from a quota error.
- `notes.md` holds your answers from tasks 1.1 and 1.4.

## Stretch

- Save and reload a conversation from a JSON file.
- When the history gets long, ask the model to summarise the oldest turns and send the summary instead.
