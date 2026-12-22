# Offline rendering and review

Work from the extracted studio folder. The editor provides the project or queue as JSON. Chromium draws each requested frame using the same embedded Three.js code, and Python streams the resulting JPEGs to FFmpeg. The HTML runs in a browser. H.264 encoding runs in a local terminal.

## Install once

Use Python 3.10 or newer, FFmpeg with libx264 and AAC, FFprobe, a C++17 compiler for episode audio, and Chromium with WebGL 2 and SwiftShader. The included HTML requires no Node build for rendering. For a Debian or Gemini Spark CPU workspace, first check which tools are already present.

```sh
python3 --version
ffmpeg -version
ffprobe -version
c++ --version
python3 -m venv .venv
. .venv/bin/activate
python3 -m pip install playwright
python3 -m playwright install chromium
```

The final two commands require a network connection or a prepared local cache. If Playwright and Chromium already work, skip the installation. A Linux host may need system libraries for Chromium, typically installed by the host administrator. On macOS, use a Chromium build for your processor. The editor and renderer use local files after installation. For an existing compatible browser set `CHROME` to the absolute executable path in the current shell. A browser executable that cannot start in its own host or lacks WebGL 2 cannot render the project.

## Render a shot

```sh
python3 tools/render_studio.py SUN --width 270 --fps 24 --start 360 --end 408 --name strike_review --chunk 12
python3 tools/render_studio.py PERF --width 540 --fps 24 --name cast_review
python3 tools/render_studio.py E001 --project my_project.json --start 0 --end 240 --width 540 --fps 24 --name opening
python3 tools/render_studio.py E001 --project my_project.json --width 1080 --fps 48 --require-dialogue --name episode_001
```

The final two examples assume that you exported your edited project as `my_project.json`. Omit `--project` to render built-in direction. SUN is the character benchmark. For exact original benchmark reproduction use the untouched kit and its own `sh render.sh full`. The studio encoder uses independent video chunks, so its byte stream can differ. PERF is the separate character study.

- All ranges use integer ticks at 48 Hz. Include the start and exclude the end. Empty or omitted end means the episode boundary. Frame 0 is the first sample. A 150-second episode has 7,200 timeline ticks.
- At 24 fps the renderer samples every other tick starting exactly at the requested start, including an odd start. A span of 27 ticks produces 14 pictures. For odd spans, the last picture has one additional tick of screen time and audio is padded by 1,000 silent samples per channel. Choose an even span to preserve exact duration.
- Width must be positive and even. Height rounds to the closest even value at 9:16. Use 270, 540, 720 or 1080 for exact portrait proportions. The default is 1080 × 1920 at 48 fps, CRF 15, preset fast. Other options include `--crf 17`, `--preset veryfast`, `--no-subtitles` and `--out my_renders`.
- An unassigned shot blocks only overlapping render ranges. To inspect an incomplete layout use `--allow-unassigned`. Affected output names gain the suffix `_layout`. The presence of a script alone does not indicate that direction, acting and voices are complete.

## Batch queue

```sh
python3 tools/render_studio.py --queue queue.json --out renders
```

The queue embeds an exported project as a JSON object. Use null to select built-in direction. An explicit `--project` replaces the embedded project for the run. Each job has a unique filename stem. Job settings override command-line defaults for width, fps, start, end and subtitles. This minimal example renders two short benchmark sections.

```json
{
  "version": 1,
  "project": null,
  "jobs": [
    {"episodeId":"SUN","name":"walk","width":540,"fps":24,"start":0,"end":96,"subtitles":false},
    {"episodeId":"SUN","name":"leap","width":540,"fps":24,"start":220,"end":324,"subtitles":false}
  ]
}
```

Use the default one worker on a constrained CPU. Two independent jobs can run with `--workers 2`, which also starts two browsers and raises memory pressure. Avoid running the same job twice against the same output directory concurrently.

## Resume and versioning

FFmpeg receives one picture at a time. Each completed chunk has a silent H.264 MP4 and a checksummed frame manifest in `renders/.chunks/`. The default chunk is 96 output pictures. On a short or interruptible session choose `--chunk 24` at the start. Smaller chunks can increase file size. An interrupted chunk is re-rendered on restart.

Rerun the same command with the same project, HTML, browser, driver, FFmpeg build and options. The renderer checks the expected sample indices and each MP4 checksum before reuse. Keep the hidden chunk directory when moving a job to another machine. A different fingerprint creates a separate cache. Use `--fresh` to recapture frames. Audio is rebuilt or selected again at mux time. If the output MP4 bytes change, the next file gains a revision such as `.v002.mp4`. Identical media reuses its name and refreshes the reports.

## Sound

SUN uses the supplied AAC file. Other jobs invoke the local audio mixer with the normalized, edited episode. Automatic mode checks the full master against the episode clock, speakers, words and cue times. A visual change alone keeps a matching master available. A dialogue change can switch the mixer to recorded takes or instrumental audio. Inspect the reported mode and missing take list. Use `--require-dialogue` for a production voice check. That check applies to the full script even when rendering a short range.

Select `--audio auto`, `--audio master`, `--audio takes` or `--audio score`. Use `--voices DIRECTORY` for recordings. Episode 1 takes follow the naming pattern `E001_01.wav`, `E001_02.wav` in dialogue order. The render contains AAC stereo at 48 kHz. Captions are drawn in the studio and burned into the image unless disabled. The mixer also writes full-episode caption files into the job cache.

## Review the delivered movie

Each render produces the MP4, a contact sheet, a frame log and a QA report. An encode or delivery-format failure stops publication and leaves the cache for inspection. Review flags are advisory. Open the sheet and play the movie before acceptance.

```sh
python3 tools/check_tracks.py renders/cast_review.frames.json
python3 tools/verify_movie.py renders/cast_review.mp4 --fps 24 --width 540 --prefix renders/independent
python3 tests/test_pipeline.py
```

The independent checker decodes the video and audio, checks picture count, display timestamps, stream lengths, codecs, dimensions and MP4 fast start. It hashes every decoded YUV picture. The near-freeze detector compares neighboring 54 × 96 luma grids, with a mean change under 0.12 for at least half a second. It also marks large brightness changes and frames with little contrast. Intentional holds and hard cuts can trigger these indicators.

The separate track checker measures adjacent samples within the same shot and skips cuts. It reports peak movement of the camera, head, root and limbs along with world-space XZ ankle drift when both samples have a flat-foot marker. These tests use pattern units per 48 Hz tick and degrees per tick. The original SUN viewer has its own geometry audit and may omit per-actor coordinates from the studio log. A log with zero pose samples cannot establish movement quality. Review hands, contacts, shadows, clothing penetration, foot roll, voices, lip timing and Telugu readability visually and by ear.

Frame numbers under `contact_frames`, `duplicate_at` and the decoded luma checks count output pictures from zero. Fields labelled `frame48` use global project time. Convert a picture index to the project tick with `start + index * (48 / fps)`.

## Recover a review range during capture

The proof utility reads finished MP4 chunks and their receipts while a long render continues. Give it the specific subdirectory containing recipe.json. It verifies the recipe key, the project fingerprint, the MP4 hashes and the exact source-frame sequence. Use the same source release, audio and project as the render. It needs Node for bundled episode data and uses the same Python, C++ and FFmpeg tools as the renderer. First and stop are output picture numbers. Boundaries must fall on the capture chunks, except for the end of the render. Use a fresh destination without an extension.

    python3 tools/proof.py renders/.chunks/JOB_HASH proofs/first_minute --stop 1440

The example assumes a 24 fps capture with chunks of 48 frames. To resume the full job rerun its original command. The output of this utility is a separate review range.
