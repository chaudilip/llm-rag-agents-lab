# Glossary

Plain-English definitions for every AI term used across this repo's 11 phases.
One line each, grouped by the phase area they belong to. No jargon explaining jargon.

## Data / ML

- **Dataset** — a collection of examples (rows) you use to train or test a model; think of it as a database table or a CSV file full of examples.
- **Feature** — one input column/value a model learns from (e.g. "age", "region", "pixel brightness") — like a field on a JSON object.
- **Label** — the correct answer for one example, the thing you're trying to predict (e.g. "spam" / "not spam"); only present in training/test data, not in the real world.
- **Training** — the process of showing a model examples (features + labels) so it adjusts itself to predict labels accurately.
- **Model** — a function tuned from data instead of hand-written rules; you give it input, it gives you a prediction.
- **Overfitting** — when a model memorizes the training examples (including their noise) instead of learning the general pattern, so it does great on training data and poorly on new data.
- **Accuracy / Precision / Recall** — accuracy = % of all predictions that were correct; precision = of the things you predicted "yes", % that were actually yes; recall = of the things that were actually "yes", % you caught. Accuracy alone lies on imbalanced data.
- **Regression** — predicting a number (e.g. house price, temperature) rather than a category.
- **Classification** — predicting a category/label from a fixed set of choices (e.g. "cat" vs "dog", "spam" vs "not spam").
- **Epoch** — one full pass through the entire training dataset during training; models usually train for many epochs.

## LLM

- **Token** — a chunk of text (often a word-piece, not a whole word) that a language model reads/writes one unit at a time — the model's smallest unit of "reading," like a word is to a sentence.
- **Tokenizer** — the tool that splits text into tokens and turns them back into text; every model has its own tokenizer/vocabulary.
- **Embedding** — a list of numbers (a vector) representing the "meaning" of a piece of text, such that similar meanings end up as nearby numbers.
- **Transformer** — the neural network architecture behind modern LLMs; its key trick is attention (below), letting every token consider every other token at once.
- **Attention** — the mechanism inside a transformer where each token looks at all other tokens and decides which ones matter most for understanding it in context.
- **Parameter** — one of the many internal numbers (weights) a model learns during training; "7B model" means 7 billion of these numbers.
- **Context window** — the maximum number of tokens (prompt + conversation + response) a model can "see" at once — its short-term memory limit.
- **Temperature** — a setting that controls how random/creative vs. predictable a model's output is; low = safer/more repeatable, high = more varied/surprising.
- **Prompt** — the text you send a model to get a response — its entire input for that turn.
- **System prompt** — special instructions given to a model before the conversation starts, setting its role/behavior/rules (usually invisible to the end user).
- **Hallucination** — when a model states something false or made-up with total confidence, because it's completing plausible-sounding text, not looking facts up in a database.
- **Inference** — running an already-trained model to get a prediction/response (as opposed to training it); this is what happens every time you call an LLM API.

## Local

- **Quantization** — shrinking a model's numbers to lower precision (e.g. 16-bit → 4-bit) so it uses less memory and runs faster, at a small cost to accuracy.
- **GGUF (GPT-Generated Unified Format)** — a file format for storing quantized local models, used by tools like Ollama and llama.cpp; think of it as a compressed, portable model file.
- **VRAM (Video Random Access Memory)** — the memory on your graphics card (GPU); local models run fastest when they fit entirely in VRAM instead of spilling into regular RAM.
- **Ollama** — a tool that downloads, runs, and serves open-weight LLMs on your own machine via a simple local API — like `npm` plus a local dev server, but for models.

## RAG / Agents

- **Vector database** — a database built to store embeddings and quickly find the "most similar" ones to a query vector, instead of exact-match lookups.
- **Chunking** — splitting long documents into smaller pieces before embedding them, since models and retrieval both work better on bite-sized text.
- **Retrieval** — the step where you search a vector database for the chunks most relevant to a user's question.
- **RAG (Retrieval-Augmented Generation)** — feeding a model relevant retrieved text alongside a question, so it answers from your data instead of guessing from memory.
- **Semantic search** — searching by meaning (via embeddings) instead of by exact keyword match — finds "car" when you search "automobile".
- **Agent** — an LLM running in a loop that can call tools, see the results, and decide what to do next until it reaches a final answer.
- **Tool calling / Function calling** — a model's ability to say "call this function with these arguments" so your code can execute a real action (an API call, a database query) and feed the result back in.
- **MCP (Model Context Protocol)** — an open standard for connecting LLM apps to tools and data sources in a consistent way — like a USB standard, but for AI tool integrations.

## Production

- **Eval** — a repeatable test that scores how well your AI system performs on a set of known questions/tasks, so you can tell if a change made things better or worse.
- **Latency** — how long a request takes to get a response — the AI-app equivalent of page load time.
- **Rate limit** — the maximum number of requests (or tokens) an API allows in a given time window before it starts rejecting calls (usually with an HTTP 429).
- **Fine-tuning** — further training an existing model on your own examples so it adopts a specific style, format, or behavior; it does not reliably add new factual knowledge (use RAG for that).
- **LoRA (Low-Rank Adaptation)** — an efficient fine-tuning technique that trains a small set of extra parameters instead of the whole model, making fine-tuning cheap and fast.
- **Prompt injection** — an attack where untrusted input (a document, a webpage, a user message) contains hidden instructions that try to hijack what the model does — treat all untrusted text as potentially adversarial code.
