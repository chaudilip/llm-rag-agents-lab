"""
Exercise 1: Chunking — fixed-size vs. paragraph-based
======================================================================

What this teaches:
    LESSON.md section 3's core lesson, made concrete: implement TWO chunking
    strategies and watch them cut the SAME text differently.

    - `chunk_fixed(text, size, overlap)` — cuts text every `size` characters,
      with the last `overlap` characters of one chunk repeated at the start
      of the next. Simple, works on any text, but cut points are arbitrary
      and can land mid-word or mid-sentence.
    - `chunk_paragraphs(text, max_chars)` — splits on blank-line-separated
      paragraphs, then greedily merges consecutive paragraphs together until
      adding the next one would exceed `max_chars`. Cuts always land on a
      paragraph boundary, never mid-thought.

    This file is pure Python — no embeddings, no database, no network calls
    of any kind — so every assert below is 100% deterministic: run it as many
    times as you like, the numbers never change.

How to run it:
    python phase-08-rag/exercises/01_chunking.py

What success looks like:
    Prints the chunks produced by both functions on two small fixed inputs
    (so you can eyeball exactly where each one cuts), then runs both
    functions on the real `data/knowledge.md` handbook so you can compare
    them on realistic text, then:
        All checks passed!

If this fails:
    - `NotImplementedError: TODO ...` -> implement the TODO functions below,
      in order; each docstring spells out the exact rule to follow.
    - `AssertionError` -> your chunking logic doesn't match the exact
      slicing/merging rule described in that function's docstring. Print
      your chunks and their lengths (the script already does this) and
      compare against the expected counts/lengths in the assert messages.
"""

from pathlib import Path

DATA_FILE = Path(__file__).parent / "data" / "knowledge.md"

# Fixed sample text for chunk_fixed: 100 characters, "0123456789" repeated
# 10 times. Because the pattern repeats every 10 characters, the OVERLAP
# region between two consecutive chunks is literally the same visible
# substring in both chunks -- easy to spot with your own eyes when printed.
SAMPLE_TEXT_FIXED = "0123456789" * 10

# Fixed sample text for chunk_paragraphs: 4 paragraphs of known, different
# lengths (23, 81, 93, 63 characters), separated by blank lines, the way
# markdown paragraphs normally are.
SAMPLE_TEXT_PARAGRAPHS = (
    "Paragraph one is short.\n\n"
    "Paragraph two is a bit longer than paragraph one, but still fairly short overall.\n\n"
    "Paragraph three adds more content and pushes the running total closer to the limit we picked.\n\n"
    "Paragraph four is the last one in this fixed sample text block."
)


def chunk_fixed(text, size, overlap):
    """
    TODO 1: Cut `text` into chunks of (up to) `size` characters each, with
    `overlap` characters of overlap between consecutive chunks. Return a
    list of strings.

    Rules:
      - `overlap` must be smaller than `size` (raise `ValueError` if not --
        an overlap >= size would mean the "step" forward is zero or negative
        and the loop would never finish).
      - Start at index 0. Each chunk is `text[start:start + size]`.
      - Advance `start` by `size - overlap` (the "step") for the next chunk.
      - Stop once a chunk reaches the end of `text` -- don't emit an empty
        or purely-duplicate trailing chunk past the end.

    Hints:
      - `step = size - overlap`
      - Loop: `while start < len(text): chunk = text[start:start+size];
        chunks.append(chunk); if start + size >= len(text): break;
        start += step`
      - The last chunk is often shorter than `size` -- that's expected,
        it's just whatever characters are left.
    """
    raise NotImplementedError(
        "TODO 1: implement chunk_fixed(text, size, overlap) -- see docstring for the exact slicing rule"
    )


def chunk_paragraphs(text, max_chars):
    """
    TODO 2: Split `text` into paragraphs (blank-line separated), then
    greedily merge consecutive paragraphs into chunks, never exceeding
    `max_chars` per chunk. Return a list of strings.

    Rules:
      - Split on `"\\n\\n"`, strip whitespace from each paragraph, and drop
        any empty paragraphs that result (e.g. from 3+ consecutive newlines).
      - Walk the paragraphs in order, building up a `current` chunk:
          - If `current` is empty, `current` becomes the next paragraph.
          - Otherwise, try `candidate = current + "\\n\\n" + next_paragraph`.
            If `len(candidate) <= max_chars`, `current` becomes `candidate`
            (the paragraph got merged in).
          - If merging would exceed `max_chars`, close out `current` (append
            it to the results list) and start a NEW `current` from just the
            next paragraph.
      - After the loop, if `current` is non-empty, append it as the final
        chunk.
      - A single paragraph longer than `max_chars` by itself still becomes
        its own chunk (this function does not split individual paragraphs
        further) -- that's an acceptable edge case for this exercise.

    Hints:
      - This is the exact "greedy bin-packing" pattern: keep adding to the
        current bin until the next item doesn't fit, then start a new bin.
    """
    raise NotImplementedError(
        "TODO 2: implement chunk_paragraphs(text, max_chars) -- see docstring for the exact merge rule"
    )


if __name__ == "__main__":
    print("=== Chunking self-check ===\n")

    # --- chunk_fixed on the fixed 100-char sample ---
    print("--- chunk_fixed(SAMPLE_TEXT_FIXED, size=30, overlap=10) ---")
    fixed_chunks = chunk_fixed(SAMPLE_TEXT_FIXED, size=30, overlap=10)
    for i, c in enumerate(fixed_chunks):
        print(f"  chunk {i}: len={len(c)}  {c!r}")

    assert len(fixed_chunks) == 5, (
        f"Expected 5 chunks from a 100-char text with size=30/overlap=10 "
        f"(step=20 -> starts at 0,20,40,60,80), got {len(fixed_chunks)}"
    )
    assert len(fixed_chunks[0]) == 30, (
        f"Expected chunk 0 to be 30 chars, got {len(fixed_chunks[0])}"
    )
    assert len(fixed_chunks[-1]) == 20, (
        f"Expected the last chunk to be 20 chars (100 - 80 remaining), got {len(fixed_chunks[-1])}"
    )
    # The overlap region: the last 10 chars of chunk 0 must equal the first
    # 10 chars of chunk 1 -- that's what "overlap=10" means.
    assert fixed_chunks[0][-10:] == fixed_chunks[1][:10], (
        "Expected the last 10 characters of chunk 0 to equal the first 10 "
        "characters of chunk 1 -- that's the overlap region"
    )
    print("OK chunk_fixed: 5 chunks, correct sizes, overlap region matches\n")

    try:
        chunk_fixed(SAMPLE_TEXT_FIXED, size=10, overlap=10)
        raise AssertionError("Expected ValueError when overlap >= size")
    except ValueError:
        print("OK chunk_fixed raises ValueError when overlap >= size\n")

    # --- chunk_paragraphs on the fixed 4-paragraph sample ---
    print("--- chunk_paragraphs(SAMPLE_TEXT_PARAGRAPHS, max_chars=120) ---")
    para_chunks = chunk_paragraphs(SAMPLE_TEXT_PARAGRAPHS, max_chars=120)
    for i, c in enumerate(para_chunks):
        print(f"  chunk {i}: len={len(c)}  {c[:70]!r}...")

    assert len(para_chunks) == 3, (
        f"Expected 3 chunks (para0+para1 merged, para2 alone, para3 alone), "
        f"got {len(para_chunks)}"
    )
    assert "Paragraph one" in para_chunks[0] and "Paragraph two" in para_chunks[0], (
        "Expected chunk 0 to contain BOTH paragraph one and paragraph two merged together"
    )
    assert "Paragraph three" in para_chunks[1], (
        "Expected chunk 1 to be paragraph three alone"
    )
    assert "Paragraph four" in para_chunks[2], (
        "Expected chunk 2 to be paragraph four alone"
    )
    for c in para_chunks:
        assert len(c) <= 120, f"Chunk exceeded max_chars=120: len={len(c)}"
    print("OK chunk_paragraphs: 3 chunks, correct merges, none exceed max_chars\n")

    # --- Run both chunkers on the real handbook and eyeball the difference ---
    print("--- Both chunkers on data/knowledge.md (eyeball the difference) ---")
    handbook_text = DATA_FILE.read_text(encoding="utf-8")

    fixed_on_handbook = chunk_fixed(handbook_text, size=500, overlap=50)
    print(f"chunk_fixed(size=500, overlap=50): {len(fixed_on_handbook)} chunks")
    print(f"  chunk 0 ends with: ...{fixed_on_handbook[0][-80:]!r}")
    print(f"  chunk 1 starts with: {fixed_on_handbook[1][:80]!r}...")

    para_on_handbook = chunk_paragraphs(handbook_text, max_chars=500)
    print(f"\nchunk_paragraphs(max_chars=500): {len(para_on_handbook)} chunks")
    print(f"  chunk 0: {para_on_handbook[0][:80]!r}...")
    print(
        "\nNotice: chunk_fixed's cut points fall wherever the character count "
        "runs out (sometimes mid-word, mid-sentence), while chunk_paragraphs' "
        "cuts always fall on a paragraph boundary -- exactly LESSON.md section 3's point."
    )

    print("\nAll checks passed!")
