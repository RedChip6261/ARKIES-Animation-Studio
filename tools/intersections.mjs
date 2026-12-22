import { createDriver } from "../src/driver.js";
import { V, plus, dif, sat } from "../src/weave.js";
const d = createDriver();
function cap(P, A, B, r) {
  const v = dif(B, A);
  const t = sat(dif(P, A).dot(v) / v.lengthSq());
  return P.distanceTo(plus(A, v, t)) - r;
}
let all = {};
for (let f = 0; f < 604; f++) {
  const k = d.pose(f);
  for (let j = 0; j < 2; j++) {
    const a = k.arms[j],
      leg = k.legs[j];
    for (let l of [0, 15, 33, 44]) {
      const u = V(-a.side * 5, -l, 6)
        .applyQuaternion(a.handQ)
        .add(a.W);
      const c = cap(u, leg.knee, leg.p, 46);
      const t = cap(u, k.root, k.head, 61);
      const z = cap(u, k.neck, k.head, 43);
      for (let [n, v] of Object.entries({ leg: c, spine: t, face: z })) {
        let p = n + j;
        if (v < 0) {
          if (!(p in all)) all[p] = {};
          if (!(f in all[p]) || v < all[p][f]) all[p][f] = Math.floor(v);
        }
      }
    }
  }
}
for (let [p, v] of Object.entries(all))
  console.log(
    p,
    Object.entries(v)
      .map(([k, i]) => k + ":" + i)
      .join(" "),
  );
