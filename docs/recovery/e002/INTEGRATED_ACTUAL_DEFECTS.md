# E002 master integrated diagnostic A–D, actual CI candidate 6020a786

Render: native 360×640, 24fps with Cycles 8 samples and denoising. Same baseline camera reference. Run 51782341730, render key 346823fc7cf3a2b61fb11710193b2719f6edb749d487802ffc22bfd71c5aa833. This is NOT an approved benchmark.

| Source clock | Cut | Evidence | Severity / conclusion |
|---|---|---|---|
| 0–2.25 | 1 | first/mid/last + alternate actual PNG | Medium: natural entry/sit and feet make contact; elevated posterior skirt balloon and hard waist/pallu seam. |
| 17.21–19.58 | 5 | first/mid/last + alternate | Improving: wrist ring attached, milk goes to cup, grip visible. Medium: jagged sleeve/cuff. Actual alternate exposes arm, not a camera concealment. |
| 34–36.25 | 9 | first/mid/last | Improving: thread and release readable. Medium: supporting fingers produce hooked extended silhouette; pallu intersects/fragmented behind arm. |
| 82.58–84.71 | 20 | first/mid/last | High: conspicuous cauliflower blouse lumps at bust/axilla, multiple visible tiny skin/cloth flecks skirt. Cup transfer contact looks good. |
| 133.67–135.5 | 32 | first/mid/last | High: fragmented pallu on shoulder and large open rear/waist panel. Hair touch and cup readable, but clothing is visually broken. |
| 135.5–138 | 33 | first/mid/last | High: both blouse chest lumps, shredded gold shoulder border, sleeve edges. Grain-free real native image confirms actual geometry defect. |

**Root cause** cloth specialist traced visible clusters to per-vertex nearest-surface projection foldovers; pallu over separate blouse skin proxy can also produce garment-layer intersections. Current V13 zero numerical counts in four isolated pose tests does not certify visible quality. Source-level corresponding-topology cloth correction, actual pose sweeps and same-angle comparison pending.

Technical receipt checks pass for downloaded ranges. All range files are from same exact source/lock. No user approval and no E render launched. Remaining A–D frames and independent QA report pending.

## Further actual evidence
- Cut10 36.25–42.375 warning dialogue: face remains coherent under the new keys. Severe chest clusters and pallu trim fragmentation, standing wardrobe gap.
- Cut19 79–82.58 portrait reach: hand/portrait touch visible, back pallu detached from waist, rear skirt inflated. First alternate diagnostic camera was obstructed by a physical wall; reject that alternate evidence. New raycast-scored alternate camera test in cut5 genuinely shows pitcher, cup, hand and bangle with all actors/geometry retained.
- Cut34 140.21–145.08: cup rise/lip approach/readable drink; elder hand disappears inside wide skirt aperture, thigh lumps/flecks.
- Cut35 145.08–150: thread visible and warm pulse; fingers excessively rounded and thick.
- A actual 192-frame independent orbit + facial expressions (8s decoded): elder eye/facial structure, bun and ridged groom improved; garment fails hands-inside-waist, balloon side/back, holes and shoulder tear. Not an artistic pass.
- B actual 225 frames (9.375s, exact master narration trim) assembled locally; SHA and source clock in B_source_clock.json.
- Independent 8-range initial QA decoded all 555 frames, max 24fps PTS deviation 0.333 microseconds, matching SHA receipts. Additional visual fail: 83.33–83.83 fingers partly intersect cup rim; 134.17–135.17 grandmother fingers interleave Krishna brow/eye/hair; sit transition foot contact needs actual correction; no E.

## Native diagnostics completeness
All twelve range jobs nominally success, but exact assembly gate rejected missing frame 384. Twelve actual verified range receipts total 1002/1111 frames; six short secondary ranges missing because loop stdin was consumed by child process. Missing range intervals (24fps): cut02 54:72, cut04 384:413, cut06 470:480, cut21 2033:2064, cut31 3192:3208, cut33 3360:3365. Since source is artistically rejected and will change, do not spend CPU rerendering incomplete old-key ranges. Driver correction: use explicit fd3 for group.tsv, ffmpeg -nostdin, assert each assigned receipt/start/end/hash and full range count before job success. Fresh candidate proofs use new exact render-key. Only after they pass may E be generated and shown for explicit user approval. No full render.

## Targeted source repair v2 (new actual proof gate P)
Clothing V5b replaces per-vertex nearest-surface folding and fragmented shoulder trim with corresponding connected actor surface, physical clearance/thickness and continuous clipped pallu geometry including sewn rear tail. 822 vertices/1032 faces in one connected pallu component; blouse and skirt each one connected component. Waist top measured from actual hip/waist cross section, no inflated shell or hidden skin. Rig v2 improves upper hair contact, cup side grip 12mm below rim, pinch free digit folding, E002-only hand taper, grounded entrance targets and idle hand outside skirt. Approved face/story/audio unchanged.
Actual combined 288×512 source proof t83.5833: visible blouse cauliflower cluster removed; pallu border continuous; both cup grips below rim. Evaluated overlap pairs blouse0/pallu34/skirt36 (not zero collision).
Actual combined source proof t142.4167: open waist materially closed; elder hand visible outside skirt; sip readable. Evaluated overlap pairs blouse0/pallu34/skirt0 (not zero collision).
Actual corrected alternative pour camera has 12/12 real visibility score for wrist, elbow, pitcher and cup, with actual visible milk stream and no geometry removed.
Rig 3600 pose checks pass/0 warnings; master and 17 exact cue hashes unchanged. These selected stills are not a motion pass.
P is internal targeted repair motion test only: 497 unique native source frames across 11 cut-local ranges, exact camera locks. Actual motion and independent review before A–D final rerender/approval; no benchmark E or full episode until required gates. Plan subtracts only byte-verified source-clock receipts with identical render key; incompatible key is hard failure.
