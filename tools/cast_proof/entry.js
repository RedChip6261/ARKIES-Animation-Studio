// Render proofs for the independent cast engine.
//
// Draws each identity from its own generated mesh: a same-scale lineup, four
// turn-around views and a face close-up per identity. No texture maps, no post
// processing — this is a geometry and proportion proof, not a beauty render.
//
// Bundled with esbuild and injected into a WebGL2 page by tools/cast_proofs.mjs.
import * as THREE from '../../vendor/three.module.min.js';
import {buildAnatomy} from '../../src/anatomy.js';
import data from '../../production/cast/anatomy.json';

const VIEWS = [
  {id: 'front', yaw: 0, label: 'Front'},
  {id: 'side', yaw: Math.PI / 2, label: 'Side'},
  {id: 'back', yaw: Math.PI, label: 'Back'},
  {id: 'threequarter', yaw: Math.PI * 0.28, label: 'Three-quarter'},
];

const status = {errors: [], meshes: [], ready: false};

function makeFigure(identity) {
  const built = buildAnatomy(identity.anatomy);
  const material = new THREE.MeshStandardMaterial({
    color: new THREE.Color(identity.color),
    roughness: 0.72,
    metalness: 0.02,
    flatShading: false,
  });
  const mesh = new THREE.Mesh(built.geometry, material);
  mesh.name = identity.id;
  status.meshes.push({id: identity.id, vertices: built.vertices, hash: built.hash, bounds: built.bounds});
  return {identity, built, mesh};
}

function addLights(scene) {
  const key = new THREE.DirectionalLight(0xfff1dd, 2.1);
  key.position.set(2.4, 3.2, 2.6);
  const fill = new THREE.DirectionalLight(0x9fb8d8, 0.85);
  fill.position.set(-2.6, 1.8, 1.4);
  const rim = new THREE.DirectionalLight(0xffd9a0, 0.9);
  rim.position.set(0, 2.2, -3.0);
  scene.add(key, fill, rim, new THREE.AmbientLight(0x30303c, 1.4));
}

function fitCamera(camera, heightM) {
  const h = heightM * 1.12;
  const w = h * 0.5 * 300 / 470;
  camera.left = -w;
  camera.right = w;
  camera.top = h / 2;
  camera.bottom = -h / 2;
  camera.position.set(0, heightM * 0.52, 6);
  camera.lookAt(0, heightM * 0.52, 0);
  camera.updateProjectionMatrix();
}

function frameFace(camera, heightM) {
  const headH = heightM * 0.12;
  camera.left = -headH * 1.5 * 300 / 470;
  camera.right = headH * 1.5 * 300 / 470;
  camera.top = headH * 1.5;
  camera.bottom = -headH * 1.5;
  camera.position.set(0, heightM * 0.94, 1.4);
  camera.lookAt(0, heightM * 0.94, 0);
  camera.updateProjectionMatrix();
}

function label(ctx, x, y, w, lines, {size = 15, color = '#fff1dd', weight = 600} = {}) {
  ctx.fillStyle = color;
  ctx.font = `${weight} ${size}px Manrope, Helvetica, Arial, sans-serif`;
  ctx.textAlign = 'center';
  lines.forEach((line, i) => ctx.fillText(line, x + w / 2, y + i * (size + 5)));
}

function main() {
  const mount = document.getElementById('proof');
  if (!mount) throw Error('missing #proof mount');

  const renderer = new THREE.WebGLRenderer({antialias: true, preserveDrawingBuffer: true});
  if (!(renderer.getContext() instanceof WebGL2RenderingContext)) status.errors.push('WebGL2 unavailable');
  renderer.setPixelRatio(1);
  const tile = 300;
  const tileH = 470;
  const header = 92;
  const columns = VIEWS.length + 1;
  const rows = data.identities.length;
  const W = tile * columns;
  const H = header + rows * (tileH + 34);
  renderer.setSize(W, H, false);
  renderer.setScissorTest(true);
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.domElement.style.width = `${W}px`;
  renderer.domElement.style.height = `${H}px`;
  renderer.domElement.style.display = 'block';
  mount.appendChild(renderer.domElement);

  const scene = new THREE.Scene();
  scene.background = new THREE.Color(0x191926);
  addLights(scene);
  const camera = new THREE.OrthographicCamera(-1, 1, 1, -1, 0.1, 40);

  const figures = data.identities.map((identity) => {
    const figure = makeFigure(identity);
    figure.mesh.visible = false;
    scene.add(figure.mesh);
    return figure;
  });

  // One pass per view, one scissor box per identity, so every identity is drawn
  // from its own mesh at the same scale.
  for (let r = 0; r < rows; r++) {
    const figure = figures[r];
    figures.forEach((f,i)=>{f.mesh.visible = i===r;});
    const yTop = header + r * (tileH + 34);
    const baseY = H - yTop - tileH;

    for (let c = 0; c < VIEWS.length; c++) {
      const view = VIEWS[c];
      figure.mesh.rotation.y = view.yaw;
      figure.mesh.position.set(0, 0, 0);
      fitCamera(camera, Math.max(...data.identities.map(i=>i.designHeightM)));
      renderer.setViewport(c * tile, baseY, tile, tileH);
      renderer.setScissor(c * tile, baseY, tile, tileH);
      renderer.render(scene, camera);
    }

    // Face close-up from the front.
    figure.mesh.rotation.y = 0;
    frameFace(camera, figure.identity.designHeightM);
    renderer.setViewport(VIEWS.length * tile, baseY, tile, tileH);
    renderer.setScissor(VIEWS.length * tile, baseY, tile, tileH);
    renderer.render(scene, camera);
  }

  // Grid and labels are drawn in 2D over the WebGL canvas.
  const out = document.createElement('canvas');
  out.width = W;
  out.height = H;
  const ctx = out.getContext('2d');
  ctx.fillStyle = '#191926';
  ctx.fillRect(0, 0, W, H);
  ctx.drawImage(renderer.domElement, 0, 0);
  ctx.strokeStyle = '#33303f';
  ctx.lineWidth = 1;
  for (let c = 0; c <= columns; c++) {
    ctx.beginPath();
    ctx.moveTo(c * tile, header - 24);
    ctx.lineTo(c * tile, H - rows * 34 + 24);
    ctx.stroke();
  }
  for (let r = 0; r <= rows; r++) {
    const y = header + r * (tileH + 34) - 24;
    ctx.beginPath();
    ctx.moveTo(0, y);
    ctx.lineTo(W, y);
    ctx.stroke();
  }
  ctx.fillStyle = '#ffbf77';
  ctx.fillRect(24, 22, 8, 12);
  label(ctx, 0, 34, W, ['ARKIES — INDEPENDENT CAST GEOMETRY PROOF'], {size: 17, color: '#ffbf77'});
  label(ctx, 0, 58, W, ['Every body is generated from that identity\'s own anatomy. Same scale, same light, no textures.'], {size: 12, color: '#bdbacb', weight: 400});
  label(ctx, 0, 76, W, ['Metres, Y up, sole at y = 0. Colour is a review tint, not final wardrobe.'], {size: 12, color: '#8fd0c8', weight: 400});
  const heads = ['Front', 'Side', 'Back', 'Three-quarter', 'Face close-up'];
  for (let c = 0; c < columns; c++) label(ctx, c * tile, header - 8, tile, [heads[c]], {size: 12, color: '#bdbacb', weight: 400});
  for (let r = 0; r < rows; r++) {
    const f = figures[r];
    const y = header + r * (tileH + 34) + tileH + 14;
    label(ctx, 0, y, W, [`${f.identity.name}  ·  ${f.identity.designHeightM.toFixed(2)} m  ·  ${f.built.hash}  ·  ${f.built.vertices} vertices`], {size: 12, color: '#fff1dd'});
  }

  mount.innerHTML = '';
  mount.appendChild(out);
  status.canvas = {width: W, height: H};
  status.ready = true;
  window.__castProof = {status, dataUrl: out.toDataURL('image/png')};
}

try {
  main();
} catch (err) {
  status.errors.push(String(err && err.stack ? err.stack : err));
  const pre = document.createElement('pre');
  pre.id = 'proof-error';
  pre.textContent = status.errors.join('\n\n');
  document.body.appendChild(pre);
  window.__castProof = {status};
}
