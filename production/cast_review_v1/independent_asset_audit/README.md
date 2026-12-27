# Native cast asset audit — RED / WIP

Approved lock: Krishna `qa/cast/krishna.jpg` blob a54375fc1795c7ca4c7c6943010593c8fb29c309; Shiva `qa/cast/shiva.jpg` blob 96499e0eff43059644d5b42403e59ddf28b3f7f6; existing Krishna source `samples/Krishna_F001.glb` d22691603b67d821eef552411b666459cd30a14e. No edits.

Legacy images Tata (blob 9dddfe43...) and Ila (a9a669af...) visually inspected; old Sunforge hero-derived models are prohibited as production substitutes per docs/CAST.md. The old proof image `qa/cast/cast-geometry-proof.png` (9e72bc4344e361bc95ac9d17d907d8ceba480c82) shows malformed geometry. No independently approved 3D Tata/Ila/Karthik production models identified in available branches.

Actual original numeric profiles in production/cast/anatomy.json (blob 67626d814103a674dc2a65f8422195c6b95dfdef) now total 15; source src/anatomy.js actually returns 18,210 vertices per identity. Measured with exact positions from original procedural code instrumented to record stage boundaries; no substitute model. All 15 hair Y bounds separated BELOW head by 0.206–1.408 m, source hair built in head-local coordinates but appended after headLift. Existing clothing generator generic vest + dhoti for all roles. Hair/rig/cloth cannot be accepted by successful render.

Isolated WIP corrected builder: head local hair appended before shared headLift, wardrobe before shared stoop transform, distinct role-specific geometry with explicit castId, and Chinni humanoid gate. All 14 humanoid blockouts now overlap hair with head Y plane; all new wardrobe hashes distinct; no surface, production topology, collision or rig claim. Head bounds overlap is not surface-attachment QA. Do not use these blockouts in animation or overwrite approved leads. User-specific art direction must still be independently authored and approved.

Source copy, instrumentation, actual original and recovered audit records, and scripts included. Native Tata candidate is developed separately from official public CC0 neutral topology and elderly male morphs; it does not reuse any hero or Lakshmi mesh.
