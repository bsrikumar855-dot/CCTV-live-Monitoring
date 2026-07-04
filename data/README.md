# Collecting a custom dataset

The MVP uses a stock COCO-pretrained YOLOv8 model (`person` + `cell phone`
classes only) with simple distance/duration heuristics. That's enough for a
demo, but it will miss most real cheating (passing notes, glancing at a
neighbor's paper, hand signals) and will false-positive on normal behavior
(bending to tie a shoe, reaching for a pen).

To do better, you need a small custom-labeled dataset from **your own**
exam halls.

## Steps

1. **Get footage.** Record a few real (or simulated/roleplayed) exam
   sessions from your college's CCTV or a tripod camera at the back of the
   hall. Roleplaying is fine and much easier to get consent for — have
   volunteer students act out both normal exam behavior and staged
   "cheating" behaviors (passing a chit, phone under desk, whispering,
   looking at a neighbor's sheet).

2. **Extract frames.** Every few seconds is enough:
   ```bash
   ffmpeg -i session1.mp4 -vf fps=1 data/raw_frames/session1_%04d.jpg
   ```

3. **Label with Roboflow** (free tier is enough for a college project):
   https://roboflow.com — upload frames, draw bounding boxes, and tag each
   as one of your behavior classes, e.g.:
   - `normal`
   - `phone_use`
   - `passing_object`
   - `looking_sideways`
   - `leaning_over_desk`

4. **Export** the labeled dataset in YOLOv8 format directly from Roboflow.

5. **Train:**
   ```bash
   yolo detect train data=path/to/data.yaml model=yolov8n.pt epochs=100 imgsz=960
   ```

6. Drop the resulting `best.pt` into `models/` and point `config.yaml` ->
   `model.weights` at it. Update `person_class_id` / `phone_class_id` (or
   rework `src/rules.py`) to match your new class list.

## A note on class imbalance

Published work on this exact problem (CCTV + YOLO cheating detection) found
imbalanced classes are the single biggest accuracy killer — "normal" frames
vastly outnumber actual cheating frames. Oversample your rare classes or use
augmentation (rotation, brightness, blur) to balance them before training.
