---
name: arkies-cinematic-remake
description: Reconstruct a motion-reference video as an editable native 3D scene for ARKIES, using Cinematic Director and Video Director principles, free CPU-compatible rendering, actual source-locked timing, and visual/contact gates. Use when asked for a cinematic remake or natural animation with reference footage; not for generic upscale or filter requests.
---
# ARKIES cinematic remake

1. Load the relevant sections of the installed Cinematic Director and Video Director skills: intake, blocking, shot plan, quality gates. Respect the user's brief; do not import any example's actor, footage, soundtrack, or shot timings.
2. Recover the exact supplied media. Record checksum, native resolution, rate, duration, audio presence; inspect motion at each beat and every acceleration/transition. Retain source identity, clothing, location and story constraints. Unknown visual details must be identified as newly authored, not recovered.
3. Write a short treatment and frame-based beat map first. Reconstruct a true editable character and environment, not an image plane, filter or upscaled video. Use approved source characters only when identity is actually established and leave locked originals untouched; otherwise use authorized independent native geometry with a distinct design adapted to the reference.
4. Animate real 3-D anatomy with timed foot contacts, root reach-envelope planning, two-link IK, independent heel/forearm/head/hand timing, stable hand/facial anatomy. For garments, retain mesh topology and rig, pinned support, physically plausible delayed dynamics and actual evaluated body/cloth/self collision audits. A solver passing a neutral pose is not a motion pass. Correct source defects within authorized scope.
5. Render a low-cost test before final. Sample establishing, acceleration, run peak, and settle. Check actual saved and reopened scene geometry, source color/identity, contacts, camera framing, lighting, depth, clothing, temporal continuity, and genuine motion. Fix defects and re-render the changed scope. Use deterministic cached checkpoints with Code_Zero V6: reuse unchanged assets/keyframes, save hashes, do not re-render unchanged work without reason.
6. Choose free CPU-native renderer. Use Blender physically lit/Cycles and OIDN only when available; no paid API or silent substituting an upscale. Use actual C++/Three.js modules when useful and verify real outputs. Split frames reproducibly across workers; archive each shard, verify count and ordering before encoding.
7. Match exact source duration, aspect and timing; use the user-provided soundtrack only when appropriate and authorized. A silent test is fine. No unsupported music retrieval, copying or reconstruction. Final must be an actual decoded MP4, source comparison, and editable native package; report tested numerical gates and any remaining artistic/physics limits separately. Do not claim feature-film perfection merely because a file rendered.
8. Keep durable source, treatment, provenance and test reports in the ARKIES project, separate reference-specific scene branch. Do not overwrite originals or publish private reference media outside its authorized location.

Verified upstream references (installed independently, MIT):
- Cinematic Director: wuwangzhang1216/DirectorSKILL at dbe209a94fb1858ce496dd1a2c65778c99d7d614.
- Video Director: win4r/video-director at 4ea7a14f5ef164587c39447387d270cd56a5c88b.
- ARKIES code-zero/native-cast-wardrobe-refinement natural_motion: 7426f943b6ef3fb5a28f60aaddbbf6318b08d31c, deterministic cloth and IK prototype. Use actual verified native motion gate with remaining limits.

## Verified case refinement: walk-to-run, 12 seconds
- A mesh crossing can originate in the underlying skin weights, not the garment. Inspect polygon/vertex influence by region; correct arm-group leakage using a shared axial torso weight field on body and shirt. Keep verified locked lead files intact.
- For trousers, transfer nearest actual body-triangle barycentric weights over the upper hip and taper toward the existing leg weights; validate throughout motion, not just 15 selected frames.
- Use an animated small fabric ease shape only during the measured run phase. Where opaque clothing fully covers skin, conventional reversible concealed-skin masking may prevent rendering buried skin. Keep the complete body and the unmasked contact report; never call masking a full physics simulation or a zero-intersection solution.
- Report source-matched contact anchors, actual full-pose QA, visible visual review and latent raw intersections separately. Render with official Blender 4.3.2, CPU Cycles OIDN, frame shards and exact 24 fps media assembly.
- Reference implementation: ARKIES-Animation-Studio branch codezero/cinematic-walk-remake, native gate 52581727647. 288 native poses, reopened planted ankle drift 0.004024 mm. Render-ready scene audit: skin-shirt 0, skin-trouser 55 pairs across 10 poses, shirt-trouser 19 pairs across 4 poses. Raw unmasked audit: 826 skin/trouser pairs across 54 poses. These are evaluated triangle-pair counts, not measured penetration depth or artistic approval.
