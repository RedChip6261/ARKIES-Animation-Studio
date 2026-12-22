# The saffron edge

The E001 direction for shot 32 uses Krishna's left hand to pull the lower front edge of Shiva's angavastram. The drape remains anchored at the left shoulder and waist. The reach, grip, gentle tug, release and cloth return use the same local 48 Hz clock. The selected material point is row 15, column 48 in the closed drape grid.

The shot enables `grasp` for a Krishna actor using `pull` and a Shiva actor using `idle`. Either disabling the shot flag or assigning Krishna's left wrist IK or individual left finger controls leaves the gesture to the ordinary pose editor. The automatic solver takes precedence over generic hand presets. Keep the actor spacing within reach. If staging changes, retest the shot.

During local frames 42 through 80, the two sides of the fold sit between the curved index pad and thumb. Krishna's hand follows the world-space material point as Shiva breathes. The hand solver respects the 99 and 88 unit arm segments and writes the ordinary rig markers. Direct seeks reconstruct the pose from shot time.

Run `node tools/grasp-audit.mjs` from the extracted folder. Add `--verbose` for per-frame diagnostics. The test scans all 110 timeline samples. It measures the anchor, distances from both cloth surface samples to the two fingers' nearest mesh vertices, wrist rotation and step, arm lengths and wrist bend. Distances are in Sunforge units. One unit is three millimetres at Blender export scale.

Triangle checks compare Krishna's left arm and hand with Shiva's arms, drape and costume. They also compare Krishna's left forearm and hand against his own costume, excluding the shoulder connection. These discrete checks do not verify unsampled in-between intersections, coplanar overlap, other body regions or arbitrary restaging. The local deformation is authored, with no general cloth simulation.
