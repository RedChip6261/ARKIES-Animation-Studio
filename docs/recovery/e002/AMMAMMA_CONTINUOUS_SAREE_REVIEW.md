# Ammamma one-piece saree — static character design review

## User correction and root cause

Candidate 6 (remote `e147ec368cb83f2f5a6abfdebb028e27af58c9a2`) was rejected:
Ammamma's face/body were acceptable so far, but her saree appeared to be two
parts stuck together. The two old surfaces had independent boundary loops;
the pointed gold-edged chest panel terminated at the waist, reinforcing the
bib/skirt impression. The new production function makes **one actual connected
open quad ribbon**, continuously wrapping the waist, gathering upward over the
hip, draping diagonally over the chest and shoulder, and hanging down the back.
The long gold border follows the same mesh across this entire path. The blouse
is intentionally separate; the skirt/pallu are not. Preserve body, face, hair,
blouse rest geometry, approved Krishna, Telugu audio, screenplay and set.

## Iteration and actual render evidence

- Ribbon 1 established actual connected topology and hem-to-shoulder border;
  rejected visible waistband stripe and excessive rear-panel clearance.
- Ribbon 2 removed that stripe and moved chest/side/rear fabric closer,
  preserving a clear continuous gold edge.
- Ribbon 3 tested tangent-matched hip gathering but its visible edge dipped
  behind the underwrap. Rejected rather than hiding the defect.
- Ribbon 4 restored the uninterrupted visible edge and softened shoulder
  bunching, removing the sawtooth crest. Its actual front, three-quarter,
  side, other side, back, face and garment-detail views were inspected.
- Rebuilt the full source staging path with the cached actual cut 2, not
  just a changed render or isolated prop. All nine character views rendered
  natively at 270 × 480 in Blender Cycles; matched before/after cameras.
- QA receipt: `AMMAMMA_CONTINUOUS_SAREE_QA.json`. Connected mid-surface **1**,
  11,275 vertices, 10,960 quads. Neutral pose only: saree/full skin BVH
  overlap pairs 0; blouse/full skin 0; blouse/saree 77 (waist tuck/underlap).
  Counts and stills are limited evidence, not a zero-clipping guarantee.
- Corrective seated shape now affects just the lower ribbon, with a graduated
  blend into the upper drape, rather than incorrectly applying a lower skirt
  corrective to the entire connected ribbon. This driver remains motion-untested.
- The user also flagged hand-to-hand penetration in animation. No hand
  modifications made during this garment-only character-sheet stage.

## Free/open-source garment workflow research and native solver experiment

Examined upstream documentation:
- [OpenSew 2](https://github.com/MarcelloMorettoni/opensew-2), GPL-3.0-or-later,
  Blender-native pattern/sew/drape Python add-on, no external dependency;
  uses Blender's cloth solver. Useful for sewn garment pattern work. Its
  documentation describes parametric clothing blocks, not an already authored
  elderly saree; not vendored or run.
- [GarmentCode](https://github.com/maria-korosteleva/GarmentCode), MIT,
  parametric patterns; documented dataset simulation path relies on Warp.
  Not installed or validated in this CPU-only workflow.
- [FormFabric](https://github.com/nodemode-dev/formfabric), Apache-2.0,
  Rust/local draping engine; investigated upstream only, not installed/tested.
  No third-party code copied into the project.

Rather than rebuilding a solver, ran a scoped **native Blender CPU cloth
settle** with the actual ribbon-2 rear tail, pinned shoulder attachment,
fixed body/blouse/waist collision meshes, self-collision, 12 simulation
frames. It moved 5.12 cm maximum and 1.91 cm mean (receipt
`AMMAMMA_NATIVE_CLOTH_PROBE.json`). Rendered static side and rear comparison.
The test brought the rear closer to the body but caused visibly corrupt
folds/spikes around the pinned shoulder. Rejected the simulated result; it
was not integrated or represented as a successful garment simulation.
This isolated scope was a static fitting experiment, not episode motion.
Use native solver with refined pinning/collider surfaces and test it after
the user approves the character design.

## Reproduction and approval

Original E002 cut-2 cache, actual source stage:
```sh
ARKIES_LAKSHMI_BLEND="$PWD/tools/e002/assets/lakshmi/Lakshmi_draft.blend" \
E002_WIDTH=270 E002_HEIGHT=480 E002_SAMPLES=20 blender -t 4 \
-b "$CACHE/Shot.blend" --python-exit-code 82 \
-P tools/e002/render_set.py -- "$CACHE" "$OUT" --stage-only
blender -t 4 -b "$OUT/staged.blend" --python-exit-code 82 \
-P tools/e002/saree_character_sheet.py -- "$OUT/sheet" "$A_CAMERA_JSON"
```

Character sheet is **not approved** until user confirms. No motion test,
full episode render, or high-resolution production performed. Next authorized
gate: review and approve static design, then low-res bend/reach/sit and
hand-contact diagnostics; inspect physical contact and shot continuity,
including hands and objects. Correct any failed shots before benchmark approval
and obtain separate approval before high-resolution Episode 2. D03 original
dialogue side-continuity correction still pending.
