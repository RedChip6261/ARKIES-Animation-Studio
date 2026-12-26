# Ammamma complete connected arm and hand — static anatomical recovery

**User rejected previous wrist-only correction; focus now is natural whole-arm, hand and finger anatomy. This static model review is not approval of the old animation or the full episode.**

## Source and diagnosis

Preserve exact latest rejected source checkpoint `02006604ddec4748bdaad3a089d1b7a8a91de0ff` and the prior unbulked native source `E002_V11_Krishna_Wrist_Yarn_Candidate.blend`, SHA-256 `b8a9041bfdfbcda14c575fc7b6e6e4f3ce47413cb07af2562728b18bc3914d29`. The latter actual independent CC0-derived elderly skin (not hero geometry) is the base for this recovery. Krishna's actual approved model and rest/held pose were examined using the same physical-scale orthographic camera and lighting. The source elder hand was broadly acceptable in anatomical neutral, but the old actual thread pose had an extreme 54.2° active wrist flex and long linear skin blend which collapsed the distal forearm/wrist into a kink. In contrast Krishna's source native skin binding uses preserve-volume and active wrist is about 34°. Elder has shorter arms (209 and 202 mm upper and forearm bones) and anatomically individual 90 mm palm axis vs Krishna's 70 mm. No copying or scaling Krishna mesh into Ammamma.

## Changes in actual independent elderly model

- Reverted the exaggerated localized wrist enlargement. Reassigned 1,204 arm skin weight maps toward adjacent upper-arm, forearm, hand and existing phalanx chains with restrained continuous shoulder/elbow/wrist blending; distal digit binding retained. At measured mid-forearm stations own forearm mean weight 0.9396 -> 0.9770, unrelated palm weight 0.0290 -> 0.0110. Native full-arm 88% preserve-volume group at own-dominant region, faded shoulder transition, 4,106 mask vertices. A stricter adjacent weighting version introduced a sharp visible wrist transition and was rejected; final 62% softened bind preserves smooth transitions.
- Rest mesh wrist radial correction only 278 vertices, maximum 2.17 mm rather than inflated prior patch. Further actual continuous hand sculpt: asymmetrical natural knuckle contours, mildly rounded pads and dorsal tendons, shallow palmar flexion lines, slightly tapered phalanges and natural nail beds in the existing skin (2,856 sculpt vertices, maximum 1.37 mm). No copied hand, separate tubes or attached artificial nails. Natural warm nail and subtle age material details in 1,456 actual point-color vertices; no face material edits.
- Retained original four gold bangles with their own rigid bone parenting and same tube design. Fit actual oval cross-sections against open and gently flexed native controlled positions; moved bands 6 mm proximal instead of distorting wrist to fit. Native inner radii ~29–33 mm, original tube radius 3 mm.
- Independent reload proof: 3,058 total changed original mesh positions (overlapping local sculpt passes); exact unchanged outside authorized arm, exact original topology, facial relative shape keys, collision-skin match, all unrelated geometry including Krishna, face, saree and props, exact original rest skeleton and all underlying animation actions. No face/costume or story/voice changes.

## Visual and static review

Use controlled whole-arm neutral wrist 6° and gently cupped wrist 30°, elbow 24°/55° respectively, actual joints and same-scale orthographic skin renders. Compare the old rejected and new source in identical scripted anatomical poses and camera angles. The Krishna reference in a matching same-physical-scale view uses his actual native rest and previously approved held pose (not identical gesture, and no changes to his model). Anatomical view intentionally isolates skin, with separate actual band-wearing views. New candidate shows more natural continuous wrist taper and forearm shape, recognizable knuckles and nail beds instead of flat smooth tubes. These are actual renders of corrected original topology, not a generated concept picture.

Both neutral and 30° flexed independent static poses: zero nonadjacent local arm/hand triangle crossings, zero band-to-skin and band-to-band crossings, zero skin-to-saree and skin-to-blouse crossings in the tested positions. Flexed hand edge length 5–95 percentile range 0.859–1.069x neutral, six compressed local crease edges per hand below 0.55x retained (not declared perfect). Nearest band-skin distance 1.52–2.33mm in these tests. Source binary saved separately for owner review.

**Old extreme motion explicitly fails on redesigned asset:** actual existing native frame 82 had 24 local left arm-to-Krishna face crossings and three band-to-own-skin crossings (18, 34 and 28 pairs); no hand self-crossings. This is why the new natural arm shape must be approved statically before reauthoring the contact, wrist joint path and band deformation. Do not reuse old motion as if validated, do not render the full episode. No expensive animation or paid API used.

## Reproduction

From a fresh checkout with the exact prior native source in adjacent wrist_recovery folder:
```
blender -b ../wrist_recovery/E002_V11_Krishna_Wrist_Yarn_Candidate.blend -t 2 --python rebuild_native_arm.py
blender -b E002_Ammamma_Soft_Arm_Bind_Candidate.blend -t 2 --python organic_hand_surface.py
blender -b E002_Ammamma_Organic_Arm_Static_Candidate.blend -t 2 --python fit_natural_bangles.py
blender -b E002_Ammamma_Organic_Arm_Review_Candidate.blend -t 2 --python render_natural_arm_sheet.py -- candidate
blender -b E002_Ammamma_Organic_Arm_Review_Candidate.blend -t 2 --python render_natural_arm_sheet.py -- candidate_extra
blender -b ../elder_wrist_fullness/E002_Ammamma_Wrist_Organic_Volume_Candidate.blend -t 2 --python render_natural_arm_sheet.py -- rejected
blender -b ../elder_wrist_fullness/E002_Ammamma_Wrist_Organic_Volume_Candidate.blend -t 2 --python render_natural_arm_sheet.py -- rejected_extra
blender -b E002_Ammamma_Organic_Arm_Review_Candidate.blend -t 2 --python static_arm_qa.py
python compose_arm_sheets.py
```

## Saved candidate and actual render proof
- Editable candidate `E002_Ammamma_Organic_Arm_Review_Candidate.blend`: SHA-256 `72d834356ad05798811832fec5dd3ce8592005c16c74651096d25d562e28dd40`.
- Matched comparison `Ammamma_Arm_Rebuild_Matched_Comparison.jpg`: SHA-256 `46995dd455170c366d9aeaf18e25c15599de808442999ff50a15516acc3dec1e`.
- Same physical-scale skin reference `Ammamma_vs_Krishna_Anatomical_Reference.jpg`: SHA-256 `4584c53214be09a7c0a9f29ad400450ff41cfd46aefc0fe730d64a007ce81f0d`.
- Actual dorsal/palm and curved band detail `Ammamma_Organic_Hand_Detail_Sheet.jpg`: SHA-256 `d6dc501d0c84845b71b4e104353a14e848b2d2cd73237cae34099327694143d2`.
All three sheets inspected as rendered. The visual contour and surface changes are restrained rather than a dramatic replacement of the independent character. They require owner aesthetic approval. The old interaction is not production-ready.
