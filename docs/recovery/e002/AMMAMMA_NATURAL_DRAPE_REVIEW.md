# Ammamma natural drape — follow-up static design candidate

## User-identified defect

The previous source checkpoint `e11a795f77f0e4a7a48657a3332029bd20706584`
was explicitly rejected, particularly sheet **05 CHEST TO HIP** and
**06 HEM AND PLEATS**. Even though its ribbon had one connected component,
a strong diagonal gold selvedge and sharply interpolated triangular hip fold
looked like a glued-on upper panel. A connected mesh count alone was not
sufficient. Preserve the same actor, blouse, Krishna, voice, story, set and
staging. No hands or episode animation changed at this stage.

## Chosen construction

- Model one connected **visible** draped cloth shell with broad curved tuck:
  lower wrap and upper shoulder drape share **40 actual mesh edges**. The
  shared front contour is lowered into the gathered abdomen/hip; its curved
  tangent blends into the full-length vertical/diagonal folds instead of a
  straight cut, waistband seam or dangling bib. The open wrap overlap is
  at the back. The occluded inner textile length is deliberately not modeled
  as a visible flap or hidden connector; this is NOT a physical rectangular
  pattern or certified cloth simulation.
- Green cotton front is unbroken; contrasting gold pattern is confined to
  the lower hem and pallu end. The strong pasted-looking chest/hip stripe
  is removed. Retains maroon blouse, same approved character identity, same
  existing body, face, hair and rig.
- The final candidate rounds the exposed side waist contour, brings front
  drape closer to the blouse, but keeps a minor natural shaded gap beneath
  loose cloth rather than shrink-wrapping it to skin.
- Seated corrective fade reaches zero at the top of the curved tuck,
  preserving shared seam weighting. **Motion not tested.**

## Actual development and rejection history

Twelve native low-resolution candidates:
1–2 back/hip-routed long cloth raised the prominent front stripe but left
a side flap. 3–5 buried/raised overlap variants yielded pointed bib or local
clearance spikes; disabling body clearance exposed 537 skin triangle pairs,
so that workaround was rejected. 6 still showed interrupted border.
7 removed contrast stripe but retained a pointed flap. 8 shared real
waist edges but retained a horizontal sewn-looking crease. 9 matched
tangents, still too straight. 10 lowered the broad shared tuck into actual
front pleats, improving uninterrupted cloth continuity. 11 relocated overlap
to the rear and brought the front fabric in. 12 rounded the side contour
and reduced the side gap without reintroducing the rejected front seam.
Only candidate 12 selected for static review. Detailed before/after uses
identical camera angles, directly comparing old 05/06 and new 05/06, native
270×480 model renders. No image paintover used.

The old native Blender rear-tail solver experiment remains a historical
experiment only, and its script explicitly rejects this different topology.
As that prior experiment produced spikes, no simulation was claimed or
integrated here. Investigated additional free sari assets: the cited Mint
CC0 whole-character and standalone silk garment GLBs were documented as
single closed shells containing body or blouse rather than a separate open
cloth surface; not suitable for the preserved actor/tuck topology, not
downloaded or incorporated. See:
- https://mint.gg/free-3d-models/woman-in-traditional-sari
- https://mint.gg/free-3d-models/red-silk-saree

## Validation gate

Actual full source staging + low-resolution native character-sheet path
(see preceding AMMAMMA_CONTINUOUS_SAREE_REVIEW.md for invocation).
QA JSON adjacent. Inspect user-specific 05/06 and front/three-quarter/side/
rear, no claim all future poses or all self-contact are clear from one pose.
The user also flagged hand-to-hand penetration; future low-res motion tests
must independently validate contact/props, sitting, bends, reach and clothing
deformation before any benchmark approval. Do **not** render episode or
motion until character-sheet approval. Separate D03 voice continuity remains
outstanding. Main and rejected prior branches untouched.

Actual final production-stage neutral audit: one connected visible cloth shell,
9,881 vertices, 9,600 quads, all 40 shared tuck edges present, zero nonmanifold
edges and zero triangle overlap pairs for full skin vs saree, full skin vs
blouse, and blouse vs saree. This is a **static neutral** result only; side
under-drape shading is still visible and motion/self-contact remain unvalidated.
