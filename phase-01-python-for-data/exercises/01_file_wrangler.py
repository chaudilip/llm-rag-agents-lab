"""
Exercise 1: File wrangler (pathlib)
=====================================

What this teaches:
    How to work with the filesystem using `pathlib.Path` instead of raw
    string paths -- listing a folder's contents, reading each entry's name
    and extension, and building a summary dict. This is the pattern you'll
    reuse anytime a later phase needs to scan a folder of files (Phase 2's
    pipelines, Phase 4's image-folder watcher, Phase 8's document loader).

How to run it:
    python phase-01-python-for-data/exercises/01_file_wrangler.py

What success looks like:
    The script creates a temporary folder with sample files, calls your
    `group_by_extension` function on it, and asserts the result is exactly
    right. On success it prints:
        All checks passed!

If this fails:
    - `NotImplementedError: TODO 1: ...` -> you haven't implemented
      `group_by_extension` yet. Read the docstring below and fill it in.
    - `AssertionError` on the grouping check -> your dict's keys or values
      don't match what's expected. Common mistakes: forgetting to lowercase
      the extension, including the leading dot (should be "txt" not ".txt"),
      not sorting each list, or descending into the subdirectory the
      self-check deliberately creates (you should skip it).
"""

from pathlib import Path
import tempfile


def group_by_extension(folder: Path) -> dict[str, list[str]]:
    """
    TODO 1: Return a dict mapping each file extension found directly inside
    `folder` to a sorted list of filenames that have that extension.

    Rules:
      - Only look at direct children of `folder` -- do NOT descend into
        subdirectories, and do NOT include subdirectories themselves in the
        result (skip any entry where `.is_dir()` is True).
      - The dict key is the extension WITHOUT the leading dot, lowercased,
        e.g. a file "Report.TXT" belongs under the key "txt", not ".TXT" or
        ".txt". A file with no extension at all (e.g. "README") belongs
        under the key "" (empty string).
      - For a file with multiple dots, like "archive.tar.gz", use only the
        final suffix -- Path.suffix already does this for you, giving
        ".gz" (key "gz").
      - The VALUE lists must contain the original filename (Path.name),
        with its original casing preserved -- only the dict KEY is
        lowercased, not the filenames themselves.
      - Each list must be sorted case-insensitively (e.g.
        `sorted(names, key=str.lower)`) so the result is deterministic no
        matter what order the OS happens to list files in.

    Hints:
      - `folder.iterdir()` yields every direct child as a Path.
      - `path.is_file()` / `path.is_dir()` tell you what kind of entry it is.
      - `path.suffix` gives you the extension including the dot (or "" if
        there is none) -- strip the dot and `.lower()` it for the key.
      - `path.name` gives you just the filename, e.g. "Report.TXT".
    """
    raise NotImplementedError(
        "TODO 1: implement group_by_extension using Path.iterdir() and Path.suffix"
    )


if __name__ == "__main__":
    print("=== File wrangler self-check ===\n")

    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)

        # Plain, same-extension files.
        (tmp_path / "report.txt").write_text("a report")
        (tmp_path / "notes.TXT").write_text("mixed-case extension")
        (tmp_path / "data.csv").write_text("col1,col2")
        (tmp_path / "script.PY").write_text("print('hi')")
        # No extension at all.
        (tmp_path / "README").write_text("read me")
        # Multiple dots -- only the final suffix counts.
        (tmp_path / "archive.tar.gz").write_text("fake archive bytes")
        # A subdirectory, which must be skipped entirely (not recursed into,
        # and not itself listed under any extension key).
        subdir = tmp_path / "subdir"
        subdir.mkdir()
        (subdir / "hidden.txt").write_text("should not be counted")

        result = group_by_extension(tmp_path)

        expected = {
            "txt": ["notes.TXT", "report.txt"],
            "csv": ["data.csv"],
            "py": ["script.PY"],
            "": ["README"],
            "gz": ["archive.tar.gz"],
        }

        assert result == expected, f"Expected {expected}, got {result}"
        print(f"OK group_by_extension found {len(result)} extension groups: {sorted(result)}")

    print("\nAll checks passed!")
