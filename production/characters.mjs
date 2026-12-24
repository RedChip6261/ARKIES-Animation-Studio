// ARKIES character sheets data (independent cast engine).
//
// Each sheet describes one identity's own body, measured from its own generated
// mesh. Nothing here is derived from Krishna: the old "master × scale" path is
// gone. An identity with no anatomy gets no sheet — it stays pending.
import fs from 'node:fs';
import path from 'node:path';
import {CAST, BUILD_ORDER, byId} from './cast/profiles.mjs';
import {characterSpec} from '../src/cast.js';
import {round} from './units.mjs';

const ROOT = path.resolve(import.meta.dirname, '..');
const read = (rel) => JSON.parse(fs.readFileSync(path.join(ROOT, rel), 'utf8'));
const exists = (rel) => fs.existsSync(path.join(ROOT, rel));

export const CAST_ORDER = BUILD_ORDER.filter((id) => byId(id));

export function measuredModel() {
  const rel = 'production/characters/measured-model.json';
  return exists(rel) ? read(rel) : null;
}

function modelIndex() {
  const rel = 'production/cast/models.json';
  if (!exists(rel)) return new Map();
  return new Map(read(rel).models.map((m) => [m.id, m]));
}

export function buildCharacterSheets() {
  const models = modelIndex();
  const krishnaMeasure = measuredModel();
  const characters = [];
  const pending = [];

  const ordered = [
    ...CAST_ORDER.map((id) => byId(id)).filter(Boolean),
    ...CAST.filter((c) => !CAST_ORDER.includes(c.id)),
  ];
  for (const c of ordered) {
    const model = models.get(c.id);
    if (!model) {
      pending.push({
        id: c.identityId,
        label: c.name,
        category: c.category,
        kind: c.kind,
        reason: c.anatomy ? 'Anatomy designed but no model record yet. Run node tools/cast_models.mjs --write.' : c.anatomyPending,
      });
      continue;
    }
    // Krishna's production mesh is the approved GLB, not the block-out. Its
    // sheet reports the approved measurement and the GLB hash.
    const approved = c.id === 'krishna' && krishnaMeasure ? krishnaMeasure : null;
    characters.push({
      id: c.identityId,
      rigId: c.id,
      label: c.name,
      category: c.category,
      kind: c.kind,
      speaking: c.speaking,
      dialogueLines: c.dialogueLines,
      status: c.geometry.state,
      approval: c.approval,
      // Height is the measured height of this identity's own mesh.
      heightM: approved ? approved.meters.height : model.bounds.height,
      widthM: approved ? approved.meters.width : model.bounds.width,
      depthM: approved ? approved.meters.depth : model.bounds.depth,
      heightBasis: approved
        ? 'measured from the approved GLB (sole to top of hair)'
        : `measured from this identity's own generated mesh (design height ${model.designHeightM} m)`,
      heightMeasured: true,
      designTargetM: c.anatomy.heightM,
      designDeltaM: approved ? 0 : model.heightDeltaM,
      geometryHash: approved ? `glb:${approved.sha256.slice(0, 16)}` : model.hash,
      meshId: approved ? 'mesh:krishna.glb' : model.meshId,
      vertices: model.vertices,
      age: c.story.age,
      storyRole: c.story.role,
      physique: c.anatomy.physique,
      weightKg: c.anatomy.weightKg,
      skull: c.anatomy.skull,
      neck: c.anatomy.neck,
      torso: c.anatomy.torso,
      limbs: c.anatomy.limbs,
      ageMarks: c.anatomy.ageMarks,
      hair: c.anatomy.hair,
      costume: c.anatomy.costume,
      props: c.anatomy.props,
      // Wardrobe colours exist only where src/cast.js already authors them.
      palette: (() => {
        try {
          const spec = characterSpec(c.id);
          return Object.fromEntries(['vest', 'dhoti', 'sash', 'trim', 'skin', 'hem', 'hair']
            .filter((k) => typeof spec[k] === 'number')
            .map((k) => [k, `#${spec[k].toString(16).padStart(6, '0')}`]));
        } catch {
          return null;
        }
      })(),
      realm: c.story.realm,
      voice: c.voice,
      personality: c.story.personality,
      referenceSheet: c.sheet.turnaround,
      referencePresent: c.sheet.turnaround ? exists(c.sheet.turnaround) : false,
      evidence: [c.geometry.source, 'production/cast/models.json'],
      limits: [
        'Height and width are measured on the generated mesh, not on a printed model.',
        'The mesh is a designed anatomy block-out: face detail, hair, cloth and rig binding are not finished.',
        ...(c.approval === 'approved' ? [] : ['No approval: this identity awaits a reviewed turnaround and renders.']),
      ],
    });
  }

  // Krishna keeps its approved measurement alongside the generated sheets.
  if (krishnaMeasure) {
    const k = characters.find((c) => c.rigId === 'krishna');
    if (k) {
      k.approvedModelHeightM = krishnaMeasure.meters.height;
      k.approvedModelFile = krishnaMeasure.file;
    }
  }

  return {
    generatedBy: 'production/characters.mjs',
    engine: 'arkies-anatomy-v1',
    note: 'Every revealable identity owns its own mesh. No identity derives from Krishna.',
    identities: CAST.length,
    sheets: characters.length,
    approved: characters.filter((c) => c.approval === 'approved').length,
    rolesWithoutModel: pending.length,
    characters,
    pending,
  };
}
