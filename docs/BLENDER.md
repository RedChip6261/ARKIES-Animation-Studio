# Animated shot exchange

Run from the extracted studio root in a working copy. The exporter reads the same procedural cast, motion, speech shapes, shot keys and camera that the editor evaluates. The Node process runs on the CPU using the bundled Three.js library. Use Node 22.12 or newer and a Blender executable on the command path. Keep the original standalone Sunforge cache workflow for the 604-frame solo benchmark.

## First ensemble export

The seventh cut of E001 contains Shiva and the village teacher. Its 54 source ticks run from 746 through 799. The following commands bake, open and verify that shot.

    node tools/blender/shot.mjs E001 7
    blender -t 1 -b --factory-startup --python-exit-code 80 -P tools/blender/open_cache.py -- blender_shots/E001_007
    blender -t 1 -b blender_shots/E001_007/Shot.blend --python-exit-code 80 -P tools/blender/verify.py

Open Shot.blend in Blender. Scrub frames 1–54. Frame 1 corresponds to source tick 746. The Director camera has a vertical lens and tracks the shot. Toggle the joint paths collection in the Outliner and enable viewport overlays to see keyed reference markers. The single baked mesh has separate vertex groups for each actor's portrait, expression, arms and costume. Each name includes the cast slot so repeated actors can be selected independently.

Keep the entire shot folder together when moving it. The .blend references Shot.pc2 using a relative path. The sidecars contain the triangle indices, tints, per-frame camera and joint samples, export description and verification points. Both exporter and scene builder refuse to replace an existing shot. Choose a fresh path for each revision.

## Working with edits

Save an editable project in the studio, or use **Export episode data**. A queue containing a project also works. Choose the episode ID and one-based cut number from that edit. For example, the following command exports only the first 12 frames of cut 5 from the edited performance sequence.

    node tools/blender/shot.mjs PERF 5 --project ARKIES_r1.json --frames 12 --out blender_shots/friendship_take02

Use that output folder in the build and verify commands above. Optional --offset counts ticks from the cut's first frame. All samples retain the 48 Hz project clock, including dialogue, even when the intended movie output is 24 fps. The range must fit within a single populated, assigned shot. Bake subsequent shots separately so that cuts can change cast or topology. To change acting, edit the source project and bake another take.

## Data and limits

- PC2 streams one 32-bit position triplet per vertex per frame, plus a 32-byte header. Allow roughly 64 MiB for the example animation cache, plus space for the scene and sidecars. Large casts and long shots require additional disk space.
- Coordinates use metres. Source X, Y and Z become Blender X, Z and negative Y, scaled by 0.003. Object placement, head transforms and actor-specific scale are baked into positions and joint paths.
- The cache transfers animated surfaces, first-sample vertex colours, tracking markers, perspective camera transforms and vertical field of view. The geometry is intended for reference and relighting. Joint markers do not drive an editable skinned rig. Sets, weapons, shader effects, ink, overlays, subtitles and audio remain in the studio renderer. Finish the approved cel look in WebGL.
- The verification script checks selected surface and joint coordinates, the animated camera and visible projected point samples against the shot data. It cannot assess the artistic quality of the performance.

## Regression

    python3 tools/blender/test_shot.py

This test uses fresh temporary folders. It checks a two-actor cut, a saved project with duplicate cast slots and an animated lens, random-access geometry, moved caches, protected destinations, empty shots and unassigned scripts. See qa/blender/report.json for measured errors. A fresh build and reload of the legacy solo scene from its existing cache is recorded in qa/blender/legacy.txt.
