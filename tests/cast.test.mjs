// Independent character engine checks.
//
// The rules under test are the ones that prevent a cast made of one body with
// new colours: every identity owns its own mesh, hashes and silhouettes differ,
// and no identity may inherit another's geometry.
import {test} from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import {CAST, BUILD_ORDER, PENDING_ANATOMY, byId, castReport} from '../production/cast/profiles.mjs';
import {buildCastReport, validateIdentities} from '../production/cast/models.mjs';
import {buildAnatomy, silhouetteSamples, geometryHash} from '../src/anatomy.js';

const ROOT = path.resolve(import.meta.dirname, '..');
const bible = JSON.parse(fs.readFileSync(path.join(ROOT, 'CHARACTER_BIBLE.json'), 'utf8'));

test('the inventory covers every bible identity exactly once', () => {
  const ids = CAST.map((c) => c.id);
  assert.equal(CAST.length, 41);
  assert.equal(new Set(ids).size, 41, 'no duplicate identity ids');
  const bibleIds = bible.characters.map((c) => c.id).sort();
  assert.deepEqual([...ids].sort(), bibleIds, 'every bible identity is in the cast');
  for (const c of CAST) {
    assert.equal(c.identityId, `character:${c.id}`);
    assert.ok(c.category, `${c.id} needs a category`);
    assert.ok(c.story.role !== undefined, `${c.id} needs a story role field`);
  }
});

test('speaking individuals, background extras and voice-only roles are separated', () => {
  const report = castReport();
  assert.equal(report.background, 1);
  assert.equal(byId('families').category, 'background');
  assert.equal(byId('narrator').category, 'voice-only');
  assert.equal(byId('secret_voice').category, 'voice-only');
  assert.equal(byId('krishna').category, 'lead');
  assert.equal(byId('krishna').speaking, true);
  assert.equal(byId('families').speaking, false);
  assert.ok(report.speakingIndividuals > 30, `speaking individuals: ${report.speakingIndividuals}`);
  for (const c of CAST.filter((x) => x.speaking)) assert.ok(c.voice, `${c.id} speaks but has no voice id`);
});

test('every identity has its own anatomy record or an honest pending reason', () => {
  const report = buildCastReport();
  assert.equal(report.identities, 41);
  assert.equal(report.built, 15);
  assert.equal(report.pendingAnatomy, 26);
  for (const p of report.pending) assert.ok(p.reason.length > 20, `${p.id} needs a reason`);
  for (const m of report.models) {
    assert.ok(m.meshId, `${m.id} needs a mesh id`);
    assert.ok(m.hash.startsWith('fnv1a:'), `${m.id} needs a geometry hash`);
    assert.ok(m.bounds.height > 0.3 && m.bounds.height < 2.1, `${m.id} height ${m.bounds.height}`);
  }
});

test('no identity derives from another model', () => {
  for (const c of CAST) {
    assert.equal(c.inheritedFrom, null, `${c.id} inherits geometry`);
    if (c.id !== 'krishna') assert.equal(c.masterGeometry, null, `${c.id} points at a master mesh`);
  }
  assert.equal(byId('krishna').masterGeometry, 'samples/Krishna_F001.glb');
  const report = buildCastReport();
  for (const m of report.models.filter((x) => x.id !== 'krishna')) {
    assert.ok(!/Krishna_F001/.test(m.source), `${m.id} is built from Krishna's mesh`);
  }
});

test('geometry hashes and same-scale silhouettes are all different', () => {
  const report = buildCastReport();
  const hashes = new Set(report.models.map((m) => m.hash));
  assert.equal(hashes.size, report.models.length, 'duplicate geometry hash');
  const shapes = new Set(report.models.map((m) => JSON.stringify(m.silhouette)));
  assert.equal(shapes.size, report.models.length, 'duplicate silhouette');
});

test('each model is built to its own design height and proportions', () => {
  const report = buildCastReport();
  for (const m of report.models) {
    assert.ok(Math.abs(m.heightDeltaM) <= 0.005, `${m.id} height delta ${m.heightDeltaM}`);
  }
  const krishna = report.models.find((m) => m.id === 'krishna');
  const shiva = report.models.find((m) => m.id === 'shiva');
  const tata = report.models.find((m) => m.id === 'tata');
  const lakshmi = report.models.find((m) => m.id === 'lakshmi');
  // Different body types, not one body at three sizes.
  assert.ok(shiva.bounds.width > krishna.bounds.width + 0.08, 'Shiva is broader than Krishna');
  assert.ok(lakshmi.bounds.height < krishna.bounds.height - 0.15, 'Lakshmi is shorter');
  const tRig=buildAnatomy(byId('tata').anatomy).rig; const kRig=buildAnatomy(byId('krishna').anatomy).rig;
  assert.ok(tRig.find(j=>j.name==='Head').z - tRig.find(j=>j.name==='Pelvis').z > kRig.find(j=>j.name==='Head').z + 0.10, 'Tata head stoops forward of pelvis, without tilting planted legs');
  // Body type is a proportion, not a size: Lakshmi's shoulder-to-hip balance
  // and head-to-height ratio are her own, not Shiva's at another scale.
  assert.ok(shiva.proportions.shoulderHipRatio > lakshmi.proportions.shoulderHipRatio + 0.4, 'Shiva is shoulder-dominant, Lakshmi is not');
  assert.ok(lakshmi.proportions.heightToHeadRatio < shiva.proportions.heightToHeadRatio, 'Lakshmi is shorter in heads');
  assert.ok(tata.proportions.waistShoulderRatio > krishna.proportions.waistShoulderRatio, 'Tata has a heavier middle');
});

test('the anatomy builder is deterministic and rejects empty profiles', () => {
  const a = byId('shiva').anatomy;
  const first = buildAnatomy(a);
  const second = buildAnatomy(a);
  assert.equal(first.hash, second.hash);
  assert.equal(geometryHash(first.positions), first.hash);
  assert.equal(silhouetteSamples(first.positions).length, 24);
  assert.throws(() => buildAnatomy({skull: null}), /anatomy profile/);
});

test('the checks reject aliases, shares and false approvals', () => {
  const good = byId('shiva');
  const bad = [
    {...good, inheritedFrom: 'krishna'},
    {...good, id: 'x', masterGeometry: 'samples/Krishna_F001.glb'},
    {...good, id: 'y', speaking: true, voice: null},
    {...good, id: 'z', anatomy: {...good.anatomy, basis: ''}},
    {...good, id: 'w', anatomy: null, anatomyPending: null},
    {...good, id: 'v', geometry: {...good.geometry, state: 'designed'}, approval: 'approved'},
  ];
  const problems = validateIdentities(bad);
  assert.equal(problems.length, 6, problems.join(' | '));
  assert.ok(problems.some((p) => /inherits geometry/.test(p)));
  assert.ok(problems.some((p) => /instead of its own mesh/.test(p)));
  assert.ok(problems.some((p) => /no voice id/.test(p)));
  assert.ok(problems.some((p) => /no design basis/.test(p)));
  assert.ok(problems.some((p) => /neither anatomy nor a pending reason/.test(p)));
  assert.ok(problems.some((p) => /approval without a reviewed sheet/.test(p)));
});

test('build order follows the brief and only built identities are usable', () => {
  const report = buildCastReport();
  assert.deepEqual(BUILD_ORDER.slice(0, 4), ['krishna', 'shiva', 'tata', 'lakshmi']);
  assert.deepEqual(report.builtOrder.slice(0, 4), ['krishna', 'shiva', 'tata', 'lakshmi']);
  assert.equal(report.approved.join(','), 'krishna');
  assert.equal(report.nextInOrder, 'child');
  for (const id of PENDING_ANATOMY) {
    const c = byId(id);
    assert.equal(c.geometry.state, 'pending');
    assert.equal(c.geometry.meshId, null);
  }
});


test('hair is anchored above neck, planted ankle markers stay above floor, and normals are finite', () => {
 for(const id of ['shiva','tata','lakshmi']) {
  const b=buildAnatomy(byId(id).anatomy), neck=b.rig.find(j=>j.name==='Neck'), [start,end]=b.regions.scalp;
  const ys=[];for(let k=start;k<end;k++) ys.push(b.positions[k*3+1]);
  assert.ok(Math.min(...ys)>neck.y-0.04, `${id}: displaced hair`);
  for(const name of ['LeftAnkle','RightAnkle']) {const j=b.rig.find(j=>j.name===name); assert.ok(j.y>=0 && j.y<.12, `${id}: ungrounded ankle`);}
  assert.ok([...b.geometry.attributes.normal.array].every(Number.isFinite));
  assert.equal(b.rig.length,17, 'joint markers only: do not claim a 47-bone skin rig');
 }
});
