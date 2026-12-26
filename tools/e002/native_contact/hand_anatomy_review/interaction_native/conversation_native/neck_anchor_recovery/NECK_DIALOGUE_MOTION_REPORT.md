# Episode 002 native dialogue neck-anchor recovery — internal test result

**Gate B RED. Not an approval benchmark or final render.**

The actual disconnected head bone translation was removed (74.128 mm original head-to-neck separation). The existing original native 24fps dialogue pose timeline was remapped with connected head rotation only, constrained head gaze and sparse facial animation. Original character meshes, both original rigs, old shape-key coordinate arrays and exact user Telugu voice asset preserved; prior source files unchanged.

The previous elder "Measured jaw opening" shape translated both upper and lower mouth loops nearly together (roughly 1.35mm relative opening). New differential shape modifies the same original face locally and uses the original manual Telugu syllable/viseme timing, not audio amplitude alone. Sampled lip vertex-pair distance (proxy, not a measured oral aperture) ranged 5.34–15.89 mm, and mouth opening is visibly different at speaking peaks in actual native Blender samples.

## Geometric validation
22 independently reloaded evaluated mesh samples, from source frames 1–216 including both speaking, listening and cut frames:
- max measured head joint gap 0.000 mm
- maximum neck local p95 edge strain 1.29145×
- maximum sampled edge length ratio 1.40078×
- zero sampled nonadjacent local neck-skin triangle crossings
- zero sampled local neck / visible fitted blouse or woven saree triangle crossings
These are scoped neck findings, not certification of whole-body or all-frame collision freedom.

## Actual encoded review
A 9.000-second 144×256 diagnostic rendered 108 actual source pose frames (every other frame of native 24fps timeline) at 12fps. No temporal interpolation. Exact original 48kHz mono voice source, AAC playback encode; source SHA256 f505697cfc6afa2cd9f5c8fd004f8038391a8a409bb4881da9b3b28ec644f708; decoded audio crosscorrelation offset 0 samples and aligned correlation 0.9998796 against original. FFmpeg decoded all 108 frames. Three frame-by-frame contact sheets independently visually reviewed. No missing sampled frames. Source audio was not replaced, stretched or edited. No paid APIs or external music.

## Visual fail — keep gate RED
- The old violent neck stretch is absent in sampled images and the differential mouth shape produces readable opening at speech peaks. However overall movement still reads stiff, with frozen inherited torso/arms and only gentle head/eye/facial changes.
- Ammamma looks downward and off-side during long stretches; dialogue needs actual deliberate eye contact, listening reactions, and natural gestures without compromising hands.
- Long close-up holds and cut composition need direction refinement.
- Two-sample low-resolution diagnostic grain is excessive. Native 24fps approval benchmark not initiated because artistic gate failed; do not release this internal diagnostic as polished.
- Audio input was not supported by the review interface; playback audio was decoded and waveform alignment checked, but audible listening or actual at-speed visual playback cannot be honestly claimed.

Next technical prerequisite is authoring and validating purposeful conversational body/hand performance on exact approved geometry with repeated gaze/contact verification, then a visually compelling native 24fps benchmark with sound and muted review. The full Episode 2 150-second render remains prohibited pending approval.

Library IDs: `libfile_4645e4f1ce488191b5140e21e203dbd9` native motion source; `libfile_9e9ee865915c8191a6822d85c9e42cc7` rejected internal MP4; `libfile_01a43b6728ac819193d05c093feaa736` report.
