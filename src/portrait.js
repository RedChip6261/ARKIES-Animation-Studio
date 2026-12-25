import {design,prepare,morph} from "./cast.js";
import {groom,moveHair} from "./groom.js";
import {
  T,
  V,
  rot,
  local,
  X,
  Y,
  Z,
  PI,
  TAU,
  cos,
  sin,
  max,
  min,
  abs,
  sqrt,
  pow,
  ga,
  mix,
  sat,
  sm,
  across,
  curve,
  fade,
  rgb,
  skin,
  shade,
  lip,
  black,
  hair,
  hair2,
  gold,
  rust,
  amber,
} from "./weave.js";
// Horizontal stations: chin, jaw, cheek, socket, temple, parietal ridge.
// y, half width, centre depth, front depth, rear depth
const skull = [
  [-10, 1.2, 18, 19, 16],
  [-9.3, 5, 17, 23, 12],
  [-7, 10.1, 14, 25, 5],
  [-3, 15.7, 10, 25.3, -3],
  [1, 20.4, 6, 25.9, -10],
  [6, 24.5, 2, 26.7, -17],
  [13, 27.4, -1, 27.1, -26.2],
  [19, 28.9, -2, 27.7, -30.3],
  [24, 29.7, -2, 27.85, -32],
  [29, 30, -2, 28.8, -33.6],
  [35, 30.5, -2, 29, -34.2],
  [41, 30, -2.1, 28.1, -33.6],
  [49, 26.7, -3, 24, -31],
  [56, 19, -3.3, 16, -23],
  [61, 10, -4, 7, -15],
  [62, 0.1, -4, -3.9, -4.1],
];
function sculpt(x, y, R = across(skull, y)) {
  const [_, w, d, f, b] = R,
    r = abs(x);
  const dome = pow(
    max(0.000001, 1 - (x * x) / w ** 2),
    0.365 + sm(38, 58, y) * 0.13,
  );
  const socket = ga(r, 14, 8.3) * ga(y, 22.3, 4.4);
  const tip = ga(y, 12.5, 2.75) * ga(x, 0, 3.65);
  const wing = ga(y, 11.3, 2) * ga(r, 3.3, 2.5);
  const ridge = ga(y, 20, 7.2) * ga(x, 0, 2.95);
  return (
    d +
    (f - d) * dome +
    5.4 * tip +
    1.95 * wing +
    3.5 * ridge -
    0.94 * socket +
    0.92 * ga(r, 17, 8) * ga(y, 16, 4) +
    0.55 * ga(y, 28, 2.5) * ga(r, 12, 9) +
    1.12 * ga(y, 3.3, 1.7) * ga(x, 0, 7) +
    0.72 * ga(y, -4.6, 2.8) * ga(x, 0, 7)
  );
}
function skinBase(m, skin) {
  let row;
  m.grid(
    100,
    76,
    (u, v, i) => {
      const a = u * TAU,
        y = mix(-10, 62, v);
      if (!i) row = across(skull, y);
      const [_, w, d, f, b] = row,
        x = w * sin(a);
      const z = cos(a) < 0 ? d + (d - b) * cos(a) : sculpt(x, y, row);
      const shadeK =
        (1 -
          0.16 * sm(28, 39, y) -
          0.073 * ga(y, 22, 4) * ga(abs(x), 14, 10) -
          0.15 * ga(y, 10, 1.5) * ga(x, 0, 6) -
          0.075 * ga(y, 0.6, 1.4) * ga(x, 0, 5)) *
        (0.76 + 0.24 * sm(-8, 14, z));
      return [
        V(x, y, z),
        shadeK,
        fade(skin, 0xe27a55, ga(y, 15.8, 3.9) * ga(abs(x), 18, 7) * 0.56),
      ];
    },
    skin,
    0.94,
    0.052,
  );
  for (let s of [-1, 1]) {
    m.move(local(V(s * 30.1, 16.6, 1), rot(6, -s * 8, -s * 21)), () => {
      m.loft(
        [
          [-8, 0.1, 0.2],
          [-7, 2.75, 2.9],
          [-4, 4.2, 3.35],
          [0, 5.1, 3.6],
          [5, 6.3, 3.6],
          [8.6, 4.4, 3.05],
          [9.4, 0.1, 0.08],
        ],
        rgb(skin, 0.95),
        0.67,
        0,
        14,
        2,
      );
      m.lock(
        [
          [s * 0.3, -4.3, 3.4, 0.05],
          [s * 2, 1, 3.8, 1.65],
          [s * 3.65, 5, 3.08, 1.6],
          [s * 1, 6.6, 3.02, 0.01],
        ],
        shade,
        0.14,
        0,
        Z,
        9,
        3,
      );
      m.lock(
        [
          [0, -1.2, 3.6, 0.05],
          [s * 0.65, 1.2, 3.81, 0.87],
          [s * 0.25, 4, 3.87, 0.05],
        ],
        skin,
        0.16,
        0,
        Z,
        7,
        2,
      );
    });
  }
}
// Patches are fitted in object space on the curved facial surface; no face card.
function paint(m, data, c, depth = 0.25, steps = 3) {
  const seq = data.map(([x, y, r, v = 1]) => [x, y, r, v]);
  m.grid(
    (seq.length - 1) * steps,
    4,
    (u, v) => {
      const [x, b, r, s] = curve(seq, u * (seq.length - 1)),
        y = b + max(0.01, r) * (2 * v - 1);
      return [V(x, y, sculpt(x, y) + depth + 0.05 * sin(PI * v)), s];
    },
    c,
    0,
    -1,
    false,
    data[0][0] > data.at(-1)[0],
  );
}
function eyes(m, k, s) {
  const face=k.face;
  const who=k.character;
  const opening=who==="boy"?.16:who==="guru"?-.14:who==="tata"?-.28:who==="lakshmi"?-.48:0;
  const tilt=who==="student"?.75:who==="guru"?-.41:0;
  const liner=who==="ila"?1.39:1;
  const browWidth=who==="shiva"?1.17:who==="guru"?.78:who==="tata"?1.14:who==="lakshmi"?.70:1;
  const shut = k.blink,
    intent = k.fight * 0.95 + k.run * 0.58;
  const open = 1 - 0.989 * shut;
  function eye(u) {
    const w = pow(max(0.00012, sin(u * PI)), 0.76);
    const center = 21.25 + 1.55 * u + tilt*(u-.44);
    const a = 3.65 * w * (1.12 - 0.22 * u) * (1 - 0.19 * intent);
    const b = 2.57 * w;
    const bottom = center - b + 0.65 * shut * w;
    const upper = bottom + (a + b) * open * max(.35,1+opening+(face?.lid||0));
    return { x: s * (5.65 + 18.1 * u), center, upper, bottom };
  }
  function surface(n, depth, rgbFn) {
    m.grid(
      40,
      14,
      (u, v) => {
        const { x, bottom, upper } = eye(u),
          y = mix(bottom, upper, v);
        return [
          V(x, y, sculpt(x, y) + depth + 0.55 * sin(PI * v) * sin(PI * u)),
          1,
          rgbFn(x, y, u, v),
        ];
      },
      n,
      0,
      -1,
      false,
      s === -1,
    );
  }
  surface(0xffffff, 0.22, (x, y, u, v) => {
    const cx = s * 13.35 + 0.5 * sin(k.t * 2.2) + 0.37 * s + (face?.eyeX||0);
    const dy = y - (22.31 + 0.53 * ga(k.f, 237, 16) + 0.42 * intent + (face?.eyeY||0)),
      dx = x - cx;
    let rad = sqrt((dx * dx) / 1.02 + dy * dy * 0.855);
    const rim = fade(0xffedde, 0xc59e93, sm(0.5, 1, v) * 0.82);
    const iris = who==="lakshmi"?fade(0x835329,0x281b19,sm(-2,.8,dy)):fade(0xd9872b, 0x381b24, sm(-2, 0.8, dy));
    let c = fade(
      fade(0x160e1b, iris, sm(1.64, 2.05, rad)),
      0x190f1b,
      sm(3.33, 3.95, rad),
    );
    c = fade(c, rim, sm(4, 4.38, rad));
    const spec =
      ga(dx, -1.56, 0.63) * ga(dy, 1.03, 0.66) +
      ga(dx, 1.9, 0.35) * ga(dy, -1.9, 0.35);
    return fade(c, 0xfffdf7, sat(spec * 3));
  });
  const lash = [],
    under = [],
    fold = [];
  for (let i = 0; i <= 10; i++) {
    const u = i * 0.1,
      { x, bottom, upper } = eye(u);
    lash.push([x, upper + 0.09, 0.13 + 0.57 * sin(PI * u * 0.85) + u * 0.44]);
    under.push([x, bottom, 0.11 + 0.23 * u + 0.21 * sm(0.7, 0.98, u)]);
    fold.push([x, upper + 2.04, sin(PI * u) * 0.24]);
  }
  lash.push([s * 25.1, 23.86, 0.02]);
  if(liner!==1)for(const row of [...lash,...under])row[2]*=liner;
  paint(m, lash, black, 0.8, 2);
  paint(m, under, 0x582b28, 0.48, 2);
  paint(m, fold, 0x8d4831, 0.23, 2);
  paint(
    m,
    [
      [s * 4.3, 27.4 - intent, 0.17],
      [s * 6.2, 28.18 - intent, 1.2],
      [s * 12.3, 30.05 - 0.7 * intent, 1.73],
      [s * 18.3, 31.42, 1.31],
      [s * 21.3, 31.05, 0.9],
      [s * 25.5, 28.94, 0.04],
    ].map(([x,y,w])=>[x,y+(face?.lift||0)+(face?.brow||0)*sm(21,5,abs(x)),w*browWidth]),
    who==="tata"||who==="lakshmi"?0x817576:0x291a25,
    0.42,
  );
  paint(
    m,
    [
      [s * 1.63, 10.43, 0.02],
      [s * 2.73, 10.67, 0.43],
      [s * 3.82, 10.58, 0.33],
      [s * 4.74, 10.92, 0.01],
    ],
    0x6f362a,
    0.16,
  );
}
function face(m, k) {
  for (const s of [1, -1]) eyes(m, k, s);
  const F=k.face;
  // Opening, labial width and corners are independent. Keep the exact original
  // grid dimensions to support PC2 caches across speech and closed lips.
  if(F && (F.open || F.smile || F.width!==1)){
    const gap=F.open, smile=F.smile*(k.character==="shiva"?1.11:1);
    const hw=8.45*F.width+.29*smile;
    m.grid(18,4,(u,v)=>{
      const t=2*u-1, x=t*hw, w=pow(max(0,1-t*t),.7);
      const centre=3.52+.06*t+.09*t*t+smile*t*t-1.59*gap*w;
      const h=.024+w*(.40+gap*3.07);
      const y=centre+h*(2*v-1);
      const tongue=ga(v,.25,.15)*w*sm(.24,.72,gap);
      let c=fade(0x4c2427,0xa94b48,tongue);
      const teeth=ga(v,.75,.14)*sm(.24,.71,gap)*sm(.93,.39,abs(t));
      c=fade(c,0xffe3c4,teeth*.91);
      return [V(x,y,sculpt(x,y)+.31+.07*sin(PI*v)),1,c];
    },0x4c2427,0,-1,false,false);
    const offset=4.45*gap;
    paint(m,[[-4.8,1.5,.01],[-1.4,1.13,.27],[1.8,1.2,.29],[3.87,1.5,.02]]
      .map(([x,y,r])=>[x*F.width,y-offset,r]),0xf7b078,.24);
    return;
  }
  const relax = 0.14 * (1 - k.fight),
    snarl = k.drive * 0.59;
  paint(
    m,
    [
      [-8.35, 3.6 + relax, 0.03],
      [-6.8, 3.42, 0.36],
      [-3.9, 3.58, 0.31],
      [0, 3.5, 0.42 + snarl],
      [4.35, 3.56, 0.31],
      [6.98, 3.6 + relax, 0.45],
      [8.5, 3.4 + relax, 0.02],
    ],
    0x4c2427,
    0.29,
  );
  paint(
    m,
    [
      [-4.8, 1.5, 0.01],
      [-1.4, 1.13, 0.27],
      [1.8, 1.2, 0.29],
      [3.87, 1.5, 0.02],
    ],
    0xf7b078,
    0.24,
  );
}
function hairline(m) {
  // Hair shell from nape up to the knot. The carved locks below break its contour.
  m.grid(
    64,
    22,
    (u, v) => {
      const a = TAU * u,
        c = cos(a),
        base = 4.8 + sm(-0.54, 0.72, c) * 36 - 3.1 * sin(3 * a + 0.6);
      const y = mix(base, 69.3, v),
        r = pow(max(0.00001, 1 - ((y - 33) / 36.31) ** 2), 0.44);
      return [
        V(34 * r * sin(a), y, -3.8 + 37 * r * c),
        0.83 + 0.065 * sin(8 * a + v * 3),
      ];
    },
    hair,
    0.92,
    0.05,
  );
  const tuft = (points, dir = Z, c = hair, edge = 0.61) =>
    m.lock(
      points.map(([x, y, z, ...rest]) => {
        const dy = sm(8, 25, z) * sm(56, 31, y) * 8.6;
        return [x, y + dy, z - 0.37 * dy, ...rest];
      }),
      c,
      edge,
      0.1,
      dir,
      11,
      3,
      false,
      (p, a, f, k) => [
        p,
        k *
          (0.83 +
            0.19 * cos(a) +
            0.09 * ga(f, 0.42, 0.19) +
            0.05 * cos(a * 4 + f * 2)),
      ],
    );
  // Combed sections of crown and nape, each curving backwards.
  for (let j = 0; j < 17; j++) {
    let a = ((j + 0.11) * TAU) / 17,
      x = sin(a),
      z = cos(a),
      high = sm(-0.54, 0.56, z),
      r = (n, y, o, w, d) => [n * x + o * z, y, -5 + n * z - o * x, w, d];
    tuft(
      [
        r(4, 63, 0, 4, 1),
        r(21, 58 + 3 * high, -1, 8.7, 5.6),
        r(32, 43 + 5 * high, -1, 10.4, 5.4),
        r(34.4, 32 + 7 * high, 1, 9.7, 4.7),
        r(30 + 5 * high, 12 + 23 * high, 6, 6.25, 3.3),
        r(33 - 3 * high, 2 + 33 * high + 4 * sin(a * 9), 8, 0.02, 0.02),
      ],
      V(x, 0, z),
      j % 3 === 0 ? 0x312c42 : 0x29273a,
    );
  }
  for (const s of [-1, 1]) {
    const side = V(s, 0, 0.06),
      pts = (...rows) => rows.map(([x, ...a]) => [x * s, ...a]);
    for (let j = 0; j < 4; j++) {
      const a = 0.37 * j + 0.1,
        b = cos(a),
        z = -sin(a),
        row = (r, y, o, w, d) => [
          s * (r * b - o * z),
          y,
          -5 + r * z + o * b,
          w,
          d,
        ];
      tuft(
        [
          row(27, 42, -4, 4, 1),
          row(31, 28, -4, 9.5, 6),
          row(31, 15, 0, 10, 5.4),
          row(26, 4, -3, 7.7, 4),
          row(23, -4, -2, 4.7, 3),
          row(27, -11 + 5 * sin(j * 7 + s), -7, 0.03, 0.02),
        ],
        V(b * s, 0, z),
        0x292339,
      );
    }
    tuft(
      pts(
        [12, 57, 14, 3],
        [29, 48, 11, 8, 6],
        [36, 36, 3, 8, 6],
        [40, 32, -10, 5, 4],
        [46, 36, -21, 0.05],
      ),
      side,
      hair2,
    );
    tuft(
      pts(
        [21, 49, 21, 5],
        [29, 37, 18, 7, 5],
        [30.5, 28, 13, 6, 4],
        [29, 18, 9, 4, 3],
        [31, 11, 11, 0.02],
      ),
      V(s, 0.06, 0.38),
      hair,
    );
    tuft(
      pts(
        [25, 38, 16, 1],
        [31, 33, 11, 3.8, 3.5],
        [34, 25, 5, 2.7, 2.4],
        [37, 23, 0, 0.01],
      ),
      side,
      hair2,
    );
    tuft(
      pts(
        [29, 36, -7, 4],
        [33, 24, -10, 7, 4],
        [36, 16, -22, 6, 3.6],
        [42, 18, -32, 0.05],
      ),
      side,
      hair2,
    );
  }
  // Asymmetrical bangs. Broad ribbons with sharpened tips, not cones.
  tuft(
    [
      [8, 54, 18, 2],
      [1, 56, 26, 10, 5.7],
      [-14, 50, 30, 12, 6.4],
      [-24, 41, 27, 10, 6.2],
      [-33, 36, 21, 7.4, 4.4],
      [-43, 36, 11, 4.2, 3],
      [-50, 41, 7, 0],
    ],
    Z,
    0x343044,
  );
  tuft(
    [
      [15, 55, 16, 4],
      [5, 52, 30, 11, 4.7],
      [-8, 44, 34, 10, 5],
      [-20, 37, 30, 7.3, 4.1],
      [-26, 27, 22, 4.4, 3.6],
      [-28, 19, 18, 0.06],
    ],
    Z,
    0x28253a,
  );
  tuft(
    [
      [13, 55, 19, 4],
      [9, 47, 29, 8, 4.6],
      [3, 40, 33, 8.6, 5.5],
      [-5, 33, 34, 5.5, 4],
      [-11, 24, 29, 0.01],
    ],
    Z,
    0x312e43,
  );
  tuft(
    [
      [12, 50, 25, 1],
      [11, 43, 31, 5.8, 4.8],
      [8, 34, 32, 4.1, 3.9],
      [9, 21, 29, 0.02],
    ],
    Z,
    0x292439,
  );
  tuft(
    [
      [8, 54, 19, 3],
      [17, 50, 29, 8.4, 5],
      [22, 43, 28, 7.2, 4.8],
      [22, 35, 25, 5, 4],
      [20, 22, 23, 0.06],
    ],
    Z,
    0x302a40,
  );
  tuft(
    [
      [9, 56, 15, 4],
      [22, 55, 22, 7, 6],
      [31, 48, 22, 7.4, 5.4],
      [35, 40, 18, 6, 5],
      [39, 34, 14, 3.6, 3.1],
      [46, 33, 10, 0.06],
    ],
    Z,
    0x302f43,
  );
  // dancing flyaway line accents
  tuft(
    [
      [15, 50, 26, 0.2],
      [7, 47, 39, 1.45, 1.1],
      [-6, 41, 40, 1.4, 1.1],
      [-15, 31, 33, 0.8, 0.5],
      [-16, 24, 27, 0.01],
    ],
    Z,
    0x1b1425,
    0.18,
  );
  tuft(
    [
      [-14, 44, 24, 0.3],
      [-27, 36, 31, 1.55],
      [-36, 28, 22, 1],
      [-46, 28, 17, 0.03],
    ],
    Z,
    hair,
    0.21,
  );
  // Fine secondary locks around the temples and the part.
  tuft(
    [
      [12, 51, 30, 2.3],
      [4, 43, 37, 3.25, 2.35],
      [-0.9, 34, 37, 2.8, 1.91],
      [-3.5, 26.7, 34, 1.34, 1.05],
      [-8.4, 21, 31, 0.02],
    ],
    Z,
    0x29253e,
    0.32,
  );
  tuft(
    [
      [11, 47, 34, 1.85],
      [14.7, 38, 34, 2.36],
      [14, 30.9, 32, 1.45],
      [11.5, 25.3, 30, 0.03],
    ],
    Z,
    0x262237,
    0.27,
  );
  tuft(
    [
      [-17, 38, 29, 2.14],
      [-24.3, 28.2, 27.6, 2.87, 1.68],
      [-26.8, 23, 21.8, 1.6],
      [-25.2, 16.5, 20, 0.012],
    ],
    Z,
    0x282337,
    0.36,
  );
  tuft(
    [
      [13, 51, 28, 2.2],
      [24, 42, 33, 2.82, 2.32],
      [29.2, 36.2, 26.4, 1.93],
      [31, 23, 21.3, 0.13],
    ],
    Z,
    0x2b283d,
    0.28,
  );
  for (let s of [-1, 1]) {
    tuft(
      [
        [s * 22, 7, -15, 1],
        [s * 24, -3, -14, 3.1],
        [s * 23, -10, -13, 1.85],
        [s * 29, -15, -10, 0.02],
      ],
      Z,
      0x282234,
      0.35,
    );
  }
  m.move(local(V(0, 63, -13), rot(-18, 0, 5)), () => {
    m.loft(
      [
        [-2, 11, 11],
        [1, 14.5, 13],
        [4, 15, 14],
        [8, 14, 14],
        [10, 12, 12],
      ],
      rust,
      0.77,
      0.23,
      22,
    );
    m.loft(
      [
        [2, 15, 14.2],
        [3.4, 15.35, 14.5],
        [4.3, 14.95, 14.4],
      ],
      gold,
      0.25,
      0.45,
      22,
    );
    m.loft(
      [
        [6, 11, 10],
        [9, 17, 15],
        [18, 19, 18],
        [24, 16, 13],
        [28, 10, 10],
        [30, 0.05, 0.05],
      ],
      hair,
      0.86,
      0.08,
      24,
    );
    for (let i = 0; i < 10; i++) {
      const a = (i * TAU) / 10,
        c = cos(a),
        s = sin(a);
      const r = (h, y, o, w, d) => [h * s + o * c, y, h * c - o * s, w, d];
      tuft(
        [
          r(8, 7, -4, 2, 1),
          r(16, 11, -3, 6.8, 3.3),
          r(18, 18, 0, 7.5, 3.1),
          r(14, 25, 3, 6.2, 3.1),
          r(5, 28.7, 5, 6, 3.1),
          r(-7, 28, 6, 0, 0),
        ],
        V(s, 0, c),
        i % 2 ? 0x2d2839 : hair,
      );
    }
    tuft(
      [
        [-9, 11, 3, 1],
        [-19, 24, 6, 3],
        [-25, 20, 5, 2],
        [-25, 13, 4, 0.9],
        [-22, 10, 3, 0.04],
      ],
      Z,
      hair,
      0.3,
    );
  });
}

function markers(m,d){
  if(d.id==="lakshmi"){
    paint(m,[[-1.8,34,.01],[0,34,1.9],[1.8,34,.01]],0x922c24,.38);
    for(const s of [-1,1]){
      for(const y of [15.9,18.2]) paint(m,[[11*s,y+.7,.01],[16*s,y,.31],[21*s,y+.65,.40],[25*s,y+2.0,.01]],0x8c543e,.32);
      for(const y of [36.5,39,41.5]) paint(m,[[3*s,y,.01],[10*s,y-.50,.35],[20*s,y+.43,.01]],0x9f5e45,.30);
      paint(m,[[8*s,11,.01],[11*s,8.6,.34],[14*s,4.3,.38],[14*s,0,.01]],0x92563e,.33);
      for(const off of [0,1.2])paint(m,[[21*s,23+off,.02],[25*s,21.5+off,.29],[28*s,20+off,.015]],0x935b46,.28);
      m.move(local(V(28*s,10,3.8),rot(0,s*20)),()=>m.loft([[-2,.18],[-1,1.7],[0,2.1],[1.4,1.4],[2,.12]],gold,.34,.3,14));
    }
  }
  if(d.id==="shiva"||d.id==="ila") {
    for (const s of [-1,1]) {
      m.move(local(V(28.3*s,10.6,4.2),rot(0,s*20)),()=>{
        m.loft([[-2,.13],[-1.4,1.56],[0,2.09],[1.45,1.52],[2,.12]],d.id==="ila"?0xe2f0ff:gold,.34,.54,14);
        m.move(local(V(-.48,.36,1.84),rot()),()=>m.loft([[-.9,.05],[0,.86],[.9,.05]],0xffeaab,.03,-1,10));
      });
    }
  }
  if(d.id==="shiva"){
    m.grid(16,20,(u,v)=>{
      const y=27+12.2*v,r=2.18*Math.pow(Math.max(.0002,sin(v*PI)),.6)*(1.4-v);
      const x=r*(u*2-1)+.14*sin(v*PI);
      return [V(x,y,sculpt(x,y)+.38),.79+.23*u+.06*sin(v*5.3)];
    },0xa72716,0,-1,false);
    paint(m,[[4.1,-5.6,.01],[5.1,-4.5,.31],[6.3,-3.7,.13],[7.4,-2.6,.02]],0xd79063,.27);
  }
  if(d.id==="guru"||d.id==="tata"){
    for(const s of [-1,1]){
      for(const y of [16.3,17.9]) paint(m,[[12*s,y+.8,.01],[16*s,y,.19],[21*s,y+.6,.23],[24*s,y+1.75,.01]],0x804c3b,.23);
      for(const y of [34,36]) paint(m,[[1*s,y,.01],[7*s,y-.14,.23],[15*s,y+.32,.015]],0x935336,.18);
      for(let j=0;j<4;j++){
        const c=rgb(d.hair,1-.06*j);
        m.lock([[0,8,27.9,1],[4*s,7.8,28.2,1.4],[8*s,6.2+j*.4,27.7,1.33],[12*s,4+j*.54,26.53,1.1],[16*s,2+j*.81,24.1,.02]],c,.28,.04,Z,9);
      }
    }
    if(d.id==="guru")paint(m,[[-1.7,31,.01],[0,31,2],[1.7,31,.01]],0x8c311e,.34);
    if(d.id==="tata") {
      for(let j=-14;j<=14;j++){
        const u=j/14,a=Math.abs(u),x=u*21,z=23-a*a*12;
        m.lock([[x*1.09,1+a*a*10,z-2,2],[x,-2+9*a*a,z+2,4.9,5.2],[x*.86,-10+5*a,z+1,5.1,5.3],[x*.6,-20+a*10,z,4.4,3.1],[x*.51,-30+a*17+2*sin(j*7),z+3,.02]],rgb(d.hair,.93+.11*sin(j*4)),.52,.045,Z,10);
      }
    }
  }
}
export function portrait(base,features,k){
  const d=design(k);
  prepare(base,d.id);
  prepare(features,d.id);
  if(!base.ready){
    base.begin();
    base.move(p=>morph(p,d.id),()=>{
      skinBase(base,d.skin);
      markers(base,d);
      base.hairStart=base.n;
      if(d.id==="krishna")hairline(base);else groom(base,d);
    });
    base.end();
  }
  moveHair(base,k);
  features.begin();
  features.move(p=>morph(p,d.id),()=>face(features,k));
  features.end();
}
