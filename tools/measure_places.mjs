#!/usr/bin/env node
// Measure the authored Pallavapadu sets in metres.
//
// The set builders in src/places.js already emit a landmark bounds table in
// pattern units (data.bounds). This tool builds every set under Node with a
// minimal 2D-canvas stub — no WebGL, no browser — and converts those real
// geometry bounds with production/units.mjs. Nothing is estimated here: a set
// that reports no bounds stays unmeasured and is listed as pending.
//
// Usage: node tools/measure_places.mjs [--write]
import fs from 'node:fs';
import path from 'node:path';

const ROOT = path.resolve(import.meta.dirname, '..');
const WRITE = process.argv.includes('--write');

// --- minimal DOM stub (texture canvases only; no drawing is inspected) ------
function canvasStub() {
  const canvas = {width: 0, height: 0, style: {}};
  const ctx = new Proxy({}, {
    get(t, p) {
      if (p === 'canvas') return canvas;
      if (p === 'createImageData' || p === 'getImageData') {
        return (a, b) => {
          const w = typeof a === 'object' ? a.width : a;
          const h = typeof a === 'object' ? a.height : b;
          return {data: new Uint8ClampedArray(w * h * 4), width: w, height: h};
        };
      }
      if (p === 'createLinearGradient' || p === 'createRadialGradient') return () => ({addColorStop() {}});
      if (p === 'measureText') return () => ({width: 8});
      if (!(p in t)) t[p] = () => {};
      return t[p];
    },
    set(t, p, v) { t[p] = v; return true; },
  });
  canvas.getContext = () => ctx;
  return canvas;
}

const previous = globalThis.document;
globalThis.document = {createElement: (tag) => (tag === 'canvas' ? canvasStub() : canvasStub())};

const T = await import('../vendor/three.module.min.js');
const {createPlaces, PLACES} = await import('../src/places.js');
const {u2m, round, UNIT_SYSTEM, m2u} = await import('../production/units.mjs');

// --- stand-in Sunforge world: only the two cloned base materials matter -----
function baseMaterial() {
  return new T.ShaderMaterial({
    uniforms: {seconds: {value: 0}, night: {value: 0}, sunmask: {value: null}, grass: {value: null},
      foot: {value: new T.Vector2()}, push: {value: 0}, breeze: {value: 1}},
    vertexShader: 'void main(){gl_Position=vec4(position,1.);}',
    fragmentShader: 'void main(){gl_FragColor=vec4(1.);}',
  });
}
const world = new T.Group();
world.name = 'world';
for (const name of ['Terrace', 'Pallavapadu / sky']) {
  const mesh = new T.Mesh(new T.PlaneGeometry(1, 1), baseMaterial());
  mesh.name = name;
  world.add(mesh);
}

const places = createPlaces(world);
const camera = new T.PerspectiveCamera(33, 1, 1, 9000);
const sets = [];
const pending = [];

function metresBox(box) {
  return {
    width: round(u2m(box.max[0] - box.min[0]), 2),
    height: round(u2m(box.max[1] - box.min[1]), 2),
    depth: round(u2m(box.max[2] - box.min[2]), 2),
    min: box.min.map(v => round(u2m(v), 2)),
    max: box.max.map(v => round(u2m(v), 2)),
  };
}

for (const place of PLACES) {
  let bounds;
  try {
    places.update({t: 0}, camera, {environment: place.id, board: false});
    bounds = places.bounds.map(b => ({name: b.name, units: {min: b.min, max: b.max}, meters: metresBox(b)}));
  } catch (err) {
    pending.push({id: place.id, label: place.label, reason: `set builder failed: ${err.message}`});
    continue;
  }
  if (!bounds.length) {
    pending.push({
      id: place.id, label: place.label,
      reason: place.id === 'terrace'
        ? 'The Sunforge terrace is the base scene, not a built set. It has no landmark bounds table.'
        : 'Set reports no landmark bounds.',
    });
    continue;
  }
  const min = [Infinity, Infinity, Infinity];
  const max = [-Infinity, -Infinity, -Infinity];
  for (const b of bounds) {
    for (let i = 0; i < 3; i++) {
      min[i] = Math.min(min[i], b.units.min[i]);
      max[i] = Math.max(max[i], b.units.max[i]);
    }
  }
  sets.push({
    id: place.id,
    label: place.label,
    landmarkCount: bounds.length,
    extent: metresBox({min, max}),
    landmarks: bounds.map(b => ({name: b.name, ...b.meters})).sort((a, b) => b.height - a.height),
  });
}

const report = {
  generatedBy: 'tools/measure_places.mjs',
  method: 'Geometry bounds emitted by src/places.js build(); converted with production/units.mjs. No visual estimate.',
  unitSystem: UNIT_SYSTEM,
  unitsPerMeter: round(m2u(1), 3),
  measuredSets: sets.length,
  measuredLandmarks: sets.reduce((n, s) => n + s.landmarkCount, 0),
  pendingSets: pending.length,
  sets,
  pending,
  generatedAt: new Date().toISOString(),
};

const OUT = path.join(ROOT, 'production/world/measured-bounds.json');
if (WRITE) {
  fs.mkdirSync(path.dirname(OUT), {recursive: true});
  fs.writeFileSync(OUT, JSON.stringify(report, null, 1) + '\n');
  console.log(`Wrote ${path.relative(ROOT, OUT)}`);
}

if (previous === undefined) delete globalThis.document;

console.log(JSON.stringify({measuredSets: report.measuredSets, measuredLandmarks: report.measuredLandmarks, pending: pending.map(p => p.id)}, null, 1));
for (const s of sets) console.log(`${s.id.padEnd(12)} ${s.landmarkCount} landmarks  extent ${s.extent.width}×${s.extent.height}×${s.extent.depth} m`);
export {report};
