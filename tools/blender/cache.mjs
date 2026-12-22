// Emit a native PC2 mesh sample stream. All modules use the vendored Three.js.
// Neither Chromium nor npm packages are required here. Positive Blender Z is up.
import fs from "node:fs";
import { createDriver } from "../../src/driver.js";
import { V, T, Weave, rot } from "../../src/weave.js";
import { wardrobe } from "../../src/costume.js";
import { arms } from "../../src/arms.js";
import { portrait } from "../../src/portrait.js";
import { direct } from "../../src/lens.js";
const d = createDriver(),
  outfit = new Weave("Wrap"),
  hands = new Weave("Arms"),
  hair = new Weave("Hair"),
  face = new Weave("Face");
const path = "blender",
  dir = path + "/",
  c = new T.PerspectiveCamera(33, 9 / 16, 0.01, 150),
  zp = rot(90);
fs.mkdirSync(path, { recursive: true });
const N = 604;
const fd = fs.openSync(dir + "Krishna.pc2", "w"),
  meshes = [hair, face, hands, outfit];
let total = 0,
  buffer;
const camera = [],
  checks = [],
  bones = Object.keys(d.B),
  markers = fs.openSync(dir + "joints.f32", "w");
for (let f = 0; f < N; f++) {
  const k = d.pose(f),
    { radial, dist, look } = direct(k, {});
  c.position.copy(look).addScaledVector(radial, dist);
  c.lookAt(look);
  c.updateMatrixWorld();
  wardrobe(outfit, k);
  arms(hands, k);
  portrait(hair, face, k);
  if (!f) {
    const slices = meshes.map((b) => {
      const offset = total;
      total += b.n;
      return { name: b.name, start: offset, count: b.n };
    });
    buffer = new Float32Array(total * 3);
    const json = { vertexCount: total, count: N, fps: 48, slices, bones };
    fs.writeFileSync(dir + "description.json", JSON.stringify(json, null, 2));
    const header = Buffer.alloc(32);
    header.write("POINTCACHE2");
    header.writeInt32LE(1, 12);
    header.writeInt32LE(total, 16);
    header.writeFloatLE(0, 20);
    header.writeFloatLE(1, 24);
    header.writeInt32LE(N, 28);
    fs.writeSync(fd, header);
    const vs = fs.openSync(dir + "tint.f32", "w"),
      ix = fs.openSync(dir + "triangles.u32", "w");
    for (const [i, m] of meshes.entries()) {
      fs.writeSync(
        vs,
        Float32Array.from(
          m.g.attributes.tint.array,
          (x) => Math.min(x, 1) ** 2.2,
        ),
      );
      fs.writeSync(
        ix,
        Uint32Array.from(m.g.index.array, (x) => x + slices[i].start),
      );
    }
    fs.closeSync(vs);
    fs.closeSync(ix);
  }
  let at = 0,
    p = V();
  for (let m of meshes) {
    for (let i = 0; i < m.n; i++) {
      p.fromArray(m.pos, 3 * i);
      if (m === hair || m === face) p.applyQuaternion(k.headQ).add(k.head);
      buffer[at++] = p.x * 0.003;
      buffer[at++] = -p.z * 0.003;
      buffer[at++] = p.y * 0.003;
    }
  }
  fs.writeSync(fd, buffer);
  if ([0, 1, 100, 253, 379, 500, 603].includes(f))
    checks.push({
      f,
      points: [0, 1000, 20000, 23700, 29000, 39900].map((i) => [
        i,
        ...buffer.slice(i * 3, i * 3 + 3),
      ]),
    });
  camera.push([
    f + 1,
    ...c.position.clone().applyQuaternion(zp).multiplyScalar(0.003).toArray(),
    ...c.quaternion.clone().premultiply(zp).toArray(),
  ]);
  const row = new Float32Array(bones.length * 3);
  for (const [i, n] of bones.entries())
    d.B[n]
      .getWorldPosition(p)
      .applyQuaternion(zp)
      .multiplyScalar(0.003)
      .toArray(row, i * 3);
  fs.writeSync(markers, row);
  if (!(f % 120)) console.log("PC2: frame", f, "of", N);
}
fs.closeSync(fd);
fs.closeSync(markers);
fs.writeFileSync(dir + "camera.json", JSON.stringify(camera));
fs.writeFileSync(dir + "checks.json", JSON.stringify(checks));
// The template contains a relative cache path and an animated director camera.
// Keep an existing user-edited scene intact. For topology or camera changes,
// build the project anew with open_cache.py in a fresh copy of the kit.
if (
  !fs.existsSync(dir + "Krishna.blend") &&
  fs.existsSync("tools/blender/Krishna.template")
) {
  if (total !== 45915)
    console.log("Changed vertex count. Rebuild the .blend with open_cache.py.");
  else fs.copyFileSync("tools/blender/Krishna.template", dir + "Krishna.blend");
}
console.log("Generated", total, "vertices x", N, "frames under blender/");
