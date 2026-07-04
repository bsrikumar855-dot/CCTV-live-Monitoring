# ExamGuard — Live CCTV Exam Malpractice Detection

An open-source computer-vision system that watches exam-hall CCTV/webcam feeds
in real time, flags suspicious behavior (phone use, prolonged close contact
between students, passing objects, etc.), logs evidence with timestamps and
snapshots, and shows everything on a simple dashboard for invigilators.

Built as a fork/remix of ideas from these existing open-source projects
(credit + links below) — adapted and re-architected for our college's use.

## Why this exists

Manual invigilation doesn't scale: one person can't watch 60+ students for
3 hours straight. This system doesn't replace the invigilator — it gives them
a second pair of eyes that never gets tired, plus a timestamped video log
that can be reviewed later if there's a dispute.

## Credit / prior art

This project is not built from scratch. It borrows architecture and ideas from:

- **gembancud/Cheating-Detection** (MIT) — pose-estimation + XGBoost thesis
  project, Jetson Nano deployment target, evidence-review web app.
  https://github.com/gembancud/Cheating-Detection
- **Ahmedmohamedghanem/Monitoring-Student-Cheating-detection-main** ("Argus AI")
  — YOLOv8 + ByteTrack + FaceNet + RAG-assistant dashboard idea (physical exam
  halls). https://github.com/Ahmedmohamedghanem/Monitoring-Student-Cheating-detection-main
- **Laoode/EduView** — clean separation of "offline classroom" vs "online exam"
  behavior taxonomies. https://github.com/Laoode/EduView

If you use this project, please credit these authors too — most of the good
ideas here (proximity heuristics, evidence logging, dashboard-first design)
originated in their work.

## How it works (MVP architecture)

```
 CCTV / Webcam feed
        │
        ▼
 YOLOv8 detector + tracker (ultralytics, built-in ByteTrack)
   - detects: person, cell phone
   - assigns a persistent track ID per student
        │
        ▼
 Rule engine (src/rules.py)
   - phone detected near a person       -> flag "phone_use"
   - two people too close for too long  -> flag "close_proximity"
   - (extend this file with your own custom rules)
        │
        ▼
 Event logger (SQLite + saved snapshot image)
        │
        ▼
 Streamlit dashboard (src/dashboard.py)
   - live table of flagged events, filter by type/time/track id
   - click a row to see the snapshot image
```

This MVP uses **heuristics** (distance/duration rules) on top of a stock
YOLOv8 model pretrained on COCO — it works out of the box with zero training,
but it's not very accurate for subtle cheating behaviors (passing notes,
looking at someone else's paper, hand signals). Phase 2 is to replace the
rule engine with a custom-trained classifier — see `docs/ROADMAP.md`.

## Quick start

```bash
# 1. create a virtual environment
python3 -m venv venv
source venv/bin/activate   # on Windows: venv\Scripts\activate

# 2. install dependencies
pip install -r requirements.txt

# 3. run on a webcam (source 0) or a video file
python src/main.py --source 0
python src/main.py --source data/sample_exam_hall.mp4

# 4. in a second terminal, launch the review dashboard
streamlit run src/dashboard.py
```

First run will auto-download `yolov8n.pt` (~6MB, COCO-pretrained) from
ultralytics — this needs an internet connection once.

## Project layout

```
examguard/
├── README.md
├── requirements.txt
├── LICENSE
├── config.yaml            # thresholds you'll want to tune per exam hall
├── src/
│   ├── main.py            # entry point: detection + tracking + rule loop
│   ├── rules.py           # suspicious-behavior heuristics (edit this!)
│   ├── event_logger.py    # SQLite logging + snapshot saving
│   └── dashboard.py       # Streamlit review UI
├── data/
│   └── README.md          # how to collect/label your own dataset
├── docs/
│   ├── ROADMAP.md         # phase 2/3 plan (custom model, multi-camera, etc)
│   └── PRIVACY.md         # things to sort out with college admin BEFORE deploying
├── models/                 # trained weights go here (gitignored)
└── logs/                   # events.db + snapshots (gitignored)
```

## Status

🚧 MVP / proof-of-concept. Rule-based, single-camera, no custom-trained model
yet. Good enough to demo to your department; not production-ready for real
exam deployment until you've read `docs/PRIVACY.md` and trained a proper
model per `docs/ROADMAP.md`.

## License

MIT — see `LICENSE`. Do the same for your fork so others can build on it too.
