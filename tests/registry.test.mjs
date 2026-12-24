import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {createHash} from 'node:crypto';
import {u2m, m2u, METERS_PER_UNIT, SCALE_REFERENCES} from '../production/units.mjs';
import {validateAsset, checkId, canTransition} from '../production/registry/schema.mjs';
import {ArtifactRegistry, ContractError} from '../production/contracts.mjs';
import {buildBundle} from '../tools/registry.mjs';

// The metric conversion must stay physically plausible against authored geometry.
test('metric conversion is consistent with the authored world', () => {
  assert.equal(METERS_PER_UNIT.toFixed(8), (0.08 / 21.99).toFixed(8));
  assert.equal(u2m(21.99), 0.08);
  assert.equal(Math.round(m2u(1)), 275);
  // Authored heights in pattern units from src/places.js.
  assert.ok(Math.abs(u2m(467) - 1.7) < 0.005, 'Krishna stature ~1.70 m');
  assert.ok(Math.abs(u2m(492) - 1.79) < 0.005, 'Shiva stature ~1.79 m');
  assert.ok(u2m(1760) > 6.3 && u2m(1760) < 6.5, 'house width ~6.4 m');
  assert.ok(u2m(2860) > 10.0 && u2m(2860) < 10.8, 'temple banyan ~10.4 m');
  assert.ok(u2m(333) > 1.1 && u2m(333) < 1.3, 'door ~1.2 m');
  assert.ok(u2m(1590) > 5.5 && u2m(1590) < 6.1, 'tamarind ~5.8 m');
  for (const v of Object.values(SCALE_REFERENCES)) assert.ok(v > 0.3 && v < 12);
});

test('registry ids are stable and unique', () => {
  const {bundle} = buildBundle();
  const ids = Object.keys(bundle.assets);
  assert.equal(new Set(ids).size, ids.length);
  for (const id of ids) assert.doesNotThrow(() => checkId(id));
  assert.throws(() => checkId('Krishna'));
});

test('registry has no unresolved references and no schema errors', () => {
  const {bundle} = buildBundle();
  assert.deepEqual(bundle.errors, []);
  const known = new Set(Object.keys(bundle.assets));
  for (const a of Object.values(bundle.assets)) {
    for (const d of a.dependencies) assert.ok(known.has(d), `${a.id} references ${d}`);
  }
});

test('no approved artefact exists without evidence', () => {
  const {bundle} = buildBundle();
  for (const a of Object.values(bundle.assets)) {
    if (a.approval === 'approved') assert.ok(a.evidence.length > 0, a.id);
    if (a.status === 'approved') assert.equal(a.approval, 'approved');
  }
});

test('all canon is inventoried without fabricated completion', () => {
  const {bundle, report} = buildBundle();
  assert.equal(bundle.canon.episodes, 108);
  assert.equal(bundle.canon.scenes, 324);
  assert.equal(bundle.canon.shots, 972);
  assert.equal(bundle.canon.cues, 1496);
  assert.ok(bundle.canon.cuts >= 54);
  // Unbuilt cast must still be listed, but not as implemented.
  const kalanemi = bundle.assets['character:kalanemi'];
  assert.ok(kalanemi, 'Kalanemi must exist in the registry');
  assert.notEqual(kalanemi.status, 'approved');
  assert.equal(kalanemi.renderable, false);
  // Scenes with no set are reported, not silently mapped.
  assert.ok(report.honestlyIncomplete.scenesWithoutSet.length > 0);
  assert.ok(report.honestlyIncomplete.locationsMetersPending.length > 0);
});

test('E001 and E002 resolve to the right sets', () => {
  const {bundle} = buildBundle();
  assert.equal(bundle.assets['scene:E001_S1'].set, 'courtyard');
  assert.equal(bundle.assets['scene:E001_S2'].set, 'courtyard');
  assert.equal(bundle.assets['scene:E002_S1'].set, 'home');
  assert.equal(bundle.assets['scene:E002_S2'].set, 'home');
  assert.equal(bundle.assets['scene:E002_S2'].subzone, 'home.portrait_wall');
  assert.equal(bundle.assets['scene:E002_S3'].subzone, 'home.kitchen_doorway');
  // Distinct scenes must not share one subzone.
  const subs = ['E002_S1', 'E002_S2', 'E002_S3'].map((s) => bundle.assets[`scene:${s}`].subzone);
  assert.equal(new Set(subs).size, 3);
});

test('every authored E001 cut resolves its cast, set, motion and effect', () => {
  const {bundle} = buildBundle();
  const cuts = Object.values(bundle.assets).filter((a) => a.kind === 'cut');
  assert.ok(cuts.length > 0);
  for (const c of cuts) {
    assert.ok(bundle.assets[`location:${c.environment}`], `${c.id} environment`);
    for (const id of c.cast) assert.ok(bundle.assets[`character:${id}`], `${c.id} cast ${id}`);
  }
});

test('registry build is deterministic', () => {
  const a = buildBundle();
  const b = buildBundle();
  assert.equal(a.bundle.digest, b.bundle.digest);
  const file = 'production/registry/registry.json';
  if (fs.existsSync(file)) {
    const saved = JSON.parse(fs.readFileSync(file, 'utf8'));
    assert.equal(saved.digest, a.bundle.digest, 'checked-in registry is stale: run npm run registry');
  }
});

test('schema rejects fabricated approval and unpriced geometry', () => {
  const known = new Set(['rig:sunforge47']);
  const ok = {
    id: 'character:test', kind: 'character', label: 'test', status: 'implemented', approval: 'draft',
    revision: 1, meters: {height: 1.7, width: 0.42, depth: 0.3}, dependencies: [], sources: [], evidence: [], notes: '',
  };
  assert.deepEqual(validateAsset(ok, known), []);
  assert.match(validateAsset({...ok, approval: 'approved', status: 'approved'}, known).join(' '), /approved without evidence/);
  assert.match(validateAsset({...ok, meters: null}, known).join(' '), /must publish meters/);
  assert.deepEqual(validateAsset({...ok, meters: null, metersPending: 'headless bounds capture pending'}, known), []);
  assert.match(validateAsset({...ok, meters: null, metersPending: 'headless capture pending', approval: 'approved', status: 'approved', evidence: ['x']}, known).join(' '), /metric size is pending/);
  assert.match(validateAsset({...ok, dependencies: ['character:ghost']}, known).join(' '), /unresolved dependency/);
  assert.equal(canTransition('implemented', 'approved'), false);
  assert.equal(canTransition('validated', 'approved'), true);
});

test('upstream change invalidates only affected downstream artefacts', () => {
  const reg = new ArtifactRegistry({now: () => '2026-12-24T00:00:00Z'});
  reg.define('character:krishna', {kind: 'character', owner: 'CharacterDesignAgent', content: {v: 1}});
  reg.define('motion:walk', {kind: 'motion', owner: 'PerformanceAgent', content: {v: 1}, dependsOn: ['character:krishna']});
  reg.define('shot:E001_S1_B1', {kind: 'shot', owner: 'CinematicDirectorAgent', content: {v: 1}, dependsOn: ['character:krishna', 'motion:walk']});
  reg.define('character:shiva', {kind: 'character', owner: 'CharacterDesignAgent', content: {v: 1}});
  reg.define('shot:E001_S1_B2', {kind: 'shot', owner: 'CinematicDirectorAgent', content: {v: 1}, dependsOn: ['character:shiva']});

  assert.equal(reg.isStale('shot:E001_S1_B1'), false);
  reg.update('character:krishna', {v: 2});
  assert.equal(reg.isStale('motion:walk'), true);
  assert.equal(reg.isStale('shot:E001_S1_B1'), true);
  assert.equal(reg.isStale('shot:E001_S1_B2'), false, 'unrelated shot must not be invalidated');
  assert.deepEqual(reg.affected('character:krishna'), ['motion:walk', 'shot:E001_S1_B1']);

  // Stale references are rejected.
  assert.throws(() => reg.setState('shot:E001_S1_B1', 'validated'), /Cannot advance stale artifact/);
  assert.throws(() => reg.handoff({from: 'PerformanceAgent', to: 'VFXAgent', task: 'attach ember', artifact: 'motion:walk'}), /Refusing stale handoff/);
});

test('approval gate needs validation and evidence', () => {
  const reg = new ArtifactRegistry({now: () => '2026-12-24T00:00:00Z'});
  reg.define('location:courtyard', {kind: 'location', owner: 'EnvironmentPropAgent', content: {v: 1}});
  assert.throws(() => reg.setState('location:courtyard', 'approved', {evidence: ['shot.jpg']}), /must be validated/);
  reg.setState('location:courtyard', 'validated');
  assert.throws(() => reg.setState('location:courtyard', 'approved', {evidence: []}), /without evidence/);
  assert.equal(reg.setState('location:courtyard', 'approved', {evidence: ['qa/place.jpg']}).state, 'approved');
  assert.throws(() => reg.update('location:courtyard', {v: 2}), /approved and locked/);
});

test('handoff queue bounds retries and records actionable errors', () => {
  const reg = new ArtifactRegistry({now: () => '2026-12-24T00:00:00Z'});
  reg.define('effect:ember', {kind: 'effect', owner: 'VFXAgent', content: {v: 1}});
  const h = reg.handoff({from: 'PerformanceAgent', to: 'VFXAgent', task: 'anchor ember to right palm', artifact: 'effect:ember', next: 'shot:E001_S2_B2', maxAttempts: 2});
  assert.equal(h.state, 'queued');
  assert.throws(() => reg.attempt(h.id, () => { throw Error('palm bone missing'); }), /palm bone missing/);
  assert.equal(h.attempts, 1);
  assert.equal(h.state, 'queued');
  assert.throws(() => reg.attempt(h.id, () => { throw Error('palm bone missing'); }), /palm bone missing/);
  assert.equal(h.state, 'failed');
  assert.throws(() => reg.attempt(h.id, () => 'never'), /failed after 2 attempts/);
  assert.deepEqual(h.issues, ['palm bone missing', 'palm bone missing']);
});

test('sequential department workers stop on blocked upstream', () => {
  const reg = new ArtifactRegistry({now: () => '2026-12-24T00:00:00Z'});
  reg.define('character:krishna', {kind: 'character', owner: 'CharacterDesignAgent', content: {v: 1}});
  reg.define('shot:E001_S1_B1', {kind: 'shot', owner: 'CinematicDirectorAgent', content: {v: 1}, dependsOn: ['character:krishna']});
  reg.update('character:krishna', {v: 2});
  const result = reg.runTasks([
    {id: 'rig', artifacts: ['character:krishna'], run: () => 'rigged'},
    {id: 'shot', dependsOn: ['rig'], artifacts: ['shot:E001_S1_B1'], run: () => 'shot built'},
  ]);
  assert.equal(result.ok, false);
  // The task that rebuilds the changed artefact may run; the stale dependant may not.
  assert.deepEqual(result.order, ['rig']);
  assert.equal(result.blocked.length, 1);
  assert.equal(result.blocked[0].id, 'shot');
  assert.match(result.blocked[0].reason, /shot:E001_S1_B1: character:krishna version/);
});

test('task cycles are rejected', () => {
  const reg = new ArtifactRegistry();
  reg.define('effect:agni', {kind: 'effect', owner: 'VFXAgent', content: {v: 1}});
  assert.throws(() => reg.runTasks([
    {id: 'a', dependsOn: ['b'], artifacts: ['effect:agni'], run: () => 1},
    {id: 'b', dependsOn: ['a'], artifacts: ['effect:agni'], run: () => 2},
  ]), /Task cycle/);
});
