# ARKIES youth / supporting cast V14 — measured defect registry
Status: **review candidates; no new artistic approval or publication permission**.

| Defect | Actual source fix and evidence | Current status |
|---|---|---|
| Generic silhouette, repeated costume and faces | Ten independently parameterized actor-specific CC0 organic meshes, distinct age/height/role garments and editable native rigs. V14 tailored leg and waist, role-specific headcloth and messenger/traveller coat, Karthik royal fitted shoulders and gold hem. Same-camera C++ before/after, direct Blender CPU Cel body and face render. | Improved, visual approval pending; common facial style remains more generic than locked leads |
| Shoulder drapes cut through body/coat | Four actual drape layers corrected: follower 161, traveller 169, villager 191, messenger 172 detected upper contacts → 0 (693 total), with 16/16 core drape self-state checks passing. | Scoped pass |
| Student pasted waist seam | Source ray identified exposed pants above waist; trimmed source pants top from waist + 2.5% height to waist − 6 mm, physically tucked under single belt. Corrected taper above seam; 210 → 0 measured belt intersections. | Scoped pass |
| Rear belt layer on messenger/follower/competitor/attendant | Actual cross-section based geometry: 126/118/3/147 measured unwanted contact pairs → 0. | Scoped pass |
| Boy belt contact in upper arm endpoint | Bounded local joint contact repair, 15 → 0 actual target contacts. | Scoped pass |
| Child waist garment clipping | Fuller age-specific frock waist, 116 body-contact pairs → 0. Closed skin and principal garment topology and tested poses pass. Additional bodice contour experiments did not produce acceptable visual improvement and were rejected; visible localized bodice contour remains a visual defect. | Visual RED; retained measured candidate only |
| Traveller coat slit and lower fabric showing through | Actual source ray hit lower fabric; corrected local coat/hem mesh, 44 → 0 actual layer crossings, ≤5 mm coat and ≤4.28 mm hem displacement. | Scoped pass |
| Attendant lower coat contact | Actual local source garment 17 → 0, ≤2 mm movement. | Scoped pass |
| Karthik waist/neck shading and rigid garment | Source tailored waist (old raw194→0), local bounded neck topology and material continuity adjustment, refined face, real woven trim. 75/75 original exact motion frames and 75/75 additional belt/outer-coat layer motion readbacks pass. | Scoped pass, artistic approval pending |
| Harsh native face lighting | Actual CPU Cycles diffuse/toon recipe, portrait-specific soft light and exterior linework; direct rendered body and face for each role, no image paint-over. | Improved; not a claim of artistic parity |
| Full episode interaction, arbitrary locomotion, blouse/pallu under-tuck, object interaction, Telugu viseme | No complete verification in this character-catalog assignment. Raw under-waist contact records retained; do not infer global zero intersection. | RED/unverified |

## Evidence
10 distinct native assets, exact source raw position/index/color regeneration 10/10; strict closed skin + principal cloth OVM 10/10 each; 10 neutral exact tested contact scope 0; 30 tested arm endpoints, 20 finger targets, 40 expressions; 40 belt states, 40 outer coat states, 16 drape-core states; independent Three.js r180 CPU checks 10/10, direct Blender CPU portraits 20/20. Actual WebGL browser not verified. Karthik actual 75-frame motion primary and extra garment readback pass only under tested motion. No user-approved new character among these ten.
