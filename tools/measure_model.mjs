#!/usr/bin/env node
// Measure the approved Krishna model from its GLB accessors.
//
// No renderer and no browser are used. Every POSITION accessor in
// samples/Krishna_F001.glb carries a min/max box; the union of those boxes is
// the model's real extent. The export is authored in METRES (sole of the
// planted foot at y = 0), and the result is cross-checked against the pattern
// unit anchor in production/units.mjs.
//
// Usage: node tools/measure_model.mjs [--write]
import fs from 'node:fs';
import path from 'node:path';
import {createHash} from 'node:crypto';

const ROOT = path.resolve(import.meta.dirname, '..');
const FILE = 'samples/Krishna_F001.glb';
const WRITE = process.argv.includes('--write');

const buf = fs.readFileSync(path.join(ROOT, FILE));
if (buf.readUInt32LE(0) !== 0x46546c67) throw Error(`${FILE} is not a binary glTF container`);

// GLB: 12-byte header, then length-prefixed chunks (JSON chunk first).
const jsonLength = buf.readUInt32LE(12);
const jsonType = buf.readUInt32LE(16);
if (jsonType !== 0x4e4f534a) throw Error('First GLB chunk is not JSON');
const gltf = JSON.parse(buf.subarray(20, 20 + jsonLength).toString('utf8'));

const {u2m, round, UNIT_SYSTEM, UNITS_PER_METER} = await import('../production/units.mjs');

const min = [Infinity, Infinity, Infinity];
const max = [-Infinity, -Infinity, -Infinity];
const parts = [];
for (const mesh of gltf.meshes ?? []) {
  for (const prim of mesh.primitives ?? []) {
    const index = prim.attributes?.POSITION;
    if (index == null) continue;
    const acc = gltf.accessors?.[index];
    if (!acc?.min || !acc?.max) continue;
    for (let i = 0; i < 3; i++) {
      min[i] = Math.min(min[i], acc.min[i]);
      max[i] = Math.max(max[i], acc.max[i]);
    }
    parts.push({
      name: mesh.name ?? `mesh${parts.length}`,
      height: round(acc.max[1] - acc.min[1], 3),
      topY: round(acc.max[1], 3),
      bottomY: round(acc.min[1], 3),
      width: round(acc.max[0] - acc.min[0], 3),
      depth: round(acc.max[2] - acc.min[2], 3),
    });
  }
}
if (!parts.length) throw Error('No POSITION accessors with min/max found');

const meters = {
  height: round(max[1] - min[1], 3),
  width: round(max[0] - min[0], 3),
  depth: round(max[2] - min[2], 3),
  min: min.map(v => round(v, 3)),
  max: max.map(v => round(v, 3)),
};
// Cross-check: the rig plants a bare foot 21.99 pattern units above the origin,
// which the metric anchor calls 0.08 m.
const anchorCheck = {
  footAnchorMeters: round(u2m(21.99), 4),
  modelSoleY: meters.min[1],
  impliedUnitsPerMeter: round((max[1] - min[1]) * UNITS_PER_METER, 1),
  note: 'The GLB is authored in metres. The sole sits at y=0, so the metric anchor foot height 0.08 m is inside the ankle, not the sole.',
};

const report = {
  generatedBy: 'tools/measure_model.mjs',
  file: FILE,
  sha256: createHash('sha256').update(buf).digest('hex'),
  method: 'Union of POSITION accessor min/max boxes in the approved GLB. The export is already in metres; nothing is rescaled.',
  unitSystem: UNIT_SYSTEM,
  meshes: (gltf.meshes ?? []).length,
  nodes: (gltf.nodes ?? []).length,
  parts,
  meters,
  anchorCheck,
  note: 'Height is to the top of the hair and face mesh. The skin profile is shorter than the topknot.',
};
const OUT = path.join(ROOT, 'production/characters/measured-model.json');
if (WRITE) {
  fs.mkdirSync(path.dirname(OUT), {recursive: true});
  fs.writeFileSync(OUT, JSON.stringify(report, null, 1) + '\n');
  console.log(`Wrote ${path.relative(ROOT, OUT)}`);
}
console.log(JSON.stringify({parts: parts.length, meters, anchorCheck}, null, 1));
export {report};
