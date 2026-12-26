# E002 Scene 2 native production checkpoint — RED, review only

Scope: global 50–100 seconds; local frames 1–1200 at native 24 fps. No 50-second or episode render launched. The 20-second cinematic benchmark remains prerequisite to full render.

## Persisted native sources
- Prior actual staged portrait source, exact actor identity/cloth source: E002_Scene2_Portrait_PropPan_CANDIDATE.blend, Library libfile_eb26d4414bfc8191bf62af715298d313.
- Latest unrendered portrait camera / matte pigment / small hand inset refinement: E002_Scene2_Portrait_Visual_CANDIDATE.blend, Library libfile_8880a8921e948191b016290c8a776fa4, SHA256 df78a0a519dde2a89602e9041c032093921c5fece429a3443827177ab8e88b2e. Do not describe this as visually passed.
- Exact independently audited native no-sip handoff source, E002_Cup_Handoff_NoSip_Directed_V2_Candidate.blend, Library libfile_fdfe1f0bbf3481918ac23802af85ae9e; source f18–89 inclusive 72 frames maps to global f2281–2352 when f1=time 0. Original 72-frame handoff is intact; correct final cup xyz(-.145,-.315,.84) with no sip.
- Exact D07–D11 original WAVs recovered from canonical GitHub, verified SHA256s. Packed 50s dialogue-only original timing master SHA256 1361c32ee1cb342d905c56ff2f1efc3b8c3f291a235b3d78f211cf1108f8f417. No voice regeneration, music addition, or timing change.
- Native painted portrait original Git blob ee5f9fea19f4e8303902ee7685480400336a3409; original face retained, lower vector hand overlay is draft, not an approved painting change.

## Evidence
- Static actual vessel support scope: Library libfile_1806ea65e3f08191b1a514262e82b237; cup and pitcher base 0.20 mm over original stool, no scoped vessel intersections, milk level spread 0.0 mm.
- Nine actual sampled geometry QA frames 21,90,180,270,445,550,690,800,1000: Library libfile_7b7775f9d0c08191b24244df20b73bd1. No sampled scoped actor/hand/core/garment local/shrine collisions; neck anchor gap <.01 mm. Global cloth layer self contacts not classified; this is NOT whole-motion verification.
- Actual rendered PropPan prior f180 medium still is coherent enough for further inspection: seated Krishna on step looks down at raised right wrist, elder standing. Library libfile_e1a79de7996c819193df317a8741126f.
- Actual previous f21 portrait insert failed (pitcher/cup foreground occlusion, right crop and oversized pale overlay): libfile_f769268e8fa88191908c1bd4cfe12dd0. Refined source saved but not rendered, so visual gate still RED.
- Actual previous f270/690 wrist contact close-ups fail artistic finger/skin-seam quality despite sampled collision counters: libfile_0842b1c9e2048191a4c5ff9e0ed4f1af, libfile_2df5ad5d2fac81919679152a6c66dff7. Do not hide or mislabel.
- No final native VSE master exists. Source-only append attempt initial and retry both failed actual held-cup equality assertion; appended scene evaluated f89 at cup world identity and f137 at expected (-.145,-.315,.84), difference .84 m. Cause unresolved (possible scene evaluation/action integration). Do not suppress assertion. Original native handoff source is unmodified. Composite must be fixed and actual native frame sequence replayed before approval.
- Missing B2 Ammamma holding thread ends and B3 exact physical portrait straightening (static contact probe exists, action script not run). No invented sip; final pickup transition and source actor pose matching across cut remain open. Provisional syllable/energy-based visemes not forced-aligned or perceptually approved.

Branch: codezero/e002-scene2-native-portrait-source. All actual local scripts, measurable receipts and QA saved; native binary copies in Library. Recovery should use exact source and actual QA, not restart assets or treat diagnostics as cinematic approval.
