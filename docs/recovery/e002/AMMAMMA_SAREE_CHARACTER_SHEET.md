# Ammamma saree reconstruction — STATIC REVIEW CANDIDATE

User rejected the Q4 benchmark's glued-on garment and requested Ammamma's
saree first, with the character sheet at low resolution before animation.

## Source and scope

- Immutable production baseline: `28d644d100dfeb9f3139fe131dee75da2b164fa7`.
- Actual original rig/body and existing expression/face keys preserved;
  Krishna, story, all voices and set choreography unchanged.
- Old garment path preserved in source and original Git history. New
  `tools/e002/true_saree.py` replaces only the final selected wardrobe.
- The previous pallu clipped triangles directly from the body and displaced
  them; skirt repeatedly projected onto the skin. The revision builds
  independent wrapped cotton surfaces instead, with an actual overlap/tuck,
  asymmetric gathered front pleats, physical thickness, broad diagonal
  drape, smooth shoulder gathering and continuous freely descending rear
  panel. Real maroon blouse with sewn lower hem, no painted green skin.
- A neutral staged actual E002 cut 2 actor is rendered from the original
  production path; character-sheet views are native 270×480 (20 Cycles
  samples, no OIDN locally). Before/after comparison uses matched A camera.

## Iteration and evidence

Candidate 1 independent broad bib-like pallu and visible blouse specks
rejected; candidate 2 increased tucked overlap but still bib-like.
Candidate 3 narrowed the diagonal pallu and physically trimmed the blouse
hem, eliminating the visible red waist specks. Shoulder/blouse 870
triangle pairs and obvious raised front arch remained. Candidate 4 direct
blouse-projection reduced overlap to 132 but caused visible triangular
shoulder spikes and was rejected. Candidate 5 rebuilt the smooth authored
shoulder arc; all skin and pallu-to-blouse intersection pairs zero, but
front drape floated too far from bust. Candidate 6 rests closer to blouse
without sticking to skin, curves the pleat drift, softens hem and settles
rear tail. All final native views inspected.

Neutral sampled actual triangle pair audit (candidate 6):
- blouse vs. full body: 0
- lower wrap vs. full body: 0
- pallu vs. full body: 0
- pallu vs. blouse: 0
- blouse vs. lower wrap: 89 (underlapping sewn waist layers)
- lower wrap vs. pallu: 665 (waist tuck/rear drape layer contact; no visible
  severe breakthrough confirmed from the still views, but dynamic contact
  untested). Conservative BVH pair counts include intentional tucks and are
  not proof of full collision clearance.

## Approval gate

These are **static low-resolution character-sheet previews only**. Existing
facial model, expression keys, animation and palette canon other than the
wardrobe remain intact. No full episode or motion test rendered. Review
natural character/cloth style with user before moving clothing through bend,
reach and sit poses; fix any new visible issues, and obtain new preview
approval before final production. D03 side-continuity voice correction also
remains unresolved.

Reproduce using `tools/e002/render_set.py -- ... --stage-only` and
`tools/e002/saree_character_sheet.py -- <output> <frozen-A-camera.json>`.
