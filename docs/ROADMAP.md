# Roadmap

## Phase 1 — MVP (this repo, done)
- [x] YOLOv8 person + phone detection with tracking (ByteTrack via ultralytics)
- [x] Rule-based heuristics: phone near student, sustained close proximity
- [x] SQLite event logging with snapshot images
- [x] Streamlit review dashboard

## Phase 2 — Real accuracy
- [ ] Collect + label a custom dataset from your college's actual halls (see `data/README.md`)
- [ ] Train a custom YOLOv8/YOLOv11 model on behavior classes, not just objects
      (normal / phone_use / passing_object / looking_sideways / leaning_over)
- [ ] Replace/augment distance heuristics in `rules.py` with model predictions
- [ ] Add per-seat zone mapping (map each track ID to a known seat number using
      a one-time calibration step) so reports say "Seat 14" not "Track ID 37"
- [ ] Evaluate properly: precision/recall/F1 per class, not just overall accuracy
      (imbalanced classes will otherwise hide poor "cheating" recall)

## Phase 3 — Deployment features
- [ ] Multi-camera support (one exam hall often needs 2-4 cameras)
- [ ] Face-based attendance/identity check at hall entry (optional, needs
      separate consent — see `docs/PRIVACY.md`)
- [ ] Web dashboard with login for invigilators/admin (Django or FastAPI +
      React, instead of single-user Streamlit)
- [ ] Natural-language query assistant over the event log ("who got flagged
      most in Hall 3 today?") — a lightweight RAG setup over the SQLite/event
      data, inspired by the Argus AI project
- [ ] Export a PDF incident report per flagged student for academic
      misconduct proceedings
- [ ] On-device/edge deployment (Jetson Nano/Orin) so footage doesn't have to
      leave the exam hall for processing

## Phase 4 — Polish for wider open-source use
- [ ] Docker image for one-command setup
- [ ] Config profiles for different hall layouts (rows vs. clusters, camera angle)
- [ ] CI: linting + a few unit tests for `rules.py` (pure logic, easy to test)
- [ ] Contribution guide + issue templates so other colleges can adapt it
