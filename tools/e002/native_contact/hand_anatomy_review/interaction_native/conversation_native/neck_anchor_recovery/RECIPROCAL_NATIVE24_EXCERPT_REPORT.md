# E002 — connected neck, differential lips and reciprocal gaze / native 24fps excerpt

**Gate B remains RED. Actual low-resolution review evidence, not approved cinematic benchmark.**

## Implemented
1. Root cause from exact native approved motion source: the posed head had a 74.128 mm separation from its neck joint. Removed the translation, preserving original character mesh/shape-key data, native skeleton rest bind, approved fingers/arms/saree and Krishna identity. Neck edge p95 fell from 1.94× to 1.275× (static).
2. Reauthored Ammamma's differential native mouth shape: earlier jaw key pushed both lip loops downward together. New corrective holds/raises upper lip while lower lip descends, retaining old source shape data and original manually annotated Telugu speech timing.
3. Actual elder pupil/iris rotated about existing eyeball centers toward Krishna's actual eyes; restrained head correction around connected neck joint. Native static V2 camera rework avoids blue background void and foreground face occlusion. Reaction frame has subtly warmer closed lips. All nonhead pose matrices remained unchanged in 14 measured anchor poses.
4. Earlier 9s 12fps diagnostic rejected after visual review: frozen gesture, near-profile/downward gaze and grain. No approval.
5. Native 24fps excerpt source frames 88–216 only, authored with 14 exact gaze/pose anchors, 216 native frame key values. Rendered 129 consecutive frames, no interpolation. Only original dialogue crop (beginning after 3.625s of 9s source), no paid APIs/music.

## Verified
- 5.375 seconds, 129/129 independently decoded frames, native 24 fps, 180×320 review resolution.
- Original source PCM SHA256 f505697cfc6afa2cd9f5c8fd004f8038391a8a409bb4881da9b3b28ec644f708. Exact 258000-sample crop from original starting at sample 174000, crop WAV SHA256 4bc3aa79850f5109ce013b29b61ca4de8c101534b080f62444653902d76a5f3c.
- Decoded AAC audio cross-correlation offset 0 samples and correlation 0.9966478 versus original exact PCM crop.
- All 129 source render frames head-to-neck gap 0.000mm; tracked hand/forearm endpoint drift 0.000mm (elder native finger endpoints included; Krishna digit components verified separately at sampled contacts).
- Native production contact algorithm replayed nine actual frames (88,100,128,129,146,191,192,198,216), including immediately before and after both camera cuts: 0 elder↔Krishna intersections, 0 elder hand self/interhand intersections, 0 skin↔blouse/saree and garments↔Krishna intersections, 0 Krishna distal interdigit intersections. Existing proximal near/far Krishna digit component triangle intersections 20/22, and saree↔blouse triangle overlaps 1046–1104 remain; intentional overlap versus defect not completely adjudicated and no zero-overall-clipping claim.
- Visually examined all 129 actual decoded frames on four timestamped sheets. Speaking shape and blinks visible, motivated change from elder speaker to Krishna reply and elder listener. Neck remains attached, eye line more legible, no obstructed hero face or background void in V2.
- The review interface does not support audible audio input or at-speed video perception; decoded audio alignment and sequential frame inspection are evidence but are not a substitute for actual normal-speed human playback.

## Remaining
Body/arm gesture is still the preserved but essentially frozen conversation pose, so restrained facial animation alone does not meet organic performance criteria. Some facial styling and visible low-sample render grain remain. Full Telugu phoneme accuracy and actual-at-speed artistic performance require human perceptual review. Do not render the 150s episode until approved benchmark and all other gates, including seated drape, are resolved.

Standalone project checkpoint and source branch keep prior source intact. The full episode remains unapproved.

## Exact Library checkpoint
- `libfile_e8e5f5ccebc88191af73c01aa67b3106` native source
- `libfile_04700b0bde448191a73b2bcdf5652d5e` actual V2 static sheet
- `libfile_463504f029708191a99bcec97df461eb` native 24fps excerpt REVIEW ONLY
- `libfile_8cc920f1694c8191afda4e2f05cdaea5` report
- `libfile_68a3b60b47d08191a17846e7d5d48001` exact PCM crop
- `libfile_d08bb492377481918c59c997d2453689` compressed every-frame pose replay
