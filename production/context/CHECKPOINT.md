# ARKIES Code_Zero Checkpoint
- **Updated:** 2026-12-22T19:29:03Z
- **Branch / HEAD:** `dev/v1.2.0-resume` @ `80d4268` (9 dirty)
- **Index:** 226 files, 834 FTS5 chunks, 11 cache entries
- **Latest milestone:** [completed] Full 3600-frame E001 workprint rendered and QA-reviewed — technical_pass=true, 0/3600 visibility flags, plant_drift=0.00145, AV drift=0.0s, visual spot check clean
- **Next action:** User reviews Nirbala_E001_Workprint.mp4; approve 1080x1920 master or request shot notes

## Open Issues
- [#5 medium/user] E001 workprint rendered (3600f, 0 visibility flags, 0.0s AV drift); awaiting human audio/playback review before 1080x1920 master. (`renders/Nirbala_E001_Workprint.mp4`)
- [#4 low/art] Pre-existing vest() neckline/armhole trim ring visible on bare-chested Tata Rudrayya (from v1.2.0 baseline). (`src/costume.js`)
- [#2 medium/canon] Unresolved conflicts: later-episode sleeve actions, sandal staging (E015/E021/E058), ordinary vs ancient diya (E009/E054), Tata bell metal. (`story/conflicts.json`)

## Active Decisions
- **Context optimization:** Use tools/ctx/arkies_ctx.py (SQLite FTS5 + SHA-256 cache) and bash tools/ctx/recover.sh for all retrieval, QA, and checkpoints.
- **Single-version E001 render:** Do not mix cached ffmpeg 7.1.6 / Chromium 138 chunks with VM ffmpeg 6.1.1 / Chrome 158; run fresh clean E001 render via tools/render_studio.py when ready.
- **Baseline preservation:** Keep main, tag v1.2.0 (df815d6), baseline/approved.zip, and Krishna_360.html immutable; do all work on dev/v1.2.0-resume.

## Recent Milestones
- `80d4268` [completed] Full 3600-frame E001 workprint rendered and QA-reviewed
- `6e58f5f` [completed] Differentiate Ila and Tata Rudrayya body silhouettes
- `973f5f5` [completed] Code_Zero SQLite FTS5 context system verified + Option A fixes
