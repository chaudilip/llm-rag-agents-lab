# Phase 05 — How LLMs Work

**Prerequisites:** Phase 04 (Computer Vision) · **Est. effort:** 4-5 sessions (~2-3 hours each)

This phase is the conceptual heart of the whole journey. Phase 04 is the formal
prerequisite (it's the phase right before this one), but the ideas you'll
actually lean on are from Phase 03 (ML Fundamentals) — a model as a function
tuned from data, training vs. inference, overfitting. Everything here builds on
that, applied to text instead of numbers or images.

An **LLM (Large Language Model)** is the technology behind ChatGPT, Claude,
Gemini, and every other AI (Artificial Intelligence) chat product you've used.
By the end of this phase you'll understand what one actually *is*, well enough
to explain it to a fellow web developer without hand-waving — that's the whole
point of `PROJECT.md`.

## What you'll learn

- The one-sentence truth: an LLM predicts the next token, repeatedly, and
  everything else is scaffolding built around that one trick.
- Tokens — how text is chopped into pieces a model can actually consume, why
  that explains weird failures like "strawberry," and why "context window" is
  really just a budget, measured in dollars as much as words.
- Embeddings — how a model represents *meaning* as coordinates in space, the
  idea that will power Retrieval-Augmented Generation (RAG) in a later phase.
- Attention — how a transformer (the architecture behind every modern LLM)
  decides which words matter to which other words, and why that's what lets
  these models understand context at all.
- The training pipeline — pretraining, fine-tuning, and preference tuning
  (RLHF, Reinforcement Learning from Human Feedback) — and why it directly
  explains hallucination.
- Sampling — why the same prompt gives you a different answer every time, and
  the temperature/top-p (nucleus sampling) knobs that control it.
- The vocabulary you need to read any model card or leaderboard without
  getting lost: parameters, weights, inference vs. training, open-weights vs.
  closed models.

## 1. The one-sentence truth

Here is the entire idea, before any of the machinery: **an LLM is a function
that takes in some text and predicts the single most likely next word-piece,
one at a time, in a loop.**

That's it. Ask it "The capital of France is" and it computes a probability for
every possible next piece of text — "Paris" gets a very high score, "banana"
gets a score near zero — picks one (usually the highest-scoring one, more on
that in section 6), appends it, and repeats the entire process with the new,
longer text as input. A whole essay, a working Python function, a poem — all
of it is produced one small piece at a time, in a loop that never looks more
than one step ahead.

If you've built a web app, compare it to a `while` loop calling a `/next-word`
endpoint: send the conversation so far, get back one word, append it, send the
conversation again (now one word longer), repeat until the model emits a
special "stop" signal. There's no separate "understanding module," no database
of facts being consulted, no planning step that happens before writing starts
(despite how deliberate a good answer can look) — it is next-token prediction,
run in a loop, at a scale large enough that the *behavior* that falls out of
it looks like reasoning, knowledge, and conversation. Every section below is
really just answering: how does a next-token predictor get *good enough* that
this illusion holds up?

## 2. Tokens — the model's actual alphabet

A model doesn't see words. It sees **tokens** — chunks of text, typically a
few characters long, that come from a fixed vocabulary the model was built
with (for OpenAI's `cl100k_base` vocabulary, used by Exercise 1, there are
about 100,000 possible tokens). A word like "the" is usually one token. Rarer
or longer words get split into multiple pieces: "unbelievable" might become
`un` + `believable`, or something like it.

This splitting scheme is called **BPE (Byte Pair Encoding)**: starting from
individual characters, the algorithm repeatedly merges the most frequently
co-occurring pair of pieces into a single new piece, built once from a huge
training corpus, then frozen and reused for every request forever after
(the same way an API's route table is decided at build time, not
renegotiated per request). Common English words end up as single tokens
because they appeared constantly in training; rare words, typos, and
non-English scripts get chopped into more, smaller pieces, because BPE never
saw them often enough to justify giving them their own single token.

This is exactly why "strawberry" trips models up on questions like "how many
r's are in strawberry?" — the model never sees the eight letters `s-t-r-a-w-
b-e-r-r-y`. Exercise 1 will show you tiktoken's `cl100k_base` splits it into
three pieces: `str`, `aw`, `berry`. The model is reasoning over three
opaque chunks, not eight characters, so counting individual letters inside a
token is asking it to see something it structurally cannot see — like asking
a JavaScript function to read a property that was never on the object you
passed it.

**Context window = token budget = cost.** Every LLM has a maximum number of
tokens it can hold in one request — the "context window" — covering your
prompt, any conversation history, and the model's reply combined, the same
way an HTTP (Hypertext Transfer Protocol) request has a body size limit.
Run out of room and older messages get dropped or the request fails outright.
Cloud LLM API (Application Programming Interface) providers also bill *per
token*, both in and out — so a wordier prompt or a rambling system message is
not free, the same way extra bytes over the wire cost you bandwidth. Knowing
roughly how many tokens your text costs (Exercise 1) is a practical skill, not
just trivia — it's the unit every pricing page and rate limit is measured in.

## 3. Embeddings — meaning as coordinates

An **embedding** is a list of numbers (a vector) that represents the *meaning*
of a piece of text — a word, a sentence, a whole document. The core idea:
texts with similar meaning get vectors that sit close together in that
space, and texts with unrelated meaning end up far apart. "The cat sat on the
mat" and "A kitten rested on the rug" would land near each other; "The stock
market crashed today" would land somewhere else entirely — even though none
of those sentences share many literal words.

Think of it like a spreadsheet where every row is a piece of text and every
column is some abstract dimension of meaning nobody explicitly labeled (not
literally "is-about-animals" or "is-about-finance," but something a lot like
that, discovered automatically during training). "Distance" between two rows
becomes a number you can compute, most commonly **cosine similarity**
(Exercise 2 has you implement it from scratch in numpy): it measures the angle
between two vectors, giving 1.0 for identical direction (very similar
meaning), 0 for unrelated, and -1.0 for opposite. That number is the whole
trick behind a semantic search engine: embed a search query, embed every
document once ahead of time, and return whichever documents have the highest
cosine similarity to the query — no keyword matching required.

This is the exact mechanism that will power **RAG (Retrieval-Augmented
Generation)** in a later phase: instead of hoping an LLM "knows" your private
documents, you embed them, store the vectors, and at question time retrieve
the most similar chunks and hand them to the model as context. Embeddings are
also *not* the same object as the tokens from section 2 — tokens are how text
is chopped up before the model reads it; embeddings are the meaning-vectors
the model (or a smaller dedicated embedding model, like the one Exercise 2
uses) produces from those tokens.

## 4. Attention and transformers

The **transformer** is the neural network architecture behind every LLM in
production today (GPT — Generative Pre-trained Transformer — literally has it
in the name). Its key idea is **attention**: for every token in a piece of
text, the model asks "which of the *other* tokens in this text are relevant
to understanding me?" and blends information from those relevant tokens in,
weighted by how relevant each one is.

Concretely — and this is exactly what Exercise 3 makes you implement by hand
in numpy, with toy word-vectors instead of real ones — each token is turned
into three vectors: a **Query** (what am I looking for?), a **Key** (what do I
have to offer?), and a **Value** (the actual content I'll contribute if
picked). Attention for one token works like this:

1. Compare that token's Query against every token's Key (including its own)
   with a dot product — a bigger dot product means "more relevant."
2. Run those comparison scores through **softmax** (a function that turns any
   list of numbers into positive weights that sum to 1) so they become a
   clean probability-like distribution over "how much attention to pay to
   each token."
3. Use those weights to compute a weighted average of every token's Value.
   That weighted blend becomes the new, context-aware representation of the
   original token.

A concrete example: in "The cat sat because it was tired," the word "it"
needs to figure out that it refers to "cat," not "sat" or "the." Attention is
the mechanism that lets "it" look at every other word in the sentence,
score "cat" as highly relevant (high dot product between the query for "it"
and the key for "cat"), and pull most of its meaning from "cat" almost as if
it briefly became a synonym for "cat" in that sentence — exactly the toy
scenario Exercise 3 reconstructs by hand, with numbers you can trace end to
end.

A **layer** does this once, for every token, all at once (hence "every token
looks at every other token"); a real transformer stacks dozens of these
layers on top of each other, each one refining the representation further —
early layers might just resolve "which noun does this pronoun point to,"
later layers combine that with dozens of other tokens' worth of context to
build up something like "the overall topic of this paragraph is X." Nobody
hand-designs what each layer learns to look for — it emerges from training,
the same way section 3's embedding dimensions aren't hand-labeled either.

This is the single hardest thing in this lesson to picture in your head from
text alone. Jay Alammar's "Illustrated Transformer" (in Resources below) is
the diagram that made this click for a generation of engineers — read it
alongside this section, not instead of it.

## 5. The training pipeline — and why models hallucinate

An LLM is built in stages, and each stage teaches it something different:

1. **Pretraining.** The model is shown an enormous amount of internet-scale
   text (hundreds of billions to trillions of tokens) and given exactly one
   task, over and over: predict the next token. No labels, no human grading —
   the "correct answer" is just whatever token actually came next in the real
   text. This single, repetitive task is where the model picks up grammar,
   facts, coding patterns, reasoning-like behavior — everything — purely as a
   side effect of getting extremely good at next-token prediction across a
   huge and varied dataset.
2. **Fine-tuning (instruction tuning).** A raw pretrained model just continues
   whatever text you give it — ask it a question and it might continue with
   *more questions*, because that's a plausible continuation of a question,
   too. Fine-tuning retrains the model on examples of instructions paired
   with the kind of helpful, direct responses you actually want, teaching it
   the "chat assistant" behavior you're used to.
3. **RLHF (Reinforcement Learning from Human Feedback) / preference tuning.**
   Humans rank multiple model responses to the same prompt from best to
   worst; the model is further tuned to produce more of what humans preferred
   — more helpful, more honest, less likely to produce harmful content. This
   is the stage most responsible for a model "feeling" polite, careful, and
   aligned with what you actually asked for, rather than just plausible.

Why do models **hallucinate** (state confident-sounding falsehoods)? Because
none of these three stages ever gave the model a lookup mechanism. At no
point does it query a database of verified facts — it always completes text
with whatever continuation its training made *statistically plausible*.
Most of the time, "plausible" and "true" line up, because true statements
dominated the training data. But when a model is asked something obscure, or
pushed to be specific (an exact citation, a version number, a date), it will
still produce the *most plausible-sounding* continuation even if no such fact
exists — it has no internal "I don't actually know this" signal to fall back
on unless training specifically taught it to say so. This is the single most
important thing to internalize about LLMs: fluent and confident is not the
same claim as correct.

## 6. Sampling — why you get a different answer every time

If a model always picked the single most likely next token (called **greedy
decoding**, always taking the argmax — the position of the highest value),
the same prompt would produce the exact same output, character for character,
every single time. In practice it usually doesn't, because most LLM APIs
*sample* from the probability distribution instead of always taking the top
pick — and two knobs control how random that sampling is:

- **Temperature** divides the raw scores (logits) by a number before turning
  them into probabilities with softmax. A low temperature (like 0.1) sharpens
  the distribution — the already-most-likely token becomes *even* more
  dominant, so outputs are consistent, almost deterministic. A high
  temperature (like 2.0) flattens the distribution — lower-probability
  tokens get a real chance of being picked, so outputs are more varied and
  more surprising, but also more likely to wander off-topic or make mistakes.
  Exercise 4 has you implement this and watch it happen over 100 runs.
- **Top-p (nucleus sampling)** takes a different approach: instead of
  reshaping every probability, it keeps only the smallest set of top tokens
  whose probabilities add up to `p` (e.g. 0.9), throws away the long tail of
  unlikely tokens entirely, and samples from what's left. It's a way to say
  "stay creative, but never pick something wildly implausible."

This is why asking a model the same question twice can produce two
differently-worded (but both reasonable) answers: it isn't inconsistency or a
bug, it's the sampling step working as designed. For tasks where you want
reproducible output (data extraction, code generation you'll run
automatically), set temperature low or to 0; for open-ended writing where you
want variety, a higher temperature is often a feature, not a flaw.

## 7. Model anatomy vocabulary

A short glossary you'll need to read any model card, leaderboard, or API
pricing page without getting lost:

- **Parameters** — the individual numbers inside the model (the weights and
  biases of its neural network layers) that get adjusted during training.
  "7B" or "70B" means 7 billion or 70 billion parameters. More parameters
  generally means more capacity to learn complex patterns, at the cost of
  more memory and compute to run — roughly analogous to comparing a small
  script to a large codebase: more "moving parts" can do more, but also costs
  more to host and run.
- **Weights** — another name for those same trained parameter values,
  specifically when you're talking about them as a downloadable artifact
  (a folder of files representing the trained model, the same conceptual
  role a compiled binary or a `node_modules` folder plays for a codebase).
- **Training vs. inference** — training is the (extremely expensive, done
  once by the model's creator) process of adjusting all those parameters from
  data; inference is (comparatively cheap) the process of running the
  already-trained, frozen model on new input to get an output — what happens
  every time you send a prompt. You will do inference constantly in this
  course; you will not train an LLM from scratch (that's reserved for the
  optional "Let's build GPT" resource below, for the curious).
- **Open-weights vs. closed models** — an open-weights model (e.g. Llama,
  Mistral) ships its trained parameter files publicly, so anyone can download
  and run it themselves (including fully offline, via tools like Ollama,
  which you'll use in a later phase). A closed model (e.g. `gemini-2.5-flash`,
  which you'll use starting next phase, GPT-4, Claude) is only accessible
  through the provider's API — you send text over the network and get text
  back, with no access to the underlying weights at all. (Model names rotate
  frequently; check https://ai.google.dev/gemini-api/docs/models for
  whatever's current when you get there.)

## Exercises

Work through `exercises/` in order. Each file tells you what to do at the top.

- `01_tokens.py` — tiktoken's `cl100k_base` tokenizer: count tokens, compare
  English prose vs. code vs. a Hindi transliteration, and print the actual
  subword pieces so you can *see* what section 2 described.
- `02_embeddings.py` — the `all-MiniLM-L6-v2` sentence-embedding model: embed
  six sentences, implement cosine similarity in numpy, and confirm the two
  cat-related sentences land closest together, illustrating section 3.
- `03_attention_toy.py` — a pure-numpy toy transformer: implement `softmax`
  and scaled dot-product attention over four hand-picked word-vectors, and
  watch a query end up "mostly about" the word it should be about, matching
  section 4's walk-through.
- `04_temperature.py` — sample from a toy set of next-token logits at three
  temperatures and see, over 100 runs each, exactly how much more
  (or less) random the output gets, matching section 6.

## Mini-project

See `PROJECT.md`. Do it only after all exercises pass.

## Resources

### Must (do these)
- [3Blue1Brown — "But what is a GPT?" and the attention chapters](https://www.youtube.com/playlist?list=PLZHQObOWTQDNU6R1_67000Dx_ZCJB-3pi) —
  the best visual explanation of transformers and attention ever made; watch
  before and after section 4, the mental images stick.
- [Andrej Karpathy — "Deep Dive into LLMs like ChatGPT"](https://www.youtube.com/watch?v=7xTGNNLPyMI) —
  a general-audience walk through the entire pipeline in section 5, from raw
  internet data all the way to RLHF, from someone who has built these models.
- [Jay Alammar — "The Illustrated Transformer"](https://jalammar.github.io/illustrated-transformer/) —
  the classic diagrams for section 4; read this side-by-side with Exercise 3,
  it's the missing picture for the Query/Key/Value walk-through above.

### Optional (go deeper)
- [Andrej Karpathy — "Let's build GPT: from scratch, in code, spelled out"](https://www.youtube.com/watch?v=kCc8FmEb1nY) —
  advanced and long, but genuinely rewarding: you'll write a working
  miniature transformer by hand and never see attention as a black box again.
- [Stephen Wolfram — "What Is ChatGPT Doing... and Why Does It Work?"](https://writings.stephenwolfram.com/2023/02/what-is-chatgpt-doing-and-why-does-it-work/) —
  a long-form, first-principles piece for building deeper intuition once the
  basics above feel solid.

## Done when…

- [ ] `python -m py_compile` succeeds on all four files in `exercises/`.
- [ ] All four exercises print `All checks passed!` when you run them.
- [ ] You can explain, in your own words, the one-sentence truth from section
      1, and why everything else in this lesson is scaffolding around it.
- [ ] You can explain why "strawberry" trips models up, using the word
      "token" correctly.
- [ ] You can explain, without notes, what a Query, a Key, and a Value are
      doing in one sentence each.
- [ ] You can explain why a model hallucinates in terms of "plausible
      completion," not "the model is buggy" or "the model is lying."
- [ ] You can explain why temperature changes the same prompt's output from
      run to run.
- [ ] `PROJECT.md`'s `EXPLAINER.md` is written and a named colleague or
      friend has read it and correctly answered your 3 quiz questions.
