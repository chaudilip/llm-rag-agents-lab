# Mini-project: Watchdog detector

Do this after all three exercises in `exercises/` print `All checks passed!`.

## What you're building

A script that watches a folder for new photos, runs YOLO ("You Only Look
Once") object detection on each one, and logs what it found as rows in a CSV
(Comma-Separated Values) file — the same "detections become data" idea from
`LESSON.md` section 6, but running continuously instead of once. Think of it
as a tiny, local version of a security-camera app: drop a photo in, get a
logged record of what was in it. You'll write your own script for this —
nothing is provided as a starter, the same way `PROJECT.md` works in earlier
phases.

## Step 1: Set up the folders

In this project's own folder (create it, separate from `exercises/`), create:

- `inbox/` — where new photos arrive. Not committed (see the `.gitignore` note
  in the Acceptance criteria section).
- `processed/` — where the script moves photos after handling them.
- `detections.csv` — created by your script on first run, not by hand.

## Step 2: Write the watch loop

Poll `inbox/` on an interval (a plain `while True: ... time.sleep(2)` loop is
fine — you don't need a file-system-events library for this) and, for each
new image found:

1. Run YOLO detection on it (`model = YOLO("yolo11n.pt")`, same as
   Exercise 3).
2. For every detected box, append one row to `detections.csv`:
   `timestamp, filename, class, confidence`. Use `datetime.now().isoformat()`
   for the timestamp.
3. Move the image from `inbox/` to `processed/` (`shutil.move`) once all its
   rows are written — this is what makes the loop **idempotent** (Phase 02's
   term: safe to run again without reprocessing or duplicating), because a
   photo already moved to `processed/` will never be picked up by the next
   poll of `inbox/`.

```python
import csv
import time
from datetime import datetime
from pathlib import Path
import shutil

from ultralytics import YOLO

INBOX = Path("inbox")
PROCESSED = Path("processed")
LOG_PATH = Path("detections.csv")

INBOX.mkdir(exist_ok=True)
PROCESSED.mkdir(exist_ok=True)

model = YOLO("yolo11n.pt")

if not LOG_PATH.exists():
    with open(LOG_PATH, "w", newline="") as f:
        csv.writer(f).writerow(["timestamp", "filename", "class", "confidence"])

while True:
    for image_path in sorted(INBOX.glob("*.jpg")):
        results = model(str(image_path))
        timestamp = datetime.now().isoformat()
        with open(LOG_PATH, "a", newline="") as f:
            writer = csv.writer(f)
            for box in results[0].boxes:
                class_name = results[0].names[int(box.cls[0])]
                confidence = float(box.conf[0])
                writer.writerow([timestamp, image_path.name, class_name, f"{confidence:.3f}"])
        shutil.move(str(image_path), str(PROCESSED / image_path.name))
        print(f"Processed {image_path.name}: {len(results[0].boxes)} detection(s)")
    time.sleep(2)
```

This is a starting sketch, not a file to copy verbatim — write your own
version, and feel free to restructure it (e.g. break the body of the loop
into named functions the way the exercises do, which makes it easier to
test).

## Step 3: Test it

- Drop 2-3 photos into `inbox/` (reuse the ones from `exercises/data/`, or
  new ones).
- Run your script and confirm: each photo disappears from `inbox/`, appears
  in `processed/`, and gains at least one row in `detections.csv` (zero rows
  is possible and fine if a photo genuinely has no detectable COCO — Common
  Objects in Context — objects in it, but confirm this is actually true for
  at least one of your test photos, not a silent bug).
- Stop the script (Ctrl+C), drop in one more photo, and restart it — confirm
  it picks up only the new photo, not the ones already in `processed/`. This
  is the idempotency check from Step 2.

## Step 4: Write `FINDINGS.md`

A short write-up (in this project's own folder) covering:

- **What got detected** — a summary of what classes showed up across your
  test photos and roughly how confident the model was.
- **Where it struggled** — at least one photo where the model missed
  something you could clearly see, or flagged something incorrectly, and
  your best guess at why (lighting, unusual angle, an object not in COCO's 80
  classes, etc.).
- **What you'd try next** — at least 2 concrete ideas (e.g. "add a confidence
  threshold to filter out low-confidence noise," "try the webcam stretch
  goal," "swap in a larger YOLO variant like `yolo11s.pt` and compare").

## Acceptance criteria

- [ ] The script watches `inbox/`, detects objects in each new image with
      YOLO, and appends one CSV row per detection (`timestamp`, `filename`,
      `class`, `confidence`) to `detections.csv`.
- [ ] Each processed image is moved to `processed/` — `inbox/` ends up empty
      after a run with no new photos arriving.
- [ ] Re-running the script does not re-process images already in
      `processed/` (idempotent, per Step 3's check).
- [ ] Tested end-to-end with at least 2 real photos, with the resulting rows
      in `detections.csv` shown or described in `FINDINGS.md`.
- [ ] `FINDINGS.md` exists and covers what got detected, where it struggled,
      and what you'd try next.
- [ ] `inbox/`, `processed/`, and any test photos are **not** committed (add
      a local `.gitignore` in this project's folder if the root one doesn't
      already cover them) — only your script(s) and `FINDINGS.md` are.

## Stretch goals (optional)

- [ ] **Webcam mode.** Add a mode that reads from a live webcam
      (`cv2.VideoCapture(0)`) instead of `inbox/`, running detection on each
      frame and displaying it live, so the "watchdog" is actually watching in
      real time instead of polling a folder.
- [ ] **People-only filter.** Add a flag that only logs detections where
      `class == "person"` — a realistic filter for an actual security
      use case, where you care about people far more than the other 79 COCO
      classes.
