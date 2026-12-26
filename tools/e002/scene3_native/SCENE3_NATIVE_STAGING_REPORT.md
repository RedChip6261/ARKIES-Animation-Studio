# E002 Scene 3 • kitchen doorway native source (CANDIDATE, NOT APPROVED)

Actual native scene 100–150 seconds (1200 source frames, native 24fps), canonical screenplay ref 152ed8408fd235fcd5772a54365303b68008b130. No 50s movie or 150s episode render. Preserve original Krishna/Lakshmi anatomy, both original armatures, planted feet and standing continuous garment. Source coherent pose file SHA256 53ba0c9a6faeb9d0dca61b6e092e364b73519f753b4490dd903a248bc6e87302. Exact D12–D17 measured timing and source SHA-256 included in scene3_timeline.json; no new music, sound or synthetic voices. Binary WAVs are available in the authorized canonical GitHub source and were not duplicated here; local source is silent and no acoustic lip-sync approval is claimed.

## Actual source checkpoints

- Native staging opener `E002_S3_Kitchen_Staging_Candidate.blend` SHA256 `4717315d89e7775732f56ab86edd2c10daf6f70f3aaa83f32280f0e9a7b2b6c5`. Library `libfile_75c04197fd808191bbc628113373f119`. 13 authored camera cuts, 109 original native actions mapped to story beat schedule, editable physical doorway hearth, fitted lid tremble, milk and actor cup continuity, pose-dependent coherent garment keys, original right wrist free yarn tail and localized warm light. Original hero and elder facial basis/shape-key geometry hashes checked unchanged.
- Timing metadata `scene3_timeline.json` Library `libfile_c391c2d2f89481918ec48406d822eadc`.
- Scene3 local frame 1 = episode 100.0s; f1200 = 149.9583s. Scene boundaries use 24fps at 100,111.333,133.667,150s.

## Independent actual selected geometry on the initial native staging candidate

- 37/37 actual selected frames passed. All tested actor-to-actor, full proxy skin to blouse/pallu, blouse/pallu-to-hero, local cloth self crossings, cup-to-character, pot/lid-to-character, support-to-actor/cloth zero. These are selected samples across each camera cut, not all 1200 frames and not universal garment-layer/self-collision clearance.
- Head-to-neck gap max 0.0000mm; elder planted foot drift max 0.0000mm. Actual no-sip cup grip, rigidly bone-parented to canonical right hand, max translation drift 0.000265mm, minimum nearest cup hand clearance 0.646mm. No sip added.
- Milk plane inherited tilted by up to 2.213mm across visible surface; proposed world-level correction failed inner-profile test and was rejected. Original held cup retained, no physical liquid-level approval.
- `scene3_geometry_samples.json` Library `libfile_1d7bf1085ab081919719d4eece0d9fcc`.

## Unresolved physical/narrative actions

- Hair touch: actual search of 81 fixed-length native poses. Nearest 0.411mm from original hair, no actor/hand-to-torso intersections, wrist bend 57.98° and 743 blouse-to-skin triangle intersections. All shortlisted poses failed garment clearance (464–1010 pairs). A bounded lower-wrist search in actual Scene3 f850 found actor intersections; stopped to preserve benchmark CPU. No hair touch integrated, no camera concealment of failure. Shot marker remains an explicit candidate. Requires coordinated arm/shoulder/cloth solve and facial reaction, not generic interpolation.
- Tightening right-wrist ring shape 0.35mm candidate increased baseline thread/skin triangle overlaps 147→151, so rejected; exact original thread and tail-key / subtle localized light retained. Actual ring tightening still needs a properly fitted surface-constrained loop.
- Gravity-level milk trial reached horizontal plane, but 0.99–2.37mm outside verified inner cup profile on measured samples; rejected. Build liquid surface as actual world-plane intersection against inner wall rather than rotate old disk.
- Stove has physical pot and trembling lid, interior milk and bubble geometry; current actor pose is staging, not approved hand-to-stove handling. Need actual tested contact/acting and realistic turn. Retimed source is intentionally not declared natural professional performance.
- Face timing is approximate visible vowel shapes distributed inside measured source cue intervals, not exact Telugu phoneme forced alignment. D15 and D17 narration does not animate character mouths. Must test original audio/visual in final mix. No absolute full animation quality claim.

## Revised cross-scene layout candidate (separate)

- `E002_S3_Kitchen_Layout_Candidate.blend` Library `libfile_858d819ff9788191aea9b372c82da368`, SHA256 `de9eeb0b88543fef3d51ed0d0f3fd16473ab465f657a9fc2feeb7195ef77e6c7`. Replaced temporary wall portrait with exact Scene2 sibling prop constructors/exact previously recovered painting (same stand and lamp); Scene2 final straightened pivot still pending unless source merge note says otherwise. Shifted hearth x −0.30m beside shrine. Existing source tearline switched only after elder turns away; not yet claimed visual/physical tear contact.
- Layout actual selected props tests: 8/8 passing; scope stove-to-actor/cloth/cup/shrine, shrine-to-actor/cloth/cup. Stills only on geometry-passing sample frames. Exact test `scene3_layout_samples.json`.

## Subtitle cue files

- `E002_S3_measured_local.te.srt` (local 00:00–00:50 source) and `E002_S3_measured_episode.te.srt` (absolute episode time). Exact Telugu script preserved and measured original speech ranges; subtitle render/Unicode shape not yet tested.

## Actual visual inspection, diagnostic stills

- F0001: large brass lid insert, recognizable pot; grain from 3 Cycles samples and actor hands visually crowded in background. Not final.
- F0089: Krishna seated on brick step, Ammamma standing with preserved green saree, pot and clay hearth foreground. Existing hand grouping and over-bright clay support make stove handling unclear; need purposeful actual cooking reach and warmer but controlled light, not camera hiding. No character or cloth failure inferred solely from geometry.

- F0220: preserved Krishna profile reads as waiting; no visible cup due cropping and no demonstrated gaze at lid. Requires wider/offset framing showing cup held without sipping.
- F1000: shared shrine/stove/actors all physically staged but camera views rear of portrait; desired painted eyes and glance not visible. Reject shot and direct gaze/front-facing portrait composition before any motion render.
- Four exact native 180×320 frames from revised layout; no movie, 3 Cycles samples, natural performance not certified. Every revised selected prop geometry sample passed 8/8; actual visual inspection still RED, not merely a successful render.

## Delivery gate

**RED / provisional.** Scene3 actual editable staging source preserved. Mandatory hair touch, natural stove action, literal ring-tightening, exact acoustic lip sync/final audio, acting and global geometry remain unresolved. Do not treat the 50s source as a final rendered episode, do not upscale or render all before user-approved 20s cinematic benchmark. Source files and rejected geometry evidence isolated on `codezero/e002-scene3-native-staging`; main and other agents untouched.
