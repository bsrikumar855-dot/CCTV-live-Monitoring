"""
event_logger.py
Handles persistence of flagged events: SQLite row + saved snapshot image.
"""
import os
import sqlite3
import time
from datetime import datetime

import cv2


class EventLogger:
    def __init__(self, db_path: str, snapshot_dir: str):
        self.db_path = db_path
        self.snapshot_dir = snapshot_dir
        os.makedirs(os.path.dirname(db_path) or ".", exist_ok=True)
        os.makedirs(snapshot_dir, exist_ok=True)
        self._init_db()

    def _init_db(self):
        conn = sqlite3.connect(self.db_path)
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                event_type TEXT NOT NULL,
                track_ids TEXT,
                confidence REAL,
                image_path TEXT,
                notes TEXT
            )
            """
        )
        conn.commit()
        conn.close()

    def log_event(self, event_type: str, track_ids, confidence: float,
                  frame, notes: str = ""):
        """Save a snapshot image and insert a row describing the event.

        track_ids: list/tuple of int track IDs involved (1 for phone_use,
                   2 for close_proximity between two students).
        frame: full BGR frame (numpy array) to save as evidence.
        """
        ts = datetime.now()
        ts_str = ts.strftime("%Y-%m-%d %H:%M:%S")
        fname = f"{event_type}_{ts.strftime('%Y%m%d_%H%M%S_%f')}.jpg"
        image_path = os.path.join(self.snapshot_dir, fname)

        if frame is not None:
            cv2.imwrite(image_path, frame)

        conn = sqlite3.connect(self.db_path)
        conn.execute(
            "INSERT INTO events (timestamp, event_type, track_ids, confidence, image_path, notes) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            (ts_str, event_type, ",".join(str(t) for t in track_ids),
             float(confidence), image_path, notes),
        )
        conn.commit()
        conn.close()
        return image_path

    def fetch_all(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        rows = conn.execute("SELECT * FROM events ORDER BY id DESC").fetchall()
        conn.close()
        return [dict(r) for r in rows]
