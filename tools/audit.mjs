import { createDriver } from "../src/driver.js";
import { V, Q, T, Weave, Z, plus, dif, sm, sat } from "../src/weave.js";
import { wardrobe } from "../src/costume.js";
import { arms } from "../src/arms.js";
import { portrait } from "../src/portrait.js";
import { direct } from "../src/lens.js";
import fs from "node:fs";
const d = createDriver(),
  c = new T.PerspectiveCamera(33, 9 / 16, 24, 20000),
  outfit = new Weave("Wardrobe"),
  hands = new Weave("Arms"),
  hair = new Weave("Hair"),
  face = new Weave("Face"),
  report = {},
  csv = [
    "frame,left,right,top,bottom,floor:minimum,left:kneePole,right:kneePole,thigh:peakError,shin:peakError,arm:peakError,forearm:peakError,stanceXZDrift,headToFist,handToThigh",
  ];
function cap(P, A, B) {
  const v = dif(B, A);
  const t = sat(dif(P, A).dot(v) / v.lengthSq());
  return P.distanceTo(plus(A, v, t));
}
let prev = null,
  total = 0;
for (let f = 0; f < 604; f++) {
  let k = d.pose(f),
    { a, e, radial, dist, look } = direct(k, {});
  c.position.copy(look).addScaledVector(radial, dist);
  c.lookAt(look);
  c.updateMatrixWorld();
  wardrobe(outfit, k);
  arms(hands, k);
  portrait(hair, face, k);
  let lo = Infinity,
    x = 1,
    y = 1,
    z = 1,
    w = 1,
    H = Infinity,
    L = Infinity;
  const mat = c.projectionMatrix.clone().multiply(c.matrixWorldInverse);
  const faceM = mat
    .clone()
    .multiply(new T.Matrix4().compose(k.head, k.headQ, V(1, 1, 1)));
  let p = V();
  for (let b of [outfit, hands, hair, face]) {
    const m = b === hands || b === outfit ? mat : faceM;
    for (let i = 0; i < b.n; i++) {
      p.fromArray(b.pos, 3 * i);
      if (b === outfit) lo = Math.min(lo, p.y);
      p.applyMatrix4(m);
      x = Math.min(x, 1 + p.x);
      y = Math.min(y, 1 - p.x);
      z = Math.min(z, 1 - p.y);
      w = Math.min(w, 1 + p.y);
    }
  }
  let near = [];
  const delta = [0, 0, 0, 0];
  let drift = 0;
  for (let j = 0; j < 2; j++) {
    const A = k.arms[j],
      l = k.legs[j],
      M = dif(l.foot, l.p);
    const mid = plus(l.p, M, dif(l.knee, l.p).dot(M) / M.lengthSq());
    near.push(l.knee.z - mid.z);
    const values = [
      l.p.distanceTo(l.knee) - 142,
      l.knee.distanceTo(l.foot) - 136,
      A.S.distanceTo(A.E) - 99,
      A.E.distanceTo(A.W) - 88,
    ];
    for (let i = 0; i < 4; i++)
      delta[i] = Math.max(delta[i], Math.abs(values[i]));
    if (
      prev &&
      Math.abs(l.foot.y - 21.99) < 0.001 &&
      Math.abs(prev.legs[j].foot.y - 21.99) < 0.001
    ) {
      const a = prev.legs[j].foot;
      drift = Math.max(
        drift,
        Math.hypot(a.x - l.foot.x, a.z + prev.z - l.foot.z - k.z),
      );
      total++;
    }
    for (let tip of [0, 13, 29, 42]) {
      let pt = V(-5 * A.side, -tip, 6)
        .applyQuaternion(A.handQ)
        .add(A.W);
      H = Math.min(H, pt.distanceTo(k.head));
      L = Math.min(L, cap(pt, l.p, l.knee));
    }
  }
  let cols = [
    540 * x,
    540 * y,
    960 * z,
    960 * w,
    lo,
    ...near,
    ...delta,
    drift,
    H,
    L,
  ];
  cols.forEach((t, i) => {
    if (!Number.isFinite(t)) throw Error("non-finite pose " + f);
    const key = csv[0].split(",")[i + 1],
      down = i < 7 || i > 11;
    if (
      !(key in report) ||
      (down ? t < report[key].value : t > report[key].value)
    )
      report[key] = { value: t, at: f };
  });
  csv.push([f, ...cols.map((v) => v.toFixed(5))].join(","));
  prev = k;
}
console.log(report, "contacts", total);
fs.mkdirSync("qa", { recursive: true });
fs.writeFileSync("qa/poses.csv", csv.join("\n") + "\n");
fs.writeFileSync(
  "qa/geometry.json",
  JSON.stringify(
    {
      frames: 604,
      bodyVertices: outfit.n + hands.n + hair.n + face.n,
      bones: Object.keys(d.B).length,
      adjacentPlantedFootPairs: total,
      extrema: report,
    },
    null,
    2,
  ),
);
