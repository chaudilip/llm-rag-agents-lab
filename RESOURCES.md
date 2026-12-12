# Resources

Every link here was checked on 2026-12-09. Official docs move; if a link is dead,
search for the page title.

## Start here: how LLMs work

Watch these before or during project 1. You do not need the maths to build things,
but you do need the mental model.

| Resource | Type | Time | Why |
|---|---|---|---|
| [Deep Dive into LLMs like ChatGPT](https://youtu.be/7xTGNNLPyMI) (Andrej Karpathy) | Video | 3.5 h | The best single overview: tokens, training, why models make things up. Watch it in parts. |
| [3Blue1Brown: Neural Networks](https://www.3blue1brown.com/topics/neural-networks) | Videos | 20-30 min each | Visual explanations. Chapters 5 and 6 cover transformers and [attention](https://www.3blue1brown.com/lessons/attention). |
| [The Illustrated Transformer](https://jalammar.github.io/illustrated-transformer/) (Jay Alammar) | Article | 45 min | The same ideas as diagrams you can re-read. |
| [Hugging Face LLM Course](https://huggingface.co/learn/llm-course/chapter1/1) | Course | Chapter 1: 2 h | Good reference when you want more depth on one topic. |

## Gemini API (projects 1 to 5)

The Gemini docs now live at `aistudio.google.com/docs`. Older `ai.google.dev` links
redirect there.

| Resource | Used in |
|---|---|
| [Getting started](https://aistudio.google.com/docs/get-started) | Project 1 |
| [Models](https://aistudio.google.com/docs/models) | Whenever a model name stops working |
| [Rate limits](https://aistudio.google.com/docs/rate-limits) | Project 1, and whenever you get a quota error |
| [Prompt design strategies](https://aistudio.google.com/docs/prompting-strategies) | Projects 1 and 2 |
| [Structured outputs](https://aistudio.google.com/docs/structured-output) | Project 2 |
| [Embeddings](https://aistudio.google.com/docs/embeddings) | Projects 3 and 4 |
| [Function calling](https://aistudio.google.com/docs/function-calling) | Project 5 |
| [Get an API key](https://aistudio.google.com/apikey) (needs a Google login) | Setup |

Note: the quickstart uses a newer call style (`client.interactions.create`). Many
older tutorials and blog posts use `client.models.generate_content`. Both exist;
follow the official quickstart and do not mix the two in one file.

## Prompting and evaluation

| Resource | Used in |
|---|---|
| [Prompt Engineering Guide](https://www.promptingguide.ai/) | Project 2 (few-shot prompting) |
| [Your AI Product Needs Evals](https://hamel.dev/blog/posts/evals/) (Hamel Husain) | Projects 2 and 4. Read this one twice. |
| [Ragas: Get Started](https://docs.ragas.io/en/stable/getstarted/) | Project 4 (optional automated RAG scoring) |

## Embeddings, vector search and RAG

| Resource | Used in |
|---|---|
| [Chroma: Getting Started](https://docs.trychroma.com/docs/overview/getting-started) | Projects 3 and 4 |
| [Sentence Transformers quickstart](https://sbert.net/docs/quickstart.html) | Project 3 (free local embeddings) |

## Agents

| Resource | Used in |
|---|---|
| [Building effective agents](https://www.anthropic.com/engineering/building-effective-agents) (Anthropic) | Project 5. Its tooling notes are dated, but the patterns and the "keep it simple" advice still hold. |

## Local models

| Resource | Used in |
|---|---|
| [Ollama quickstart](https://docs.ollama.com/quickstart) | Project 6 |
| [Ollama Python library](https://github.com/ollama/ollama-python) | Project 6 |
| [Ollama embeddings](https://docs.ollama.com/capabilities/embeddings) | Project 6 |

Your machine has 32 GB of RAM and no graphics card, so models run on the CPU.
Models around 3 to 4 billion parameters are fast, 8 billion is usable, larger is slow.

## Building the app

| Resource | Used in |
|---|---|
| [FastAPI tutorial](https://fastapi.tiangolo.com/tutorial/) | Project 7 |
| [Streamlit: Get started](https://docs.streamlit.io/get-started) | Project 3 (quick UI) |

## Kafka (project 8)

Checked on 2026-12-11.

| Resource | Used in |
|---|---|
| [Apache Kafka: Introduction](https://kafka.apache.org/intro) | Task 8.1. The concepts in one page. |
| [Apache Kafka: Quickstart](https://kafka.apache.org/quickstart) | Task 8.2. Use the Docker commands, not the download-and-run path (that one needs Java). |
| [apache/kafka Docker image](https://hub.docker.com/r/apache/kafka) | Task 8.2. Settings for the container. |
| [Install Docker Desktop on Windows](https://docs.docker.com/desktop/setup/install/windows-install/) | Task 8.2 |
| [Kafka and Python: Getting Started](https://developer.confluent.io/get-started/python/) | Task 8.3. Its steps assume Confluent Cloud in places; point the client at `localhost:9092` instead. |
| [Confluent Python client docs](https://docs.confluent.io/kafka-clients/python/current/overview.html) | Tasks 8.4 and 8.5: consumer groups, commits, delivery guarantees. |
| [confluent-kafka-python on GitHub](https://github.com/confluentinc/confluent-kafka-python) | Install notes and examples. |
| [Apache Kafka 101](https://developer.confluent.io/courses/apache-kafka/events/) (Confluent) | 16 short video lessons. Watch the first few alongside task 8.1. |

## Going deeper, later

Not needed for any project. Come back to these when you want to know what is
happening inside the model.

| Resource | Why |
|---|---|
| [Let's build GPT: from scratch, in code](https://youtu.be/kCc8FmEb1nY) (Andrej Karpathy) | Build a tiny GPT in Python. Needs basic PyTorch. |
| [Google Machine Learning Crash Course](https://developers.google.com/machine-learning/crash-course) | Classic ML: regression, classification, overfitting. |
