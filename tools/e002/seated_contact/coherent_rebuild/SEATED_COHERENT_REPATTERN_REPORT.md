# E002 Ammamma seated garment recovery — RED, not approved

Scope: reusable native static garment test only, frame 32, Blender 4.3.2 CPU. No new scene, no hero, no motion and no episode render. Prior actual seated source (Seated_Static_Contact_Review.blend, Library libfile_0d30014589188191969374de3ba6d1cf, SHA256 9b1b1f26b7145d231983ec64d63a3510c8a89d13b79bc65f653d1e7c6f834779) preserved.

## Source and technical recovery

- Measured actual evaluated triangular skin/clothing/support meshes using BVH triangle-pair tests, excluding shared-index neighbours in self-overlap. This is not the earlier polygon-count metric (226 skin / 1310 layer); expanded original frozen cloth returns 436 skin / 2161 blouse layer / 16155 self triangle pairs. Original fitted blouse returned 567 skin / 1403 self. Seat, legs and floor were zero.
- Latest standing native body and collision-reference basis hashes exactly retained: body c4b42408e1ef6cd0a510c5db9f57377362cedbf7c1214eaacf447afbe2bc6a34; skin b1ae6d97dd1113bdef9f98d0ada311d10a475184f144c55e8c17b7e26a527387. Head/neck rig gap corrected 74.1277 mm to 0. Fixed-length arm rest geometry and original approved native hands retained. No swap of character identity or materials.
- Same connected 241 x 41 authored continuous fabric topology and original gold border material retained, 40 actual shared garment tuck edges. Rebuilt lower drape by measured seated-body horizontal cross-sections, finite timber support and original gravity-settled hem reference; explicit layer separation and lower fold slack.
- Corrected neckline/blouse with graph-diffused local coherent repair before physical thickness; actual final blouse external skin/self pairs 0. Actual wooden support top 0.364482589 m.
- Upper inherited strip initially dipped into the right forearm corridor. Measured form/chart and actual forearm extent (top z 0.70299 m; angular span −80..−19 degrees). Re-patterned rows 157–188 explicitly over that measured corridor, preserving exact seam and shoulder boundary. This gave zero full pre-thickness skin, self, layer, seat, legs and floor. Actual physical shell initially 180 lower-wrap self pairs but all external zero. Coherent material separate-distance relaxation gave 94 and finally 60 nonadjacent full self pairs while retaining realistic nonzero 0.35–0.7 mm thickness, zero external pairs.
- Independently reopened exact saved checkpoint and reproduced all measurements. Both palms near lap (left 1.93865 mm/right 2.92377 mm), primary body/skin bases exact, head gap 0; actual whole skin proxy returns 12 nonadjacent self triangle pairs, not classified/claimed resolved. Hero hidden for isolated test.
- Actual latest 3/4, side and rear stills (270 x 480, 6 samples) reviewed individually. Lower cloth now covers knees and rests coherently; hands/face connected; lap pose viable. **Visual rejection**: upper pallu reads as a horizontal bib across chest with exposed maroon midriff; unnatural arched shoulder loop; rear hip bulges like a bag. This is not acceptable traditional natural cloth. Low sample grain is not a reason for rejection; silhouette and clothing design are.
- A final diagonal pallu pattern, with original continuous seam/border, explicit waist-to-shoulder ramp routed closer to torso and smooth local shoulder/hip relaxation, was evaluated against actual posed geometry. All 3 clearance margins failed. Best by total physical external pairs: pre-thickness 319 skin / 176 blouse / 18 self; physical 643 skin / 298 blouse / 356 self, seat/legs/floor zero. Rejected before render. The current tightly seated arm/torso geometry and inherited strip pattern cannot simply take this authored diagonal route. Next genuine task requires coordinated seated arm/body pose and new tailored textile layout with real cloth material and fold/contact constraints as a new source branch, not more clearance tuning. This is a structural blocker, not a rendering problem.

## Explicit gate summary

| Actual phase | skin | self | blouse layer | seat | legs | floor |
|---|---:|---:|---:|---:|---:|---:|
| Original frozen garment | 436 | 16155 | 2161 | 0 | 0 | 0 |
| Full coherent first shell | 114 | 1222 | 0 | 0 | 0 | 0 |
| Re-patterned upper, physical | 0 | 180 | 0 | 0 | 0 | 0 |
| Coherent material distance | 0 | 94 | 0 | 0 | 0 | 0 |
| Outward-safe pre-thickness | 0 | 0 | 0 | 0 | 0 | 0 |
| Outward-safe full physical | 0 | 60 | 0 | 0 | 0 | 0 |
| Final diagonal physical, rejected | 643 | 356 | 298 | 0 | 0 | 0 |

Outward-safe exact checkpoint SHA256 ff3570fbf2e12f0d6b517c724ad13f09ee17cf92410d72a599124efeeab1ff29, Library libfile_f417686622ac8191906d2fe694c72df4. Static visual diagnostic libfile_64b27f14834081918ab9f9e46709b93e. Solver QA libfile_35adbc0d19c8819197c2d0679304bb1f; independent reopen QA libfile_0e9234d8bafc819181909ed21dfa758e. Final rejected diagonal checkpoint SHA256 aca6d3f9cd3d410571eb8a9c12199390bec0946c18210a2a6785b006c086bbca.

Do not use these files as approved cloth or user-facing cinematic deliverables. Strict seated gate RED. No motion or full render launched. Branch `codezero/seated-coherent-garment-rebuild`, source scripts and structured trial reports under `tools/e002/seated_contact/coherent_rebuild`. Shared workspace reproduction dependencies are the original native seated checkpoint and earlier coherent-standing helper `../conversation_native/garment_constraint_rebuild/solve_garment.py`.

Final rejected diagonal source: Library libfile_6a16d19124848191a803951e59ad092b; exact metric report libfile_15e7a99b00dc8191a5091fbd9df1bc90.
