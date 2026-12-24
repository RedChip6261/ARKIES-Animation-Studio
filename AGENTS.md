# ARKIES Animation Studio — Multi-Agent Production Architecture (`AGENTS.md`)

Series: **Adrishya Agni (అదృశ్య అగ్ని)**  
Pipeline Version: **2.0.0-cinematic** (Three.js r180, WebGL2, FFmpeg 6.x, Python 3.12, Node.js 22)

## Rule of Authority
- `baseline/approved.zip` (SHA-256 verified on every run) and the legacy `SUN` shader path in `src/look.js` are **immutable**.
- All 108 episodes (`324` scenes, `972` beats, `1,496` Telugu lines) in `story/` remain authoritative.
- No paid APIs. Free and open-source tools only.
- Visual quality is **never** marked `passed` without actual image inspection of contact sheets / frames.

## 13 Specialized Pipeline Agents (`node tools/pipeline.mjs`)

| # | Stage ID | Owner | Responsibility | Validation Gate |
|---|---|---|---|---|
| 01 | `story_screenplay` | CanonAgent | 108-episode canon, scenes, beats, Telugu UTF-8 dialogue | Exact counts (108 / 324 / 972 / 1496) & timeline validation |
| 02 | `character_anatomy` | AnatomyAgent | Organic continuous meshes (`Weave`), cast scales | `baseline/approved.zip` SHA-256 & 7 cast variants |
| 03 | `rigging` | RigAgent | 47-bone skeleton, IK/FK limbs, 5-finger articulated hands | Exact 47 bones, dual chains, 9 hand presets, 12 expressions |
| 04 | `animation` | AnimationAgent | Locomotion, foot locking, breathing, gaze coupling, emotion blending | 35 motions × 3 finite-pose checks, clamp warning audit |
| 05 | `environment` | EnvironmentAgent | 12 Pallavapadu environments + grounded contact shadows | All sets resolvable, `src/contactShadows.js` active |
| 06 | `lighting_shaders` | ShaderAgent | Custom anime cel shader, face shadows, variable ink, AO, ACES, 3D Agni | Shader feature verification & Three.js r180 pin |
| 07 | `cinematography` | CinematographyAgent | Camera curves, framing, DoF focus planes, roll/orbit | Zero cut gaps/overlaps & finite camera keys |
| 08 | `telugu_audio_lipsync` | AudioAgent | Telugu fonts, viseme coarticulation, real voice audio masters | `NotoSansTelugu-Bold.ttf`, `ffprobe` 48 kHz AAC, viseme checks |
| 09 | `rendering` | RenderAgent | 5 quality tiers (L4 default supersampled 1080p, L5 native 4K) | Preset contract checks & offline bundle integrity |
| 10 | `visual_qa` | QAAgent | Codec/frame audit, contact sheet generation, human/visual inspection | `verify_movie.py`, `check_tracks.py`, real visual inspection |
| 11 | `performance_optimization` | OptimizationAgent | Incremental build, SHA-256 chunk resume, asset caching | Bundle size & zero paid API audit |
| 12 | `production_continuity` | ContinuityAgent | Manifests, reports, changelog, GitHub branch checkpoints | All 6 continuity docs present and up to date |
| 13 | `asset_registry` | RegistryAgent | Typed, versioned registry of all assets, id resolution, cross-agent contracts | Fresh `registry.json` digest, 0 schema errors, bounded invalidation, stale reference refused |

## Workflow
1. Run `npm run studio` after source changes to regenerate `ARKIES_Studio.html`.
2. Run `npm test` to verify core canon, baseline hash, rig, and quality contracts.
3. Run `node tools/pipeline.mjs --write` to validate all 13 stages and refresh `QA_REPORT.json`.
4. Run `npm run registry` after canon, cast or place changes; the registry stage fails while `production/registry/registry.json` is stale.
5. Run `npm run measure` then `npm run sheets` after cast or set geometry changes; these refresh `production/characters/`, `production/scale/` and `production/world/`.
6. Render at **Level 1 (`--quality 1`)** first to verify framing & pose before committing to **Level 4 (`--quality 4`)**.
7. Visually inspect `.contact.jpg` sheets and key frames before marking any shot approved.
8. Commit verified improvements incrementally to a branch (preserving `main` baseline).

## Media tools (FFmpeg / FFprobe)

`tools/media.mjs` is the only place that picks the media binaries. Order: `ARKIES_FFMPEG` / `ARKIES_FFPROBE` override → `tools/bin/` → system PATH. Stage 08 and stage 10 fail with a clear message when no binary is found; they never skip a probe.

Install the pinned static build into `tools/bin/` with no sudo:

```bash
bash tools/install-media.sh
```

The build is FFmpeg 7.0.2 static for x86_64 Linux. The script checks the archive and both binaries by SHA-256. `tools/bin/` is git-ignored, so each checkout installs it once.

## Phase 2 sheets

| Command | Output |
|---|---|
| `node tools/measure_model.mjs --write` | `production/characters/measured-model.json` — approved GLB extents in metres |
| `node tools/measure_places.mjs --write` | `production/world/measured-bounds.json` — per-set landmark bounds in metres |
| `node tools/sheets.mjs --write` | `production/characters/`, `production/scale/scale-board.svg`, `production/world/locations.*`, `production/phase2/index.html` |
| `npm run test:phase2` | Height, scale board and location sheet checks |

Rules: a height or extent without a measurement stays `metersPending`. Only Krishna is approved.

## Independent cast engine

Every identity owns its own mesh. `src/anatomy.js` builds a body from that identity's own numbers; no identity is another identity scaled, morphed or recoloured. Krishna keeps the approved GLB and is never rebuilt here.

```bash
node tools/cast_models.mjs --write     # build, hash, measure and check every identity
node tools/cast_anatomy_json.mjs       # anatomy data for the proof page
node tools/build_cast_proof.mjs        # bundle the geometry proof
npm run test:cast                      # 9 checks: aliases, duplicates, heights, approvals
```

`production/cast/models.json` holds the mesh ID, geometry hash, measured bounds and silhouette per identity. `qa/cast/cast-geometry-proof.png` is the current proof: a block-out that is **not** approved. A missing or failed model blocks the scenes that need it. Read [docs/CAST.md](docs/CAST.md) before touching cast geometry.
