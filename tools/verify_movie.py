"""Independent decoded-video checks for ARKIES, requiring only FFmpeg and Python."""
import argparse
import hashlib
import json
import math
import re
import struct
import subprocess as sp
import tempfile
from fractions import Fraction
from pathlib import Path


def digest(path):
    h = hashlib.sha256()
    with open(path, "rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def save(path, obj):
    """Publish a complete report, even when the render may be interrupted."""
    part = path.with_suffix(path.suffix + ".tmp")
    part.write_text(json.dumps(obj, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    part.replace(path)


def probe(movie, *args):
    return json.loads(sp.check_output(["ffprobe", "-v", "error", *args, "-of", "json", str(movie)]))


def faststart(movie):
    """Walk MP4 boxes instead of matching random payload bytes."""
    with open(movie, "rb") as f:
        while len(header := f.read(8)) == 8:
            size, kind = struct.unpack(">I4s", header)
            used = 8
            if size == 1:
                size, = struct.unpack(">Q", f.read(8))
                used += 8
            if kind in {b"moov", b"mdat"}:
                return kind == b"moov"
            if size < used:
                break
            f.seek(size - used, 1)
    return False


def groups(indices):
    """Inclusive contiguous groups, zero-based output picture numbers."""
    spans = []
    for i in indices:
        if not spans or i != spans[-1][1] + 1:
            spans.append([i, i])
        else:
            spans[-1][1] = i
    return spans


def picture_metrics(movie, fps, has_audio):
    # One decode pass. Hash every full YUV picture and inspect temporal changes
    # on a small area-averaged luma grid. Never keep a whole movie in memory.
    with tempfile.TemporaryDirectory() as d:
        hashes = Path(d) / "pictures.md5"
        gray = Path(d) / "luma.raw"
        args = ["ffmpeg", "-hide_banner", "-nostdin", "-nostats", "-xerror", "-threads", "2",
                "-filter_threads", "1", "-i", str(movie),
                "-map", "0:v:0", "-fps_mode", "passthrough", "-threads", "1",
                "-pix_fmt", "yuv420p", "-c:v", "rawvideo", "-f", "framemd5", str(hashes),
                "-map", "0:v:0", "-fps_mode", "passthrough", "-threads", "1",
                "-vf", "scale=54:96:flags=area,format=gray", "-f", "rawvideo", str(gray)]
        if has_audio:
            args += ["-map", "0:a:0", "-af", "volumedetect", "-f", "null", "-"]
        result = sp.run(args, stderr=sp.PIPE, text=True)
        if result.returncode:
            raise RuntimeError("Full decode failed\n" + result.stderr[-1600:])
        volume = {kind + "_dBFS": float(value) for kind, value in
                  re.findall(r"(mean_volume|max_volume): ([-0-9.]+) dB", result.stderr)}
        rows = [line.split(",")[-1].strip() for line in hashes.read_text().splitlines()
                if line and not line.startswith("#")]
        repeats = [i for i in range(1, len(rows)) if rows[i] == rows[i - 1]]
        still, flat, jumps, means = [], [], [], []
        previous = None
        size = 54 * 96
        with gray.open("rb") as stream:
            while frame := stream.read(size):
                if len(frame) != size:
                    raise ValueError("Short luma frame")
                i = len(means)
                avg = sum(frame) / size
                if max(frame) - min(frame) < 5:
                    flat.append(i)
                if previous is not None:
                    if sum(abs(a - b) for a, b in zip(frame, previous)) < size * 0.12:
                        still.append(i)
                    if abs(means[-1] - avg) >= 18:
                        jumps.append(i)
                previous = frame
                means.append(avg)
        if not rows or len(rows) != len(means):
            raise ValueError("Decoded picture count mismatch")
        return dict(decoded_frames=len(rows), duplicate_at=repeats,
                    near_freeze_ranges=[[a - 1, b] for a, b in groups(still) if b - a + 1 >= fps / 2],
                    low_contrast_ranges=groups(flat), luma_change_at=jumps,
                    mean_luma_range=[round(min(means), 2), round(max(means), 2)], **volume)


def contact_sheet(movie, output, count, shots=None):
    # Sample inside each known shot. Also include endpoints and interval samples.
    picks = set(round(i * (count - 1) / 15) for i in range(16))
    if shots and len(shots) == count:
        a = 0
        for b in range(1, count + 1):
            if b == count or shots[b] != shots[a]:
                picks.add((a + b - 1) // 2)
                a = b
    picks = sorted(picks)
    cols = min(4, len(picks))
    rows = math.ceil(len(picks) / cols)
    # Bound tiles even for edits containing many very short cuts.
    scale = max(1, math.ceil(rows / 16))
    w, h = max(18, 15 // scale * 18), max(32, 15 // scale * 32)
    select = "+".join(f"eq(n,{i})" for i in picks)
    graph = (f"select='{select}',scale={w}:{h}:flags=lanczos,setsar=1,"
             f"tile={cols}x{rows}:nb_frames={len(picks)}:padding=3:margin=3:color=0x201b2e")
    sp.run(["ffmpeg", "-v", "error", "-xerror", "-y", "-threads", "2", "-filter_threads", "1",
            "-i", str(movie), "-an", "-vf", graph, "-frames:v", "1", "-q:v", "2",
            "-threads", "1", "-update", "1", str(output)], check=True)
    if not output.is_file() or output.stat().st_size < 64:
        raise ValueError("Contact sheet missing")
    return picks


def verify(movie, prefix, frames=None, fps=None, width=None, height=None, shots=None):
    movie, prefix = Path(movie), Path(prefix)
    prefix.parent.mkdir(parents=True, exist_ok=True)
    meta = probe(movie, "-show_entries",
                 "stream=codec_name,codec_type,width,height,pix_fmt,avg_frame_rate,nb_frames,duration,start_time,channels,sample_rate")
    videos = [s for s in meta["streams"] if s["codec_type"] == "video"]
    audios = [s for s in meta["streams"] if s["codec_type"] == "audio"]
    if len(videos) != 1:
        raise ValueError(f"Expected one video stream, got {len(videos)}")
    v = videos[0]
    rate = Fraction(v["avg_frame_rate"])
    rate_goal = fps or round(rate)
    stats = picture_metrics(movie, rate_goal, bool(audios))
    count = stats["decoded_frames"]
    packets = probe(movie, "-select_streams", "v:0", "-show_entries", "packet=pts_time")["packets"]
    pts = sorted(float(x["pts_time"]) for x in packets)
    worst = max(abs(t - i / rate_goal) for i, t in enumerate(pts))
    issues, review = [], []
    if rate_goal not in {24, 48} or rate != rate_goal:
        issues.append(f"Frame rate {rate} differs from 24/48 Hz delivery spec or request")
    if (frames is not None and count != frames) or len(pts) != count or int(v.get("nb_frames", count)) != count:
        issues.append("Unexpected frame count")
    if worst > 0.001 or abs(float(v["duration"]) - count / rate_goal) > 0.001:
        issues.append("Non-uniform display times or duration")
    if v["codec_name"] != "h264" or v["pix_fmt"] != "yuv420p":
        issues.append("Expected H.264 yuv420p")
    if (width and width != v["width"]) or (height and height != v["height"]) or abs(v["width"] * 16 / 9 - v["height"]) > 1.001:
        issues.append("Unexpected portrait dimensions")
    fast = faststart(movie)
    if not fast:
        issues.append("MP4 index follows media")
    if len(audios) != 1:
        issues.append("Expected one audio stream")
    else:
        a = audios[0]
        if a["codec_name"] != "aac" or a.get("sample_rate") != "48000" or a.get("channels") != 2:
            issues.append("Expected AAC stereo at 48 kHz")
        stats["audio_minus_video_seconds"] = round(float(a["duration"]) - float(v["duration"]), 6)
        if abs(stats["audio_minus_video_seconds"]) > .023 or abs(float(a["start_time"]) - float(v["start_time"])) > .023:
            issues.append("Audio timing outside one AAC access unit plus mux tolerance")
        if stats.get("max_volume_dBFS", -90) >= -0.1:
            review.append("Audio peak near full scale")
        if stats.get("max_volume_dBFS", 0) < -75:
            review.append("Audio is nearly silent")
    for kind in ("duplicate_at", "near_freeze_ranges", "low_contrast_ranges", "luma_change_at"):
        if stats[kind]:
            review.append(kind)
    picks = contact_sheet(movie, Path(str(prefix) + ".contact.jpg"), count, shots)
    return dict(technical_pass=not issues, errors=issues, review=review, faststart=fast,
                sha256=digest(movie), max_pts_error_seconds=round(worst, 7), streams=meta["streams"],
                contact_frames=picks, **stats,
                scope="Decoded video, timestamps, audio duration/levels and temporal review flags. Manual shot, anatomy, captions and dialogue review still required.")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("movie", type=Path)
    p.add_argument("--prefix", type=Path, help="Output stem for .qa.json and .contact.jpg")
    for opt in ("frames", "fps", "width", "height"):
        p.add_argument("--" + opt, type=int)
    a = p.parse_args()
    dest = a.prefix or a.movie.with_suffix("")
    report = verify(a.movie, dest, a.frames, a.fps, a.width, a.height)
    save(Path(str(dest) + ".qa.json"), report)
    print(json.dumps(report, indent=2))
    raise SystemExit(0 if report["technical_pass"] else 1)
