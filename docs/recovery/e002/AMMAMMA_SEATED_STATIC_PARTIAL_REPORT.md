# Ammamma — native seated saree support investigation (PARTIAL / REJECTED FOR PRODUCTION)

Exact immutable input: approved organic hand/contact source branch at
`f05681fceb2166b219955fc06ae3db6d2188575d`, native .blend SHA-256
`929729149fe81c7d8bda874af519f98f57d6e5502cc417fbb4657ab5b322be95`.
The input byte hash was rechecked after all work. The approved standing action,
Krishna, native character mesh and source material assets were not overwritten.
All work is isolated in a new diagnostic branch and editable files.

## Result and limits

The real seat top was fitted to the actual posed elderly skin, not guessed:
0.36448258 m; measured underside inside footprint 0.37348258 m. The stool
surface, four legs and floor are true geometry. The final static cloth has an
actual native physically settled lower wrap, continuous reconstructed pallu using
the original 40 shared waist tuck edges, original gold border/material indices,
and native hand rest poses. Fixed-foot native leg IK foot drift in the seated
pose: left 0.0000761 mm, right 0.0001354 mm. The actual visually reviewed three
angles show visibly improved lower folds, gold hem, full leg coverage, exposed
timber stool legs, no obvious support penetration, and a more believable sitting
silhouette than the prior failed chair projection. The actual upper strip and
right forearm still intersect, the left hand sits ~14 mm above the nearest
fabric in the selected pose, and the old shoulder pallu remains slightly arched.
**Do not claim natural final seating or animation approval.**

Final native mesh triangle pairs after solid thickness and frozen evaluated
cloth: skin 226, blouse 1,310, seat top 0, all four seat legs 0, floor cloth 0,
seat skin 0. These are triangle-pair counts, not individual visible holes.
Full source actor skin includes hidden areas; no zero-visible-clipping claim
is made. Native wrist placement search reduced left side 393 -> 22 pairs,
overall 597 -> 226. Right side remained 174; the residual full skin includes
30 thigh contacts. No full seated motion or episode rendering began. The tested
physical settle was a static held-pose diagnostic (32 simulated frames), not
a viewer-ready seated transition.

## Bounded attempts and evidence

- Initial coarse pinned-cloth simulation started with 175 skin, 338 blouse and
  160 support pairs; cancelled before costly run and rejected.
- First shell failed: 715 skin and 4 seat pairs, max edge 0.421 m. Located exact
  reversed shared seam indices 2172…532; the real pallu connects to the top
  waist across 40 shared edges, not the last wrap row. No glued disconnected
  panels were introduced.
- V2: support-aware section shell, corrected shared seam and rear hem; skin 467,
  blouse 779, seat 0, legs 6, skin-floor 0. Max edge 0.073 m. Visually better
  but insufficient. V3/V4 4.36°/5.86° wrist targets improved actual rest pose,
  but exposed leg/skin, rejected. Dedicated new fixed-height cloth section mesh
  was tried separately: 902 skin, 412 blouse, 430 seat, legs 0. Its silhouette
  covered the stool like a skirt over a box, rejected.
- Real native Blender 4.3.2 gravity settle on actual 9,881 connected original
  control vertices, exact skinned body/blouse, actual finite seat, four legs
  and floor colliders; no post-solver support projection. Final subdivided
  solid result: skin 506 / blouse 7,729 / seat, legs and floor 0. First 32
  physics frames audited at 1,4,8,12,16,20,24,28,32. Upper pallu collapsed,
  rejected as a whole, but lower skirt folds and actual support path preserved.
- Independent static composite used this actual settled lower skirt with the
  stable upper drape and original gold border connected via 40 measured shared
  waist tuck edges. Composite actual QA skin 597, blouse 1,361, support/legs/
  floor 0. Independent region classification: 567 arm/forearm/digit pairs,
  30 thigh pairs. Final pose search kept cloth frozen, existing native hand
  geometry and fixed bone lengths; 226/1,310 remaining. Both actual candidate
  front/side/rear render sheets were visually inspected at native 270x480.
  No claim of collision-free actor cloth or all-frame seated movement.

## Reproduction

Scripts are in `tools/e002/seated_contact/static` with helper in the parent
folder. Run from that folder in Blender 4.3.2 (CPU), passing the exact approved
source .blend. The scripts are independent diagnostics; retain generated
filenames in the same folder because later probes load them by name:

```sh
blender -t 2 -b "$APPROVED_NATIVE_BLEND" --python-exit-code 82 -P seat_shell_v2.py
blender -t 2 -b "$APPROVED_NATIVE_BLEND" --python-exit-code 82 -P seat_shell_v3.py
blender -t 2 -b Native_Seat_Shell_V2.blend --python-exit-code 82 -P settle_native_cloth.py
blender -t 2 -b Native_Seat_Physical_Settle.blend --python-exit-code 82 -P composite_seated_static.py
blender -t 2 -b Composite_Seated_Static.blend --python-exit-code 82 -P seated_pose_contact.py
```

Input SHA-256 and evidence:
- V2 .blend `96e496aedfca1561b48d6739c1b6c6a314653acf3231878a9c1ab36328b4350b`,
  Library libfile_2e8e4ffd96248191b0a0a7033bc9453e.
- Actual native physical settle .blend
  `7a646f68414a2ab85dddb89e93d2c7162424e8ab9e8cff3fc05f010badf781d2`,
  Library libfile_7158210121a08191826fb65be4f67e10;
  full sampled audit libfile_c1ce8a7abc888191a5c8e11f4f0a9f1d.
- Composite .blend
  `eb1337017b06cd840d40c4aa488c92ed9153c299fc877d56f75427df00c4d007`,
  Library libfile_a530e8667ac88191a83488b3715ef694; QA libfile_aa8c5d3fa76c81919a8698f6782f20f1.
- Final partial editable static .blend
  `9b1b1f26b7145d231983ec64d63a3510c8a89d13b79bc65f653d1e7c6f834779`,
  Library libfile_0d30014589188191969374de3ba6d1cf; QA libfile_00b5250b9b588191a605bdf6f811b957.
- Real native 3-view sheet original JPEG SHA
  `1bceb18897e9ef3718c999ef7dea7fcf5066cd5e903d08c3e479827f74868a26`.

## Next correction strategy

This branch is an honest isolated partial investigation, not a production merge.
The existing garment identifies itself as a connected *visible tuck shell* whose
inner occluded fabric is not fully patterned; repeated projection or physics
starting from its overlapping rest sheet is not reliable. Preserve the working
actual lower support route and author a fresh collision-free upper pallu pattern
at the seated pose, then contact-aware right forearm/hand placement and bounded
thigh clearance. Validate native arm and garment contact from multiple views,
and only after static visual approval author a true seated transition with
all-frame replay. No full episode render or voice changes were performed.
