#!/usr/bin/env node
// Build the canonical, typed ARKIES artifact registry from real project sources.
//
// Inputs (authority order): story/original/episode_*.json (screenplay),
// story/episodes.json (normalised 48 Hz edit), projects/*.json (authored cuts),
// CHARACTER_BIBLE.json, WORLD_BIBLE.json, src/cast.js, src/places.js,
// src/performance.js, src/effects.js, src/quality.js, qa/cast/*.jpg.
//
// Nothing is marked complete without evidence. Unbuilt sets and unbuilt cast
// are recorded as planned/missing with the responsible agent named.
//
// Usage: node tools/registry.mjs [--write]

import fs from 'node:fs';
import path from 'node:path';
import {createHash} from 'node:crypto';
import {PLACES} from '../src/places.js';
import {FX} from '../src/effects.js';
import {MOTIONS, EXPRESSIONS, HANDS} from '../src/performance.js';
import {QUALITY_LEVELS} from '../src/quality.js';
import {characterIds, characterSpec} from '../src/cast.js';
import {buildCharacterSheets} from '../production/characters.mjs';
import {METERS_PER_UNIT, SCALE_REFERENCES, UNIT_SYSTEM, u2m, round} from '../production/units.mjs';
import {checkId, emptyAsset, validateAsset, APPROVAL, KINDS} from '../production/registry/schema.mjs';

const ROOT = path.resolve(import.meta.dirname, '..');
const OUT = path.join(ROOT, 'production/registry');
const read = (rel) => JSON.parse(fs.readFileSync(path.join(ROOT, rel), 'utf8'));
const sha = (rel) => {
  const f = path.join(ROOT, rel);
  return fs.existsSync(f) ? createHash('sha256').update(fs.readFileSync(f)).digest('hex') : null;
};
const exists = (rel) => fs.existsSync(path.join(ROOT, rel));

// Keyword map from screenplay location labels to modelled sets. A label with no
// set stays planned; it is never given a stand-in set silently.
const SET_RULES = [
  [/shakti stone|test stone|testing courtyard|testing dais|dais/i, 'courtyard'],
  [/lakshmi.?s courtyard|kitchen|doorway|veranda|bedroom|krishna.?s room|porch|threshold/i, 'home'],
  [/temple|mandapam|altar|banyan/i, 'temple'],
  [/pond|bank|canal|water|river/i, 'pond'],
  [/academy|gurukul|gong|ledger|infirmary|colonnade|service room|corridor|hall/i, 'gurukul'],
  [/training|practice|ring|archery|race|sparring|track/i, 'training'],
  [/forest|footpath|clearing|tree|roots/i, 'forest'],
  [/village|square|street|lane|market|road|path|stall|porch|boundary|outskirts|hut/i, 'village'],
  [/terrace/i, 'terrace'],
];
// Explicit per-scene overrides. These are editorial decisions, recorded here so
// they can be reviewed, not hidden in a renderer default.
const OVERRIDES = {
  E001_S1: {set: 'courtyard', subzone: 'courtyard.test_stone', note: 'Approved E001 staging: public examination at the Shakti stone.'},
  E001_S2: {set: 'courtyard', subzone: 'courtyard.boys_line', note: 'Courtyard group staging after the verdict.'},
  E001_S3: {set: 'courtyard', subzone: 'courtyard.exit_walk', note: 'Results board, dust wipe and exit walk.'},
  E002_S1: {set: 'home', subzone: 'home.courtyard', note: 'Lakshmi\'s courtyard, midday: door, water pots.'},
  E002_S2: {set: 'home', subzone: 'home.portrait_wall', note: 'Home interior wall with the portrait. Needs an authored interior subzone, not a reused exterior.'},
  E002_S3: {set: 'home', subzone: 'home.kitchen_doorway', note: 'Kitchen doorway, pot and physical wrist thread.'},
};

function mapScene(scene) {
  const o = OVERRIDES[scene.id];
  if (o) return {set: o.set, subzone: o.subzone, note: o.note, mapped: true};
  for (const [re, set] of SET_RULES) if (re.test(scene.location || '')) return {set, subzone: null, note: '', mapped: true};
  return {set: null, subzone: null, note: 'No modelled set. Needs a location design before staging.', mapped: false};
}

const add = (map, a) => {
  if (map.has(a.id)) throw Error(`Duplicate registry id ${a.id}`);
  map.set(a.id, a);
  return a;
};

export function buildBundle() {
  const bible = read('CHARACTER_BIBLE.json');
  const world = read('WORLD_BIBLE.json');
  const episodes = read('story/episodes.json');
  const staging = read('story/E001_staging.json');
  const assets = new Map();

  // --- crew / department owners -------------------------------------------
  const CREW = {
    canon: 'CanonAgent', art: 'ArtDirectorAgent', character: 'CharacterDesignAgent',
    anatomy: 'AnatomyRigAgent', world: 'WorldbuildingScaleAgent', environment: 'EnvironmentPropAgent',
    continuity: 'SceneContinuityAgent', performance: 'PerformanceAgent', direction: 'CinematicDirectorAgent',
    vfx: 'VFXAgent', light: 'LightingCompositingAgent', audio: 'TeluguVoiceAudioAgent',
    render: 'RenderPerformanceAgent', qa: 'QARegressionAgent', integration: 'BuildIntegrationAgent',
  };

  // --- characters ----------------------------------------------------------
  const renderable = bible.renderableModels || {};
  // Measured sheet heights (tools/measure_model.mjs + src/cast.js scale). When
  // the measurement file is absent the bible design target is used and marked
  // as an estimate; nothing is invented either way.
  const sheetByRig = new Map();
  try {
    for (const s of buildCharacterSheets().characters) sheetByRig.set(s.rigId, s);
  } catch { /* measurement not generated in this checkout */ }
  for (const c of bible.characters) {
    const model = renderable[c.id];
    const spec = model ? characterSpec(c.id) : null;
    const p = c.design?.proposed ?? {};
    const sheet = model ? sheetByRig.get(c.id) : null;
    const meters = sheet ? {
      height: sheet.heightM,
      width: sheet.widthM,
      depth: sheet.depthM,
      estimate: false,
      basis: `own mesh ${sheet.meshId} (${sheet.geometryHash}); ${sheet.heightBasis}`,
    } : p.statureCm ? {
      height: round(p.statureCm / 100, 3),
      width: p.shoulderSpanCm ? round(p.shoulderSpanCm / 100, 3) : null,
      depth: null,
      heads: c.design?.heads ?? null,
      estimate: true,
      basis: 'CHARACTER_BIBLE.json design target; not a measured model dimension',
    } : null;
    const status = model ? (model.status.startsWith('Approved') ? 'approved' : 'implemented')
      : (c.kind === 'named' ? 'planned' : 'missing');
    const metricsPending = model && !meters
      ? 'Wardrobe and variant exist in src/cast.js and qa/cast, but no authored stature/hand/face measurements. Owner AnatomyRigAgent.'
      : null;
    const a = add(assets, emptyAsset(`character:${c.id}`, 'character', c.name));
    Object.assign(a, {
      status,
      revision: model ? 1 : 0,
      approval: status === 'approved' ? APPROVAL.approved : APPROVAL.draft,
      meters,
      ...(metricsPending ? {metersPending: metricsPending} : {}),
      dependencies: model ? [`rig:sunforge47`, `costume:${c.id}.base`] : [],
      sources: [c.source, ...(c.design?.sources ?? [])],
      evidence: model && exists(`qa/cast/${c.id}.jpg`) ? [`qa/cast/${c.id}.jpg`] : [],
      notes: model
        ? `${c.kind}; renderable as ${c.id}. ${model.status}. Design targets: ${c.design?.heads ?? '?'} heads, proposed stature ${p.statureCm ?? '?'} cm.`
        : `${c.kind} identity only. No 3D model. Owner ${CREW.character}. Needs sheet before staging.`,
      owner: model ? CREW.anatomy : CREW.character,
      variantOf: null,
      renderable: !!model,
      renderSource: sheet ? sheet.geometryHash : null,
      scale: spec?.scale ?? null,
      sourceSheet: model?.turnaround ?? null,
    });
  }
  // Cast variants proven by src/cast.js, kept distinct from bible roles with no model.
  for (const id of characterIds) {
    add(assets, {
      ...emptyAsset(`costume:${id}.base`, 'costume', `${id} base wardrobe`),
      status: 'implemented', approval: APPROVAL.draft, revision: 1,
      dependencies: [`character:${id}`],
      sources: [`src/cast.js`],
      evidence: ['src/cast.js'],
      notes: 'Palette/wardrobe block in src/cast.js. Fit over body needs sheet review.',
      owner: CREW.art,
    });
  }

  // --- rig, expressions, hands, motions ------------------------------------
  add(assets, {
    ...emptyAsset('rig:sunforge47', 'rig', 'Sunforge 47-bone rig'),
    status: 'implemented', approval: APPROVAL.draft, revision: 1,
    dependencies: [], sources: ['src/rig.js', 'src/driver.js'], evidence: ['tools/pipeline.mjs:rigging'],
    notes: '47 bones, dual IK/FK limbs, 5-finger hands. Shared by all cast; per-character joint limits pending.',
    owner: CREW.anatomy,
  });
  for (const e of EXPRESSIONS) add(assets, {
    ...emptyAsset(`expression:${e}`, 'expression', e),
    status: 'implemented', approval: APPROVAL.draft, revision: 1,
    dependencies: ['rig:sunforge47'], sources: ['src/performance.js'], evidence: ['src/performance.js'],
    notes: 'Blend targets in src/performance.js acting table.', owner: CREW.performance,
  });
  for (const h of HANDS) add(assets, {
    ...emptyAsset(`hand:${h}`, 'handPose', h),
    status: 'implemented', approval: APPROVAL.draft, revision: 1,
    dependencies: ['rig:sunforge47'], sources: ['src/performance.js'], evidence: ['src/performance.js'],
    notes: 'Five-finger curl preset. Contact with props is validated per shot.', owner: CREW.performance,
  });
  for (const m of MOTIONS) add(assets, {
    ...emptyAsset(`motion:${m}`, 'motion', m),
    status: 'implemented', approval: APPROVAL.draft, revision: 1,
    dependencies: ['rig:sunforge47'], sources: ['src/performance.js'], evidence: ['src/performance.js', 'tools/pipeline.mjs:animation'],
    notes: 'Authored motion layer. Foot locking/contact checked per shot, not per clip.', owner: CREW.performance,
  });

  // --- locations -----------------------------------------------------------
  // Extents are the set builder's own landmark bounds, read by
  // tools/measure_places.mjs. A set with no bounds keeps a pending reason.
  const measuredSets = new Map();
  if (exists('production/world/measured-bounds.json')) {
    for (const s of read('production/world/measured-bounds.json').sets) measuredSets.set(s.id, s);
  }
  for (const place of PLACES) {
    const a = add(assets, emptyAsset(`location:${place.id}`, 'location', place.label));
    const set = measuredSets.get(place.id);
    Object.assign(a, {
      status: 'implemented', approval: APPROVAL.draft, revision: 1,
      meters: set ? {
        width: set.extent.width,
        height: set.extent.height,
        depth: set.extent.depth,
        min: set.extent.min,
        max: set.extent.max,
        landmarks: set.landmarkCount,
        estimate: false,
        basis: 'Geometry bounds from src/places.js build(), read by tools/measure_places.mjs',
      } : null,
      ...(set ? {} : {metersPending: exists('production/world/measured-bounds.json')
        ? 'Set reports no landmark bounds table, so its extent is not measured.'
        : 'Run node tools/measure_places.mjs --write to measure this set.'}),
      dependencies: [],
      sources: ['src/places.js', 'src/landscapes.js'],
      evidence: ['src/places.js', `tools/pipeline.mjs:environment`, ...(set ? ['production/world/measured-bounds.json'] : [])],
      notes: set
        ? `Authored 3D set measured in metres: ${set.extent.width} × ${set.extent.depth} m footprint, ${set.extent.height} m high, ${set.landmarkCount} landmarks. Y up.`
        : 'Authored 3D set. Metric extent pending measurement. Y up, metres via production/units.mjs.',
      owner: CREW.environment,
    });
  }
  // World bible places with no geometry stay planned.
  for (const p of world.places) {
    const id = p.id;
    if (assets.has(`location:${id}`)) continue;
    add(assets, {
      ...emptyAsset(`location:${id}`, 'location', p.name),
      status: 'planned', approval: APPROVAL.draft, revision: 0,
      dependencies: [], sources: [`WORLD_BIBLE.json places.${id}`], evidence: [],
      notes: `World bible location with no set geometry. Owner ${CREW.world}. ${p.Look ?? ''}`.trim(),
      owner: CREW.environment,
    });
  }

  // --- props referenced by canon ------------------------------------------
  const props = [
    ['shakti_stone', 'Shakti Stone (test stone)', 'courtyard', 'implemented', 'src/places.js:shakti'],
    ['register', 'Teacher\'s register', 'courtyard', 'implemented', 'src/places.js:register'],
    ['results_board', 'Village results board', 'courtyard', 'implemented', 'src/places.js:board'],
    ['shakti_pennants', 'Welcome pennants', 'courtyard', 'implemented', 'src/places.js:toran'],
    ['water_pot', 'Water jars', 'home', 'implemented', 'src/places.js:Water jars and threshold'],
    ['portrait', 'Home portrait', null, 'planned', 'story/original/episode_002.json (E002 set dressing)'],
    ['unlit_diya', 'Unlit clay diya', null, 'planned', 'WORLD_BIBLE.json artifacts; first lights Arc 5'],
    ['seal_thread', 'Black seal knot, right wrist', null, 'implemented', 'src/cast.js:sealThread'],
    ['suryakiran', 'Karthik spear Suryakiran', null, 'planned', 'CHARACTER_BIBLE.json karthik design'],
    ['gajadanta', 'Gajadanta bound weapon', null, 'planned', 'WORLD_BIBLE.json artifacts'],
    ['silent_conch', 'Silent Conch', null, 'planned', 'CHARACTER_BIBLE.json kalanemi'],
    ['cracked_bell', 'Tata\'s cracked bell', null, 'planned', 'CHARACTER_BIBLE.json tata'],
    ['chinni_cub', 'Chinni spirit cub', null, 'planned', 'CHARACTER_BIBLE.json chinni'],
  ];
  for (const [id, label, set, status, src] of props) {
    add(assets, {
      ...emptyAsset(`prop:${id}`, 'prop', label),
      status, approval: APPROVAL.draft, revision: status === 'implemented' ? 1 : 0,
      dependencies: set ? [`location:${set}`] : [],
      sources: [src], evidence: status === 'implemented' ? [src.split(':')[0]] : [],
      notes: status === 'implemented' ? 'Geometry exists in the set or cast builder. Metric size pending.' : 'No geometry. Owner EnvironmentPropAgent.',
      owner: status === 'implemented' ? CREW.environment : CREW.environment,
      meters: null,
      ...(status === 'implemented' ? {metersPending: 'Prop geometry exists; measured bounding box not captured. Owner EnvironmentPropAgent.'} : {}),
    });
  }

  // --- effects -------------------------------------------------------------
  const EFFECT_NOTES = {
    none: 'No effect. Default for acting tests.',
    agni: 'Golden Adrishya Agni: saffron-amber chakra petals, restrained core, rising sparks. Keep concealed until canon permits.',
    ember: 'Dormant ember only. Never a public reveal.',
    glimmer: 'Single faint spark under the right wrist seal, E001 exit only.',
    dust: 'Ground-contact dust. Must originate at a real foot contact.',
    rain: 'Rain plus wetness variant. Wetness is a named variant, not a seed.',
    aura: 'Cultivation aura. Realm colour from WORLD_BIBLE.',
    mandala: 'Yantra-inspired abstract geometry, only when narratively motivated.',
  };
  for (const fx of FX) add(assets, {
    ...emptyAsset(`effect:${fx}`, 'effect', fx),
    status: 'implemented',
    approval: APPROVAL.draft, revision: 1,
    dependencies: ['rig:sunforge47'],
    sources: ['src/effects.js'], evidence: ['src/effects.js', 'tools/pipeline.mjs:lighting_shaders'],
    notes: EFFECT_NOTES[fx] ?? 'Projected 2D effect layer. Depth/occlusion review required.',
    owner: CREW.vfx,
  });

  // --- voices and audio ----------------------------------------------------
  for (const c of bible.characters) {
    if (!c.voice?.id) continue;
    const takes = [];
    if (exists(`audio/voices/${c.id}.m4a`)) takes.push(`audio/voices/${c.id}.m4a`);
    add(assets, {
      ...emptyAsset(`voice:${c.id}`, 'voice', `${c.name} (${c.voice.id})`),
      status: takes.length ? 'implemented' : 'missing',
      approval: APPROVAL.draft, revision: takes.length ? 1 : 0,
      dependencies: [`character:${c.id}`],
      sources: [c.voice.source ?? 'story/sources/cast.md'].filter(Boolean),
      evidence: takes,
      notes: takes.length ? 'Voice take present. Owner must confirm it is the approved performance before final mix.'
        : `${c.speaker?.dialogueLines ?? 0} lines. No recorded take. Recording cue sheet required; never substitute another speaker.`,
      owner: CREW.audio,
      lines: c.speaker?.dialogueLines ?? 0,
    });
  }
  for (const f of ['audio/voices/E001.m4a', 'audio/voices/BENCH15.m4a', 'audio/voices/E001.json', 'audio/voices/BENCH15.json']) {
    if (!exists(f)) continue;
    const base = path.basename(f).replace(/\.(m4a|json)$/, '');
    const id = `audio:${base.toLowerCase()}`;
    if (assets.has(id)) continue;
    add(assets, {
      ...emptyAsset(id, 'audio', f),
      status: 'implemented', approval: APPROVAL.draft, revision: 1,
      dependencies: [], sources: [f], evidence: [f],
      notes: 'Existing authorised project audio. Mixed master, not isolated stems.',
      owner: CREW.audio,
    });
  }

  // --- render profiles -----------------------------------------------------
  for (const q of Object.values(QUALITY_LEVELS)) {
    add(assets, {
      ...emptyAsset(`render:L${q.level}_${q.id}`, 'renderProfile', q.label),
      status: 'implemented', approval: APPROVAL.draft, revision: 1,
      dependencies: [], sources: ['src/quality.js'], evidence: ['src/quality.js'],
      notes: `${q.width}x${q.height} @ ${q.fps} fps, internal ${q.internalWidth}x${q.internalHeight}, CRF ${q.crf}.`,
      owner: CREW.render,
      profile: q,
    });
  }

  // --- scenes, shots, cues, episodes --------------------------------------
  const stagingMap = new Map(staging.shots.map((s) => [s.shot, s]));
  const speakers = bible.speakerMap;
  const episodeEntries = [];
  let sceneCount = 0, shotCount = 0, cueCount = 0;
  for (const ep of episodes) {
    if (!ep.number) continue;
    const e = add(assets, emptyAsset(`episode:${ep.id}`, 'episode', `${ep.id} ${ep.title}`));
    Object.assign(e, {
      status: ep.id === 'E001' ? 'implemented' : 'planned',
      approval: APPROVAL.draft, revision: 1,
      sources: [ep.source], evidence: ep.id === 'E001' ? ['projects/E001.json'] : [],
      notes: `${ep.scenes?.length ?? 0} scenes, ${ep.frames} frames at ${ep.fps} Hz, ${ep.duration}s. Arc ${ep.arc} ${ep.arc_title}.`,
      owner: CREW.canon,
    });
    episodeEntries.push(ep.id);
    for (const scene of ep.scenes) {
      sceneCount++;
      const map = mapScene(scene);
      const sid = `scene:${scene.id}`;
      const s = add(assets, emptyAsset(sid, 'scene', `${scene.id} ${scene.location}`));
      const setDep = map.set ? `location:${map.set}` : null;
      Object.assign(s, {
        status: scene.id.startsWith('E001') ? 'implemented' : 'planned',
        approval: APPROVAL.draft, revision: 1,
        meters: null,
        dependencies: setDep ? [setDep] : [],
        sources: [ep.source], evidence: scene.id.startsWith('E001') ? ['projects/E001.json'] : [],
        notes: `${scene.location}. Set ${map.set ?? 'NONE'}. ${map.note}`.trim(),
        owner: CREW.continuity,
        scriptLocation: scene.location,
        set: map.set,
        subzone: map.subzone,
        startFrame48: scene.start,
        endFrame48: scene.end,
      });
      for (const shot of scene.shots ?? []) {
        shotCount++;
        const allow = stagingMap.get(shot.id);
        const castIds = new Set();
        for (const d of shot.dialogue ?? []) {
          const id = speakers[d.speaker_te];
          if (id && assets.has(`character:${id}`)) castIds.add(`character:${id}`);
        }
        for (const id of allow?.allowed ?? []) if (assets.has(`character:${id}`)) castIds.add(`character:${id}`);
        const deps = [...(setDep ? [setDep] : []), ...castIds];
        const sh = add(assets, emptyAsset(`shot:${shot.id}`, 'shot', shot.id));
        Object.assign(sh, {
          status: shot.id.startsWith('E001') ? 'implemented' : 'planned',
          approval: APPROVAL.draft, revision: 1,
          dependencies: [...new Set(deps)],
          sources: [ep.source], evidence: shot.id.startsWith('E001') ? ['projects/E001.json'] : [],
          notes: `${shot.beat ?? ''} ${shot.action ?? ''}`.trim().slice(0, 500),
          owner: CREW.direction,
          scene: sid,
          startFrame30: shot.start_frame,
          endFrame30: shot.end_frame,
          allowlist: allow?.allowed ?? null,
          voiceOnly: allow?.voiceOnly ?? [],
        });
        (shot.dialogue ?? []).forEach((d, i) => {
          cueCount++;
          const cue = add(assets, emptyAsset(`audio:cue:${shot.id}_D${i + 1}`, 'audio', `${shot.id} D${i + 1}`));
          Object.assign(cue, {
            status: 'missing', approval: APPROVAL.draft, revision: 0,
            dependencies: [`shot:${shot.id}`, ...(speakers[d.speaker_te] ? [`character:${speakers[d.speaker_te]}`] : [])],
            sources: [ep.source], evidence: [],
            notes: `${d.speaker_te}: ${d.text_te}`,
            owner: CREW.audio,
            speaker: speakers[d.speaker_te] ?? null,
            text_te: d.text_te,
            startFrame30: d.start_frame,
            endFrame30: d.end_frame,
            timingEstimated: true,
          });
        });
      }
    }
  }

  // --- authored cuts -------------------------------------------------------
  let cuts = 0;
  for (const file of fs.readdirSync(path.join(ROOT, 'projects')).filter((f) => f.endsWith('.json'))) {
    const proj = read(`projects/${file}`);
    const epId = proj.id;
    proj.cuts.forEach((cut, i) => {
      cuts++;
      const id = `cut:${epId}:${String(i + 1).padStart(4, '0')}`;
      const deps = new Set();
      if (assets.has(`location:${cut.environment}`)) deps.add(`location:${cut.environment}`);
      if (assets.has(`effect:${cut.fx}`)) deps.add(`effect:${cut.fx}`);
      for (const actor of cut.actors ?? []) {
        if (assets.has(`character:${actor.id}`)) deps.add(`character:${actor.id}`);
        if (assets.has(`motion:${actor.motion}`)) deps.add(`motion:${actor.motion}`);
        if (assets.has(`expression:${actor.expression}`)) deps.add(`expression:${actor.expression}`);
      }
      const a = add(assets, emptyAsset(id, 'cut', cut.label ?? `${epId} cut ${i + 1}`));
      Object.assign(a, {
        status: 'implemented', approval: APPROVAL.draft, revision: 1,
        dependencies: [...deps],
        sources: [`projects/${file}`], evidence: [`projects/${file}`],
        notes: `${cut.start}-${cut.end} @48 Hz (${((cut.end - cut.start) / 48).toFixed(2)}s). Env ${cut.environment}. ${cut.actors?.length ?? 0} actors.`,
        owner: CREW.direction,
        episode: assets.has(`episode:${epId}`) ? `episode:${epId}` : null,
        startFrame48: cut.start,
        endFrame48: cut.end,
        environment: cut.environment,
        cast: (cut.actors ?? []).map((x) => x.id),
        effect: cut.fx,
        cameraMode: cut.camera?.mode ?? null,
      });
    });
  }

  // --- validate ------------------------------------------------------------
  const known = new Set(assets.keys());
  const errors = [];
  const byId = {};
  for (const a of [...assets.values()].sort((x, y) => x.id.localeCompare(y.id))) {
    const e = validateAsset(a, known);
    if (e.length) errors.push(...e);
    byId[a.id] = a;
  }

  const counts = {};
  for (const kind of KINDS) counts[kind] = {total: 0, byStatus: {}};
  for (const a of assets.values()) {
    const c = counts[a.kind];
    if (!c) continue;
    c.total++;
    c.byStatus[a.status] = (c.byStatus[a.status] ?? 0) + 1;
  }

  const canon = {
    episodes: episodeEntries.length,
    scenes: sceneCount,
    shots: shotCount,
    cues: cueCount,
    cuts,
    characters: bible.characters.length,
    charactersWithModel: characterIds.length,
    modelledLocations: PLACES.length,
  };

  const bundle = {
    format: 'arkies-registry/1',
    series: 'అదృశ్య అగ్ని · Adrishya Agni',
    generatedFrom: 'tools/registry.mjs',
    units: UNIT_SYSTEM,
    metersPerUnit: round(METERS_PER_UNIT, 8),
    scaleReferences: SCALE_REFERENCES,
    canon,
    counts,
    errors,
    crew: CREW,
    assets: byId,
  };
  bundle.digest = createHash('sha256').update(JSON.stringify(byId)).digest('hex');

  const report = {
    format: 'arkies-registry-report/1',
    digest: bundle.digest,
    canon,
    counts,
    errors,
    honestlyIncomplete: {
      scenesWithoutSet: [...assets.values()].filter((a) => a.kind === 'scene' && !a.set).map((a) => a.id),
      charactersWithoutModel: [...assets.values()].filter((a) => a.kind === 'character' && !a.renderable).map((a) => a.id),
      cuesMissingAudio: [...assets.values()].filter((a) => a.kind === 'audio' && a.id.includes(':cue:')).length,
      locationsMetersPending: [...assets.values()].filter((a) => a.kind === 'location' && a.metersPending).map((a) => a.id),
    },
    owners: CREW,
  };
  return {bundle, report};
}

function sheetHtml(bundle) {
  const json = JSON.stringify(bundle).replace(/</g, '\\u003c');
  return `<!doctype html>
<html lang="en"><head><meta charset="utf-8"/>
<meta name="viewport" content="width=device-width,initial-scale=1"/>
<title>ARKIES asset registry</title>
<style>
 :root{--bg:#14110f;--panel:#1e1a17;--ink:#f2e7d5;--dim:#b9a992;--line:#3a322b;--ok:#7fbf7f;--warn:#e0b35a;--bad:#d4705a;--accent:#e7ad55}
 body{margin:0;background:var(--bg);color:var(--ink);font:14px/1.45 system-ui,Segoe UI,sans-serif}
 header{padding:16px 20px;border-bottom:1px solid var(--line);position:sticky;top:0;background:#14110fee;backdrop-filter:blur(6px);z-index:2}
 h1{margin:0 0 6px;font-size:18px;letter-spacing:.02em}
 .sub{color:var(--dim);font-size:12px}
 .bar{display:flex;gap:8px;flex-wrap:wrap;margin-top:10px}
 input,select,button{background:var(--panel);color:var(--ink);border:1px solid var(--line);border-radius:6px;padding:6px 9px;font:inherit}
 main{display:grid;grid-template-columns:minmax(280px,380px) 1fr;gap:0;min-height:calc(100vh - 120px)}
 #list{border-right:1px solid var(--line);overflow:auto;max-height:calc(100vh - 120px)}
 .row{padding:8px 14px;border-bottom:1px solid #2a241f;cursor:pointer}
 .row:hover{background:#231e1a}.row.sel{background:#2c241c}
 .id{font-family:ui-monospace,monospace;font-size:12px;color:var(--dim)}
 .name{font-size:13px}
 .pill{display:inline-block;padding:1px 7px;border-radius:999px;font-size:11px;margin-left:6px;border:1px solid var(--line)}
 .implemented,.validated{color:var(--warn)}.approved{color:var(--ok)}.missing,.blocked{color:var(--bad)}.planned{color:var(--dim)}
 #detail{padding:18px 22px;overflow:auto;max-height:calc(100vh - 120px)}
 dt{color:var(--dim);font-size:11px;text-transform:uppercase;letter-spacing:.08em;margin-top:12px}
 dd{margin:2px 0 0;white-space:pre-wrap}
 code{font-family:ui-monospace,monospace;color:#f0c987}
 .warn{color:var(--warn)}.foot{padding:10px 20px;border-top:1px solid var(--line);color:var(--dim);font-size:11px}
 @media (max-width:760px){main{grid-template-columns:1fr}#list{max-height:38vh;border-right:0;border-bottom:1px solid var(--line)}}
</style></head><body>
<header>
 <h1>ARKIES · అదృశ్య అగ్ని — canonical asset registry</h1>
 <div class="sub">1 m = ${bundle.metersPerUnit ? (1 / bundle.metersPerUnit).toFixed(2) : '?'} pattern units · digest <code>${bundle.digest.slice(0, 16)}</code> · ${Object.keys(bundle.assets).length} assets · ${bundle.errors.length} schema errors</div>
 <div class="bar">
  <input id="q" placeholder="search id, label, note" size="28"/>
  <select id="kind"><option value="">all kinds</option></select>
  <select id="status"><option value="">all states</option></select>
  <button id="clear">reset</button>
 </div>
</header>
<main><div id="list"></div><div id="detail"><p class="sub">Select an asset.</p></div></main>
<div class="foot">Generated by <code>npm run registry</code>. Status vocabulary: missing · planned · implemented · validated · approved · blocked. Only evidence advances a state.</div>
<script type="application/json" id="data">${json}</script>
<script>
const data=JSON.parse(document.getElementById('data').textContent);
const assets=Object.values(data.assets).sort((a,b)=>a.id.localeCompare(b.id));
const list=document.getElementById('list'),detail=document.getElementById('detail');
const q=document.getElementById('q'),kind=document.getElementById('kind'),status=document.getElementById('status');
for(const k of [...new Set(assets.map(a=>a.kind))].sort()) kind.insertAdjacentHTML('beforeend','<option>'+k+'</option>');
for(const s of ['missing','planned','implemented','validated','approved','blocked']) status.insertAdjacentHTML('beforeend','<option>'+s+'</option>');
let current=null;
function render(){
 const term=q.value.trim().toLowerCase();
 const rows=assets.filter(a=>(!kind.value||a.kind===kind.value)&&(!status.value||a.status===status.value)&&(!term||(a.id+' '+a.label+' '+(a.notes||'')).toLowerCase().includes(term)));
 list.innerHTML=rows.length?rows.map(a=>'<div class="row'+(a.id===current?' sel':'')+'" data-id="'+a.id+'"><div class="id">'+a.id+'</div><div class="name">'+esc(a.label)+'<span class="pill '+a.status+'">'+a.status+'</span></div></div>').join(''):'<p class="sub" style="padding:14px">No match.</p>';
}
function esc(s){return String(s).replace(/[&<>]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;'}[c]))}
function show(id){
 current=id;const a=data.assets[id];
 const m=a.meters?('h '+a.meters.height+' m · w '+a.meters.width+' m · d '+(a.meters.depth??'?')+' m'+(a.meters.estimate?' (estimated)':'')):(a.metersPending?'<span class="warn">'+esc(a.metersPending)+'</span>':'not measured');
 detail.innerHTML='<h2 style="margin:0;font-size:16px">'+esc(a.label)+'</h2><div class="id">'+a.id+'</div>'
 +'<span class="pill '+a.status+'">'+a.status+'</span><span class="pill">'+a.approval+'</span><span class="pill">rev '+a.revision+'</span>'
 +'<dl><dt>owner</dt><dd>'+esc(a.owner||'—')+'</dd><dt>metric size</dt><dd>'+m+'</dd>'
 +'<dt>dependencies ('+a.dependencies.length+')</dt><dd>'+(a.dependencies.map(esc).join('<br>')||'—')+'</dd>'
 +'<dt>sources</dt><dd>'+(a.sources.map(esc).join('<br>')||'—')+'</dd>'
 +'<dt>evidence</dt><dd>'+(a.evidence.map(esc).join('<br>')||'<span class="warn">none — cannot be approved</span>')+'</dd>'
 +'<dt>notes</dt><dd>'+esc(a.notes||'—')+'</dd></dl>';
 render();
}
list.addEventListener('click',e=>{const r=e.target.closest('.row');if(r)show(r.dataset.id)});
q.addEventListener('input',render);kind.addEventListener('change',render);status.addEventListener('change',render);
document.getElementById('clear').onclick=()=>{q.value='';kind.value='';status.value='';render()};
render();
</script></body></html>
`;
}

function markdown(bundle, report) {
  const c = bundle.counts;
  const line = (k) => `| ${k} | ${c[k]?.total ?? 0} | ${Object.entries(c[k]?.byStatus ?? {}).map(([s, n]) => `${s} ${n}`).join(', ') || '—'} |`;
  const kinds = ['character', 'location', 'scene', 'shot', 'cut', 'episode', 'effect', 'prop', 'motion', 'voice', 'audio', 'renderProfile'];
  return `# Canonical asset registry

Generated by \`npm run registry\` (\`tools/registry.mjs\`). Do not edit by hand.

Digest: \`${bundle.digest}\`

## Metric system

- 1 pattern unit = ${bundle.metersPerUnit} m; 1 m = ${(1 / bundle.metersPerUnit).toFixed(3)} pattern units.
- Y up, actor faces +Z, actor left is +X. Anchor: planted foot at 21.99 u = 0.080 m.
- New authoring is in metres. The conversion is asserted in \`tests/registry.test.mjs\`.
- Location extents are still pending measurement: ${report.honestlyIncomplete.locationsMetersPending.length} sets list \`metersPending\`. They are not claimed as metrically approved.

## Canon inventory

${Object.entries(bundle.canon).map(([k, v]) => `- ${k}: ${v}`).join('\n')}

## Counts by kind

| Kind | Total | States |
|---|---|---|
${kinds.map(line).join('\n')}

## Honestly incomplete

- Scenes with no modelled set: ${report.honestlyIncomplete.scenesWithoutSet.length}
- Characters with no 3D model: ${report.honestlyIncomplete.charactersWithoutModel.length} (${report.honestlyIncomplete.charactersWithoutModel.join(', ')})
- Dialogue cues with no recorded take: ${report.honestlyIncomplete.cuesMissingAudio}
- Schema errors: ${bundle.errors.length}

## Use

- Browse: open \`production/registry/index.html\`.
- Machine: read \`production/registry/registry.json\`; validate with \`node --test tests/registry.test.mjs\`.
- Query an asset: \`node -e "const r=require('./production/registry/registry.json');console.log(r.assets['character:krishna'])"\`.
- Cross-agent handoff rules: \`production/contracts.mjs\`.

## Rules

1. No duplicate ids. \`checkId\` enforces \`kind:slug\`.
2. A shot/cut resolves its character, set, motion, expression and effect by id. No seed creates a new identity.
3. Variants (wet, damaged, time-of-day, costume) are named entries, justified by canon and approved separately.
4. Approved requires evidence. Missing assets stay \`missing\`/\`planned\`.
5. An upstream change invalidates only dependent downstream artifacts (see \`ArtifactRegistry.affected\`).
`;
}

const {bundle, report} = buildBundle();
if (process.argv.includes('--write')) {
  fs.mkdirSync(OUT, {recursive: true});
  fs.writeFileSync(path.join(OUT, 'registry.json'), JSON.stringify(bundle, null, 1) + '\n');
  fs.writeFileSync(path.join(OUT, 'report.json'), JSON.stringify(report, null, 2) + '\n');
  fs.writeFileSync(path.join(OUT, 'index.html'), sheetHtml(bundle));
  fs.writeFileSync(path.join(ROOT, 'docs/REGISTRY.md'), markdown(bundle, report));
  console.log(`registry: ${Object.keys(bundle.assets).length} assets, ${bundle.errors.length} errors, digest ${bundle.digest.slice(0, 16)}`);
} else {
  console.log(JSON.stringify({assets: Object.keys(bundle.assets).length, digest: bundle.digest, errors: bundle.errors.slice(0, 5)}, null, 2));
}
if (bundle.errors.length) process.exitCode = 1;
