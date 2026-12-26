# Separate seated support investigation — not approved

The standing diagnostic source is preserved at
`9c32a1adad473855794c11af798ded23b8a946e2`. The user asked for a natural
sitting character, but the local seat-contact correction's all-frame proof
showed zero saree/full skin contacts while the stool still penetrated the
actor and fabric, reaching 91 skin/support and 1,032 cloth/support pairs.

## Root cause and correction

Measured the actual seated body with the diagnostic stool footprint
at final native frame 156. Original seat top 0.44688797m; lowest measured
skin vertex inside footprint 0.38466209m. The original support was about
6.22cm too high. The separate experimental support probe resizes the
diagnostic stool/legs so the top is 0.36866209m, a 16mm gap allowing
cloth/body clearance. The actor's already-authored pelvis/feet remain
unchanged. Pose-specific native cloth keys route lower drape and free tail
around the support rather than allowing a rigid tail through wood.

Selected actual rendered frames f144 and f156 show more plausible contact
posture and the gold-bordered pallu resting across the rear seat. All
sampled skin/support and saree/skin pairs are zero. However actual
cloth/support still 217, 309, 523 pairs at f144/f150/f156, respectively.
This is a partial numerical/visual improvement only, not a seated pass.

A final isolated fine-sampling probe added simple subdivision and two
bounded Blender geometry-node contact passes against actual timber and
skin before thickness. It retained skin/support zero at sampled frames,
but cloth/support remained 432/282/465 at f144/f150/f156 and blouse/saree
pairs remained nonzero. The changed sampling density gives different
face counts, so raw counts must not be directly compared as a percentage
improvement. Rendered selected seated two-camera stills inspected;
the lap remains somewhat full, support cloth contacts are unresolved.
**Reject both as final production seating.** Do not adopt the fine
refinement on standing or approved static model. No full seated motion
preview, voice changes, episode render, or actual E002 stool modification.

## Reproduction

```sh
blender -t 2 -b "$SEAT2_LOCAL_DIAGNOSTIC_BLEND" --python-exit-code 82 \
  -P tools/e002/saree_seated_support_probe.py -- "$OUT" "$A_CAMERA_JSON"
blender -t 2 -b "$OUT/Seat_Support_Probe.blend" --python-exit-code 82 \
  -P tools/e002/saree_seated_support_fine_probe.py -- "$FINE_OUT" "$A_CAMERA_JSON"
```

Evidence adjacent: AMMAMMA_SEATED_SUPPORT_PROBE_QA.json,
AMMAMMA_SEATED_SUPPORT_FINE_PROBE_QA.json. The actual complete standing-only
two-view render receipt is AMMAMMA_STANDING_TWO_VIEW_VIDEO_RECEIPT.json:
5.000s, 120 decoded frames, 24fps, two native 270x480 cameras side by side.
No seated frames in that clip.

Next work should author proper lower seated garment/support contact topology
or scoped native cloth solver with stable pins and actual support surface,
review every intervening frame and ensure no body or cloth penetrates the
stool before approval. The shared source/standing and main branches remain
untouched.
