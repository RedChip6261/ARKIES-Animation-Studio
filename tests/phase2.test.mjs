// Phase 2 checks: measured character heights, the metric scale board and the
// world / location sheets. A number that cannot be measured must be marked
// pending — these tests fail if such a number is invented.
import {test} from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import {buildCharacterSheets} from '../production/characters.mjs';
import {buildScaleBoard, PX_PER_METER} from '../production/scale.mjs';
import {buildLocationSheets} from '../production/world.mjs';
import {SCALE_REFERENCES} from '../production/units.mjs';

const ROOT = path.resolve(import.meta.dirname, '..');
const read = (rel) => JSON.parse(fs.readFileSync(path.join(ROOT, rel), 'utf8'));

test('measured model is metres with the sole at zero', () => {
  const model = read('production/characters/measured-model.json');
  assert.equal(model.meters.min[1], 0, 'sole sits at y=0');
  assert.ok(Math.abs(model.meters.height - 1.757) < 0.002, `measured height ${model.meters.height}`);
  assert.ok(model.parts.length >= 4, 'every character mesh is measured');
});

test('character sheets describe each identity from its own mesh', () => {
  const {characters, sheets, approved, identities} = buildCharacterSheets();
  assert.equal(sheets, 14, '14 identities have their own mesh');
  assert.equal(identities, 41);
  assert.equal(approved, 1, 'only Krishna is approved');
  assert.deepEqual(characters.slice(0, 4).map((c) => c.rigId), ['krishna', 'shiva', 'tata', 'lakshmi']);
  const hashes = new Set();
  for (const c of characters) {
    assert.ok(c.heightM > 0.3 && c.heightM < 2.1, `${c.rigId} height ${c.heightM} m`);
    assert.ok(c.heightBasis.length > 10, `${c.rigId} must state the height basis`);
    assert.match(c.geometryHash, /^(fnv1a:|glb:)/, `${c.rigId} must name its own geometry hash`);
    assert.ok(c.limits.length > 0, `${c.rigId} must state its limits`);
    hashes.add(c.geometryHash);
  }
  assert.equal(hashes.size, characters.length, 'no two identities share a mesh');
  assert.ok(characters.every((c) => c.heightMeasured), 'every height is measured on its own mesh');
  assert.ok(!JSON.stringify(characters).includes('derived: master'), 'no height derives from Krishna');
});

test('roles without a model stay pending with a reason', () => {
  const {pending, rolesWithoutModel} = buildCharacterSheets();
  assert.equal(rolesWithoutModel, 27);
  for (const p of pending) assert.ok(p.reason.length > 10, `${p.id} needs a reason`);
});

test('scale board draws one true metric scale', () => {
  const {report, svg} = buildScaleBoard();
  assert.equal(report.pxPerMeter, PX_PER_METER);
  assert.equal(report.actors.length, 14, 'every built identity is on the board');
  for (const a of report.actors) {
    assert.ok(svg.includes(`${a.heightM.toFixed(2)} m`), `${a.id} label missing from the board`);
    const height = (a.heightM * PX_PER_METER).toFixed(1);
    assert.ok(svg.includes(`height="${height}"`), `${a.id} bar is not drawn at ${height} px`);
    assert.match(a.geometryHash, /^(fnv1a:|glb:)/, `${a.id} must carry its own mesh hash`);
  }
  for (const ref of report.setReferences) {
    assert.ok(Object.values(SCALE_REFERENCES).includes(ref.heightM), `${ref.id} is not a published reference`);
  }
  assert.match(svg, /<svg[^>]+viewBox/);
  assert.equal(report.pending.length, 1, 'the terrace stays pending');
});

test('location sheets publish measured extents or a pending reason', () => {
  const report = buildLocationSheets();
  assert.equal(report.measured, 11);
  assert.deepEqual(report.pending, 1);
  for (const loc of report.locations) {
    if (loc.meters) {
      assert.equal(loc.metersPending, null, `${loc.id} cannot be both measured and pending`);
      assert.ok(loc.meters.width > 4 && loc.meters.width < 60, `${loc.id} width ${loc.meters.width}`);
      assert.ok(loc.meters.height > 1 && loc.meters.height < 20, `${loc.id} height ${loc.meters.height}`);
      assert.equal(loc.meters.measured, true);
      assert.ok(loc.landmarkCount >= 5, `${loc.id} landmark count`);
    } else {
      assert.ok(loc.metersPending.length > 20, `${loc.id} needs a pending reason`);
    }
  }
});

test('registry carries measured metres after generation', () => {
  const registry = read('production/registry/registry.json');
  const krishna = registry.assets['character:krishna'];
  assert.equal(krishna.meters.height, 1.757);
  assert.equal(krishna.metersPending, undefined);
  const courtyard = registry.assets['location:courtyard'];
  assert.ok(courtyard.meters.width > 20, `courtyard width ${courtyard.meters.width}`);
  assert.equal(courtyard.metersPending, undefined);
  assert.ok(courtyard.evidence.includes('production/world/measured-bounds.json'));
  assert.ok(registry.assets['location:terrace'].metersPending, 'terrace must stay pending');
  assert.deepEqual(registry.errors, [], 'registry schema errors');
});
