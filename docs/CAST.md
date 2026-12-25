# Independent cast engine

Status (CodeZero handover): **15 of 41 block-outs; 26 pending, including non-visual roles. No new identity approved.** Read `qa/codezero-cast/README.md` for the actual new render review, source reconstruction provenance, and technical corrections. The original report below is historical; the new builder has only 17 joint markers, no skin binding.

## Why this exists

Before this change, seven characters shared Krishna's mesh with a face warp and a scale. That is rejected: one body with a new beard is not a second character. Every identity now has its own anatomy record and its own generated mesh.

## What is real today

| Item | State | Where |
|---|---|---|
| Identity inventory, all 41 | done | `production/cast/profiles.mjs` |
| Speaking vs background vs voice-only | done | same file, `category` |
| Per-identity anatomy (skull, neck, torso, limbs, hands, feet, age marks, hair, costume, props) | done for 14, pending for 27 | same file, `AUTHORED` |
| Independent mesh builder | done, block-out quality | `src/anatomy.js` |
| Per-identity mesh ID, geometry hash, measured bounds, silhouette | done | `production/cast/models.json` |
| Alias / duplicate / false-approval checks | done, 9 tests | `production/cast/models.mjs`, `tests/cast.test.mjs` |
| Geometry proof render, 14 identities × 5 views | rendered, reviewed, **not accepted** | `qa/cast/cast-geometry-proof.png` |
| Eyes, lips, brows, ears, fingers with joints, hair cards, cloth, rig binding | **not built** | — |
| Turnaround sheets with labels and measurements | **not built** | — |
| Animation tests per identity | **not built** | — |
| Approval of any identity except Krishna | **none** | — |

Krishna keeps the approved GLB untouched. Its row on the proof is a reference block-out, and the approved model remains `samples/Krishna_F001.glb` (1.757 m to the top of the hair).

## Review verdict on the proof

The proof shows real per-identity proportion differences: Shiva is broader and deeper, Tata stoops and reads smaller, Lakshmi is short and soft, Ila is lean and long-limbed, Kalanemi is very tall and gaunt. Hashes and silhouettes are all different.

It is **not** good enough for production, and this is recorded rather than hidden:

1. Surface read is faceted and flat; normals and winding need a pass.
2. Heads have a skull form but no eyes, lids, lips, brows or proper ears.
3. Hands are tapered fingers without knuckles or a thumb base; feet are wedges.
4. No hair, no cloth, no skin colour per identity.
5. No rig binding, so no animation test yet.

## Rules the code enforces

`node tools/cast_models.mjs` fails when:

- an identity sets `inheritedFrom` or points at another identity's `masterGeometry`
- two identities share a geometry hash
- two identities share the same same-scale silhouette
- a measured height differs from the identity's design height by more than 5 mm
- a speaking identity has no voice id
- an identity has anatomy with no design basis, or neither anatomy nor a reason
- an identity claims approval while its sheet is unreviewed

Missing models block the scenes that need them. No fallback body is allowed.

## Commands

```bash
node tools/cast_models.mjs --write     # build meshes, hash, measure, check
node tools/cast_anatomy_json.mjs       # anatomy data for the browser proof
node tools/build_cast_proof.mjs        # bundle the proof page
npm run test:cast                      # 9 checks
```

To render the proof, inject `production/cast/proof.bundle.js` into a WebGL2 page that contains `<div id="proof">`, wait for `window.__castProof.status.ready`, and save `window.__castProof.dataUrl` as `qa/cast/cast-geometry-proof.png`.

## Next work, in order

1. Fix normals, winding and tessellation so surfaces read cleanly.
2. Build real faces per identity: lids, eyes, brows, lips, nose bridge, ears, jaw and cheek structure.
3. Build hands with five jointed fingers and feet with toes and an arch.
4. Author hair and cloth per identity, then skin tone.
5. Bind to the 47-bone rig and record the 8–12 s movement tests.
6. Produce the labelled turnarounds, 12 expressions, hand poses and measurement sheets.
7. Review Krishna / Shiva / Tata / Lakshmi first, then the rest in build order.
8. Add anatomy for the 27 pending identities, starting with `villager`.
