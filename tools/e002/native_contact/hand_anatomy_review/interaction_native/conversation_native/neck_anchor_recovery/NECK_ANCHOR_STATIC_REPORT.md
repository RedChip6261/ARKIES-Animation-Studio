# Episode 002 — Ammamma actual neck-anchor recovery (static candidate only)

## Cause
The exact native approved organic-contact source rig already had a head pose-bone translation of (-2.645,8.903,73.544) mm away from the neck tail: 74.128 mm joint separation. The head bone was not connected in the rest hierarchy; adjacent skin weights interpolated across the translation, so the pose stretched the neck. Previous post-skin smoothing could not resolve the structural offset.

## Correction
Remove the erroneous local head translation and keep the actual head at its existing parent neck joint. Keep original shoulder, all body bones, arms/hands/cloth, body mesh basis, original face shapes and Krishna asset unchanged. Avoid the prior added neck rotation; use gentle constrained head turn around the fixed skull/neck joint. Existing neutral face geometry remains byte-identical. Native static only; no replacement source or asset.

## Evidence
Two diagnostic frames 50 and 198 at 240×426, and neutral reference same camera. Actual images independently examined. Neck now visibly less elongated. Source joint gap 74.128 mm, repaired 0.00024 mm. Frame 50 p95 1.94093× → 1.27494×, max 2.15142× → 1.401× across 739 sampled neck edges. Frame 198 p95 1.94093× → 1.27178×. Neutral connected p95 around 1.244×. Outside regions lacking head/neck weights max drift 0 mm. Saved candidate independently reopened at frame 50: no nonadjacent triangle crossings in defined local neck band; no triangle intersections against visible fitted blouse and woven saree. Source and result original body basis, all original elder shape keys, all Krishna shape keys SHA identical. Clothing and body motion have not been evaluated across dialogue.

## Status
Mechanism repair demonstrated in static, not a final animation acceptance. Speaking versus listening expression remains too subtle; eyebrow/eye acting and shot staging need motion review. Gate B remains RED. No expensive/full episode render. No audio changes and no external assets/services. Original source SHA256: a6e8219f57b6cfbac32233b8674f688483788a05bab1388befb46b2c82f37b50. Candidate SHA256: c722032f2811e6c1700c1bb7c7417f44e90a72002a83919cc73cbc47656fc507.

Library checkpoint:
- `libfile_987a173338488191b73860daa32fc267` static visual comparison
- `libfile_6ae21fcacfac8191901fc6b747085f21` editable native static candidate
- `libfile_069a69371fb48191836bf2c1684cb550` report
