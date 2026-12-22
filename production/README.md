# Nirbala • Episode 001

## Watch the current edit

Open **ARKIES_Studio.html** at the project root, choose **001** and play. The timeline contains 54 directed cuts at 48 ticks per second. Device speed affects real-time playback. The offline review encode uses every other tick at 360 × 640. The delivery target remains 1080 × 1920.

The archived Telugu recording plays as one synchronized mix. E001.srt and E001.ass cover all 21 dialogue cues on the 150-second timeline. The review movie has captions burned in. Word timing and mouth shapes are estimates. The shot order and dialogue come from the recovered Episode 1 screenplay. Blocking, camera paths and additional hand performances are editorial choices. No new episode dialogue was generated.

## Rebuild the delivered minute

Run in the extracted project root. Keep the original ZIP. Check the archive before modifying anything.

    python3 tools/verify_release.py
    python3 tools/recover.py --check
    python3 tools/recover.py --proof --out renders/Nirbala_opening

This assembles 1,440 pictures with fresh sound and generates timing, track and visibility reports plus a contact sheet. It uses the cached encoded picture streams without running WebGL. FFmpeg, FFprobe, Python and the audio dependencies from docs/RENDERING.md are needed. Use a new output stem for subsequent runs.

## Resume the full workprint

    python3 tools/recover.py --out renders/Nirbala_150s

The command validates the recorded shot choices, uses the released editor for remaining poses, then assembles the movie. It reads and writes production/resume/.chunks inside the extracted folder. Keep hidden directories when moving a working copy. A hard interruption loses at most the incomplete two-second part. Resume by repeating the command with a fresh output stem if final review files were already created.

The resumed picture stream requires the recorded Chromium and FFmpeg versions so a change of encoder or rasterizer cannot silently contaminate a take. See production/resume/edits.json and the referenced recipe files. Set CHROME to the matching browser executable if needed. Different machines can rebuild the whole revised edit with their own tools.

    python3 tools/render_studio.py E001 --width 360 --fps 24 --chunk 48 --name Nirbala_fresh --require-dialogue

To render a changed shot, save the project in the editor and use the exported JSON with --project in the regular renderer. Select --start and --end in 48 Hz ticks. Do not overwrite the approved source or the review cache.

## Editorial decisions

Each source folder is identified by its original rendering recipe. The edit list identifies every reused two-second part by original source, video digest and frame-log digest. Frames outside those parts are rendered with the current studio. The opening angle starts below the canopy. The foot-level tracking shot now runs on the near side of the two pupils. The storyboard contact sheet uses a mix of earlier layout frames and later retakes. The shot-level records identify their samples.

The two earlier frozen capture pages are stored for provenance. E001_capture.html represents the corrected opening pass and E001_initial.html represents the first direction pass. Use the main editor for work. The comparison under qa/episode/Camera_review.mp4 is silent and shows the two affected shot ranges at 24 fps side by side. The older 15-second movie is retained as a historical check. It predates these fixes.

## Measured throughput

The original 1,440-picture pass took 361 seconds through capture. On a later, heavily contended run, 192 additional pictures took 1,685.6 seconds after cache verification. Rendering the camera retakes and assembling audio are separate. See qa/throughput.json for per-part wall times. Use short, timed tests on the target device before reserving production time.

## Review gates

- In qa/episode/ inspect the contact image, frame and audio reports and the two-camera comparison. A technical pass concerns file integrity. Directorial approval is separate.
- Run `python3 tools/check_visibility.py renders/Nirbala_150s.mp4` for any independently rendered take. It flags sustained losses of contrast and detail. Review wipes manually. Detailed foreground objects can escape this check.
- Run `node tools/seam-audit.mjs projects/E001.json qa/E001-joins.json` for the selected continuity checks. They compare eleven actor anchors or wrists, including the final walk. They do not measure general crowd movement or all camera angles.
- Review the teacher’s register stroke, Krishna’s grip on Shiva’s hem, Shiva’s dust wipe, the gate and the wrist pulse at normal and quarter speed. Verify Telugu sync by ear with a fluent reviewer.
- Keep the master on hold until the cast, action and sound are accepted.
