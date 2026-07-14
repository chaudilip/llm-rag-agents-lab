# Phase 09 — Agents & Production

**Prerequisites:** Phase 08 (RAG, Retrieval-Augmented Generation) · **Est. effort:** 2-3 sessions (~2-3 hours each)

## What you'll learn

- What an "agent" actually is: an LLM (Large Language Model) running inside
  a plain loop, given a goal and a set of tools it's allowed to call --
  not a magic framework object.
- How to design tools (Python functions) whose descriptions double as the
  API (Application Programming Interface) documentation a model reads to
  decide when and how to use them.
- Where frameworks like LangChain/LangGraph, CrewAI, and MCP (Model Context
  Protocol) fit -- and why you build the raw loop by hand first.
- How to make an agent's calls production-safe: retries with backoff,
  timeouts, rate-limit handling, response caching, and structured logging.
- How to think about cost and latency in terms of tokens, and cut both
  with prompt caching and model tiering.
- The deployment ladder from a one-off CLI (Command-Line Interface) script
  to a queue-backed web service.

## 1. What an agent is: an LLM in a loop

Strip away the marketing, and an "agent" is this:

```
while not done:
    response = model.generate(conversation_so_far, tools=available_tools)
    if response has no tool call:
        done = True   # this is the final answer
    else:
        result = run_the_real_python_function(response.tool_call)
        conversation_so_far += response.tool_call
        conversation_so_far += result
```

That's the entire secret. Everything else -- LangChain, LangGraph, CrewAI,
every "agent framework" you'll read about -- is scaffolding around this
same loop: **propose a tool call -> you execute it -> feed the result back
-> repeat until the model stops asking for tools.**

If you've built a chatbot with function calling before (Phase 6, LLM APIs),
you've already seen one call-and-respond cycle. An agent is just that
cycle wrapped in a loop that keeps going until the model decides it has
enough information to answer. This phase (like the rest of this repo) uses
`gemini-2.5-flash` as its running example model; model names rotate over
time — check https://ai.google.dev/gemini-api/docs/models for current ones. The model never runs code itself -- it can
only ASK you to run code, by naming a function and its arguments. Your
code is always the thing that actually executes anything (a calculator, a
file read, an API call). This is exactly why agents are debuggable: every
step is a Python function call you can `print()`, breakpoint on, or log,
the same as any other function call in a normal program.

A **safety cap matters from day one**: always bound the loop with a
maximum number of turns (`max_turns` in this phase's exercises). Without
one, a model that gets confused -- or a bug in your tool -- can spin
forever, burning API quota and your patience. Every exercise in this phase
asserts the loop terminates within its cap.

## 2. Tool design: the description IS the API docs

When you hand the model a list of tools, you're not just giving it
callable functions -- you're giving it **documentation**, in the form of
a name, a description, and a parameter schema. The model has never seen
your source code. It decides whether and how to call `calculator` purely
from what you wrote in `description`. This is precisely the same
discipline as documenting a REST (Representational State Transfer) API
endpoint for a frontend team that will never read your backend code: a
vague description produces confused, incorrect calls; a precise one
(what it does, what each parameter means, when to use it) produces
correct ones.

```python
types.FunctionDeclaration(
    name="calculator",
    description=(
        "Evaluate a basic arithmetic expression using +, -, *, /, %, and "
        "parentheses. Returns the numeric result. Use this for any "
        "arithmetic instead of computing it yourself."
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
)
```

A few rules of thumb that hold up in practice:

- **Small and single-purpose.** One tool, one job -- `search_files` finds
  candidates, `read_file` reads one. Don't build a single "do everything"
  tool; the model can't reason well about a function whose behavior
  depends on five interacting flags, the same way a REST endpoint that
  does five unrelated things is a design smell.
- **Typed parameters.** `types.Schema(type="STRING" / "NUMBER" / "OBJECT" /
  "ARRAY" ...)` is the same idea as a JSON (JavaScript Object Notation)
  Schema or a TypeScript interface -- it tells the model (and any code
  validating its output) exactly what shape of data is expected, the same
  way a TypeScript interface constrains what a frontend can send an
  endpoint.
- **Say when to use it, not just what it does.** "Use this FIRST to find
  which note has the information you need" (from this phase's Exercise 2)
  steers a model toward the right multi-step plan far better than a bare
  description of the function's mechanics.
- **Never trust arguments blindly.** Every argument a model sends is
  untrusted input, exactly like a request body from a browser you don't
  control. Exercise 2's `read_file` tool guards against path traversal
  (`"../../secrets.txt"`) for this exact reason -- treat model output the
  way you'd treat user input in any public-facing API.

## 3. Frameworks map: LangChain/LangGraph, CrewAI, MCP

Once you've hand-rolled the loop above, the landscape of agent frameworks
stops looking mysterious -- they all automate pieces of it:

| Tool | What it adds over the raw loop |
|---|---|
| **LangChain** | A large library of pre-built integrations (LLM providers, vector stores, document loaders) and chaining utilities, so you compose steps instead of writing glue code. |
| **LangGraph** | Models the agent loop explicitly as a graph/state machine -- useful once you need branching logic, multiple cooperating agents, or the ability to pause/resume a long-running agent. |
| **CrewAI** | A layer on top for multi-agent setups: several LLM "roles" (e.g. researcher, writer, reviewer) collaborating on one task, with the framework managing hand-offs between them. |
| **MCP (Model Context Protocol)** | An open standard -- think of it as the USB (Universal Serial Bus) standard, but for connecting AI (Artificial Intelligence) applications to tools and data sources -- so a tool you build once (a database connector, a file-search server) can be reused by any MCP-compatible agent, not re-wired per framework. |

**Why hand-roll first?** You cannot debug what you don't understand. When
a LangGraph agent misbehaves -- calls the wrong tool, loops forever, hits
a rate limit at 2am -- the framework's error messages will make far more
sense if you've already built the loop, the tool dispatch, and the
turn-limit logic yourself. This phase deliberately delays frameworks to
Phase 10 and beyond for that reason. Once you reach for one, you'll be
choosing it for a real feature (multi-agent coordination, a standard tool
protocol) rather than because the raw loop felt intimidating.

## 4. Production hardening

A script that calls an LLM once, interactively, while you watch the
terminal is very different from one running unattended at 3am. Production
hardening means assuming things WILL go wrong and building for it:

- **Retries with backoff.** Transient failures -- a `429` (rate limit /
  quota exceeded) or a `5xx` (server-side failure) -- often succeed if you
  wait and try again. The `tenacity` library handles this declaratively:

  ```python
  @retry(
      stop=stop_after_attempt(3),
      wait=wait_exponential(multiplier=1, min=1, max=10),
      retry=retry_if_exception(is_retryable_error),
      reraise=True,
  )
  def call_model(...): ...
  ```

  Critically: **only retry the errors worth retrying.** A `400` (you sent
  a malformed request) will fail identically every time -- retrying it
  wastes time and quota instead of surfacing the real bug immediately.
  Exercise 3 has you write exactly this "should I retry this?" classifier.
- **Timeouts.** A hung network connection should fail loudly after a fixed
  number of seconds, not block your program forever. 30 seconds is a
  reasonable default for a single LLM call.
- **Rate-limit handling.** The free tier enforces a requests-per-minute
  cap. Retries-with-backoff (above) handle occasional bursts; for
  sustained heavy use, add your own client-side throttling so you fail
  gracefully instead of hammering a wall.
- **Response caching.** If the same prompt (or a close variant) gets asked
  repeatedly, cache the response. This cuts both cost and latency for
  free -- no model call at all beats even the fastest retry.
- **Structured logging of every call.** Log the prompt (or a hash/summary
  of it), the model name, latency, token counts, and success/failure --
  one JSON object per call, as a line in a log file (this format is
  called JSON Lines / JSONL: one independently-parseable JSON object per
  line, so you can append without ever rewriting the whole file). Without
  this, "why did our costs spike last Tuesday" or "why are users seeing
  errors" is unanswerable after the fact.
- **Graceful degradation.** If Gemini is down or you've exhausted your
  quota, falling back to a local model (Ollama, from Phase 7) with a
  lower-quality-but-available answer beats returning an error to the user.
  This is the same instinct as a web app falling back to a cached page
  when its database is unreachable.

## 5. Cost & latency thinking

Every token an LLM reads or writes costs money and time -- tokens are
this field's version of "database rows scanned" or "API calls billed."
Two techniques cut both at once:

- **Prompt caching.** If a large chunk of your prompt (a system prompt,
  a long document) is reused across many calls, some providers let you
  cache it server-side so you're not re-processing (and re-paying for)
  the same tokens every time.
- **Model tiering.** Send the easy, high-volume work to a cheap/fast/local
  model first, and only escalate to a larger, more expensive model when
  the cheap one is uncertain or the task is genuinely hard. This phase's
  mini-project uses exactly this pattern: a cheap/local model classifies
  urgency first, and only urgent items escalate to Gemini.

The web-dev instinct transfers directly: you wouldn't run an expensive
database query for something a cache or a cheap index lookup could answer
just as well. Tokens are the same trade-off, just priced per input/output
word-chunk instead of per query.

## 6. Deployment shapes

Agents don't have to live in a terminal forever. The typical progression,
in order of "how permanent does this need to be":

1. **CLI script** -- what every exercise in this phase is. You run it,
   it does one thing, it exits. Fine for anything you trigger by hand.
2. **Scheduled job** -- Windows Task Scheduler (or `cron` on Linux/Mac)
   runs the same script on a timer, unattended. This is where production
   hardening (Section 4) stops being optional -- nobody's watching the
   terminal to notice a hung connection at 3am.
3. **Web service** -- wrap the agent behind a small HTTP (HyperText
   Transfer Protocol) server (Flask or FastAPI in Python -- the same role
   Express plays in Node) so other programs, or a frontend, can call it
   on demand instead of waiting for the next scheduled run.
4. **Queue worker** -- for higher volume or longer-running jobs, a web
   request drops a task onto a queue and a separate worker process picks
   it up and runs the agent -- decoupling "accept the request" from "do
   the (possibly slow) work," the same pattern a Node app uses when it
   hands a job to a background worker instead of blocking a request.

Across all four shapes, **configuration should come from the environment**
(`GEMINI_API_KEY` and friends via environment variables, never hardcoded)
so the exact same code runs locally, in a scheduled task, and in a
deployed service without code changes -- just different environment
values, the same `.env` discipline you already use in a MERN
(MongoDB, Express, React, Node.js) stack.

## Exercises

Work through `exercises/` in order. Each file tells you what to do at the top.

- `01_agent_loop.py` -- hand-roll the agent while-loop with two tools
  (`calculator`, `today`); build a SAFE arithmetic evaluator instead of
  using Python's bare `eval()`.
- `02_multi_tool_agent.py` -- add `search_files`/`read_file` tools over a
  folder of sample notes; observe a multi-step tool chain, and guard
  `read_file` against path traversal.
- `03_robust_calls.py` -- wrap a Gemini call with `tenacity` retries
  (429/5xx only), a 30-second timeout, and JSON-Lines call logging.

## Mini-project

See `PROJECT.md`. Do it only after all exercises pass.

## Resources

### Must (do these)
- [Anthropic -- "Building Effective Agents"](https://www.anthropic.com/research/building-effective-agents) --
  THE agents article; the patterns here are provider-agnostic and apply
  just as well to Gemini as to any other model.
- [Lilian Weng -- "LLM Powered Autonomous Agents"](https://lilianweng.github.io/posts/2023-06-23-agent/) --
  the canonical deep survey of how agents are built and what goes wrong.
- [MCP introduction](https://modelcontextprotocol.io/) -- the emerging
  standard for connecting agents to tools and data sources; worth knowing
  even before you use it.

### Optional (go deeper)
- [LangGraph docs](https://langchain-ai.github.io/langgraph/) -- once
  you've outgrown hand-rolling the loop, this is where graph-based agent
  orchestration lives.
- [OpenAI -- "A practical guide to building agents"](https://cdn.openai.com/business-guides-and-resources/a-practical-guide-to-building-agents.pdf) --
  a different provider's take that converges on the same patterns as the
  Anthropic article above.

## Done when…

- [ ] `python -m py_compile` succeeds on all three files in `exercises/`.
- [ ] `01_agent_loop.py` and `02_multi_tool_agent.py` each print
      `All checks passed!` when run with a valid `GEMINI_API_KEY` set (and,
      without one, print setup instructions and exit cleanly).
- [ ] `03_robust_calls.py` prints `All checks passed!` and
      `exercises/outputs/calls.log` contains one valid JSON line per call
      made, including a logged failure from the deliberately-broken-key
      simulation.
- [ ] You can explain, in your own words, why the safe calculator walks an
      AST (Abstract Syntax Tree -- Python's parsed representation of code)
      instead of calling `eval()`, and why `read_file` must guard against
      path traversal.
- [ ] You can explain why retries should only happen for 429/5xx errors,
      never for 400s.
- [ ] `PROJECT.md`'s Document Triage Agent is done and meets its
      acceptance criteria.
