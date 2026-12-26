# ARKIES direction skills — source-grounded scene profiles (v1)

**Status: offline direction selection and validation only.** No character/cloth/rig/renderer edits, no new scene render, no episode release. The latest Ammamma character sheet remains unapproved. The independent saree reconstruction is separate.

The reference screenshots demonstrate ten rendering techniques on one castle. They are a useful vocabulary, not ten mandatory effects for every shot. A reusable ARKIES skill combines **story intention + physical place + actor action + camera + lighting + surface + effects + inspection gate**. Judge the real shot at normal speed, freeze for contact checks, and compare native pictures at identical camera angles.

## Entry points

From the repository root (Python 3 standard library; no pip, AI API, GPU or network):

```sh
python tools/direction/selector.py --summary
python tools/direction/selector.py --shot 5
python tools/direction/selector.py --shot 35
python tools/direction/selector.py --scene water_generic --intent establish
PYTHONDONTWRITEBYTECODE=1 python tools/direction/test_selector.py
```

- **`production/direction/skill_library.json`**: twenty skill records; source evidence, classification, actual scope, relative cost, visual acceptance tests, six scene profiles and thirteen shot-intent profiles. Source evidence is text-level verification against the checked-out native source, not visual acceptance.
- **`production/direction/E002_recipes.json`**: all 35 real cuts, exact 48Hz authored ranges and story beat IDs, scene profile, emotional purpose, specialist additions and identified blockers. No changes to story, timings, voice, character or camera data. 
- **`tools/direction/selector.py`**: validates capability files and selects reusable skills; emits scene-specific decisions and existing camera settings to stdout. It refuses missing/stale cut coverage, irrelevant effects, unknown skills and prohibited authorization. Frame conversion is the same absolute ceiling rule as native render script.
- **`tools/direction/test_selector.py`**: regression for selection, source evidence, full coverage, stale input, missing shots and forbidden effect/full-render attempts.

This does not directly enact material/lighting switches in Blender. For a future renderer integration, use the plan as an explicit approved shot card; implement only an actual missing capability where the evidence requires it, render a small matching native diagnostic, then validate. Existing scene assets/lights remain consistent across camera cuts; a recipe not prioritizing foliage or wall detail does not remove those assets. No visual quality, animation performance, collision-free motion or effect result is claimed by this planner.

## Source-backed technique distinctions

| Reference keyword | Native E002 implementation / scope |
|---|---|
| Noise displacement | Actual 6mm plaster-only modifier; never contact geometry (`tools/e002/cinematic_look.py`). |
| Procedural modeling | Veranda/doors/vessels/pottery geometry and lived-in sets (`lived_in_sets.py`, `render_set.py`). |
| Instanced foliage | Linked tree/plant meshes; prioritize establishing courtyard, preserve set continuity thereafter. |
| PBR materials | Principled roughness + real light and controlled two-tone actor shading (`master_cinema_materials.py`). |
| Shadow mapping | Native physical lighting/shadows in Blender; not a literal new shadow-map system. |
| Water shader | Not needed. Actual opaque milk cup/pour uses physical geometry (`master_prop_constraints.py`); future water context profile remains an implementation/review request. |
| Volumetric light | Partial: native localized pot steam in cut 24; no blanket volumetric-light shafts or mist, cycles volume bounce 0. |
| Sky lighting | Stable sun/sky/doorway fills; actual scene presets. |
| Particle systems | Not selected anywhere in E002; interactive WebGL code does not prove native Blender support. |
| Bloom + color grading | AgX filmic tone mapping; actual compositor glow only cut 35, tied to concealed knot pulse. Prior WebGL bloom values are reported but not used to assert native effect activation. |

Additional ARKIES-specific specialist skills: procedural camera staging, hand contact, accurate liquid interaction, cloth continuity, body balance, portrait evidence, Telugu performance/lip sync, subtitle/audio. Lip sync is estimated text phonemes with acoustic boundary assistance, not verified forced alignment. A skill with existing code can still fail visible inspection.

## Three actual scene profile examples

| Actual story/location | Direction decision | Evidence to inspect |
|---|---|---|
| S1 courtyard, midday, return and care | Wide geography + lived-in stone veranda and foliage; warm light with cool sky bounce, matte cotton and skin; transition into dialogue and physical action. | Krishna clearly sits on real step; churn release; buttermilk spout/cup contact; correct thread side. |
| S2 covered courtyard, memory | Soft side-window key, muted diya practical, controlled close-ups and genuine portrait insert. | Eye direction from portrait to hand; portrait contact and hinge; cup owner change; stable cloth. |
| S3 kitchen doorway, dusk | Warm hearth and cooler doorway; subtle real steam on pot insert; reserve tiny thread bloom for final reveal only. | Read trembling lid; hidden tears, hair touch/release, clear dialogue, genuine right wrist final pulse. |

Example shot cards produced by the command: cut 1 courtyard geography and churn release; cut 5 pour around 17.6–18.8s; cut 13 father portrait insert; cut 24 localized kitchen steam; cut 35 restrained thread reveal near 148.65s. General action/outdoor/water profiles exist for later episodes, but are starting points requiring scene-specific screenplay and approved evidence. No unsupported future water shader or particle system is falsely claimed as native E002 output.

## Approval and resource boundaries

1. Static Ammamma character sheet first, 270×480 per native still; inspect front/¾/side/back. Approval is not implicit from connected geometry or a collision count.
2. Only after actual sheet approval: targeted low-resolution motion diagnostic (≤8s, 24fps) for drape, hands, contact and expressions; stage validation before further shots.
3. After motion approval, assemble native A–D diagnostic evidence, then a 20-second 360×640 cinematic benchmark; verify actual decoded video independently. Keep before/after identical camera comparisons.
4. User approves benchmark and supplies corrected original D03 voice cue (established right wrist vs current left-wrist dialogue). Then and only then full native 1080×1920, 24fps, 3,600 frames. Original 17 voices and subtitles preserved; no extra music. Do not confuse a generated file with visual approval.
5. Preview and final QA: zero visible disconnected geometry, clipping, hand/prop penetration, floating objects, sliding feet, identity swaps, broken subtitles or missing frames. Check original waveform sync, every cut and continuity. Relative complexity units are an ordering aid, not wall-clock or memory estimates. Reuse actual cached assets and unaffected verified footage only when source keys match; no expensive render now.

Initial observed regression from exact source tree: 20 capabilities / 35 cuts / 3,600 native frames / 17 cues / 150s; steam only cut 24, glow only cut 35; water/particles excluded. Multiple different skill combinations and explicit negative cases passed. No native visual render was attempted by this direction-only change.

Base source: `e147ec368cb83f2f5a6abfdebb028e27af58c9a2`. Separate branch; main remains untouched.
