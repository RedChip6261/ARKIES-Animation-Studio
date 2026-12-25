# Q garment recovery, bounded local corrections
Baseline 8b4b4f92dda7bdfb17d08697df3bf102889b4c50; original module
SHA256 121ee61b7f77d023db4434edc85f92d0f871b777ff16e6c4622b2b68dddee295.
Selected candidate SHA256 9bb0f33c8202d1ed7f0fd6e4556676c69dc2d9775c955c3d4ff5b04205f8b603.
No shared checkout or branch modified. All actual frame tests local Cycles
360x640, 8 samples without denoising; native Q denoised source artifacts remain.

A front knee visible dark slit: actual ray audit x168..175,y377..396, all
160 first hits skirt both before/after; actual skirt evaluated boundary edges
0, nonmanifold edges0; body overlap0. Actual normal |dot camera| min .298→.777,
median .963→.970. +15-degree alternate verifies crease removed. Local
rest x-.073,z.518 front patch smooth only, seat fade using existing thighs.
No changes in skirt lateral volume, no extra surface inflation.
A collar wedge x62..75,y508..522: source closed blouse topology; baseline
67 empty,106 blouse,37 skin; candidate116 empty,57 blouse,37 skin.
This is raised cloth neckline lip/underside silhouette, not torn hole.
Localized physical paired clearance 7→2.8 mm on neckline edge, same skin
hits, black wedge visibly reduced; slight neckline seam remains.
A short sleeves now circumferential and rounded rather than pointed.

Cut10 actual t37.875: conservative body overlap blouse99→64,pallu0/skirt0.
Sleeves materially smoother; modest central bust fabric relaxation and
front gold border margin helps but small shading variation remains.
Clothing retains V11 waist fit, seat correction and connected rear drape.

Cut33 f3292/t137.167: Q baseline blouse664/pallu0/skirt0; candidate
614/0/0. Arm-axis sleeve cut (.115m humerus, blended by weights) cannot
resolve self-crossing raised pose alone. Independent actual skin triangle
subset (>0.70 arm vs torso weights) shows right arm/torso73 overlap pairs,
left0. Rig path correction mandatory; no approval of this shot.

Cut24 t101.25: 9350 skirt rays first hit cloth; zero body ahead; actual body
skirt overlap0 before/after. Mapped stove-lit dent px57,430 to rest x+.064,z.669.
Localized ROI304 pixel normals |dot| min .251→.847, median .893→.890,
specific dent .251→.885. No extra volume; same seat fade. Residual broader
fabric folds remain physically plausible, further native motion QA needed.
# Q hair-part shadow defect — localized source correction
Baseline: exact Q commit 8b4b4f92dda7bdfb17d08697df3bf102889b4c50. Actual Q A_after.mp4, decoded frame97 neutral and frame145 warm, shows discontinuous dark spots at center part.
Root cause: not an open skin hole. Evaluated frontal BVH on actual weighted scalp/lock geometry, x +/-6mm, z>=1.490m: 360/360 rays hit hair before skin. At x=0, 20 rays hit lower scalp and 32 hit raised lock panels; mean adjacent sampled depth change 0.709mm. Oblique views show discontinuous self-shadow at alternating panel ends. Below-hairline skin correctly remains exposed.
Source correction: a single recessed longitudinal underlock (~5.2mm wide, 1.45mm relief), sampled along existing scalp and appended to actual lock mesh. No body, rig, other locks, hairline/crown shape, bun, materials, cloth, facial keys, or lighting altered. After: 360/360 coverage, center 52/52 longitudinal rays hit lock surface, mean adjacent depth change 0.454mm. Actual same-camera front and paired ±30° views show dots removed, continuous natural part remains.
Integrated A proof: rematerialized exact Q shot 2 at frame48 [202,204] (offset95, count1), actual original actor, staged with only patch, existing frozen Q camera JSON, selected frame97 and145. Local renderer lacks OIDN; grain is diagnostic only. No full A video or full episode render performed here.
Patch: q_part_seam_recessed_underlock.patch, SHA256 289c855d9f6affd9e3e807e505219581c90887f11e5c03fadc49b08a1bccb31f.
Evidence: PART_SEAM_SAME_CAMERA.jpg; stageq/views/view_097.png, view_145.png; baseline decoded proofs proof_01.png and proof_03.png.
