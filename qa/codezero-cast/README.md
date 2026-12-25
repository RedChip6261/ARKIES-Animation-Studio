# CodeZero independent-cast handover QA — 2026-12-25

Remote baseline: `dff05a4a877fdd9be397dcf8dea143517d6b4e35`. Freebuff reported unpushed `770baf6b3d95d5eacb40249936551464bf5d328f`. The user pasted source-only diff chunks. Five source files were reconstructed to their exact reported seven-digit Git blob prefixes. The anatomy diff was malformed in two context/hunk locations and its reconstructed hash did not match the reported `bb958cc`; it is a functional reconstruction, *not* an exact copy of that commit. Generated registry and model outputs were rebuilt from this source. No claim that this is commit `770baf6`.

## Actual render findings

`imported-contact.jpg`: real Blender Cycles renders from the reconstructed Freebuff geometry (front, side, back, 3/4, face), 15 images total. **FAIL**. Hair at calf/foot level, tilted legs on elders, faceted torso, intersection seams, absent usable facial anatomy, generic costume shell. The claimed rig is 17 marker coordinates and no skin weights. Original WebGL proof was also found to overlap every mesh in the same position; fixed visibility per row and camera aspect.

`refined-contact.jpg`: 15 separate real Blender Cycles renders from corrected source. **FAIL — NOT production-approved.** Improvements: anchored scalp, local axis-aligned limb tubes, radial winding, smoother normals, elders' upper-body stoop separated from legs, distinct hair masses/wardrobe silhouettes, marker coordinates transformed in the same frame as the body, separate material regions. Faces still look like mannequins, ears/shoulders are blocky, hands and wardrobe need real sculpting, and no skin-bound 47-bone rig exists. Movement tests are blocked by lack of binding. Do not pass a camera orbit or static sheet as acting/motion proof. Krishna's existing approved `samples/Krishna_F001.glb` is untouched; the procedural reference Krishna remains unapproved.

## Reproduce the refined diagnostic

```sh
node tools/cast_models.mjs --write
node tools/cast_anatomy_json.mjs
node tools/codezero_cast_export.mjs /tmp/cast-meshes.json
blender -b --factory-startup -t 2 -P tools/codezero_cast_review.py -- /tmp/cast-meshes.json /tmp/cast-proof
npm run test:cast
npm run registry
```

CPU Cycles, 320×450 per view, material review tints, no generated music/voice. Diagnostic only. Production path requires genuinely separate, anatomically continuous models from licensed neutral topology with authored identity-specific morphology and separately reviewed clothing/hair, then real weights, joint tests, expression sheets and 24 fps motion proof.
