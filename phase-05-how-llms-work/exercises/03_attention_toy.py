"""
Exercise 3: Attention, by hand — a numpy toy transformer
==================================================================

What this teaches:
    LESSON.md section 4 describes attention in words: every token compares
    its Query against every token's Key, turns those comparison scores into
    weights with softmax, then blends every token's Value together using
    those weights. This exercise makes you implement that exact recipe in
    plain numpy, on four small, fully-labeled toy word-vectors -- no
    library, no black box, no real transformer -- so you can trace every
    number by hand and see attention actually happen.

    The toy scenario: four "words" -- cat, dog, the, runs -- each have a
    hand-picked 3-dimensional vector. A fifth vector, the QUERY, represents
    something like the word "it" in a sentence such as "The cat sat. It was
    tired." -- and it's deliberately built to look like the vector for
    "cat". Running attention should show the query paying most of its
    attention to "cat", a good amount to the similar word "dog", and almost
    none to the function word "the" -- exactly the behavior LESSON.md
    section 4 describes in prose.

How to run it:
    python phase-05-how-llms-work/exercises/03_attention_toy.py

What success looks like:
    Prints the raw scores, the softmax weights, and the final attention
    output, then:
        All checks passed!

If this fails:
    - `NotImplementedError: TODO ...` -> implement `softmax` first (TODO 1),
      then `attention` (TODO 2) -- `attention` depends on `softmax`.
    - `ModuleNotFoundError: No module named 'numpy'` -> run
      `pip install -r phase-05-how-llms-work/requirements.txt` first.
    - Shape errors (e.g. "operands could not be broadcast together") ->
      check that `K` and `V` are 2D arrays of shape (num_words, dim) and `q`
      is a 1D array of shape (dim,); `K @ q` should give you one score per
      word, a 1D array of shape (num_words,).
    - This exercise is 100% deterministic (no randomness at all) -- if your
      numbers don't match the comments, it's a bug in your implementation,
      not a seed issue.
"""

import numpy as np

WORDS = ["cat", "dog", "the", "runs"]

# Hand-picked toy word-vectors (3 dimensions each). Real embeddings (see
# 02_embeddings.py) have hundreds of dimensions and are learned from data --
# these are deliberately simple and made-up so the attention math is easy to
# trace by hand. Both K (Key) and V (Value) reuse these same vectors here,
# for simplicity; in a real transformer, Key and Value come from two
# different learned projections of the same token.
WORD_VECTORS = np.array([
    [3.0, 0.0, 0.0],  # cat
    [2.0, 0.5, 0.0],  # dog
    [0.0, 0.0, 3.0],  # the
    [0.3, 3.0, 0.0],  # runs
])

# The Query: stands in for a word like "it", built to point in the same
# direction as "cat" -- attention should therefore favor "cat" heavily.
QUERY = np.array([3.0, 0.0, 0.0])


def softmax(x):
    """
    TODO 1: Return the softmax of 1D array `x` -- a same-shaped array of
    positive numbers that sum to 1.

    Rules:
      - Subtract `x.max()` from `x` BEFORE exponentiating (this is the
        standard "numerically stable softmax" trick -- it doesn't change
        the result mathematically, since softmax is shift-invariant, but it
        prevents `np.exp` from overflowing on large inputs).
      - Then exponentiate with `np.exp`, and divide by the sum.

    Hints:
      - `shifted = x - np.max(x)`
      - `exps = np.exp(shifted)`
      - `return exps / exps.sum()`
    """
    raise NotImplementedError("TODO 1: implement softmax with the max-subtraction trick")


def attention(q, K, V):
    """
    TODO 2: Compute dot-product attention and return `(output,
    weights)`, where `output` is a 1D array (same shape as one row of V) and
    `weights` is a 1D array of per-word attention weights (shape
    (num_words,), summing to 1).

    Rules:
      - Raw scores: `K @ q` gives one dot-product score per row of `K`
        (one per word) -- a bigger dot product means the query and that
        word's Key point in a more similar direction, i.e. "more relevant."
      - Weights: run the raw scores through your `softmax` function above to
        turn them into a probability-like distribution.
      - Output: the weighted sum of every row of `V`, weighted by
        `weights` -- this is `weights @ V`.
      - Return `(output, weights)` in that order.

    Hints:
      - `scores = K @ q`
        (real transformers also divide scores by sqrt(d_k) — "scaled"
        dot-product attention; omitted here to keep the toy minimal)
      - `weights = softmax(scores)`
      - `output = weights @ V`
      - `return output, weights`
    """
    raise NotImplementedError("TODO 2: implement attention as scores -> softmax -> weighted sum of V")


if __name__ == "__main__":
    print("=== Attention self-check: toy cat/dog/the/runs vectors ===\n")

    K = WORD_VECTORS.copy()
    V = WORD_VECTORS.copy()

    raw_scores = K @ QUERY
    print("Raw scores (query . key, one per word):")
    for word, score in zip(WORDS, raw_scores):
        print(f"  {word:6s}: {score:6.3f}")

    output, weights = attention(QUERY, K, V)

    print("\nAttention weights (after softmax -- sums to 1):")
    for word, w in zip(WORDS, weights):
        print(f"  {word:6s}: {w:.4f}")

    print(f"\nWeights sum to: {weights.sum():.6f}")
    print(f"Attention output vector: {output}")

    top_word = WORDS[int(np.argmax(weights))]
    print(
        f"\nThe query attended most strongly to {top_word!r} -- exactly what "
        "we'd hope for, since QUERY was built to look like the 'cat' vector. "
        "Notice how little attention went to 'the': a function word "
        "contributes almost nothing to this query's meaning, the same way a "
        "real transformer learns to mostly ignore filler words when they "
        "aren't relevant to resolving a pronoun."
    )

    assert abs(weights.sum() - 1.0) < 1e-6, (
        f"Expected attention weights to sum to 1.0, got {weights.sum()}"
    )
    print("\nOK weights sum to 1.0")

    assert top_word == "cat", f"Expected 'cat' to get the most attention, got {top_word!r}"
    print("OK 'cat' received the most attention, as expected")

    cat_weight = weights[WORDS.index("cat")]
    assert cat_weight > 0.9, (
        f"Expected 'cat' to dominate the attention weights (> 0.9), got {cat_weight:.4f}"
    )
    print(f"OK 'cat' weight ({cat_weight:.4f}) is comfortably above 0.9")

    the_weight = weights[WORDS.index("the")]
    assert the_weight < 0.01, (
        f"Expected 'the' to receive almost no attention (< 0.01), got {the_weight:.4f}"
    )
    print(f"OK 'the' weight ({the_weight:.4f}) is comfortably below 0.01")

    print("\nAll checks passed!")
