# ARKIES Animation Studio — Project State

**Updated:** 2026-12-23 UTC  
**Series:** *Adrishya Agni* / అదృశ్య అగ్ని (108 episodes, 324 scenes, 972 shot blocks)  
**Repository:** `https://github.com/RedChip6261/ARKIES-Animation-Studio` (PUBLIC)  
**Active Branch:** `dev/v1.2.0-resume` (frozen baseline preserved on `main`, tag `v1.2.0` @ `df815d6`, safety backup `backup/pre-sync-20261223` @ `b444282`)  
**Large Asset Storage:** Directly in Git under `archives/split_v1.2.0/` (14 lossless `≤7.5 MiB` chunks), `archives/stems/`, `archives/qa_passes/`, `renders/` (`uploads.github.com` returned HTTP 401 in remote sandbox proxy; all assets verified in Git instead).

---

## 1. Approved Animation Style & Engine Architecture
- **Core Engine:** Three.js `r180` custom cel-shaded WebGL2 pipeline (`src/` → bundled via `esbuild 0.25.10` into standalone `ARKIES_Studio.html`, `5,221,844` bytes).
- **Approved Benchmark (DO NOT MODIFY):** `baseline/approved.zip`, `Krishna_360.html`, and `renders/Nirbala_Opening_60s.mp4` (SHA-256 `10e94ce64a7ddffccab189424be143e9fb05169c4a2d73252fbbf75f7ab6f988`).
- **Key Modules:**
  - `src/arms.js`, `src/costume.js`, `src/groom.js`, `src/drape.js`, `src/cast.js` — procedural articulated characters (47 bones/actor), clothing, hair, silhouettes (`Krishna`, `Shiva`, `Ila`, `Tata Rudrayya`, `Guru`, `Boy`, `Student`).
  - `src/places.js` — 12 sets (courtyard, Pallavapadu village lane, terrace, pond, etc.), props (oil lamps, terracotta pots, marigold petals, pennants, curbs), depth-occluded 3D `shakti()` stone shader.
  - `src/effects.js` & `src/optics.js` — GPU particle/VFX pass (`glimmer` *Adrishya Agni* wrist spark + rising embers, circular bokeh `dust`, chalk-powder `wind` wipe puffs), WebGL2 DoF, bloom (`threshold .90`).
  - `src/company.js` — scene director, camera choreography, lip-sync mouth driver, lighting, `window.arkies.snap(...)` capture API.
  - `audio/` — `mix.py` + `rebuild_e001_audio_v3.py` (`edge-tts` `te-IN-MohanNeural` Telugu male neural voice for Krishna + `htdemucs` stems for Shiva/Guru/Boy/Narrator + rebuilt 48 kHz stereo Pallavapadu score/foley). Original `audio/voices/E001.m4a` preserved untouched.
  - `tools/ctx/` — Code_Zero SQLite FTS5 (`porter unicode61`) context optimization DB (`production/context/arkies_index.db`), `arkies_ctx.py` (`index`, `find`, `get`, `qa`, `checkpoint`, `metrics`), `recover.sh`.

## 2. Completed Milestones (`dev/v1.2.0-resume`)
1. **v1.2.0 Recovery (`df815d6`):** All 20 Google Drive files merged & verified (`473/473` `SHA256SUMS` PASS); `ARKIES_Studio_v1.2.0.zip` verified (`7a423bcfd4142c0127850bfb0bf1b3c9f24cd45fd4d062677ab46e3ce37ba4ab`); `MASTER_PROMPT.md` & `.agent/skills/arkies-production/SKILL.md` applied.
2. **Engine Verification (`b208718`):** `27/27` Python tests, `npm test`, all 5 Node audits, `seam-audit` (11/11), `character_test.mjs`, headless Chrome WebGL2 smoke tests (`QA_REPORT_DEV_RESUME.md`).
3. **Option A Visual Fixes (`973f5f5`):** Deltoid rounding, tucked hair tufts eliminating crown pinwheel/Z-fighting, `student` framing fix in E001 Cuts `21/22/27`.
4. **Code_Zero Context System (`6e58f5f`):** Persistent FTS5 DB (`production/context/arkies_index.db`), `tests/test_ctx.py` (`5/5 OK`), `arkies_ctx.py`, `recover.sh`.
5. **Ila & Tata Silhouettes (`80d4268`):** Distinct female silhouette for Ila (`52,735` verts) and elder stooped/scarred silhouette for Tata Rudrayya (`47,934` verts); visually verified across angles.
6. **E001 v1 Workprint (`1d5a7ae`, `b444282`):** Full `360×640 @ 24 fps` 150s workprint (`renders/Nirbala_E001_Workprint.mp4`, `68.76 MiB`, `0/3600` visibility flags, `plant_drift 0.00145`, AV drift `0.0s`).
7. **E001 v2 Restaging & Detail (`aa84268`, `a110963`):** Re-staged 21/54 cuts (`22–35`, `47–53`) to `village`; added lamps, pots, marigolds, pennants, curbs.
8. **E001 v3 Voice & VFX Perfection (`46c8ec4`, `30896c9`):**
   - Replaced rejected `rubberband` pitch-shift with native Telugu male neural TTS (`te-IN-MohanNeural`) on all 8 Krishna lines (`110.9–133.3 Hz`, zero time-stretch, zero clipping; `audio/voices_v3/E001.{m4a,mp3,json}`).
   - Replaced 2D Cut 7 mandala overlay with depth-occluded 3D `shakti()` stone shader; upgraded Cut 50 `glimmer` spark + 8 rising embers; replaced Cut 42 horizontal VHS lines with warm chalk-dust puffs; circular bokeh motes; fixed `2**c.light` overexposure bug (`-0.06..0.04`).
   - `build:studio` PASS (`5,221,844 B`); `arkies_ctx.py qa` **9/9 PASS** (`0` Chrome errors); **11 `1080×1920` v3 frames** visually verified (`qa/v3_1080p_frames/`, `renders/Nirbala_E001_v3_1080p_Contact.jpg`).

## 3. Pending Work
- **Render `renders/Nirbala_E001_v3_Showcase_48fps.mp4`** (~12.8s @ `540×960 / 48 fps`) combining v3 `te-IN-MohanNeural` audio + v3 VFX for user sign-off.
- **Full `1080×1920 @ 48 fps` E001 v3 Master Render** via `bash tools/render_e001_1080p48.sh` (~5.1h CPU-only SwiftShader on 4 vCPU, fast on GPU) — gated on user approval of v3 showcase.
- **Episodes 2–108:** Scripted in `story/original/` (`108` scripts, `324` scenes, `972` beats); no automated staging/casting/voice synthesis yet.
- **Editorial Review:** Acting, crowd work, facial contact, and production master acceptance remain pending user sign-off.

## 4. Known Issues
- **Pre-existing #4 (low):** Faint `vest()` neckline/armhole trim ring on bare-chested Tata Rudrayya (cosmetic).
- **Render Version Guard:** Legacy `production/resume/.chunks/` (1,680 v1.2.0 frames) was encoded under `ffmpeg 7.1.6` / `Chromium 138`; `tools/recover.py` intentionally refuses mixing with newer `ffmpeg 6.1.1` / `Chrome 158`.
- **Historical `story/conflicts.json`:** 7 canon notes documented (Sunforge kit & right-wrist seal resolved; left waist knot preserved).
- **Unavailable External Session Files:** Any raw intermediate files from prior external ChatGPT/local sessions outside the recovered 20 Google Drive files and Antigravity Master Package are NOT accessible in this VM (see `MANIFEST.json`).
