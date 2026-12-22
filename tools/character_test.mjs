// Run from the project root with node tools/character_test.mjs
import assert from 'node:assert/strict';
import { characterIds } from '../src/cast.js';
import { createDriver } from '../src/driver.js';
import { Weave } from '../src/weave.js';
import { arms } from '../src/arms.js';
import { portrait } from '../src/portrait.js';
import { wardrobe } from '../src/costume.js';

const expected = {
  krishna: 45915, krishnaThread: 46469, shiva: 54578, guru: 48781,
  boy: 38553, student: 38971, ila: 52735, tata: 47934,
};
const rig = createDriver();
const surfaces = ['skull', 'face', 'arms', 'costume'].map(label => new Weave(label));
const [skull, face, sleeves, clothing] = surfaces;
const frames = [38, 97, 180, 245, 370, 440, 532];
const report = { frames, variants: {}, samples: 0 };
let seed;
// Reuse buffers across changes, then switch back to unthreaded Krishna.
for (const variant of [...characterIds, 'krishnaThread', 'krishna']) {
  const thread = variant === 'krishnaThread';
  const id = thread ? 'krishna' : variant;
  for (const f of frames) {
    const k = rig.pose(f);
    k.character = id;
    k.thread = thread;
    if (f > 38 && f < 532) k.hairMotion = { x: 1, y: 2, z: -3 };
    portrait(skull, face, k);
    arms(sleeves, k);
    wardrobe(clothing, k);
    const count = surfaces.reduce((a, s) => a + s.n, 0);
    assert.equal(count, expected[variant], variant + ' at ' + f);
    for (const { g, name } of surfaces) {
      const size = g.attributes.position.count;
      for (const [attr, a] of Object.entries(g.attributes)) {
        assert.equal(a.count, size, name + ' ' + attr + ' has a stale buffer');
        assert.ok(a.array.every(Number.isFinite), [variant, f, name, attr].join(' '));
      }
      assert.ok(g.index.array.every(i => i < size), name + ' has an invalid triangle');
    }
    if (variant === 'krishna' && f === 38) {
      const vertices = surfaces.map(s => s.g.attributes.position.array.slice());
      if (seed) assert.deepEqual(vertices, seed, 'Returning to Krishna changed the initial pose');
      seed = vertices;
    }
    report.variants[variant] = count;
    ++report.samples;
  }
}
console.log(JSON.stringify(report, null, 2));
