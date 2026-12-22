// Portable pose snapshot. The procedural live rig is the Three.js source,
// not a GLTF skin. Bake object matrices so the GLB can load without addons.
import { T, V } from "./weave.js";
export function poseGLB(figure, name) {
  const doc = {
    asset: { version: "2.0", generator: "ARKIES Sunforge" },
    scene: 0,
    scenes: [{ name, nodes: [] }],
    nodes: [],
    meshes: [],
    materials: [
      {
        name: "Painted surfaces",
        pbrMetallicRoughness: { metallicFactor: 0, roughnessFactor: 0.84 },
      },
    ],
    buffers: [],
    bufferViews: [],
    accessors: [],
  };
  const chunks = [];
  let size = 0;
  function add(array, type, componentType, opts = {}) {
    doc.bufferViews.push({
      buffer: 0,
      byteLength: array.byteLength,
      byteOffset: size,
      target: type === "SCALAR" ? 34963 : 34962,
    });
    chunks.push(
      new Uint8Array(array.buffer, array.byteOffset, array.byteLength),
    );
    size += array.byteLength;
    doc.accessors.push({
      bufferView: doc.bufferViews.length - 1,
      componentType,
      count: array.length / (type === "SCALAR" ? 1 : 3),
      type,
      ...opts,
    });
    return doc.accessors.length - 1;
  }
  figure.updateMatrixWorld(true);
  figure.traverse((o) => {
    if (!o.isMesh || o.renderOrder !== 2) return; for(let n=o;n;n=n.parent)if(!n.visible)return;
    const g = o.geometry;
    const p = g.attributes.position.clone().applyMatrix4(o.matrixWorld),
      normal = g.attributes.normal.clone().transformDirection(o.matrixWorld),
      rgb = g.attributes.tint.array;
    const colors = Float32Array.from(rgb, (v) => Math.pow(Math.min(1, v), 2.2));
    const lo = V(1e5, 1e5, 1e5),
      hi = V(-1e5, -1e5, -1e5),
      v = V();
    for (let i = 0; i < p.count; i++) {
      v.fromBufferAttribute(p, i).multiplyScalar(0.003);
      lo.min(v);
      hi.max(v);
      p.setXYZ(i, v.x, v.y, v.z);
      v.fromBufferAttribute(normal, i);
      if (v.lengthSq() < 0.4) normal.setXYZ(i, 0, 1, 0);
    }
    const attributes = {
      POSITION: add(p.array, "VEC3", 5126, {
        min: lo.toArray(),
        max: hi.toArray(),
      }),
      NORMAL: add(normal.array, "VEC3", 5126),
      COLOR_0: add(colors, "VEC3", 5126),
    };
    const indices = add(g.index.array, "SCALAR", 5125);
    doc.scenes[0].nodes.push(doc.nodes.length);
    doc.nodes.push({ name: o.name, mesh: doc.meshes.length });
    doc.meshes.push({
      name: o.name,
      primitives: [{ attributes, indices, material: 0, mode: 4 }],
    });
  });
  doc.buffers = [{ byteLength: size }];
  let raw = JSON.stringify(doc);
  raw += " ".repeat((4 - (raw.length % 4)) % 4);
  const json = new TextEncoder().encode(raw);
  const header = new Uint32Array([
    0x46546c67,
    2,
    28 + json.length + size,
    json.length,
    0x4e4f534a,
  ]);
  return new Blob(
    [header, json, new Uint32Array([size, 0x004e4942]), ...chunks],
    { type: "model/gltf-binary" },
  );
}
export function skeletonView(world) {
  const graph = new T.Group();
  world.add(graph);
  graph.name = "Rig overlay";
  const attribute = (n) => new T.BufferAttribute(new Float32Array(3 * n), 3);
  const joints = attribute(60),
    ends = attribute(132);
  const dots = new T.Points(
    new T.BufferGeometry().setAttribute("position", joints),
    new T.PointsMaterial({
      color: 0xffcd68,
      size: 7.25,
      sizeAttenuation: false,
      depthTest: false,
      depthWrite: false,
      transparent: true,
    }),
  );
  const lines = new T.LineSegments(
    new T.BufferGeometry().setAttribute("position", ends),
    new T.LineBasicMaterial({
      color: 0x8bfffb,
      depthTest: false,
      depthWrite: false,
      transparent: true,
    }),
  );
  dots.renderOrder = 22;
  lines.renderOrder = 21;
  dots.frustumCulled = lines.frustumCulled = false;
  graph.add(lines, dots);
  graph.visible = false;
  return (B, show, renderer, camera) => {
    if (!show) return;
    let i = 0,
      j = 0;
    for (const bone of Object.values(B)) {
      const pos = bone.getWorldPosition(V());
      joints.setXYZ(i++, pos.x, pos.y, pos.z);
      if (bone.parent) {
        let end = bone.parent.getWorldPosition(V());
        ends.setXYZ(j++, pos.x, pos.y, pos.z);
        ends.setXYZ(j++, end.x, end.y, end.z);
      }
    }
    dots.geometry.setDrawRange(0, i);
    lines.geometry.setDrawRange(0, j);
    joints.needsUpdate = ends.needsUpdate = true;
    graph.visible = true;
    const old = renderer.autoClear;
    renderer.autoClear = false;
    renderer.render(graph, camera);
    renderer.autoClear = old;
    graph.visible = false;
  };
}
