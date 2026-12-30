# ARKIES | Freebuff reusable location candidates

**6 actual editable 3D environment candidates · 12 actual low-resolution renders · 0 approved.**
Branch: `freebuff/locations-v2` (candidate branch only, based on `freebuff/locations` commit `79ae5124`; production `main` and locked characters untouched).

These are actor-free, reusable canonical locations from the existing ARKIES place-sheet / story
registry. They prioritise **Tejaswi Peetham (the Academy)** and its training grounds, then two later
canonical realms evidenced in the screenplay. Every location was verified against
`tools/preproduction/place_sheets/generated/Place_Sheet_Index.csv`, `WORLD_BIBLE.json`,
`story/sources/world.md` and the integer-30fps original screenplays `story/original/episode_XXX.json`
before any geometry was written.

## Revision V3 (2026-12-30) - `desert_of_echoes` (Code_Zero V2 independent review, second pass)

Desert of Echoes revised to match the Water Stairs V3 pass. Water Stairs V3 unchanged.

- Radial ripple surface: oasis kund water now uses concentric full-ring radial ripple surfaces (thin) instead of scattered arcs; animated ripple rings added.
- Foliage: smoother, grounded acacia and palm canopies (16x8 ellipsoids, lower jitter, more/smaller clumps); canopy moved to a Foliage collection (no ink lines); trees grounded 0.25 m into terrain.
- Varied stone texture: route slabs alternate sandstone/sandstone_l/sandstone_d; shrine and kund steps alternate tones; gold central inlay strip on shrine and kund steps for a clear route.
- Motion: 70 animation tracks in .blend and GLB (oasis ripple pulse, palm and acacia sway, water surface bob, lotus pad bob) over 73 frames @ 24 fps; scene frame range 1-73.
- Checks: 73-frame transform/physical check (all finite, physical OK, ripple scale 0.82-1.18, canopy min z 1.06 m); GLB reload 237 meshes / 99,999 verts / 163,070 tris / 70 animations via three.js GLTFLoader; before/after hero renders captured.
- Ink line width reduced from 1.12 to 0.92 px.

## Revision V3 (2026-12-30) - `tejaswi_water_stairs` only (Code_Zero V2 independent review)

Water Stairs revised per Code_Zero independent review (comment 8227920276). Desert of Echoes unchanged (later pass).

- Radial ripple surface: scattered broken arcs replaced with concentric full-ring radial ripple surfaces (thin, unobtrusive) on the tank water and near the ghat steps.
- Foliage: smoother, finer canopy clumps (16x8 ellipsoids, lower jitter, more clumps at smaller radius); aerial roots thinned and moved to a non-ink collection; canopy moved to a Foliage collection (no ink lines) to remove tangled black canopy lines; trees grounded 0.25 m into terrain.
- Varied stone texture: terrace tiles now alternate marble/marble_warm/marble_shade; ghat steps retain marble/marble_warm/marble_shade.
- Clear stair route: thin gold central inlay strip on each main ghat tread.
- Motion: 62 animation tracks in the .blend and GLB (water ripple pulse, foliage sway on 13 trees, water surface bob, lotus pad bob) over 73 frames @ 24 fps; scene frame range 1-73.
- Checks: 73-frame transform/physical check (all finite, physical OK, ripple scale 0.8-1.2, canopy min z 5.4 m); GLB reload 448 meshes / 210299 verts / 315885 tris / 62 animations via three.js GLTFLoader; before/after hero renders captured.
- Ink line width reduced from 1.10 to 0.90 px.

## Revision V2 (2026-12-30) - `tejaswi_water_stairs` and `desert_of_echoes`

Only these two candidates were rebuilt in V2. The other four locations, `source/arkies_cel.py` and the
village/other-agent sets are unchanged. New shared helpers live in `source/location_v2.py` (continuous
terrain grids, stratified rock, organic banyan/neem/acacia/palm trees, carved walls, jali, chhatri,
dravida vimana, pillared hall, torana, deepam pillar, water ripples, lotus, birds and clouds).

- **Tejaswi water stairs (E037_S2, well reuse hint E047_S1):** continuous terrain with tank basin, garden
  and hill backdrop (no flat horizon); pushkarini tank and 11-step ghat with cheek balustrades and side
  flights; carved quay walls with block coursing, pilasters, jali niches and coping; far-bank carved wall,
  far ghat, pillared pavilion, chhatri and marble temple shikhara; pulley well with tiled shelter, brass
  pot, rope and baskets; deepam pillars, brass lamps, pots, tulsi planter, banyan, neem and palm trees,
  lotus, reeds, ripples and reflections; rear torana gateway, boundary wall, paved path and service houses;
  academy wing with verandah, jali windows, doors, roof chhatris and flag; ridge bands, cloud banks and
  birds for depth. Morning key with cool fill and water bounce.
- **Desert of Echoes (E072_S1, ridge-shrine dressing for E074_S1):** continuous dune height-field with a
  winding wind-cut route to the ridge; six stratified, fluted stone-ear monoliths with carved concha
  scrolls; enlarged half-buried sage colossus with topknot, naga hood, tripundra, long-lobed ears, raised
  palm and sand drift; ruined torana gateway with broken pillars, fallen lintel and rubble; oasis kund
  (stepped tank) with palms, reeds, lotus and pots; ridge shrine with stepped sandstone platform, stair,
  sandstone dravida vimana, parapets, deepam pillars, lamps, flags, garland and floor rangoli; Vishuddha
  slab stele with sixteen-petal lotus, white triangle and glowing bindu on the shrine approach; acacias,
  shrubs, tussocks, boulders and cairns along the route; stratified mesas, three ridge bands, dawn clouds
  and birds. Low dawn key with cool fill and sand bounce.
- **Checks run on V2:** both rebuilt with Blender 4.2.3 LTS at 960x540 hero / 800x450 alt, 16 samples,
  GLB exported, before/after visual review of both cameras, `.blend` reopened headlessly, GLB parsed with
  three.js GLTFLoader 0.170.0 under Node, per-file SHA-256 recomputed by `finalize_manifest.py`, and
  `renders/CONTACT_SHEET.jpg` regenerated from the new hero renders.
- **Remaining V2 limits:** both stay `CANDIDATE_UNAPPROVED`; the GLB was not viewed in a real browser
  (no Chromium in the sandbox); far cloud banks and ridge bands use flat backdrop cards; smoke/fire and
  cloth are static geometry; no character, collision, animation or E074 dawn-glow state pass is included.

## What is in this branch

| ID | Canonical location | Primary evidence | Files |
| --- | --- | --- | --- |
| `tejaswi_academy_court` | Academy courtyard · dawn (E038_S1; layout family also used by E046_S1 night) | E038_S1 "Dawn service yard; Dronavarma checks clean jars…" | [hero](renders/tejaswi_academy_court_hero.png) · [alt](renders/tejaswi_academy_court_alt.png) · [.blend](assets/tejaswi_academy_court/tejaswi_academy_court.blend) · [.glb](assets/tejaswi_academy_court/tejaswi_academy_court.glb) |
| `tejaswi_gong_hall` | Academy gong hall · morning (E039_S1) + Gong platform (E039_S2) | E039_S1 "WS gong hall; clerk posts rank board… strikes spiritual gong" | [hero](renders/tejaswi_gong_hall_hero.png) · [alt](renders/tejaswi_gong_hall_alt.png) · [.blend](assets/tejaswi_gong_hall/tejaswi_gong_hall.blend) · [.glb](assets/tejaswi_gong_hall/tejaswi_gong_hall.glb) |
| `tejaswi_water_stairs` | Water stairs (E037_S2; pulley well on terrace as reuse hint for E047_S1 Academy well · dawn) | E037_S2 "Krishna balances two full earthen pots as he climbs…" | [hero](renders/tejaswi_water_stairs_hero.png) · [alt](renders/tejaswi_water_stairs_alt.png) · [.blend](assets/tejaswi_water_stairs/tejaswi_water_stairs.blend) · [.glb](assets/tejaswi_water_stairs/tejaswi_water_stairs.glb) |
| `tejaswi_practice_court` | Practice ring · afternoon (E041_S1, E042_S1); pillared shed cut for Training doorway (E038_S2); archery butts as optional dressing for Archery ground · afternoon (E027_S1, separate occurrence) | E041_S1 "Arena students spar; Karthik calls Krishna from water table…" | [hero](renders/tejaswi_practice_court_hero.png) · [alt](renders/tejaswi_practice_court_alt.png) · [.blend](assets/tejaswi_practice_court/tejaswi_practice_court.blend) · [.glb](assets/tejaswi_practice_court/tejaswi_practice_court.glb) |
| `desert_of_echoes` | Desert of Echoes · morning (E072_S1; small ridge shrine as dressing for Desert shrine · dawn, E074_S1) | E072_S1 "wide stone ears… carved stone ears emerge from sand" | [hero](renders/desert_of_echoes_hero.png) · [alt](renders/desert_of_echoes_alt.png) · [.blend](assets/desert_of_echoes/desert_of_echoes.blend) · [.glb](assets/desert_of_echoes/desert_of_echoes.glb) |
| `sahasrara_lotus_court` | Sahasrāra lotus court · visionary light (E095_S1) + Lotus stairs (E094_S2) + Summit platform (E094_S3) | E095_S1 "Each petal projects a possible version of Krishna…"; E094_S3 "a vast lotus opens above the mountain" | [hero](renders/sahasrara_lotus_court_hero.png) · [alt](renders/sahasrara_lotus_court_alt.png) · [.blend](assets/sahasrara_lotus_court/sahasrara_lotus_court.blend) · [.glb](assets/sahasrara_lotus_court/sahasrara_lotus_court.glb) |

A combined overview sheet is at [renders/CONTACT_SHEET.jpg](renders/CONTACT_SHEET.jpg) (hero views).
Exact scene IDs, verbatim quotes, world-sheet references, limitations and SHA-256 hashes are in
[qa/MANIFEST.json](qa/MANIFEST.json) and the per-location `qa/<id>_qa.json` files.

## Not duplicated / not touched

- **No Episode 2 courtyard / kitchen / S2-E002 shrine-interior route or Episode 2 village route** is
  built here; those remain with the agents that own them.
- The existing looked-dev branches `codezero/cinematic-place-lookdev-20261227`,
  `codezero/place-render-catalog-20261227` and `codezero/place-sheet-preflight` were used as
  reference sources. Their 70 draft families include rough `academy_court`, `academy_gate`, `gong`,
  `ring`, `desert` and `lotus_court` blockouts. This branch **revises** those canonical families
  into richer, separately named candidates (`tejaswi_*`, `desert_of_echoes`, `sahasrara_lotus_court`)
  rather than copying or overwriting the old drafts. E001–E003 village/temple families are not rebuilt.
- Production `main`, locked characters, rigs, animations and the private bridge PR files are not modified.

## Scale, architecture and style

- Units are metres (Blender Z-up; GLB exported Y-up). Hedges: human-sized doorways ≈ 2.7–2.9 m,
  steps ≈ 0.23–0.26 m rise, carved pillars 3.8–5.5 m, courtyard ≈ 30 × 21 m. These are inferred
  proportions for staging, **not a survey and not a shot-matched camera solve**.
- Period-specific Telugu / Deccan vocabulary: white marble adhishthana and stepped vimana with gold
  kalash, carved pillars with lotus base, bands, brackets and square plinth, terracotta tiled roofs
  and chajjas, teak double doors with brass studs, toranas with marigold garlands, brass deepams,
  kalash / gargara water pots, kolam/muggu floor patterns, ghat steps and pushkarini tank, pillared
  training shed, painted archery butts, sand-textured stone ears and a lotus-petal summit.
- Cinematic cel look: a Toon BSDF palette (indigo, turmeric, vermilion, leaf green, terracotta, ochre,
  plus white / saffron / bronze for the Academy) with Freestyle ink lines and a Standard view
  transform. It is an interpretation of the world sheet's hand-painted Indian-miniature direction and
  the Sunforge cel renderer, not a pixel match.
- The **`.blend`** keeps the cel materials and Freestyle setup. The **`.glb`** is exported with
  Principled PBR approximations of the same palette for Three.js review (Toon BSDF does not survive
  glTF export). No textures, so both files are self-contained.

## Tools and reproduction (free tier only)

Built with the official Blender 4.2.3 LTS Linux release (downloaded from download.blender.org), CPU
Cycles, OpenImageDenoise and Freestyle. No paid API, cloud asset service or external upload was used.
The extras used to run Blender in the sandbox (X11 runtime libraries) are fetched from the standard
Ubuntu archive, not committed here.

```bash
# from this folder, with Blender 4.2 LTS on PATH:
blender -b -t 4 --python source/build_locations.py -- tejaswi_academy_court --samples 14
blender -b -t 4 --python source/build_locations.py -- all --samples 14
python3 source/finalize_manifest.py
```

Options: `--res 960x540`, `--alt-res 800x450`, `--samples 14`, `--no-render`, `--no-glb`, `--no-alt`.
The generated renders in this branch were produced with 14 samples (8 for the 800×450 alt views).

Files in `source/`:

| File | Purpose |
| --- | --- |
| `arkies_cel.py` | palette, Toon/PBR materials, geometry primitives, Indian architectural vocabulary, trees, lights, camera, Freestyle/Cycles setup |
| `scene_academy_court.py` | Academy courtyard & service yard |
| `scene_gong_hall.py` | Academy gong hall & gong platform |
| `scene_water_stairs.py` | Water stairs ghat tank + terrace pulley well |
| `scene_practice_court.py` | Practice ring, training shed, staff rack, water table, archery butts |
| `scene_desert.py` | Desert of Echoes stone ears, buried sage, ruins, ridge shrine |
| `scene_sahasrara.py` | Petal stairs, sumeru lotus court, overhead lotus |
| `build_locations.py` | build driver: scene → stats → save .blend → render hero/alt → export .glb → QA JSON |
| `location_registry.json` | canonical names, occurrences, verbatim evidence, limitations |
| `finalize_manifest.py` | re-hashes files, checks PNG/GLB magic, writes `qa/MANIFEST.json` |
| `viewer.html` | optional Three.js (r170) GLB review page — serve this folder over HTTP and open `source/viewer.html` |

## QA actually performed

- 12/12 PNG renders exist and were opened and looked at individually; the 6 hero views were reviewed
  twice after corrections. Observations from those actual views drove these fixes:
  - Academy courtyard: sun azimuth was behind the hall (facade in shade) → key moved to front-left,
    elevation raised; paving base covered the marble tiles → base lowered; trees shrunk/moved back;
    gateway-blocked second camera replaced by a courtyard diagonal view.
  - Gong hall: fixed two mallet-generation type errors; side camera moved to avoid a large foreground lamp.
  - Water stairs: terrain plane originally covered the tank water; near-facing cameras could not see the
    descending steps past the terrace edge → terrain lowered and both cameras re-posed (one over the
    opposite bank looking back at the ghat, one low along the tank).
  - Practice court: gateway pillar and garland blocked both cameras → both moved inside the courtyard.
  - Desert: ears simplified to pointed helix + lobe; forehead curls reduced; drifting sand lowered.
  - Sahasrāra: foreground rock spur removed from the view; procedural type errors fixed.
- `finalize_manifest.py` verifies every listed file, its size and SHA-256, PNG signatures/dimensions and
  the GLB `glTF` magic. The 6 `.blend` files are reopened headlessly in Blender to confirm object counts.
- These are technical and visual-review checks of draft candidates only. **Not checked:** character
  integration, cloth/rig collision, animation, crowd capacity, final HD frames, exact scale survey,
  or artistic approval.

## Honest limits

- Status is `CANDIDATE_UNAPPROVED` for all six. They are stylised draft designs, not final production art
  and not a physical-set lock.
- Canonical occurrences are **not merged**. Where one asset can serve several occurrences, the registry
  lists which occurrence is primary and which are separate occurrences/families for reuse only after
  art-direction confirmation.
- Rank-board, papers, banners and petal "symbols" are abstract geometry — no legible Telugu or
  character-specific vision imagery is included.
- E046_S1 night courtyard, E047_S1 poison-in-well state, E074_S1 desert shrine weather, and E094/E095
  lotus opening animation and vision figures need separate passes; only static reusable environments
  are delivered here.
- Water, clouds, foliage and stone are cel-simplified geometry, not simulations.
