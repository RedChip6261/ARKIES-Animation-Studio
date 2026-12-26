# Ammamma native low-resolution motion diagnostic — standing review

## Scope and approved baseline

User's static-only approval of traditional gold-bordered side-waist drape
`2d2ea993b5072e292e26515e408b61615aa6073a` permits a reversible small
native-motion diagnostic. Preserve the same face/body, blouse, original
gold pallu edge and hem, layered waist tuck, and approved character identity.
No voice, hand-object (separate task), scene, episode, or high-resolution
render changed.

## Native motion authoring and source correction

`tools/e002/saree_motion_diagnostic.py` creates actual Blender armature
pose-key action, 24 fps, with restrained forward reach and elderly bend,
torso rotation, pause, and an experimental seated transition. Native
pose-space pallu sway/bend shape keys are pinned at the shoulder/tuck with
small measured follow-through. This is authored geometry and rig action,
NOT the episode JS point caches driving a diagnostic. No cloth physics
simulation or all-motion self-contact guarantee claimed.

The first all-frame test showed standing skin contacts zero, but transient
6 cm cloth edges at frames 22/26, and again near preparation to sit.
Modifier isolation located the spike beside the hanging right hand at
z~0.55 m: nearest-skin displacement, not Solidify. The approved neutral
maximum clearance correction measured 8.8mm; ordinary standing reach max
16.9mm; the failing neighboring-hand projection jumped ~60mm. Added bounded
20mm offset to saree geometry nodes only (does not alter neutral, avoids
snapping to a remote hand; residual intersections are still QA failures).
Added naturally anticipatory outward arm clearance (4 degrees) and modest
torso turn clearance. Full source applies the bound prospectively to
the saree only, on separate branch, not approved for every episode pose.

## Standing reviewed scope

Final standing action = frames 1–120, exactly 5 seconds at native 24 fps.
Per-frame evaluated BVH proof in `AMMAMMA_STANDING_CLOTH_MOTION_QA.json`:
- 120/120 frames, blouse↔full skin and saree↔full skin triangle pairs 0.
- Blouse↔saree overlap pairs peak 178; sampled positions localized to the
  layered waist tuck. They are not a guarantee of zero self/garment contact.
- Maximum one-frame surface motion 20.21mm vs first standing test 61.1mm.
  Maximum cloth edge 27.67mm vs previous transient 67.3mm.
- Maximum ankle drift 0.000000054m; the standing feet remain planted.
- Frame 1 exact approved audit: 46 blouse/saree pairs, 0 skin pairs,
  maximum surface edge 18.2922mm, minimum cloth Z 0.066284m,
  maximum Z 1.294561m. Cap therefore inactive at the approved neutral pose.

The action is short, restrained and silent by design. At 270 × 480 native
diagnostic resolution, visible render noise is expected; it is not a
production-quality image pass.

## Seating remains unapproved

The original 144-frame test (all-frame receipt
`AMMAMMA_INITIAL_CLOTH_MOTION_QA.json`) showed 265 saree/skin overlap pairs
at worst seated frame 134, 992 blouse/saree pairs, extreme 110mm edge stretch
and a balloon-like lap. Contacts localized behind the pelvis midline
(z~0.4–0.65m) and near the outer knee/hand (z~0.4m). Native geometric
leg IK kept the ankle positions, but that does not certify natural cloth.

Experimental `saree_seated_corrective_probe.py` measured the seated skin
envelope, inverse-skinned a new deep-seat shape key, and kept its driver
zero at the approved neutral pose. It cleared body pairs at selected deep
seat frames but worsened transition frame 124 to 430 pairs, introduced
floor penetration/distorted folds, and increased blouse contact.
`AMMAMMA_SEATED_ENVELOPE_PROBE_QA.json` preserves that failed evidence.
It was rejected and **not integrated** into the standing deliverable or
the general production engine. A subsequent localized pose-contact probe
is experimental until separately validated.

## Reproduction

Generate actual native action from the verified staged actor:
```sh
blender -t 4 -b "$APPROVED_STAGED_BLEND" --python-exit-code 82 \
  -P tools/e002/saree_motion_diagnostic.py -- "$OUT" "$A_CAMERA_JSON" standing
blender -t 4 -b "$OUT/Motion_Diagnostic.blend" --python-exit-code 82 \
  -P tools/e002/saree_motion_render.py -- "$OUT/render_front" "$A_CAMERA_JSON" 28 1 120 4
blender -t 4 -b "$OUT/Motion_Diagnostic.blend" --python-exit-code 82 \
  -P tools/e002/saree_motion_render.py -- "$OUT/render_side" "$A_CAMERA_JSON" 270 1 120 4
```
Separate low-resolution camera views, no frame interpolation. No full E002,
no speech replacement, no hand-object certification, no final 1080p render.
Preserve standing preview as a review candidate; do not mark seated motion
complete or run final episode until all applicable approvals and corrections.

### Verified primary encoded output

`Ammamma_Standing_Cloth_Motion_5s.mp4`: 270 × 480, 24 fps, 120 actual
decoded frames, 5.000 seconds, silent H.264. SHA-256 and FFprobe receipt
`AMMAMMA_STANDING_PRIMARY_VIDEO_RECEIPT.json`. Actual encoded frames decoded
and contact sheet plus contiguous formerly-failing frame ranges 21–28 and
104–111 inspected; no visible long spike or pasted gold-edge separation.
Real-time human playback perception is not represented as a numerical
measurement. Side camera is a separate diagnostic pass.

### Second seated local-contact probe still fails support

`saree_seated_local_contact_probe.py` uses actual posed lower-body nearest
contact neighborhoods, smoothed inverse-skin corrections at multiple native
seated knots, and a modest native outward arm adjustment during the seat
phase only. Its selected poses and all 37 intervening frames 120–156 now
have zero saree/full skin and blouse/full skin triangle pairs, with the
approved neutral pose unchanged and positive floor clearance. This is a
measurable improvement, NOT seated approval: blouse/saree pairs max 856,
saree↔seat support pairs max 1,032, skin↔seat support pairs max 91,
maximum edge 52.54mm, maximum single-frame movement 37.01mm. The broad
lap remains somewhat full and rear pallu/support interaction needs work.
See `AMMAMMA_SEATED_LOCAL_PROBE_QA.json` and
`AMMAMMA_SEATED_LOCAL_ALL_FRAME_QA.json` for exact frames and measurements.
Both experimental seated correctives remain diagnostic-only; neither was
used in the standing video or integrated as a production seated rig.
