# Releases

## 2.0.0-cinematic • High-quality anime rendering upgrade & 15s Level 4 benchmark

- **Preserved immutable baseline:** `baseline/approved.zip` (`9a282c8eeae5…`), legacy `SUN` shader path in `src/look.js`, and all 108 episodes (`324` scenes, `972` beats, `1,496` Telugu lines) remain untouched on `main` (`df815d6`).
- **Custom anime cel shader (`src/animeShader.js`):** Multi-band cel shading, face-specific ellipsoid shadow normal blending, distance-aware variable-width ink outlines, crevice AO, warm subsurface terminator bleed, hair crown sheen ring, dynamic energy rim bounce, aerial perspective, and matte skin specular tuning.
- **Multi-stage cinematic compositor (`src/optics.js`):** 16-tap golden-angle bokeh Depth of Field (with foreground ink bleed guard), selective dual-radius bloom, deterministic directional motion blur, optional FXAA, ACES Filmic shoulder, anime vibrance grading, and subtle vignette.
- **3D Volumetric Golden Adrishya Agni (`src/effects.js`):** Added `'agni'` mode with 3 orbiting golden torus-arc rings, radiant core, 54 ascending 3D sparks, saffron-amber chakra mandala, and feathered face protection matte.
- **Grounded multi-actor contact shadows (`src/contactShadows.js`):** Per-actor foot AO ovals and directional body cast shadows.
- **Animation upgrades (`src/performance.js`):** Smooth `fromExpression`/`expressionBlend` emotion transitions, subtle gaze-driven head coupling toward `lookAt` targets, and `'agni'` hand gesture preset.
- **5-Tier Quality Presets (`src/quality.js`, `studio/session.js`, `tools/render_studio.py`):** L1 480p draft, L2 720p test, L3 1080p prod, **L4 default 1080×1920 @ 1.5× SSAA (`1620×2880` → `1080×1920`, lossless PNG intermediates, H.264 `yuv420p`, CRF 17, `preset slow`, AAC 48 kHz 192 kbps)**, L5 native 4K (`2160×3840`, never upscaled).
- **12-Stage Multi-Agent Pipeline (`tools/pipeline.mjs`):** Independent validation gates across all 12 production stages updating `QA_REPORT.json`. Added `AGENTS.md`, `QUALITY_STANDARD.md`, and `ASSET_MANIFEST.json`.
- **15-Second Level 4 Cinematic Benchmark (`BENCH15` — User Approved):** `projects/BENCH15.json` + `audio/voices/BENCH15.m4a` (real Krishna Telugu lines from `E001.m4a` + procedural Agni harmonic bed) rendered via resumable `tools/render_parallel_l4.py` to `renders/bench/BENCH15_Cinematic_L4.mp4` (`1080×1920`, 24 fps, 360 frames, 15.00 s, 21.49 MB, `technical_pass=true`, `0` motion-track warnings, visually inspected & approved by user on 23 December 2026).
- **Open follow-up (logged honestly):** In Shot 3 macro wrist close-up, the approved `arms.js` wrist-bracer dark inner cap peeks slightly at steep upward wrist bend (also present in approved reference `Nirbala_E001_v3_1080p_Contact.jpg`); kept untouched pending approval to revise `arms.js`.

## 1.2.0 • Episode direction and local rendering

- Added the live CPU queue with stop, retry and result downloads. The HTML remains usable without a server.
- Added cut-level Blender export and reload tests for multiple actors, duplicate character IDs and keyed lenses.
- Added a model library, on-demand 28-view sheets, wrap colour editing and optional camera focus, roll and bloom.
- Added mountain stairs, a river with moving falls and a cave. Existing sequences keep their assigned locations.
- Tracked the teacher’s pen through the register stroke. Connected the left pinch to Shiva’s saffron edge and widened the shoulder spacing. Reframed the exit shot after the stone blocked the reverse camera. Corrected the board bounds, return walk, dust streak and wrist pulse timing.
- Preserved the source archive, v1.0 reproduction and v1.1 editor. All supplied story texts stay unchanged.

## 1.1.0 • Production workbench

- Added a local editor, portable JSON deltas, shot curves, assigned and unassigned ranges, recorded audio playback, rig inspection, wardrobe edits, IK, staging, caption overrides, queue export and live diagnostics.
- Extended the original geometry with six provisional actors, a wrist seal and anchored secondary costume motion. Added reusable gestures, analytic targets, speech shapes and motion blending.
- Built the testing courtyard, other village sets, landmark props, blue stone state and private glimmer. Added the 54-cut E001 working direction and the five-cut PERF study.
- Imported the recovered production scripts, canon cross-references, continuity notes, casting data and audio manifest. Integrated E001 archived Telugu audio.
- Added resumable H.264/AAC export, frame logs, contact sheets and QA tests. Corrected release penetration, seated sash clearance, the tilak hairline, board occlusion and one-frame tail muxing after review.

## 1.0.0 • Sunforge freeze

- Preserved the supplied ZIP and reproduced the existing 1080 × 1920, 48 fps, 604-frame performance. The new MP4 matched the input bytes. Rebuilt the legacy bundle, C++ audio, GLB and model sheet, and reloaded the Blender PC2 sample cache.

## Additional 1.2.0 review fixes

- Lowered the opening view to clear the tree canopy and moved the tracking lens away from the foreground student.
- Aligned the wrist target across the wipe. Repositioned the last walk and following shots so Krishna and Shiva retain their world positions across the cuts.
- Added a continuity test, low-detail review, explicit per-part edit list, interrupted render recovery and offline first-minute assembly. The new tests cover corrupt video, altered metadata, invalid source keys, timing and incompatible recipes.
