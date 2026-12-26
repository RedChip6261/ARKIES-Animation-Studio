# E002 Ammamma hand anatomy — static review checkpoint

**Static anatomy approved by owner after matched sheet review; no new episode motion in this checkpoint.** Derived from the actual previous native wrist fixture in GitHub checkpoint `37bfc4432cb46d6ef78f90d055d2883e6ab89d94`, recovered byte-for-byte from Library version 0 (5,739,958 bytes; SHA-256 `51d3e131603628894d70737200162c257e0a7f32ad4eaeeba4d6df93dd2b5c75`). This diagnostic changes only the connected elderly skin's hand/forearm geometry and targeted vertex binding, including matching collision skin. The actual 13,380-vertex CC0-derived mesh, original topology, face-relative shape keys, rest bone lengths, costume and approved Krishna identity remain. No image cutouts, detached fingers, replacement face, episode/voice edits or paid API.

## Why the previous motion looked wrong

The older E002 retarget stretches upper-arm native link lengths up to 1.25× and forearm 1.14–1.17× in the thread shot without increasing cross section. Original inverse nearest-four-bone skin weights put neighboring digit influences on some proximal vertices. The previous zero-crossing action also froze Krishna and largely held Ammamma's torso; counting intersections proved clearance, not natural performance. This pass addresses only static local anatomy, not acting or the future knot tie.

## Measured actual geometry

Identical rest Basis shape-key mesh plane cuts through the original and final targeted candidate (same native joint centers). The lengths remain palm axis 89.995 mm / forearm 202.280 mm, both sides. The measure uses actual mesh edge/plane intersections, not inferred visual sizing or the pre-shape-key raw mesh. Do not interpret mixed MCP-web cuts as pure finger diameters; use isolated middle/distal sections.

| Matched left rest section | Original (mm, width × depth) | Fuller candidate (mm) |
|---|---:|---:|
| mid forearm | 59.0 × 60.0 | 65.5 × 66.5 |
| distal wrist | 46.6 × 35.6 | 49.8 × 38.4 |
| mid palm (incl. thenar pad) | 84.3 × 45.6 | 88.1 × 51.4 |
| index middle phalanx | 15.1 × 15.5 | 17.7 × 18.2 |
| middle finger middle phalanx | 14.5 × 15.5 | 17.4 × 18.6 |
| ring finger middle phalanx | 13.8 × 14.2 | 16.4 × 16.7 |
| little finger middle phalanx | 11.6 × 11.8 | 13.3 × 13.6 |

The sculpt is a smooth local forearm taper, fuller palm pad, and modest radial phalanx and knuckle volume with no length/landmark displacement. Final candidate changed 3,538 local skin vertices (max 4.528 mm) and 1,526 bind vertices, with 9,842 skin positions unchanged. Independent reopened preservation proved no body/proxy divergence, exact original topology and skeleton, all facial relative-key deltas unchanged, exact original Krishna and saree rest vertices. Bone-weight normalization error ≤4.3e-8. Candidate .blend 5,485,719 bytes, SHA-256 `2bc72e4f0ffe8437afaa6324aa36209d1ff4c78b0d0dfb2d08ee2f086336bb5a`. Basis and facial keys receive identical local deformation, preserving their relative target shape and unchanged facial vertices. Independent mesh/proxy preservation receipt records exact actual geometry and weight sums.

## Rejected and accepted-for-review attempts

The first broad nearest-segment reassignment failed actual whole-hand curved-pose QA: 119 nonadjacent triangles crossing, 47 compressed edges under .55× and 7 stretched over 1.8× (baseline 0/3/0). The visual knuckles pinched badly. It was rejected and is not the delivered candidate. The final targeted binding preserves original longitudinal same-digit weights, redistributing clearly unrelated digit weights only on own-dominant distal skin, smoothly fading into web/metacarpal blending. Retains matching open/curved native poses with no detachments.

| Actual left hand surface in gentle curved review pose | Original | Targeted candidate |
|---|---:|---:|
| Nonadjacent intersecting triangles | 0 | 0 |
| Distal digit crossing pairs | 0 | 0 |
| Edges compressed < 0.55 × open | 3 | 6 |
| Edges stretched > 1.8 × open | 0 | 0 |
| 5th–95th edge ratio quantiles | 0.855–1.062 | 0.841–1.060 |

Whole hand check uses 3,116 real hand-region edges; comparisons reject only topologically adjacent triangles. The candidate still has some crease compression, and the hand contours are stylized and lack detailed aged creases/nails. These are honest limits, not an anatomical perfection claim. The gently cupped pose is not an object-constrained grasp or actual winding motion. Open and gentle curved poses were rendered with identical native finger controls, camera and lighting, at 20-sample low-res actual Blender Cycles. Real side/dorsal/palmar views reveal silhouette, thumb and five digits. The source camera isolates the actor for diagnostic sheets; never hides problematic hand pieces. No motion started as required by approval gate.

Krishna's exact unchanged approved mesh was independently rendered at his right wrist and seated left hand. It is broader than Ammamma's previous slim-looking hands; no redesign done. Existing stylized finger detail and his frozen cache performance remain future animation issues. A future actual native coordinated sequence should use original anthropometric arm lengths rather than over-stretch, natural shoulder/elbow reach, support palm stabilization, continuous thumb/index pinch, visible grip phases and actual Krishna response (eye line/head/body/wrist); not started in this static checkpoint; static review approval now permits a separate motion diagnostic. Existing saree remains design-locked; prior blouse/saree intersections need later validation in dynamic motion.

## Reproduce the review (not production install)

Use exact previous native integrated `.blend` as input, run `blender -b ORIGINAL.blend -P hand_targeted_sheet.py` from a fresh directory containing these scripts; `hand_sheet_base.py` sets comparable actual camera and lights. Scripts output the new immutable review `.blend` and machine QA, not a new production render. `measure_hand_sections.py` requires the JSON digit region receipt (`hand_anatomy_review.json`, available as candidate/rejected QA receipt) and both original/candidate `.blend`; it writes mesh sections. `verify_preservation.py -- ORIGINAL.blend` compares independent final saved candidate to original. `hand_anatomy_targeted.py` is a reusable local skin refinement function intended to apply once before clothing/bangle fitting and actor retarget in a future approved production integration. No source production entry point or main changed in this checkpoint.
