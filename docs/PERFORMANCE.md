# Directing the Sunforge rig

In `src/performance.js`, call `perform(driver, frame48, actor)` on a driver created for one actor. Keep one driver per actor for the whole shot. The output has the original pose fields and additional anatomical anchors. The original `driver.pose()` and Sunforge benchmark remain available.

## Sampling and contact

All input frames use the 48 Hz clock. Sample every second frame for 24 fps output. Assign actor positions after evaluating the local pose. The rig stands on Y up and faces +Z. In this basis, Near refers to the left arm (+X) and Far to the right arm. One pattern unit corresponds to 0.003 m at interchange scale.

Apply `k.z` along local +Z after multiplying by the actor's depth scale. The original Sunforge terrace instead offsets its travelling ground by this value. Using both moves the ground twice. For a timed transition supply `fromMotion`, `fromFrame`, optional `fromZ` and a blend fraction from 0 to 1. The evaluator samples the two clips, eases their blend and solves the limb segments again. Match plant phases when editing a transition.

| Motion family | IDs and use |
| --- | --- |
| Source performances | sunforge, walk, run, sprint, jump, land, strike, combo. Edit the source sample windows in CLIPS. Walking and running use cyclic foot tracks with separately phased head and grip. |
| Stance and acting | idle, breathe, talk, reach, beckon, point, react, laugh. Set a stable numerical seed per character to vary shifts of weight, gaze and blinking. |
| Testing stone | stone, stoneOne, withdraw, wipe. Both hands press by 1.18 seconds in stone. stoneOne and wipe use the right hand. The hold uses the position and normal of the palm. |
| Friendship and wrist thread | support, pull, rub, wrist. support and pull use the left hand. Supply shoulder as an actor-local target point. The right wrist draws the eye and the fingers curl between 1.41 and 2.18 seconds in wrist. |
| Training | train, sword, dodge, block, fall, hurt. The sword action swings the Near hand. The fall is a drop to one knee. |
| Stillness and power | kneel, sit, meditate, cultivate, awaken. The sitting and meditating presets start in pose. Arrange seating or a support to fit the shot. |

Each arm has W for the wrist, palm, palmNormal, knuckles, weapon and weaponDirection. All are in actor space. Transform positions and directions appropriately before attaching lighting or effects. Use the contact test before changing the plane or hand pose. For a custom flat wall, set stoneX, stoneY and stoneZ in actor units. The default wall uses X offsets of ±50, Y of 410 and local Z of 180. The courtyard shot turns the actor 180 degrees. Divide each target by the corresponding character scale.

## Editing a gesture

```js
const k = perform(driver, 82, {
  character: "krishna",
  motion: "stone",
  expression: "resolve",
  thread: true,
  seed: 1,
  headYaw: -5,
  gazeY: -0.6
});
```

Upper-body controls include lean, headPitch, headYaw and headRoll in degrees. The eye offsets gazeX and gazeY range from -1 to 1. The optional lookAt triplet is in actor space. An explicit blink weight overrides automatic blinking. A hand preset can be a single name or a map such as `{Near:"point", Far:"fist"}`. An explicit grip takes precedence. Per-finger weights in `fingers.Near` or `fingers.Far` follow index, middle, ring, little finger, thumb. Full 1 means curled.

Use `ik.Near` or `ik.Far` for wrist targets, and `ik.NearFoot` or `ik.FarFoot` for ankle targets. Each is an XYZ array. Set an elbow pole direction with `elbow.Near` or `elbow.Far`. Use `fk.Near` or `fk.Far` with six values for shoulder offsets and elbow rotation in degrees. Set `wrist.Near` and `wrist.Far` for wrist rotation offsets. IK overrides FK on the same arm. The evaluator returns reach limits in `k.report`. Explicit overrides can break hand contact, so review the shot after editing.

## Telugu speech and expressions

`src/speech.js` translates Telugu spelling to estimated viseme cues. Independent vowels, vowel signs, virama, consonant closures and punctuation drive the initial timing. Replace the generated cues with measured `{start, end, viseme, mouth}` events in seconds for detailed alignment. Pass the result of `speechAt(cues, localSeconds)` to the actor options. It blends neighboring mouth widths and opening shapes. The active expression also controls brows, eyelids, corners of the mouth and gaze. The timing model does not recognize speech or derive phonemes from an audio track.

## Checks

```sh
node tools/performance-audit.mjs
node tools/contact-audit.mjs
node tools/episode-motion-audit.mjs projects/E001.json
```

The first check samples action presets and geometry, followed by expression and hand smoke tests. The second sweeps the entire arm mesh against the flat stone in four canonical gestures. The last evaluates local actor positions and limb lengths in the directed Episode 1 files. The supplied checks do not establish arbitrary environment clearance, cloth self-collision, finger contact with every prop or motion continuity across edits. Check those visually at final framing.
