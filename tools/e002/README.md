# Episode 2 re-staging experiment (not production approved)
This branch preserves the unchanged original published E1 and the verified 17 Gemini E2 takes. It replaces the repeated standing/ground-sitting coverage with an absolute-clock choreography for all 35 shots: step seating, pouring, wrist contact, portrait, cup exchange, kitchen stove, hair comfort and a brief final sip. A separate independent CC0 elderly-female draft is retargeted onto the actual actor joint trajectories; the old model is masked only after its shared cache is evaluated, preserving Krishna.

## Offline native 24 fps Blender path
From the repository root:
- `node tools/e002/build_direction.mjs`: generate a separate project using actual measured dialogue windows; no change to the canonical story.
- `node tools/e002/test_staging.mjs`: pose-path regression for every output sample (not a visual approval).
- `bash tools/e002/render_review.sh /absolute/new-review-folder`: representative frame for all 35 cuts.
- `bash tools/e002/render_episode.sh /absolute/new-render-folder`: 480x854 native-24 fps complete **review** candidate with unchanged Gemini audio and Telugu captions. Retain completed per-shot MP4s to resume. Never publish without inspecting playback and fixing quality issues.

The independent Lakshmi draft asset is included with its original CC0 licensing, source build script and pinned source hashes. The portrait is a new hand-authored static painting prop in SVG and baked PNG. No paid generation or music.

Current limitations: prior 35 stills revealed visible quality problems, including stylized interim grandma, imperfect fingers/prop grasp, blank house framing and amateur painting. Revisions address these with an independent weighted mesh, more explicit contact trajectories and a portrait insert. Final cloth collisions, mouth shapes, actual hand contacts and the complete video remain subject to visual review. Actual final 1080p cinematic production is not yet approved. Do not mark the reveal or character accepted only because a renderer or numerical test passes.
