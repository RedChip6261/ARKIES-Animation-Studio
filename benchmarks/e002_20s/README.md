# ARKIES E002 — 20-second native-24 benchmark (review candidate)

**Status: NOT APPROVED — owner review required. The full 150-second episode was not rendered.**

This folder is the recovery and review package for the `render/e002-benchmark20-native24` branch. It preserves all CodeZero branches, does not touch the existing Freebuff branch, and starts from `codezero/seated-coherent-garment-rebuild` at `efd06fc`, then fast-forwards before publication to the latest head of that branch, `8b914c8`. The 21 commits between them only add seated-contact QA scripts, QA JSON and a RED report under `tools/e002/seated_contact/coherent_rebuild/`; they do not change the render pipeline, screenplay, dialogue, project or asset files used here.

## Deliverable

| Item | Value |
|---|---|
| Video | `ARKIES_E002_BENCH20_Native24_LowRes.mp4` |
| Picture | 270×480, H.264 High, yuv420p, 24 fps constant, 480 frames, 20.000 s |
| Audio | AAC, 48 kHz mono, 20.000 s, exact original Telugu master crop for source 16.0–36.0 s |
| SHA-256 | `42817a6213395ff1008a8c24882c2d8944b351dfb266b932476411dea19f0194` |
| Source clock | 16.000–36.000 s = 24 fps frames 384–863 (episode ticks 768–1727 of the 48 Hz project) |
| Shots | Cuts 4, 5, 6, 7, 8, 9 (all six shots inside the 20 s window) |
| Dialogue | D03 by Ammamma and D04 by Krishna; original recorded takes, no new voice, no music added |
| Render | Blender 4.3.2, Cycles CPU, 4 samples, denoise off, one native render per output frame (48 Hz project sampled every second tick) |
| No upscale | No resizing, interpolation or substituted footage. Every output frame is a native render at 270×480. |
| Approval | Review candidate only. See `shot_inspection.md`. |

## Source and recovery

- **Screenplay:** `story/original/episode_002.json`, SHA-256 `66e655a1717cbaa055786a97df7fa55d37d7d1f7dc4bb37b03357d651607432c`. Unchanged.
- **Telugu master:** `audio/voices/E002/E002_dialogue_150s_48kHz_mono.flac`, SHA-256 `284efec7de3f23cf87b5bbc2acc7cb49d54d7338fb7b94d6fe387ae048f17a2d`. The MP4 audio is samples 768000–1728000 of this file, with the existing Unicode Telugu ASS captions.
- **Benchmark E definition:** `tools/e002/master_diagnostic_plan.json` → `diagnostics.E` = source frames 384–864, exactly 480 frames. This is the existing 20-second E gate for the episode, not a new edit.
- **Render source:** the tracked Blender pipeline at `efd06fc`, unchanged at `8b914c8`: `tools/blender/shot.mjs` → `tools/blender/open_cache.py` → `tools/e002/render_set.py`, driven by `tools/e002/render_master_ranges.sh`. The editable staged scene for each range is saved as `staged.blend` by the pipeline. `projects/E002_staging_review.json` was regenerated with `node tools/e002/build_direction.mjs` before rendering; its SHA-256 is recorded in `technical_qa.json`. Run that command before reproducing the render.
- **Branches:** all 46 pre-existing remote branches are untouched, including `main`, both backups, and every `codezero/*` branch. CodeZero pushed newer heads while this benchmark rendered: `codezero/e002-native-source-handoff` at `d5c9fa8`, `codezero/e002-representative-native-benchmark` at `ee3d537`, `codezero/e002-native-scene1-production` at `9b4f7f2`, `codezero/e002-scene3-native-staging` at `0a37459`, `codezero/e002-krishna-arrival-rig-review` at `3ddb01a`, and `codezero/e002-scene2-native-portrait-source` at `56d3915`. They remain on their own branches, unchanged. The local Freebuff branch `freebuff/cb1d3684ff134aa03094cafe` (head `f092860`) was not modified. Details and all SHAs are in `recovery_manifest.json`.
- **No paid APIs:** the render used free, open-source Blender, FFmpeg, Python, Node and existing repository assets only.

### Source gap found during recovery

CodeZero's `codezero/e002-native-source-handoff` branch (`d5c9fa8`) now holds a handoff README, dependency list and `source_bundle_manifest.json` for four exact native `.blend` sources. The verifier expects a source ZIP with SHA-256 `a8c0d2328401c7ffaae3cdfa7c7b8a3d5167647877bf0d1c213c682099ebf37f`. That ZIP is **not on GitHub**: it is not on any branch or tag, the releases API returns no assets, and the 189 Actions artifacts end at `2026-12-25T17:16:57Z` with no matching source/handoff/ZIP/bundle/blend artifact. Only the five small manifest and verification files are in Git.

The four native sources listed in that manifest are:

| Source file | Frames | Bytes | SHA-256 |
|---|---:|---:|---|
| `E002_Coherent_LiveSurface_Refined_Review.blend` | 1–216 | 11,767,557 | `53ba0c9a6faeb9d0dca61b6e092e364b73519f753b4490dd903a248bc6e87302` |
| `E002_Native_Pour_Final_Review.blend` | 1–96 | 9,248,939 | `e86b49936d65c76a9d0432f775f4d6ca7c8c177fdd344b371ccad556353fcc70` |
| `E002_Organic_Arm_Contact_Final_Review.blend` | 25–120 | 8,832,922 | `929729149fe81c7d8bda874af519f98f57d6e5502cc417fbb4657ab5b322be95` |
| `E002_Cup_Handoff_Sip_Final_Review.blend` | 18–144 | 9,820,465 | `4d42a8231dd73ae1d8c20b4c1fe682bbf359dd416b04efb0353d6fb619e3381b` |

The only `.blend` tracked in Git is `tools/e002/assets/lakshmi/Lakshmi_draft.blend`, which the tracked pipeline uses to build the staged Ammamma source.

Therefore this benchmark uses the **actual tracked and reproducible Blender source pipeline at efd06fc (unchanged at 8b914c8)**. It does **not** use or claim the four native handoff sources, which cannot be opened from GitHub alone. **To produce a native-source benchmark from those files, the owner must provide the exact source ZIP with the SHA-256 above.** No substitute asset was inserted to hide this gap.

### Owner decisions before the next render

- **Source pack:** supply the exact handoff ZIP above if the next benchmark must render from the four native `.blend` files.
- **D03 hand wording:** the handoff README states that the supplied D03 audio says "left hand" while the approved wrist continuity is right. Request a corrected Telugu recording before the final dialogue pass. No audio or text was changed here.
- **No sip:** the handoff README states that the cup sip must not go into the canonical episode. This 16–36 s window contains no sip action.

## Inspection result

All six shots were inspected on ordered contact sheets, cut-boundary frames and native-pixel dialogue crops. See `shot_inspection.md` and `sheets/`.

Main findings that keep this at **not approved**:

1. **D03 staging:** Ammamma's line starts at 19.567 s while she is still turned away placing the pot. Her face is not visible for about the first 1.2 s of the line.
2. **Caption contrast:** the Telugu caption crosses Krishna's white dhoti in the opening part of cut 6 (and briefly in cut 7), reducing readability.
3. **Preview noise:** 4 samples without denoise at 270×480 leaves heavy grain, especially on skin and dark areas.
4. **Finger readability:** no clear extra, missing or detached fingers were seen, but fine separations are not reliably readable at this resolution.

Positive checks: 480 decoded frames, 480 unique decoded frame hashes, uniform 24 fps PTS, no black frames; captions are shaped Telugu script; Krishna's D04 mouth movement is visible in native-pixel crops; wrist contact, costume and props continue across cut boundaries.

## Files

| Path | Purpose |
|---|---|
| `ARKIES_E002_BENCH20_Native24_LowRes.mp4` | Final review candidate |
| `shot_inspection.md` | Per-shot findings for hands, attire, contact, lips and continuity |
| `technical_qa.json` | Verified media, cadence, audio, hashes and all nine range receipts |
| `recovery_manifest.json` | Branch/commit preservation record, tracked source and external-library gap |
| `verify_benchmark.py` | Re-runs the media/receipt/audio checks |
| `sheets/cut_04.jpg` … `cut_09.jpg` | Ordered contact sheets from the encoded per-shot clips |
| `sheets/dialogue_crops_*.png` | Native-pixel crops used for the lips check |
| `sheets/manifest.json` | Source frame numbers and times for every sheet image |
| `logs/verify.log` | Output of the final verification run |
| `logs/assembly_manifest.json` | Range hashes and final file hash at assembly time |

## Reproduce

Use a fresh output folder for each range group. `render_master_ranges.sh` writes `group.tsv` inside its output folder; parallel jobs must use separate output folders.

```bash
node tools/e002/build_direction.mjs
export E002_WIDTH=270 E002_HEIGHT=480 E002_SAMPLES=4 E002_DENOISE=0
export E002_BLENDER_THREADS=2
export ARKIES_LAKSHMI_BLEND="$PWD/tools/e002/assets/lakshmi/Lakshmi_draft.blend"

# For group 0..5, use a separate output folder per group.
bash tools/e002/render_master_ranges.sh /absolute/out/group_0 E 0 6
# Copy all cut*/shot.mp4 and cut*/receipt.json into one ranges folder, then:
python3 tools/e002/assemble_master_diagnostics.py /absolute/ranges /absolute/assembled --ids E --width 270 --height 480
# E_after.mp4 is the captioned benchmark. The optional side-by-side comparison step
# needs an FFmpeg drawtext font; it was not available in this environment.
python3 benchmarks/e002_20s/verify_benchmark.py --ranges /absolute/ranges \
  --video /absolute/assembled/E_after.mp4 --out /tmp/technical_qa.json
```

Required Python packages for verification: Pillow, NumPy, SciPy. Blender 4.3.2, Node 22+ and FFmpeg with libass/Noto fonts are needed for rendering. The existing pipeline also calls `python`; a `python3` symlink is needed if only `python3` is installed.

## Approval gate

Only the owner can approve the benchmark. After approval, and only after the source-gap, D03 wording and inspection defects are resolved, a separate full-episode plan can start. Do not render the 150-second episode from this candidate.
