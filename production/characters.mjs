// ARKIES character metric sheets (Phase 2).
//
// Every number here has one of three honest bases:
//   measured  — from the approved GLB accessors (production/characters/measured-model.json)
//   derived   — the measured model multiplied by the authoring scale in src/cast.js
//   pending   — a bible role with no model at all
//
// No height is invented and no role is marked complete without a model.
import fs from 'node:fs';
import path from 'node:path';
import {characterIds, characterSpec, morphFactors} from '../src/cast.js';
import {round} from './units.mjs';

const ROOT = path.resolve(import.meta.dirname, '..');
const read = (rel) => JSON.parse(fs.readFileSync(path.join(ROOT, rel), 'utf8'));
const exists = (rel) => fs.existsSync(path.join(ROOT, rel));

export const CAST_ORDER = Object.freeze(['krishna', 'shiva', 'guru', 'boy', 'student', 'ila', 'tata']);

export function measuredModel() {
  const rel = 'production/characters/measured-model.json';
  return exists(rel) ? read(rel) : null;
}

// The master geometry is the approved Krishna export: height to the top of the
// hair. A variant scales the same mesh, so its stature follows the actor
// y-scale only. The "tall" morph factor warps the head and face mesh, so it is
// reported as a proportion and is not added to stature.
export function variantHeight(masterHeightM, id) {
  const spec = characterSpec(id);
  const factors = morphFactors(id);
  const value = masterHeightM * spec.scale[1];
  return {
    height: round(value, 3),
    basis: id === 'krishna'
      ? 'measured from the approved GLB, sole to top of hair'
      : `derived: master ${masterHeightM} m × actor y-scale ${spec.scale[1]} (face tall morph ${factors?.tall ?? 1} is a head proportion, not stature)`,
    measured: id === 'krishna',
  };
}

export function buildCharacterSheets() {
  const bible = read('CHARACTER_BIBLE.json');
  const model = measuredModel();
  if (!model) throw Error('Run "node tools/measure_model.mjs --write" before building character sheets.');
  const master = model.meters.height;
  const renderable = bible.renderableModels ?? {};
  const byId = new Map(bible.characters.map((c) => [c.id, c]));

  const sheets = [];
  const pending = [];

  for (const id of CAST_ORDER) {
    const c = byId.get(id);
    if (!c) throw Error(`src/cast.js variant "${id}" is not in CHARACTER_BIBLE.json characters`);
    const spec = characterSpec(id);
    const rm = renderable[id];
    if (!rm) throw Error(`src/cast.js variant "${id}" has no renderableModels entry`);
    const h = variantHeight(master, id);
    const targetCm = c.design?.proposed?.statureCm ?? null;
    const palette = {
      vest: spec.vest, dhoti: spec.dhoti, sash: spec.sash, trim: spec.trim,
      skin: spec.skin, hem: spec.hem, hair: spec.hair,
    };
    sheets.push({
      id: `character:${id}`,
      rigId: id,
      label: spec.label,
      bibleName: c.name,
      kind: c.kind,
      status: rm.status.startsWith('Approved') ? 'approved' : 'implemented',
      approval: rm.status.startsWith('Approved') ? 'approved' : 'draft',
      rig: rm.rig,
      heads: c.design?.heads ?? null,
      heightM: h.height,
      widthM: round(model.meters.width * spec.scale[0], 3),      depthM: round(model.meters.depth * spec.scale[2], 3),
      heightBasis: h.basis,
      heightMeasured: h.measured,
      designTargetM: targetCm ? round(targetCm / 100, 3) : null,
      designDeltaM: targetCm ? round(h.height - targetCm / 100, 3) : null,
      scale: spec.scale.slice(),
      morph: morphFactors(id),
      build: spec.build,
      palette: Object.fromEntries(Object.entries(palette).map(([k, v]) => [k, `#${v.toString(16).padStart(6, '0')}`])),
      wardrobe: {
        topknot: spec.knot === 1 ? 'seal-style knot' : 'side knot',
        wrap: spec.wrap ? `#${spec.wrap.toString(16).padStart(6, '0')}` : null,
        stripe: spec.stripe ? `#${spec.stripe.toString(16).padStart(6, '0')}` : null,
        plain: !!spec.plain,
      },
      referenceSheet: rm.turnaround,
      referencePresent: exists(rm.turnaround),
      source: spec.source,
      evidence: [`qa/cast/${id}.jpg`, 'samples/Krishna_F001.glb', 'src/cast.js'],
      extentBasis: `master extents ${model.meters.width} m wide × ${model.meters.depth} m deep × x-scale ${spec.scale[0]} / z-scale ${spec.scale[2]}`,
      limits: [
        'Height follows the approved master mesh scale. It is not a physical measurement of a printed model.',
        ...(rm.status.startsWith('Approved') ? [] : ['Wardrobe and face are proposed, not approved.']),
      ],
    });
  }

  // Bible roles with no model stay honestly pending.
  for (const c of bible.characters) {
    if (renderable[c.id]) continue;
    pending.push({
      id: `character:${c.id}`,
      label: c.name,
      kind: c.kind,
      reason: c.kind === 'named'
        ? 'Named role with no model. Needs a sheet before staging.'
        : 'Role identity only. No model, no sheet.',
    });
  }

  const report = {
    generatedBy: 'production/characters.mjs',
    masterModel: model.file,
    masterHeightM: master,
    sheets: sheets.length,
    approved: sheets.filter((s) => s.approval === 'approved').length,
    rolesWithoutModel: pending.length,
    characters: sheets,
    pending,
  };
  return report;
}
