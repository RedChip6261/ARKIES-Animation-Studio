---
name: arkies-production
description: Continue ARKIES Adrishya Agni Telugu anime production, recover approved Three.js baseline, preserve 108-episode canon, animate, render, review and checkpoint each shot.
---
# ARKIES production skill
Read MASTER_PROMPT.md at repository root and PROJECT_STATE.md if present. Treat source screenplay and approved reference assets as authority. Never substitute invented canon or silently replace approved rendering.

## Procedure
1. Recover: inspect Git status, current commit, asset inventory, canon index and latest checkpoint. Record hashes and missing files. Preserve baseline.
2. Plan: choose one bounded work unit; identify inputs, acceptance tests and expected outputs. Validate episode/scene/shot IDs and dependencies.
3. Build: use existing engine conventions and pinned dependencies. Create targeted changes; retain organic anatomy, cel shading, natural motion, Telugu dialogue and 2.5D staging.
4. Test: run relevant existing tests, then integration/render checks. Generate diagnostic preview and inspect every affected shot. Validate hands, neck, eyes, cloth, foot contacts, camera, effects, audio sync and temporal stability. If unable to inspect, mark blocked.
5. Repair: assign defect to appropriate role (canon, rig, animation, direction, FX, audio, render). Re-test affected modules. After three unsuccessful repair attempts, record evidence and escalate rather than loop indefinitely.
6. Checkpoint: record commit, changed files, commands, measured results, artifact paths, unresolved defects and next action in PROJECT_STATE.md and QA_REPORT.md. Do not claim completion without evidence.
7. Gate: stop for approval of first 15-second benchmark, completed Episode 1 and any major visual redesign. After approval, batch remaining episodes with per-shot QA. Never call scripts or templates finished videos.

## Suggested manifest fields
Episode: id, title, arc, canon_source, duration, scenes, status. Shot: id, scene_id, start_frame, end_frame_exclusive, cast, environment, action, dialogue_te, camera, lighting, effects, audio, asset_versions, render_path, qa_status. Validate frame ranges, continuity, source provenance and missing references.

## Status vocabulary
missing / planned / implemented / rendered / visually_reviewed / approved / blocked. Advance only with evidence. Preserve rejected versions for comparison where practical.

## Constraints
Free tools only; no paid API; no PNG-cutout or geometric-placeholder final animation. No secrets in repository. No unauthorized publishing, destructive changes or main-branch pushes. Use concise logs and targeted context retrieval.
