# ARKIES cinematic family and native E002 look-development
**All candidates are unapproved; not final publication or a promise of perfect art.** Earlier 324 actual draft occurrence stills and native references remain separate, locked at commit 7d6f99645483e31d58c07b198853ad70c30e8a81.

## Native exact E002 look-development
Original 3 scene sources SHA256 as recorded in each QA. lookdev_native.py uses Blender local procedural colors/roughness/normal, object-level material slots, contextual additions outside the measured courtyard, camera and light adjustments, no original mesh geometry or prop transform modification. Exact source frame S1=10, S2=1, S3=1. Existing actor geometry hidden only for environment inspection. User's D03/wrist and animation gates unchanged.
- S1 v2 source-angle + camera-level: richer natural leaf canopy, terracotta/plaster/timber and shade. Earlier attempts retained outside final deliverables.
- S2 source-angle + hero and portrait_camera_reframe.py: exact evaluated native prop BVH ray search improved sampled painting clearance 24/35 → 33/35, face region 20/20; first old camera and alternate actual render. No prop moved or hidden for this reframe.
- S3 native hero + stove_look_fix.py: preserve stove/pot geometry and transforms, adjust actual brass roughness/patina, soot-darkened clay, hearth/portrait lamp power. Native material-only correction verifies all 641 candidate mesh/transform records unchanged. No boiling action or animation claim.

## Reusable 70-family look development
render_family.py reads exact prior 324 occurrence place metadata from place_sheets/generated/metadata (or PLACE_METADATA). Original user occurrence IDs never merged. 70 proposed layout families get individual perspective native render, editable .blend, Three.js base mesh JSON (not exact evaluated bevel) and QA. This is reusable cinematic candidate development, not unique finished set for every occurrence or approval. Context design, camera framing, materials, natural foliage and wardrobe-independent props intentionally draft.
Use original Blender 4.3.2 official Linux release SHA verified; Debian build lacks OIDN, EEVEE software EGL stalled. No API calls, paid tools, or uploaded user assets. Official native CPU Cycles/OpenImageDenoise runtime actually tested. OVM MIT lookdev/aesthetic guidance applied locally (no MCP install, no paid ShaderAgent call).

Reproduce using official Blender 4.3.2:
    CZ_X=540 CZ_Y=334 CZ_SAMPLES=8 blender -b -t 2 --python source/render_family.py -- FAMILY_NAME
    CZ_X=640 CZ_Y=390 CZ_SAMPLES=12 blender -b EXACT_ORIGINAL.blend -t 2 --python source/lookdev_native.py -- E002_S1
Native S2/S3 use distinct exact sources, then optional final separate camera/material scripts above. Review artifacts contain exact source hashes. Original PNGs not upscaled. CPU previews low resolution; final HD gated.

The FAMILY_ARCHIVES_SHA256.json and NATIVE_ARCHIVES_SHA256.json manifests list exact packages and parts. If archive exceeds 4.7 MiB, download its .part01, .part02, etc.; concatenate in numeric order and verify SHA256 against the original archive manifest before unzip. Phone-sized parts <=4 MiB. Visual-only preview sheets can be opened directly.
