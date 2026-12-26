# E002 native wrist-contact diagnostic

This is a separate low-resolution diagnostic, not a replacement E002 episode,
not a final cinematic benchmark, and not a claim of native whole-body motion
of both characters. It preserves the user-approved traditional gold saree source
at commit 2d2ea993b5072e292e26515e408b61615aa6073a.

The actual E002 cut 8 single source sample 1504/48Hz (31.333333 s) stages both
original characters from the existing engine. Krishna is frozen to the exact
evaluated native mesh for this test so his existing Far/right wrist and dark
thread are immobile contact targets. The evaluated mask/cache modifiers are
baked to one static mesh, with exact vertex and triangle equality checked.
Ammamma's actual MakeHuman-derived rig and existing sari/blouse materials are
preserved. New native 24fps pose keys drive her two actual arm, hand, and
phalange chains; no JS performance interpolation drives the motion.
The arm links retain measured original source-staged lengths while the native
elbow is solved continuously from wrist and hand orientation. Digit rotations
use native relative parent matrices with individualized thumb/index
opposition corrections and neutral release blending. The left hand approaches
outward along the pinch axis; the right supports from beneath; fingers close
before contact and open after retreat. A 120-frame/5s diagnostic is not an
authored narrative timing lock and does not perform a full thread knot tying
or animate thread tension. No dialogue, voice, audio, story or original
production shot renderer is changed.

## Reproduce (free offline Blender 4.3.2, Node, FFmpeg)

From repo root (fresh diagnostic directory required):

    E002_BLENDER_THREADS=4 bash tools/e002/native_contact/run.sh /tmp/arkies-native-contact

The build stages the actual source, authors and saves a native .blend,
checks all 120 frames against evaluated triangle surfaces, gates rendering on
those checks, independently reopens and re-evaluates the saved file, and
renders alternate-view actual stills. The silent review MP4 target is 270×480,
24fps, 5 seconds. Denoising disabled because the local build lacks
OpenImageDenoise; low-sample diagnostic noise is intentionally visible, not
postprocessed to hide defects. No paid APIs, no model generation, no full render.

author_motion.py accepts preflight or verify-motion for scoped checks. The
saved contact parameters are actual fixture-specific results.
optimize_hand.py, optimize_thumb.py, optimize_opposition.py and
development_search.py record the evaluated-mesh search methods. They are not
executed by the review workflow. Direct optimized native parameters are used
in the final rehearsal.

## Gates and interpretation

- Every evaluated Ammamma hand/forearm triangle vs full Krishna triangle
  surface, plus two elder hands/forearms and any nonadjacent inter-digit
  triangle crossing. Only topologically shared vertex adjacency within the
  same elder mesh is excluded; no intended actor/prop intersection is ignored.
- Actual dark thread/yarn subset of approved Krishna mesh selected by
  known source tint and knot proximity. Closest actual pad-to-yarn vertex
  clearances measured in metres. These are small positive clearances, not
  proof of force-bearing grip or cloth physics.
- Independent replay uses all production modifier states restored, with
  explicit per-frame collision and continuous wrist-path checks; selected
  clothing warnings sampled for the separate cloth agent.
- Do not infer final emotion, lip sync, cup/pot, cloth contact, body gait,
  complete knot tying, or the entire 150-second episode from this scoped
  test. D03 narrative voice mismatch remains unresolved. Only use this
  as one diagnostic input to subsequent visually approved native motion.

## Collision-routed wrist + traditional saree integration

The second isolated diagnostic preserves these original contact proofs and adds `run_integrated.sh ORIGINAL_NATIVE_BLEND NEW_OUTPUT_DIR [qa-only|render]`. It uses the exact standing 20 mm bounded clearance and reroutes both arms on anatomically fixed lengths while retaining hold fingers. See `docs/recovery/e002/AMMAMMA_INTEGRATED_CONTACT_REVIEW.md`; scope is silent 5-second fixture, not full-episode or cloth-layer approval.
