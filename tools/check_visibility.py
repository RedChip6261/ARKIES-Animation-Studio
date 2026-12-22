"""Find possible lens obstructions and low-detail intervals in a CFR workprint.

Run python3 tools/check_visibility.py renders/scene.mp4. When available the
matching scene.frames.json keeps review handles within the current shot.
No scene is failed automatically. Wipes, fades and sparse artwork can trip
this check. A detailed obstruction may pass it.
"""
import argparse
import json
import math
import subprocess
from fractions import Fraction
from pathlib import Path

from verify_movie import digest, probe, save

WIDTH, HEIGHT = 36, 64
EDGE = 14
MAX_DENSITY = 0.085
MAX_SIGMA = 12
HANDLE_SECONDS = 0.5


def detail(plane):
    """Sample the central action area, avoiding title and subtitle bands."""
    if len(plane) != WIDTH * HEIGHT:
        raise ValueError("Incomplete visibility sample")
    area = plane[8 * WIDTH:50 * WIDTH]
    count = len(area)
    mean = sum(area) / count
    sigma = math.sqrt(max(0, sum(x*x for x in area) / count - mean*mean))
    across = sum(1 for i, (a, b) in enumerate(zip(area, area[1:]), 1)
                 if abs(a-b) >= EDGE and i % WIDTH)
    down = sum(abs(a-b) >= EDGE for a, b in zip(area, area[WIDTH:]))
    density = (across + down) / (2 * count - count // WIDTH - WIDTH)
    return density, sigma


def samples(movie):
    cmd = ["ffmpeg", "-nostdin", "-loglevel", "error", "-xerror", "-threads", "1",
           "-filter_threads", "1", "-i", str(movie), "-map", "0:v:0",
           "-vf", f"scale={WIDTH}:{HEIGHT}:flags=area,format=gray",
           "-fps_mode", "passthrough", "-f", "rawvideo", "-threads", "1", "pipe:1"]
    with subprocess.Popen(cmd, stdout=subprocess.PIPE) as proc:
        while plane := proc.stdout.read(WIDTH * HEIGHT):
            yield detail(plane)
        if proc.wait():
            raise subprocess.CalledProcessError(proc.returncode, cmd)


def check(metrics, fps, rows=None):
    """Ranges use inclusive picture indices and exclusive time endpoints."""
    if not metrics or fps <= 0:
        raise ValueError("Expected a nonempty clip with positive frame rate")
    count = len(metrics)
    shots = [None] * count
    if rows is not None:
        if len(rows) != count:
            raise ValueError("Frame log length differs from decoded picture count")
        for i, row in enumerate(rows):
            if (row["frame48"] - rows[0]["frame48"]) * fps != i * 48:
                raise ValueError(f"Frame log clock mismatch at picture {i}")
            shots[i] = (row.get("stats") or {}).get("shotId")
    spans = []
    handles = math.ceil(fps * HANDLE_SECONDS)
    for i, (density, sigma) in enumerate(metrics):
        if density > MAX_DENSITY and sigma > MAX_SIGMA:
            continue
        if not spans or spans[-1][1] != i - 1 or shots[i] != shots[i-1]:
            spans.append([i, i])
        else:
            spans[-1][1] = i
    def sec(frame):
        return round(float(frame / fps), 6)

    findings = []
    for first, last in spans:
        left, right = first, last
        for _ in range(handles):
            if left and shots[left-1] == shots[first]:
                left -= 1
            if right+1 < count and shots[right+1] == shots[last]:
                right += 1
        window = metrics[first:last+1]
        low_edge = min(d for d, _ in window)
        low_sigma = min(s for _, s in window)
        reasons = []
        if low_edge <= MAX_DENSITY:
            reasons.append("low_detail")
        if low_sigma <= MAX_SIGMA:
            reasons.append("low_contrast")
        # A nearby return to visible structure distinguishes a transient
        # obstruction candidate from a persistently low-detail composition.
        if rows is not None and shots[first] and any(
                d > 1.5 * MAX_DENSITY and s > MAX_SIGMA
                for d, s in metrics[left:first] + metrics[last+1:right+1]):
            reasons.append("possible_obstruction")
        item = dict(shot=shots[first], pictures=[first, last],
                    seconds=[sec(first), sec(last+1)], inspect_seconds=[sec(left), sec(right+1)],
                    reasons=reasons, min_edge_density=round(low_edge, 5),
                    min_luma_sigma=round(low_sigma, 3))
        if rows is not None:
            item["frame48"] = [rows[first]["frame48"], rows[last]["frame48"]]
        findings.append(item)
    return dict(decoded_frames=count, fps=float(fps), flagged_frames=sum(b-a+1 for a,b in spans),
                thresholds=dict(gray_edge_step=EDGE, edge_density=MAX_DENSITY,
                                luma_sigma=MAX_SIGMA, handle_seconds=HANDLE_SECONDS),
                scope=("Review hints for constant-rate video. Picture and frame48 ranges are "
                       "inclusive. Seconds are clip-relative with an exclusive end. "
                       "Wipes and sparse artwork may trigger flags. Detailed obstructions "
                       "may escape detection. Review the clip even when no frames are flagged."),
                review=findings)


def inspect(movie, log=None):
    movie = movie.resolve(strict=True)
    stream = probe(movie, "-select_streams", "v:0", "-show_entries",
                   "stream=avg_frame_rate,nb_frames")["streams"][0]
    fps = Fraction(stream["avg_frame_rate"])
    rows = json.loads(log.read_text(encoding="utf-8")) if log is not None else None
    result = check(list(samples(movie)), fps, rows)
    if stream.get("nb_frames") and result["decoded_frames"] != int(stream["nb_frames"]):
        raise ValueError("Unexpected decoded picture count")
    result.update(movie=movie.name, sha256=digest(movie), frame_log=log.name if log else None)
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("movie", type=Path)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--log", type=Path, help="Studio .frames.json file")
    group.add_argument("--no-log", action="store_true", help="Ignore sibling frame logs")
    parser.add_argument("--out", type=Path, help="Defaults to a sibling .visibility.json")
    args = parser.parse_args()
    sibling = args.movie.with_suffix(".frames.json")
    log = args.log or (sibling if sibling.is_file() and not args.no_log else None)
    out = args.out or args.movie.with_suffix(".visibility.json")
    if out.resolve() in {p.resolve() for p in (args.movie, log, sibling) if p is not None}:
        parser.error("Report path conflicts with an input")
    report = inspect(args.movie, log)
    save(out, report)
    print(f"{out}  {report['flagged_frames']} of {report['decoded_frames']} pictures flagged")
    for row in report["review"]:
        print(row["shot"] or "-", "inspect", row["inspect_seconds"], *row["reasons"])
