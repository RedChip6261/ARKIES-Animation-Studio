"""Reusable resumable parallel batch renderer for full ARKIES episodes (e.g. E002 at 480p).
Splits a tick range across concurrent Playwright/Chromium SwiftShader workers,
caches each completed segment MP4 + frame JSON, muxes with procedural score audio
from audio/mix.py (or supplied voices), and runs verify_movie.py + check_tracks.py.
"""
import argparse
import base64
from concurrent.futures import ProcessPoolExecutor, as_completed
import hashlib
import json
import os
from pathlib import Path
import subprocess as sp
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parent))
from verify_movie import probe, save, verify

ROOT = Path(__file__).resolve().parents[1]
FF = ["ffmpeg", "-nostdin", "-hide_banner", "-v", "error", "-xerror", "-y", "-threads", "2"]
LAUNCH = [
    "--enable-unsafe-swiftshader",
    "--use-gl=angle",
    "--use-angle=swiftshader",
    "--autoplay-policy=no-user-gesture-required",
    "--disable-dev-shm-usage",
]


def render_seg(args):
    eid, start_f, end_f, out_dir, quality, width, height, fps, crf, preset = args
    from playwright.sync_api import sync_playwright

    html_path = (ROOT / "ARKIES_Studio.html").resolve()
    frames = list(range(start_f, end_f, 48 // fps))
    stem = f"seg_{start_f:04d}_{end_f:04d}"
    seg_mp4 = out_dir / f"{stem}.mp4"
    seg_json = out_dir / f"{stem}.json"
    part_mp4 = out_dir / f"{stem}.part.mp4"

    if seg_mp4.exists() and seg_json.exists():
        try:
            rows = json.loads(seg_json.read_text(encoding="utf-8"))
            if len(rows) == len(frames):
                return stem, len(frames), 0.0, True
        except Exception:
            pass

    t0 = time.monotonic()
    opts = dict(
        width=width,
        height=height,
        outWidth=width,
        outHeight=height,
        subtitles=True,
        quality=quality,
        format="jpeg",
    )
    cmd = FF + [
        "-filter_threads", "1",
        "-f", "image2pipe",
        "-framerate", str(fps),
        "-vcodec", "mjpeg",
        "-i", "pipe:0",
        "-an",
        "-vf", "scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p,setsar=1",
        "-colorspace", "bt709",
        "-color_trc", "bt709",
        "-color_primaries", "bt709",
        "-c:v", "libx264",
        "-bf", "0",
        "-crf", str(crf),
        "-preset", preset,
        "-threads", "2",
        "-video_track_timescale", "48000",
        "-movie_timescale", "48000",
        str(part_mp4),
    ]

    rows = []
    errors = []
    with sync_playwright() as pw:
        browser = pw.chromium.launch(
            executable_path=os.environ.get("CHROME") or None,
            args=LAUNCH,
            headless=True,
        )
        page = browser.new_page(viewport={"width": 430, "height": 815}, offline=True)
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.on("console", lambda m: errors.append(m.text[:1000]) if m.type == "error" else None)
        page.goto(html_path.as_uri() + "?render")
        page.wait_for_function("!!window.arkies && !!window.arkies.snap", timeout=60000)
        page.evaluate("([id]) => window.arkies.load(null, id)", [eid])
        page.evaluate("() => document.fonts.ready.then(() => true)")
        if errors:
            browser.close()
            raise RuntimeError(errors[-1])

        proc = sp.Popen(cmd, stdin=sp.PIPE)
        try:
            for k, f in enumerate(frames, 1):
                stats, b64 = page.evaluate("([fr,o]) => window.arkies.snap(fr,o)", [f, opts])
                if errors:
                    raise RuntimeError(errors[-1])
                raw = base64.b64decode(b64, validate=True)
                if not raw.startswith(b"\xff\xd8") or not raw.endswith(b"\xff\xd9"):
                    raise RuntimeError(f"Invalid JPEG at tick {f}")
                proc.stdin.write(raw)
                rows.append(dict(frame48=f, jpegSha256=hashlib.sha256(raw).hexdigest(), stats=stats))
                if k % 50 == 0 or k == len(frames):
                    print(f"[{stem}] {k}/{len(frames)} frames ({time.monotonic()-t0:.1f}s)", flush=True)
            proc.stdin.close()
            if proc.wait():
                raise RuntimeError(f"FFmpeg failed on {stem}")
        except BaseException:
            if proc.poll() is None:
                proc.kill()
            proc.wait()
            part_mp4.unlink(missing_ok=True)
            browser.close()
            raise
        browser.close()

    stream = probe(part_mp4, "-show_entries", "stream=nb_frames,width,height")["streams"][0]
    if (int(stream["nb_frames"]), stream["width"], stream["height"]) != (len(frames), width, height):
        raise RuntimeError(f"Segment {stem} mismatch: {stream}")
    part_mp4.replace(seg_mp4)
    save(seg_json, rows)
    return stem, len(frames), time.monotonic() - t0, False


def build_audio(eid, seg_dir):
    from playwright.sync_api import sync_playwright
    wav = seg_dir / f"{eid}.wav"
    if wav.exists():
        return wav
    html_path = (ROOT / "ARKIES_Studio.html").resolve()
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path=os.environ.get("CHROME") or None, args=LAUNCH, headless=True)
        p = b.new_page(viewport={"width": 430, "height": 815}, offline=True)
        p.goto(html_path.as_uri() + "?render")
        p.wait_for_function("!!window.arkies && !!window.arkies.script", timeout=45000)
        p.evaluate("([id]) => window.arkies.load(null, id)", [eid])
        script = p.evaluate("() => window.arkies.script()")
        b.close()
    script_path = seg_dir / "script.json"
    save(script_path, script)
    dest = seg_dir / eid
    sp.run([sys.executable, str(ROOT / "audio/mix.py"), str(script_path), eid, str(dest), "--mode", "score"],
           cwd=ROOT, check=True)
    return wav


def assemble(eid, seg_dir, name, quality, width, height, fps, crf, preset):
    segs = sorted(seg_dir.glob("seg_*.mp4"))
    if not segs:
        raise RuntimeError("No segments found")
    listing = seg_dir / "concat.ffconcat"
    lines = ["ffconcat version 1.0"]
    all_rows = []
    done = last_us = 0
    for mp4 in segs:
        rows = json.loads(mp4.with_suffix(".json").read_text(encoding="utf-8"))
        all_rows.extend(rows)
        done += len(rows)
        end_us = round(1_000_000 * done / fps)
        lines.extend([f"file {mp4.name}", f"duration {(end_us - last_us) / 1_000_000:.6f}"])
        last_us = end_us
    listing.write_text("\n".join(lines) + "\n")

    wav = build_audio(eid, seg_dir)
    delivery = seg_dir.parent / f"{name}.mp4"
    length = len(all_rows) * (48000 // fps)
    cmd = FF + [
        "-f", "concat", "-safe", "1", "-i", str(listing),
        "-i", str(wav),
        "-map", "0:v:0", "-map", "1:a:0",
        "-c:v", "copy",
        "-af", f"aresample=48000,apad=whole_len={length},atrim=end_sample={length}",
        "-ac", "2", "-ar", "48000", "-c:a", "aac", "-b:a", "128k",
        "-video_track_timescale", "48000", "-movie_timescale", "48000",
        "-movflags", "+faststart",
        str(delivery),
    ]
    sp.run(cmd, check=True)

    prefix = seg_dir.parent / name
    shots = [(x["stats"] or {}).get("shotId") for x in all_rows]
    report = verify(delivery, prefix, len(all_rows), fps, width, height, shots if any(shots) else None)
    report.update(
        episodeId=eid,
        qualityLevel=quality,
        outputResolution=f"{width}x{height}",
        audioMode="procedural score + ambience + foley (no recorded Telugu voice takes for E002 yet)",
        crf=crf,
        preset=preset,
        capture_duplicate_at=[r["frame48"] for prev, r in zip(all_rows, all_rows[1:]) if prev["jpegSha256"] == r["jpegSha256"]],
    )
    save(seg_dir.parent / f"{name}.frames.json", all_rows)
    save(seg_dir.parent / f"{name}.qa.json", report)
    sp.run([sys.executable, str(ROOT / "tools/check_tracks.py"), str(seg_dir.parent / f"{name}.frames.json")], check=True)
    print(f"\nASSEMBLED: {delivery}  frames={len(all_rows)}  technical_pass={report['technical_pass']}  review={report['review']}", flush=True)
    if not report["technical_pass"]:
        sys.exit(1)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("episode")
    p.add_argument("--start", type=int, default=0)
    p.add_argument("--end", type=int, default=7200)
    p.add_argument("--workers", type=int, default=3)
    p.add_argument("--quality", type=int, default=1)
    p.add_argument("--width", type=int, default=480)
    p.add_argument("--height", type=int, default=854)
    p.add_argument("--fps", type=int, default=24)
    p.add_argument("--crf", type=int, default=22)
    p.add_argument("--preset", default="veryfast")
    p.add_argument("--out", type=Path, default=ROOT / "renders/e002")
    p.add_argument("--name", default="E002_TheBlackThread_480p")
    p.add_argument("--assemble", action="store_true")
    args = p.parse_args()

    seg_dir = args.out.resolve() / f".segs_{args.name}"
    seg_dir.mkdir(parents=True, exist_ok=True)
    if args.assemble:
        assemble(args.episode, seg_dir, args.name, args.quality, args.width, args.height, args.fps, args.crf, args.preset)
        return

    span = args.end - args.start
    step = (span // args.workers)
    if step % 2:
        step += 1
    jobs = []
    cur = args.start
    for i in range(args.workers):
        nxt = args.end if i == args.workers - 1 else min(args.end, cur + step)
        if nxt > cur:
            jobs.append((args.episode, cur, nxt, seg_dir, args.quality, args.width, args.height, args.fps, args.crf, args.preset))
        cur = nxt

    t0 = time.monotonic()
    with ProcessPoolExecutor(max_workers=len(jobs)) as ex:
        futs = [ex.submit(render_seg, j) for j in jobs]
        for fut in as_completed(futs):
            stem, cnt, dt, skipped = fut.result()
            print(f"{'SKIP' if skipped else 'DONE'} {stem}: {cnt} frames ({dt:.1f}s)", flush=True)
    print(f"Batch {args.start}..{args.end} finished in {time.monotonic()-t0:.1f}s", flush=True)


if __name__ == "__main__":
    main()
