# E002 Scene 1 Krishna near-step arrival rig — RED / engineering checkpoint

## Scope and provenance
Exact approved standing Ammamma / coherent-garment dialogue source:
`E002_Coherent_LiveSurface_Refined_Review.blend` / `libfile_0a6d0a582e84819189cac37f27f02d2a`,
SHA-256 `53ba0c9a6faeb9d0dca61b6e092e364b73519f753b4490dd903a248bc6e87302`.
Nothing was overwritten. Global E002 frames 1–36 at native 24 fps (1.5 seconds)
before the existing opener starts at global frame 37. This is a short backward
half-step near the masonry step, not a fabricated long walk/turn. No dialogue or
music was added. No episode or rendered motion clip was started. Ammamma's
"sets her work aside" and source pot/cup/milk corrections remain separate Scene 1
work. Original stool props in this local checkpoint still require the Scene 1
corrected prop state before production integration; do not use these as approved
prop continuity.

## Actual rig recovery
The exact 46,469-vertex Krishna geometry and vertex palette were preserved.
Original native skeleton included legs but all costume vertices were bound to
Pelvis/Chest/Neck. Actual connected costume topology:
- Each side separate foot mesh 23 x 24, five toe meshes, shin mesh 23 x 24.
- Each dhoti leg separate 70 x 48 connected surface, knee ring 37, hip rings
  61/62. Assigned foot/shin/thigh/pelvis weights based on actual ring topology;
  preserved the exact old chest blend at the upper boundary.
- Solved native two-bone geometry using actual 426 mm thighs and 408 mm shins,
  constant segment length and true planted foot constraints. All 36 source
  poses authored at native 24 fps. Near foot remains planted; far foot moves
  132 mm back with sampled lift ~30.6 mm and controlled settle. Pelvis lowers
  from ~0.847 m to 0.599 m and translates back to the existing masonry seat.
- Actual evaluated endpoint comparison independently reopened original opener
  f1 and compared all 46,469 vertices against V3 f36: max 0.497 micrometers,
  RMS 0.178 micrometers, zero vertices above 1 micrometer. This preserves exact
  seated identity and continuity, not a substitute mesh.

## Measured geometry — NOT an acceptance pass
Nine actual evaluated pose samples from V1 (f1,5,10,14,19,24,29,34,36)
are recorded in `arrival_geometry_audit.json`. All nine had zero dhoti↔shin
crossings (same or other leg), zero dhoti↔foot, zero lower-body↔hand and zero
lower-body↔Ammamma skin crossings. Planted near-foot drift was below 0.1
micrometers at sampled frames; actual far-foot min Z at plant -0.160 mm is
inherited source sole contact, not new sinking. Step contact triangle pairs
appear at f34 (46) and f36 (62), final exact source support contact. These are
not classified as all-clear visible or physical cloth contact.
- Inherited exact seated source (f36) has 130 near + 110 far non-adjacent dhoti
  self crossings and 317 inter-dhoti layer pairs; this is a real pre-existing
  geometry blocker, not fixed by weighting.
- Earlier f1 68/34 self, 345 cross; max sampled cross 401 at f19. Exact
  localization f1 self at waist rings 50–69; cross at rings 40–69 (inner hip);
  seated self at knee rings 20–39 and upper thigh. At f24 additional knee-fold
  contacts exist. This demands actual coherent dhoti pattern deformation in
  both opener and arrival source to remove; cannot make final f36 collision-free
  while preserving its exact approved source pose without coordinated correction.
- V3 changes relative to V1: restore exact old chest weight on a small set of
  upper boundary vertices plus camera fix. V3 all36 repeat audit was stopped
  after 12 completed frames at parent's instruction to free CPU for deadline
  cinematic benchmark. No complete V3 geometry data or full motion review;
  do not claim zero collisions or approval.

## Visually inspected actual key stills
V3 native Blender rendered 240x426 diagnostic f1,18,36. Wide camera quaternion
corrected; both actors project inside actual frame bounds at all three frames.
I inspected all three individually. Standing / knee lowering / sitting on
brick step read clearly. No visible gross detached limb or obvious new garment
tear in the checked stills. Existing dhoti is puffy, internal crossing count
and final step contact unresolved. Acting remains restrained, Amma's work
set-aside motion has not been authored here. This is NOT a cinematic or full
motion approval. No lip-sync, audio playback, or full episode assertion.

## Durable source and reproducibility
- V3 source: Library `libfile_d00cb8b5590c81919945330149caad9b`; 11,679,096
  bytes, SHA-256 `47a50cc8df8d736492a55fbaecfdf0f70eba75db7e41a68bfef02a99e749b31d`.
- Actual 3-view review-only contact sheet: Library
  `libfile_f3e365b317b88191bc26fabc945d308b`, SHA-256
  `a62725e5dbeb359c5b5a244f7036341672096e5e72c2dac23ecc10ca1663643e`.
- Independent endpoint report: Library `libfile_1a7acba44afc81919aea27cbbd8f94d3`.
- Isolated GitHub branch `codezero/e002-krishna-arrival-rig-review`, actual
  scripts under `tools/e002/native_contact/arrival_rig`. Actual source binary
  is in Library, not falsely presented as GitHub-uploaded.
- Scripts: build_arrival.py → refine_weights_camera.py → correct_wide_cam.py;
  audit_arrival.py, localize.py, audit_all_v3.py. Run Blender 4.3.2 background
  with original native source; adjust script import path to directory containing
  existing native_krishna.py if reproducing on another computer.

**Final gate: RED.** Bounded native fixed-length lower-body action preserved,
but dhoti source self/overlap and actual full-time mesh qualification remain,
and prop continuity must be repaired before production. No additional heavy
render or pattern-refinement cycle initiated.

Scene1 specialist handoff: corrected opener now exists separately as
`anatomy2/scene1_production/E002_Opening_Prop_Continuity_Candidate.blend`.
Its static prop gate passed (actor all-frame audit pending at handoff).
If the arrival is ever accepted, sync both upright vessel transforms at all
36 frames: `Buttermilk cup` location (0.0675, -0.61, 0.65270000696),
`Pouring pitcher` (0.2675, -0.61, 0.65270000696), identity quaternion; 
clear those objects' old animations and `Buttermilk inside cup` only.
Preserve child handle/lip local transforms, milk local z 0.059 - 0.074835,
radial scale 0.03706247 / 0.04295447, `hide_render=True`. No stool shift.
This is a documented future sync, **not applied** to V3. CPU-intensive
arrival work stopped to prioritize actual benchmark rendering.
