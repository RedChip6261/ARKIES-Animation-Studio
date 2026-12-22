# Source inspection • approved Sunforge

| Component | What was checked |
|---|---|
| rig.js and motion.json | 605 sampled positions in time, vector and quaternion tracks, mixer seeks clamped to frames 0 to 603 |
| driver.js | Pelvis-relative movement, ankle roll support sampled from actual foot geometry, pole vector and analytical knee solve, 17 body plus 30 finger controls |
| weave.js | Indexed ring and sweep construction, in-place reuse of typed arrays and topology guard |
| arms.js | Continuous arm sections, finger and opposing thumb sweeps, joint locations derived when the hands are drawn |
| portrait.js | Object-space head, interpolated cheek and jaw profiles, lid and iris surfaces, mouth, asymmetric sculpted locks, rigid original topknot |
| costume.js | Neck profile connecting compatible chest and skull rings, custom pleats and paired inseam, sash separation from thigh, calibrated barefoot support |
| look.js | WebGL renderer, painted and reversed-face ink shaders, four geometry buffers, shadow and overlay ordering |
| lens.js | Cubic perspective camera choreography with alternate face, hand and full-figure framing |
| terrace.js | Seeded mountain panorama, volumetric world coordinates on the ground, projected character shadow and foot darkening |
| light.js | Hand-local point transformed by the hand quaternion, four contact windows, grade, head exclusion and embers |
| model.js | Static GLB with vertex tints in linear space and rig visualizer |
| index.html and main.js | Offline HTML, pointer orbit and zoom, frame stepping, audio sync, snapshot entry point and GLB download |
| build.mjs, package files and vendor | esbuild 0.25.10, bundled Three.js modules and licensed font, rebuilt HTML compared against attachment |
| shoot.py, render.py, render.sh, finish.sh | Headless Chromium via Playwright with ANGLE SwiftShader, ordered JPEG snapshots, explicit BT.709 encode, H.264 and AAC mux and decode |
| sound.cpp and sound.sh | Seeded C++17 wind and pitched synthesis, strike positions and mix, 48 kHz delivery at a 24 fps cue time base |
| sheet.sh, review_clip.sh and ui_test.py | Rebuilt model sheet, motion contact sheet, phone-size and desktop WebGL playback and static export |
| audit.mjs, check.mjs and intersections.mjs | Screen bounds, pole directions, limb lengths, flat-support drift, speed and rotation extrema and approximate clearances |
| validate_glb.mjs | Validator result for the supplied GLB, byte comparison to the exported UI pose |
| blender/cache.mjs, open_cache.py and verify.py | PC2 positions and cameras, 47 joint markers, template versus fresh scene generation, relative cache reread at sampled vertices |
