# ARKIES E002 native opening gesture recovery — scoped test only, gate B RED

Source: E002_Reciprocal_Acting_V2_Native_Excerpt.blend, prior native neck anchor branch commit e8d5ef0e095243650571cab333b1acd0e38cca95. No approved geometry, hand design, rest bind, source facial keys, or audio altered. The candidate is independent; main remains untouched.

## Corrected mechanism
- Native Blender armature channels only; analytical two-bone elbow solve with source posed lengths and original elbow pole plane. Contact wrist endpoints anchored and original wrist orientation preserved except small deliberate free-hand pitch. Separate asymmetric torso lean with exact inherited head/face/finger channels, fixed pelvis and feet.
- 16 intentional motion anchors following D01 "ఈరోజు నీ ముఖంలో సూర్యుడు లేడే బిడ్డా" concerned question and D02 disappointed reply; small left free-hand rise then settle. No sine-wave generic motion. Smooth native curves authored, not post-render frame interpolation.
- V1 failed on f128 sari overlap (10 pairs), f146/155 actor crossing (40/32 pairs), f176–216 sari overlap (up to 58). V2 stayed within measured safe range.
- V2 authored max analytical solver target error 0.000303 mm; head/neck gap 0.0 mm on anchors. 18 actual evaluated mesh samples: 0 actor intersections, elder interhand/self, hand-to-torso, skin/saree/blouse, cloth-vs-Krishna, distal Krishna interdigit intersections. Right support-to-hero spacing 7.383–7.902 mm; it is not exact touching. Existing proximal hero interdigit component intersections and blouse/saree layer overlap 950–1246 triangle pairs not resolved or classified as all-cloth pass.
- Actual matched camera f15,72,128 before/after sheet inspected: lower→raised→settled elder hand is visibly different from frozen prior gesture. Still some body/facial stiffness, support pose wrong for opening narrative. Visible dark pallu specks inherited/affected by blouse layer remain. No cinematic approval.
- Source: Library libfile_47aea8d8d02c8191bc4edc6a1eb75d70, 11,273,127 bytes SHA256 958a0c64c0c0af84b02686f9cc7b06c5314ad0841a4f4013b9d1bde3f911ec3e; comparison sheet libfile_4af77275188c819192d224505199a253. Git branch codezero/native-dialogue-body-performance.

## Blocking remaining
Inherited interaction pose holds Krishna's far palm open and Ammamma's right palm in support BEFORE thread tying, which does not read as a disappointed opening conversation. Need independent scene-specific resting pose: both actors relaxed, hero hand at thigh/step and elder support arm relaxed; audit actual hero hand-to-body, elder sari and actor collisions. Separate seated saree failure outside this opening proof remains unresolved. No full render, no 20s benchmark, no final acceptance.

## Native short mechanics proof
60 native frames 49–108, 2.5s 180×320 at 24fps, exact original D01 source samples 96000..216000 (120000 samples). Decoded correlation .99321 at zero lag. All 60 evaluated frames passed scoped actor/skin/garment tests, zero head gap/feet drift, elder free hand displaces 76.02mm with max 2.75mm per frame. Decoded 60-frame sheets actually inspected; no claim of auditory playback or full cinematic acting. Video Library libfile_bee06cbec08c819192cb2bedfb852802; sheets libfile_3c20dc0704d88191a6dfe9333879c641 and libfile_16d83d9a903c81919d7c6fd2aedb4a5d. Gate B RED due inherited premature thread blocking; mechanics proof only.
