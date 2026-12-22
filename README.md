# ARKIES Animation Studio 1.2.0

**Adrishya Agni • అదృశ్య అగ్ని**

Open **ARKIES_Studio.html** in a browser with WebGL 2. The complete viewer/editor bundle includes the code, scripts, fonts, Krishna performance and Episode 1 playback mix. It does not fetch remote resources. Use a full browser if a file preview blocks JavaScript. Use **Krishna_360.html** to inspect the untouched approved performance. Both files work independently.

## Start here

For a local render queue with live progress run `python3 tools/launch_studio.py` after installing the dependencies in [RENDERING.md](docs/RENDERING.md). [LOCAL.md](docs/LOCAL.md) covers job submission, retry and downloads. The standalone HTML works without the launcher and can export queue JSON. For a clean copy run `python3 tools/verify_release.py` before regenerating evidence.

Under **Models**, choose a character and select **Render sheet**. The sheet uses a fixed full-body framing, twelve acting expressions, four Telugu shapes and eight hand poses. **Save sheet** writes a JPEG. For an edited actor use **Cast → Model sheet**. Model sheets render on demand and can be cancelled by closing the panel. Other script roles have references only.

Under **Camera**, first choose an authored framing mode. Defocus sets the blur radius at a 960-pixel image height. Focus offset moves the focal plane relative to the camera target. Roll, focus, blur and Light & FX → Bloom can be keyframed. The original director shot uses the approved native pass until edited.

## First session

1. Open *Character study* and play the five cuts. Drag to orbit and pinch or scroll to zoom. Reset the view or apply it from Camera. Rig shows the selected actor's joint positions.
2. Select *001 · Nirbala* to load 150 seconds of draft direction and the archived Telugu mix. On a phone use the top-left menu to change sequences and the lower Inspector button to edit a shot. Scrub the waveform. The timecode uses minutes, seconds and frames at 48 Hz.
3. Pick a cut. Under Cast choose a motion, expression, hand pose or costume colour. Under Pose use anatomical left or right wrist and ankle targets. The solver limits unreachable positions. Check the QA panel. The studio uses Sunforge pattern units.
4. Click a numeric parameter name or select a path in Curves. Add a key, move the playhead, change the value and add another. Parameters with existing keys record a value at the playhead. Linear, smooth and hold control the outgoing segment. Zoom the timeline to the active shot to edit short curves. Split preserves the motion clock and samples the curves at the split. Recheck tangents there.
5. Use Dialogue for Telugu lines and timings. The override field changes captions independently of the voice. Edited lines or timings need new recordings. Audio cues are mixed during CPU export. See audio/recording.csv for the recording plan.
6. Save downloads an editable project JSON. The title opens the project manager with import, local versions and episode export. Browser storage availability varies for local files. Keep JSON exports with the source, especially before changing devices. Project JSON contains edits to the bundled data. Keep this matching editor version with it.
7. Render exports a still or a queue file for the Python renderer. Queue a shot, a range or multiple sequences. The CC switch is captured per job. The browser's manual orbit and rig overlay are inspection aids. Apply the orbit before queuing to use it as the shot camera.
8. For E002–E108, select a script beat, choose the intended set and add the correct actors or explicitly mark an empty establishing shot. Split beats and author direction as needed. The renderer checks for unassigned ranges.

Space plays or pauses. Left and right step frames. K adds a key. Use Ctrl or Command with Z, Shift Z and S for undo, redo and export. Escape leaves focus mode.

## Offline CPU render

Run these commands in the extracted folder. Install Python, Playwright, Chromium, FFmpeg, FFprobe and a C++17 compiler once. Set CHROME to a working Chromium executable if Playwright has no browser installed. No paid service or cloud login is required.

    python3 tools/render_studio.py PERF --fps 24 --width 540 --chunk 48
    python3 tools/render_studio.py E001 --fps 24 --width 360 --start 746 --end 1466 --chunk 40 --require-dialogue
    python3 tools/render_studio.py --queue queue.json
    python3 tools/render_studio.py E001 --fps 48 --width 1080 --require-dialogue

The last command renders the current 54-cut workprint at delivery settings. Review the workprint before publishing. Capture runs at a fixed timestep independent of preview playback. Reissue an identical job to resume. See docs/RENDERING.md for dependency setup, Gemini Spark, physical Mac guidance, two-core operation and QA. Use one worker on a constrained CPU. The 24 fps option samples every second timeline frame. A 150-second film has 3,600 or 7,200 output pictures.

## Build and test the source

Node 22.12+ with ESM JSON import attributes is recommended. This build ran on Node 24. A fresh dependency install needs network access or a populated npm cache. The rendered HTML and PC2 export do not need npm installation.

    npm ci
    npm run studio
    npm test
    python3 -m unittest discover -s tests -v
    python3 tools/story.py
    node tools/character_test.mjs
    node tools/performance-audit.mjs
    node tools/contact-audit.mjs
    node tools/episode-motion-audit.mjs
    node tools/writing-audit.mjs
    node tools/grasp-audit.mjs
    python3 tools/studio_ui_test.py
    python3 tools/queue_ui_test.py
    python3 tools/sheet_test.py krishna
    python3 tools/blender/test_shot.py
    python3 tools/review_shots.py E001

Run generating commands in a working copy. They update their own reports. Preserve the checkpoint. Use npm run studio for this editor. The legacy npm run build rewrites the standalone old viewer from the branch. Use the approved archive for exact reproduction. The root package name reflects its Sunforge origin.

## Blender

The QA panel exports a single vertex-coloured GLB pose for the visible cast. The ensemble exporter bakes an assigned cut. See [BLENDER.md](docs/BLENDER.md) for the editable-project workflow. The legacy PC2 generator bakes the original 604-frame Krishna performance. The cache is approximately 318 MiB and uses the included scene template. A fresh scene can be rebuilt using tools/blender/open_cache.py. Run in a fresh copy outside an open unsaved Blender session.

    node tools/blender/cache.mjs
    blender -b blender/Krishna.blend --python-exit-code 80 -P tools/blender/verify.py

Keep Krishna.pc2 alongside Krishna.blend. Blender uses a geometry cache and camera. The WebGL ink passes, environments and effects live in the original shader path. Read SUNFORGE.md for the legacy controls and format details. Current limits are in KNOWN_ISSUES.md.

## Rights and credits

Three.js r180, Manrope and Noto Sans Telugu licenses are bundled under vendor and audio/fonts. The scripts, references and recovered mix are existing private project material. Retain the attached licenses when moving the project. The voice recording manifest is a production aid. It makes no claim about redistribution rights.

## Continue Episode 1 from the saved pictures

[Recovery and review](production/README.md) gives offline commands to reassemble the first minute or resume the 150-second direction. Use the exported project and normal renderer after changing the edit.

    python3 tools/recover.py --check
    python3 tools/recover.py --proof --out renders/Nirbala_opening
    python3 tools/recover.py --out renders/Nirbala_150s

Open qa/layout/E001_contact.jpg for the 54-shot layout. See qa/episode/verification.json for the actual extent of the validated workprint. The two-screen camera comparison is in qa/episode/Camera_review.mp4.
