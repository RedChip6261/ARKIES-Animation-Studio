# Ammamma localized organic wrist and forearm recovery

**Scope: user requested fuller natural wrists and forearms near the bangles. This is an isolated anatomy/motion review, not final episode approval.**

Preserved exact previous six-second native source `E002_V11_Krishna_Wrist_Yarn_Candidate.blend` SHA-256 `b8a9041bfdfbcda14c575fc7b6e6e4f3ce47413cb07af2562728b18bc3914d29` from commit `0f899561bc4405eb6c92bde7396a80fc2c196996`. Root cause: previous local anatomy sculpt intentionally tapered forearm expansion to zero around the original small bangle; linear armature skinning collapsed the skin cross-section at full flexion. At native frame 82 the left wrist cross-section 15 mm proximal to the joint was only 19.8 × 27.9 mm. It visually read as a narrow pinned neck in the actual rendered closeup.

## Actual changes
- Sculpted 408 vertices of the existing connected CC0 human mesh and identically updated full body collision reference; retained exact topology and 12,972 outside vertices. Localized width/depth gains are distributed by native bone axes and original skin weights, fading into the existing palm base. No finger-dominant vertices edited. No added detached or tubular pieces.
- Preserved the original linear skinning and added a 228-vertex local multi-armature dual-quaternion volume correction using a 30% blend mask through the flexing wrist crease. A full-strength alternative had zero sampled collisions but visually created a prominent outer wrist lump; it was explicitly rejected. The restrained blend gives maximum extra pose displacement 5.81 mm, exactly zero outside local mask.
- Retained the original four gold bangle meshes and decorative metal tube section; shifted each pair 12 mm toward the forearm, away from the actual flexion crease. Fitted the existing torus centerlines to measured oval sections of their own corresponding wrist skin across native flexion samples. A previous enlarged-circular candidate visually hung loose; it was rejected. The corrected oval radii remain in the 24.1–31.7 mm local range, with original 3 mm tube radius, individual orientation and spacing.
- Exact source-to-source verification: original rig bones, actions, original skin weights, topology, facial shape-key relative deltas, unrelated body/cloth/hero/prop geometry all unchanged. At frames 1, 49, 82, 108 and 144, all original pose bone transforms and every evaluated skin vertex beyond the authorized local wrist masks are exactly unchanged. No voice changes.

## True animated cross-sections (native frame 82)
Measured triangle-plane intersections from the actual deformed source mesh, not approximated from a screenshot.
| Location proximal to wrist | Before (width × depth) mm | After (width × depth) mm |
|---|---:|---:|
| Left 45 mm |42.5 × 45.9|52.1 × 55.2|
| Left 25 mm |28.0 × 35.5|41.1 × 47.5|
| Left 15 mm |19.8 × 27.9|34.6 × 38.1|
| Left 5 mm |22.3 × 20.9|32.5 × 30.5|
| Right 45 mm |44.7 × 47.5|56.5 × 56.8|
| Right 25 mm |33.7 × 35.1|50.7 × 46.5|
| Right 15 mm |28.7 × 29.6|46.1 × 40.7|

Both wrists remain anatomically narrower than adjacent forearms instead of artificially cylindrical. Bangle position and camera framing do not conceal the flexion correction. Matched before/after native camera angles depict both wrists at frame 82; other matching frames 1 and 144 were also rendered in the actual scene.

## Reproduction
From this directory (with the previous native source in the adjacent wrist_recovery folder):
```
blender -b ../wrist_recovery/E002_V11_Krishna_Wrist_Yarn_Candidate.blend -t 2 --python refine_wrist.py
blender -b E002_Ammamma_Wrist_Fullness_Candidate.blend -t 2 --python dq_and_oval.py
blender -b E002_Ammamma_Wrist_Organic_Volume_Candidate.blend -t 2 --python verify_preservation_and_pose_sections.py
blender -b E002_Ammamma_Wrist_Organic_Volume_Candidate.blend -t 2 --python audit_organic_wrist.py -- --all
mkdir -p before after_final motion_frames
blender -b ../wrist_recovery/E002_V11_Krishna_Wrist_Yarn_Candidate.blend -t 2 --python render_wrist_closeups.py -- before
blender -b E002_Ammamma_Wrist_Organic_Volume_Candidate.blend -t 2 --python render_wrist_closeups.py -- after_final
python compose_wrist_proof.py
blender -b E002_Ammamma_Wrist_Organic_Volume_Candidate.blend -t 2 --python render_wrist_motion.py -- --motion
ffmpeg -y -framerate 24 -start_number 64 -i motion_frames/%04d.png -frames:v 48 -c:v libx264 -pix_fmt yuv420p -crf 18 -movflags +faststart E002_Ammamma_Organic_Wrist_Motion_Review.mp4
python finalize_review.py
```

## Remaining scope
Review target remains the particular elder wrist silhouette, gold bangle fit and physical hand contact. Prior source contained inherited internal Krishna thumb-root and blouse/saree layered intersections, disclosed in earlier report; no claim of whole-body, whole-episode or final publication quality. Motion timing and approved actor identities are retained, not reauthored in this patch. No paid tool, no full episode render.

## Final validation and deliverables

- Independently reloaded and evaluated all 144 native animation frames. Maximum counted nonadjacent new wrinkle/wrist skin triangle crossings, hand self crossings, elder hand-to-hand, full elder-to-Krishna, proxy-to-saree/blouse, garment-to-Krishna, any bangle-to-body/other actor/saree/blouse or bangle-to-bangle intersections: **0 in all these scopes.** Bangle nearest skin distances across the entire motion: 1.35–2.07 mm. Actual yarn-to-index and yarn-to-thumb nearest contact gap trajectories are bit-for-bit numerically unchanged (maximum delta 0.0 mm on both).
- Matched close-up views reviewed; restrained volume correction avoids the rejected outer wrist lump and loose oversized circular jewellery, maintaining connected taper, palm width and digits. Full body and props intentionally not reframed to hide the wrist. Reviewed a chronological nine-frame sheet across a two-second fixed-camera native motion segment; grasp, small body/hand reactions and release present, local silhouette consistent. Scene still has stylized/simple shading and low-sample preview noise; not a polished cinematic episode.
- Video: `E002_Ammamma_Organic_Wrist_Motion_Review.mp4`, 180×320, native 24fps, exactly 2.000s, frames 64–111 from the six-second source action. 48/48 frames decoded and 48 unique frame checksums. Silent local diagnostic (no story/voice change). SHA-256 `81bad720b90ca9da68f0f4cce1c9744fb856f9b5f51d58b3da21d4f98ae99bf3`.
- Visual proof: `Ammamma_Wrist_Thickness_Before_After.jpg`, actual matched cameras; SHA-256 `35ab59ef6fe8f811fcfd949dbace82fbc9ea8327e557766a6b4bd5478e5d6e63`. Additional chronological frame proof `Ammamma_Wrist_Motion_Frame_Review.jpg`.
- Editable native candidate: `E002_Ammamma_Wrist_Organic_Volume_Candidate.blend` SHA-256 `0177730c052c3e6d3716800579c5a49e1b9dca7040e796830f0d607e099773fa` (distributed separately to project owner). Full machine-review records `organic_all_frames_qa.json.gz`, `final_wrist_review_summary.json`, `preservation_and_pose_sections.json`.
- **Internal scoped validation passed, pending user aesthetic/motion approval. No full episode started.**
