# E002 Native wrist + saree motion integration (diagnostic only)

This is a **scoped, silent 120-frame/5.000 s Blender-native wrist interaction fixture**, not an approved episode, production character redesign, complete knot-tie simulation, or claim of comprehensive cloth collision correction. It is based on the exact `47ef5b6dd739af435c0078cddce112c5876c6aa9` hand-contact fixture and merges the exact bounded signed skin clearance implementation from standing cloth checkpoint `9c32a1adad473855794c11af798ded23b8a946e2` (`true_saree.py` blob `522a7c46b932e3a7bd61b9bfbc83467125508bd9`). The approved traditional gold pallu, skin meshes, frozen exact Krishna source pose, native finger poses, dialogue, environment, and main remain preserved. Original D03 left/right voice continuity remains unresolved; this silent diagnostic uses the actual right wrist, with no screenplay/voice edit.

## Source cause and actual correction

The previous native grip test eliminated hand interpenetration but the original rotated elder forearms passed through the gold pallu/shirt. Original unbounded nearest-skin garment projection could snap fabric to the wrong limb; at random sample frames the support forearm crossed saree (196–318 triangle pairs) and blouse (76–107), visibly opening cloth. Simply pushing garment outward was rejected. The reusable native route instead keeps both skeletal link lengths, uses a fixed-radius elbow locus around shoulder–wrist axis, and aims both upper arms and forearms continuously while retaining original hand orientation and finger hierarchy. Left elbow swivel −90°; right transitions from −75° at anticipation/withdrawal to −60° hold. Right wrist preparation shifts by at most 25 mm Y/20 mm Z at rest (removed by the hold), and a measured 6 mm/4 mm eased offset plus 3° elbow refinement avoids transient approach/release crossing. Held thread pinch and previously measured 0.505 mm index/1.615 mm thumb actual yarn clearance are unchanged at hold; no simulated tension, winding, or physical grip force. The 20 mm cloth signed projection cap is used to prevent distant arm/skin snaps, not to certify arbitrary collision response.

One intermediate integrated candidate failed on exactly five release frames 112–116 (10–24 actual actor triangle pairs). The separate rejected machine receipt remains in this checkpoint; do not mistake it for the final. The localized release correction preserved exact prior native per-frame audit rows through frame108. No global smoothing or camera masking was used. Reused the first 25 actual native context render frames, rerendered 26–120 from corrected action after receipt equality.

## Independent final saved-action replay

Reopened `integrated_native_contact.blend` and evaluated every native frame (24 fps, 1–120); **120/120 pass** the explicitly measured surface gate. No excluded actor crossing pairs. Distal digit checks only discard shared-vertex topological adjacency.

| Actual evaluated geometry checks | Max triangle pairs across 120 frames |
|---|---:|
| Each elder hand + forearm vs full frozen Krishna | 0 |
| Elder hand/forearm vs other elder hand/forearm | 0 |
| Tested distal digit pairs | 0 |
| Each elder hand/forearm vs saree or blouse | 0 |
| Whole left/right arm vs saree or blouse | 0 |
| Full collision-skin proxy vs saree | 0 |
| Full collision-skin proxy vs blouse | 0 |
| Blouse vs saree textile layer surfaces | **1717** (min 613; remains measured) |

Maximum wrist step 7.361 mm active left, 5.757 mm support right. All reported rows are actual evaluated Blender triangles, using per-frame tessellation (deforming quads can change diagonal triangulation). Whole-arm pairs are reported separately but came back zero on all 120. An independent all-frame full actual elder skin mesh vs full frozen Krishna surface audit then found zero pairs at **all 120 frames** (not a comprehensive garment/accessory audit). At f64 the widest distal finger vertex position change from the previous held geometry was only 0.000413 mm, and actual nearest yarn distances are index 0.504627 mm and thumb 1.615316 mm. The visible result reads substantially better: hands and arms remain outside fabric from medium/front, side, and upper wrist views. Blouse/saree overlaps are not assumed hidden; these layers still require dedicated validation. No whole-episode/cinematic publication or garment-wide quality gate is approved.

## Visual diagnostic

Verified delivered low-res native 270 × 480, 24 fps, 120 authored frames, exact 5.000 s and 120 matching raw/guided renders. FFmpeg decoded every encoded frame; all 120 timestamps individually within 1e-5 s of native frame time. No music/audio added. Medium view deliberately includes both characters' faces, seated scene and garments, not only a torso crop; additional side context and upper/near detail cameras inspect real geometry without visibility tricks. The Blender Cycles CPU build lacks OpenImageDenoise. Rejected a pure-normal compositor denoise because it visibly smeared eyes; chose conservative bilateral compositor guided by combined actual surface normals and material DiffCol (2 iterations, sigma_color .055, sigma_space 1.35 at 270×480), keeping matched raw frames. This reduces sampling noise without hiding geometry. The fixture remains stylized/restrained, Krishna frozen at one actual production pose; elderly acting/face, overall body motion, finger aesthetics, live textile layer collision, and complete knot tying remain future gates.

## Reproduction

Use the actual prior verified native wrist `.blend` produced by `tools/e002/native_contact/run.sh`; this diagnostic never restarts/replaces the character. `tools/e002/native_contact/run_integrated.sh ORIGINAL_NATIVE_BLEND NEW_OUTPUT_DIR [qa-only|render]` authors the native action, independently reloads it, saves all QA, and gates any full diagnostic video render on zero failed rows. The additional camera scripts inspect actual loaded corrected action. No full 150 s render; no main merge. Archived JSON receipts are the real measured source, not synthetic tests.
