# Phase 04 — Computer Vision

**Prerequisites:** Phase 03 (ML Fundamentals) · **Est. effort:** 2-3 sessions (~2-3 hours each)

## What you'll learn

- What an image actually is to a computer: a grid of numbers, not a picture —
  and why that means everything you learned about arrays in earlier phases
  applies here too.
- OpenCV (Open Source Computer Vision Library) basics: loading, resizing,
  converting to grayscale, blurring, and finding edges.
- Classical face detection with Haar cascades — fast, free, no GPU (Graphics
  Processing Unit) required — and where that approach breaks down.
- What a modern deep-learning object detector like YOLO ("You Only Look
  Once") does, and why using a pretrained model means reusing someone else's
  training instead of doing your own.
- How to read a detector's raw output — boxes, confidence scores, class IDs
  (identifiers) — and turn it into annotations drawn on the image, or rows in
  a spreadsheet.
- Where CV (Computer Vision) fits into the bigger picture: a source of
  structured data for the pipelines from Phase 2, and eventually raw material
  for the LLM (Large Language Model)-written reports you'll build in later
  phases.

## 1. Images are arrays

Every image you'll touch in this phase is, underneath, just a NumPy array —
the array type that sits underneath every pandas DataFrame you used in
Phase 01 (Python for Data). A
color photo is a 3-dimensional array shaped `(height, width, 3)`: one row of
numbers per pixel row, one column per pixel column, and 3 numbers per pixel
for its color. Each of those numbers is a **`uint8`** (an unsigned 8-bit
integer, range 0-255) — 0 is "none of this color," 255 is "as much of this
color as possible."

```python
import cv2

image = cv2.imread("photo.jpg")
print(image.shape)   # e.g. (720, 1280, 3) -> height=720, width=1280, 3 channels
print(image.dtype)   # uint8
```

The one gotcha every OpenCV beginner hits: OpenCV stores color channels as
**BGR (Blue-Green-Red)**, not the more familiar **RGB (Red-Green-Blue)** used
by web browsers, `<canvas>`, and most image libraries. `image[0, 0]` isn't
`[R, G, B]`, it's `[B, G, R]`. Forget this and your colors come out looking
wrong (blue and red swapped) the moment you hand an OpenCV image to a
library that expects RGB, or vice versa. There's nothing deep here — it's
just a historical convention, the same way you'd remember that a REST
(Representational State Transfer) API (Application Programming Interface)
might return dates as Unix timestamps instead of ISO (International
Organization for Standardization) date strings; you just have to know the
convention to read the data correctly.

A grayscale image drops the color axis entirely: shape `(height, width)`, one
number per pixel (0 = black, 255 = white). Every image operation you'll do in
this phase is really just NumPy math on these arrays — resizing is
resampling the grid, blurring is averaging neighboring pixels, edge detection
is looking for sudden jumps in pixel value. None of it is magic; it's the
same indexing and slicing idea you used on DataFrames in Phase 01, applied to
raw arrays of pixels.

## 2. OpenCV basics

**OpenCV** (imported as `cv2` for historical reasons — it was originally a
C++/Python 2 library) is the standard toolkit for classical image
operations: loading, saving, resizing, filtering, and drawing. A handful of
functions cover most of what you'll do:

```python
image = cv2.imread("photo.jpg")               # load: BGR array or None if the path is wrong
resized = cv2.resize(image, (640, 480))        # resize to an exact (width, height)
gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY) # drop color -> shape (h, w)
blurred = cv2.GaussianBlur(gray, (5, 5), 0)    # smooth out noise/detail
edges = cv2.Canny(blurred, 100, 200)           # find edges -> shape (h, w), 0 or 255 per pixel
cv2.imwrite("output.jpg", edges)               # save an array back to a file
```

A few things worth calling out:

- `cv2.imread` returns `None` (not an exception) if the file doesn't exist or
  isn't a valid image — always check for `None` before using the result, the
  same instinct as checking an API response for a null body before reading
  its fields.
- **Grayscale before edge detection** is standard practice: edge detection
  cares about brightness changes, not color, so working in one channel
  instead of three is both faster and simpler.
- **Blurring before Canny** matters more on real photos than it might look
  like in a tutorial: a blur smooths out sensor noise and tiny textures so
  Canny's edges are the shapes you actually care about, not every speck of
  grain in the photo.
- `cv2.Canny(image, low_threshold, high_threshold)` is an edge detector: a
  pixel becomes part of an edge if its gradient (rate of brightness change)
  clears the high threshold, or clears the low threshold *and* connects to a
  pixel that already cleared the high one. You don't need the calculus behind
  it to use it — treat the two thresholds as "how picky should this be"
  knobs and tune them by eye.
- There's no `cv2.imshow` in this phase's exercises on purpose — it pops up a
  desktop window and blocks the script waiting for a keypress, which breaks
  automated self-checks. Every exercise here saves images to files instead
  (`exercises/outputs/`) so you can open them normally, and so the scripts
  can run unattended.

## 3. Classical detection: Haar cascades

Before deep learning, face detection was solved with **Haar cascades** — a
classifier trained (by someone else, decades ago) to recognize the light/dark
patterns common to faces (eye sockets are darker than the forehead above
them, the bridge of the nose is lighter than the cheeks beside it, and so
on). OpenCV ships several pretrained cascades, including one for frontal
faces, as plain XML (Extensible Markup Language) files.

```python
cascade_path = cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
face_cascade = cv2.CascadeClassifier(cascade_path)

faces = face_cascade.detectMultiScale(gray_image, scaleFactor=1.1, minNeighbors=5)
# faces is a list of (x, y, w, h) boxes: top-left corner + width + height
```

Why this is still worth knowing even in the deep-learning era:

- **Fast.** It runs comfortably in real time on a CPU (Central Processing
  Unit) — no GPU needed, unlike most modern detectors.
- **Free and offline.** The XML files ship with OpenCV; no download, no API
  key, no internet connection required at runtime.
- **Good enough for a narrow job.** If all you need is "is there a
  roughly-frontal face in this frame," a Haar cascade is often all the model
  you need — reaching for a deep neural network would be overkill, the same
  way you wouldn't spin up a full database server to store three
  configuration values.

Its limitations are exactly what you'd expect from a classifier trained on
one narrow pattern: it struggles with faces at an angle, faces partly
covered, unusual lighting, and it only detects what it was specifically
trained to detect — this cascade finds faces, nothing else. It also produces
occasional false positives (a shadow or a pattern in a rug that vaguely
resembles a face) and false negatives (a real face it misses), an inherent
trade-off you tune with `scaleFactor` and `minNeighbors`, not something you
can eliminate entirely.

## 4. Deep detection: YOLO

**YOLO** ("You Only Look Once") is a family of deep-learning object
detectors — CNNs (Convolutional Neural Networks, a kind of neural network
built for grid-shaped data like images) trained to look at an image once and
output every object it finds in a single pass, rather than scanning the
image piece by piece the way older detectors did. That's where the name
comes from, and it's the main reason YOLO models are fast enough to run on
video in real time.

Three related but different tasks are worth telling apart, because you'll
see all three names in the wild:

- **Classification** — "what is the main thing in this image?" One label for
  the whole image (Phase 03's whole job, applied to pictures instead of
  tables).
- **Detection** — "what objects are in this image, and where?" A list of
  boxes, each with a class label and a confidence score. This is what
  Exercise 3 does.
- **Segmentation** — "which exact pixels belong to each object?" Instead of
  a rectangular box, an outline that follows the object's actual shape.
  Beyond this phase's scope, but the natural next step if you go deeper into
  CV later.

You will not train a YOLO model from scratch in this phase — that takes a
labeled dataset of thousands of images and real compute. Instead, this
exercise uses a **pretrained model**: weights (the model's learned internal
numbers) that Ultralytics (the company/library behind this YOLO release)
already trained on **COCO** (Common Objects in Context — a large, standard
benchmark dataset), which covers 80 everyday object classes: person, car,
dog, chair, laptop, and so on. This is the deep-learning equivalent of
`npm install`ing a package instead of writing it yourself: someone else did
the expensive work (weeks of training on many GPUs), and you're reusing the
result for free.

```python
from ultralytics import YOLO

model = YOLO("yolo11n.pt")       # "n" = nano, the smallest/fastest variant; auto-downloads (~5MB) on first use
results = model("photo.jpg")     # run detection on one image
```

`yolo11n.pt` is a **PyTorch (`.pt`) weights file** — the actual trained
numbers, not code. The first time you run this, `ultralytics` downloads it
automatically from the Ultralytics servers and caches it locally, the same
way `pip install` downloads a package the first time and reuses the cached
copy after that.

## 5. Reading results: boxes, confidence, class IDs

Ultralytics returns a `Results` object per image. The pieces you'll actually
use:

```python
result = results[0]                 # results is a list, one entry per input image
boxes = result.boxes                # every detected box in this image

for box in boxes:
    class_id = int(box.cls[0])           # which of the 80 COCO classes, as a number
    class_name = result.names[class_id]  # e.g. "person", "dog", "car"
    confidence = float(box.conf[0])      # how sure the model is, 0.0-1.0
    x1, y1, x2, y2 = box.xyxy[0]         # box corners: top-left + bottom-right, in pixels
```

A **confidence score** is the model's own estimate of how likely it is that
the box is right — not a guarantee. In practice you pick a threshold (e.g.
"only trust detections above 0.5") appropriate to what you're doing: a
watchdog script logging "something might be here" can afford a low
threshold and more false alarms; a system deciding whether to unlock a door
cannot.

Once you have boxes, class names, and confidence scores, there are two
natural things to do with them, and this phase's exercise and mini-project
each do one:

- **Draw them** — `cv2.rectangle()` for the box, `cv2.putText()` for the
  label — so a human can look at the image and see what the model found.
  Convenient shortcut: `results[0].save("output.jpg")` does this drawing for
  you automatically.
- **Record them as data** — one row per detection (timestamp, filename,
  class, confidence) written to a CSV (Comma-Separated Values) file, so the
  detections become something you can query, chart, or feed into another
  system, instead of just a picture.

## 6. Where this connects

Computer vision on its own is just "find things in pictures" — the value
shows up when detections become **data** that flows into the rest of what
you're building:

- **Phase 02 (Data Engineering)** — the mini-project's `detections.csv` is
  exactly the kind of messy, growing, real-world file that phase's cleaning
  playbook (handling duplicates, wrong types, appended rows over time) was
  built for. A folder-watching detector is a small ETL (Extract, Transform,
  Load) pipeline: extract (read an image), transform (run detection),
  load (append a CSV row).
- **Later phases (LLM-written reports)** — once detections are rows in a
  CSV instead of pixels in a photo, an LLM can summarize them in plain
  English ("14 people and 2 cars were seen at the front door this
  afternoon") the same way it can summarize any other structured data.
  Vision is how you get real-world events into a form language models can
  reason about at all.

## Exercises

Work through `exercises/` in order. Each file tells you what to do at the
top. All three need 2-3 of your own `.jpg` photos in `exercises/data/` first
— see `exercises/data/README.md`.

- `01_opencv_basics.py` — load an image, inspect its shape/dtype, convert to
  grayscale, run Canny edge detection, save both results.
- `02_face_detect.py` — detect faces with a Haar cascade, draw boxes around
  them, save the annotated image.
- `03_yolo_detect.py` — run a pretrained YOLO model, print every detection's
  class and confidence, save the annotated image.

## Mini-project

See `PROJECT.md`. Do it only after all exercises pass.

## Resources

### Must (do these)
- [OpenCV-Python Tutorials](https://docs.opencv.org/4.x/d6/d00/tutorial_py_root.html) —
  the canonical, free, official tutorial set for everything in sections 1-3;
  bookmark this, you'll come back to it.
- [Ultralytics Quickstart](https://docs.ultralytics.com/quickstart/) —
  the official "YOLO in about 10 lines of code" guide behind Exercise 3 and
  section 4-5 above.

### Optional (go deeper)
- [PyImageSearch — OpenCV Tutorial: A Guide to Learn OpenCV](https://pyimagesearch.com/2018/07/19/opencv-tutorial-a-guide-to-learn-opencv/) —
  a gentler, more guided walkthrough than the official docs if section 2 moved
  too fast.
- [3Blue1Brown — But what is a convolution?](https://www.youtube.com/watch?v=KuXjwB4LzSA) —
  the visual math intuition behind the CNNs powering YOLO under the hood;
  not required to use YOLO, but satisfying once you're curious about *why* it
  works.

## Done when…

- [ ] `python -m py_compile` succeeds on all three files in `exercises/`.
- [ ] All three exercises print `All checks passed!` when run with your own
      photos in `exercises/data/`.
- [ ] You can explain, in your own words, why an image is "just an array" and
      what the BGR vs. RGB gotcha is.
- [ ] You can explain the difference between classification, detection, and
      segmentation.
- [ ] You can name one thing Haar cascades are good at and one thing they
      struggle with, compared to a YOLO model.
- [ ] `PROJECT.md`'s watchdog detector is done and meets its acceptance
      criteria.
