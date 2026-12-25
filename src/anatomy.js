// ARKIES independent anatomy builder.
//
// Every identity gets its own body from its own numbers: skull stations, neck,
// torso sections, shoulder and hip width, limb lengths, hand and foot size,
// muscle, belly and stoop. Topology conventions are shared (ring strips, Y up,
// +Z forward, metres), but no vertex comes from another character.
//
// Nothing here reads Krishna's mesh. The approved Krishna GLB stays untouched
// and the studio does not use this builder for Krishna.
//
// Output is a plain non-indexed BufferGeometry in metres, plus measured bounds
// and a geometry hash. It runs in Node with no DOM and no renderer.
import * as T from '../vendor/three.module.min.js';

const round = (n, p = 4) => Math.round(n * 10 ** p) / 10 ** p;
const smooth = (a, b, t) => a + (b - a) * (t * t * (3 - 2 * t));
const clamp01 = (t) => Math.min(1, Math.max(0, t));

// Superellipse ring: exponent e makes a section rounder (2) or boxier (>2).
function ring(cx, y, cz, rx, rz, n = 20, e = 2.4) {
  const out = [];
  for (let i = 0; i < n; i++) {
    const a = (Math.PI * 2 * i) / n;
    const c = Math.cos(a), s = Math.sin(a);
    out.push([
      cx + rx * Math.sign(c) * Math.abs(c) ** (2 / e),
      y,
      cz + rz * Math.sign(s) * Math.abs(s) ** (2 / e),
    ]);
  }
  return out;
}

// Rings can progress in either direction. Test winding against the local radial
// direction, rather than assuming every limb runs from low Y to high Y.
function centerOf(r) {
  return r.reduce((p, v) => p.add(new T.Vector3(...v)), new T.Vector3()).multiplyScalar(1/r.length);
}
function stitch(pos, ringA, ringB) {
  const n = ringA.length;
  const ca = centerOf(ringA), cb = centerOf(ringB);
  for (let i = 0; i < n; i++) {
    const j = (i + 1) % n;
    const a = ringA[i], b = ringA[j], c = ringB[j], d = ringB[i];
    const av = new T.Vector3(...a), bv = new T.Vector3(...b), cv = new T.Vector3(...c);
    const norm = bv.clone().sub(av).cross(cv.clone().sub(av));
    const radial = av.clone().add(bv).add(cv).multiplyScalar(1/3).sub(ca.clone().lerp(cb,1/3));
    if (norm.dot(radial) >= 0) pos.push(...a, ...b, ...c, ...a, ...c, ...d);
    else pos.push(...a, ...c, ...b, ...a, ...d, ...c);
  }
}
function cap(pos, ring, apex, up = true) {
  const n = ring.length, center = centerOf(ring);
  const outward = new T.Vector3(...apex).sub(center);
  if(outward.lengthSq() < 1e-12) outward.set(0, up ? 1 : -1, 0);
  for (let i = 0; i < n; i++) {
    const j = (i + 1) % n;
    const av = new T.Vector3(...ring[i]), bv = new T.Vector3(...ring[j]);
    const norm = bv.clone().sub(av).cross(new T.Vector3(...apex).sub(av));
    if(norm.dot(outward) >= 0) pos.push(...ring[i], ...ring[j], ...apex);
    else pos.push(...ring[j], ...ring[i], ...apex);
  }
}
// Local frames keep cross-sections perpendicular to a tube, including the
// horizontal lips and toes. Transport the previous normal around bends.
function tube(pos, stations, sides = 14, e = 2.2) {
  let prev = null, U = null;
  for(let k = 0; k < stations.length; k++) {
    const [x,y,z,r] = stations[k];
    const p = new T.Vector3(x,y,z);
    const a = new T.Vector3(...stations[Math.max(0,k-1)].slice(0,3));
    const b = new T.Vector3(...stations[Math.min(stations.length-1,k+1)].slice(0,3));
    const axis = b.sub(a).normalize();
    if(axis.lengthSq() < 1e-12) axis.set(0,1,0);
    if(!U) U = Math.abs(axis.x) < 0.8 ? new T.Vector3(1,0,0) : new T.Vector3(0,0,1);
    U = U.clone().addScaledVector(axis, -U.dot(axis));
    if(U.lengthSq() < 1e-10) U = new T.Vector3(0,1,0).addScaledVector(axis,-axis.y);
    if(U.lengthSq() < 1e-10) U = new T.Vector3(0,0,1);
    U.normalize();const V = axis.clone().cross(U).normalize(), next=[];
    for(let n=0;n<sides;n++) {const th=Math.PI*2*n/sides,c=Math.cos(th),d=Math.sin(th);next.push(p.clone().addScaledVector(U,r*Math.sign(c)*Math.abs(c)**(2/e)).addScaledVector(V,r*Math.sign(d)*Math.abs(d)**(2/e)).toArray());}
    if (prev) stitch(pos,prev,next);
    prev = next;
  }
  return prev;
}

// Skull profile: fractions of the head length, from chin (0) to crown (1).
// width/depth are fractions of the identity's own skull width and depth.
const SKULL_STATIONS = [
  [0.00, 0.16, 0.44, 0.010],
  [0.06, 0.46, 0.72, 0.020],
  [0.13, 0.72, 0.86, 0.014],
  [0.23, 0.84, 0.95, 0.006],
  [0.34, 0.94, 1.00, 0.000],
  [0.46, 1.00, 1.00, -0.004],
  [0.58, 0.99, 0.99, -0.008],
  [0.70, 0.93, 0.96, -0.012],
  [0.82, 0.82, 0.90, -0.016],
  [0.91, 0.62, 0.78, -0.020],
  [0.96, 0.36, 0.56, -0.022],
  [1.00, 0.10, 0.22, -0.024],
];

function head(pos, a) {
  const {skull} = a;
  const H = skull.lengthM;
  const halfW = skull.widthM / 2;
  const halfD = skull.depthM / 2;
  const jaw = skull.jawWidthM / 2;
  let prev = null;
  for (const [t, wf, df, zf] of SKULL_STATIONS) {
    const jawBlend = 1 - clamp01((t - 0.02) / 0.20);
    const wx = smooth(halfW * wf, jaw, jawBlend);
    const ridge = skull.browRidgeM * Math.exp(-(((t - 0.60) / 0.10) ** 2));
    const next = ring(0, t * H, skull.depthM * zf + ridge, wx, halfD * df, 22, 2.25);
    if (prev) stitch(pos, prev, next);
    prev = next;
  }
  cap(pos, prev, [0, H, -0.02 * H]);
  return {H};
}

// Nose: own wedge from the identity's nose length and width.
function nose(pos, a) {
  const {skull} = a;
  const y0 = skull.lengthM * 0.38;
  const len = skull.noseLengthM;
  const w = skull.noseWidthM / 2;
  let prev = null;
  for (let i = 0; i <= 4; i++) {
    const t = i / 4;
    const y = y0 + t * len;
    const rr = w * (0.42 + 0.58 * Math.sin(Math.PI * t)) * (1 - 0.25 * t);
    const z = skull.depthM / 2 * 0.92 + Math.sin(Math.PI * t) * 0.012;
    const next = ring(0, y, z, rr, rr * 0.8, 10, 2.0);
    if (prev) stitch(pos, prev, next);
    prev = next;
  }
}

function ears(pos, a) {
  const {skull} = a;
  const halfW = skull.widthM / 2;
  for (const side of [-1, 1]) {
    let prev = null;
    for (let i = 0; i <= 3; i++) {
      const t = i / 3;
      const y = skull.lengthM * (0.44 + 0.14 * t);
      const rr = 0.010 * (1 - 0.35 * t);
      const next = ring(side * (halfW + 0.004), y, -0.008 - 0.012 * t, rr, rr * 1.5, 8, 1.8);
      if (prev) stitch(pos, prev, next);
      prev = next;
    }
  }
}

// Organic facial details: eye orbits, eyeballs, lids, brows, lips, nose bridge.
function faceOrgans(pos, a) {
  const {skull} = a;
  const H = skull.lengthM;
  const halfW = skull.widthM / 2;
  const halfD = skull.depthM / 2;
  const eyeY = H * 0.56;
  const eyeSpacing = skull.eyeSpacingM;
  const eyeRad = 0.011 + 0.0015 * (skull.widthM / 0.15);
  for (const side of [-1, 1]) {
    const ex = side * eyeSpacing * 0.5;
    const ez = halfD * 0.86;
    // Eyeball sphere (small).
    const rings = [];
    for (let i = 0; i <= 6; i++) {
      const t = i / 6;
      const y = eyeY + Math.cos(Math.PI * t) * eyeRad * 0.6;
      const r = eyeRad * Math.sin(Math.PI * t);
      if (r < 0.001) continue;
      rings.push(ring(ex, y, ez, r, r * 0.9, 10, 2.0));
    }
    for (let i = 0; i < rings.length - 1; i++) stitch(pos, rings[i], rings[i + 1]);
    // Upper and lower lids as thin tubes.
    const lidStations = [];
    for (let i = 0; i <= 4; i++) {
      const t = i / 4;
      const ang = Math.PI * t;
      lidStations.push([ex + Math.cos(ang) * eyeRad * 1.15, eyeY + Math.sin(ang) * eyeRad * 0.35, ez + 0.006, 0.0025]);
    }
    tube(pos, lidStations, 6, 1.8);
    // Brow ridge.
    const browStations = [];
    for (let i = 0; i <= 5; i++) {
      const t = i / 5;
      browStations.push([ex * (0.6 + 0.4 * t) + side * 0.004, eyeY + 0.018 + 0.006 * Math.sin(Math.PI * t), ez + 0.002, 0.0035]);
    }
    tube(pos, browStations, 6, 2.0);
  }
  // Lips: upper and lower as thin boxes/tubes.
  const mouthY = H * 0.24;
  const lipW = skull.jawWidthM * 0.34;
  for (const [dy, thick] of [[0.004, 0.003], [-0.004, 0.0025]]) {
    const st = [];
    for (let i = 0; i <= 6; i++) {
      const t = i / 6;
      const x = (t * 2 - 1) * lipW;
      st.push([x, mouthY + dy, halfD * 0.94, thick]);
    }
    tube(pos, st, 8, 2.0);
  }
  // Nose bridge ridge (thin tube along top of nose).
  const bridge = [];
  for (let i = 0; i <= 3; i++) {
    const t = i / 3;
    bridge.push([0, skull.lengthM * 0.38 + t * skull.noseLengthM * 0.4, halfD * 0.88 + 0.004, 0.0025]);
  }
  tube(pos, bridge, 6, 1.8);
}

function torso(pos, a) {
  const {torso, neck} = a;
  const L = torso.lengthM;
  const hipY = a.limbs.legLengthM;
  const sections = [
    [0.00, torso.hipWidthM / 2 * 0.98, torso.chestDepthM * 0.44],
    [0.18, torso.waistWidthM / 2 * 1.02, torso.chestDepthM * 0.42],
    [0.38, torso.waistWidthM / 2, torso.chestDepthM * 0.44],
    [0.56, torso.waistWidthM / 2 * 1.10, torso.chestDepthM * 0.50],
    [0.74, torso.shoulderWidthM / 2 * 0.90, torso.chestDepthM * 0.54],
    [0.88, torso.shoulderWidthM / 2 * 0.99, torso.chestDepthM * 0.50],
    [1.00, torso.shoulderWidthM / 2 * 0.84, torso.chestDepthM * 0.42],
  ];
  let prev = null;
  for (const [t, rx, rz] of sections) {
    const belly = torso.belly * Math.exp(-(((t - 0.30) / 0.22) ** 2));
    const y = hipY + t * L;
    const next = ring(0, y, rz * belly * 0.55, rx * (1 + belly * 0.10), rz * (1 + belly * 0.34), 24, 2.7);
    if (prev) stitch(pos, prev, next);
    prev = next;
  }
  const shoulderY = hipY + L;
  const neckTop = shoulderY + neck.lengthM;
  const neckEnd = tube(pos, [
    [0, shoulderY - 0.010, -0.004, neck.widthM * 0.66],
    [0, shoulderY + neck.lengthM * 0.55, -0.002, neck.widthM * 0.55],
    [0, neckTop, 0, neck.widthM * 0.52],
  ], 16, 2.3);
  cap(pos, neckEnd, [0, neckTop + 0.004, 0]);
  return {hipY, shoulderY, neckTop};
}

function limbTube(pos, from, to, r0, r1, bend, sides = 12) {
  const stations = [];
  const n = 5;
  for (let i = 0; i <= n; i++) {
    const t = i / n;
    const x = smooth(from[0], to[0], t);
    const y = smooth(from[1], to[1], t) + Math.sin(Math.PI * t) * bend[1];
    const z = smooth(from[2], to[2], t) + Math.sin(Math.PI * t) * bend[0];
    stations.push([x, y, z, smooth(r0, r1, t)]);
  }
  tube(pos, stations, sides, 2.1);
  return stations;
}

function arm(pos, a, side, hipY) {
  const {torso, limbs} = a;
  const shoulderY = hipY + torso.lengthM * 0.93;
  const sx = side * (torso.shoulderWidthM / 2 - 0.012);
  const upper = limbs.upperArmM;
  const fore = limbs.forearmM;
  const rUpper = 0.040 + 0.030 * torso.muscle + 0.004 * (a.weightKg / 70);
  const rFore = 0.030 + 0.020 * torso.muscle + 0.003 * (a.weightKg / 70);
  const elbow = [sx + side * upper * 0.05, shoulderY - upper * 0.96, 0.004];
  const wrist = [elbow[0] + side * fore * 0.02, elbow[1] - fore * 0.97, 0.012];
  limbTube(pos, [sx, shoulderY, 0], elbow, rUpper, rFore, [0.004, 0.004]);
  limbTube(pos, elbow, wrist, rFore, 0.026, [0.006, 0.002]);
  hand(pos, a, side, wrist);
  return {shoulder:[sx, shoulderY, 0], elbow, wrist};
}

// Hands: palm block + 5 jointed fingers (3 segments each) + 2-segment thumb
// with knuckle bulges and a thumb base.
function hand(pos, a, side, wrist) {
  const {handLengthM, handWidthM} = a.limbs;
  const palmLen = handLengthM * 0.54;
  const thick = 0.020 + 0.008 * a.torso.muscle;
  const [wx, wy, wz] = wrist;
  // Palm block.
  const palm = [];
  for (const [dy, w] of [[0, handWidthM / 2], [-palmLen, handWidthM / 2 * 1.04]]) {
    palm.push([
      [wx - w, wy + dy, wz - thick / 2],
      [wx + w, wy + dy, wz - thick / 2],
      [wx + w, wy + dy, wz + thick / 2],
      [wx - w, wy + dy, wz + thick / 2],
    ]);
  }
  const [top, bottom] = palm;
  const quad = (p0, p1, p2, p3) => {
    pos.push(...p0, ...p1, ...p2, ...p0, ...p2, ...p3);
  };
  quad(top[0], top[1], top[2], top[3]);
  quad(bottom[3], bottom[2], bottom[1], bottom[0]);
  for (let i = 0; i < 4; i++) {
    const j = (i + 1) % 4;
    quad(top[i], top[j], bottom[j], bottom[i]);
  }
  // Thumb base bulge.
  const thumbBase = [wx + side * handWidthM * 0.48, wy - palmLen * 0.25, wz + thick * 0.6];
  cap(pos, ring(thumbBase[0], thumbBase[1], thumbBase[2], 0.012, 0.010, 8, 2.0), [thumbBase[0] + side * 0.006, thumbBase[1] - 0.008, thumbBase[2] + 0.004]);
  const fingerLen = handLengthM - palmLen;
  const fingerRad = 0.0085 + 0.0022 * a.torso.muscle;
  const lengths = [0.86, 1.0, 0.95, 0.78];
  for (let f = 0; f < 4; f++) {
    const fx = wx + (f - 1.5) * (handWidthM * 0.24) + side * 0.001 * (f - 1.5);
    const len = fingerLen * lengths[f];
    const seg = len / 3;
    const x0 = fx, y0 = wy - palmLen, z0 = wz + 0.002;
    const j1 = [x0 + side * 0.002, y0 - seg, z0 + 0.004];
    const j2 = [j1[0] + side * 0.002, j1[1] - seg, z0 + 0.006];
    const tip = [j2[0] + side * 0.003, j2[1] - seg, z0 + 0.008];
    // knuckle bulge at base
    cap(pos, ring(x0, y0, z0, fingerRad * 1.25, fingerRad * 1.15, 7, 2.0), [x0, y0 - 0.004, z0 + 0.003]);
    limbTube(pos, [x0, y0, z0], j1, fingerRad, fingerRad * 0.92, [0.002, 0], 7);
    cap(pos, ring(j1[0], j1[1], j1[2], fingerRad * 0.95, fingerRad * 0.9, 7, 2.0), [j1[0], j1[1] - 0.003, j1[2] + 0.002]);
    limbTube(pos, j1, j2, fingerRad * 0.92, fingerRad * 0.84, [0.002, 0], 7);
    cap(pos, ring(j2[0], j2[1], j2[2], fingerRad * 0.88, fingerRad * 0.82, 7, 2.0), [j2[0], j2[1] - 0.003, j2[2] + 0.002]);
    limbTube(pos, j2, tip, fingerRad * 0.84, fingerRad * 0.72, [0.002, 0], 7);
  }
  // Thumb: 2 segments.
  const thumbStart = [wx + side * handWidthM * 0.52, wy - palmLen * 0.35, wz + 0.004];
  const t1 = [thumbStart[0] + side * fingerLen * 0.30, thumbStart[1] - fingerLen * 0.26, wz + 0.012];
  const t2 = [t1[0] + side * fingerLen * 0.20, t1[1] - fingerLen * 0.26, wz + 0.020];
  cap(pos, ring(thumbStart[0], thumbStart[1], thumbStart[2], fingerRad * 1.2, fingerRad * 1.0, 7, 2.0), [thumbStart[0] + side * 0.004, thumbStart[1] - 0.003, thumbStart[2] + 0.003]);
  limbTube(pos, thumbStart, t1, fingerRad * 1.15, fingerRad * 0.95, [0.004, 0], 7);
  cap(pos, ring(t1[0], t1[1], t1[2], fingerRad * 1.0, fingerRad * 0.9, 7, 2.0), [t1[0] + side * 0.003, t1[1] - 0.003, t1[2] + 0.002]);
  limbTube(pos, t1, t2, fingerRad * 0.95, fingerRad * 0.85, [0.004, 0], 7);
}

function leg(pos, a, side) {
  const {limbs, torso} = a;
  const hipY = limbs.legLengthM;
  const hx = side * torso.hipWidthM * 0.26;
  const kneeY = limbs.thighM;
  const ankleY = Math.max(0.055, kneeY - limbs.shinM);
  const rThigh = 0.055 + 0.030 * torso.muscle + 0.010 * (a.weightKg / 70);
  const rCalf = 0.042 + 0.022 * torso.muscle + 0.008 * (a.weightKg / 70);
  limbTube(pos, [hx, hipY, 0], [hx * 1.04, kneeY, 0.006], rThigh, rCalf, [0.004, 0]);
  limbTube(pos, [hx * 1.04, kneeY, 0.006], [hx * 1.06, ankleY, 0.004], rCalf, 0.026, [0.004, 0]);
  foot(pos, a, [hx * 1.06, ankleY, 0.004], side);
  return {hip:[hx,hipY,0], knee:[hx*1.04,kneeY,0.006], ankle:[hx*1.06,ankleY,0.004]};
}

// Feet: body + toes + arch.
function foot(pos, a, ankle, side) {
  const {footLengthM, footWidthM} = a.limbs;
  const [ax, ay, az] = ankle;
  const halfW = footWidthM / 2;
  const heel = -footLengthM * 0.24;
  const toe = footLengthM * 0.76;
  const soleY = 0;
  const rings = [
    [heel, halfW * 0.72, ay * 0.22],
    [heel * 0.2, halfW, ay * 0.75],
    [toe * 0.45, halfW * 0.94, ay * 0.35],
    [toe, halfW * 0.62, 0.012],
  ];
  let prev = null;
  for (const [z, w, top] of rings) {
    const y = soleY;
    const pts = [
      [ax - w, y, az + z],
      [ax + w, y, az + z],
      [ax + w * 0.86, y + top, az + z],
      [ax - w * 0.86, y + top, az + z],
    ];
    const next = pts;
    if (prev) {
      for (let i = 0; i < 4; i++) {
        const j = (i + 1) % 4;
        pos.push(...prev[i], ...prev[j], ...next[j], ...prev[i], ...next[j], ...next[i]);
      }
    }
    prev = next;
  }
  // Heel cap.
  cap(pos, [[ax - halfW * 0.72, soleY, az + heel], [ax + halfW * 0.72, soleY, az + heel], [ax + halfW * 0.6, soleY + rings[0][2], az + heel], [ax - halfW * 0.6, soleY + rings[0][2], az + heel]], [ax, soleY + rings[0][2] * 0.5, az + heel - 0.004], false);
  // Toes: five small tubes.
  const toeRad = 0.009 + 0.002 * (a.weightKg / 70);
  for (let t = 0; t < 5; t++) {
    const tx = ax + (t - 2) * (footWidthM * 0.18);
    const tz = az + toe * 0.7 + (t === 0 || t === 4 ? -0.012 : 0);
    const endz = tz + footLengthM * 0.18;
    limbTube(pos, [tx, soleY + 0.006, tz], [tx, soleY + 0.004, endz], toeRad, toeRad * 0.7, [0, 0], 6);
  }
  // Arch: a tube along the medial side.
  const sgn = side > 0 ? 1 : -1;
  const arch2 = [];
  for (let i = 0; i <= 4; i++) {
    const t = i / 4;
    arch2.push([ax + sgn * footWidthM * 0.15, soleY + 0.012 + 0.018 * Math.sin(Math.PI * t), az + heel + (toe - heel) * t, 0.010]);
  }
  tube(pos, arch2, 8, 2.0);
}

// Independent wardrobe block-out details, not skin/cloth binding. Sculpted
// strands and drapes remain separate material regions for future rig QA.
function oval(pos, c, scale, n=16) {
  let prev=null;
  for(let j=1;j<10;j++) {const t=Math.PI*j/10, r=Math.sin(t);const q=ring(c[0],c[1]-Math.cos(t)*scale[1],c[2],scale[0]*r,scale[2]*r,n,2);if(prev)stitch(pos,prev,q);else cap(pos,q,[c[0],c[1]-scale[1],c[2]],false);prev=q;}
  cap(pos,prev,[c[0],c[1]+scale[1],c[2]]);
}
function hair(pos, a) {
  const H=a.skull.lengthM, w=a.skull.widthM/2, d=a.skull.depthM/2;
  const style=a.hair.toLowerCase();const old=!!a.ageMarks?.whiteHair;
  // Match skull stations, so the hair sits on the head rather than a hovering disk.
  const roundTop=style.includes('wave')||style.includes('curl');
  const hairline=old?.72:.75;
  let prev=null;
  for(let j=0;j<=10;j++){
    const t=j/10, y=H*(hairline+(1-hairline)*t)+(.012+.006*t), r=Math.sqrt(Math.max(.002,1-t*t));
    const next=ring(0,y,-.009,w*(.91-.05*(old?1:0))*r,d*.93*r,32,2.1);if(prev)stitch(pos,prev,next);prev=next;
  }
  cap(pos,prev,[0,H+.025,-.009]);
  if(roundTop){for(let j=0;j<3;j++)for(let k=0;k<9;k++){
    const th=(k/9)*Math.PI*2 + j*.25, v=1-j*.22;
    oval(pos,[Math.cos(th)*w*.73*v,H*(.83+j*.075),Math.sin(th)*d*.66*v-.01],[.017,.016,.017],8);
  }} else if(style.includes('bun')||style.includes('bound')||style.includes('topknot')){
    const top=style.includes('topknot');oval(pos,[0,H*(top?1.02:.68),top?-.037:-d*.9],[w*.62,H*.13,d*.50],16);
  } else if(style.includes('braid')){
    for(let j=0;j<10;j++) oval(pos,[.006*Math.sin(j*2),H*.70-j*.024,-d*.90-j*.003],[.018-j*.0009,.019,.015],10);
  }
  const scalpEnd=pos.length;
  if(style.includes('beard')||style.includes('stubble')){
    // Separate chin and jaw masses for Tata; no beard on Lakshmi.
    for(const side of [-1,1]) oval(pos,[side*a.skull.jawWidthM*.25,H*.145,d*.75],[.020,.035,.018],12);
    oval(pos,[0,H*.055,d*.80],[a.skull.jawWidthM*.42,H*.18,.025],16);
  }
  return scalpEnd;
}
function cloth(pos,a,phase) {
  const {torso,limbs}=a, hip=limbs.legLengthM,L=torso.lengthM;
  const style=a.costume.toLowerCase();const sari=style.includes('sari');
  if(phase==='lower'){
    // Pleated lower wrap with a closed waist seam; sari shell reaches lower calves.
    const bottom=sari?Math.max(.12,limbs.thighM*.42):Math.max(.18,limbs.thighM*.90);
    let prev=null;
    for(let j=0;j<=10;j++){
      const t=j/10,y=bottom+(hip-bottom)*t;const rx=torso.hipWidthM*.57*(1+.12*Math.sin(Math.PI*t)),rz=torso.chestDepthM*.54;
      const pts=ring(0,y,.006,rx,rz,48,2.1).map((v,k)=>{const pleat=1+.04*Math.sin(k*Math.PI/3)*(1-t);return [v[0]*pleat,v[1],.006+(v[2]-.006)*pleat];});if(prev)stitch(pos,prev,pts);prev=pts;
    }
    return;
  }
  if(style.includes('vest')&&!sari){let prev=null;for(let j=0;j<=8;j++){const t=j/8,y=hip+L*(.08+.88*t),r=torso.waistWidthM*.51+(torso.shoulderWidthM-torso.waistWidthM)*.42*Math.sin(Math.PI*t/2);const next=ring(0,y,.008,r,torso.chestDepthM*(.46+.05*t),32,2.1);if(prev)stitch(pos,prev,next);prev=next;}}
  // Draped diagonal shoulder cloth, visibly distinct from the vest shell.
  const sw=torso.shoulderWidthM*.5,front=torso.chestDepthM*.52;
  const wrapWidth=sari?torso.waistWidthM*.52:torso.waistWidthM*.28;
  let prev=null;
  for(let j=0;j<=20;j++){
    const t=j/20, y=hip+L*(.15+.83*t),x=sw*(t*1.45-.65),z=front+.014+.006*Math.sin(Math.PI*t);
    const row=[];for(let k=0;k<=6;k++){const u=k/6-.5;row.push([x+u*wrapWidth,y-u*.022,z+.005*Math.cos(u*Math.PI*4)]);}
    if(prev)for(let k=0;k<6;k++){const A=prev[k],B=prev[k+1],C=row[k+1],D=row[k];pos.push(...A,...B,...C,...A,...C,...D);}prev=row;
  }
}

// Rotation about X for stoop: applied to the whole upper body.
function applyStoop(pos, deg, pivotY) {
  if (!deg) return;
  const r = (deg * Math.PI) / 180;
  const c = Math.cos(r), s = Math.sin(r);
  for (let i = 0; i < pos.length; i += 3) {
    const y = pos[i + 1] - pivotY;
    const z = pos[i + 2];
    pos[i + 1] = pivotY + y * c - z * s;
    pos[i + 2] = y * s + z * c;
  }
}

// Rig joint positions for this identity (metres, Y up). Bind targets for the
// 47-bone skeleton; positions are derived from the authored anatomy so each
// identity carries its own rig, not Krishna's.
function rigJoints(profile, torsoInfo, arms, legs) {
  const {skull, torso, limbs} = profile;
  const hipY = limbs.legLengthM;
  const shoulderY = torsoInfo.shoulderY;
  const neckTop = torsoInfo.neckTop;
  const j = [];
  const add = (name, x, y, z) => j.push({name, x: +x.toFixed(4), y: +y.toFixed(4), z: +z.toFixed(4)});
  add('Pelvis', 0, hipY, 0);
  add('Spine', 0, hipY + torso.lengthM * 0.35, 0);
  add('Chest', 0, shoulderY, 0);
  add('Neck', 0, neckTop, 0);
  add('Head', 0, neckTop + skull.lengthM * 0.5, 0);
  for (let k=0;k<2;k++) {
    const side = k ? 'Right' : 'Left', arm = arms[k], leg = legs[k];
    for (const [name, v] of [['Shoulder',arm.shoulder],['Elbow',arm.elbow],['Wrist',arm.wrist],['Hip',leg.hip],['Knee',leg.knee],['Ankle',leg.ankle]]) add(side+name,...v);
  }
  return j;
}

export function buildAnatomy(profile) {
  if (!profile?.skull || !profile?.limbs) throw Error('buildAnatomy needs a full anatomy profile');
  const pos = [];
  const torsoInfo = torso(pos, profile);
  const armL = arm(pos, profile, -1, torsoInfo.hipY);
  const armR = arm(pos, profile, 1, torsoInfo.hipY);
  const headStart = pos.length;
  head(pos, profile);
  nose(pos, profile);
  ears(pos, profile);
  faceOrgans(pos, profile);
  const hairStart = pos.length;
  const scalpEnd=hair(pos, profile);
  // Lift the head onto the neck.
  const headLift = torsoInfo.neckTop - profile.skull.lengthM * 0.0;
  for (let i = headStart; i < pos.length; i += 3) pos[i + 1] += headLift;
  const hairEnd = pos.length;
  const clothStart = pos.length;
  cloth(pos, profile, "upper");
  const clothEnd = pos.length;
  // Rotate torso/head/arms/clothing together; keep planted legs unrotated.
  applyStoop(pos, profile.ageMarks?.stoopDeg ?? 0, torsoInfo.hipY);
  const lowerClothStart=pos.length; cloth(pos, profile, "lower"); const lowerClothEnd=pos.length;
  const legL = leg(pos, profile, -1);
  const legR = leg(pos, profile, 1);

  // Fit to the identity's declared stature. Proportions are already its own;
  // this only closes the small gap between authored segment lengths and the
  // design height, so the sole sits at y = 0 and the crown reaches heightM.
  let minY = Infinity, maxY = -Infinity;
  for (let i = 1; i < pos.length; i += 3) {
    if (pos[i] < minY) minY = pos[i];
    if (pos[i] > maxY) maxY = pos[i];
  }
  const naturalHeightM = maxY - minY;
  const fit = profile.heightM / naturalHeightM;
  for (let i = 0; i < pos.length; i += 3) {
    pos[i] *= fit;
    pos[i + 1] = (pos[i + 1] - minY) * fit;
    pos[i + 2] *= fit;
  }

  const flat = Float32Array.from(pos);
  const geometry = new T.BufferGeometry();
  geometry.setAttribute('position', new T.Float32BufferAttribute(flat, 3));
  geometry.computeVertexNormals();
  const normal = geometry.getAttribute('normal'), sums = new Map(), keys=[];
  for(let i=0;i<flat.length;i+=3){const key=Array.from(flat.slice(i,i+3),v=>Math.round(v*1e5)).join(',');keys.push(key);const value=new T.Vector3(normal.getX(i/3),normal.getY(i/3),normal.getZ(i/3));if(sums.has(key))sums.get(key).add(value);else sums.set(key,value);}
  keys.forEach((key,i)=>{const n=sums.get(key);if(n.lengthSq()>1e-12){n.normalize();normal.setXYZ(i,n.x,n.y,n.z);}});normal.needsUpdate=true;
  geometry.computeBoundingBox();

  const box = geometry.boundingBox;
  const bounds = {
    min: [round(box.min.x), round(box.min.y), round(box.min.z)],
    max: [round(box.max.x), round(box.max.y), round(box.max.z)],
    height: round(box.max.y - box.min.y),
    width: round(box.max.x - box.min.x),
    depth: round(box.max.z - box.min.z),
  };
  const hash = geometryHash(flat);
  const joints = rigJoints(profile, torsoInfo, [armL,armR], [legL,legR]).map((k) => {
    const point=[k.x,k.y,k.z];
    if(!/Hip|Knee|Ankle/.test(k.name)) applyStoop(point,profile.ageMarks?.stoopDeg ?? 0,torsoInfo.hipY);
    return {name:k.name,x:point[0]*fit,y:(point[1]-minY)*fit,z:point[2]*fit};
  });
  // The marker list is NOT a skinned rig. Keep material ranges explicit for QA.
  const regions={scalp:[hairStart/3,scalpEnd/3],hair:[hairStart/3,hairEnd/3],cloth:[clothStart/3,clothEnd/3],lowerCloth:[lowerClothStart/3,lowerClothEnd/3]};
  return {geometry, positions: flat, vertices: flat.length / 3, bounds, hash, naturalHeightM: round(naturalHeightM), fit: round(fit, 4), rig: joints, regions};
}

// Stable FNV-1a hash over the rounded vertex positions, plus the vertex count.
export function geometryHash(positions) {
  let h = 0x811c9dc5;
  for (let i = 0; i < positions.length; i++) {
    const q = Math.round(positions[i] * 10000);
    h ^= q & 0xff; h = Math.imul(h, 0x01000193);
    h ^= (q >>> 8) & 0xff; h = Math.imul(h, 0x01000193);
    h ^= (q >>> 16) & 0xff; h = Math.imul(h, 0x01000193);
    h ^= (q >>> 24) & 0xff; h = Math.imul(h, 0x01000193);
  }
  const n = positions.length / 3;
  return `fnv1a:${(h >>> 0).toString(16).padStart(8, '0')}:${n}`;
}

// Independent face comparison: same-scale silhouette samples. Two identities
// must differ here as well as in the hash.
export function silhouetteSamples(positions, samples = 24) {
  let minY = Infinity, maxY = -Infinity;
  for (let i = 1; i < positions.length; i += 3) {
    if (positions[i] < minY) minY = positions[i];
    if (positions[i] > maxY) maxY = positions[i];
  }
  const out = new Array(samples).fill(0);
  const step = (maxY - minY) / samples;
  for (let i = 0; i < positions.length; i += 3) {
    const band = Math.min(samples - 1, Math.max(0, Math.floor((positions[i + 1] - minY) / step)));
    const r = Math.hypot(positions[i], positions[i + 2]);
    if (r > out[band]) out[band] = r;
  }
  return out.map((v) => round(v, 3));
}
