// All points in pattern units. Camera-independent, indexed surfaces with a shared
// edge attribute for the second (inverted-hull) pass. No sprites, no shape assets.
import * as T from "../vendor/three.module.min.js";
export { T };
export const { PI, sin, cos, exp, sqrt, pow, abs, max, min, atan2, hypot } =
    Math,
  TAU = 2 * PI,
  D = PI / 180;
export const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z),
  Q = () => new T.Quaternion(),
  X = V(1),
  Y = V(0, 1),
  Z = V(0, 0, 1);
export const rot = (x = 0, y = 0, z = 0, order = "YXZ") =>
  Q().setFromEuler(new T.Euler(x * D, y * D, z * D, order));
export const mix = (a, b, t) => a + t * (b - a),
  mixv = (a, b, t) => a.clone().lerp(b, t),
  plus = (a, b, n = 1) => a.clone().addScaledVector(b, n),
  dif = (a, b) => a.clone().sub(b),
  cross = (a, b) => V().crossVectors(a, b);
export const sat = (n) => Math.min(1, Math.max(0, n)),
  sm = (a, b, x) => {
    const s = sat((x - a) / (b - a));
    return s * s * (3 - 2 * s);
  },
  ga = (x, c, w) => exp(-(((x - c) / w) ** 2));
export function curve(rows, t, tension = 0.85) {
  let k = min(rows.length - 2, Math.floor(t)),
    a = rows[max(0, k - 1)],
    b = rows[k],
    c = rows[k + 1],
    d = rows[min(rows.length - 1, k + 2)];
  t -= k;
  return b.map(
    (x, i) =>
      mix(x, c[i], t * t * (3 - 2 * t)) +
      t * (1 - t) * tension * 0.5 * ((c[i] - a[i]) * (1 - t) - (d[i] - x) * t),
  );
}
export function across(rows, v) {
  let i = 0;
  while (i < rows.length - 2 && v > rows[i + 1][0]) ++i;
  return curve(rows, i + sat((v - rows[i][0]) / (rows[i + 1][0] - rows[i][0])));
}
export function axes(y, front = Z) {
  const x = cross(y, front).normalize(),
    z = cross(x, y);
  return Q().setFromRotationMatrix(new T.Matrix4().makeBasis(x, y, z));
}
export const L = (p, q = (v) => v) => q(p);
export const local = (p, q) => (v) => v.applyQuaternion(q).add(p);
const H = new Map();
export function rgb(c, k = 1) {
  if (typeof c !== "number") return c.map((x) => x * k);
  if (!H.has(c))
    H.set(c, [(c >> 16) / 255, ((c >> 8) & 255) / 255, (c & 255) / 255]);
  const r = H.get(c);
  return k === 1 ? r : [r[0] * k, r[1] * k, r[2] * k];
}
export function fade(a, b, k) {
  a = rgb(a);
  b = rgb(b);
  return [mix(a[0], b[0], k), mix(a[1], b[1], k), mix(a[2], b[2], k)];
}
export const skin = 0xc87b51,
  lip = 0x612f2a,
  shade = 0x9c513f,
  black = 0x241526,
  hair = 0x231f33,
  hair2 = 0x35334a,
  gold = 0xe6a343,
  amber = 0xfbd07a,
  rust = 0xad3621,
  belt = 0x85231a,
  cloth = 0x24335c,
  ivory = 0xf4debb,
  maroon = 0x842629,
  steel = 0x303043;
// build once, reuse attribute storage. Grid dimensions are invariant across the animation.
export class Weave {
  constructor(name, cap = 70000) {
    this.name = name;
    this.g = new T.BufferGeometry();
    this.g.name = name;
    this.pos = new Float32Array(cap * 3);
    this.col = new Float32Array(cap * 3);
    this.params = new Float32Array(cap * 2);
    this.idx = new Uint32Array(cap * 6);
    this.local = (p) => p;
    this.begin();
  }
  begin() {
    this.n = 0;
    this.i = 0;
    this.id = 0;
    return this;
  }
  move(fn, cb) {
    let prev = this.local;
    this.local = (p) => prev(fn(p));
    cb();
    this.local = prev;
  }
  grid(u, v, fn, col, edge = 1, shine = 0, wrap = true, flip = false) {
    const n = this.n,
      w = u + (!wrap ? 1 : 0);
    for (let j = 0; j <= v; j++) {
      for (let i = 0; i < w; i++) {
        const obj = fn(i / u, j / v, i, j);
        const p = this.local(obj.isVector3 ? obj : obj[0]);
        const s = obj[1] ?? 1;
        const c = rgb(obj[2] ?? col);
        const at = this.n++;
        p.toArray(this.pos, at * 3);
        this.col[3 * at] = c[0] * s;
        this.col[3 * at + 1] = c[1] * s;
        this.col[3 * at + 2] = c[2] * s;
        this.params[2 * at] = obj[3] ?? edge;
        this.params[2 * at + 1] = obj[4] ?? shine;
      }
    }
    if (this.ready) {
      this.i += 6 * u * v;
      return;
    }
    for (let j = 0; j < v; j++)
      for (let i = 0; i < u; i++) {
        let a = n + j * w + i,
          b = n + j * w + ((i + 1) % w);
        if (flip) {
          const t = b;
          b = a;
          a = t;
        }
        let q = this.i;
        this.i += 6;
        this.idx[q] = a;
        this.idx[q + 1] = b;
        this.idx[q + 2] = a + w;
        this.idx[q + 3] = b;
        this.idx[q + 4] = b + w;
        this.idx[q + 5] = a + w;
      }
  }
  end() {
    const g = this.g;
    if (!this.ready) {
      if (this.n > this.pos.length / 3 || this.i > this.idx.length)
        throw Error("Short buffer " + this.name + " " + this.n);
      for (const [nm, a, d] of [
        ["position", this.pos, 3],
        ["tint", this.col, 3],
        ["style", this.params, 2],
      ])
        g.setAttribute(
          nm,
          new T.BufferAttribute(a.subarray(0, this.n * d), d).setUsage(
            T.DynamicDrawUsage,
          ),
        );
      g.setIndex(new T.BufferAttribute(this.idx.subarray(0, this.i), 1));
      this.ready = true;
    }
    if (this.n !== g.attributes.position.count || this.i !== g.index.count)
      throw Error("topology changed " + this.name);
    g.computeVertexNormals();
    for (const a of Object.values(g.attributes)) a.needsUpdate = true;
    return g;
  }
  // profile [height, radius along X, radius along Z, shift Z, shift X, value]
  loft(rows, col, edge = 1, shine = 0, N = 32, M = 2, mod = null) {
    const r = rows.map(([y, x, z = x, d = 0, b = 0, s = 1]) => [
        y,
        x,
        z,
        d,
        b,
        s,
      ]),
      v = (rows.length - 1) * M;
    let row;
    this.grid(
      N,
      v,
      (u, f, i, j) => {
        if (!i) row = curve(r, j / M);
        const a = u * TAU,
          [y, w, h, d, b, s] = row,
          p = V(b + max(0.008, w) * sin(a), y, d + max(0.008, h) * cos(a));
        return mod ? mod(p, a, f, s, row) : [p, s];
      },
      col,
      edge,
      shine,
    );
  }
  // Variable elliptical cross-section sweep. Stable frame chosen from an
  // authored reference normal (Z), or explicit width direction (X).
  lock(
    points,
    c,
    edge = 0.5,
    shine = 0,
    guide = Z,
    N = 10,
    S = 2,
    width = false,
    mod = null,
  ) {
    let rs = points.map(([x, y, z, w, h = w, k = 1]) => [x, y, z, w, h, k]);
    const m = (rs.length - 1) * S;
    let X1, Z1, cen, s, r, h;
    this.grid(
      N,
      m,
      (u, f, i, j) => {
        if (!i) {
          const row = curve(rs, j / S);
          cen = V(...row);
          s = row[5];
          r = max(0.012, row[3]);
          h = max(0.012, row[4]);
          const a = curve(rs, min(rs.length - 1, j / S + 0.008)),
            b = curve(rs, max(0, j / S - 0.008));
          const y = dif(V(...a), V(...b)).normalize();
          const ref = typeof guide === "function" ? guide(f) : guide;
          if (width) {
            Z1 = cross(ref, y).normalize();
            X1 = cross(y, Z1);
          } else {
            X1 = cross(y, ref).normalize();
            Z1 = cross(X1, y);
          }
        }
        const a = TAU * u,
          p = cen
            .clone()
            .addScaledVector(X1, r * sin(a))
            .addScaledVector(Z1, h * cos(a));
        return mod ? mod(p, a, f, s) : [p, s];
      },
      c,
      edge,
      shine,
    );
  }
}
