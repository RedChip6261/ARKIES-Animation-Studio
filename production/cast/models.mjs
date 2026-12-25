// Build one independent model record per cast identity and enforce the rules
// that stop identity swaps.
//
// Rejected, not warned about:
//   - an identity that inherits another identity's mesh
//   - two identities with the same geometry hash
//   - two identities with the same same-scale silhouette
//   - a mesh whose measured height does not match the identity's design height
//   - a speaking identity with no voice id
import fs from 'node:fs';
import path from 'node:path';
import {buildAnatomy, silhouetteSamples} from '../../src/anatomy.js';
import {CAST, BUILD_ORDER, PENDING_ANATOMY, castReport} from './profiles.mjs';

const ROOT = path.resolve(import.meta.dirname, '../..');

// Identity-level rules. Exported so the checks can be tested with a bad list.
export function validateIdentities(list) {
  const problems = [];
  for (const c of list) {
    if (c.inheritedFrom) problems.push(`${c.id} inherits geometry from ${c.inheritedFrom}`);
    if (c.id !== 'krishna' && c.masterGeometry) problems.push(`${c.id} points at ${c.masterGeometry} instead of its own mesh`);
    if (c.speaking && !c.voice) problems.push(`${c.id} speaks but has no voice id`);
    if (c.anatomy && !c.anatomy.basis) problems.push(`${c.id} has anatomy with no design basis`);
    if (!c.anatomy && !c.anatomyPending) problems.push(`${c.id} has neither anatomy nor a pending reason`);
    if (c.anatomy && c.geometry.state === 'designed' && c.approval !== 'unapproved') {
      problems.push(`${c.id} claims approval without a reviewed sheet`);
    }
  }
  return problems;
}

export function buildCastReport() {
  const problems = [];
  const fail = (m) => problems.push(m);
  problems.push(...validateIdentities(CAST));

  // Built identities are listed in production order, not bible order.
  const ordered = [
    ...BUILD_ORDER.map((id) => CAST.find((c) => c.id === id)).filter(Boolean),
    ...CAST.filter((c) => !BUILD_ORDER.includes(c.id)),
  ];
  const models = [];
  for (const c of ordered) {
    if (!c.anatomy) continue;
    const built = buildAnatomy(c.anatomy);
    const target = c.anatomy.heightM;
    const delta = Math.abs(built.bounds.height - target);
    if (delta > 0.005) fail(`${c.id} measured height ${built.bounds.height} m does not match design ${target} m`);
    if (![...built.positions].every(Number.isFinite)) fail(`${c.id} geometry has non-finite vertices`);
    models.push({
      identityId: c.identityId,
      id: c.id,
      name: c.name,
      category: c.category,
      meshId: c.geometry.meshId,
      source: c.id === 'krishna' ? 'samples/Krishna_F001.glb (approved, untouched) + src/anatomy.js reference block-out' : 'src/anatomy.js buildAnatomy()',
      builder: 'arkies-anatomy-v1',
      hash: built.hash,
      vertices: built.vertices,
      bounds: built.bounds,
      designHeightM: target,
      heightDeltaM: +(built.bounds.height - target).toFixed(4),
      fitScale: built.fit,
      proportions: {
        shoulderHipRatio: +(c.anatomy.torso.shoulderWidthM / c.anatomy.torso.hipWidthM).toFixed(3),
        heightToHeadRatio: +(c.anatomy.heightM / c.anatomy.skull.lengthM).toFixed(2),
        waistShoulderRatio: +(c.anatomy.torso.waistWidthM / c.anatomy.torso.shoulderWidthM).toFixed(3),
      },
      silhouette: silhouetteSamples(built.positions),
      approval: c.approval,
      status: 'built',
      visualState: 'blockout-not-approved',
      rigState: 'joint-markers-only',
      rigJointMarkers: built.rig?.length ?? 0,
    });
  }

  const byHash = new Map();
  for (const m of models) {
    if (byHash.has(m.hash)) fail(`geometry hash collision: ${byHash.get(m.hash)} and ${m.id} share ${m.hash}`);
    byHash.set(m.hash, m.id);
  }
  for (let i = 0; i < models.length; i++) {
    for (let j = i + 1; j < models.length; j++) {
      if (JSON.stringify(models[i].silhouette) === JSON.stringify(models[j].silhouette)) {
        fail(`identical silhouette: ${models[i].id} and ${models[j].id}`);
      }
    }
  }

  const krishna = CAST.find((c) => c.id === 'krishna');
  if (krishna.masterGeometry !== 'samples/Krishna_F001.glb') fail('Krishna must keep the approved GLB as master geometry');

  const order = BUILD_ORDER.filter((id) => CAST.some((c) => c.id === id));
  const builtOrder = models.map((m) => m.id);

  return {
    generatedBy: 'production/cast/models.mjs',
    builder: 'arkies-anatomy-v1',
    units: 'metres, Y up, +Z forward, sole at y=0',
    identities: CAST.length,
    built: models.length,
    pendingAnatomy: PENDING_ANATOMY.length,
    approved: models.filter((m) => m.approval === 'approved').map((m) => m.id),
    buildOrder: order,
    builtOrder,
    nextInOrder: order.find((id) => !builtOrder.includes(id)) ?? null,
    checks: {problems, passed: problems.length === 0},
    models,
    pending: CAST.filter((c) => !c.anatomy).map((c) => ({id: c.id, name: c.name, reason: c.anatomyPending})),
    cast: castReport(),
  };
}

export function writeCastReport(report = buildCastReport()) {
  const out = path.join(ROOT, 'production/cast/models.json');
  fs.mkdirSync(path.dirname(out), {recursive: true});
  fs.writeFileSync(out, JSON.stringify(report, null, 1) + '\n');
  return path.relative(ROOT, out);
}

export function readCastReport() {
  const rel = 'production/cast/models.json';
  const full = path.join(ROOT, rel);
  return fs.existsSync(full) ? JSON.parse(fs.readFileSync(full, 'utf8')) : null;
}
