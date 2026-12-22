# ARKIES Code_Zero Checkpoint
- **Updated:** 2026-12-22T18:44:48Z
- **Branch / HEAD:** `dev/v1.2.0-resume` @ `6e58f5f` (7 dirty)
- **Index:** 226 files, 833 FTS5 chunks, 11 cache entries
- **Latest milestone:** [completed] Differentiate Ila and Tata Rudrayya body silhouettes — QA 9/9 PASS (py_tests HIT), ila=52735/tata=47934 verts, turnarounds visually verified
- **Next action:** Run fresh single-version 3600-frame E001 workprint render (Chrome 158 + FFmpeg 6.1.1)

## Open Issues
- [#4 low/art] Pre-existing vest() neckline/armhole trim ring visible on bare-chested Tata Rudrayya (from v1.2.0 baseline). (`src/costume.js`)
- [#3 low/render] Fresh single-version 3600-frame E001 workprint pending (~49-56 min @ 360x640, 24 fps on Chrome 158 + FFmpeg 6.1.1). (`tools/render_studio.py`)
- [#2 medium/canon] Unresolved conflicts: later-episode sleeve actions, sandal staging (E015/E021/E058), ordinary vs ancient diya (E009/E054), Tata bell metal. (`story/conflicts.json`)

## Active Decisions
- **Context optimization:** Use tools/ctx/arkies_ctx.py (SQLite FTS5 + SHA-256 cache) and bash tools/ctx/recover.sh for all retrieval, QA, and checkpoints.
- **Single-version E001 render:** Do not mix cached ffmpeg 7.1.6 / Chromium 138 chunks with VM ffmpeg 6.1.1 / Chrome 158; run fresh clean E001 render via tools/render_studio.py when ready.
- **Baseline preservation:** Keep main, tag v1.2.0 (df815d6), baseline/approved.zip, and Krishna_360.html immutable; do all work on dev/v1.2.0-resume.

## Recent Milestones
- `6e58f5f` [completed] Differentiate Ila and Tata Rudrayya body silhouettes
- `973f5f5` [completed] Code_Zero SQLite FTS5 context system verified + Option A fixes
