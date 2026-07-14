# Sample images go here

The exercises in this phase need real photos to work on — none are provided
in the repo (this keeps the repository small and avoids any image-licensing
questions).

**What to do:** drop 2-3 of your own `.jpg` (or `.jpeg`/`.png`) photos into
this folder. Anything works, but for best results across all three
exercises, pick photos that include:

- At least one photo with a clear human face (front-on, well lit) — for
  `02_face_detect.py`.
- At least one photo with a few everyday objects in it (people, a car, a
  dog, a laptop, a chair, etc.) — for `03_yolo_detect.py`, which recognizes
  80 COCO (Common Objects in Context) classes.
- Any photo at all works for `01_opencv_basics.py` — it just needs a color
  image to load.

**Don't have photos handy?** [Unsplash](https://unsplash.com) has free,
license-friendly stock photos you can download for this purpose — search for
"portrait" or "street" for good test images.

**Do not commit your photos.** This folder's `.gitignore` already excludes
common image extensions so this is automatic, but avoid `git add -f`-ing an
image in here regardless — sample photos are for your local machine only.

Each exercise script checks this folder automatically. If it's empty, the
script prints these same instructions and exits cleanly instead of crashing.
