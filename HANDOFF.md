# ARKIES Animation Studio — Agent Handoff Guide

This document lets any AI coding/production agent (ChatGPT, Claude, Gemini, Antigravity, or local engineer) resume **Adrishya Agni (అదృశ్య అగ్ని)** cleanly without rebuilding from scratch.

## 1. Quick Resume Checklist
```bash
git clone https://github.com/RedChip6261/ARKIES-Animation-Studio.git
cd ARKIES-Animation-Studio
git checkout dev/v1.2.0-resume

# Install JS build deps (esbuild) & run fast context recovery
npm ci
bash tools/ctx/recover.sh
python3 tools/ctx/arkies_ctx.py qa
```
> Read [PROJECT_STATE.md](PROJECT_STATE.md), [MASTER_PROMPT.md](MASTER_PROMPT.md), and [.agent/skills/arkies-production/SKILL.md](.agent/skills/arkies-production/SKILL.md) before making changes.

## 2. Important Protection Rules
- **NEVER** overwrite `main` or tag `v1.2.0` (`df815d6`) or delete `backup/pre-sync-20261223`.
- **NEVER** modify `baseline/approved.zip`, `Krishna_360.html`, `renders/Nirbala_Opening_60s.mp4`, or original `audio/voices/E001.m4a`.
- **NEVER** move existing files in `src/`, `projects/`, `audio/`, `story/`, `tools/` in ways that break imports or `tools/test.mjs` invariants.
- **Free/open-source tools only.** No paid APIs, no unauthorized Drive uploads, no fabricated canon or fake assets.
- **Always visually inspect rendered frames** after shader/VFX/rig edits before claiming a visual fix passed.
- **ALWAYS sync everything to the GitHub repo** (`origin/dev/v1.2.0-resume`): every completed code change, audio file, render/preview, QA report, checkpoint, doc, and archive must be committed and pushed (with `CHECKSUMS.sha256` and `MANIFEST.json` kept up to date; split files `>50–75 MiB` or for Antigravity uploads into `<=7.5 MiB` lossless chunks under `archives/`).

## 3. Repository Map (Preserved Paths)
| Path | Contents |
|---|---|
| `src/` | Three.js `r180` WebGL2 engine (`arms`, `cast`, `company`, `costume`, `drape`, `effects`, `groom`, `optics`, `places`, `weave`, ...) |
| `ARKIES_Studio.html` | Built standalone studio bundle (`npm run build:studio`, `5.22 MB`) |
| `Krishna_360.html` | Immutable approved Krishna turnaround benchmark |
| `baseline/approved.zip` | Frozen Sunforge benchmark kit |
| `projects/E001.json` | Episode 1 editorial timeline (54 cuts, 150s, courtyard + Pallavapadu village lane) |
| `story/` | Canon 108 episodes (`324` scenes, `972` beats), `story/original/`, `story/conflicts.json` |
| `CHARACTER_BIBLE.json`, `WORLD_BIBLE.json`, `EPISODE_INDEX.json` | Series bibles & episode index |
| `audio/` | `mix.py`, `voices/` (original), `voices_v2/` (superseded rubberband), **`voices_v3/` (active: `te-IN-MohanNeural` Krishna)**, `rebuild_e001_audio_v3.py` |
| `renders/` | `Nirbala_Opening_60s.mp4`, `Nirbala_E001_Workprint.mp4`, contact sheets, v2 showcase |
| `qa/` | Automated audit JSONs, `qa/v3_1080p_frames/` (11 verified 1080p frames), `qa/runtime_proof/` |
| `tools/` | `render_studio.py`, `render_e001_1080p48.sh`, `test.mjs`, `recover.py`, `verify_release.py`, `ctx/` (SQLite FTS5 system) |
| `archives/` | `antigravity_master_package/` (original historical files + Drive `manifest.tsv`), `RELEASE_CHECKSUMS.sha256` |
| `scripts/` | Cross-platform split archive reconstructors (`reconstruct.sh`, `reconstruct.bat`, `reconstruct.ps1`) |
| `production/context/` | `arkies_index.db` (FTS5), `CHECKPOINT.md`, `SESSION_STATE.json` |
| `PROJECT_STATE.md`, `HANDOFF.md`, `MANIFEST.json`, `CHECKSUMS.sha256` | Full continuity & integrity records |

## 4. Dependencies
- **Node.js 22+:** `npm ci` (`esbuild 0.25.10`, `three r180` vendored)
- **Python 3.12+:** `playwright` (Chromium headless), `numpy`, `scipy`, `soundfile`, `edge-tts`, `demucs` (`htdemucs`, optional for stem re-separation)
- **System:** `ffmpeg` / `ffprobe` (`6.1.1+`), Google Chrome / Chromium (SwiftShader WebGL2 on CPU-only VMs)

## 5. Build, Verify & Render Commands
```bash
# Rebuild studio bundle after editing src/ or projects/
npm run build:studio

# Fast incremental Code_Zero QA (9 checks, SHA-256 cached)
python3 tools/ctx/arkies_ctx.py qa

# Context search (avoid reading whole files)
python3 tools/ctx/arkies_ctx.py find "glimmer"
python3 tools/ctx/arkies_ctx.py checkpoint --title "..." --verification "..." --next "..."

# Resumable 1080x1920 @ 48 fps E001 v3 master render (chunked, safe for timeouts)
# Measured CPU SwiftShader speed (4 vCPU): ~2.6s/frame (~5.1h total); always use --workers 1
bash tools/render_e001_1080p48.sh 520

# Verify v3 audio master compatibility
python3 -c "import sys,json; from pathlib import Path; sys.path.insert(0,'audio'); import mix; m=json.load(open('audio/voices_v3/E001.json')); print(mix.find_master(Path('audio/voices_v3'),'E001',7200,m['dialogue'])[1])"
```

## 6. Reconstructing Large / Split Archives
All large archives and `≤7.5 MiB` lossless split chunks are committed directly inside Git (no Git LFS or `uploads.github.com` Release download required):
- `archives/split_v1.2.0/ARKIES_Studio_v1.2.0.part_000.bin` .. `part_013.bin` (`98.62 MiB` reconstructed)
- `archives/stems/ARKIES_E001_Demucs_Stems.tar.gz` (`34 MiB` isolated vocal/instrumental stems)
- `archives/qa_passes/ARKIES_QA_Pass_Captures.tar.gz` (`14 MiB` historical visual QA frames)

```bash
# Linux / macOS / Android Termux:
bash scripts/reconstruct.sh archives/split_v1.2.0

# Windows CMD:
scripts\reconstruct.bat archives\split_v1.2.0

# Windows PowerShell:
powershell -ExecutionPolicy Bypass -File scripts\reconstruct.ps1 -Dir archives\split_v1.2.0
```
Expected `ARKIES_Studio_v1.2.0.zip` SHA-256: `7a423bcfd4142c0127850bfb0bf1b3c9f24cd45fd4d062677ab46e3ce37ba4ab`.

## 7. Next Development Tasks (In Order)
1. Render & deliver `renders/Nirbala_E001_v3_Showcase_48fps.mp4` (~12.8s @ `540×960 / 48 fps`, muxing `audio/voices_v3/E001.m4a`) covering: Krishna speaking (`384..552`), Shiva 3D stone mandala (`796..892`), village lane (`2480..2576`), dust wipe wisps (`5500..5610`), Krishna wrist seal spark (`6536..6680`).
2. After user approves v3 showcase, complete `bash tools/render_e001_1080p48.sh` (`7,200f @ 1080×1920 / 48 fps`).
3. Fix cosmetic Issue `#4` (Tata `vest()` neckline/armhole trim ring) if requested.
4. Expand cast staging, voices, and camera direction for Episodes `E002–E108` from `story/original/`.

## 8. Quality Acceptance Bar
- All `tools/test.mjs` canon invariants passing (54 E001 cuts; `stoneGlow` never on `motion === 'stone'`; `glimmer` only `start >= 6474` on `krishna`; no `prints` before `5500`).
- Zero Chrome console/page errors; `0` visibility flags; grounded foot plant drift `< 0.01`; AV drift `0.0s`.
- Natural native Telugu male voice for Krishna (`te-IN-MohanNeural`, zero clipping, `max_volume <= -1.0 dBTP`).
- Real depth-occluded 3D VFX (never flat 2D overlays pasting over limbs/sky).
