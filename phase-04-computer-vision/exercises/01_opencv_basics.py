"""
Exercise 1: OpenCV basics -- images are just arrays of numbers
==================================================================

What this teaches:
    The core mental model from LESSON.md section 1: a color image is a
    NumPy array shaped (height, width, 3) with dtype uint8 (an 8-bit
    unsigned integer, 0-255), and OpenCV (Open Source Computer Vision
    Library, imported as `cv2`) stores its color channels as BGR
    (Blue-Green-Red), not the more familiar RGB (Red-Green-Blue). You'll
    load a real photo, inspect its shape/dtype, convert it to grayscale,
    run Canny edge detection on it, and save both results -- the same
    load/inspect/transform/save shape every later exercise in this phase
    reuses.

How to run it:
    1. Drop 2-3 of your own .jpg (or .png) photos into
       phase-04-computer-vision/exercises/data/ (see data/README.md).
    2. python phase-04-computer-vision/exercises/01_opencv_basics.py

What success looks like:
    Prints the image's shape/dtype, confirms the grayscale and edge-detected
    versions, saves them to exercises/outputs/, then:
        All checks passed!
    If exercises/data/ has no images yet, the script prints instructions and
    exits cleanly (exit code 0) instead -- that is expected behavior, not an
    error.

If this fails:
    - `ModuleNotFoundError: No module named 'cv2'` -> run
      `pip install -r phase-04-computer-vision/requirements.txt` first.
    - `NotImplementedError: TODO ...` -> implement the TODO functions below
      in order; each docstring has the exact OpenCV calls to use.
    - `AssertionError` on a shape/dtype check -> re-read the TODO you just
      implemented; a common mistake is calling `cv2.cvtColor` with the wrong
      conversion code (it should be `cv2.COLOR_BGR2GRAY`, not
      `cv2.COLOR_RGB2GRAY` -- OpenCV loaded the image as BGR).
"""

import sys
from pathlib import Path

import cv2

DATA_DIR = Path(__file__).parent / "data"
OUTPUT_DIR = Path(__file__).parent / "outputs"

IMAGE_EXTENSIONS = (".jpg", ".jpeg", ".png")


def find_sample_image():
    """
    Look in DATA_DIR for the first image file with one of IMAGE_EXTENSIONS
    and return its Path, or None if DATA_DIR doesn't exist or has no images.

    This is plumbing, not a TODO -- it exists so the exercise never crashes
    when you haven't added photos yet.
    """
    if not DATA_DIR.exists():
        return None
    for ext in IMAGE_EXTENSIONS:
        matches = sorted(DATA_DIR.glob(f"*{ext}"))
        if matches:
            return matches[0]
    return None


def load_image(path):
    """
    TODO 1: Load the image at `path` and return it as a BGR NumPy array.

    Rules:
      - Use `cv2.imread(str(path))`.
      - `cv2.imread` returns `None` (not an exception) if the file can't be
        read -- raise a `ValueError` in that case so a bad path fails loudly
        instead of silently propagating a `None` into later steps.

    Hints:
      - `image = cv2.imread(str(path))`
      - `if image is None: raise ValueError(f"Could not read image: {path}")`
    """
    raise NotImplementedError("TODO 1: implement load_image using cv2.imread")


def to_grayscale(image):
    """
    TODO 2: Convert a BGR (Blue-Green-Red -- OpenCV's default channel order)
    image to grayscale and return it.

    Rules:
      - Use `cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)`.
      - The result should have shape (height, width) -- no color channel
        axis at all, not (height, width, 1).

    Hints:
      - `return cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)`
    """
    raise NotImplementedError("TODO 2: implement to_grayscale using cv2.cvtColor")


def detect_edges(gray_image):
    """
    TODO 3: Run Canny edge detection on a grayscale image and return the
    result.

    Rules:
      - Use `cv2.Canny(gray_image, 100, 200)` -- 100 is the low threshold,
        200 is the high threshold (see LESSON.md section 2 for what these
        control).
      - The result is the same shape as `gray_image`, with each pixel either
        0 (not an edge) or 255 (an edge).

    Hints:
      - `return cv2.Canny(gray_image, 100, 200)`
    """
    raise NotImplementedError("TODO 3: implement detect_edges using cv2.Canny")


if __name__ == "__main__":
    print("=== OpenCV basics self-check ===\n")

    image_path = find_sample_image()
    if image_path is None:
        print("No sample image found in exercises/data/.")
        print("This exercise needs 2-3 of your own .jpg/.jpeg/.png photos to work on.")
        print("See exercises/data/README.md for instructions, then re-run this script.")
        sys.exit(0)

    print(f"OK found sample image: {image_path.name}")

    image = load_image(image_path)
    print(f"OK loaded image: shape={image.shape}, dtype={image.dtype}")
    assert image.ndim == 3 and image.shape[2] == 3, (
        "Expected a color image with 3 channels (BGR), got shape " + str(image.shape)
    )
    assert str(image.dtype) == "uint8", f"Expected dtype uint8, got {image.dtype}"

    gray = to_grayscale(image)
    print(f"OK converted to grayscale: shape={gray.shape}, dtype={gray.dtype}")
    assert gray.ndim == 2, f"Expected grayscale image to have 2 dimensions, got {gray.ndim}"
    assert gray.shape == image.shape[:2], "Grayscale shape should match the original height/width"

    edges = detect_edges(gray)
    print(f"OK ran Canny edge detection: shape={edges.shape}")
    assert edges.shape == gray.shape, "Edge map should be the same height/width as the grayscale image"

    OUTPUT_DIR.mkdir(exist_ok=True)
    gray_path = OUTPUT_DIR / "01_grayscale.jpg"
    edges_path = OUTPUT_DIR / "01_edges.jpg"
    cv2.imwrite(str(gray_path), gray)
    cv2.imwrite(str(edges_path), edges)

    assert gray_path.exists(), f"Expected {gray_path} to be written"
    assert edges_path.exists(), f"Expected {edges_path} to be written"
    print(f"OK saved {gray_path.name} and {edges_path.name} to exercises/outputs/")

    print("\nAll checks passed!")
