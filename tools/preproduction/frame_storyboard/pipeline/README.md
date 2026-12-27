# ARKIES preproduction frame planning checkpoint

**This is not a finished visual storyboard or animation.** The user explicitly wants individual character sheets first, followed by one actual storyboard image for every native frame, and animation only after storyboard approval. No images were generated at this checkpoint.

## Verified data

- Immutable user screenplay source: `story/original/episode_001.json` through `episode_108.json`, Git commit `152ed8408fd235fcd5772a54365303b68008b130`.
- 108 episodes, 324 scenes, 972 canonical story beats, 1,496 source dialogue cue windows, 388,800 exact native 24 fps planning records.
- Source is 30 fps/4500 frames per 150-second episode. Conversion is absolute nearest boundary: `(4*n+2)//5`, half-open ranges, frames 0–3599 at PTS frame/24. No cumulative duration rounding or screenplay rewrite.
- E002 The Black Thread: 3,600 records, 57 proposed internal shot ranges, individually authored camera/action/pose-intent/prop/emotion/continuity directions. These are editable staging proposals, not approved or evaluated character poses.
- Remaining 107 episodes: each exact frame inherits canonical beat action, camera text, continuity and active dialogue. Internal individual shot planning, exact poses and emotion/prop states remain explicitly unauthored, not silently interpolated or invented.
- D03 in E002 is the archived wrong-left-wrist recording; its exact source wording remains preserved. The planned right wrist is locked; do not play the wrong recording or invent a new take. Corrected right-wrist audio must be verified separately.
- All 108 Git blob IDs matched the actual canonical git tree. All 388,800 records round-trip verified for exact frame index/metadata. Zero image files or animation exports.

## File guide

- `generated/series_manifest.json`: canonical SHA256/Git blob locks, episode counts and paths, record file digests.
- `generated/episodes/E###.json`: canonical scene/beat/cue intervals and exact story text.
- `generated/frame_records/E###_frames.jsonl.gz`: 3,600 generated frame records per episode. Expand with gzip; each line is one frame. `required_image` is future required individual PNG path, never a keyframe surrogate. `actual_image=null` until generated and verified.
- `generated/E002_proposed_shot_plan.json`: 57 specific direction proposals and gates.
- `generated/E002_frame_review.csv`: all 3,600 E002 individual planning records with frames mapped to shot, actions, pose-state endpoints, timing fraction, atmosphere, props, cues and explicit gate. Numeric fraction is only planning progress, not measured joint motion.
- `E002_Previsualization_Index.html`: local offline frame selector and scene/shot directory (textual planning records only).
- `generated/verification.json`: validation results and limits.
- `pipeline/design_locks.json`: existing original Krishna/Shiva design references per user's instruction. Ammamma's design awaits explicit art approval; other characters' exact independent sheets are being handled separately. This file is **not** an actual approval manifest.
- `pipeline/build_frame_catalog.py`, `pipeline/e002_shot_plan.py`: reproducible builders. Run `python3 pipeline/build_frame_catalog.py --source canonical_repo/story/original --out generated` after restoring the complete canonical Git tree. Add `--verify-only` to validate existing records.
- `pipeline/validate_actual_images.py`: future preflight/picture artifact verification, fail-closed when explicit approved character references/assets are missing. Requires an actual user approval receipt and exact local sheet / renderable asset hashes for every required visible identity. It verifies existence/hashes, 3,600 separately materialized PNGs in vertical ratio, correct frame order, and deliberate-hold justification for duplicate content. It cannot verify aesthetic or action quality or provide authorization. Human visual approval is separate.

## Order of operations

1. Prepare distinct character sheets and approve each required on-screen design; preserve exact approved Krishna and Shiva identities. Resolve exact native renderable assets and environmental/prop references. Approved hand design is not the same as approved whole character/body motion.
2. Lock story, measured audio/voice timing, character designs, scene/prop geometry, and continuity. Update E002 proposed blocking after reviewing screenplay and actual native hand/cloth constraints. The original script and prior reference branches remain untouched.
3. After actual character approval, generate **one actual individual storyboard PNG per 24 fps frame**. E002 requires exactly F0001 through F3600; each record stores the required image path. Inspect all shots and transition frames (cloth, anatomy, gaze, actual prop grip, right wrist, no sip later, exact S2→S3 seam). Physical and visual quality must be verified, not claimed by file count alone.
4. Validate actual image artifacts plus source identities; show the visual storyboard before animation. A held pose can yield visually identical frames, but must be intentionally and explicitly approved, not fake keyframe copies.
5. Only after the user's actual storyboard approval begin animation work. No new visual style, full render, paid API or synthetic voice was used here.

## Known E002 blockers

Krishna arrival dhoti cross-layer contacts, more natural Ammamma face/hair/acting, actual right-wrist thread retie/tightening, physical hair touch, pot lid/boil and later milk leveling/cup readability remain source tasks. The existing 480p review was rejected. New cloth-safe local checks do not establish visual approval. Preserve the user-locked original Krishna/Shiva design; Ammamma character sheet and all remaining visual identity sheets precede actual storyboard imagery.

## Delivery layout

The series catalog is split into four independent episode packs (001–027, 028–054, 055–081, 082–108) for manageable mobile access. Each contains the global manifest and QA, scripts, that range's exact canon script JSON and per-episode frame records. E002 standalone pack contains its source, metadata, all 3,600 frame records, 57 planned shot cards, CSV, viewer and gate. No video or claimed storyboard images included.
