# ARKIES native cast C++ cel look-development
Read-only actual native geometry from the existing archived V3 individual models.
Review checkpoint, not an artistic approval or production animation. Approved
Krishna/Shiva models remain exactly locked and are not regenerated. Each remaining
role is rendered independently using its exact SHA-256 verified .blend.

Reference: petergpt/cpp-3d-styles at 21d98c164488e72c8a36d21b4824247d39ea9118;
#136 Cel shading (dShade / dFinish): light visibility before three graphic bands,
separate material glints, and depth-edge ink. Adapted luminance thresholds to the
existing ARKIES warm palette and human form; never copied the source film's actors,
shot or soundtrack. #489 Cinematic anime informs the portrait framing. MIT notice
included in MIT_REFERENCE_LICENSE.txt. The renderer uses the evaluated Blender
triangles; the actual native vertices, weights, face, costume and source files
are not changed by this look pass. The archived models' existing anatomical and
wardrobe defects remain until artist-reviewed adjustments. A look pass cannot
prove clearance, motion, garment fit or exact parity.

`python3 production/cpp_cast_lookdev/run_lookdev.py --roles lakshmi,ila,devadatta`
runs the representative cohort; `--roles all` runs all 36 independent native
candidates. Examine front, 3/4, side, back and portrait views and actual QA before
promoting any role. No external models or paid API.

Palette correction: source inspection found actual linked Pigment (Lakshmi), ARKIES_sRGB (Ila), and ARKIESTint (Devadatta) float point colors. The C++ triangle format ARC2 now exports and interpolates the actual authored RGB per corner, not the default gray material. All 2,832,945 corners in the three local representative source renders carried linked pigment; geometric sources unchanged. Bias and 5×5 shadow visibility sampling reduce false self-shadow stripes. Geometry defects in the archived clothes and anatomical styling have not been fixed merely by this rendering change.
