import {design,prepare} from "./cast.js";
import {angavastram,braid} from "./drape.js";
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
  D,
  cos,
  sin,
  max,
  min,
  abs,
  sqrt,
  pow,
  ga,
  mix,
  mixv,
  plus,
  dif,
  cross,
  axes,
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
  cloth,
  gold,
  rust,
  belt,
  amber,
  ivory,
  maroon,
  steel,
} from "./weave.js";
const navy = 0x1c2644;
function vest(m, k) {
  const d=design(k),{skin,vest:cloth,trim:gold}=d,navy=d.id==="krishna"?0x1c2644:rgb(cloth,.71);
  // Waist and ribcage have different rotations. A gradient rotation across
  // the waist prevents the shoulders pulling the hem around during a punch.
  const rest = (y) => k.hips.clone().slerp(k.upper, sm(-35, 131, y));
  const fabric = (p) => p.applyQuaternion(rest(p.y)).add(k.root);
  const upper = local(k.root, k.upper);
  const map = (p, a, f, s) => {
    const u = p.y;
    const c = cos(a),
      x = sin(a);
    // shoulder cut; seams; pectoral form and compression ridges
    const l = sm(104, 152, u);
    const t =
      (sin(u * 0.225 + x * 3 + c * 2) * 1.65 + sin(u * 0.36 - 6 * x) * 1.1) *
      ga(u, 62, 21);
    const hem = sin(6 * a + 0.7) * 0.64 * sm(17, -25, u);
    p.x += x * (t + hem - 1.1 * l);
    p.z += c * (t + hem + 2.15 * ga(u, 125, 20) * ga(abs(x), 0.57, 0.32));
    p.z -=
      c *
      (0.83 * ga(x, 0, 0.09) * l +
        1.2 * ga(u, 103 + 6 * x * x, 3.7) +
        1.13 * ga(u, 65 + 15 * x, 3.7));
    const d = c * (-1.3 + 1.15 * sin(a * 4)) * sm(8, -18, u);
    p.y += d;
    const col = fade(
      cloth,
      navy,
      0.27 * ga(x, 0, 0.16) + 0.25 * sm(0.88, 1, abs(x)),
    );
    return [
      fabric(p),
      s *
        (1 +
          t * 0.021 -
          0.18 * ga(u, 12, 9) -
          0.14 * ga(u, 52, 7) -
          0.084 * ga(u, 104 + 5 * x * x, 3)),
      col,
    ];
  };
  m.loft(
    [
      [15, 47, 35],
      [18, 50, 37],
      [21, 50.5, 37.5],
      [32, 46.5, 35],
      [47, 48, 36],
      [54, 50, 38],
      [65, 48.5, 37],
      [81, 49, 36],
      [99, 54, 39],
      [114, 59, 40.7],
      [128, 61, 41, 1],
      [135, 61, 41, 1],
      [139, 60.2, 40.4, 1],
    ],
    cloth,
    0.98,
    0.011,
    56,
    3,
    map,
  );
  // Continuous bodice up to the curved neckline. Each section shares
  // its boundary with the previous one, even across colour changes.
  const collar = (u) => {
    const a = u * TAU,
      x = sin(a),
      z = cos(a),
      v = max(z, 0),
      b = max(-z, 0);
    let end = V(
      34 * x,
      176.2 - 26 * pow(v, 2.16) - 8.5 * pow(b, 1.7),
      z * (19.7 + v * 16.9 + b * 4.1) + 1.8,
    );
    const from = map(V(60.2 * x, 139, 40.4 * z + 1), a, 1, 1)[0];
    const cp = upper(
      V(
        x * (66 - 10 * pow(v, 3)),
        175.3 - 32.3 * v * v - 13 * b * b,
        z * (29 + 12 * v + 6 * b) + 1.1,
      ),
    );
    const w = V(1.3 * x, 1.38, 1.45 * z);
    const inner = end
      .clone()
      .sub(V(3.4 * x, -2.2 - 2.9 * v, 3.4 * z + 1.2 * v));
    const edge = upper(end.clone());
    const neck = V(17.1 * x, 184, 3 + 16.85 * z);
    const R = (x, y, z) => local(k.head, k.headQ)(V(x, y - 201, z - 7));
    let p = [];
    for (let j = 0; j < 7; j++) {
      let t = j / 7;
      p.push(mixv(mixv(from, cp, t), mixv(cp, edge, t), t));
    }
    return [
      ...p,
      edge,
      upper(end.clone().add(w)),
      upper(mixv(end, inner, 0.46).add(w)),
      upper(inner.clone().add(w)),
      upper(inner),
      upper(
        V(
          x * 24.5,
          180 - 11 * v * v - 4.2 * b * b,
          2.5 + z * (19.2 + v * 6 + b * 1.9),
        ),
      ),
      upper(
        V(
          x * 20,
          181.3 - 5 * v * v - 1.9 * b * b,
          2.8 + z * (17.7 + v * 3 + b * 0.85),
        ),
      ),
      upper(neck),
      mixv(
        upper(V(16.1 * x, 190, 3 + z * 16.5)),
        R(x * 16.4, 190, 3 + z * 16.5),
        0.28,
      ),
      R(x * 16.5, 197, 4 + z * 17),
      R(x * 17, 203, 4 + z * 17.2),
      R(x * 16, 209, 4 + z * 16),
    ];
  };
  const P = Array.from({ length: 56 }, (_, i) => collar(i / 56));
  for (const [lo, hi, c, edge, val] of [
    [0, 7, cloth, 0.8, 0.03],
    [7, 11, gold, 0.54, 0.24],
    [11, 18, skin, 0.78, 0.04],
  ]) {
    m.grid(
      56,
      hi - lo,
      (u, v, i, j) => {
        const b = j + lo;
        let color = c,
          l = 1;
        if (lo === 11) {
          l =
            0.92 -
            0.18 * sm(14, 17, b) -
            0.11 * ga(b, 11, 1.5) -
            0.09 * ga(b, 13, 1.2) * ga(abs(sin(TAU * u)), 0.62, 0.14);
        }
        if (lo === 7) {
          color =
            d.id==="krishna"?(b === 7 ? 0x9e5724 : b === 8 ? amber : b === 10 ? gold : 0xd69339):rgb(gold,b===8?1.12:.94);
        }
        return [P[i][b].clone(), l, color];
      },
      c,
      edge,
      val,
    );
  }
  for (let s of [-1, 1]) {
    let q = local(V(s * 50.8, 145.2, 0), rot(0, 0, -90 * s));
    m.move(
      (p) => upper(q(p)),
      () => {
        m.loft(
          [
            [-6, 29.7, 26.1],
            [-2, 30, 27.2],
            [1.6, 30.1, 27.2],
            [3.4, 29.3, 26.7],
            [4, 28.55, 25],
          ],
          navy,
          0.44,
          0.05,
          32,
          2,
          (p, a, f, r) => [p, 1, f < 0.4 ? cloth : gold],
        );
      },
    );
  }
}
function sash(m, k) {
  const d=design(k),{sash:rust,knot:sign,trim:gold}=d,belt=d.id==="krishna"?0x85231a:rgb(rust,.7);
  const q = k.hips.clone().slerp(k.upper, 0.58);
  m.move(local(k.root, q), () => {
    const panel = (p, a, f, v) => {
      const x = sin(a);
      p.y += x * 3 + sin(3 * a + f * 2) * 0.71 + sin(2 * a + 0.5) * 0.29;
      p.z += cos(a) * sin(a * 4 + p.y * 0.23) * 0.8;
      return [p, v];
    };
    const bands = [
      [12, 52, 39, 0.73],
      [14, 55, 41, 0.81],
      [19, 55.8, 42.6, 1],
      [23, 54.5, 42.1, 0.84],
      [24, 53.5, 41.3, 0.67],
      [26, 55, 42.5, 0.97],
      [31, 55, 42, 1],
      [34, 53.1, 41, 0.65],
      [36, 54.7, 41.6, 0.88],
      [41, 54, 41, 1.03],
      [44, 52, 39.75, 0.98],
      [45, 49.6, 38, 0.82],
    ];
    m.loft(
      bands.map(([y, w, d, s]) => [y, w, d, 0, 0, s]),
      rust,
      0.9,
      0.023,
      48,
      2,
      panel,
    );
    m.loft(
      [
        [16, 56, 42.35],
        [17.3, 56.1, 42.8],
        [18.2, 56, 42.9],
      ],
      d.id==="krishna"?0xe49544:rgb(rust,1.1),
      0.1,
      0.09,
      48,
      1,
      panel,
    );
    // Actor-side knot and loose ties are mirrored together.
    m.move(local(V(41*sign, 31, 30), rot(-17, 34*sign, -9*sign)), () => {
      m.loft(
        [
          [-15, 4, 6],
          [-12, 12.6, 10.3],
          [-7, 14.4, 10],
          [1, 13.6, 12.4],
          [11, 14, 10],
          [15, 10, 8],
          [16, 3, 2],
        ],
        rust,
        0.86,
        0.018,
        24,
      );
      m.move(local(V(0, 1, 3), rot(2, -5*sign, 77*sign)), () =>
        m.loft(
          [
            [-8, 12, 9],
            [-6, 15.5, 10],
            [1, 16, 12],
            [3, 15, 10],
            [5, 16, 10],
            [9, 14, 9],
          ],
          d.id==="krishna"?0xc94729:rgb(rust,1.12),
          0.74,
          0.06,
          24,
        ),
      );
    });
  });
  for (let j = 0; j < 2; j++) {
    let drive = k.run + 0.62 * k.leap + 0.82 * k.drive,
      phase = k.t * 6.9;
    let start = V(sign*(41 + j * 5), 26, 34 - j * 5)
      .applyQuaternion(q)
      .add(k.root);
    m.grid(
      20,
      29,
      (u, v) => {
        const a = TAU * u,
          f = 1 - v,
          sw = sin(f * 5 - phase - j * 0.79);
        let w = (12 - j * 3.4) * (1 + 0.29 * f);
        const z =
          25 * f - 15 * f * f + 4 * f * sw - 47 * drive * f * f - j * 16 * f;
        let angle = sign*(0.53 + 0.82 * drive * f + 0.51 * f * sin(phase - f * 6 + j));
        const span = w * sin(a),
          fold = 2 * cos(a) + sin(sin(a) * 4.6 + f * 2) * 1.4;
        const x =
          (18 + 10 * j + 6 * sin(phase - f * 4) + 10 * drive) * f ** 0.66 +
          7 * sin(f * PI);
        const y =
          -(103 - 17 * j - 22 * drive) * f + 5 * f * sw + 3 * sin(a) * f;
        const dest = start
          .clone()
          .add(
            V(
              sign*x + span * cos(angle) + fold * sin(angle),
              y,
              z - span * sin(angle) + fold * cos(angle),
            ),
          );
        // Advect the free ends outwards as the adjacent thigh rises.
        const L = k.legs[sign>0?0:1],
          d = dif(L.knee, L.p),
          t = sat(d.dot(dif(dest, L.p)) / d.lengthSq());
        const closest = plus(L.p, d, t),
          r = dif(dest, closest),
          len = r.length();
        if (len < 44)
          dest.addScaledVector(r, sm(0.02, 0.36, f) * (44 / len - 1));
        return [
          dest,
          0.92 + 0.086 * sin(u * TAU * 4 + f),
          f > 0.979
            ? belt
            : f > 0.923
              ? gold
              : f > 0.89
                ? belt
                : j
                  ? belt
                  : rust,
        ];
      },
      rust,
      0.56,
      0.05,
    );
  }
}
export function boot(m,L,skin=0xc87b51){
  const { side, foot, toe } = L;
  m.move(local(foot, toe), () => {
    m.move(local(V(), rot(90)), () => {
      // Arch and heel sculpted longitudinally (local Z = down)
      m.loft(
        [
          [-17, 0.18, 1, 10],
          [-15, 6.5, 7, 12],
          [-12, 9.5, 10, 11.2],
          [-6, 11.3, 14, 7.8],
          [0, 11.8, 15.6, 5.9],
          [8, 11.2, 13.55, 7.9],
          [14, 11.83, 10.7, 11.1],
          [22, 13.25, 8.2, 13.8],
          [28, 14.5, 6.95, 15],
          [32, 14.5, 6.6, 15.4],
          [36, 11, 5, 16.9],
          [37, 6, 3.7, 17.8],
        ],
        skin,
        0.84,
        0.03,
        24,
        2,
        (p, a, u, v) => {
          if (p.z > 21.96) p.z = 21.96;
          if (p.x * side < 0)
            p.z -= 2.9 * ga(p.y, 12, 7) * max(0, cos(a)) * (-p.x / 13);
          p.x -= side * (sm(5, 29, p.y) * 2.8);
          return [p, 0.97 - 0.12 * sm(17, 22, p.z)];
        },
      );
      for (let j = 0; j < 5; j++) {
        let x = (-12.1 + [0, 6.95, 12.45, 17.45, 21.8][j]) * side,
          z = [48, 47, 44.5, 41, 38][j],
          w = [4.4, 3.15, 2.88, 2.6, 2.38][j];
        m.loft(
          [
            [28, w * 0.75, w * 0.77, 17, x],
            [32, w * 1.05, w * 1.16, 17.2, x],
            [z - 5, w, w * 1.18, 17.5 + 0.28 * j, x],
            [z - 2, w * 0.83, w * 0.99, 17.5 + 0.28 * j, x],
            [z - 0.03, 0.07, 0.07, 18 + 0.22 * j, x],
          ],
          skin,
          0.38,
          0.039,
          11,
          2,
          (p, a, t) => {
            p.z = min(21.99, p.z);
            return [p, 0.96 + 0.03 * t];
          },
        );
      }
    });
  });
}
function legs(m, k) {
  const d=design(k),{skin,dhoti:ivory,hem:maroon}=d,gold=d.plain?rgb(d.hem,1.2):d.id==="ila"?d.trim:0xe6a343;
  for (let L of k.legs) {
    const { K, A, p, knee, foot, side } = L;
    boot(m, L,skin);
    m.move(local(foot, K), () => {
      m.loft(
        [
          [-8, 8, 10, 0],
          [-4, 11.3, 12.4],
          [1, 11.75, 13.4],
          [6, 10.6, 12.65],
          [14, 10.15, 12.8, -0.6],
          [25, 10.7, 13, -1.1],
          [40, 12.2, 14.8, -1.7],
          [52, 13.6, 16.25, -2.4],
          [65, 15.9, 18.9, -2.9],
          [79, 17.25, 20.6, -3.2],
          [100, 15, 19, -3.2],
          [118, 12, 16],
        ],
        skin,
        0.85,
        0.036,
        24,
        2,
        (p, a, t) => [p, 1 - 0.25 * sm(39, 80, p.y)],
      );
    });
    // A continuous trouser leg. Diagonal front pleats, eased compression
    // at the knee, and two gold selvedges on the turned maroon hem.
    const stations = [
      [54, 18.2, 22.3],
      [56, 20.6, 23.5],
      [58, 21.4, 25],
      [61, 21.7, 26],
      [64, 22.1, 26.6],
      [66, 22.3, 27.1],
      [69, 22.5, 27.5],
      [71, 22.8, 27.8],
      [75, 24, 29.7],
      [91, 28.8, 32.3],
      [111, 31.5, 34.5],
      [123, 32, 35.1],
      [134, 32.6, 35.8],
      [144, 33.1, 36.33],
      [156, 34.5, 36.8],
      [183, 34.9, 37.1],
      [209, 34.8, 37.3],
      [236, 35.1, 38.9],
      [256, 34, 38.2],
      [272, 32, 36.9],
      [282, 30.8, 33.9],
      [293, 27.2, 26],
      [300, 15, 15],
      [303, 1, 1],
    ];
    const world = (h, q) => {
      // align to actual hip-to-ankle intervals, not a stretched leg scale
      const shin = plus(foot, plus(knee, foot, -1), h / 136),
        thigh = plus(knee, plus(p, knee, -1), (h - 136) / 142);
      const w = sm(105, 165, h);
      const cen = mixv(shin, thigh, w);
      cen.addScaledVector(
        dif(V(0, 1, 0).applyQuaternion(A), V(0, 1, 0).applyQuaternion(K)),
        ga(h, 136, 21) * 4.3,
      );
      return q.applyQuaternion(K.clone().slerp(A, w)).add(cen);
    };
    let row;
    m.grid(
      48,
      (stations.length - 1) * 3,
      (u, f, i, j) => {
        if (!i) row = curve(stations, j / 3);
        const [h, w, r] = row,
          a = TAU * u,
          x = sin(a),
          z = cos(a);
        const height = h - (side * x * 13.2 + z * 3.2) * sm(112, 54, h);
        const F = sm(61, 96, h) * sm(290, 250, h),
          drag = 0.38 * sin(k.t * 8 + side);
        const phase =
          h / 10.5 +
          2.97 * x * side +
          1.72 * z +
          0.69 * sin(2 * a - 0.003 * h) +
          drag;
        const diag = sin(phase) + 0.42 * sin(2 * phase - 0.72);
        const cf =
          sin(6 * a + side * h * 0.0264) + 0.42 * cos(a * 9 + side * h * 0.047);
        const slope = mix(2.03 * diag, 1.75 * cf, sm(177, 251, h));
        const drape = F * (slope + 0.51 * cf);
        const point = V(
          x * (w + drape),
          0,
          z * (r + drape) - 2 + 4 * sm(109, 148, h) * sm(235, 176, h),
        );
        const col =
          h < 58
            ? maroon
            : h < 61
              ? gold
              : h < 67
                ? maroon
                : h < 70.9
                  ? gold
                  : ivory;
        let v =
          (1 +
            F *
              (0.068 * min(slope, 0.21) +
                0.016 * cf -
                0.13 * ga(diag, -0.99, 0.29) -
                0.06 * ga(cf, -1.1, 0.24))) *
          (1 - 0.105 * max(0, -x * side) - 0.153 * sm(246, 294, h));
        let dest = world(height, point);
        // Fused split garment. The outer 2/3 of each tube fans around the
        // waist; the remaining arc terminates on a common curved inseam.
        if (h > 187) {
          let phi = (a * side + TAU + PI / 6) % TAU;
          let theta = min(PI, phi * 0.75),
            b = max(0, (phi - (4 * PI) / 3) * 1.5);
          const outside = phi <= (4 * PI) / 3 + 0.0000001;
          const x = outside ? side * sin(theta) : 0;
          const z = outside ? cos(theta) : -cos(b);
          const u = sm(187, 300, h);
          const fold = sin(7 * theta + side * h * 0.052) * sm(0, 0.3, abs(x));
          let h0 = h - 278 + 2 * x - 52 * max(0, sin(b)) ** 1.1;
          let fall = sm(255, 301, h);
          let w = 62 - 12 * fall + fold,
            r = 45 - 7 * fall + 1.45 * fold;
          let wrap = V(w * x, h0, r * z);
          wrap.applyQuaternion(k.hips.clone().slerp(k.upper, 0.57)).add(k.root);
          dest.lerp(wrap, u);
          v *= 1 + 0.036 * fold * u - 0.07 * max(0, sin(b));
        }
        return [dest, v, col, 0.82, col === gold ? 0.35 : 0.023];
      },
      ivory,
      0.9,
    );
  }
}
// Sample the exact evaluated dhoti grid used by legs(), not a proxy or a
// guessed pelvis-height offset. Only the requested thigh ring and its
// neighbours are evaluated, with identical procedural folds and body axes.
export function dhotiLapSurface(k,j){
  const rows=[];let leg=-1;
  const probe={move:()=>{},grid:(U,N,fn)=>{
    leg++;if(leg!==j)return;
    for(const row of [43,46,49]){
      const points=[];
      for(let i=0;i<U;i++)points.push(fn(i/U,row/N,i,row)[0]);
      const maxY=points.reduce((a,b)=>a.y>b.y?a:b);
      rows.push({points,top:maxY});
    }
  }};
  legs(probe,k);
  if(rows.length!==3)return null;
  const center=rows[1].points.reduce((a,b)=>a.add(b),V()).multiplyScalar(1/rows[1].points.length);
  const surface=rows[1].top.clone(),normal=surface.clone().sub(center).normalize();
  const tangent=rows[0].top.clone().sub(rows[2].top).normalize(); // toward knee
  tangent.addScaledVector(normal,-tangent.dot(normal)).normalize();
  if(tangent.z<0)tangent.negate();
  return {surface,normal,tangent};
}
// A floor-length pleated sari shell follows the elderly woman's gait.
// Closed profile and sleeve cuffs replace the young male split dhoti silhouette.
function elderSari(m,k,d){
  const hips=k.root;
  const bottom=k.legs[0].foot.clone().add(k.legs[1].foot).multiplyScalar(.5);
  const knee=k.legs[0].knee.clone().add(k.legs[1].knee).multiplyScalar(.5);
  m.grid(72,42,(u,t)=>{
    const a=TAU*u, x=sin(a), z=cos(a);
    const h=mix(30,hips.y+30,t);
    const c=t<.5?bottom.clone().lerp(knee,t*2):knee.clone().lerp(hips,(t-.5)*2);
    const rx=mix(87,52,sm(.04,1,t)),rz=mix(64,45,sm(.1,1,t));
    const pleat=(1-t)*2.6*cos(16*a+2.5*t)+1.8*sin(9*a+4*t);
    const p=V(c.x+x*(rx+pleat),h+.5*sin(3*a)*(1-t),c.z+z*(rz+pleat));
    return [p,.95+.055*cos(16*a+2*t),t<.055||t>.965?d.trim:d.dhoti];
  },d.dhoti,.7,.01);
  for(const a of k.arms){
    m.move(local(a.S,a.U),()=>m.loft([[-48,19,19],[-45,22,23],[-3,27,28],[12,26,27],[16,17,18]],d.vest,.82,.015,24,2));
    m.move(local(a.S,a.U),()=>m.loft([[-48,20,20],[-44,23,24]],d.trim,.6,.015,24,1));
  }
}
export function wardrobe(m, k) {
  const d=design(k);prepare(m,d.id);
  m.begin();
  legs(m, k);
  vest(m, k);
  if(d.id==="lakshmi")elderSari(m,k,d);
  if(d.wrap!==undefined)angavastram(m,k,d);
  if(d.id==="ila")braid(m,k,d);
  sash(m, k);
  m.end();
}
