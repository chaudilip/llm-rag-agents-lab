"""
Exercise 2: Face detection with Haar cascades
==================================================================

What this teaches:
    Classical (pre-deep-learning) object detection, from LESSON.md
    section 3: OpenCV ships a pretrained Haar cascade classifier that
    recognizes the light/dark patterns common to frontal faces. You'll load
    it, run `detectMultiScale` on a grayscale photo to get a list of face
    boxes, draw a rectangle around each one, and save the annotated image --
    no GPU (Graphics Processing Unit), no download, no training required.

How to run it:
    1. Drop 2-3 of your own .jpg/.jpeg/.png photos into
       phase-04-computer-vision/exercises/data/, at least one with a clear,
       front-on, well-lit human face (see data/README.md).
    2. python phase-04-computer-vision/exercises/02_face_detect.py

What success looks like:
    Prints the number of faces found and saves an annotated copy to
    exercises/outputs/, then:
        All checks passed!
    Zero faces found is a valid (if disappointing) result if your photo
    doesn't have a clear frontal face in it -- Haar cascades are not
    perfectly reliable (LESSON.md section 3's "limitations"); the check in
    this file only confirms the pipeline ran end-to-end, not that faces
    were found.
    If exercises/data/ has no images yet, the script prints instructions and
    exits cleanly (exit code 0) instead -- that is expected behavior, not an
    error.

If this fails:
    - `ModuleNotFoundError: No module named 'cv2'` -> run
      `pip install -r phase-04-computer-vision/requirements.txt` first.
    - `NotImplementedError: TODO ...` -> implement the TODO functions below
      in order; each docstring has the exact OpenCV calls to use.
    - Cascade file not found / `cv2.error` loading the classifier -> confirm
      your OpenCV install includes the data files:
      `print(cv2.data.haarcascades)` should print a real directory containing
      `haarcascade_frontalface_default.xml`; reinstalling
      `opencv-python` (not `opencv-python-headless`) fixes this in almost
      every case.
    - `AttributeError: module 'cv2' has no attribute 'CascadeClassifier'` ->
      you have OpenCV 5.0 or newer installed. OpenCV 5.0 removed the classic
      Haar cascade `CascadeClassifier` class from its Python bindings, so
      this exercise needs an OpenCV 4.x build. Fix:
      `pip install "opencv-python>=4.9,<5"` (this is already what
      requirements.txt pins to -- if you see this error, you likely
      installed `opencv-python` some other way and got the newest release).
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


def load_face_cascade():
    """
    TODO 1: Load OpenCV's pretrained frontal-face Haar cascade classifier
    and return it.

    Rules:
      - The XML (Extensible Markup Language) file ships with OpenCV itself;
        `cv2.data.haarcascades` is a directory path string ending in a
        path separator, so you just append the filename.
      - Path: `cv2.data.haarcascades + "haarcascade_frontalface_default.xml"`
      - Wrap it with `cv2.CascadeClassifier(path)`.

    Hints:
      - `cascade_path = cv2.data.haarcascades + "haarcascade_frontalface_default.xml"`
      - `return cv2.CascadeClassifier(cascade_path)`
    """
    raise NotImplementedError("TODO 1: implement load_face_cascade using cv2.CascadeClassifier")


def detect_faces(cascade, gray_image):
    """
    TODO 2: Run face detection on a grayscale image and return the boxes
    found.

    Rules:
      - Use `cascade.detectMultiScale(gray_image, scaleFactor=1.1,
        minNeighbors=5)`.
      - `scaleFactor` controls how much the image is shrunk at each scan
        pass (faces can appear at different sizes); `minNeighbors` controls
        how many overlapping detections are required before a box counts,
        which trades false positives for false negatives.
      - The return value is already a list-like array of `(x, y, w, h)`
        boxes (top-left corner + width + height) -- just return it directly.

    Hints:
      - `return cascade.detectMultiScale(gray_image, scaleFactor=1.1, minNeighbors=5)`
    """
    raise NotImplementedError("TODO 2: implement detect_faces using cascade.detectMultiScale")


def draw_boxes(image, boxes):
    """
    TODO 3: Draw a green rectangle around each detected face and return the
    annotated image.

    Rules:
      - Don't modify `image` in place -- work on a copy (`image.copy()`) so
        the original array stays untouched.
      - For each `(x, y, w, h)` in `boxes`, draw
        `cv2.rectangle(annotated, (x, y), (x + w, y + h), (0, 255, 0), 2)`
        -- `(0, 255, 0)` is green in BGR (Blue-Green-Red) order, and `2` is
        the line thickness in pixels.
      - Return the annotated copy.

    Hints:
      - `annotated = image.copy()`
      - `for (x, y, w, h) in boxes: cv2.rectangle(annotated, (x, y), (x + w, y + h), (0, 255, 0), 2)`
      - `return annotated`
    """
    raise NotImplementedError("TODO 3: implement draw_boxes using cv2.rectangle")


if __name__ == "__main__":
    print("=== Face detection self-check ===\n")

    image_path = find_sample_image()
    if image_path is None:
        print("No sample image found in exercises/data/.")
        print("This exercise needs 2-3 of your own .jpg/.jpeg/.png photos to work on,")
        print("ideally including at least one clear, front-on, well-lit human face.")
        print("See exercises/data/README.md for instructions, then re-run this script.")
        sys.exit(0)

    print(f"OK found sample image: {image_path.name}")

    image = cv2.imread(str(image_path))
    if image is None:
        raise ValueError(f"Could not read image: {image_path}")
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    print(f"OK loaded and converted to grayscale: shape={gray.shape}")

    cascade = load_face_cascade()
    print("OK loaded haarcascade_frontalface_default.xml")

    boxes = detect_faces(cascade, gray)
    print(f"Found {len(boxes)} face(s) in {image_path.name}")

    annotated = draw_boxes(image, boxes)
    assert annotated.shape == image.shape, "Annotated image should be the same shape as the original"

    OUTPUT_DIR.mkdir(exist_ok=True)
    out_path = OUTPUT_DIR / "02_faces.jpg"
    cv2.imwrite(str(out_path), annotated)
    assert out_path.exists(), f"Expected {out_path} to be written"
    print(f"OK saved annotated image to {out_path.name} in exercises/outputs/")

    print("\nAll checks passed!")
