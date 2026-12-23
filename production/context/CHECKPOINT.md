# ARKIES Code_Zero Checkpoint
- **Updated:** 2026-12-23T07:44:48Z
- **Branch / HEAD:** `dev/v1.2.0-resume` @ `5b607f8` (20 dirty)
- **Index:** 229 files, 849 FTS5 chunks, 11 cache entries
- **Latest milestone:** [completed] Fix & audit KNOWN_ISSUES: Tata trim/arms, IK guards, 3D occlusion sweep, editorial & portability audits — npm run studio PASS (5223094B); arkies_ctx qa 9/9 PASS; 54-cut occlusion/IK sweep 0/54 warnings; editorial audit 54 cuts/21-21 alignment OK; Tata & E001 tight crops visually verified
- **Next action:** Render & push Nirbala_E001_v3_Showcase_48fps.mp4 for real-time review of walk + dust wipe + te-IN-MohanNeural Krishna voice.

## Open Issues
- [#5 medium/user] E001 workprint rendered (3600f, 0 visibility flags, 0.0s AV drift); awaiting human audio/playback review before 1080x1920 master. (`renders/Nirbala_E001_Workprint.mp4`)
- [#4 low/art] Pre-existing vest() neckline/armhole trim ring visible on bare-chested Tata Rudrayya (from v1.2.0 baseline). (`src/costume.js`)
- [#2 medium/canon] Unresolved conflicts: later-episode sleeve actions, sandal staging (E015/E021/E058), ordinary vs ancient diya (E009/E054), Tata bell metal. (`story/conflicts.json`)

## Active Decisions
- **git-sync-policy:** Everything (source edits, audio, renders, previews, QA reports, docs, checkpoints, archives) must be synced to origin/dev/v1.2.0-resume with updated CHECKSUMS.sha256 and MANIFEST.json; split large files <=7.5 MiB when required.
- **Context optimization:** Use tools/ctx/arkies_ctx.py (SQLite FTS5 + SHA-256 cache) and bash tools/ctx/recover.sh for all retrieval, QA, and checkpoints.
- **Single-version E001 render:** Do not mix cached ffmpeg 7.1.6 / Chromium 138 chunks with VM ffmpeg 6.1.1 / Chrome 158; run fresh clean E001 render via tools/render_studio.py when ready.
- **Baseline preservation:** Keep main, tag v1.2.0 (df815d6), baseline/approved.zip, and Krishna_360.html immutable; do all work on dev/v1.2.0-resume.

## Recent Milestones
- `5b607f8` [completed] Fix & audit KNOWN_ISSUES: Tata trim/arms, IK guards, 3D occlusion sweep, editorial & portability audits
- `44bd960` [completed] Persist mandatory GitHub sync policy in skill, handoff docs, and decision log
- `db9b548` [completed] Complete GitHub sync: split v1.2.0 archive, demucs stems, QA captures, manifest & checksums
- `b444282` [syncing] Complete GitHub synchronization (archives, QA frames, reconstruct scripts, continuity docs, release)
- `46c8ec4` [completed] E001 v3: native Telugu male Krishna voice & depth-occluded VFX (46c8ec4)
- `1d5a7ae` [completed] E001 v2 audio (demucs+male Krishna+score), village staging, props & 1080p VFX verified
