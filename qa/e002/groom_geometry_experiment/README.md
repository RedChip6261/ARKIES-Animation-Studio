# E002 Ammamma geometry-groom experiment — unapproved checkpoint

Parent commit: e32ce852d72d6544f4cea44594aa5399605b3476
Exact native baseline SHA256: bbca7817e31926f24d36e8b524d0f9687edb463f9d6ef4b5cbe30293f986ffba
Native candidate: E002_Ammamma_Smoothed_Groom_Candidate.blend
Candidate SHA256: f84706d89056f9a9c29275bffaa08551fcfa07328dab5268160a1837c3bca23a
Matched actual Blender 4.3.2, 360x640, 32-sample proof: E002_Ammamma_Groom_Exact_Matched_Pairs.jpg (frames 96 and 36 original vs candidate).

The native binary and render proof have been preserved in the owner's saved files separately. This branch contains the reproducible experiment scripts and exact QA records, not a production integration. Run the look experiment on the exact native source, then geometry_groom.py on its candidate, then groom_smooth_diagnostic.py on the new candidate. Reopen using verify_look_native.py.

Actual result: 338 new rig-parented editable curve paths, preserved original topology/weights, animation FCurves, shape keys, camera and frame range; original lock panels receive bounded sub-mm geometry changes. The new grooves are visually more hair-like but still show unresolved smooth temple and bun, angular crown, and imperfect character grading/style. The experiment is not artistically approved. Do not initiate a full episode render or merge this branch without review.
