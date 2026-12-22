# E001 · The test register

Shot 17 occupies source frames 1799 through 1879 on the 48 Hz editing clock. The teacher reaches over the roll, lowers a reed pen, draws one dash alongside Krishna’s name and lifts the pen. The shot uses the existing teacher mesh, hand construction and register material. The reed and contact shadow are scene props.

## Editing the gesture

- The writing pose requires the courtyard, a visible register and an actor with the ID `guru` and `write` enabled. The default pose is exported as `teacher` from `src/writing.js`.
- The ink and pen share the shot’s `dash` curve. Use **Light & FX → Dash** to inspect or change the stroke. The right arm uses an analytical shoulder-to-wrist solve and replaces manual right-arm controls while writing.
- Keep the current timing for the approach and lift. The nib reaches the paper at shot frame 25 and lifts after frame 57. When changing these boundaries or the actor’s speed, retime the envelopes in `writePose` and the keys together. A split shot retains its age offset.
- The right arm has 99 and 88 pattern-unit segments. Moving the teacher too far from the desk would stretch those segments. In that case the solver retains the ordinary pose, hides the pen and reports the unreachable target. Inspect the QA panel.
- The hand pose and finger markers enter the actor cache. The pen and its contact shadow remain in the WebGL scene. They are excluded from the actor-only GLB and PC2 exports.

## Rechecking a change

From the extracted project root, run the following command.

    node tools/writing-audit.mjs

The test samples all 81 authored poses and the 33 contact samples. It checks the right hand bone, segment lengths, rotation steps, transformed nib and grip anchors, arm vertex clearance over the desk, and finger triangle clearance around the cylindrical reed grip. It also checks that the prop disappears when the actor leaves the shot.

The grip radius is 1.75 actor-local units. The test uses its circular envelope, so the flat faces of the 32-sided lathed shaft may sit slightly farther from the pads. Clearance is reported in stage pattern units. Segment lengths use unscaled actor units. The audit does not assess lighting, full-body collision, handwriting legibility or framing. Review the rendered motion around first contact, the moving line and the lift after changing the shot.
