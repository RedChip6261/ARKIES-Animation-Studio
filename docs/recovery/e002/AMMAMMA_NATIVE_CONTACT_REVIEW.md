# E002 — Blender-native right-wrist contact rehearsal

**Scope only:** low-resolution silent 5-second hand-contact diagnostic. Not a
full episode; not the story/dialogue timing; not a cloth pass. User-approved
traditional gold bordered Ammamma model source preserved. Base commit
2d2ea993b5072e292e26515e408b61615aa6073a, actual source cut 8 frame48 1504.
No production assets, screenplay, voices, wardrobe, main branch or existing
episode entrypoint changed.

## Root cause and failed approaches

- Existing JS-derived skeletal targets did not preserve actual surface
  contacts of the independently modeled elder. Actual original staged cut8
  has 271 near hand/forearm vs Krishna triangle overlap pairs. Source proxy pad
  positions were not physical contacts.
- A first rigid hand search cleared actor crossings, but aggressively closing
  the thumb created 14 actor triangle intersections.
- A second contact pose cleared actor intersections while actually overlapping
  thumb/index distal surfaces in 55 pairs. Rejected despite close pad targets.
- First approach path crossed Krishna's hand while opening fingers, sample max
  339 actor triangle pairs. Rejected before rendering animation.
- Later sampled path passed 17 sampled poses yet actual all-frame evaluation
  found seven right support transition frames with 6–14 triangle overlap
  pairs (18,19,20,26,102,107,108). Rejected; no failed movie rendered.

## Actual correction

Native Blender armature matrices converted respecting bone parent transforms.
Fixed-length source-staged arm links and real elbow solution, explicit native
hand orientation. All five digit joint chains have articulated native
relative orientation; thumb and index distal joints separately optimized
against the actual dark thread surface and nonadjacent digit mesh crossings.
Approach is outward along the pinch axis; support rises from beneath and
withdraws downward, fingertips close before last clearance approach and open
after retreat. Independent wrist keying is native 24fps and saved as a native
action. Krishna's exact staged source mesh is deliberately frozen to the one
right-wrist target pose and validated identical before/after baking; not an
animated replacement model. The actual scene/lighting and wardrobe retain the
existing source. No JS interpolation drives Ammamma's new action.

## Actual acceptance (hand-contact only)

120 native authored frames and 120 independently reloaded native frames
checked. Zero near/far hand+forearm vs full Krishna triangle overlap frames,
zero elder hand+forearm vs elder hand+forearm overlap frames, zero nonadjacent
distal inter-digit overlap frames. No cross-character or prop-intersection
pairs excluded; only topology-shared vertex adjacency between connected
finger faces excluded. Distal skin-weight groups define finger-face subsets;
this is not exhaustive generic mesh self-intersection certification.

In held contact, closest evaluated thumb pad vertex to actual dark yarn
surface 1.6155 mm, index pad 0.5048 mm. Support fingertips 0.4876, 1.3578,
1.0866 mm to Krishna surface. Small positive clearance is a contact
rehearsal, not force-bearing grip, friction simulation or full tightening.
Near/far wrist bends about 33.05° / 16.26° at the hold. Maximum independently
replayed adjacent wrist displacements 7.3613 / 5.4634 mm/frame (no teleport).
The hold is intentionally stable; no full-body/face/acting pass inferred.

## Unresolved garment and scene issues

Actual independent replay with the original modifier states restored found
far/right hand+forearm intersection with fitted blouse (76–107 triangle pairs)
and gold sari (196–318 pairs) in the 8 sampled poses; near/left 0 in those
samples. The existing sari shows visible local dark openings/clipping in some
rendered poses. This must be integrated with the separate cloth-motion repair.
No garment acceptance; no render publication or full episode. Future
Blender-owned native performance must animate Krishna, thread tightening,
whole-body, gestures, and audio/lip sync separately. D03 source voice mismatch
remains unresolved. User must approve integrated cinematic preview before any
expensive full-resolution render.

Source and parameter files in tools/e002/native_contact. Run the scoped native
builder and independent saved-action replay with the documented command.
Machine-evaluated per-frame evidence and rejected iteration recorded in
AMMAMMA_NATIVE_CONTACT_QA.json. Low-res actual rendered video has intentionally
visible Cycles sample noise; no still manipulation/upsampling. All soundtrack
tracks omitted from this diagnostic.

Clean published author script independently executed in a fresh diagnostic
directory (verify-motion mode): 120 frames, exact QA rows identical to the
rendered development script, separate native blend saved, no duplicate video.
