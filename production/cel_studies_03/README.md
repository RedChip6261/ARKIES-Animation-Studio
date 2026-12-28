# Cel studies 03 · Character contact and acting review

Response to [Code_Zero’s independent review](../cel_studies_02/CODEZERO_INDEPENDENT_VISUAL_REVIEW.md). **Four revised candidates, no approvals.** The source sheets matched the four reviewed Git blobs. [Machine checks](results.json) and [cast status](manifest03.json).

|Comparison with study 02|Five-second movement|Observation|
|---|---|---|
|[Lakshmi](r3/lakshmi.jpg)|[MP4](r3/lakshmi.mp4)|Preserved the green and gold weave, reshaped the pleats, moved the hanging panel inward, fitted the waist against the animated body and adjusted the hand contour. The back panel still stands away at the lower edge. Hair strands read more cleanly but remain regular.|
|[Ila](r3/ila.jpg)|[MP4](r3/ila.mp4)|Tapered the existing connected wrap, adjusted the hip case, enlarged the feet and added a curved braid with follow-through. The horizontal transition at the waist and rear fold still need artistic review.|
|[Tata](r3/tata.jpg)|[MP4](r3/tata.mp4)|Added 37 head-weighted silver beard locks, fuller forearms, modified pleats, a lifted hem and a closer bundle. The beard edge is uniform. The lower garment still needs a stronger split-leg silhouette.|
|[Karthik](r3/karthik.jpg)|[MP4](r3/karthik.mp4)|Rounded the tunic and shoulder plates, shaped the trouser seam, adjusted hand volume and keyed a focused expression. The shoulder panels and cuff transitions still look stiff.|

[Editable Blender archive](https://chatgpt.com/library?file_id=libfile_5dce55ab4bac8191b5e5fcdb83eab057&account_id=personal) · private owner access, re-downloaded and verified. SHA-256 `381b50153d6944c8868cdddae843b6a781c9549259118e9087b855198a4a7552`.

[Normal speed](r3/play24.mp4) and [half speed](r3/play12.mp4) show Lakshmi, Ila, Tata and Karthik in that order. The shared action source and editable scenes are for inspection only.

## Scope and limitations

Blender 4.3.2 Cycles CPU produced the new four-view and detail panels. Study 02 panels come from the exact prior sheets. The common shader uses graded transitions between shadow bands and a grazing-angle contour. The locked Krishna and Shiva sheets still have clearer eyes, more expressive poses and richer fold shapes. No lead assets were edited.

The clips use Blender's evaluated animated meshes and an included CPU C++ rasterizer with depth testing, vertex colours and cel lighting. The editable scenes store the actions. No cutouts, dialogue, interpolated video frames or external generation services were used. The motions use torso sway for a weight shift, a turn, two blinks, expression controls, a partial grip and release and keyed fabric motion. No walking, physical cloth simulation, prop grasp, lip sync or dynamic balance certification. The small review framing limits finger visibility. The clips are silent.

Each character JSON records triangle intersection counts on the evaluated body against selected principal garments at frames 1, 29, 52, 66, 87 and 120. Hand JSON covers nonadjacent body-face collisions involving finger, hand or palm weights over 0.05 at 17 poses. Neither test proves continuous clearance, positive spacing, cloth self-clearance or accessory fit. Facial parts, jewellery and prop contacts require separate checks. Full-resolution output and storyboards remain gated.

## Reproduce in a clean working copy

Use the study 02 r2 sources and runtime folder. Extract Lakshmi's study 02 blend from its private archive. Use Blender 4.3.2, Python with NumPy and Pillow, DejaVu Sans, G++ and FFmpeg. Run from this directory with separate writable outputs. V6 replaces its declared outputs on a cache miss.

```sh
mkdir -p r3 refine/r3 final/r3
g++ -O3 -fPIC -shared motion.cpp -o raster.so
python v3.py
blender -b -t 4 --python-exit-code 1 -P contacts.py -- lakshmi karthik ila tata
python move.py
python refine.py
blender -b refine/r3/lakshmi.blend -t 4 --python-exit-code 1 -P fit.py
(cd final && blender -b -t 3 --python-exit-code 1 -P ../contacts.py -- lakshmi)
blender -b final/r3/lakshmi.blend -t 4 --python-exit-code 1 -P last.py
python motion_lakshmi.py
cp final/r3/lakshmi* r3/
blender -b -t 3 --python-exit-code 1 -P detailed.py -- ila tata karthik lakshmi
python assemble.py lakshmi ila tata karthik
python playback.py
```
