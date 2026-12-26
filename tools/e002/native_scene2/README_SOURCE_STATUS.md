# E002 Scene 2 native production source (candidate)
Canonical screenplay: `story/original/episode_002.json` at 152ed8408fd235fcd5772a54365303b68008b130, 50.000–100.000 s. Output scene-local 1–1200 at 24 native fps. The full episode render remains approval-gated.

## Immutable source inputs
- Latest coherent standing skin/cloth source: Library libfile_0a6d0a582e84819189cac37f27f02d2a, branch codezero/native-coherent-garment-constraints commit 9b6f16589b44bd2b5c3985557329d03417f41f69.
- Exact prior father painting: tools/e002/assets/father_portrait.png at codezero/e002-staging-rebuild, blob ee5f9fea19f4e8303902ee7685480400336a3409. Original image face preserved; native lower-body painted-hand overlay candidate explicitly pending visual inspection because the prior bust image did not depict a hand.
- D07–D11 exact original WAVs from audio/voices/E002/clips at 9b6f165..., SHA256 individually checked against verified_timing.json; no regenerated dialogue and no added music.
- Handoff source: actual 3.0s native f18–89 no-sip source E002_Cup_Handoff_NoSip_Directed_V2_Candidate.blend, source by benchmark worker. Verified independently for hand/cup/level milk, not yet global editorial continuity; intended position 95–98s, final hold 98–100s.
 
## Scripts, state and limits
- probe_scene2.py and hand_compare_probe.json: actual fixed-length native wrist lifting measured collision-free at static candidate endpoints.
- probe_thread_touch.py and thread_touch_probe.json: static near index-to-right wrist approach 3.13 mm, zero evaluated near/far/core/actor intersection in scoped probe. Not a full moving-contact pass.
- probe_portrait_contact.py and portrait_contact_probe.json: completed 25 actual candidate samples, 22 pass scoped actor/skin/cloth checks; best 2.28 mm fingertip-to-frame-edge target. Probe was deliberately stopped to prioritize benchmark CPU. It excludes actual wooden-frame intersection and interpolated arm movement until later source QA.
- build_scene2_native.py: source-native authored candidate: actual characters, coherent standing cloth, Krishna seated step, original portrait and native shrine/diya, event-specific attention and hand path, original fifty-second PCM sample timeline, provisional Telugu grapheme/energy lip curves, native camera cuts. Source bake pending at this checkpoint.
- author_portrait_straighten.py: candidate native actuation of the same physical portrait frame, not yet run or validated.
- assemble_scene2_native_master.py: planned native Blender scene-strip master with real source scenes, no rendered-media substitution; exact handoff and held final pose need checks. Not yet executed.
- validate_scene2.py and render_scene2_stills.py: actual geometry/key still tools only. No final 50s, 150s, high-res or cinematic approval claim.

Remaining unapproved: B2 elder hand holding thread ends; B3 actual portrait straightening contact path, cup pickup/placement continuity, all-frame motion/cloth QA, natural phoneme sync and overall artistic acceptance. Do not render the full 150s before the user's cinematic benchmark approval.