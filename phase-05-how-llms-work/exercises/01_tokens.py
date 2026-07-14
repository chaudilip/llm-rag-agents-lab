"""
Exercise 1: Tokens — the model's actual alphabet
==================================================================

What this teaches:
    LLM (Large Language Model) APIs (Application Programming Interfaces)
    never see raw characters or whole words -- they see "tokens," chunks of
    text from a fixed vocabulary decided when the tokenizer was built (see
    LESSON.md section 2). This exercise uses tiktoken -- OpenAI's open-source
    tokenizer library, whose `cl100k_base` vocabulary is a widely-used
    reference tokenizer -- to make that concrete: you'll count tokens for a
    few different kinds of text, print the actual subword pieces so you can
    *see* the split happen, and reproduce the classic "strawberry" failure
    mode where a word gets chopped into pieces that don't line up with its
    letters.

How to run it:
    python phase-05-how-llms-work/exercises/01_tokens.py

What success looks like:
    Prints token counts and token pieces for several strings, then:
        All checks passed!

If this fails:
    - `NotImplementedError: TODO ...` -> implement the TODO functions below
      in order; each docstring says exactly what tiktoken call to use.
    - `ModuleNotFoundError: No module named 'tiktoken'` -> run
      `pip install -r phase-05-how-llms-work/requirements.txt` first.
    - First run is slow / needs internet -> tiktoken downloads its encoding
      file (a small vocabulary/merge-rules file, a few MB) from the network
      the first time `cl100k_base` is requested, then caches it locally
      (typically under a `.tiktoken_cache` or your OS's user cache
      directory) -- every run after that is instant and fully offline.
    - `AssertionError` on the fixed-string count -> tokenizer vocabularies
      are versioned and don't change silently, so this should never happen
      with `cl100k_base` specifically -- if it does, make sure you didn't
      change the string being encoded.
"""

import tiktoken

ENCODING_NAME = "cl100k_base"

# A fixed string whose token count we've measured ahead of time (see the
# assert at the bottom). Do not edit this string -- the assert depends on it
# exactly as written, including the trailing period.
FIXED_STRING = "The quick brown fox jumps over the lazy dog."

ENGLISH_SENTENCE = "The chef quickly prepared a delicious three-course meal."
CODE_SNIPPET = "def add(a, b):\n    return a + b\n"
HINDI_TRANSLITERATION = "Namaste, aap kaise hain?"

# The classic failure case: tiktoken splits this into pieces that don't
# align with individual letters, which is *why* asking a model "how many
# r's are in strawberry?" is structurally hard for it -- see LESSON.md
# section 2.
TRICKY_WORD = "strawberry"


def get_encoder():
    """
    TODO 1: Return a tiktoken encoder for ENCODING_NAME.

    Rules:
      - Use `tiktoken.get_encoding(ENCODING_NAME)`.
      - Return the encoder object directly (don't call any methods on it
        here -- that happens in the functions below).

    Hints:
      - `tiktoken.get_encoding("cl100k_base")` is literally the whole
        implementation.
    """
    raise NotImplementedError("TODO 1: implement get_encoder using tiktoken.get_encoding")


def count_tokens(encoder, text):
    """
    TODO 2: Return the number of tokens `text` encodes to, as an int.

    Rules:
      - `encoder.encode(text)` returns a list of integer token IDs.
      - Return the length of that list.

    Hints:
      - `return len(encoder.encode(text))`
    """
    raise NotImplementedError("TODO 2: implement count_tokens using encoder.encode")


def show_token_pieces(encoder, text):
    """
    TODO 3: Return the list of decoded token strings for `text`, in order --
    i.e. what each individual token "looks like" as text, so you can *see*
    the subword split.

    Rules:
      - `encoder.encode(text)` gives you the list of token IDs.
      - `encoder.decode([single_id])` turns ONE token ID back into its text
        piece -- do this for every ID in the list (a list comprehension is
        the natural shape here).
      - Return the list of decoded pieces, same order as the token IDs.

    Hints:
      - `ids = encoder.encode(text)`
      - `return [encoder.decode([token_id]) for token_id in ids]`
    """
    raise NotImplementedError("TODO 3: implement show_token_pieces using encoder.decode on each token id")


if __name__ == "__main__":
    print("=== Tokens self-check: tiktoken cl100k_base ===\n")

    encoder = get_encoder()
    print(f"OK loaded encoder: {ENCODING_NAME}")

    # --- Compare token counts across very different kinds of text ---
    samples = {
        "English sentence": ENGLISH_SENTENCE,
        "Code snippet": CODE_SNIPPET,
        "Hindi transliteration": HINDI_TRANSLITERATION,
    }
    print("\n--- Token counts across sample texts ---")
    for label, text in samples.items():
        n = count_tokens(encoder, text)
        print(f"{label:24s}: {n:3d} tokens   ({text!r})")

    # --- See the actual subword pieces for the tricky word ---
    print(f"\n--- Subword split for {TRICKY_WORD!r} ---")
    pieces = show_token_pieces(encoder, TRICKY_WORD)
    print(f"{TRICKY_WORD!r} -> {pieces}")
    print(
        f"'{TRICKY_WORD}' became {len(pieces)} token piece(s): {pieces} -- "
        "notice none of them is a single letter, which is why counting "
        "letters inside a word is hard for a model that only ever sees "
        "these chunks (LESSON.md section 2)."
    )

    # --- Fixed-string self-check ---
    fixed_count = count_tokens(encoder, FIXED_STRING)
    print(f"\nFixed string: {FIXED_STRING!r}")
    print(f"Fixed string token count: {fixed_count}")

    assert fixed_count == 10, (
        f"Expected exactly 10 tokens for the fixed string, got {fixed_count}. "
        "Double-check you're using cl100k_base and didn't modify FIXED_STRING."
    )
    print("OK fixed string encodes to exactly 10 tokens")

    assert len(pieces) >= 2, (
        f"Expected '{TRICKY_WORD}' to split into 2+ tokens, got {len(pieces)}."
    )
    print(f"OK '{TRICKY_WORD}' split into {len(pieces)} (>= 2) token pieces")

    print("\nAll checks passed!")
