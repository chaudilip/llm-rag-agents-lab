# Mini-project: The Explainer

Do this after all four exercises in `exercises/` print `All checks passed!`.

## What you're building

A single document, `EXPLAINER.md` (in this project's own folder, separate
from `exercises/` — create it as `phase-05-how-llms-work/explainer/EXPLAINER.md`),
that teaches a fellow web developer — someone comfortable with the MERN stack
(MongoDB, Express, React, Node.js) or an equivalent Python web stack, but new
to AI (Artificial Intelligence) — exactly how an LLM (Large Language Model)
answers the question **"What is the capital of France?"**, end to end.

This is the Feynman technique in practice: physicist Richard Feynman's idea
that if you can't explain a thing simply, in your own words, to someone who
doesn't already know it, you don't actually understand it yet — you've only
memorized the vocabulary. Writing `EXPLAINER.md` is the real test of whether
`LESSON.md` sank in, not just whether the exercises' asserts passed.

## What `EXPLAINER.md` must cover

Walk through the full pipeline, in order, using **outputs from your own four
exercises as illustrations** — not abstract descriptions, actual numbers and
text your code produced:

1. **Tokenize.** Show what `"What is the capital of France?"` actually looks
   like once tokenized (run it through `01_tokens.py`'s `count_tokens`
   helper, or a quick one-off script that reuses its tokenizer) — the token
   count, and ideally the individual token strings. Explain, in your own
   words, why the model never sees this as one clean string of characters.
2. **Embed.** Explain what it would mean for this question, and a document
   containing the actual answer, to be embedded and compared by cosine
   similarity — reuse the cosine similarity intuition and a real number from
   `02_embeddings.py`'s output as your illustration, even though this
   particular question doesn't require retrieval to answer (mention *when*
   embeddings would matter here — e.g. if the model were doing RAG,
   Retrieval-Augmented Generation, over a private document instead of
   relying on facts learned during training).
3. **Attention layers.** Explain, using `03_attention_toy.py`'s toy output as
   your stand-in example, how tokens like "capital" and "France" would attend
   strongly to each other across the transformer's layers — pull in the
   actual attention weights your toy example produced as a concrete number to
   point at ("in my toy example, the query attended to its target word with
   weight X, and to an unrelated word with weight Y — that's the same kind of
   mechanism happening here, at a scale of billions of parameters instead of
   four toy vectors").
4. **The next-token loop.** Explain that the answer "Paris" isn't looked up —
   it's produced one token at a time, each new token appended to the input
   before predicting the next one, until a stop token is produced. Connect
   this back to section 1 of `LESSON.md` (the one-sentence truth) explicitly.
5. **Sampling.** Use `04_temperature.py`'s output table as your illustration
   of why this exact question, asked at a low temperature, reliably comes
   back "Paris" almost every time — while a higher temperature could
   occasionally produce a differently-worded (or, in the extreme, wrong)
   answer. Explain why a factual-lookup-style question like this one is a
   good candidate for a low temperature setting in a real application.

Tie it together with a short closing section: in plain English, one paragraph,
summarize the entire pipeline as a single flow (tokenize -> embed -> attend ->
predict next token -> sample -> repeat) the way you'd sketch a request's
journey through an Express middleware chain for a new teammate.

## Step 1: Write a first draft

Don't aim for perfect prose on the first pass — get every one of the five
pipeline stages above down in your own words, each backed by a real number or
output from your exercises, not a placeholder.

## Step 2: Write 3 quiz questions

At the end of `EXPLAINER.md`, add a short "Quiz" section with 3 questions
that test whether your reader actually absorbed the pipeline, not just
skimmed it. Good quiz questions ask the reader to *apply* an idea, not just
recall a definition — for example:

- "Why does the model's answer come out one token at a time instead of all
  at once?"
- "If I asked this same question at temperature 2.0 a hundred times, would
  you expect the exact same wording every time? Why or why not?"
- "The model didn't 'look up' Paris in a database when answering. What did
  it do instead, and why does that matter for whether you should trust an
  LLM's answer to an obscure or unverifiable question?"

Write your own three, tailored to whatever you emphasized in your draft —
these are just examples of the *kind* of question that counts.

## Step 3: Have someone read it

Send `EXPLAINER.md` to a real, named person — a colleague, a friend, anyone
with general software background but no AI background works. Ask them to
read it and answer your 3 quiz questions, in their own words, without you
coaching them through it live. Record their name and their actual answers (or
a faithful paraphrase) at the bottom of `EXPLAINER.md`, under a "Review"
heading.

If they get a question wrong or give a fuzzy answer, that's useful signal,
not failure — it tells you exactly which part of your explanation needs to
be rewritten. Revise the relevant section and, if practical, have them
re-read just that part.

## Acceptance criteria

- [ ] `EXPLAINER.md` exists at
      `phase-05-how-llms-work/explainer/EXPLAINER.md` and covers all five
      pipeline stages (tokenize, embed, attention layers, next-token loop,
      sampling), each illustrated with a real output from one of your four
      exercises — not a generic description with no numbers attached.
- [ ] The closing paragraph states the full pipeline as a single flow, in
      plain English, in one paragraph.
- [ ] A "Quiz" section exists with exactly 3 questions that require applying
      an idea, not just recalling a definition.
- [ ] A named reader (real person, real name) has read it and answered all 3
      quiz questions; their answers (or a faithful paraphrase) are recorded
      under a "Review" heading at the bottom of the file.
- [ ] Rereading your own `EXPLAINER.md` cold, you can explain every sentence
      in it without needing to go back to `LESSON.md` for a reminder — that's
      the actual Feynman-technique success condition, not just "the file
      exists."

## Stretch goals (optional)

- [ ] Add a hand-drawn or diagram-tool sketch of the pipeline (tokenize ->
      embed -> attend -> predict -> sample) as an image, embedded in
      `EXPLAINER.md`.
- [ ] Extend the explainer to cover a *second* question that's more likely to
      cause hallucination (something obscure, or something that changed
      recently) and contrast why that one is riskier than "capital of
      France," using section 5 of `LESSON.md` (why models hallucinate).
