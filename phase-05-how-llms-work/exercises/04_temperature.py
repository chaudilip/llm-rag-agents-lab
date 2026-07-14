"""
Exercise 4: Temperature — why the same prompt gives different answers
==================================================================

What this teaches:
    LESSON.md section 6 explains that most LLM (Large Language Model) APIs
    (Application Programming Interfaces) don't always pick the single most
    likely next token -- they sample from a probability distribution, and
    "temperature" controls how sharp or flat that distribution is. This
    exercise makes that concrete with a toy next-token-prediction scenario:
    given fake logits (raw, un-normalized scores) for what word should come
    next after "The capital of France is", you'll implement
    `sample_with_temperature` and watch, over 100 samples at each of three
    temperatures, how much more (or less) predictable the output gets.

How to run it:
    python phase-05-how-llms-work/exercises/04_temperature.py

What success looks like:
    Prints a distribution table for temperatures 0.1, 1.0, and 2.0 (how many
    of 100 samples picked each candidate word), then:
        All checks passed!

If this fails:
    - `NotImplementedError: TODO ...` -> implement `softmax` first (TODO 1),
      then `sample_with_temperature` (TODO 2).
    - `ModuleNotFoundError: No module named 'numpy'` -> run
      `pip install -r phase-05-how-llms-work/requirements.txt` first.
    - `AssertionError` on the t=0.1 check -> this file seeds numpy's global
      random state with `np.random.seed(42)` once, at the top of the
      self-check, before any sampling happens, specifically so this exact
      run is reproducible on any machine. If you added extra calls into
      numpy's random module before the temperature loop runs, you'll shift
      the random stream and get different (but still valid-looking) counts
      -- don't add calls to `np.random` before the self-check's seed line.
"""

import numpy as np

# Toy next-token logits: fake raw scores an LLM might produce for "The
# capital of France is ___". Higher score = the model considers that word
# more likely to come next. These are made up, but shaped realistically:
# "Paris" is clearly the most likely continuation, with a long tail of
# decreasingly plausible (and one nonsensical) alternatives.
LOGITS = {
    "Paris": 5.0,
    "Lyon": 2.0,
    "Berlin": 1.0,
    "Rome": 0.5,
    "banana": -3.0,
}

TEMPERATURES = [0.1, 1.0, 2.0]
NUM_SAMPLES = 100


def softmax(x):
    """
    TODO 1: Return the softmax of 1D numpy array `x`.

    Rules:
      - Same numerically-stable recipe as 03_attention_toy.py: subtract the
        max before exponentiating, then normalize by the sum.

    Hints:
      - `shifted = x - np.max(x)`
      - `exps = np.exp(shifted)`
      - `return exps / exps.sum()`
    """
    raise NotImplementedError("TODO 1: implement softmax with the max-subtraction trick")


def sample_with_temperature(logits, t):
    """
    TODO 2: Given `logits` (a dict mapping token string -> raw score) and a
    temperature `t`, sample ONE token according to the temperature-scaled
    distribution, and return the chosen token string.

    Rules:
      - Divide the raw logit values by `t` BEFORE softmax -- this is what
        "temperature" means: a small `t` (e.g. 0.1) makes the division
        produce much bigger gaps between scores, which softmax then turns
        into a very peaked distribution; a large `t` (e.g. 2.0) shrinks the
        gaps, flattening the distribution toward uniform.
      - Turn the scaled logits into probabilities with your `softmax`
        function above.
      - Sample ONE token index using `np.random.choice(len(tokens),
        p=probabilities)` -- do NOT use `np.argmax` here, that would defeat
        the entire point of sampling.
      - Return the token STRING at that sampled index (not the index, not
        the probability).

    Hints:
      - `tokens = list(logits.keys())`
      - `values = np.array(list(logits.values()))`
      - `scaled = values / t`
      - `probs = softmax(scaled)`
      - `idx = np.random.choice(len(tokens), p=probs)`
      - `return tokens[idx]`
    """
    raise NotImplementedError(
        "TODO 2: implement sample_with_temperature using logits/t -> softmax -> np.random.choice"
    )


if __name__ == "__main__":
    print("=== Temperature self-check: toy 'capital of France' logits ===\n")

    # Seed ONCE, here, before any sampling -- this makes the entire run
    # (all three temperatures, in this fixed order) reproducible byte-for-
    # byte on any machine. Do not reseed between temperatures.
    np.random.seed(42)

    tokens = list(LOGITS.keys())
    argmax_token = tokens[int(np.argmax(list(LOGITS.values())))]
    print(f"Argmax token (highest raw logit): {argmax_token!r}\n")

    results = {}
    for t in TEMPERATURES:
        counts = {tok: 0 for tok in tokens}
        for _ in range(NUM_SAMPLES):
            chosen = sample_with_temperature(LOGITS, t)
            counts[chosen] += 1
        results[t] = counts

        print(f"--- Temperature {t} ({NUM_SAMPLES} samples) ---")
        for tok in tokens:
            bar = "#" * counts[tok]
            print(f"  {tok:8s}: {counts[tok]:3d}  {bar}")
        print()

    print(
        "Notice the pattern: at t=0.1 the distribution is so sharp that "
        f"{argmax_token!r} wins almost every single time -- low temperature "
        "means near-deterministic output. By t=2.0, the long-tail "
        "alternatives (even 'banana', the implausible one) start winning "
        "occasionally -- high temperature means more variety, and more risk "
        "of a nonsensical answer. This is exactly why the same prompt can "
        "give you a different answer on two different runs (LESSON.md "
        "section 6)."
    )

    low_temp_argmax_rate = results[0.1][argmax_token] / NUM_SAMPLES
    print(f"\nt=0.1 picked {argmax_token!r} in {low_temp_argmax_rate * 100:.0f}% of runs")

    assert low_temp_argmax_rate > 0.9, (
        f"Expected t=0.1 to pick the argmax token ({argmax_token!r}) in more "
        f"than 90% of runs, got {low_temp_argmax_rate * 100:.0f}%"
    )
    print("OK t=0.1 picked the argmax token in more than 90% of runs")

    print("\nAll checks passed!")
