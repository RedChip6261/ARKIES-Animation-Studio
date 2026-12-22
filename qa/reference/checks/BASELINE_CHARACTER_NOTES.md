# Sunforge geometry review

The approved ZIP supplies four live indexed meshes. Counts below were measured from the 48 Hz source with the original JavaScript driver.

| Surface | Positions | Triangles |
|---|---:|---:|
| Head, ears and sculpted hair | 19,576 | 37,292 |
| Eye and lip surfaces | 2,285 | 3,832 |
| Arms, bracers and hands | 7,288 | 13,552 |
| Garment, neckline, legs and feet | 16,766 | 31,984 |
| Total before the ink pass and world | 45,915 | 86,660 |

The model uses Y up and faces +Z. The positive X side is the actor's left arm. The negative X side is the actor's right. Thumb and palm rotations belong to the hand basis. A tied wrist thread should use the forearm basis to stay fixed while the palm turns.

The original skull surface extends from –10 to +62 pattern units along the model-local Y axis. Hair and the knot are excluded. Shoulder pivot separation is 122 pattern units. At original pose 38 the skull crown is 558.52 units above the floor, about 7.76 local heads. Measured height varies with pose and head angle. The design sheet's 7.5 heads and 170 cm for Krishna, 7.8 and 179 cm for Shiva are targets. Reposing or scaling Krishna to force an exact match would change the accepted character. The source's 0.003 interchange conversion is independent of the design-sheet targets.

A read-only test on the existing Krishna mesh applied the proposed Shiva actor scales of 48/42 across the shoulders and 179/170 along Y and Z. The simulated character retained a minimum top margin of 33.43 pixels and right margin of 49.34 pixels across 604 original camera samples. This projection is only a guide for designing Shiva. Shift look targets and forward travel consistently with actor-space scale. Repeat the check on the actual Shiva topology. Geometry checks omit line expansion, VFX, props, fabric contacts, grooming intersections and masking by other actors.

## Continuity sources

The uploaded character and clip control Krishna's appearance. The current brief and the December 17 character bible pages 1, 2 and 7 put the black seal on Krishna's right wrist and the rust knot over his left hip. These later directions supersede the older gray costume and left-wrist text in the initial character markdown. The Chapter 001 repair brief confirms the placement. Shiva's umber vest is crossed by a wide, pleated saffron angavastram from his left shoulder to his right waist, with a loose rear tail. His shins emerge from terracotta pleats. His short curls, vermilion tilak and gold studs replace Krishna's topknot silhouette.

Episode 1 requires village schoolchildren and a village teacher. The existing script does not identify them as the royal rival, principal villain or academy head. Keep their roles distinct. Colors, hair and body archetypes for unnamed roles are proposed art direction pending approval.
