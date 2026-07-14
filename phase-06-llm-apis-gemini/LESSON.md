# Phase 06 — LLM APIs with Gemini

**Prerequisites:** Phase 05 (How LLMs Work) · **Est. effort:** 2-3 sessions

## What you'll learn

- How to store and use an Application Programming Interface (API) key safely, and what Gemini's free-tier rate limits mean for how you write code.
- The anatomy of an LLM (Large Language Model) API request: model, contents, system instruction, generation config — and why it's "just" an HTTPS (HyperText Transfer Protocol Secure) call with a JSON (JavaScript Object Notation) body underneath the Software Development Kit (SDK).
- Prompting techniques that actually move the needle: being specific, few-shot examples, chain-of-thought, roles, and delimiting input data.
- How to force a model to return JSON that matches a schema you define, and validate it with pydantic — turning an LLM into a reliable backend component.
- How function calling works: the model *asks* for a tool call, your code runs it, and you feed the result back — the foundation every agent (Phase 09) is built on.
- Why the Gemini API is stateless, how streaming responses work, and how multi-turn chat is really just "resend the whole history so far."

## 1. API keys & security

You already created a free Gemini API key back in `phase-00-setup/LESSON.md` (section 4) and stored it with:

```powershell
setx GEMINI_API_KEY "your-key-here"
```

Every exercise in this phase reads that key from the environment with `os.environ.get("GEMINI_API_KEY")` — never hardcoded, never printed to the console, never committed to git. If you're fuzzy on why: a key that lands in git history is compromised forever, even if you delete it in a later commit, because anyone with repo access (or a public fork) can dig it out of the old commit. Treat an API key exactly like a password.

**What a leaked key costs you.** On a free tier, the direct cost is usually $0 (Gemini's free tier has no billing attached), but a leaked key still lets a stranger burn your entire daily quota — locking *you* out with 429 "rate limit exceeded" errors until it resets. On a paid tier, a leaked key is a blank cheque: people scrape GitHub for exposed keys within minutes of a push, and you find out when the bill arrives. This repo's `.gitignore` blocks `.env` files as a second layer of defense on top of "never type the key into a file."

**Free-tier rate limits.** Google's free tier caps you on requests-per-minute, requests-per-day, and tokens-per-minute — the exact numbers vary by model and change over time, so don't memorize a number here; check the current limits at [ai.google.dev/gemini-api/docs/rate-limits](https://ai.google.dev/gemini-api/docs/rate-limits). What matters for you as a developer: when you hit a limit, the SDK raises an error carrying HTTP (HyperText Transfer Protocol) status `429` ("Too Many Requests"). This is not a bug in your code — it's the API working as designed. Every exercise below shows you how to recognize a 429 and what to do about it (wait, then retry) rather than treating it as a crash.

## 2. The request anatomy

Strip away the SDK and a Gemini call is just an HTTPS POST with a JSON body, the same shape as any REST (REpresentational State Transfer) API you've called with `fetch` or `axios`. The `google-genai` SDK is a thin, typed wrapper around that HTTP call — it builds the JSON, adds your key, and parses the JSON response back into Python objects for you.

```python
from google import genai
from google.genai import types

client = genai.Client()  # reads the GEMINI_API_KEY environment variable for you

response = client.models.generate_content(
    model="gemini-2.5-flash",
    contents="Explain what a REST API is in one sentence.",
    config=types.GenerateContentConfig(
        temperature=0,               # 0 = deterministic-ish, 1.5 = more random (see Phase 05)
        max_output_tokens=200,       # hard cap on the response length
        system_instruction="You are a terse technical writer.",
    ),
)
print(response.text)
```

The four pieces that matter every time:

- **`model`** — which model answers the request. This repo uses `gemini-2.5-flash` as its running example throughout — Google's fast, cheap-on-quota model, well suited to a free tier. Model names rotate over time (new versions ship, old ones retire); if `gemini-2.5-flash` stops working, check the current list at [ai.google.dev/gemini-api/docs/models](https://ai.google.dev/gemini-api/docs/models).
- **`contents`** — the actual prompt (a string, or a list of turns for multi-turn input).
- **`system_instruction`** (inside `config`) — instructions the model treats as "how to behave," set once, invisible to the end user — the same idea as a system prompt from Phase 05.
- **`config`** (a `types.GenerateContentConfig`) — everything else that shapes the response: `temperature`, `max_output_tokens`, `response_mime_type`, `response_schema`, `tools`, and more, all of which you'll use later in this phase.

Web-dev analogy: `genai.Client()` is like an authenticated `axios` instance with a base URL (Uniform Resource Locator) and an API key baked in; `generate_content(...)` is the `.post(...)` call; `config` is the request body's options object.

## 3. Prompting techniques that actually matter

"Prompt engineering" sounds mystical; in practice it's five concrete habits, and iterating on a prompt is debugging — you have a spec (what you want), an input (the prompt), and an output you compare against the spec, then adjust.

1. **Be specific.** "Summarize this" gets a vague summary. "Summarize this in 3 bullet points, each under 15 words, for a non-technical manager" gets something usable on the first try.
2. **Give examples (few-shot).** Show the model 1-2 example input→output pairs before your real input. Models are excellent pattern-matchers; showing beats explaining.
3. **Ask for steps (chain-of-thought).** For anything requiring reasoning ("which of these three options is cheapest after tax?"), asking the model to work through it step by step before giving a final answer measurably improves accuracy — it stops the model from pattern-matching straight to a plausible-sounding wrong answer.
4. **Assign a role.** "You are a senior backend engineer reviewing a pull request" primes a different register and vocabulary than no role at all — the same model, different lens.
5. **Delimit your input data.** When your prompt mixes instructions with pasted data (an email, a log file, a transcript), wrap the data in clear delimiters (triple backticks, `<data>...</data>` tags, or a line of `---`) so the model doesn't confuse your instructions with the content it's supposed to act on.

`exercises/02_prompt_lab.py` has you run the same real task through four prompt variants and compare the outputs side by side — that comparison *is* the lesson, more than any of these five bullets in isolation.

## 4. Structured output

Asking a model to "return JSON" in plain English mostly works, but "mostly" isn't good enough for a backend that parses the response. Gemini supports **response schemas**: you pass `response_mime_type="application/json"` plus a `response_schema` (a pydantic model class, in the Python SDK), and the API constrains its own output so it's guaranteed to be valid JSON matching that shape.

```python
from pydantic import BaseModel

class Invoice(BaseModel):
    vendor: str
    total: float

response = client.models.generate_content(
    model="gemini-2.5-flash",
    contents=messy_invoice_text,
    config=types.GenerateContentConfig(
        response_mime_type="application/json",
        response_schema=Invoice,
    ),
)
invoice = Invoice.model_validate_json(response.text)
```

This is the moment an LLM stops being "a chatbot you paste text into" and starts being a backend component: a function that takes messy, human-shaped input (an email, a scanned invoice, a support ticket) and returns a typed object your other code can rely on — no regex, no brittle string parsing. `exercises/03_structured_output.py` walks through exactly this with a messy invoice.

## 5. Function calling

Function calling flips a subtlety: the model never runs code. What actually happens is a three-step round trip:

1. You describe a function to the model (name, description, parameters) as a **tool**, and send a prompt.
2. If the model decides it needs that tool, it doesn't answer directly — it returns a `function_call` part naming the function and the arguments it wants to call it with.
3. **Your code** executes the real function (calls a real weather API, queries your real database, whatever it actually does), and sends the result back to the model as a new turn. Only then does the model produce a final natural-language answer using that result.

The model is the planner; your code is the only thing with hands. This request/respond/execute/respond-again loop, repeated automatically instead of by hand, is the foundation of every agent you'll build in Phase 09 — an agent is essentially "function calling in a loop, with the model deciding when it's done." `exercises/04_function_calling.py` builds one full round trip by hand so the mechanics are visible before Phase 09 hides them behind a framework.

## 6. Streaming & chat

Two related ideas:

**Streaming** — instead of waiting for the entire response to generate before you see anything, `generate_content_stream(...)` (or `chat.send_message_stream(...)`) yields chunks of text as the model produces them, so you can print them as they arrive — the same user experience as ChatGPT's typing effect. Web-dev analogy: it's the same idea as a `ReadableStream`/Server-Sent Events response instead of waiting for one big `fetch` body.

**Chat / multi-turn history** — the Gemini API itself is **stateless**: every request stands alone, with no memory of anything you sent before. `client.chats.create(model=...)` gives you a `chat` object that *feels* stateful (`chat.send_message("...")` remembers earlier turns), but under the hood it's doing exactly what an HTTP session cookie does for a stateless web server: it keeps the conversation history on your side and resends the entire thing with every new request. That's also why longer conversations cost more tokens per turn — you're not just paying for the new message, you're re-sending everything before it, every time. This matters directly for the token-counting and summarization stretch goals in `PROJECT.md`.

## Exercises

Work through `exercises/` in order. Each file tells you what to do at the top.

- `01_first_call.py` — your first Gemini call: create a client, get a response, compare `temperature=0` vs `temperature=1.5`.
- `02_prompt_lab.py` — run one real task through four prompt variants (zero-shot, few-shot, role+format, chain-of-thought) and rank them.
- `03_structured_output.py` — force a messy invoice into a validated pydantic object using a response schema.
- `04_function_calling.py` — hand-build one full function-calling round trip: model requests a tool call, your code runs it, you send the result back.

## Mini-project

See `PROJECT.md`. Do it only after all exercises pass.

## Resources

### Must (do these)
- [Gemini API quickstart](https://ai.google.dev/gemini-api/docs/quickstart) — official docs, matches the `google-genai` SDK used in every exercise here.
- [Gemini structured-output docs](https://ai.google.dev/gemini-api/docs/structured-output) — the authoritative reference for JSON mode and `response_schema`, straight from the source.
- [Prompt Engineering Guide](https://www.promptingguide.ai/) — free and comprehensive; the deeper version of section 3 above.

### Optional (go deeper)
- [Gemini function-calling docs](https://ai.google.dev/gemini-api/docs/function-calling) — more tool-declaration patterns than the one this phase builds by hand.
- [Anthropic prompt-engineering docs](https://docs.anthropic.com/en/docs/build-with-claude/prompt-engineering/overview) — provider-agnostic advice (it applies to Gemini too), excellently written.

## Done when…

- [ ] You can explain, in your own words, why the Gemini API is stateless and what a "chat" object is really doing.
- [ ] `python phase-06-llm-apis-gemini/exercises/01_first_call.py` prints `All checks passed!` (with your key set) or exits cleanly with setup instructions (without it).
- [ ] All four exercises print `All checks passed!` and you understand every line you didn't have to write yourself (the TODOs you filled in).
- [ ] You've filled in the prompt-ranking comment block in `02_prompt_lab.py` with your own reasoning, not just run it.
- [ ] `PROJECT.md`'s terminal chatbot runs, streams responses, saves/loads `chat_history.json`, and survives a 429 without crashing.
