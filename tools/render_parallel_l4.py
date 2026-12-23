"""Resumable deterministic Level 4 (1080x1920 @ 1.5x SSAA) renderer for BENCH15.
Each invocation renders a bounded tick range in a single persistent Chromium instance
(avoiding redundant shader compile overhead and staying cleanly inside command timeouts),
captures lossless PNG intermediates (1620x2880 -> 1080x1920), encodes H.264 yuv420p
CRF 17 preset slow, and --assemble joins all chunks with real Telugu AAC 48 kHz 192 kbps.
"""
import argparse
import base64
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


def render_batch(start_f, end_f, out_dir, quality=4, crf=17, preset="slow", width=1080, height=1920, fps=24):
    from playwright.sync_api import sync_playwright

    html_path = (ROOT / "ARKIES_Studio.html").resolve()
    frames = list(range(start_f, end_f, 48 // fps))
    stem = f"seg_{start_f:04d}_{end_f:04d}"
    seg_mp4 = out_dir / f"{stem}.mp4"
    seg_json = out_dir / f"{stem}.json"
    part_mp4 = out_dir / f"{stem}.part.mp4"

    if seg_mp4.exists() and seg_json.exists():
        rows = json.loads(seg_json.read_text(encoding="utf-8"))
        if len(rows) == len(frames):
            print(f"SKIP cached {stem} ({len(frames)} frames)", flush=True)
            return

    t0 = time.monotonic()
    opts = dict(
        width=width,
        height=height,
        outWidth=width,
        outHeight=height,
        subtitles=True,
        quality=quality,
        format="png",
    )
    cmd = FF + [
        "-filter_threads", "1",
        "-f", "image2pipe",
        "-framerate", str(fps),
        "-vcodec", "png",
        "-i", "pipe:0",
        "-an",
        "-vf", "scale=out_color_matrix=bt709,format=yuv420p,setsar=1",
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
        page.evaluate("window.arkies.load(null, 'BENCH15')")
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
                if not raw.startswith(b"\x89PNG\r\n\x1a\n"):
                    raise RuntimeError(f"Invalid PNG at tick {f}")
                proc.stdin.write(raw)
                rows.append(dict(frame48=f, jpegSha256=hashlib.sha256(raw).hexdigest(), stats=stats))
                if k % 15 == 0 or k == len(frames):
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
    print(f"DONE {stem}: {len(frames)} frames in {time.monotonic()-t0:.1f}s", flush=True)


def assemble(out_dir, name, quality=4, crf=17, preset="slow", width=1080, height=1920, fps=24):
    segs = sorted(out_dir.glob("seg_*.mp4"))
    if not segs:
        raise RuntimeError("No segments found to assemble")
    listing = out_dir / "concat.ffconcat"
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

    delivery = out_dir.parent / f"{name}.mp4"
    sound = ROOT / "audio/voices/BENCH15.m4a"
    cmd = FF + [
        "-f", "concat", "-safe", "1", "-i", str(listing),
        "-i", str(sound),
        "-map", "0:v:0", "-map", "1:a:0",
        "-c:v", "copy", "-c:a", "copy",
        "-video_track_timescale", "48000", "-movie_timescale", "48000",
        "-movflags", "+faststart",
        str(delivery),
    ]
    sp.run(cmd, check=True)

    prefix = out_dir.parent / name
    shots = [(x["stats"] or {}).get("shotId") for x in all_rows]
    report = verify(delivery, prefix, len(all_rows), fps, width, height, shots if any(shots) else None)
    report.update(
        qualityLevel=quality,
        internalResolution="1620x2880",
        outputResolution=f"{width}x{height}",
        supersample=1.5,
        intermediateFormat="png (lossless)",
        crf=crf,
        preset=preset,
        audioSource="audio/voices/BENCH15.m4a",
        capture_duplicate_at=[r["frame48"] for prev, r in zip(all_rows, all_rows[1:]) if prev["jpegSha256"] == r["jpegSha256"]],
    )
    save(out_dir.parent / f"{name}.frames.json", all_rows)
    save(out_dir.parent / f"{name}.qa.json", report)
    sp.run([sys.executable, str(ROOT / "tools/check_tracks.py"), str(out_dir.parent / f"{name}.frames.json")], check=True)
    print(f"\nASSEMBLED: {delivery}  frames={len(all_rows)}  technical_pass={report['technical_pass']}  review={report['review']}", flush=True)
    if not report["technical_pass"]:
        sys.exit(1)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--start", type=int, default=0)
    p.add_argument("--end", type=int, default=720)
    p.add_argument("--assemble", action="store_true")
    p.add_argument("--quality", type=int, default=4)
    p.add_argument("--crf", type=int, default=17)
    p.add_argument("--preset", default="slow")
    p.add_argument("--out", type=Path, default=ROOT / "renders/bench")
    p.add_argument("--name", default="BENCH15_Cinematic_L4")
    args = p.parse_args()

    seg_dir = args.out.resolve() / f".segs_{args.name}"
    seg_dir.mkdir(parents=True, exist_ok=True)
    if args.assemble:
        assemble(seg_dir, args.name, args.quality, args.crf, args.preset)
    else:
        render_batch(args.start, args.end, seg_dir, args.quality, args.crf, args.preset)


if __name__ == "__main__":
    main()
