# ARKIES Animation Studio • 1.2.0

**Production checkpoint, 21 December 2026**  
Series • Adrishya Agni / అదృశ్య అగ్ని  
Editorial state • Krishna approved, cast studies and Episode 1 blocking under review.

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
