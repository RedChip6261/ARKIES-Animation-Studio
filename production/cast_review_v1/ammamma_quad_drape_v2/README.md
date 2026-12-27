# Ammamma quad drape V2 — meaningful source candidate, not production approval

Native editable quad reconstruction against the approved Astra character source. Original Ammamma.blend SHA-256 73aec46e89420c90d7060e8f76bd67d47686d803126b0dd39520c590614239c3. Candidate exact native file SHA-256 3e82c3257772ad295adbf3801cf58b55afa4755cb4e74e1ae587bb747f329fbf.

- Periodic skirt closed in circumference, 31,500 vertices, 31,080 quads, ordered vertical loops, real UV coordinates; original overlap seam removed. Source pigment transferred. Pallu 30,401 vertices with 30,000 quads, one continuous panel. Original exposed front and shoulder grid rows43–210 unchanged; twisted hidden tuck rows0–42 replaced with monotonic angular flowing loft; rear adjusted with actual shaped panel, not a per-frame warp. Gold material and motif geometry carried to new cloth. Original noncloth geometry including character identity, hair, body and rig stays intact.
- Original 11 Blender sampled poses (2,51,85,136,166,228,275,282,307,309,348) exact noncloth vertices unchanged. All 11 pallu/skirt cross-pair, body/cloth and specified rear intersections zero. At 5/11 poses all 12 cross categories zero; six poses still exhibit pre-existing front pallu-blouse contact. Worst full pallu/blouse 288 vs baseline 320. No new categories, but not whole-animation collision pass. Skirt and pallu C++ triangle self-overlap 682→0 and 335→0 respectively, at poses136/307.
- Independent OpenVibeModel MIT check_quad_mesh.py strict-quads audit at frame136 PASS both objects, one island each, triangles/ngons 0, self-intersections 0. Three skirt nonconvex/flat quad warnings. Garment sheets intentionally open at hem/waist and edges. No full motion, sitting, dynamic cloth, or Episode2 swap.
- Actual C++ four-angle before/after render uses identical pose, camera, lighting. Visual improvement: posterior silhouette less exaggerated, gold look and original face/hair preserved. Upper shoulder pallu still loose, tucked edge slightly visible; pleats are vertically stylized. Subject to visual review. 
- V1 quad skirt topology proof already passed; V2 fixes front tuck topology and rear layering. Prior warp trials remain rejected.
- User wants genuine quality, do not treat this scoped result as a final episode or animation approval.

## Reproduce
Unpack original Ammamma_Studio.zip (the exact approved package). Use separate working copy of this kit. Set ARKIES_AMMAMMA_STUDIO to the absolute path of unpacked original studio. From this kit root run with Blender 4.3.2 and Python numpy, scipy, Pillow:

    export ARKIES_AMMAMMA_STUDIO=/path/to/Ammamma_Studio
    python quad_trial/design.py
    blender -b "$ARKIES_AMMAMMA_STUDIO/art/Ammamma.blend" -t 2 --python-exit-code 1 -P quad_trial/build.py
    python render_quad.py

The source Blender file is only read (checksum enforced). Native output in quad_trial/Ammamma_Quad_Drape.blend. C++ rendering uses original studio raster.so from same source package and actual evaluated vertex arrays. Use fresh folder. Original sampled frame136 binary is needed in studio/work/eval; run original evaluate script if absent. OVM audit script sourced from independently inspected MIT repository revision 401b4e6e905898565145cc15b2992b39800ac273; no third-party install invoked, audit read-only.
