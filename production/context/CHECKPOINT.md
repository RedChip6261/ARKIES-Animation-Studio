# ARKIES Code_Zero Checkpoint
- **Updated:** 2026-12-22T18:12:42Z
- **Branch / HEAD:** `dev/v1.2.0-resume` @ `973f5f5` (5 dirty)
- **Index:** 226 files, 832 FTS5 chunks, 10 cache entries
- **Latest milestone:** [completed] Code_Zero SQLite FTS5 context system verified + Option A fixes — test_ctx 5/5 OK, QA 9/9 PASS (9/9 cache HIT), Option A visually verified
- **Next action:** Refine Ila/Tata body silhouettes or launch fresh 3600-frame E001 workprint render

## Open Issues
- [#3 low/render] Fresh single-version 3600-frame E001 workprint pending (~49-56 min @ 360x640, 24 fps on Chrome 158 + FFmpeg 6.1.1). (`tools/render_studio.py`)
- [#2 medium/canon] Unresolved conflicts: later-episode sleeve actions, sandal staging (E015/E021/E058), ordinary vs ancient diya (E009/E054), Tata bell metal. (`story/conflicts.json`)
- [#1 medium/art] Ila and Tata Rudrayya share common athletic body mesh; need female and elderly silhouette differentiation. (`src/cast.js`)

## Active Decisions
- **Context optimization:** Use tools/ctx/arkies_ctx.py (SQLite FTS5 + SHA-256 cache) and bash tools/ctx/recover.sh for all retrieval, QA, and checkpoints.
- **Single-version E001 render:** Do not mix cached ffmpeg 7.1.6 / Chromium 138 chunks with VM ffmpeg 6.1.1 / Chrome 158; run fresh clean E001 render via tools/render_studio.py when ready.
- **Baseline preservation:** Keep main, tag v1.2.0 (df815d6), baseline/approved.zip, and Krishna_360.html immutable; do all work on dev/v1.2.0-resume.

## Recent Milestones
- `973f5f5` [completed] Code_Zero SQLite FTS5 context system verified + Option A fixes
