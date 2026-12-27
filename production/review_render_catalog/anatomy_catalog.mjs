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
import * as T from '../../vendor/three.module.min.js';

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

function stitch(pos, ringA, ringB) {
  const n = ringA.length;
  for (let i = 0; i < n; i++) {
    const j = (i + 1) % n;
    const a = ringA[i], b = ringA[j], c = ringB[j], d = ringB[i];
    pos.push(...a, ...b, ...c, ...a, ...c, ...d);
  }
}

function cap(pos, ring, apex, up = true) {
  const n = ring.length;
  for (let i = 0; i < n; i++) {
    const j = (i + 1) % n;
    if (up) pos.push(...ring[i], ...ring[j], ...apex);
    else pos.push(...ring[j], ...ring[i], ...apex);
  }
}

// Tube along a polyline with per-station radius, used for neck and limbs.
function tube(pos, stations, sides = 14, e = 2.2) {
  let prev = null;
  for (const [x, y, z, r] of stations) {
    const next = ring(x, y, z, r, r, sides, e);
    if (prev) stitch(pos, prev, next);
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
 const marks=[];const mark=(kind,start)=>marks.push([kind,start,pos.length]);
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
    const eyeStart=pos.length; const rings = [];
    for (let i = 0; i <= 6; i++) {
      const t = i / 6;
      const y = eyeY + Math.cos(Math.PI * t) * eyeRad * 0.6;
      const r = eyeRad * Math.sin(Math.PI * t);
      if (r < 0.001) continue;
      rings.push(ring(ex, y, ez, r, r * 0.9, 10, 2.0));
    }
    for (let i = 0; i < rings.length - 1; i++) stitch(pos, rings[i], rings[i + 1]);mark('eye',eyeStart);
    // Upper and lower lids as thin tubes.
    const lidStations = [];
    for (let i = 0; i <= 4; i++) {
      const t = i / 4;
      const ang = Math.PI * t;
      lidStations.push([ex + Math.cos(ang) * eyeRad * 1.15, eyeY + Math.sin(ang) * eyeRad * 0.35, ez + 0.006, 0.0025]);
    }
    {let p=pos.length;tube(pos, lidStations, 6, 1.8);mark('lid',p);}
    // Brow ridge.
    const browStations = [];
    for (let i = 0; i <= 5; i++) {
      const t = i / 5;
      browStations.push([ex * (0.6 + 0.4 * t) + side * 0.004, eyeY + 0.018 + 0.006 * Math.sin(Math.PI * t), ez + 0.002, 0.0035]);
    }
    {let p=pos.length;tube(pos, browStations, 6, 2.0);mark('brow',p);}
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
    {let p=pos.length;tube(pos, st, 8, 2.0);mark('lip',p);}
  }
  // Nose bridge ridge (thin tube along top of nose).
  const bridge = [];
  for (let i = 0; i <= 3; i++) {
    const t = i / 3;
    bridge.push([0, skull.lengthM * 0.38 + t * skull.noseLengthM * 0.4, halfD * 0.88 + 0.004, 0.0025]);
  }
  tube(pos, bridge, 6, 1.8);
 return marks;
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
  return {wrist};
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
  cap(pos, ring(thumbStart[0], thumbStart[1], thumbStart[2], fingerRad * 1.2, fingerRad * 1.0, 7, 2.0), [thumbStart[0] + side * 0.004, thumbStart[1] - 0.004, thumbStart[2] + 0.003]);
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
  return {ankleY};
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

// Hair: per-identity cap + locks based on skull size and hair string.
// Role-specific editable native blockout geometry. Use canonical cast ids instead
// of copying Krishna/one generic vest. Hair coordinates local to skull and are
// lifted with head. This is construction geometry, not finished sculpt.
function hair(pos, a) {
  const q=a.castId,H=a.skull.lengthM,W=a.skull.widthM/2,D=a.skull.depthM/2;
  const shape = a.hairShape || {
    krishna: 'knot', shiva: 'curl', tata: 'elder-crop', ila: 'braid',
    karthik: 'neat', kalanemi: 'crown', vishakha: 'veil',
    lakshmi: 'bun', devadatta: 'warrior', dronavarma: 'silver-crop',
    guru: 'small-knot', boy: 'tuft', student: 'short', villager: 'part'
  }[q];
  if(!shape)throw Error('No independently specified native hair design: '+q);
  // Crown from the head profile, not a ring floating above it.
  let pr=null; const sections = shape.includes('crop') ? [0.67,.75,.85,.95,.99] : [.61,.72,.84,.95,1.01];
  for(const t of sections){
    const rx=W*(.9+.10*Math.sin(Math.PI*(t-.61)/.40))*(1-.72*Math.max(0,(t-.88)/.13));
    const r=ring(0,H*t,-.004,Math.max(.003,rx),Math.max(.004,D*(.97-.65*Math.max(0,(t-.87)/.14))),24,2.1);
    if(pr)stitch(pos,pr,r);pr=r;
  }
  cap(pos,pr,[0,H*1.04,-.004]);
  if(shape==='knot'||shape==='small-knot'||shape==='bun'){
    const y=shape==='bun'?H*.45:H*1.1,z=shape==='bun'?-D*.89:-D*.06;
    let prev=null;
    for(let j=0;j<=8;j++){const t=j/8,rad=(shape==='bun'?.045:.034)*Math.sin(Math.PI*t);if(rad<.0005)continue;
      const rr=ring(0,y+(t-.5)*.075,z,rad,rad*.80,18,2);
      if(prev)stitch(pos,prev,rr);prev=rr;}
    if(prev)cap(pos,prev,[0,y+.04,z]);
  } else if(shape==='braid'){
    let prev=null;
    for(let j=0;j<=34;j++){const t=j/34, y=H*.60-.39*t, r=.016*(1-.38*t);
      const rr=ring(.015*Math.sin(t*2),y,-D*.91-.022*t,r,r*.88,12,2);
      if(prev)stitch(pos,prev,rr);prev=rr;}
  } else if(shape==='pigtails'){
    for(let side of [-1,1]){let prev=null;for(let j=0;j<=20;j++){let t=j/20;let r=.015*(1-.5*t);let rr=ring(side*(W*.78+.012*Math.sin(t*2)),H*.79-H*.90*t,-D*.49-.045*t,r,r*.8,12,2);if(prev)stitch(pos,prev,rr);prev=rr}}
  } else if(['hood','turban','wrap','longwrap','band'].includes(shape)){
    let prev=null;const ext=shape==='hood'?1.20:shape==='turban'?1.13:1.04;
    const zs=shape==='hood'?[-.01,-.008,-.01,-.016]:[0,0,-.002,-.004];
    for(let j=0;j<4;j++){const t=j/3;const base=shape==='band'?.67:shape==='hood'?.52:.72;let rr=ring(0,H*(base+.27*t),zs[j],W*ext*(1-.31*t*t),D*ext*(1-.35*t*t),24,2.2);if(prev)stitch(pos,prev,rr);prev=rr}
    if(shape==='hood'||shape==='longwrap'){let prev=null;for(let j=0;j<10;j++){let t=j/9;let rr=ring(W*.64,H*.70-H*1.1*t,-D*.77-.045*t,.013*(1-.45*t),.016*(1-.3*t),14,2);if(prev)stitch(pos,prev,rr);prev=rr}}
  } else if(shape==='crown'){
    let pr2=null;
    for(let j=0;j<=4;j++){const t=j/4;const r=ring(0,H*(.80+.29*t),-.005,W*(1.10+.12*t),D*(1.08+.1*t),12,3);
      for(let k=0;k<r.length;k++)if(j===4&&k%2===0)r[k][1]+=.025;
      if(pr2)stitch(pos,pr2,r);pr2=r;}
  } else {
    const locks=shape==='curl'?13:shape==='veil'?4:shape.includes('crop')?5:8;
    for(let k=0;k<locks;k++){
      const theta=2*Math.PI*k/locks, x=Math.cos(theta)*W*.82,z=Math.sin(theta)*D*.75;
      const len=shape==='veil'?H*.56:shape==='curl'?H*.27:shape==='tuft'?H*.18:H*.14;
      tube(pos,[[x,H*.91,z,.011],[x*.98,H*.91-len*.46,z-.005,.009],[x*.85,H*.91-len,z-.012,.004]],8,2);
    }
  }
}
function rawRibbon(pos, points, width, depth=.003) {
 let prev=null;
 for(let j=0;j<points.length;j++){
   const [x,y,z]=points[j];const w=width*(.87+.13*Math.sin(Math.PI*j/(points.length-1)));
   const aa=[[x-w/2,y,z],[x+w/2,y,z],[x+w/2,y,z+depth],[x-w/2,y,z+depth]];
   if(prev){for(let k=0;k<4;k++){let l=(k+1)%4; pos.push(...prev[k],...prev[l],...aa[l],...prev[k],...aa[l],...aa[k])}}
   prev=aa;
 }
}
function cloth(pos,a) {
  const {torso,limbs}=a, id=a.castId, hip=limbs.legLengthM,L=torso.lengthM;
  const styles={
   krishna:'vest-dhoti', shiva:'angavastram-dhoti', tata:'bare-shoulder-dhoti', ila:'movement-wrap',
   karthik:'gold-armour-tunic', kalanemi:'long-hollow-robe', vishakha:'scale-armor', lakshmi:'sari',
   devadatta:'war-cloak', dronavarma:'stiff-robe', guru:'plain-teacher', boy:'short-tunic',
   student:'academy-tunic',villager:'farmer-dhoti'
  };
  const style=a.clothStyle || styles[id];if(!style)throw Error('Missing own wardrobe: '+id);
  const marks=[];
  function shell(sections, sides=28){const start=pos.length;
   let prev=null;for(const [cx,y,rx,rz,z] of sections){const rr=ring(cx,y,z,rx,rz,sides,2.15);if(prev)stitch(pos,prev,rr);prev=rr;}
  marks.push(['shell',start,pos.length]);}
  function ribbon(pos,points,width,depth){let start=pos.length;rawRibbon(pos,points,width,depth);marks.push(['ribbon',start,pos.length]);}
  const sw=torso.shoulderWidthM*.5,hw=torso.hipWidthM*.5,cd=torso.chestDepthM*.5;
  const waist=hip+L*.17;
  const long=['long-hollow-robe','stiff-robe','war-cloak','sari','frock','delegate-robe','scribe-robe','patient-robe','king-robe','wind-robe','healer-robe','mountain-robe','traveller-robe','gatekeeper-robe','spy-robe'].includes(style);
  const armored=['gold-armour-tunic','scale-armor','guard-armour'].includes(style);
  if(long){
    const flare=({'long-hollow-robe':1.65,'war-cloak':1.4,'frock':1.60,'delegate-robe':1.24,'scribe-robe':1.02,'patient-robe':1.18,'king-robe':1.55,'wind-robe':1.44,'healer-robe':1.16,'mountain-robe':1.30,'traveller-robe':1.20,'gatekeeper-robe':1.15,'spy-robe':1.04})[style]||1.14;
    const hem=style==='sari'?.07:style==='frock'?hip*.45:style==='scribe-robe'?hip*.29:style==='gatekeeper-robe'?hip*.18:.10;
    shell([[0,hem,hw*flare,cd*1.18,0],[0,hip*.54,hw*1.20,cd*1.11,0],[0,hip,hw*1.1,cd*1.1,0],[0,waist,hw*.96,cd*1.03,0],[0,hip+L*.6,sw*.88,cd*1.10,0],[0,hip+L*.98,sw,cd*.89,0]]);
    if(style==='sari'){
      // continuous shoulder-to-waist ribbon, actual distinct nonplanar wrap body, not final cloth solved.
      ribbon(pos,[[sw*.64,hip+L*.98,-cd*.45],[sw*.52,hip+L*.83,cd*.98],[0,hip+L*.59,cd*1.16],[-hw*.66,waist,cd*.82],[-hw*.40,waist-.16,cd*.75]],.10,.006);
      ribbon(pos,[[-sw*.55,hip+L*.98,-cd*.63],[-sw*.53,hip+L*.62,-cd*1.12],[-hw*.13,hip*.68,-cd*.93]],.11,.005);
    }
    if(style==='war-cloak'||style==='long-hollow-robe')ribbon(pos,[[0,hip+L*.99,-cd*.73],[0,hip+L*.72,-cd*1.2],[0,hip*.66,-cd*1.36],[0,.12,-cd*1.2]],hw*2.25,.009);
  }else{
    const ankle=Math.max(.07,limbs.thighM-limbs.shinM);
    const hem=style==='farmer-dhoti'?hip*.54:style==='boatman-dhoti'?hip*.58:style==='short-tunic'?hip*.47:style==='competitor'?hip*.68:ankle+.07;
    const dhoti=style.includes('dhoti')||style==='movement-wrap';
    for(const side of [-1,1]){
      const x=side*hw*.56, width=dhoti?hw*.72:hw*.53;
      shell([[x,hem,width*.45,cd*.53,.003],[x,hip*.46,width*.88,cd*.76,.004],[x,hip*.74,width*1.08,cd*.82,.005],[x*.83,hip*.94,width*.9,cd*.80,0],[x*.5,hip+L*.06,width*.76,cd*.66,0]],20);
    }
    if(style!=='bare-shoulder-dhoti'){
      const shoulder=armored?1.10:1.02;
      const lo=style==='gold-armour-tunic'?hip-.12:style==='short-tunic'?hip-.07:waist-.04;
      shell([[0,lo,hw*.93,cd*.99,0],[0,waist,hw*.94,cd*1.02,0],[0,hip+L*.6,sw*.93,cd*1.08,0],[0,hip+L*.96,sw*shoulder,cd*.91,0]],24);
      if(armored)for(const sign of [-1,1])shell([[sign*sw*.75,hip+L*.70,sw*.28,cd*.45,0],[sign*sw*.86,hip+L*.93,sw*.32,cd*.52,0],[sign*sw*.76,hip+L*.99,sw*.22,cd*.37,0]],16);
    }
    if(['angavastram-dhoti','bare-shoulder-dhoti','farmer-dhoti','movement-wrap'].includes(style)){
      const sign=style==='movement-wrap'?1:-1, w=style==='bare-shoulder-dhoti'?.085:.10;
      ribbon(pos,[[sign*sw*.75,hip+L*.96,-cd*.35],[sign*sw*.60,hip+L*.82,cd*.79],[0,hip+L*.53,cd*1.10],[-sign*hw*.72,waist,cd*.96]],w,.006);
      if(style==='bare-shoulder-dhoti')ribbon(pos,[[sign*sw*.73,hip+L*.96,-cd*.51],[sign*sw*.48,hip+L*.58,-cd*.99],[0,hip-.08,-cd*.90]],.09,.005);
    }
  }
  // Distinct construction details for new wardrobe role types.
  const Y=hip+L*.42;const Z=cd*1.12;
  if(['delegate-robe','king-robe','scribe-robe','healer-robe','gatekeeper-robe'].includes(style)) {ribbon(pos,[[-sw*.85,hip+L*.92,Z*.55],[-sw*.48,Y,Z],[-sw*.10,waist,Z]],style==='king-robe'?.13:.055,.009);ribbon(pos,[[sw*.85,hip+L*.92,Z*.55],[sw*.48,Y,Z],[sw*.10,waist,Z]],style==='king-robe'?.13:.055,.009);}
  if(['messenger','traveller-robe','spy-robe','festival','follower','wind-robe','patient-robe'].includes(style)) {ribbon(pos,[[sw*.72,hip+L*.98,-cd*.40],[sw*.50,hip+L*.85,Z],[0,Y,Z],[-hw*.72,waist,Z*.8]],style==='festival'?.11:.07,.008);}
  if(['king-robe','wind-robe','traveller-robe','spy-robe'].includes(style))ribbon(pos,[[0,hip+L*.98,-cd],[0,Y,-cd*1.2],[0,hip*.63,-cd*1.25],[0,hip*.17,-cd]],hw*1.6,.008);
  return marks;
}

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
function rigJoints(profile, torsoInfo) {
  const {skull, torso, limbs} = profile;
  const hipY = limbs.legLengthM;
  const shoulderY = torsoInfo.shoulderY;
  const neckTop = torsoInfo.neckTop;
  const j = [];
  const add = (name, x, y, z) => j.push({name, x: +x.toFixed(4), y: +y.toFixed(4), z: +z.toFixed(4)});
  add('Pelvis', 0, hipY * 0.5, 0);
  add('Spine', 0, hipY + torso.lengthM * 0.35, 0);
  add('Chest', 0, shoulderY, 0);
  add('Neck', 0, neckTop, 0);
  add('Head', 0, neckTop + skull.lengthM * 0.5, 0);
  for (const s of [-1, 1]) {
    add(s > 0 ? 'RightShoulder' : 'LeftShoulder', s * (torso.shoulderWidthM / 2 - 0.012), shoulderY, 0);
    add(s > 0 ? 'RightElbow' : 'LeftElbow', s * (torso.shoulderWidthM / 2), shoulderY - limbs.upperArmM * 0.9, 0);
    add(s > 0 ? 'RightWrist' : 'LeftWrist', s * (torso.shoulderWidthM / 2), shoulderY - limbs.armLengthM, 0);
    add(s > 0 ? 'RightHip' : 'LeftHip', s * (torso.hipWidthM * 0.26), hipY, 0);
    add(s > 0 ? 'RightKnee' : 'LeftKnee', s * (torso.hipWidthM * 0.26), limbs.thighM, 0);
    add(s > 0 ? 'RightAnkle' : 'LeftAnkle', s * (torso.hipWidthM * 0.26), 0.05, 0);
  }
  return j;
}

export function buildAnatomy(profile) {
  if (profile?.castId === 'chinni') throw Error('Chinni requires independent spirit-cub topology; humanoid builder forbidden');
  if (!profile?.castId) throw Error('castId required to select distinct hair and wardrobe');
  if (!profile?.skull || !profile?.limbs) throw Error('buildAnatomy needs a full anatomy profile');
  const pos = [];
  const torsoInfo = torso(pos, profile);
  arm(pos, profile, -1, torsoInfo.hipY);
  arm(pos, profile, 1, torsoInfo.hipY);
  leg(pos, profile, -1);
  leg(pos, profile, 1);
  const headStart = pos.length;
  head(pos, profile);
  nose(pos, profile);
  ears(pos, profile);
  const organMarks=faceOrgans(pos, profile);
  const hairStart = pos.length;
  hair(pos, profile);
  const hairEnd = pos.length;
  // Lift both facial components AND local hair onto the neckline.
  const headLift = torsoInfo.neckTop - profile.skull.lengthM * 0.0;
  for (let i = headStart; i < pos.length; i += 3) pos[i + 1] += headLift;
  const clothStart = pos.length;
  const clothMarks=cloth(pos, profile);
  // Use the same body-space transform for all native components.
  applyStoop(pos, profile.ageMarks?.stoopDeg ?? 0, torsoInfo.hipY);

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
  const joints = rigJoints(profile, torsoInfo).map((k) => ({
    name: k.name,
    x: k.x * fit,
    y: (k.y - minY) * fit,
    z: k.z * fit,
  }));
  return {headStart,hairStart,hairEnd,clothStart,organMarks,clothMarks,geometry, positions: flat, vertices: flat.length / 3, bounds, hash, naturalHeightM: round(naturalHeightM), fit: round(fit, 4), rig: joints};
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

