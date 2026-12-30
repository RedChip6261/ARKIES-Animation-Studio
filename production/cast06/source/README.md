# Adrishya Agni | ARKIES Animation Studio

## Character studies 06

Every numbered drawing in **sheets** corresponds to the same number in CAST.csv. Each group opens independently. Extract the three groups into one directory for the full cast, design boards, source code and review tools.

| Group | Characters | Contents |
| --- | --- | --- |
| 01–12 | Krishna through the King | Original leads, ten Blender models and the shared review tools |
| 13–25 | Guru through the Delegate | Thirteen Blender models |
| 26–38 | Announcer through Household D | Thirteen Blender models |

### Open a character

- Open a file from **models** in Blender 4.3.2. Frame 1 is the standing study. Play frames 1–120 at 24 fps for the rehearsal. The saved solid viewport uses vertex colours. The C++ renderer adds the final ink and cel lighting.
- For Krishna and Shiva, open **leads/Choose.html** to switch between the two original procedural performers. **leads/approved_stage.html** retains the source stage. The GLB files hold the individual standing poses. Ammamma Lakshmi’s native file is unchanged.
- For the concept and render side by side, open the separately delivered HTML review locally. Select the name above the image. Use Costume or 360° view to rotate, Face to compare to the drawing, or Changes for the previous and current render.
- Each full-sized JPG in **sheets** includes two costume drawings, three portraits, colour keys and construction notes. Stature for the first two characters is their standing model measurement. Other displayed heights are design targets. Each illustration is scaled to its page. The angles in **art** come from the actual model.

### What is ready for review

The 35 revised actors use their existing performance rigs. The 34 human studies have separately shaped faces, brows, eyelashes, bridge, chin and neck geometry. The visible facial parts have animated blink, brow and speech controls. The archived head is masked. For adjustments, change the visible facial objects and their shape keys. Original controls on the masked head do not automatically drive the replacement. Chinni keeps the animal rig and articulated tail, with changes to the ears, crest, cheeks and fur.

The motion reel uses two seconds per character. The Blender clips use native frames 12–59. The original leads perform a reach and a block. These are silent movement studies with a moving camera. The viewer contains 24 rendered angles per person at 15° intervals. The first three retain their prior review imagery.

### Remaining differences

The drawings are the visual targets. The rigs simplify facial linework, hair strands, folded cloth, brocade, armour and jewellery. Some hand-held items in the drawings, including staffs and the ledger, are absent from the model studies. The standing pose can move a braid or shawl to the back. Belts, collars, drapes and skirts use fitted surfaces, skin weights and limited keyed motion. Extreme poses still need cloth clearance and finger contact checks. The clips share rehearsal timing and do not establish episode acting, dialogue sync or approval.

### Rebuild in a working copy

The full review uses Blender 4.3.2, GCC with C++20, Python 3 with NumPy, Node.js, ImageMagick, FFmpeg with libwebp and libx264, and Noto Sans and Noto Serif. The design layout additionally uses Pillow for reading dimensions and gutters, ReportLab, the Lora and Manrope font files, and Poppler for individual prints. The included typefaces and their OFL notices are in src/fonts.

Run these commands after combining all three archives. The review build regenerates the stills, caches, viewer and video. It leaves the supplied Blender sources in place.

```bash
bash rebuild_review.sh
python3 src/sheets.py
python3 src/sheet_export.py
```

To render changes to a single existing actor after the first review build, use their role identifier in the following commands.

```bash
blender -b -t 2 --factory-startup --python-exit-code 1 -P src/cache.py -- 1:2 ila
bash src/stills.sh ila
python3 src/turn.py ila
python3 src/reader.py
bash src/render_movie.sh ila
python3 src/assemble.py output/Adrishya_Agni_Cast_Motion.mp4 22
```

The optional construction source in src/sculpt.py loads src/groom.py, src/outfit.py and src/complete.py. It depends on the separate Cast05 input models. Use it only in a disposable copy with the earlier model directory as the first argument. It writes new files into **models**. The 06 models already contain the edits.

```bash
blender -b -t 2 --factory-startup --python-exit-code 1 -P src/sculpt.py -- /path/to/Cast05/models ila
```

The manifests cover the delivered revisions. The native audit checks the recorded hashes, target heights and a sample of seven poses on each rig. The earlier vector designs in **reference** are kept for source tracking. The new artwork is in **concepts** and **sheets**. A new performance or pose should be checked separately.

### Origins

Project assets come from ARKIES Animation Studio’s Cast05 and the approved lead stage. The [project source](https://github.com/RedChip6261/ARKIES-Animation-Studio) includes branch codezero/cpp-cast-lookdev-20261229 at 4a8e0dc9f33805b127dc84074964ca4a6c1038d3. The C++ cel worker uses the lighting and outline approach from studies 136 and 489 in [cpp-3d-styles](https://github.com/petergpt/cpp-3d-styles). Its MIT notice is included in src/STYLE_LICENSE.txt. The notice covers the style reference. The cast and concept art remain project assets.
