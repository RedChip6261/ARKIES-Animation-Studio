# R4 bounded waist rim recovery
Actual P native cuts 8 (33.208333 s) and 10 (38.208333 s) showed a flared
hollow rim opening at the front waist under torso flexion. Earlier whole
drape overlay experiments were rejected; the relevant issue was the skirt
rim itself, not the front pallu.

V9 creates a physically continuous, invisible waist-only fitting guide from
actual torso/hip polygons and exactly corresponding body skin weights,
restricted to waist Z range, absolute X and pelvis/spine weights (excludes
hands, arms). Only upper boundary-ring vertices receive full weight;
one adjacent ring has 0.48, a second 0.10. The 10mm clearance is applied
after lower-body collision and seat corrective modifiers but before physical
fabric thickness. Rear V8 carrier uses the corrected skirt, preserving
the connected rear strip. No skin masks or broad inflation.

Actual local production render_set.py six-sample 360×640 same-camera
same-pose images (no denoising in local Blender) are in qa-cloth-r4.
Cut8 and cut10 opening is materially reduced and upper garment now reads
as an anatomically fitted waist, without old hollow lip. Minor edge
irregularity and side seam remain possible. Actual conservative garment/body
triangle overlap pairs (blouse/pallu/skirt) cut8 46/0/0; cut10 52/0/42.
No new sampled skirt-body intersections relative to P; no absolute
clipping or all-motion claims. Native denoised motion QA still required.
Selected V8 fallback preserved separately, exact prior SHA
7665bb1ec9888c638ec4e7ceabe61f7086e77ce5a94ce57cd39c02abac6cfa67.

## Seated regression and final V9b selection
Unconditional V9 waist fitting produced 583 skirt/body triangle pairs in
the grounded seat diagnostic, despite plausible front/side stills. Rejected.
V9b multiplies the localized upright rim group by a smooth inverse seat-flex
driver (existing left/right thigh LOCAL_SPACE X transforms), before the
waist-only modifier. This restores baseline seat geometry without disabling
lower skirt collision correction. Actual grounded seat front and side
rendered with a visible floor and wooden support. Exact V8 control and V9b
both measure blouse32/pallu215/skirt0, so rear V8 seated pallu overlap
remains unresolved but no seated regression was introduced by V9b.
Final SHA a5772c4b61a16388b28eee3477da82987773ce91e740ac1243a594c441d10801.
Exact final V9b production source was also re-rendered through both
actual cut8 and cut10 camera/pose caches at 360×640 with four undenoised
samples. The waist rim remains fitted in both visible frames and their
triangle counts remain identical to upright V9 (cut8 46/0/0; cut10
52/0/42). See cut8_final_after.png and cut10_final_after.png.
