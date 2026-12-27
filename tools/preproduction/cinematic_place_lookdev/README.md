# ARKIES | Cinematic location look-development
**70 actual native Blender family candidates rendered and technically verified; 0 approved.**
These are low-resolution, reusable location design candidates, not a finished 324-location production or final animation.

- [Full 70-image direct render index and final review](qa/FAMILY_FINAL_REVIEW.md) (actual PNGs).
- [Six complete visual contact sheets](delivery/): 01–12, 13–24, 25–36, 37–48, 49–60, 61–70. All 70 reviewed as actual images. Sample sheet is supplemental only.
- [14 checksummed native source archives](delivery/family_batches/FAMILY_BATCHES_SHA256.json): 70 editable .blend, exact actual PNGs, Three.js base meshes and representative canonical place metadata.
- [70-family defect registry](qa/FAMILY_DEFECT_REGISTRY.csv), [technical render QA](qa/cinematic_family_qa.json), [C++ PNG check](qa/cpp_family_qa.csv), [real Three.js geometry check](qa/three_family_qa.json).
- [324 separate occurrence candidate map](qa/occurrence_family_candidate_map.json): 321 occurrences link to shared family drafts; 3 exact native E002 environment source candidates remain independent.
- [Exact E002 native environment before/after](delivery/ARKIES_E002_Native_Cinematic_Comparison.jpg). Geometry/prop transforms preserved on original selected sources; no full-episode approval, frames or motion claims.

Actual rendering: official Blender 4.3.2, free CPU Cycles and OpenImageDenoise. 70/70 PNGs valid and distinct decoded pixels; C++ verifies all 70 PNGs, real Three.js r180 validates all 70 base geometries. 37 family records include targeted source corrections and actual rerender evidence. These technical checks do NOT prove final cinematic quality, animation, or absence of every visual issue; per-occurrence props, scene continuity, character integration and artistic approval remain pending.

## Restore source
Read the 14-batch manifest. Each batch contains five family folders with Family.blend, Hero.png, ThreeMesh.json, QA.json, and exact location metadata. Download only named manifest parts (all <=4 MiB), concatenate in order and verify SHA-256 of each part and complete ZIP using source/join_parts.py or a standard archive utility; then unzip and open native Blender source. Individual direct PNGs are reviewable without downloading archives. Earlier milestone archives are historical, latest manifest is authoritative.

## Reproduce
See source/render_family.py, source/render_family_from_repo.py, and the targeted scripts under source/. Each candidate QA stores exact source SHA-256 and source correction details, including failed diagnostic attempts that were corrected. Native E002 original source SHA256 and independent lookdev scripts retained unchanged. No paid APIs or outside service received the private project files. The approved character designs and prior Freebuff branches were not altered.
