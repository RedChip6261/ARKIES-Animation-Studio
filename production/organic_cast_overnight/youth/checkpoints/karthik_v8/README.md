# Karthik V8 native candidate (unapproved)

Original independent body/face/hair mesh from the verified CC0 MakeHuman assets,
with 49 native bones including 30 finger control joints. Exact approved Krishna
GLB was read only and not modified. Same-camera comparison demonstrates an
independent design; visual quality still below the approved Krishna style.
This is not the finished character or episode.

Actual neutral native mesh: zero body-to-garment/ring polygon pairs.
Raw targeted poses: both finger tests and both forearm directions zero
body-to-clothing overlaps; left inward upper arm +13° required contact correction.
Corrected +13° LUpperArm retains requested angle with +8° parent shoulder
compensation. Three arm endpoints independently re-opened from the compressed
native study and all three proved zero body self-overlap and garment overlap.
No continuous locomotion/seated cloth/hand-object interaction/viseme approval.
C++ sheets are exact evaluated Blender geometry, not a generated raster.
Embedded Three.js HTML data quantization is verified; WebGL browser execution
not verified here (local Chromium executable absent, official download blocked).

Reproduction: put versions/v8/organic_cast.py and designs.py into src/, retain
data/, vendor/, and compile raster.cpp with g++ as described by the licensed
Ammamma reference renderer. Run python3 src/organic_cast.py karthik, then:
blender -b --factory-startup --disable-autoexec -t 2 -P src/build_native.py -- karthik
python3 src/render_native.py karthik; python3 src/three_viewer.py karthik
The original MakeHuman asset license is included. MakeHuman source code is not used.
