# Anatomy recovery, E002 (baseline pinned 74af6f6fb078d2facfc1c4dfb10b20ce86cdb454)

Baseline visual evidence: actual final contact sheets 1,3,5 inspected, not invented model sheet. 24fps cut boundaries derived from verified requests.tsv.

| ID | Timestamp (seconds), cut | Severity | Actual visual finding | Source cause | Corrective candidate | Validation |
|---|---|---|---|---|---|---|
| A1 | 2.250–6.958 cut 2, 36.250–42.375 cut 10, 70.917–77.000 cut18, 84.708–90.708 cut21, 117.583–121.958 cut29, 135.500–140.208 cut33 | major | eyes read younger/cartoon round; skinny jaw, fixed mouth crease | `_make_head`: raw orbit expansion 47%/56%, helper eyeballs ×1.41/1.49, taper jaw 14.5%, iris independently enlarged | lower proportional widening, more realistic lidded almond contour, sculpt malar pads, jowls, cheek hollow and lip shapes on connected CC0 topology | Blender actual render requested; after proof review needed |
| A2 | same cuts plus 19 portrait and 32 hair touch | major | sharply striped hat-like metallic cap, helmet shape and spherical bun | `_groom` aggressively periodic 14 stripe relief amplitude 8.4mm, strong tone contrast, ellipsoid bun with noise | irregular hairline, substantially reduced relief and tone contrast, 104 tapered physically attached scalp strands, 36 tapered physically coiling bun strands surface raycast to exact mesh | render front/3⁄4/profile/back, not shape claims only |
| A3 | cut18, cut33 | major | expression stiffness and gazing sideways, low-quality posing | fixed eye helpers and amplitude/spectral pseudo-visemes | preserve measured head landmarks and named eyelid/brow curves, expression integration agent implementing phoneme alignment and gaze | awaiting production integration and paired performance test |
| A4 | all Krishna close-ups (3/11/14/17/22/25/28) | major | stylized polished appearance; eyes wander, forward gaze not always coordinated | approved character geometry is source-locked, performance through existing cache | do not rebuild approved identity in anatomy pass; coordinate performance/shading correction with designated specialists | pending integrated benchmark |
 
No full-episode render permitted without user's benchmark approval. This anatomy patch does not rewrite cloth, rig or dialogue, and deliberately preserves body dimensions below neck.
