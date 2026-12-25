# R5 bounded lower-front clearance attempt — REJECTED
Native recheck cut20 (83.583333 s) and cut10 (40.916667 s) show tiny
light/dark flecks and indentations on front skirt. The requested 3 mm
maximum local normal displacement was applied only to front skirt below
the fitted waist, smooth fade toward sides, rim and hem; no other
projection or global inflation. Existing rear V8, waist V9b and seated
fade preserved. Candidate source SHA 9ce3587bca75bd7cc8639fa661198a7be8e13ebc935640f22de1dd0c3e687105,
rejected and not integrated.

Actual source frame caches rendered with the trial modifier both enabled
and disabled, same camera, pose, lighting and 8 undenoised cycles samples.
Disabled both skirt and rear carrier copied trial modifier for exact
paired local baseline. Native source P frame also retained separately;
minor rig hand pose differences from local render caution against a direct
pixel metric against P. Denoising unavailable locally.

Independent camera ray analysis using actual evaluated world-space
body/garment triangle mesh: sampled every pixel center in observed
fleck region (cut20 x190..299 y445..559; cut10 x135..274 y558..624).
Count body and skirt both hit, then whether actual body surface precedes
garment on same ray. Both-hit counts cut20 10676 and cut10 9380,
zero body-ahead rays before and after for both. This supports local
surface fold/self-shadow or triangulated surface irregularity rather
than camera-visible skin penetration in these two selected local
ROIs; does not prove zero penetration elsewhere or in native recheck.
Triangulated BVH overlap count before→after cut20 61→71; cut10 20→24.
These are conservative triangle overlap metrics, distinct from CI polygon
counts. No consistent visible benefit; trial actually introduces a
darker indentation on cut10. Reject; exact V9b restored unchanged:
a5772c4b61a16388b28eee3477da82987773ce91e740ac1243a594c441d10801.
Evidence qa-cloth-r5 contains paired images, camera ray QA JSON and script.
