# Ammamma organic arm native-contact review

**Gate:** User approved the exact independent organic arm/hand design at the 12:29 IST static review. This task does not replace that design or alter Krishna. Four-second review only; no full episode.

Input: `2660c60ae9661b8ed76db01d15d5146df8d7720e`, `E002_Ammamma_Organic_Arm_Review_Candidate.blend`, SHA256 `72d834356ad05798811832fec5dd3ce8592005c16c74651096d25d562e28dd40`.

Final editable native source `E002_Organic_Arm_Contact_Final_Review.blend`: SHA256 `929729149fe81c7d8bda874af519f98f57d6e5502cc417fbb4657ab5b322be95`. Scene range 25–120 inclusive, 24 fps, with the original action preserved. Mesh positions, topology, native skin weights, vertex colors, shape keys and their animation, rest skeletons, and Krishna's pose action compare exactly with the approved source.

## Actual corrections
- Rejected old pronounced ~54.24-degree left wrist action; reoriented palm about actual thread around the low elbow route, solved two-link fixed-length arm kinematics, and added restrained five-degree native torso turn. No stretched forearm or anatomical mesh replacement.
- Rigidly refit right bangles to the approved skin by small measured transform; do not enlarge skin, hide collision or delete rings.
- Reoriented the supporting right hand around the actual surface contact. First motion draft was rejected for cloth penetrations; support-palm search fixed this without high elbow crossing the sari.
- Actual 96-frame initial audit found two release contact crossings (f92/93, index skin vs yarn only). A smooth eight-frame index opening, peak three degrees at PIP, fixed both. Rechecked all 8 modified frames; remaining 88 core F-curve evaluations compare exactly to audited version. No correction to Krishna or yarn mesh/actions.

## Native evaluated geometry QA, final 4-second scope
All 96 actual frames. Scoped BVH overlap pairs zero across full actor skin vs animated Krishna/yarn, both actor hand regions, interhands, hand and arm self-crossing (non-adjacent triangle pairs), skin collision proxy vs saree/blouse, arms vs saree/blouse, cloth vs Krishna, each of four bangles vs skin/hero/cloth/blouse and band-band. This is a sampled-at-native-frame triangle intersection audit, not continuous collision physics or exhaustive intra-body topology proof; garment layered overlaps within approved blouse/saree construction are not claimed independently absent.

- Left wrist 17.43–30.59°, right 29.61–34.00°.
- Fixed arm link max length difference 0.000105 mm; planted foot joint max drift 0.000289 mm.
- Held f64–82 pad gaps 0.478–0.492 mm and 0.391–0.414 mm to actual yarn; right support f36–108 gap 0.499–0.500 mm; four-band skin clearance 0.313–2.143 mm.
- Contact action is a grasp/tug/settle and release of a free black-thread tail while supported on Krishna's wrist, not a new full knot-tying simulation. Four seconds are in scope. Outer research frames 1–24,121–144 are preserved outside scene range, not accepted or fully audited.

Evidence: `final_contact_summary.json`, `organic_contact_final_96_frames.json.gz`, `organic_contact_release_qa.json`, `contact_preservation.json`, `index_release_timeline.json`. The still and motion output are approval candidates, not a claim of production-perfect animation. No audio replacement, no paid tools, no full episode render. The final rendered diagnostic is to be reviewed separately before progressing.

## Final encoded visual evidence

`E002_Organic_Arm_Contact_Review_Only.mp4`: native 180×320, 24/1 fps, 4.000 seconds, H.264 silent, 96/96 decoded frames, exactly 96 distinct frame hashes. SHA256 `cb35a5c3407226f6447b893add96e22441426958be948dfdeafcce0fa8143be5`.

`E002_Organic_Arm_Contact_Decoded_Sheet.png` SHA256 `79ff8bf47c8e364f3331934cbfcee249ca8b4502f763fe3543fb49771d738318`; `E002_Organic_Arm_Contact_Macro_Decoded.png` SHA256 `aba7be72ecf7820731be0473b3f9dc1b24b931176ac9f3348cca8c7015b9c6ea`. Both generated from the decoded MP4, not from a concept image. Inspected actual chronological frames showing approach, preparation, support, reach, thumb/index pinch, hold, tension, index release and withdrawal. At this low resolution the close-up shading is noisy and the layered hands overlap in screen projection; small surface details are not production-quality evidence. The corrected action is a review candidate, not a full-episode approval or claim of perfect human acting; playback timing is verified by decoded frame positions, not a claim of human real-time playback.

Native source pose timeline: max wrist transit speed 0.115 m/s left and 0.066 m/s right; max elbow transit speed 0.117 m/s left and 0.072 m/s right. Maximum wrist bend-rate 62.23 deg/s left and 17.28 deg/s right. These are scoped motion continuity measurements, not physiological validation.

Reproduce the actual render from the final .blend in this directory with `blender -b E002_Organic_Arm_Contact_Final_Review.blend -t 2 -P render_organic_contact.py -- --motion` (create `final_frames/` first). Encode using `ffmpeg -framerate 24 -start_number 25 -i final_frames/%04d.png -frames:v 96 -c:v libx264 -pix_fmt yuv420p -crf 18 -movflags +faststart E002_Organic_Arm_Contact_Review_Only.mp4`. Decode and run `make_decoded_review.py` with the generated `final_ffprobe.json`, `final_decode_framemd5.txt`, and decoded PNG directory. Stop at user visual approval; do not start E002 full render.
