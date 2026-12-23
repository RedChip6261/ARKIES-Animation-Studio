# ARKIES Studio — `dev/v1.2.0-resume` Verification & QA Checkpoint

**Date:** 2026-12-22
**Branch:** `dev/v1.2.0-resume` (branched from immutable tag `v1.2.0` / `df815d6`)
**Role:** Code_Zero (Technical Director / Independent QA)
**Environment:** Ubuntu 24.04, 4 vCPU, 15 GiB RAM, CPU-only (SwiftShader WebGL 2), Node `v22.23.5`, Python `3.12.16`, Google Chrome `158.0.8127.36`, FFmpeg `6.1.1-3ubuntu5`

## 1. Automated Verification Summary (All Passed)
| Check | Command | Result |
|---|---|---|
| Release Integrity | `python3 tools/verify_release.py` | **473/473** `SHA256SUMS` verified |
| Python Unit Tests | `python3 -m unittest discover -s tests -v` | **27/27 OK** (including `test_single_frame_tail` after installing FFmpeg) |
| Core Engine & Canon | `npm test` (`tools/test.mjs`) | Three.js `r180`, `sourceKitVerified: true`, 108 episodes, 1,496 captions, 54 E001 cuts, 246 samples |
| Character Geometry | `node tools/character_test.mjs` | **8/8** variants match exact vertex counts (63 samples) |
| Cut-Join Continuity | `node tools/seam-audit.mjs projects/E001.json` | **11/11** cut joins PASS |
| Performance Audit | `node tools/performance-audit.mjs` | **5,883** poses, 303 samples, **0 failures** (zero diff vs `qa/performance.json`) |
| Contact Audit | `node tools/contact-audit.mjs` | **0 issues**, 0 penetration (zero diff vs `qa/contacts.json`) |
| Writing Audit | `node tools/writing-audit.mjs` | `handBoneError: 1.27e-13`, `lengthError: 5.68e-14`, `closestHandToInk: 5.73` |
| Grasp Audit | `node tools/grasp-audit.mjs` | 110 frames, 39 locked, **0 intersections**, `maxAnchorDrift: 1.54e-5` |
| E001 Motion Audit | `node tools/episode-motion-audit.mjs` | 7,200 frames, 10,156 poses, **0 wall penetrations**, 0 clamps, `valid: true` |

## 2. Live Headless Chrome (SwiftShader WebGL 2) Benchmark
- **`Krishna_360.html`**: WebGL 2 (`WebGL 2.0 (OpenGL ES 3.0 Chromium)`) live; playback advanced smoothly from frame 0 to **89** (`1.85 / 12.58`), **0 errors**.
- **`ARKIES_Studio.html`**: Workbench UI loaded cleanly with `arkies` API available, **0 errors**. E001 session opened (`7200` ticks @ 48 Hz, `ready: true`, **0 errors**).
- **`tools/recover.py --proof`**: Reassembled all **1,440** validated opening frames (30 chunks) + fresh 48 kHz AAC audio (`peakDbFS: -2.61`, `rmsDbFS: -21.88`, 21 dialogue lines, 0 missing takes) into a 60.000s MP4 (`360×640`, `24/1`).
- **`tools/recover.py` (full resume guard)**: Correctly refused to mix versions (`ValueError: FFmpeg differs`). Cached chunks in `production/resume/.chunks/` were encoded with `ffmpeg 7.1.6-0+deb13u1` / `Chromium 138.0.7204.0`, whereas this VM runs `ffmpeg 6.1.1-3ubuntu5` / `Chrome 158.0.8127.36`.
- **2-Second End-to-End Render Probe (`E001`, ticks `3360..3456` = frames `1680..1727` @ 24 fps, `360×640`):**
  - Capture: **39.1s** (`0.815s/frame`); total wall time incl. audio mix + QA: **45.09s** (`0.94s/frame`).
  - QA result: `technical_pass: true`, `errors: []`, `review: []`, `max_pts_error_seconds: 3e-07`, `48/48` frames, `0` duplicates, `0` low-contrast/freeze ranges.
  - Projected full fresh single-version E001 render (`3,600` frames @ `360×640`, 24 fps): **~49–56 min** on this 4-vCPU VM.

## 3. Independent Visual QA Findings (Actionable Defect List)
Inspected: `qa/layout/E001_contact.jpg`, `qa/episode/Nirbala_Opening_60s.contact.jpg`, `qa/episode/Camera_review.jpg`, `qa/cast/Cast.jpg`, `qa/sheets/ARKIES_krishna_sheet.jpg`, `qa/look/walk_review.jpg`, `qa/look/wipe_review.jpg`, `qa/look/grasp64.jpg`, `qa/look/pen42.jpg`, live `Krishna_360.html` / `ARKIES_Studio.html` captures, and fresh 2s probe contact sheet (`1680..1727`).

1. **Shoulder Cap Deformation (`Rig Agent` — High):** In `qa/look/grasp64.jpg` (Krishna's raised left arm reaching for Shiva's saffron hem) and `qa/look/walk_review.jpg` (Shiva's sleeveless shoulders), deltoid/shoulder caps appear sharply pinched or boxy relative to the torso silhouette.
2. **Teacher Hair Crown Radial UV/Topology Artifact (`Art Agent` — Medium):** In the top-down writing close-up (`qa/look/pen42.jpg`), the teacher's crown displays visible radial pinwheel spokes.
3. **Background Student Silhouette Overlap at ~70s (`Direction Agent` — Medium):** In the fresh probe (`E001` ticks `3360..3456`), the background student's head aligns tightly behind the teasing boy's left shoulder, creating a tangent/twin-head overlap. Offset slightly in X/Z or yaw for clean silhouette separation.
4. **Shared Cast Body Construction (`Art/Rig Agent` — Medium, tracked in `KNOWN_ISSUES.md`):** `Ila` and `Tata Rudrayya` still share the common athletic body construction; dedicated female and elderly anatomy refinements remain pending approval.
5. **Canon Conflicts (`Canon Agent` — Review Required):** All 7 items in `story/conflicts.json` reviewed:
   - Costume/style → Sunforge kit authoritative (resolved direction).
   - Seal → **RIGHT wrist** (waist knot stays left; resolved direction).
   - Sleeves → Loose saffron edge in E001; **later episodes unresolved** for sleeveless designs.
   - Bare feet → Default bare feet; E015/E021/E058 sandal actions need staging decisions.
   - Ancient lamp → Distinguish ordinary lamp vs E009/E054 ancient diya.
   - Summary vs scene → Follow within-episode actions before carrying forward outcomes (E028, E054, E063–E065, E078, E085, E088, E101, E103, E107).
   - Tata's bell → Brass vs bronze unresolved; keep cracked.
6. **Verified Fixes Preserved:** `Camera_review.jpg` confirms Cut 01 (lowered below canopy) and Cut 22 (tracking lens cleared from foreground student) are clean. `ARKIES_krishna_sheet.jpg` confirms consistent 0°/40°/90°/180° turnarounds, 12 expressions, 4 Telugu visemes, and 8 left-hand poses. `Nirbala_Opening_60s.tracks.json` reports `plant_drift: 2.9e-5` (threshold `0.5`) and `0` visibility flags.

## 4. Next Decision Gate
- **Option A:** Fix prioritized visual defects (1–3 above) on `dev/v1.2.0-resume` and re-run audits before committing ~49–56 min to a full single-version 3,600-frame E001 workprint render.
- **Option B:** Launch a clean, single-version fresh 3,600-frame E001 workprint (`tools/render_studio.py E001 --fps 24 --width 360 --chunk 48 --name Nirbala_E001_Fresh --require-dialogue`) now using this VM's `Chrome 158` + `FFmpeg 6.1.1` (~49–56 min).
- **Note:** Final 1080×1920 master remains gated on workprint approval and isolated licensed dialogue takes where edits require them.

## 5. Option A Fixes Applied & Visually Verified (`dev/v1.2.0-resume`)
1. **Shoulder Cap Deformation (`src/arms.js`):** Rounded upper deltoid stations (`h=97..122`), softened the `build` taper above `h=72` (`sm(122,72,h)`), and relaxed the rotated inward acromion cap shift as arms raise across the chest (`mix(1.5, 5.6, sm(0.2, 0.85, a0.y))`). Preserved exact vertex counts (`krishna: 45915`, `shiva: 54578`, etc.). Visually confirmed in `cut31_grasp.jpg` and `cut34_walk.jpg`.
2. **Cropped Hair Crown Artifact (`src/groom.js`, Pass 3):** Tucked the top two stations of cropped tufts (`guru`, `boy`, `tata`) inside the `hairCap` hemisphere (`b=5, y=54` → `b=16, y=51`), reduced radial tuft color contrast (`±4%`), and lowered tuft outline weight to `0.02`. Preserved exact vertex counts (`guru: 48781`, `boy: 38553`, `tata: 47934`). Visually confirmed smooth top-down crown (`cut16_pen.jpg`) and clean front hairline without Z-fighting (`cut08_guru_front.jpg`).
3. **Background Student Silhouette Overlap (`projects/E001.json`, Pass 3):** Moved `student` consistently across Cuts `21`, `22`, and `27` from `(202, 406, yaw -43)` to `(262, 378, yaw -43)`. Visually confirmed both `boy` and `student` fit inside the 9:16 frame with clean separation across the Cut `27` camera orbit (`cut22_mock.jpg`, `cut27_taunt.jpg`).
4. **Rebuild & Audit Gate:** Rebuilt `ARKIES_Studio.html` (`5,216,028` bytes via `npm run studio` with `esbuild 0.25.10`); preserved `Krishna_360.html`, `baseline/approved.zip`, and `main`/tag `v1.2.0` untouched. Passed `npm test`, `character_test.mjs` (exact counts across all 8 variants), `performance-audit.mjs` (5,883 poses, 0 failures), `contact-audit.mjs` (0 issues), `writing-audit.mjs`, `grasp-audit.mjs` (0 intersections), `episode-motion-audit.mjs` (0 wall penetrations, 0 clamps), `seam-audit.mjs` (11/11 pass), and live Chrome render with `0` errors.

## 6. Issue #1 — Ila & Tata Rudrayya Body Differentiation (`dev/v1.2.0-resume`)
1. **Ila (`src/cast.js`, `src/costume.js`, `src/drape.js`):** Slimmer arm build (`0.72`) and slightly narrower scale (`[0.84, 0.964, 0.93]`); waist taper (`-14%` X / `-10%` Z at `u=70`), gentle hip flare (`+8%` X / `+4%` Z), restrained age-16 feminine chest contour, softened torso crease shading, matching sash flare, and snugger waist wrap envelope. Exact vertex count preserved (`ila: 52735`). Visually verified clean at `0°`, `40°`, `86°`, `180°`, and `+3°`.
2. **Tata Rudrayya (`src/cast.js`, `src/costume.js`, `src/drape.js`, `src/groom.js`):** Leaner elder arm build (`0.76`) and slightly shorter height (`[0.93, 0.95, 0.96]`); stooped upper-back kyphosis, narrowed mid-ribs (faded before `y=139` armhole seam), hollowed upper chest, softer elder lower abdomen + matching sash fit, subtle old burn scars painted via vertex color on exposed right chest (zero extra vertices), rear/front `angavastram` clearance, and smoother white hairline tuft transition. Exact vertex count preserved (`tata: 47934`). Visually verified clean at `0°`, `40°`, `86°`, `180°`, and `+3°`.
3. **Note logged (low priority):** Pre-existing `vest()` armhole/neck ring remains visible as a faint seam line on bare-chested Tata (`src/costume.js:210`), present in the original v1.2.0 baseline.
4. **Verification:** Rebuilt `ARKIES_Studio.html` (`5,217,147` bytes via `arkies_ctx.py exec`). Cached `arkies_ctx.py qa`: **9/9 PASS** (`py_tests` cache **HIT** `0.0ms`, 8/9 invalidated cleanly on `src/*.js` edit and passed, **84.2%** output filtered).

## 7. Full Single-Version E001 Workprint Render Complete (`Nirbala_E001_Workprint.mp4`)
- **Output Path (local VM):** `renders/Nirbala_E001_Workprint.mp4` (`69 MB`, `360×640`, `24 fps`, `150.000s`, H.264 `yuv420p` + AAC `48 kHz` stereo)
- **SHA-256:** `9f412d37e6b8d492e3829f21edc8549a185d01b0d78a78ba40dd27f5c9911d59`
- **Toolchain:** Single-version `Chrome 158.0.8127.36` + `FFmpeg 6.1.1-3ubuntu5` + rebuilt `ARKIES_Studio.html` (`80d4268`, includes Option A fixes + Issue #1 Ila/Tata rigs)
- **Status:** `rendered` + `visually_reviewed` (workprint; `approvedForPublication: false` pending user audio/playback review before `1080×1920` master)
- **Measured QA:**
  - `qa.json`: `technical_pass: true`, `errors: []`, `decoded_frames: 3600`, `duplicate_at: []`, `near_freeze_ranges: []`, `low_contrast_ranges: []`, `max_pts_error_seconds: 3e-7`, `audio_minus_video_seconds: 0.0`, `mean_vol: -21.9 dBFS`, `max_vol: -2.6 dBFS`, `review: ['luma_change_at', 'scene warnings']` (`21` luma cuts + `7` tight-camera warning ticks starting at `3236`)
  - `visibility.json`: **`0` of `3,600` pictures flagged**
  - `tracks.json`: **`3,600` samples with pose data**, **`9,101` adjacent flat-foot pairs**, `plant_drift: 0.00145` (threshold `0.5`), `identity_change_at: []`, `inspect_frame48: {}`
  - **Audio:** `21` Telugu dialogue cues, `0` missing takes (`peakDbFS: -2.61`, `rmsDbFS: -21.88`)
- **Visual Spot Review:** Inspected full `Nirbala_E001_Workprint.contact.jpg` (54 cuts) plus extracted MP4 frames at `75s`, `85s`, `114s`, `132s`, `140s`, and `148s`. Smooth shoulders, clean saffron hem grasp, clean dust wipe palm contact, grounded exit walk, smooth teacher crown, crisp Telugu captions, and separated `boy`/`student` framing confirmed.
- **Note on Asset Storage:** MP4 (`69 MB`) and raw `.frames.json` (`12 MB`) kept local on VM (`renders/.chunks/` gitignored); lightweight QA reports + contact sheet committed to `dev/v1.2.0-resume`.

## 8. E001 v2 Upgrades — Audio Rebuild, Village Re-Staging, Set Detail, VFX & 1080p Verification
- **Audio Rebuild (`audio/rebuild_e001_audio.py` -> `audio/voices_v2/E001.{m4a,mp3,json}`; original `audio/voices/E001.m4a` untouched):**
  - Open-source `htdemucs` vocal isolation removed the baked muddy drone (`gap_0_1.8`: `-33.9 dB` -> `-83.3 dB` vocals; `gap_12_18`: `-33.8 dB` -> `-64.5 dB`).
  - Adaptive formant-preserving `rubberband` pitch shift + chest warmth EQ moved all 8 Krishna lines from female range (`median 234.0 Hz`, peaks `307.7 Hz`) to youthful male hero range (`145.7–183.9 Hz`).
  - Synthesized new `48 kHz` stereo Pallavapadu score & foley (D-based tanpura, bansuri pentatonic melody, morning birds, Shiva stone shimmer + bell, canon dry silence on Krishna's failed test, bowed emotional strings, cloth wipe foley, heartbeat, bronze temple bell overtone, EBU R128 `-16 LUFS` / `-1.5 dBTP`).
- **Multi-Location Re-Staging (`projects/E001.json`):** Moved **21 of 54 cuts** (`22–35` taunt/reassurance & `47–53` dusk walk home) into **`village` (Pallavapadu lane)** while preserving `courtyard` for opening, stone tests, register, results board, and dust-wipe return. All `tools/test.mjs` invariants preserved.
- **Set Detail & VFX (`src/places.js`, `src/effects.js`, `src/optics.js`):**
  - Added brass oil lamp stands, terracotta water pots, marigold petals around the stone circle, courtyard exit pennants (moved to `z=2680` to clear Cut 0), village lane overhead pennants (`y=1140`), and stone lane curbs.
  - Enabled real WebGL2 depth-of-field (`defocus: 0.0–3.2`), tuned bloom threshold (`0.87..1.0`, clean skin/dhoti without white wash), upgraded `mandala` glow (Cut 7), delicate golden shimmering `dust` motes, subtle dusk `mist`, and warm radial-ray `glimmer` (Cut 50).
- **Verification & Measured 1080×1920 Throughput:**
  - Rebuilt `ARKIES_Studio.html` (`5,219,947` bytes); `arkies_ctx.py qa` **9/9 PASS** (`py_tests` HIT `0.0ms`, `84.2%` filtered).
  - Visually inspected 8 `1080×1920` preview frames + 5 Pass 2 polish frames (`c00`, `c07`, `c48`, `c50`, `c52`): Cut 0 foreground bar removed, clean mandala bloom, clean white dhoti/vest, crisp Telugu subtitles, village lane framing clean.
  - Measured `1080×1920` render speed with VFX/bloom/DoF on this 4-vCPU SwiftShader VM: **`2.67s/frame`** (`3,600f @ 24 fps` ≈ `160 min` / `2.7 h`; **`7,200f @ 48 fps` ≈ `320 min` / `5.3 h`**).

## 9. E001 v3 Upgrades — Native Telugu Male Neural Voice & Corrected VFX
- **Krishna Voice Fix (`audio/rebuild_e001_audio_v3.py` -> `audio/voices_v3/E001.{m4a,mp3,json}`; v2 rubberband abandoned, original `audio/voices/E001.m4a` untouched):**
  - Replaced all 8 Krishna dialogue lines (`idx 1, 3, 6, 11, 12, 15, 17, 19`) with genuine native Indian Telugu male neural TTS (`edge-tts` **`te-IN-MohanNeural`**, free, zero API key, zero pitch-shifting / robotic distortion).
  - Zero time-stretching needed on any line (`raw_s == final_s`); natural male F0 range **`110.9–133.3 Hz`** (vs old female `234.0–307.7 Hz`).
  - Kept clean `htdemucs`-isolated vocals for Shiva, Guru, Boy, Narrator + rebuilt `48 kHz` stereo Pallavapadu score & foley bed; `mix.find_master` returns `'Matched indexed full mix'`.
  - Measured output: `audio/voices_v3/E001.m4a` (`3.6M`, `48 kHz` stereo AAC `195 kb/s`, `150.000s`, `mean_volume: -22.0 dB`, `max_volume: -4.1 dB`, zero clipping); `E001.mp3` (`2.3M`).
- **VFX & Exposure Root-Cause Fixes (`src/places.js`, `src/effects.js`, `src/optics.js`, `projects/E001.json`):**
  - Replaced 2D screen-space `mandala` overlay on Cut 7 (`Shiva • response`) with depth-occluded 3D `shakti()` stone shader (`stoneGlow: 1.0`, `fx: "none"`): concentric cyan-gold pulse rings, glowing carved veins, directional rays, strictly occluded behind Shiva's arm & hand.
  - Upgraded `mode == 2` (`glimmer`, Cut 50 `The knot`): tight *Adrishya Agni* white-gold wrist spark, amber halo, 4-pt star flare, subtle rune ring, and 8 rising golden fire embers right on Krishna's black thread knot (`u.faces.value = 0` so close wrist isn't masked).
  - Replaced stretched `mode == 11` dust streaks with crisp aspect-correct circular golden bokeh flecks (`exp(-dot(l,l)*190.)`).
  - Replaced `mode == 15` horizontal VHS lines (Cut 42 `Wipe the dust`) with 6 soft curling warm chalk-powder dust puffs + fine speck trail.
  - Fixed `2**c.light` overexposure bug in `projects/E001.json` (Cuts 22–53 reduced from `0.16..0.72` to `-0.06..0.04`); tightened bloom threshold in `src/optics.js` (`.87 -> .90`).
  - Updated `tools/render_e001_1080p48.sh` to `--voices audio/voices_v3 --name Nirbala_E001_v3_1080p48` and purged stale v2 partial chunk cache.
- **Verification:**
  - Rebuilt `ARKIES_Studio.html` (`5,221,844` bytes); `arkies_ctx.py qa` **9/9 PASS** (`Errors: 0 []`, `84.2%` filtered).
  - Visually inspected **11 `1080×1920` v3 frames** (`c00_open`, `c07_stone_early`, `c07_stone3d`, `c07_stone_peak`, `c42_wipe`, `c42_wipe_mid`, `c48_walk`, `c50_spark`, `c50_peak12`, `c50_pulse31`, `c52_twilight`) — all clean, saved 6-panel contact sheet at `renders/Nirbala_E001_v3_1080p_Contact.jpg` (`661K`).

## 10. Open-Issues Audit & Engineering Mitigations
- **Tata Rudrayya Bare-Chest Trim Fix & Elder Arm Anatomy (`src/costume.js`, `src/arms.js`):**
  - Removed raised collar lip (`w = V(0,0,0)`), matched `lo=7` band to bare skin (`edge=0.78, val=0.04, l=0.92`), suppressed collar-shadow bands, and blended armhole cuff flush to skin (`skin, 0.91, 0.048`); exact `47,934` verts preserved.
  - Added lean elder forearm taper (`0.92×` distal) and softer bicep bulge (`0.35×`) for Tata only. Visually verified in `qa/v3_issues_fix/tata_{front,40deg,back}.jpg` (faint hairline mesh seam at clavicle remains cosmetic until dedicated elder body mesh).
- **Hardened Analytic IK & Alignment Validator (`src/performance.js`, `src/speech.js`):**
  - Guarded `chain()` against non-finite poles, guarded `orient()` against collinear `cross(x,y)`, added inner-torso penetration warning in `armPose()`. Approved `src/driver.js` (`SUN`) untouched.
  - Added `validateAlignment(cues, durationSecs)` in `src/speech.js` ready for future forced phoneme alignments.
- **3D Ray-AABB Camera Occlusion Check (`src/company.js`) & 54-Cut Sweep (`qa/E001-occlusion-sweep.json`):**
  - Replaced point-in-box-only warning with full slab-method 3D segment-AABB check between `eye` and `look`/`selected.face` against `places.bounds`.
  - Swept midpoints of **all 54 E001 cuts**: **`0/54` occlusion/IK warnings, `0` Chrome errors**.
- **Deterministic Audits (`tools/audit_e001_editorial.mjs`, `tools/audit_portability.py`):**
  - `qa/E001-editorial-audit.json`: `ok: true`, `54` cuts, `boardEarly: 0`, `flips: 0`, `gazeCuts: 7`, `alignment: 21/21`. Tight face crops (`13`: `327`, `25`: `309`) visually verified clean (`qa/v3_issues_fix/e001_c{13,25}_face.jpg`).
  - `qa/portability-report.json`: Linux x86_64 (`4 vCPU`, `15.64 GiB`, Chrome `158`, FFmpeg `6.1.1`) verified; caught `6` legacy `production/resume/.chunks/` version mismatches (`ffmpeg 7.1.6` / `Chromium 138`). macOS, physical Android, and 2-core/8 GB hosts remain unverified (no physical hardware).
- **QA:** `npm run studio` PASS (`5,223,094` bytes); `arkies_ctx.py qa` **9/9 PASS** (`84.2%` filtered).


