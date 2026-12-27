# E002 seated opening • corrective garment pass

The opening already seats Krishna on the veranda capstones. Lakshmi stands. The editable Blender 4.3.2 corrective modifier uses the original garment topology and vertex palette. It adds a position field after armature deformation. The operator updates neither the character pose nor the set. Native lower-leg loops stay in place. Bend interpolation follows the fabric around compressed knees and hips. The two hip panels separate along the seated body's medial plane. Their lower edges bridge the capstone bevel. The two tied sash tails use the same fabric loops with separate curved paths around the seat.

This field applies only to the opening's sustained seated pose. No walking, standing, step descent, or other excerpts are certified by this test. Do not transfer the modifier to a walking rig. The largest interior hip correction is about 171 mm. Front-view changes are subtle because most affected folds lie inside the silhouette. The matched 180 × 320 camera images use four Cycles samples. The residual noise and small projected folds limit visual conclusions.

## Reproduction

From Blender Python in a copy of the native opening, import the adjacent cloth_patch module and call cloth_patch.apply() before saving. The function verifies the mesh and reference positions. To recheck without saving, use the original opening or the corrected copy.

```bash
blender -b "$OPENING" -t 2 --python-exit-code 7 -P repairs/cloth/qa_seated.py -- 1 16 43 68 87 99 116 134 159 183 203 216
```

## Evidence

The twelve frames in cloth_samples.json use native evaluated original poses plus the fixed post-skinning corrective offsets. In the first pose the actual evaluated modifier differed from the predicted field by at most 7.5 nanometres. The first-frame contacts.json additionally tests real evaluated geometry against all listed set and character meshes using Blender triangle BVHs. Scoring counts triangle pairs, excluding faces sharing a vertex for self-tests. It does not count distinct visible defects. The seat envelope is a separate vertex-level broad check at y greater than −75 mm, z below 440 mm.

| Pair or metric | Original | Corrected |
|---|---:|---:|
| Dhoti interleg, 12 samples | 314–326 | 0 |
| Two panel self-intersections combined | 240 | 0 |
| Hanging tails self-intersections combined | 949 | 0 |
| Tail against tail | 298 | 0 |
| Selected hand and shin groups against panels or tails | 0 | 0 |
| Vertices below seat envelope | 132 | 0 |
| Actual seat triangle overlaps at frame 1 | 323 | 0 |
| Actor fabric against Lakshmi, bangles, or stool at frame 1 | 0 | 0 |

Group IDs 210 and 218 are the dhoti panels. Groups 229 and 230 are the two red sash tails. At the initial frame the lowest over-seat dhoti points sit 0.35 and 1.409 mm above the capstone plane. No skin intersections with the standing saree or fitted blouse were detected at that frame. The source has 666 global blouse–saree triangle pairs at frame 1. Their visibility remains unclassified. The vest and belt still intersect the upper panel and sash attachments. The narrow correction leaves those attachment seams open for review. No claim of global garment clearance or complete animation approval follows from this check.
