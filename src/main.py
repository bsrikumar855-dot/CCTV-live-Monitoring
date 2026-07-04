"""
main.py — ExamGuard detection loop.

Reads a video source (webcam index or file path), runs YOLOv8 person/phone
detection with built-in ByteTrack tracking, applies the rule engine, draws
annotated boxes, and logs any flagged events (with a snapshot) to SQLite.

Usage:
    python src/main.py --source 0
    python src/main.py --source data/sample_exam_hall.mp4 --no-display
"""
import argparse
import os
import time

import cv2
import yaml
from ultralytics import YOLO

from event_logger import EventLogger
from rules import RuleEngine

FLAG_COLOR = (0, 0, 255)      # red — suspicious
NORMAL_COLOR = (0, 200, 0)    # green — normal person
PHONE_COLOR = (0, 165, 255)   # orange — phone


def load_config(path="config.yaml"):
    with open(path, "r") as f:
        return yaml.safe_load(f)


def parse_args():
    ap = argparse.ArgumentParser(description="ExamGuard live detection")
    ap.add_argument("--source", default="0",
                     help="Webcam index (e.g. 0) or path to a video file")
    ap.add_argument("--config", default="config.yaml", help="Path to config.yaml")
    ap.add_argument("--no-display", action="store_true",
                     help="Run headless (no cv2.imshow window) — use for servers")
    return ap.parse_args()


def resolve_source(src: str):
    # allow numeric strings to mean webcam index
    if src.isdigit():
        return int(src)
    return src


def main():
    args = parse_args()
    cfg = load_config(args.config)

    model = YOLO(cfg["model"]["weights"])
    logger = EventLogger(cfg["logging"]["db_path"], cfg["logging"]["snapshot_dir"])
    rules = RuleEngine(cfg)

    person_cls = cfg["model"]["person_class_id"]
    phone_cls = cfg["model"]["phone_class_id"]
    conf_thresh = cfg["model"]["confidence"]
    frame_width = cfg["video"]["frame_width"]
    frame_skip = max(1, cfg["video"]["frame_skip"])

    source = resolve_source(args.source)
    frame_idx = 0
    last_time = time.time()

    print(f"[ExamGuard] Starting on source={source} (press 'q' to quit if display is on)")

    results_stream = model.track(
        source=source,
        classes=[person_cls, phone_cls],
        conf=conf_thresh,
        persist=True,
        stream=True,
        verbose=False,
    )

    for result in results_stream:
        frame_idx += 1
        if frame_idx % frame_skip != 0:
            continue

        now = time.time()
        dt = now - last_time
        last_time = now

        frame = result.orig_img
        if frame_width and frame.shape[1] != frame_width:
            scale = frame_width / frame.shape[1]
            frame = cv2.resize(frame, (frame_width, int(frame.shape[0] * scale)))
            box_scale = scale
        else:
            box_scale = 1.0

        persons, phones = [], []
        if result.boxes is not None:
            for box in result.boxes:
                cls_id = int(box.cls[0])
                conf = float(box.conf[0])
                x1, y1, x2, y2 = [v * box_scale for v in box.xyxy[0].tolist()]
                track_id = int(box.id[0]) if box.id is not None else -1

                if cls_id == person_cls:
                    persons.append({"track_id": track_id, "box": (x1, y1, x2, y2), "conf": conf})
                elif cls_id == phone_cls:
                    phones.append({"box": (x1, y1, x2, y2), "conf": conf})

        events = rules.evaluate(persons, phones, dt)

        flagged_ids = set()
        for event_type, track_ids, conf, notes in events:
            flagged_ids.update(track_ids)
            logger.log_event(event_type, track_ids, conf, frame, notes)
            print(f"[FLAG] {event_type} | ids={track_ids} | conf={conf:.2f} | {notes}")

        if not args.no_display:
            for p in persons:
                x1, y1, x2, y2 = [int(v) for v in p["box"]]
                color = FLAG_COLOR if p["track_id"] in flagged_ids else NORMAL_COLOR
                cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
                cv2.putText(frame, f"ID {p['track_id']}", (x1, max(0, y1 - 8)),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2)
            for ph in phones:
                x1, y1, x2, y2 = [int(v) for v in ph["box"]]
                cv2.rectangle(frame, (x1, y1), (x2, y2), PHONE_COLOR, 2)
                cv2.putText(frame, "phone", (x1, max(0, y1 - 8)),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.5, PHONE_COLOR, 2)

            cv2.imshow("ExamGuard", frame)
            if cv2.waitKey(1) & 0xFF == ord("q"):
                break

    if not args.no_display:
        cv2.destroyAllWindows()
    print("[ExamGuard] Stopped.")


if __name__ == "__main__":
    main()
