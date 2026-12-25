# R3 localized rear pallu recovery after native P review

## Defect
Actual P cut1 rear at 1.083333 s and cut19 rear at 81.75 s showed the rear
panel buried at waistband and protruding as a disconnected purse-like flap.
V5b garment source projected the sewn tail in rest space against an
uncorrected skirt, while actual wrap's evaluated body-clearance deformation
and two-sided thickness changed its surface.

## Trials
- V6 ordinary nearest surface projection to evaluated thick wrap reduced volume
  but still buried the middle in the inner wall. Rejected.
- V7 directional outside ray cast failed in actual actor poses (joint matrices
  carry world-space orientation; fixed Y ray could hit a side). Rejected.
- V8 single evaluated *midsurface* carrier with the same wrap rig, corrective
  keys and body collision modifiers, excluding only final Solidify; rear
  pallu overlap follows it with a 12 mm outside clearance, weighted transition
  across waist. The carrier is an invisible diagnostic/collision target,
  not a rendered actor or a mask. Existing connected pallu topology and woven
  border retained; four sewn rows lengthened to 135 mm for gravity-directed
  fold. All other wardrobe geometry unchanged.

## Actual proof
`qa-cloth-r3/cut01_before.png`, `cut19_before.png` = native P frames,
denoised. `cut01_after.png`, `cut19_after.png` = actual same-camera and
same global source pose of the selected V8 modifier on isolated production
staged Blender files, four samples undenoised because local Blender lacks
OIDN. Both visibly show a continuous dual gold-edged panel, hanging and
lying closer against the skirt, without the detached purse effect. Noise
limits fine intersection assessment. Native denoised validation required.
No claim that general zero-clipping acceptance passes.

The front cut8 (33.208 s) upper waist hollow fold is separate and remains
open; first front trial with ordinary closest projection rejected. The
V8 rear-only source does not alter front drape, blouse, Krishna or props.

Exact source (SHA 7665bb1ec9888c638ec4e7ceabe61f7086e77ce5a94ce57cd39c02abac6cfa67)
successfully staged through production `render_set.py` on cut19 at 81.75 s;
`cut19_exact_source_after.png` is actual 12-sample same-camera local
render and `cut19_exact_source_qa.json` records conservative sampled
body triangle intersections: blouse 64, pallu 0, skirt 0. The secondary
front-only experiment `cut08_front_midsurface_trial_rejected.png` still
has a dark folded seam at waistband, thus was rejected and is not part
of selected source.
