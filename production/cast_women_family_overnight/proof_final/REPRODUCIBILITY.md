# ARKIES native cast review source recovery

This branch contains additive source, proof and manifests for the 12 women/family candidates. It does not replace Krishna, Shiva, Ammamma, or the studio's approved main assets. No new role carries user artistic approval or full episode production approval.

## Exact source layout

- Restore each selected role package into `output/<role>/`, preserving the `geometry.npz` and `native.json` pair and the actual `<role>_native_expression_rig.blend`. Use each ZIP's checksum manifest. For split archives, extract all parts together and run the included RESTORE.py, which verifies the original archive SHA-256.
- Native source geometry hash is SHA-256 of actual little-endian float32 vertex positions concatenated with native triangle packet as int32. Source polygons and quads are retained in native.json.
- Copy the verified CC0 MakeHuman input archive into `data/`; source attribution and CC0 license are included there. No protected commercial source model is required.
- Existing ARKIES repository `vendor/three.module.min.js` and `vendor/three.core.min.js` are exactly the verified Three.js r180 MIT inputs. Copy both to `work/vendor/`; add package.json containing {"type":"module"}. SHA-256: module e2b5ee6bccd38fd6d8a2428546b83c5f2426d84b152ef82be8055556e3b40eb6, core 61ba0df005b05991361d040d8ff670e1aadfd0ce7aeebd1fdb0725957a8957de. Preserve its MIT license.
- OpenVibeModel's independent native topology checker was pinned and used read-only under MIT. Its version and actual results are in the QA files. No external model writes or API generation used.

## Actual CPU hybrid render

From this directory, with Blender 4.3.2, Python 3 + NumPy/SciPy/Pillow and Node.js:
```bash
mkdir -p work/vendor
g++ -O3 -fPIC -shared -std=c++17 -fopenmp src/raster.cpp -o work/raster.so
g++ -O3 -fPIC -shared -std=c++17 -fopenmp src/raster_three_bridge.cpp -o work/raster_three_bridge.so
python src/export_glb.py ila
node src/validate_three.mjs output/ila/ila.glb
python src/render_three_cpp_bridge.py ila
```
The exact static geometry GLB (not a skinned/animated GLB) enters Three.js Scene/BufferGeometry and PerspectiveCamera. Native Blender .blend rigs/actions are the editable animation source. The real projected coordinates are consumed by the C++ deterministic raster. No WebGL screenshot or GPU claim. Native Blender scenes/rigs are retained and independently audited.

## Native action checks

```bash
blender -b -t 1 --disable-autoexec --python-exit-code 1 --python src/native_motion_test.py -- ila .22
python src/render_motion_packet.py ila hand_motion_0p22
blender -b -t 1 --disable-autoexec --python-exit-code 1 --python src/native_reach_diagnostic.py -- ila
python src/render_reach_comparison.py ila
```
The scoped 48-frame native gesture is intentionally not an arbitrary physics solver. When a role's evidence reports action-specific pose corrective keys, restore the exact verified reach action BLEND, not just the base expression rig. All actual native source/animation files are separately preserved.

## Connected unstitched cloth

`reconstruct_connected_sari.py` builds native one-island skirt-to-pallu tuck candidates from each prior independently modeled source. A shared native skirt ring arc, real body/blouse clearance support and smooth Hermite transition replace the pasted separate waist ring. Actual audited geometry and role-specific native binding remain editable. Full walking, sitting and arbitrary body contact simulation remain unverified.

## Facial correction

`refine_blink_native_targets.py` is an actual static source-indexed closed lid correction; `apply_corrected_blink.py` applies a checksum-guarded update to an exact prior native expression rig without replacing the original. The current native expression archive already has these linked target corrections. Face insert contacts are separately disclosed; this does not assert fully fused orbital/skin topology or Telugu phoneme lip sync.
