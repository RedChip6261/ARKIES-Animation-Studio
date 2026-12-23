# ARKIES — Adrishya Agni (`PROJECT_STATE.md`)

**Role:** Code_Zero (Technical Director / Production Lead)
**Date:** 2026-12-22
**Current Gate:** Gate 0 — Recovery & Baseline Verification
**Gate Status:** `blocked` (awaiting existing repository, benchmark assets, and authoritative screenplay canon)

## Skill & Instruction Authority
- `arkies-production` skill: activated/saved in Antigravity skills registry and present at [.agent/skills/arkies-production/SKILL.md](file:///home/antigravity/ARKIES_Antigravity/.agent/skills/arkies-production/SKILL.md).
- Master prompt: read completely at [MASTER_PROMPT.md](file:///home/antigravity/ARKIES_Antigravity/MASTER_PROMPT.md).
- Package README: read at [README.md](file:///home/antigravity/ARKIES_Antigravity/README.md) (explicitly confirms the master package does not contain the engine, screenplay, or benchmark assets).

## Verified Inventory (Present)
| File | Size (bytes) | SHA-256 | Status |
|---|---:|---|---|
| `/home/antigravity/upload/0fa5996b-37bb-4a0e-8eed-1b0751b39e63/ARKIES_Antigravity_Master_Package-jrver8.zip` | 6,291 | `d0fac075d8bdbb2968809c859cf0142c9c0a485f21bcf068ea07e20e62c3378e` | verified |
| `/home/antigravity/ARKIES_Antigravity/MASTER_PROMPT.md` | 6,429 | `b0c10a98162a90c49151c1b584cd8a97ad658fbc36b1d53e919bf15d6ac5ae65` | verified |
| `/home/antigravity/ARKIES_Antigravity/README.md` | 577 | `430a739567d4c5180af315c7635fd555e5bbb6638d53b8e45e996dbb00c7e470` | verified |
| `/home/antigravity/ARKIES_Antigravity/.agent/skills/arkies-production/SKILL.md` | 2,643 | `43670c085095225551eebaa5a45e004717bd91ec6b8d49fe1dacb85c68a51fc8` | verified |

## Missing Authoritative Assets (Required to Proceed)
All items below are `missing` from `/home/antigravity` (no Git repo present, no connected GitHub or Google Drive plugins):
- Existing Git repository (and checkpoint/commit history)
- `ARKIES_Studio_v1.2.0.zip` (existing engine source & pinned Three.js r180 baseline)
- `ARKIES_Krishna_3D_Kit.zip` (approved Krishna 3D character kit)
- `Krishna_Sunforge_3D.mp4` (approved animation benchmark video)
- `Krishna_Model_Check.jpg` (approved model check reference)
- `Krishna_360.html` (approved 360° turnaround viewer)
- `Adrishya_Agni_Complete_Screenplay.md` / `.pdf` / `.html` (authoritative screenplay)
- `Adrishya_Agni_108_Episodes_2m30s.pdf` (authoritative 108-episode breakdown)
- Existing Episode 1 work/checkpoints (previous report mentions 60/150 seconds — unverified)
- Existing `CANON_INDEX.json` and prior manifests (not generated yet; canon is missing)

## Environment Status
- **OS:** Linux (Ubuntu 24.04), 4 vCPU, 15 GiB RAM, 85 GiB free disk
- **GPU:** None detected (`/dev/dri` absent; CPU-only / software WebGL via SwiftShader if Chrome runs headless)
- **Git:** `/usr/bin/git`
- **Node.js:** `v22.23.5` (`/opt/nvm/current/bin/node`, `npm` present)
- **Python:** `3.12.16` (`/opt/pyenv/shims/python3`)
- **Playwright:** installed (`/opt/pyenv/versions/3.12.16/lib/python3.12/site-packages/playwright/__init__.py`)
- **Google Chrome:** `158.0.8127.36` (`/usr/bin/google-chrome`)
- **FFmpeg:** `missing` (not installed yet; free install available via `sudo apt-get install ffmpeg` once authorized / resuming build)
- **Blender / Krita:** `missing` (optional for asset authoring)

## Policy Guardrails Observed
- Did **not** run `git init` or scaffold a replacement engine.
- Did **not** invent missing assets, `CANON_INDEX.json`, chapter titles, or Episode 1 dialogue.
- Did **not** advance any production or QA gate past `blocked`.

## Next Action
1. User provides the missing archives (upload to chat), or connects GitHub / Google Drive plugins so the existing repo, screenplay, and benchmark assets can be recovered.
2. Once recovered: inventory all source files and hashes, verify/create recovery branch (without touching `main`), install free dependencies (`ffmpeg` if needed), verify Three.js version and existing tests, and reproduce the unchanged Krishna benchmark before any code modifications.
