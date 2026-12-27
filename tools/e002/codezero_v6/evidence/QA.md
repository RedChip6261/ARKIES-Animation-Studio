# The Black Thread | Review of the 20-second cut

The cut is a selection of four native excerpts in story order. It starts with Krishna already seated. Both the episode and the character performances await approval. Frame numbers here start at one. The 24 fps edit determines time, with no retiming or generated in-betweens. The 180 × 320 review renders use four Cycles samples. The 540 × 960 viewing copy applies a light grain filter before scaling and drawing Telugu captions. It cannot resolve fine skin, knuckles and fabric edges as clearly as a final native render.

## What changed

| Output frames | Area and priority | Observed fault and intervention | Evidence and limits |
| --- | --- | --- | --- |
| 1–216, 0–9 s | Acting and anatomy · high | A concentrated head turn strained the neck. The rig distributes the turn through the existing neck and head. Eye focus, blinks and listening poses were edited without replacing either face or the jaw curves. | At frames 1, 50, 94, 128 and 199, mean neck log strain fell from 0.13983 to 0.13210. No local blouse, saree or neck self-intersection in these five samples. Maximum bone gap 0.00024 mm. The eye line and emotional read still need a viewer's judgment. |
| 1–216 | Seated cloth · high | Dhoti panels and sash tails crossed the seat and each other. A post-armature correction reshaped the folds using the original mesh. | At frame 1, 323 seat overlaps fell to zero. Twelve sampled poses are logged in cloth/cloth_samples.json. This correction is specific to a seated pose. Vest, belt, blouse and saree seams still require classification. |
| 217–312, 9–13 s | Fluid contact · high | The stream ended 0.803–0.980 mm above the surface in the steady phase. Only source 27–62, output 243–278, was revised. | All 36 lower tips now meet the surface, 0.083–0.477 mm deep. Zero wall intersections. The original 60 surrounding frames keep the tilt and release. See continuity/stream.json. |
| 313–408, 13–17 s | Thread and language · blocking for the episode | The existing tightening motion depicts Krishna's right wrist. The archived D03 says left. Leave that recording and its caption out of this cut. | At source 25, 48, 65, 75, 82, 94 and 120 all 554 tagged vertices tracked the right side. The shot shows tightening and release. Complete knot formation and the preceding set-down need separate staging. |
| 409–480, 17–20 s | Cup interior and continuity · high | The original liquid crossed the cup wall, with 155–169 reported crossings per frame. The jug shifted and its base entered the stool. The revised handoff narrows the liquid to the inner profile and restores jug support while keeping actor actions. | All 72 source frames 18–89 show zero liquid-wall intersections. Support gap is 0.20 mm. Three sampled actor checks against the jug are clear. The cup stays away from the lips. No sip. |

Source versions are in native_manifest.json and continuity/contact_summary.json. The neck audit records the intermediate solve before the final seated correction. The supplied originals remain in the earlier immutable source delta. contact_summary.json and CONTINUITY.md include the pre-fix observations. The final fluid records are stream.json and cup_patch_qa.json. Submillimetre changes can be invisible at review resolution. Use the geometry reports alongside contacts.png and the matched poses.

## Editorial checks

- Frames 88, 129 and 192 change between the conversation and reaction cameras. Ammamma raises her hand and turns toward Krishna. His answer uses a restrained glance. The held positions are quiet. The image remains visibly grainy around hair and skin.
- Frame 217 jumps to both vessels in hand. Frame 235 moves into the pour. Frame 282 returns to the wider composition. Frame 313 jumps to vessels already on the stool. Pickup and placement are omitted from this montage.
- Frames 337, 352, 385 and 391 isolate the wrist and return to the wider shot. Frames 385–390 form a brief six-frame view. Check that change of angle before locking the episode. Frame 409 jumps to a later handoff and frame 444 widens for release.
- The source contains the two original dry mono recordings. At 48 kHz D01 occupies samples [35200, 203402) and D02 [260800, 379288). The 20-second uncompressed mix has 960,000 samples. The source clips match exactly there. The encoded AAC correlations at zero lag exceed 0.9995. Decoder padding can extend the raw stream by 512 samples. The container is exactly 20 seconds.
- The two Telugu lines were checked by listening to the encoded speech against the captions. The jaw threshold first occurs on frames 20 and 132. The offsets from clip starts are 58.3 ms and 25.0 ms, including leading silence. These checks do not measure phoneme accuracy. D01 and D02 are the only subtitled lines. There is no score, ambient bed or other dialogue. Seconds 9–20 are intentionally silent.
- A frame-level ledger covers timestamps, native PNG hashes, RGB hashes after decode to the native grid, and mean movement. Every frame is unique. Grain can change a frame hash without meaningful acting.

## Still open

The intended D03 is “కుడి చెయ్యి ఇవ్వు బిడ్డా. ముడి సడలకూడదు.” Preserve the original performer and right-hand direction. Do not reuse the wrong-hand recording. The arrival and seated transition, prop pickup and placement, full knot, father portrait and lamp work, stove and hair-touch action, garment seams and complete voice alignment are outside this approval cut or remain unresolved. Retain their separate scene branches and latest candidate files. The 150-second render stays on hold for the user's decision and subsequent shot checks.

The registry keeps 108 authored episodes, 324 scenes, 972 beats, 1,496 planning cues and 41 cast entries. Cue counts are planning records. No production-ready status is assigned to all of those assets.

## Evidence index

The complete export played through FFplay with virtual audio and video sinks in 20.26 seconds with no decoder errors. The separate dialogue review covers the first nine seconds. contact_all.png contains all 480 frames in order, one second per row. critical.png shows output frames 28, 94, 150, 264, 365 and 446 at a larger size. cuts.csv indexes the 14 camera views. The fingers at the thread and on the near side of the cup can be difficult to distinguish at this resolution. The grain, the contrast between the two facial designs and the held replies remain visible. This cut needs your visual judgment on those points.
