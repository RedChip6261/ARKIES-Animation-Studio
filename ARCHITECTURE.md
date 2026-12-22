# Runtime and authoring map

The approved kit is stored in baseline/approved.zip. Treat it as immutable and verify the hash in qa/reference/QA_REPORT.json. The reference evidence directory also retains the manifest of the separate 1.0.0 release. Its paths are relative to that release.

| Layer | Entrypoints | Contract |
|---|---|---|
| Authoring | studio/app.js, layout.html, style.css | Local file UI, undo snapshots, localStorage and explicit JSON exports |
| Timeline | studio/project.js, projects/*.json | Half-open integer 48 Hz ranges, host-independent cut evaluation, local numeric keys |
| Canon | story/original, story/episodes.json, tools/story.py | Verbatim 30 Hz source, normalized 48 Hz editing data, selected continuity events |
| Runtime | studio/session.js, src/company.js | One shared WebGL renderer, deterministic capture, actor cache, camera, 2D Telugu text pass |
| Geometry | src/weave.js, costume.js, portrait.js, arms.js | Indexed surfaces and stable per-design topology |
| Variants | src/cast.js, groom.js, drape.js | Local palette, wearer scale, hair, wrap, thread and silhouette |
| Performance | src/rig.js, driver.js, performance.js, speech.js | Original tracks, pose solver, FK, IK, grip, expression and script-derived visemes |
| Camera and ink | src/lens.js, look.js, model.js | Perspective, original shaders, inverted hull, skeleton overlay and pose snapshot |
| Sets | src/terrace.js, places.js, landscapes.js | Seeded panorama, ground projection, 3D landmarks, contact plane and cue parameters |
| Effects | src/light.js, effects.js | Original impacts plus projected anchors, face exclusion, sword and procedural optical effects |
| Sound | audio/mix.py, mixer.cpp, voices | 1,000 stereo sample frames per tick, master or supplied line takes, ambience, score and foley |
| Rendering | tools/render_studio.py, verify_movie.py, check_tracks.py | Playwright offline, frame capture, chunk receipts, FFmpeg, decode and numeric QA |
| Contact | src/writing.js, grasp.js, drape.js | Anatomical hand frames and material contact. See docs/GRASP.md and WRITING.md |
| Optics | src/optics.js | Optional resolved colour and depth targets, edge-aware blur and highlight glow |
| Model sheets | studio/sheets.js | Same stage with isolated character and fixed cameras |
| Local worker | studio/queue.js and tools/launch_studio.py | Loopback only. A session accepts JSON jobs and returns verified media |
| Exchange | tools/blender, src/model.js | Single-cut and legacy PC2, static GLB |

## Coordinate and camera rules

Y is up. The actor faces +Z. Near is the actor's left and positive X. Far is the actor's right and negative X. Transform both contact anchors and world travel with the actor's scale. A Krishna-facing stone test uses yaw 180 degrees, the local contact center 180 ahead, world plane Z = −180 and center height 410. The right hand projects to world X = +50 at rest against the stone. Shiva uses scaled targets. His contact is blue. Krishna's dormant test never fires the strike overlay. The final glimmer follows the actor's right wrist thread.

The original SUN director call uses the legacy render path until the shot is edited. In ensemble mode each slot receives distinct geometry and rig state. The cache discards unused variants when the active pool grows. New sets are constructed on demand and disposed on set change. Camera coordinates, performance, wind, lighting and face masks evaluate from time and key data with no reliance on the previous frame.

The UI uses real-time playback and can drop frames. The export bridge exposes window.arkies.load(projectOrNull, episodeId), info(), script() and snap(frame48, options). Use the ?render query for headless capture. Never substitute a screen recording for this interface.

## Safe edits

Episode project files take precedence over the bundled sequence. A shot has start, end, actors, camera, environment, keys and visual effect controls. The playable data is projects/E001.json. tools/blocking.mjs is the authored direction generator and overwrites E001 and PERF when run. Do not regenerate it over direct edits without a backup. Keep canon and performance proposals separate. Use the source 30 Hz frame boundaries when reconciling revised dialogue. Review story/conflicts.json before changing a prop or a character's side.

For a new release copy the project first, preserve the complete prior ZIP, generate the three regression reports, run the browser check, inspect every cut and run the movie verifier. Update the state and issue files and write a fresh checksum manifest.

## Saved camera takes

tools/proof.py validates a selected two-second H.264 segment against its rendering recipe, offset, video and frame receipt before joining it to its neighbours. production/resume/edits.json records each selected segment under its original source digest. The two early retakes were made on 48 Hz frames 0–93 and 2400–2479. The replacement segments include a few frames of the following cut. Those overlap pictures were checked against the prior pass. The earlier files are retained in their original recipe folders.

tools/recover.py continues the released edit from verified segments and the frozen dialogue timing. It uses tools/render_studio.py for capture. Edit work should use an independent job. The visibility detector evaluates contrast and local detail per decoded picture. It can flag a natural transition and miss a detailed obstruction. tools/seam-audit.mjs compares only named joins. These checks supplement the original pose, codec and motion tests.
