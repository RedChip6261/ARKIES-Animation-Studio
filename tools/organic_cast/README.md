# Independent anatomy drafts (CodeZero, 2026-12-25)

These are separate, editable native Blender draft builds for Shiva, Tata and Lakshmi. No model is derived from the approved Krishna GLB. All share only licensed neutral topology, with independently authored male/age/female morphs, body proportions, original hair and wardrobe. MakeHuman bundled data at pinned commit `a8bc2d54ff0ac92e78ff71431b1023eda42bf482` is CC0 1.0, as verified by its LICENSE.ASSETS.md; no MakeHuman program logic is copied. Each data file has a pinned SHA-256 in `assets_manifest.json`. The three ZIPs delivered separately contain the exact assets, source, editable Blender models and proofs; their checksums are recorded in the manifest.

Run `python3 tools/organic_cast/fetch_assets.py shiva` (or tata/lakshmi) before the corresponding `blender -b --factory-startup -t 2 -P tools/organic_cast/shiva/build_shiva.py` (substitute name). Run the identity's verify script where present. This is a development lane, not the current cinematic engine. No unapproved asset replaces Krishna or a production casting entry.

| Character | Measured body | Topology | Actual skin binding | Verified movement probe |
|---|---:|---|---|---|
| Shiva | 1.79 m | 13,380 verts / 13,378 quads | 49 bones | 2,057 vertices moved under forearm deflection |
| Tata | 1.63 m | 13,380 verts / 13,378 quads | 17 bones | 2,074 vertices moved under shoulder deflection |
| Lakshmi | 1.52 m | 13,380 verts / 13,378 quads | 49 bones | 1,947 vertices moved under forearm deflection, restored exactly |

**Actual rendered front/three-quarter proof reviewed; still draft.** Cloth clipping/skin binding, hair details, face and expression rig, full 360/10-second acting proof remain. Tata has only 17 bones; all three require complete garment and face performance. See each QA JSON and `qa/codezero-cast/organic-draft-comparison.jpg`. Keep `approved=false` and do not promote to shot production until requested visual review and motion QA pass.
