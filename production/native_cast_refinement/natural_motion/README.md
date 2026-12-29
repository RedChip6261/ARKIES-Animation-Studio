# Natural motion reference audit — 2026-12-29

User-supplied Google Drive Examples: a 20 s 1440×810/30 fps gallery UI demonstration, and a 45 s 1920×1080/30 fps nine-shot C++ film. Both decoded and inspected visually across the clips. Public source repo petergpt/cpp-3d-styles, films/sora-in-cpp. No footage, soundtrack or protected visual assets reused.

Verified actual source:
- tokyo-wide/performance.hpp: timed heel contacts, nonuniform stride phase, camera/head keys, eased contact timing.
- tokyo-wide/wardrobe.hpp: foot roll and ground clearance; two-link knee from actual hip/ankle; skirt responds to knee envelope; delayed hem motion; edge and layered seam paths.
- tokyo/drape.hpp: 10×24 modal cloth, waist ring sewn, radial/vertical/lateral spring motion, damped velocity, 107-step fixed 64 Hz preroll, frame-range deterministic. This is procedural cloth, not full collision-certified physics.
- treadmill/strides.h: separate ankle forward travel, foot pitch and sole clearance control curves, then hip/knee solve.
- candle/paw.hpp: individual finger timing, wrist pronation, tapered phalanges and smooth articulation.
- mammoths/kinetics.h: support-side weight shift, damped reaction and secondary shoulder motion.

ARKIES adaptation: preserve locked Krishna/Shiva source. Use cast-specific foot-contact event timing, real two-link IK, direction-dependent pelvis weight transfer, independent hand/finger curves, pinned waist garment dynamics with own 120 Hz preroll, actual evaluated body/knee envelope then existing collision projection/contact gate. Preserve exact materials; don't copy any shot, actor, original key times, visual assets or music. Render short actual native movement tests before production. The standalone C++ prototype (modal_drape.cpp) is original with original constants/test gait, and passed 120 synthetic frames, zero waist drift/determinism error, fixed leg bone lengths within 2.8e-16 m, 25 mm peak hem displacement. It is not yet integrated into native character rigs and does not prove body collision, foot planting, or artistic quality. The current native Ila motion gate still fails reaching, and the static cast is not production-approved.
