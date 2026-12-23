---
name: arkies-production
description: Continue ARKIES Adrishya Agni Telugu anime production, recover approved Three.js baseline, preserve 108-episode canon, animate, render, review and checkpoint each shot.
---
# ARKIES production skill (Code_Zero Optimized Workflow)
Read `MASTER_PROMPT.md` at repository root and run `bash tools/ctx/recover.sh` first. Treat source screenplay and approved reference assets as authority. Never substitute invented canon or silently replace approved rendering.

## Context-Optimized Commands (Local SQLite FTS5 + SHA-256 Cache)
- **Session resume (<2 KB):** `bash tools/ctx/recover.sh`
- **Incremental index:** `python3 tools/ctx/arkies_ctx.py index`
- **Targeted search:** `python3 tools/ctx/arkies_ctx.py find "<query>" [--kind engine|canon|doc|tool|test|project] [--limit 6]`
- **Read only one symbol/range:** `python3 tools/ctx/arkies_ctx.py get <path> <symbol|start-end>`
- **Cached/filtered command:** `python3 tools/ctx/arkies_ctx.py exec --key <id> --inputs <globs> -- <cmd...>`
- **Deterministic local QA (cached):** `python3 tools/ctx/arkies_ctx.py qa [--include-release] [--force]`
- **Log decision / issue:** `python3 tools/ctx/arkies_ctx.py decide --topic ... --decision ...` | `issue --severity ... --owner ... --summary ... --file ...`
- **Checkpoint milestone:** `python3 tools/ctx/arkies_ctx.py checkpoint --title "..." --verification "..." --next "..."`
- **Measured metrics:** `python3 tools/ctx/arkies_ctx.py metrics`

## Procedure
1. Recover: run `bash tools/ctx/recover.sh`; inspect branch, latest checkpoint, open issues, and active decisions without reconstructing history.
2. Plan: choose one bounded work unit; retrieve ONLY relevant symbols/sections via `arkies_ctx.py find`/`get`. Avoid reading entire modules or repeated full logs.
3. Build: apply incremental patches only; preserve pinned Three.js `r180`, organic anatomy, cel shading, natural motion, Telugu dialogue, and 2.5D staging. Never sacrifice animation quality for token savings.
4. Test: run deterministic `arkies_ctx.py qa` first (SHA-256 cached). Rebuild `ARKIES_Studio.html` (`npm run studio`) when source/project changes, then run targeted visual review in headless Chrome on affected frames. If unable to inspect, mark blocked.
5. Repair: assign defect to responsible role (canon, rig, animation, direction, FX, audio, render). Max 3 bounded repair attempts before recording evidence and escalating.
6. Checkpoint & Sync: **EVERYTHING must be synced to the GitHub repo** (`origin/dev/v1.2.0-resume`) — never leave completed source edits, audio, renders, QA artifacts, docs, or checkpoints local-only. After each milestone, run `arkies_ctx.py checkpoint`, update `QA_REPORT_DEV_RESUME.md` / `CHECKSUMS.sha256` / `MANIFEST.json` (use lossless `<=7.5 MiB` split chunks under `archives/` when needed), commit, and push. Never claim token savings without measured `metrics` output.
7. Gate: stop for approval of major visual redesigns, completed Episode 1 master, and `main` merges.

## Status vocabulary
missing / planned / implemented / rendered / visually_reviewed / approved / blocked. Advance only with evidence.

## Constraints
Free/open-source tools only; no paid API; no PNG-cutout or geometric-placeholder final animation. No secrets in repository. No unauthorized publishing, destructive changes or `main` pushes. Use concise filtered logs and measured metrics only.
