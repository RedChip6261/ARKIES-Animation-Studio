# ARKIES • Krishna / Sunforge

**Adrishya Agni — character motion study.** This is a working one-character Three.js module and a 12.583-second performance, not a full episode or a 108-episode studio. The supplied MP4 guided the full-body coverage, orbit, action beats and restrained cel look. It did not contain an extractable rig. This is an original procedural reconstruction, not the exact reference mesh, animation curves or clothing.

## Review on a phone or desktop

Open **Krishna_360.html** in a WebGL 2 browser. It contains Three.js, the skin and cloth generators, controls, timing and sound. No server, login or internet connection is needed for playback. File preview panes may block scripts. Download the HTML and open it in the browser itself. If local HTML is restricted, use the rendered MP4 or serve this folder locally on your own computer.

- **Play** the walk, sprint, leap and four fire strikes. Tap an action to jump to its start. In a paused shot, step with the previous/next frame buttons. The speed cycles through 1×, 0.5× and 0.25×.
- **Orbit:** drag horizontally or vertically. Pinch or use the mouse wheel to zoom. Choose **Director** to restore the moving camera.
- **Face / Hand:** follow the head or the positive-X / anatomical left wrist. Drag for a new angle. **Rig** shows the actual 47 sampled 3D transforms, including three frames per digit. **Effects** suppresses the screen grade, sparks and punch flashes when switched off.
- **Pose .glb:** save a static mesh with normals and vertex colour at the current frame. A sample is in samples/Krishna_F001.glb. The GLB is a single pose, not a weighted armature or a movie. A separate renderer will light it differently.
- Interactive playback follows the clock and may skip intermediate frames on a slow device. The offline render samples every frame. The live loop restarts at the first walking pose; the end of the fight is not a matching loop pose.

## Character and rig

The original indigo-and-gold vest, dark bracers, ivory draped trousers, maroon hems, red-orange waist tie, bare feet and loose topknot replace the modern outfit in the supplied motion reference. The motion uses the project's earlier 48 Hz body timing, not its 2D character surfaces. The new stage constructs 45,915 position vertices from code with object-space facial features, sculpted locks, pose-driven limb cross sections and separate finger curves. It is **not** an image puppet. Most surfaces are procedural; this is not a single welded, weight-painted mesh. Three.js samples the motion, solves the spatial pose and displays the model using an ink hull and custom cel shader.

| Files | Edit here |
| --- | --- |
| data/motion.json · src/rig.js | 32 local motion tracks and direction cues; times are sample / 48. The first layer is the performance guide, not the final 3D body. |
| src/driver.js | Spatial bone hierarchy, hip and chest counter-rotation, stance lanes, heel and toe roll, IK leg lengths and reach. The pose solver supplies both render geometry and inspection controls. |
| src/weave.js | Fixed-topology indexed grid builder, ring profiles, elliptical sweeps, colour constants and transforms. |
| src/portrait.js | Jaw and cheek profile, brows, eyelids, iris and mouth geometry, hair silhouette and bun. |
| src/costume.js · src/arms.js | Continuous sleeves of skin across elbows, bracers, hand and thumb curl, calf taper, toes, vest, waist, blended fabric inseam and trailing ties. |
| src/look.js · src/lens.js | Banded lighting, rim, line pass, perspective projection and camera knots. |
| src/terrace.js · src/light.js | Procedurally drawn distant mountain and temple panorama, patterned ground, shadow projection, punch highlights and face exclusion. The distant panorama is not an explorable 3D city. |
| src/main.js · src/model.js | Viewer, playback, pose GLB and rig overlay. |
| tools/sound.cpp | Procedural stereo foley and score. No spoken dialogue or captions in this visual study. |

Rig space is Y-up, forward +Z. One design unit is converted to 0.003 m for interchange, a scale choice rather than a canonical character height. The reference tracks contain 605 samples including a terminal endpoint. Render frames are 0–603 at 48 Hz. Locations are relative to the travelling hero; the ground offsets with travel. The costume uses analytic motion, not a full physical cloth simulation.

## Use the animated geometry in Blender

The PC2 generator needs only **Node.js 22.12+** (tested on Node 24). It uses the included Three.js modules directly, with no npm install or network. From this unzipped folder:

    node tools/blender/cache.mjs

Open **blender/Krishna.blend** after the command finishes. Keep **Krishna.pc2** beside it. The generated cache is about 318 MiB, produced locally rather than shipped in the download. The bundled scene template includes the shot camera, lights, vertex palette, region groups and optional joint marker paths. In Blender, use frames 1–604 at 48 fps. The geometry is baked in place with a tracking camera. The Blender scene is for inspection and relighting, not a pixel match for the Three.js sky, ink and VFX. The markers are references, not editable skin weights. For motion changes, edit the JS driver and regenerate.

If changing topology, materials or camera timing, use a **fresh copy** of the project and rebuild the template after generating the cache:

    blender -b --factory-startup --python-exit-code 80 -P tools/blender/open_cache.py
    blender -b blender/Krishna.blend --python-exit-code 80 -P tools/blender/verify.py

These commands write the generated scene in the blender subdirectory. The authoring script clears the scene in its own Blender process. Do not run it on unsaved work. The cache generator replaces generated motion data but does not overwrite an existing .blend. Tested with Blender 4.3.2.

## Rebuild or render on CPU

**No install is needed for the prebuilt HTML.** To change JS or the UI, use Node and run these from the extracted directory. A first-time dependency installation requires an internet connection or a populated local package cache:

    npm ci
    npm run build
    node tools/audit.mjs
    node tools/validate_glb.mjs

For video capture install Python 3, Playwright with a WebGL 2-capable Chromium, FFmpeg and FFprobe (libx264 and AAC). The driver requests ANGLE SwiftShader for CPU rendering. A compatible local Chromium path can be supplied through the CHROME environment variable. Headless Chrome support and installed packages on third-party hosts vary.

    python3 -m pip install playwright
    python3 -m playwright install chromium
    sh render.sh quick
    sh render.sh full

The first command of the two render modes gives a 540×960 / 24 fps review. The second captures 604 frames at 1080×1920 / 48 fps and creates Krishna_Sunforge_3D.mp4. Use 'sh render.sh clean' for a separate full render with the punch and particle overlays off. Each render makes individual high-quality JPEG intermediates, then H.264 video, a separate AAC mux with fast start and a decode check. Render in a copy to avoid overwriting existing files. Save room for intermediate frames.

The original synthesized project soundtrack is included. To regenerate it after editing the C++ (g++ and libmp3lame required), run 'sh tools/sound.sh', then 'npm run build'. Audio cues use the 24 Hz source time base, so the four strikes fall at output frames 379, 430, 533 and 584.

## Review and scope

- **qa/Krishna_Model_Check.jpg** — one frame from four directions and three close views, drawn by the same model. Regenerate with 'sh tools/sheet.sh'.
- **qa/MotionReview.jpg** — sixteen samples decoded from the final film.
- **qa/geometry.json** and **qa/poses.csv** — screen margins, limb-length errors, knee pole direction and approximate hand clearance. The smallest projected margin in the director shot was 80.6 px, before line expansion and VFX. Planted ankle drift in the horizontal plane was below 0.00018 pattern units over 615 consecutive flat-foot sample pairs. This excludes moving roll and flight phases and is not a claim of zero skin sliding.
- **qa/encoding.json**, **qa/poseValidation.json**, **qa/blender.txt** — FFprobe metadata, glTF validation of the sample static pose and the Blender cache reload check. The final MP4 decoded to null with FFmpeg -xerror without an error.
- Chromium WebGL 2 / software rendering was exercised on Linux with desktop and phone-size browser viewports. No physical Android device, Mac or Gemini Spark run was verified. The IK tests are not exhaustive cloth collision tests. A few folds and overlapping surfaces can still meet imperfectly, especially in extreme free-camera close-ups. Shading can differ across drivers.

Third-party acknowledgements: vendored Three.js r180 under the MIT license and Manrope under the SIL Open Font License. See vendor/LICENSE-*.txt. The reference MP4 is not included.
