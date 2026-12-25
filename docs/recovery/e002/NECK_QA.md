# Cut 2 cervical deformation root-cause recovery

Source integration local HEAD 3f13a53619ed576e9551e877f089029df9522913; original rendered source 86a139f41ee26bf791b98eded412076b40d1ad5a. Actual rendered cut 2 diagnostic `cut02_0054_0072`, exact frame48 [108,144] and 18 native frames, selected local frame 9 (62/24s absolute). Camera is actual source camera; baseline camera receipt reports authored delta zero. All three comparison renders use the same camera and lighting, Blender 4.3.2 Cycles 16 samples (local build lacks OIDN, grain is diagnostic).

The notch under Ammamma's jaw is NOT a normal shadow or viseme distortion. Hard weight cutoff at z=1.335 instantly replaced existing neck/spine/head weights with 100% head, causing long polygons to stretch at independently retargeted head rotation.

Evaluated mesh edge lengths on exact anterior chin/neck region (1,863 edges):
- Existing actor with active dialogue/emotion keys: maximum ratio 5.7692 times rest, 39 edges > 2x.
- All facial shape keys zeroed, same pose: 5.7759x, 39 edges > 2x. The visible notch persists.
- Blending already hard-overwritten head and neck mass: 2.1495x, 2 edges > 2x.
- Continuous interpolation from ORIGINAL CC0 bone weights, earlier transfer on anterior chin: 1.4975x, zero edges > 2x; no severe compression (<0.4x).

Chosen source patch: `neck_weight_gradient.patch`, only replaces hard cutoff, not shapes, body topology, cloth, lighting, bones, gaze, keys or audio. It uses a normalized weight mixture between original skin weights and head bone, preserving non-bone masks. Actual comparison `NECK_SKINNING_SAME_CAMERA_COMPARISON.jpg`: angular notch eliminated with naturally smoother neck and aged facial volume preserved. Local technical/visual check passes. Integrated branch cut2/cut10 motion QA should be rerendered with changed source key. No claim of every episode shot being certified; no full render.
