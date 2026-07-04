"""
rules.py
Heuristic "suspicious behavior" rules applied on top of raw YOLO detections.

This is the file you'll want to extend/replace first. Ideas for phase 2:
  - swap distance heuristics for a trained classifier (posture, hand position)
  - add "looking sideways for too long" using head-pose estimation
  - add "object passed between two people" using optical flow between frames
  - add per-seat zone mapping so you know WHICH desk a track ID belongs to

Each rule function takes the current frame's detections + persistent state,
and returns a list of new events to log: (event_type, track_ids, confidence).
"""
import math
import time


def box_center(box):
    x1, y1, x2, y2 = box
    return ((x1 + x2) / 2.0, (y1 + y2) / 2.0)


def box_width(box):
    x1, _, x2, _ = box
    return abs(x2 - x1)


class RuleEngine:
    def __init__(self, cfg: dict):
        r = cfg["rules"]
        self.phone_conf_threshold = r["phone_confidence_threshold"]
        self.proximity_ratio = r["proximity_distance_ratio"]
        self.proximity_duration = r["proximity_duration_seconds"]
        self.cooldown = r["event_cooldown_seconds"]

        # state: how long each pair of track ids has been "close" (seconds)
        self._proximity_timers = {}
        # state: last time a given (event_type, track key) was logged
        self._last_logged = {}

    def _cooldown_ok(self, key):
        now = time.time()
        last = self._last_logged.get(key, 0)
        if now - last >= self.cooldown:
            self._last_logged[key] = now
            return True
        return False

    def evaluate(self, persons: list, phones: list, dt: float):
        """
        persons: list of dicts {track_id, box, conf}
        phones:  list of dicts {box, conf}
        dt: seconds elapsed since the previous processed frame
        Returns list of (event_type, track_ids, confidence, notes)
        """
        events = []

        # --- Rule 1: phone detected near a tracked person ---
        for phone in phones:
            if phone["conf"] < self.phone_conf_threshold:
                continue
            p_center = box_center(phone["box"])
            nearest_person = None
            nearest_dist = float("inf")
            for person in persons:
                dist = math.dist(p_center, box_center(person["box"]))
                if dist < nearest_dist:
                    nearest_dist = dist
                    nearest_person = person
            if nearest_person is not None:
                key = ("phone_use", nearest_person["track_id"])
                if self._cooldown_ok(key):
                    events.append((
                        "phone_use",
                        [nearest_person["track_id"]],
                        phone["conf"],
                        f"Phone detected near tracked student #{nearest_person['track_id']}",
                    ))

        # --- Rule 2: two people too close for too long ---
        seen_pairs = set()
        for i in range(len(persons)):
            for j in range(i + 1, len(persons)):
                a, b = persons[i], persons[j]
                pair_key = tuple(sorted((a["track_id"], b["track_id"])))
                seen_pairs.add(pair_key)

                dist = math.dist(box_center(a["box"]), box_center(b["box"]))
                avg_width = (box_width(a["box"]) + box_width(b["box"])) / 2.0
                if avg_width <= 0:
                    continue
                ratio = dist / avg_width

                if ratio < self.proximity_ratio:
                    self._proximity_timers[pair_key] = self._proximity_timers.get(pair_key, 0.0) + dt
                else:
                    self._proximity_timers[pair_key] = 0.0

                if self._proximity_timers[pair_key] >= self.proximity_duration:
                    key = ("close_proximity", pair_key)
                    if self._cooldown_ok(key):
                        events.append((
                            "close_proximity",
                            list(pair_key),
                            min(a["conf"], b["conf"]),
                            f"Students #{pair_key[0]} and #{pair_key[1]} in close contact "
                            f"for {self._proximity_timers[pair_key]:.1f}s",
                        ))

        # decay timers for pairs no longer both visible this frame
        for pair_key in list(self._proximity_timers.keys()):
            if pair_key not in seen_pairs:
                self._proximity_timers[pair_key] = 0.0

        return events
