"""
Exercise 3: Object detection with YOLO ("You Only Look Once")
==================================================================

What this teaches:
    Deep-learning object detection, from LESSON.md sections 4-5: loading a
    pretrained YOLO model (weights someone else already trained on COCO --
    Common Objects in Context -- an 80-class benchmark dataset), running it
    on a photo, and reading its raw output (boxes, confidence scores, class
    IDs -- identifiers) into a printed table. This is the same
    load-model/run/read-results shape you'll reuse for any pretrained deep
    model, in this phase or later ones.

How to run it:
    1. Drop 2-3 of your own .jpg/.jpeg/.png photos into
       phase-04-computer-vision/exercises/data/, ideally with a few everyday
       objects in them -- people, cars, a dog, a laptop, a chair, etc. (see
       data/README.md).
    2. python phase-04-computer-vision/exercises/03_yolo_detect.py

What success looks like:
    On first run, downloads yolo11n.pt (~5MB, the smallest/fastest YOLO11
    variant) automatically, then prints a table of every detected class and
    its confidence, saves an annotated image to exercises/outputs/, then:
        All checks passed!
    Zero detections is a valid result if your photo has no COCO objects in
    it (the checks below confirm the pipeline ran, not that anything was
    found).
    If exercises/data/ has no images yet, the script prints instructions and
    exits cleanly (exit code 0) instead -- that is expected behavior, not an
    error.

If this fails:
    - `ModuleNotFoundError: No module named 'ultralytics'` -> run
      `pip install -r phase-04-computer-vision/requirements.txt` first.
      Installing `ultralytics` can take a few minutes the first time (it
      pulls in PyTorch, a large dependency) -- this is normal.
    - The yolo11n.pt download hangs, times out, or fails (common on a
      corporate network behind a firewall or proxy) -> the model file is
      fetched from Ultralytics' servers the first time `YOLO("yolo11n.pt")`
      runs. If your network blocks it: try again on a different network (e.g.
      phone hotspot), or set the `HTTPS_PROXY`/`HTTP_PROXY` environment
      variables if you're behind a corporate proxy, or manually download
      `yolo11n.pt` from https://github.com/ultralytics/assets/releases and
      place it in this `exercises/` folder (or wherever you run the script
      from) so `YOLO("yolo11n.pt")` finds it locally instead of downloading.
    - `NotImplementedError: TODO ...` -> implement the TODO functions below
      in order; each docstring has the exact ultralytics calls to use.
"""

import sys
from pathlib import Path

DATA_DIR = Path(__file__).parent / "data"
OUTPUT_DIR = Path(__file__).parent / "outputs"

IMAGE_EXTENSIONS = (".jpg", ".jpeg", ".png")


def find_sample_image():
    """
    Look in DATA_DIR for the first image file with one of IMAGE_EXTENSIONS
    and return its Path, or None if DATA_DIR doesn't exist or has no images.

    This is plumbing, not a TODO -- it exists so the exercise never crashes
    (and never triggers a model download) when you haven't added photos yet.
    Note this function deliberately does NOT import ultralytics/cv2 at the
    top of the file -- those heavy imports only happen inside the TODO
    functions below, once we already know there's an image to process.
    """
    if not DATA_DIR.exists():
        return None
    for ext in IMAGE_EXTENSIONS:
        matches = sorted(DATA_DIR.glob(f"*{ext}"))
        if matches:
            return matches[0]
    return None


def load_model():
    """
    TODO 1: Load the pretrained YOLO11-nano model and return it.

    Rules:
      - Import `YOLO` from `ultralytics` INSIDE this function (not at the
        top of the file) -- that keeps the module importable, and this
        exercise's "no images yet" exit graceful, even before ultralytics
        is installed.
      - `YOLO("yolo11n.pt")` auto-downloads the ~5MB weights file on first
        use and caches it locally after that.

    Hints:
      - `from ultralytics import YOLO`
      - `return YOLO("yolo11n.pt")`
    """
    raise NotImplementedError("TODO 1: implement load_model using ultralytics.YOLO")


def run_detection(model, image_path):
    """
    TODO 2: Run the model on the image at `image_path` and return the
    results list.

    Rules:
      - Call the model directly as a function: `model(str(image_path))`.
      - This returns a list with one `Results` object per input image --
        since we're passing a single path, the list has exactly one entry.

    Hints:
      - `return model(str(image_path))`
    """
    raise NotImplementedError("TODO 2: implement run_detection by calling model(str(image_path))")


def print_detections(results):
    """
    TODO 3: Print one line per detection (class name + confidence) and
    return the number of detections found.

    Rules:
      - `results[0].boxes` holds every detected box for the (single) image.
      - For each `box` in `results[0].boxes`:
          - `class_id = int(box.cls[0])`
          - `class_name = results[0].names[class_id]`
          - `confidence = float(box.conf[0])`
      - Print each as a row, e.g. `f"{class_name:15s} {confidence:.2f}"`.
      - Return `len(results[0].boxes)`.

    Hints:
      - `count = 0`
      - `for box in results[0].boxes: ... count += 1`
      - `return count`
    """
    raise NotImplementedError("TODO 3: implement print_detections by iterating results[0].boxes")


if __name__ == "__main__":
    print("=== YOLO detection self-check ===\n")

    image_path = find_sample_image()
    if image_path is None:
        print("No sample image found in exercises/data/.")
        print("This exercise needs 2-3 of your own .jpg/.jpeg/.png photos to work on,")
        print("ideally with a few everyday objects in them (people, cars, a dog, etc.).")
        print("See exercises/data/README.md for instructions, then re-run this script.")
        sys.exit(0)

    print(f"OK found sample image: {image_path.name}")
    print("Loading YOLO11-nano model (first run downloads yolo11n.pt, ~5MB)...")

    model = load_model()
    print("OK model loaded")

    results = run_detection(model, image_path)
    assert len(results) == 1, f"Expected 1 result for 1 input image, got {len(results)}"
    print("OK ran detection")

    print("\nclass           confidence")
    print("-" * 26)
    count = print_detections(results)
    print(f"\nFound {count} detection(s) in {image_path.name}")

    OUTPUT_DIR.mkdir(exist_ok=True)
    out_path = OUTPUT_DIR / "03_detections.jpg"
    saved_path = results[0].save(filename=str(out_path))
    assert Path(saved_path).exists(), f"Expected {saved_path} to be written"
    print(f"OK saved annotated image to {Path(saved_path).name} in exercises/outputs/")

    print("\nAll checks passed!")
