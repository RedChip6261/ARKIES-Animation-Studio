import { createDriver } from "../src/driver.js";
import { V, Q, Y, plus } from "../src/weave.js";
const d = createDriver();
let top = {},
  bottom = {},
  prev = null;
const stat = (s, f, x) => {
  if (!(s in top) || top[s][0] < x) top[s] = [x, f];
  if (!(s in bottom) || bottom[s][0] > x) bottom[s] = [x, f];
};
for (let f = 0; f < 604; f++) {
  let k = d.pose(f);
  for (let j = 0; j < 2; j++) {
    const a = k.arms[j],
      leg = k.legs[j],
      old = prev?.legs[j],
      oldA = prev?.arms[j];
    stat("upper", f, a.E.distanceTo(a.S));
    stat("fore", f, a.W.distanceTo(a.E));
    stat("thigh", f, leg.knee.distanceTo(leg.p));
    stat("shin", f, leg.knee.distanceTo(leg.foot));
    stat("max extension", f, leg.foot.distanceTo(leg.p));
    if (old) {
      for (let p of ["foot", "p", "knee"])
        stat("vel " + p, f, old[p].distanceTo(leg[p]));
      for (let p of ["S", "E", "W"])
        stat("vel " + p, f, oldA[p].distanceTo(a[p]));
      for (let p of ["U", "L", "handQ"])
        stat("theta " + p, f, (oldA[p].angleTo(a[p]) * 180) / Math.PI);
      for (let p of ["A", "K", "toe"])
        stat("theta " + p, f, (old[p].angleTo(leg[p]) * 180) / Math.PI);
      stat("root", f, k.root.distanceTo(prev.root));
    }
    stat("distance from head", f, a.W.distanceTo(k.head));
    stat("fist", f, a.W.distanceTo(k.arms[1 - j].W));
    stat("punch X", f, a.W.x);
  }
  prev = k;
}
for (let v of Object.keys(top))
  console.log(
    v,
    bottom[v][0].toFixed(3),
    bottom[v][1],
    top[v][0].toFixed(3),
    top[v][1],
  );
