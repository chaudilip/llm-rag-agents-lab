# Learn AI by Building

Eight projects, built in order. Each one is a real, working tool, and each one adds
one new idea: LLM APIs, structured output, embeddings, RAG, agents, local models,
a full-stack app, and finally a live Kafka pipeline.

There are no lessons to read here and no starter code to fill in. You read the
official docs for one small thing, then you build that thing.

## How it works

1. Open [`tasks.csv`](tasks.csv) in a spreadsheet or your editor. It has 48 tasks.
2. Do them top to bottom. Each row tells you what to **read first**, what to **build**,
   and how you know you are **done**.
3. Change the `status` column from `todo` to `done` as you go.
4. Write your code in the matching folder under [`projects/`](projects/). Each folder
   has a short brief describing the finished project.

[`RESOURCES.md`](RESOURCES.md) lists every doc and video the tasks point to, plus a
few for background.

## The projects

| # | Project | The new idea | Folder |
|---|---|---|---|
| 1 | Terminal chatbot | Calling an LLM: tokens, history, streaming, limits | [`projects/01-terminal-chatbot`](projects/01-terminal-chatbot/) |
| 2 | Ticket sorter | Getting reliable JSON out of a model, and measuring accuracy | [`projects/02-ticket-sorter`](projects/02-ticket-sorter/) |
| 3 | Semantic search over a CSV | Embeddings and vector databases | [`projects/03-semantic-search`](projects/03-semantic-search/) |
| 4 | Ask my documents | RAG: chunking, retrieval, cited answers, evaluation | [`projects/04-ask-my-docs`](projects/04-ask-my-docs/) |
| 5 | Data analyst agent | Function calling and the agent loop | [`projects/05-data-analyst-agent`](projects/05-data-analyst-agent/) |
| 6 | Go offline | Running models locally with Ollama | [`projects/06-go-offline`](projects/06-go-offline/) |
| 7 | Ship it | A FastAPI + React app around your RAG pipeline | [`projects/07-ship-it`](projects/07-ship-it/) |
| 8 | Live pipeline with Kafka | Streaming: LLM work fed by a message log instead of a file | [`projects/08-kafka-pipeline`](projects/08-kafka-pipeline/) |

## Three rules

- **Type the code yourself.** Use an AI assistant to explain an error or review what
  you wrote. Do not ask it to write the task for you; that is the part that teaches you.
- **Read the doc before you build.** The `read_first` link is short on purpose. Skim
  nothing; run the examples on the page.
- **Measure before you improve.** From project 2 onward, every project has a small
  test set with known answers. Change one thing, re-run, write down the score.

## Setup

```powershell
.\.venv\Scripts\Activate.ps1
pip install -U google-genai python-dotenv
```

Get a free Gemini API key at <https://aistudio.google.com/apikey> and put it in a
file named `.env` in this folder (it is already ignored by git):

```
GEMINI_API_KEY=your-key-here
```

Install other packages when a task needs them. The task's doc page gives the
install command.

## About model names and the free tier

Gemini model names and free-tier limits change often. The tasks never name a model.
Use the one the [quickstart](https://aistudio.google.com/docs/get-started) shows, and
check the [models page](https://aistudio.google.com/docs/models) and
[rate limits page](https://aistudio.google.com/docs/rate-limits) when something stops
working.

If you run out of free quota, every project also works with a local model through
Ollama. Do task 6.1 early and carry on.

## The old curriculum

The earlier 11-phase version of this repo is kept in git under the tag
`old-curriculum`. To look at it: `git checkout old-curriculum`. To come back:
`git checkout master`.
