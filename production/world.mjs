// ARKIES world and location sheets (Phase 2).
//
// Extents come from tools/measure_places.mjs, which builds each authored set
// with its own geometry and reads the landmark bounds table. Scene usage comes
// from the canonical registry. A set whose bounds were not measured says so.
import fs from 'node:fs';
import path from 'node:path';
import {PLACES} from '../src/places.js';
import {u2m, round, UNIT_SYSTEM} from './units.mjs';

const ROOT = path.resolve(import.meta.dirname, '..');
const read = (rel) => JSON.parse(fs.readFileSync(path.join(ROOT, rel), 'utf8'));
const exists = (rel) => fs.existsSync(path.join(ROOT, rel));

const BIBLE_MATCH = {
  terrace: 'pallavapadu',
  courtyard: 'pallavapadu',
  village: 'pallavapadu',
  home: 'pallavapadu',
  gurukul: 'tejaswi_peetham',
  training: 'tejaswi_peetham',
  pond: 'pallavapadu',
  temple: 'marri_mandapam',
  forest: 'marri_mandapam',
};

export function buildLocationSheets() {
  const boundsRel = 'production/world/measured-bounds.json';
  if (!exists(boundsRel)) throw Error(`Missing ${boundsRel}. Run "node tools/measure_places.mjs --write" first.`);
  const bounds = read(boundsRel);
  const world = read('WORLD_BIBLE.json');
  const registry = exists('production/registry/registry.json') ? read('production/registry/registry.json') : null;
  const assets = registry?.assets ?? {};
  const scenes = Object.values(assets).filter((a) => a.kind === 'scene');
  const props = Object.values(assets).filter((a) => a.kind === 'prop');
  const biblePlaces = new Map((world.places ?? []).map((p) => [p.id, p]));
  const measured = new Map(bounds.sets.map((s) => [s.id, s]));
  const pending = new Map(bounds.pending.map((p) => [p.id, p]));

  const locations = PLACES.map((place) => {
    const set = measured.get(place.id);
    const bible = biblePlaces.get(BIBLE_MATCH[place.id] ?? '');
    const used = scenes.filter((s) => s.set === place.id);
    const usedProps = props.filter((p) => (p.dependencies ?? []).includes(`location:${place.id}`));
    return {
      id: `location:${place.id}`,
      label: place.label,
      biblePlace: bible ? {id: bible.id, name: bible.name, look: bible.Look, palette: bible.Palette, camera: bible['Camera notes']} : null,
      status: 'implemented',
      approval: 'draft',
      meters: set
        ? {
            width: set.extent.width,
            height: set.extent.height,
            depth: set.extent.depth,
            min: set.extent.min,
            max: set.extent.max,
            measured: true,
            basis: 'Geometry bounds from src/places.js build(), read by tools/measure_places.mjs',
          }
        : null,
      metersPending: set ? null : (pending.get(place.id)?.reason ?? 'No bounds measured for this set.'),
      landmarks: set ? set.landmarks.slice(0, 8).map((l) => ({
        name: l.name, height: l.height, width: l.width, depth: l.depth,
        topM: l.max[1], footprintM2: round(l.width * l.depth, 2),
      })) : [],
      landmarkCount: set ? set.landmarkCount : 0,
      subzones: [...new Set(used.map((s) => s.subzone).filter(Boolean))],
      scenes: used.map((s) => s.id),
      props: usedProps.map((p) => p.id),
      actorClearance: set ? clearanceNote(set) : null,
    };
  });

  return {
    generatedBy: 'production/world.mjs',
    unitSystem: UNIT_SYSTEM,
    measured: bounds.measuredSets,
    measuredLandmarks: bounds.measuredLandmarks,
    pending: bounds.pendingSets,
    locations,
    limits: [
      'Extents are the set builder\'s own landmark bounds, converted to metres. They are not a physical build survey.',
      'A set with no bounds table stays pending and is not claimed as metrically approved.',
      'Bible descriptions are narrative; they do not set sizes.',
    ],
  };
}

// Useful sanity line: how many 1.757 m actors fit across the measured width.
function clearanceNote(set) {
  const actor = 1.757;
  const across = Math.floor(set.extent.width / 1.2);
  return `${set.extent.width} m wide → about ${across} actors at 1.2 m spacing; tallest landmark ${Math.max(...set.landmarks.map((l) => l.height)).toFixed(2)} m vs a ${actor} m actor.`;
}

export function u2mReportRow(place) {
  return [place.label, place.meters ? `${place.meters.width}×${place.meters.depth} m` : 'pending'];
}

export {u2m};
