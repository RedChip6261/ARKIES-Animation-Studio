"""Render an ARKIES episode or the offline editor's JSON queue into resumable MP4s."""
import argparse
import base64
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import math
import os
from pathlib import Path
import re
import subprocess as sp
import sys
import time

from verify_movie import digest, probe, save, verify

ROOT = Path(__file__).resolve().parents[1]
FF = ["ffmpeg", "-nostdin", "-hide_banner", "-v", "error", "-xerror", "-y", "-threads", "2"]
LAUNCH = ["--enable-unsafe-swiftshader", "--use-gl=angle", "--use-angle=swiftshader",
          "--autoplay-policy=no-user-gesture-required", "--disable-dev-shm-usage"]


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def identity(value):
    text = json.dumps(value, separators=(",", ":"), ensure_ascii=False, sort_keys=True, allow_nan=False)
    return hashlib.sha256(text.encode()).hexdigest()


def settings(entry, args):
    eid = entry["episodeId"]
    if not isinstance(eid, str) or not re.fullmatch(r"SUN|PERF|E\d{3}", eid):
        raise ValueError("Expected SUN, PERF or an episode such as E001")
    name = entry.get("name") or eid
    if not isinstance(name, str) or name.startswith(".") or re.search(r"[/\\\x00-\x1f]", name):
        raise ValueError("Job name must be a filename stem")
    base = dict(width=args.width, fps=args.fps, start=args.start, end=args.end,
                subtitles=not args.no_subtitles)
    base.update({k: entry[k] for k in base if k in entry})
    for key in ("width", "fps", "start", "end"):
        if key == "end" and base[key] in (None, ""):
            base[key] = None
        elif type(base[key]) is not int:
            raise ValueError(f"Expected integer {key}")
    if type(base["subtitles"]) is not bool:
        raise ValueError("subtitles must be true or false")
    w = base["width"]
    if w < 2 or w % 2 or base["fps"] not in (24, 48):
        raise ValueError("Width must be positive and even. Use 24 or 48 fps.")
    base.update(episodeId=eid, name=name, height=2 * round(w * 8 / 9))
    return base


def clip(job, info, allow_unassigned):
    if info["episodeId"] != job["episodeId"] or info["fps"] != 48:
        raise ValueError("The editor returned a different episode or time base")
    total = int(info["frames"])
    a, b = job["start"], job["end"] if job["end"] is not None else total
    if not 0 <= a < b <= total:
        raise ValueError(f"Invalid 48 Hz range [{a}, {b}) for {total} frames")
    job["end"] = b
    holes = [[max(a, x), min(b, y)] for x, y in info.get("unassigned", []) if x < b and y > a]
    if not info.get("ready", True) and not info.get("unassigned"):
        holes = [[a, b]]
    if holes and not allow_unassigned:
        raise ValueError(f"Unassigned frames {holes}. Complete the shots or use --allow-unassigned for layout review.")
    return range(a, b, 48 // job["fps"]), holes


def cached(path, frames):
    """Trust a completed chunk only if the stream and frame list still match."""
    try:
        data = read(path.with_suffix(".json"))
        if [r["frame48"] for r in data["rows"]] == list(frames) and digest(path) == data["sha256"]:
            return data["rows"]
    except (OSError, KeyError, TypeError, ValueError):
        pass
    return None


def capture(page, job, frames, path, errors, args):
    partial = path.with_suffix(".part.mp4")
    opts = {k: job[k] for k in ("width", "height", "subtitles")}
    # One input packet per sampled pose. No JPEG directory or wall-clock capture.
    # Keep PTS == DTS so even a one-picture final segment can be joined
    # without a reorder delay changing avg_frame_rate or the audio alignment.
    cmd = FF + ["-filter_threads", "1", "-f", "image2pipe", "-framerate", str(job["fps"]),
                "-vcodec", "mjpeg", "-i", "pipe:0", "-an", "-vf",
                "scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p,setsar=1",
                "-colorspace", "bt709", "-color_trc", "bt709", "-color_primaries", "bt709",
                "-c:v", "libx264", "-bf", "0", "-crf", str(args.crf), "-preset", args.preset, "-threads", "2",
                "-video_track_timescale", "48000", "-movie_timescale", "48000", str(partial)]
    rows = []
    proc = sp.Popen(cmd, stdin=sp.PIPE)
    try:
        for frame in frames:
            stats, data = page.evaluate("([f,o]) => window.arkies.snap(f,o)", [frame, opts])
            if errors:
                raise RuntimeError(errors[-1])
            jpg = base64.b64decode(data, validate=True)
            if not jpg.startswith(b"\xff\xd8") or not jpg.endswith(b"\xff\xd9"):
                raise RuntimeError(f"Invalid captured frame {frame}")
            proc.stdin.write(jpg)
            rows.append(dict(frame48=frame, jpegSha256=hashlib.sha256(jpg).hexdigest(), stats=stats))
        proc.stdin.close()
        if proc.wait():
            raise RuntimeError("FFmpeg chunk encode failed")
    except BaseException:
        if proc.poll() is None:
            proc.kill()
        proc.wait()
        partial.unlink(missing_ok=True)
        raise
    stream = probe(partial, "-show_entries", "stream=nb_frames,width,height")["streams"][0]
    if (int(stream["nb_frames"]), stream["width"], stream["height"]) != (len(frames), job["width"], job["height"]):
        raise RuntimeError("Unexpected encoded frame count or dimensions")
    partial.replace(path)
    save(path.with_suffix(".json"), dict(rows=rows, sha256=digest(path)))
    return rows


def soundtrack(folder, job, script, args):
    if job["episodeId"] == "SUN":
        return ROOT / "data/play.m4a", {"source": "data/play.m4a"}
    script_path = folder / "script.json"
    save(script_path, script)
    dest = folder / job["episodeId"]
    cmd = [sys.executable, str(ROOT / "audio/mix.py"), str(script_path), job["episodeId"],
           str(dest), "--mode", args.audio]
    if args.voices:
        cmd += ["--voices", str(args.voices.resolve())]
    if args.require_dialogue:
        cmd.append("--require-dialogue")
    sp.run(cmd, cwd=ROOT, check=True)
    report = read(dest.with_suffix(".json"))
    report.pop("peaks", None)
    report.pop("activity", None)
    report["mix_sources"] = {n: digest(ROOT / "audio" / n) for n in ("mix.py", "mixer.cpp")}
    return dest.with_suffix(".wav"), report


def mux(folder, pieces, sound, job, nframes, full):
    listing = folder / "join.ffconcat"
    # Explicit rational durations avoid cumulative millisecond drift, even
    # when the last chunk or a user-selected chunk size is irregular.
    lines = ["ffconcat version 1.0"]
    done = last_us = 0
    for path, count in pieces:
        done += count
        end_us = round(1_000_000 * done / job["fps"])
        lines.extend([f"file {path.name}", f"duration {(end_us - last_us) / 1_000_000:.6f}"])
        last_us = end_us
    listing.write_text("\n".join(lines) + "\n")
    target = folder / "assembled.mp4"
    cmd = FF + ["-f", "concat", "-safe", "1", "-i", str(listing), "-i", str(sound),
                "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy", "-video_track_timescale", "48000",
                "-movie_timescale", "48000", "-movflags", "+faststart"]
    if job["episodeId"] == "SUN" and full:
        cmd += ["-c:a", "copy"]
    else:
        # Each 48 Hz timeline frame is exactly 1,000 samples on the studio bus.
        # An odd-length clip at 24 fps holds the final picture for one extra tick.
        length = nframes * (48000 // job["fps"])
        first = job["start"] * 1000
        last = job["end"] * 1000
        filters = (f"aresample=48000,atrim=start_sample={first}:end_sample={last},"
                   f"asetpts=PTS-STARTPTS,apad=whole_len={length},atrim=end_sample={length}")
        cmd += ["-af", filters, "-ac", "2", "-ar", "48000", "-c:a", "aac", "-b:a", "192k"]
    sp.run(cmd + [str(target)], check=True)
    return target


def open_session(browser, html, project, eid, errors):
    page = browser.new_page(viewport={"width": 430, "height": 815}, offline=True)
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.on("console", lambda m: errors.append(m.text[:1000]) if m.type == "error" else None)
    page.goto(html.as_uri() + "?render")
    page.wait_for_function("!!window.arkies && !!window.arkies.snap", timeout=45000)
    page.evaluate("([p,e]) => window.arkies.load(p, e)", [project, eid])
    page.evaluate("() => document.fonts.ready.then(() => true)")
    if errors:
        raise RuntimeError(errors[-1])
    return page


def render(job, project, args):
    from playwright.sync_api import sync_playwright
    started = time.monotonic()
    name = job["name"]
    out = args.out.resolve()
    errors, rows, pieces = [], [], []
    reused = 0
    html = args.html.resolve()
    # Isolate browser state per job. A worker owns its Playwright thread.
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=os.environ.get("CHROME") or None,
                                     args=LAUNCH, headless=True)
        page = open_session(browser, html, project, job["episodeId"], errors)
        info = page.evaluate("() => window.arkies.info()")
        frames, holes = clip(job, info, args.allow_unassigned)
        script = None if job["episodeId"] == "SUN" else page.evaluate("() => window.arkies.script()")
        source = dict(html=digest(html), project=identity(project), driver=digest(Path(__file__)),
                      ffmpeg=sp.check_output(["ffmpeg", "-version"], text=True).splitlines()[0],
                      chromium=browser.version, chunk=args.chunk, crf=args.crf, preset=args.preset, job=job)
        signature = identity(source)
        folder = out / ".chunks" / signature
        folder.mkdir(parents=True, exist_ok=True)
        save(folder / "recipe.json", source)
        for offset in range(0, len(frames), args.chunk):
            segment = frames[offset:offset + args.chunk]
            path = folder / f"part_{offset:07d}.mp4"
            part = None if args.fresh else cached(path, segment)
            if part is None:
                part = capture(page, job, segment, path, errors, args)
            else:
                reused += len(part)
            rows.extend(part)
            pieces.append((path, len(part)))
            print(f"{name}  {len(rows)}/{len(frames)}  reused {reused}  {time.monotonic() - started:.1f}s", flush=True)
        browser.close()
    sound, mix_info = soundtrack(folder, job, script, args)
    full = job["start"] == 0 and job["end"] == info["frames"]
    movie = mux(folder, pieces, sound, job, len(frames), full)
    basename = name + ("_layout" if holes else "")
    prefix = folder / "review"
    shots = [(x["stats"] or {}).get("shotId") for x in rows]
    report = verify(movie, prefix, len(frames), job["fps"], job["width"], job["height"], shots if any(shots) else None)
    report.update(job=job, recipe=source, reused_frames=reused, audio=mix_info, unassigned=holes,
                  capture_duplicate_at=[r["frame48"] for prev, r in zip(rows, rows[1:]) if prev["jpegSha256"] == r["jpegSha256"]],
                  review_frame48=[r["frame48"] for r in rows if (r["stats"] or {}).get("warnings")],
                  elapsed_seconds=round(time.monotonic() - started, 2))
    if report["capture_duplicate_at"]:
        report["review"].append("capture_duplicate_at")
    if report["review_frame48"]:
        report["review"].append("scene warnings")
    if mix_info.get("missingTakes"):
        report["review"].append("Missing episode voice takes")
    if holes:
        report["review"].append("Unassigned layout. Do not publish.")
    save(folder / "review.qa.json", report)
    if not report["technical_pass"]:
        raise RuntimeError(f"{report['errors']}. Inspect {folder / 'review.qa.json'}")
    save(folder / "review.frames.json", rows)
    # A changed movie gets a new revision. Never overwrite another master.
    rev = 1
    while True:
        stem = basename if rev == 1 else f"{basename}.v{rev:03d}"
        delivery = out / (stem + ".mp4")
        if not delivery.exists() or digest(delivery) == report["sha256"]:
            break
        rev += 1
    for ext in (".contact.jpg", ".frames.json", ".qa.json"):
        (folder / ("review" + ext)).replace(out / (stem + ext))
    movie.replace(delivery)
    print(f"{delivery}  |  Review flags: {report['review']}", flush=True)
    return delivery


def parser():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("episode", nargs="?", help="SUN or E001 through E108")
    p.add_argument("--project", type=Path, help="JSON project exported by the editor")
    p.add_argument("--queue", type=Path, help="JSON render queue exported by the editor")
    p.add_argument("--html", type=Path, default=ROOT / "ARKIES_Studio.html")
    p.add_argument("--out", type=Path, default=Path("renders"))
    p.add_argument("--name", help="Output filename stem for a single job")
    p.add_argument("--width", type=int, default=1080)
    p.add_argument("--fps", type=int, default=48, choices=(24, 48))
    p.add_argument("--start", type=int, default=0, help="First frame, always 48 Hz")
    p.add_argument("--end", type=int, help="Exclusive last boundary, always 48 Hz")
    p.add_argument("--no-subtitles", action="store_true")
    p.add_argument("--chunk", type=int, default=96, help="Output pictures per checkpoint")
    p.add_argument("--fresh", action="store_true", help="Ignore any reusable chunks")
    p.add_argument("--crf", type=int, default=15)
    p.add_argument("--preset", choices=("veryfast", "fast", "medium", "slow"), default="fast")
    p.add_argument("--audio", choices=("auto", "master", "score", "takes"), default="auto")
    p.add_argument("--voices", type=Path)
    p.add_argument("--require-dialogue", action="store_true", help="Fail on missing episode voice takes")
    p.add_argument("--allow-unassigned", action="store_true", help="Permit explicitly named layout tests")
    p.add_argument("--workers", type=int, choices=(1, 2), default=1)
    return p


def main():
    p = parser()
    a = p.parse_args()
    if bool(a.episode) == bool(a.queue):
        p.error("Specify an episode or --queue")
    if a.chunk < 1 or not 0 <= a.crf <= 51:
        p.error("Chunk must be positive and CRF in 0–51")
    q = read(a.queue) if a.queue else {"jobs": [dict(episodeId=a.episode, name=a.name)]}
    if q.get("version", 1) != 1:
        p.error("Unsupported queue version")
    project = read(a.project) if a.project else q.get("project")
    jobs = [settings(job, a) for job in q["jobs"]]
    if not jobs or len(set(j["name"].casefold() for j in jobs)) != len(jobs):
        p.error("Supply at least one job and unique job names")
    if a.workers == 1:
        for job in jobs:
            render(job, project, a)
    else:
        with ThreadPoolExecutor(max_workers=a.workers) as executor:
            results = [executor.submit(render, j, project, a) for j in jobs]
            for result in results:
                result.result()


if __name__ == "__main__":
    main()
