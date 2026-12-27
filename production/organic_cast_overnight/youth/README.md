# ARKIES organic independent cast review – youth/work cohort

This additive branch develops ten distinct actual 3D character candidates.
No original locked Krishna or Shiva assets were modified. Candidate aesthetics
are not user-approved final characters. The cast design records include
explicit proposals for unnamed role ages; the canonically named Karthik retains
his royal identity and independently authored clothing, face, hair, anatomy.

Rendering foundations:
- Blender native editable quad cages, 49 bone skeletons/30 finger bones,
  normalized weighted skin/cloth, scoped native contact and expression studies;
- Original ARKIES C++ raster (user-provided Ammamma Studio source) for authentic
  actual evaluated character camera views and frame diagnostics;
- Embedded vendor Three.js r180 (MIT) viewer, actual CPU module runtime geometry
  and pose validation. Local WebGL browser unavailable; do not claim browser pass.

Data foundation: MakeHuman CC0 asset base and morph target files from pinned
makehumancommunity/makehuman commit a8bc2d54ff0ac92e78ff71431b1023eda42bf482.
Original LICENSE.ASSETS.md and LICENSE.md cached here; no MakeHuman application
source is used. SHA-256 source inventory accompanies the package.
C++ source was supplied by the user's ARKIES Studio package, not downloaded.

Build without paid API:
1. Python 3 with NumPy/SciPy/Pillow, Blender 4.3.2+, g++ with OpenMP, ffmpeg, Node.
2. Run `make raster` in this directory.
3. `python3 src/organic_cast.py ROLE` to generate actual source geometry and C++ preview.
4. `blender -b --factory-startup --disable-autoexec -t 2 -P src/build_native.py -- ROLE` to create rig, weighted native asset and measured static pose checks.
5. `python3 src/render_native.py ROLE`, `python3 src/three_viewer.py ROLE`, then `node src/test_three_cpu.mjs ROLE`.
6. Reopen the native file and run src/solve_contacts.py, src/verify_contact_actions.py
   and src/expressions_study.py as documented in each source. Do not treat
   successful execution or limited test results as universal animation approval.

Versions are archived. Karthik V10 reference source snapshots in versions/karthik_v10
match the source of the verified standalone Karthik model. Later face recovery
changes affect nonroyal candidates only. No full episode rendering or storyboard
production is begun by this checkpoint.
