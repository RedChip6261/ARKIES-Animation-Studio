# E002 Scene 3 opening source correction — RED/candidate

The previous source is preserved unchanged. This is limited native Blender source recovery, not a completed 50-second source or an approved cinematic benchmark. No full-scene or episode movie rendered.

## Source and actual boundary evidence

- Exact Scene 2 terminal state f137 (100s) from verified no-sip source `libfile_d6e06e1eff948191a18cf4d4cd8e4ba9`; 95 matching native rig bones plus cup and milk transforms extracted as `libfile_9ee94ba1fcc48191a6f86358f39d3ea6`.
- Scene3 V5 review-ready candidate `libfile_dba14c6eea848191a6cb949957fb8540`; SHA256 `6ef2d355441f1bec3e4d00b76d595765620892719c897877d7dbb21565d4db74`; 13,059,226 bytes. Native 1200-frame, 24fps timeline, preserved original Krishna/Ammamma rig identities, right wrist thread, same first-frame pose and rigid canonical cup grip. No new audio or music. Original exact D12–D17 references retained.
- F1 measured 46 hero bone transforms max translation 0.0000856mm, rotation 0°, 49 elder bone transforms max translation 0.0000894mm, rotation 0°. Cup Δ0.000080mm, milk Δ0.000033mm, both 0° rotation. Original observed abrupt source cut (33° hero head, 123mm elder hand) is eliminated at the exact interface.
- Opening arms now take an outward then raised fixed-length forearm detour from the prior release toward the lid. No touch or grab claimed; attempts at actual lid/knob touch intersected and were rejected. All forearm edits are native quaternion FCurves, preserving individual wrist/finger rigs and existing upper limb proportions.
- Broad V4 actual sampled mesh audit `libfile_93be1cec3f8881919e7501b5ffce9143`: 28/29 passing; f10 had 25 lid intersection triangles. V5 corrects only f9–11 forearm keys and rechecks f1,7,8,9,10,11,12,13 all zero. Local V5 `libfile_5cf46339f2008191b1223abcc7d93a9d`. Combined latest 30 distinct selected frame samples zero intersection pairs in scope (full elder collision-reference skin vs fitted blouse and saree, hero, held cup, brass vessel, lid and knob). NOT a full 1200-frame audit or motion certification.
- Opening milk plane is horizontal (0mm z span) exactly at f1; later inherited slight cup attitude changes remain, max measured plane z span 2.036mm at f273. No new sip. Gravity-level liquid throughout not approved.

## Source lighting and visual evidence

- Clay/plaster surface base values darkened and roughness increased, subtle actual plaster bump. Isolated hearth point light 14W → 1.7W; ember emission 0.7 → 0.15. Existing actor lights preserved. New camera framing at lid, two-shot, waiting shot and bubbling insert. Old 3-sample sheets compared at matched timestamps, **not identical-camera angles** because framing itself was the defect. 32 native Cycles samples at 240×426; actual 4 completed stills and alternate camera still reviewed. OpenImageDenoise unsupported by installed Blender build, so review-ready source explicitly disables it rather than concealing failure.
- F1 100.000s: recognizable fitted brass lid, reduced rough grain and glare, still too large with cropped actor arms behind. Physical support looks simplified.
- F89 103.667s: shot now shows hero seated on the step, elder standing, stove visible and darker, stronger clarity of her noncontact forearm approach beside lid. Hand motion actual mesh sampled, but still not convincing full cooking performance. Pot looks primitive; flattened stylized light needs further art direction. Cup not clearly visible.
- F220 109.125s: wider camera retains Krishna’s upper body and arm silhouette but held terracotta cup visually obscured behind grip. Cup actually exists, render enabled, native 0.104m × 0.104m × 0.096m, exact same hand-parented transform. Ray-cast camera candidate estimated sampled surface visibility 57.6%→62.1%, but actual alternate camera V6 still failed to communicate cup possession. Reject V6 camera, retain V5 source.
- F273 111.333s: vessel/lid clear and support less glaring; covered milk means bubbling itself not visible, background hands distracting. No boiling/steam/touch animation acceptance, no hidden collision claimed.
- Existing unresolved hair touch (prior local blouse clashes), literal right wrist tightening (ring overlaps), authentic facial acting and acoustic Telugu lip-sync, original sound mix, final subtitles rendering and other global cloth/actor-motion checks remain RED. S3 not ready for publication or expensive 150s render before master approval.

## Implementation checkpoint

GitHub isolated `codezero/e002-scene3-seam-stove-recovery` derived from prior staging commit `0a374598690ed03f6f819f7cdb000017aa48eec6`; persisted extraction, direct FCurve edits, failed/intermediate evidence and frame-10 correction. ReviewReady V5 source remains the preferred partial native checkpoint. No main/Freebuff/Astra branch modified.
