# ARKIES Animation Studio • 2.0.0-cinematic (from 1.2.0 baseline)

**Production checkpoint, 23 December 2026**  
Series • Adrishya Agni / అదృశ్య అగ్ని  
Branch • `upgrade/cinematic-level4` (preserves `main` `df815d6` and `baseline/approved.zip` untouched)  
Editorial state • Approved Krishna baseline preserved. **15-second Level 4 Cinematic Benchmark (`BENCH15`) rendered, QA-verified (`12/12` pipeline stages passed), and visually APPROVED by user (23 December 2026)** — ready to expand to full Episode 1 / 108 chapters.

| Benchmark Deliverable | Path | Verified Specs |
|---|---|---|
| Level 4 MP4 (Default, **Approved**) | `renders/bench/BENCH15_Cinematic_L4.mp4` | `1080×1920`, `24 fps`, `360f`, `15.00 s`, H.264 `yuv420p` CRF 17 `slow` (from `1620×2880` 1.5× SSAA lossless PNGs), AAC 48 kHz `194 kbps`, 21.49 MB, SHA-256 `b29e97dadc23…` — [Google Drive copy](https://drive.google.com/file/d/1funmv4A1Xf3_QWyyEhlCo8GN7m7_rr2L/view?usp=drivesdk) |
| Contact Sheet (L4) | `renders/bench/BENCH15_Cinematic_L4.contact.jpg` | Visually inspected & approved across all 4 shots |
| Level 1 Draft Contact | `renders/bench/BENCH15_draft_L1.contact.jpg` | Used for framing & Agni FX tuning prior to L4 |
| Motion Diagnostics | `renders/bench/BENCH15_Cinematic_L4.tracks.json` | 360 pose samples, `Inspect [] actor changes 0` |
| Technical QA | `renders/bench/BENCH15_Cinematic_L4.qa.json` | `technical_pass: true`, `errors: []`, `capture_duplicate_at: []` |

The first archived release is the signed-off Sunforge kit. Its 604-frame re-render matched the supplied MP4 byte for byte. The exact input ZIP, buildable source and viewer are retained. The interactive editor in this release is a new branch of the same geometry and shading pipeline. It includes a separate character performance sequence and editable direction for E001. Changes are local unless exported.

| Area | Evidence | Limit |
|---|---|---|
| Approved motion | qa/reference/QA_REPORT.json | Reproduction evidence applies to the original kit |
| Cast | qa/cast/ | Six additional designs require approval |
| Motion | qa/performance.json and qa/contacts.json | Selected constraints and surfaces |
| World | src/places.js | Twelve sets including the original terrace |
| Editorial | projects/E001.json | 54 proposed cuts in 150 seconds |
| Audio | audio/voices/E001.m4a, E001.json | Archived full mix and estimated phrase timing |
| Story | story/QA.json | 108 scripts, 324 scenes, 972 source beats |
| Editor | qa/ui/smoke.txt | Linux Chromium and two viewport sizes |
| Batch export | qa/regression_current.txt and qa/ui/queue.txt | Standalone queue JSON, optional loopback worker |
| Actor contact | qa/writing.json and qa/grasp.json | Dedicated tests for the register and loose saffron hem |
| Camera | qa/look/ | Defocus, focus offset, roll and glow remain optional |
| Exchange | qa/blender/report.json | Actor surfaces, camera, joint paths and first-sample colours |
| Episode excerpt | qa/episode/Nirbala_Test_15s.mp4 | 360 × 640, 24 fps. Prior cut with 21-line source mix |
| Episode 1 | qa/E001-motion.json | Full timeline checked as poses. Final production acceptance pending |
| Episodes 2–108 | story/original/ | Scripted and browsable. No automatic casting |

The production checklists in NEXT_TASKS.md and KNOWN_ISSUES.md travel with the source. Only the original benchmark has user approval. A new chat can resume from this archive without rebuilding the approved model.

## Resume Episode 1

The reviewed minute covers pictures 0–1439 at 24 fps. The picture cache includes 1680 contiguous verified pictures of 3,600 (70 s). The first 60 s have separate audio, decode and visibility checks. The partial cache beyond that range is for continuation. Read [production/README.md](production/README.md) and run `python3 tools/recover.py --check`. The approved benchmark and the underlying story files remain unchanged.

The two camera corrections are shown in qa/episode/Camera_review.mp4. The new seam tests cover actor anchors and a wrist at selected cut boundaries. Approval of acting, crowd work, facial contact and the production master is outstanding.
