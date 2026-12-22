"""Report continuity and contact outliers from a studio *.frames.json log."""
import argparse
import json
import math
from pathlib import Path

from verify_movie import save

# These are triage thresholds, not a claim about acceptable artistic timing.
# Pattern units and degrees per 48 Hz tick, regardless of export frame rate.
LIMITS = {"camera": 90, "camera_pan": 5, "plant_drift": 0.5, "head": 30, "head_turn": 13,
          "root": 25, "palms": 54, "feet": 36, "elbows": 39, "knees": 28}


def delta_angle(a, b, quaternion=False):
    dot = sum(x*y for x, y in zip(a, b))
    lengths = math.hypot(*a)*math.hypot(*b)
    if not lengths:
        raise ValueError("Zero-length orientation")
    t = (abs(dot) if quaternion else dot) / lengths
    return (2 if quaternion else 1) * math.degrees(math.acos(min(1, max(-1, t))))


def check(rows):
    peaks, flags, plants, identities = {}, {}, 0, set()
    previous = None
    covered = 0
    for row in rows:
        f = row["frame48"]
        s = row.get("stats") or {}
        if s.get("frame48", f) != f:
            raise ValueError(f"Mismatched studio sample at {f}")
        if "poses" in s:
            covered += 1
        if previous:
            t = previous["frame48"]
            dt = f - t
            if dt not in (1, 2):
                raise ValueError(f"Missing or repeated timeline sample {t} to {f}")
            old = previous.get("stats") or {}
            if old.get("shotId") == s.get("shotId"):
                def record(key, amount, who="camera"):
                    rate = amount / dt
                    if not math.isfinite(rate):
                        raise ValueError(f"Nonfinite {key} at {f}")
                    if key not in peaks or rate > peaks[key]["value"]:
                        peaks[key] = dict(value=round(rate, 6), frame48=f, actor=who)
                    if rate > LIMITS[key]:
                        flags.setdefault(key, set()).add(f)

                if old.get("eye") and s.get("eye"):
                    record("camera", math.dist(s["eye"], old["eye"]))
                    if old.get("look") and s.get("look"):
                        rays = [[x-y for x, y in zip(d["look"], d["eye"])] for d in (s, old)]
                        record("camera_pan", delta_angle(*rays))
                for i, (a, b) in enumerate(zip(s.get("poses", []), old.get("poses", []))):
                    if a["id"] != b["id"]:
                        identities.add(f)
                        continue
                    who = f"{a['id']}[{i}]"
                    for key in ("head", "root", "headQ"):
                        if a.get(key) and b.get(key):
                            if key == "headQ":
                                record("head_turn", delta_angle(a[key], b[key], True), who)
                            else:
                                record(key, math.dist(a[key], b[key]), who)
                    for key in ("feet", "palms", "knees", "elbows"):
                        for j, (x, y) in enumerate(zip(a.get(key, []), b.get(key, []))):
                            side = who + (" left" if j == 0 else " right")
                            record(key, math.dist(x, y), side)
                            if key == "feet" and a.get("plant") and b.get("plant") and a["plant"][j] and b["plant"][j]:
                                plants += 1
                                record("plant_drift", math.hypot(x[0]-y[0], x[2]-y[2]), side)
        previous = row
    return dict(samples=len(rows), samples_with_pose_data=covered, adjacent_flat_foot_pairs=plants,
                maxima=peaks, thresholds=LIMITS, identity_change_at=sorted(identities),
                inspect_frame48={k: sorted(v) for k, v in flags.items()},
                scope="Only adjacent same-shot samples. Distances are pattern units per 48 Hz tick. Angles are degrees per tick. Plant drift uses world ankle XZ and actor-flat foot markers. Deliberate moves may trigger review. Contact skin, garment penetration and heel roll need visual review.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("log", type=Path)
    parser.add_argument("--out", type=Path)
    a = parser.parse_args()
    output = a.out or a.log.with_name(a.log.name.removesuffix(".frames.json") + ".tracks.json")
    report = check(json.loads(a.log.read_text(encoding="utf-8")))
    save(output, report)
    print(f"{output}  {report['samples_with_pose_data']} samples with pose data")
    print("Inspect", list(report["inspect_frame48"]), "actor changes", len(report["identity_change_at"]))
