# Adrishya Agni cast review

Open **Cast.jpg** to compare each model's head, hair and costume. Open the matching lowercase rig ID sheet for the full turnaround. The four full views and the first close-up use Sunforge's walking pose at zero-based frame 38. The last close-up uses frame 40. The camera follows each actor, so these sheets cannot measure relative heights. Color chips give the unlit material colors. Each camera move rotates the Sunforge light with the viewer.

Krishna's base mesh remains the approved Sunforge model. This sheet includes his optional right wrist seal. **Krishna_thread.jpg** follows the black cord below the bracer at three angles. The actor's left hip knot remains visible as the camera turns. The thread is absent from an unmodified Sunforge pose.

## Visual review

- Shiva's tilak was partially hidden on the first pass. Raising only the central hairline exposes the mark in the revised close-ups. Gold studs, short curls and a broad shoulder silhouette differentiate him from Krishna. The saffron cloth crosses from Shiva's left shoulder to his right waist. A loose panel hangs down the back.
- The unnamed village teacher has greying hair and a moustache. The teasing boy has a short crop and a green vest. The testing student has a longer fringe and clay-red vest. The hair, builds and palette are proposed choices for these roles.
- Ila has a long braid and blue drape. Tata has a pointed white beard and blue-grey shoulder cloth. They still share the athletic base rig. Their torso tailoring and posture need individual review, especially Tata's visible neckline.
- The teacher, Ila and Tata were captured before the final adjustment to the rear fabric edge. A fresh capture should show a more continuous border and softer folds. Shiva's sheet uses the revised cloth.
- Every model beyond the approved Krishna base remains provisional. These 45 views support a visual identity check. They do not establish exact physical proportions, contact during motion, fabric clearance, or acceptance for release.

## Repeat the checks

Use the project root, the normal Node and Playwright dependencies, and the same Chromium executable as the benchmark. The sheet compositor also uses Bash, ImageMagick and fontconfig. Manrope and Noto Serif give the original typography. Set CAST_SANS, CAST_BOLD and CAST_SERIF to alternate font file paths if needed.

```sh
node tools/character_test.mjs
python3 tools/capture_cast.py --build-only
python3 tools/capture_cast.py
bash tools/character_sheets.sh .cache/cast qa/cast-new
```

The capture build runs in a temporary directory and leaves the primary viewer untouched. The compiled camera adapter was checked against the original capture viewer. Its only bundled difference was an unrelated GLB export visibility check. The packaged capture command itself has been tested through the build stage only. The compositor was run on the existing captures.

**geometry.json** records 63 samples across seven poses of each actor, including a separate threaded Krishna and a return to the unchanged Krishna. The test verifies expected position counts, finite attribute values, matching buffer lengths, valid triangle indices and identical initial Krishna positions on return. It also exercises hair motion.
