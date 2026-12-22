import { boot } from "./costume.js";
import { Weave } from "./weave.js";
import {
  T,
  V,
  Q,
  X,
  Y,
  Z,
  rot,
  local,
  plus,
  dif,
  cross,
  mix,
  mixv,
  axes,
  sm,
  ga,
  sat,
  D,
  cos,
  sin,
  sqrt,
  max,
  min,
} from "./weave.js";
import { createKrishnaRig } from "./rig.js";
import data from "../data/motion.json" with { type: "json" };
// Reuse *timing*, contacts & joint targets only. Instantiate a new 3-D
// bone tree with independent yaw, roll, stride width and a two-sphere IK solve.
const times = Float32Array.from({ length: 605 }, (_, i) => i / 48);
function sphereKnee(hip, ankle, pole) {
  const d = dif(ankle, hip),
    len = d.length();
  d.normalize();
  const t = (142 * 142 - 136 * 136 + len * len) / (2 * len);
  const bend = pole.clone().addScaledVector(d, -d.dot(pole)).normalize();
  return hip
    .clone()
    .addScaledVector(d, t)
    .addScaledVector(bend, sqrt(max(0, 142 * 142 - t * t)));
}
function place(b, p, q) {
  b.position.copy(p);
  b.quaternion.copy(q);
  if (b.parent) {
    b.parent.worldToLocal(b.position);
    b.quaternion.premultiply(b.parent.getWorldQuaternion(Q()).invert());
  }
  b.updateWorldMatrix(true, false);
}
export function createDriver() {
  const reference = new Weave("Sole support function", 1800);
  boot(reference, { side: 1, foot: V(), toe: Q() });
  function contact(roll) {
    let depth = -Infinity,
      c = cos(roll * D),
      s = sin(roll * D);
    for (let i = 0; i < reference.n; i++) {
      depth = max(
        depth,
        reference.pos[3 * i + 2] * s - reference.pos[3 * i + 1] * c,
      );
    }
    return depth;
  }
  const source = createKrishnaRig(T, data.hierarchy, {
    ...data.clip,
    tracks: data.clip.tracks.map((k) => ({ ...k, times })),
  });
  const B = {};
  for (const [name, parent] of Object.entries({
    ...data.hierarchy,
    Neck: "Chest",
  })) {
    const b = new T.Bone();
    b.name = name;
    B[name] = b;
    if (parent) B[parent].add(b);
  }
  for (const n of ["Near", "Far"])
    for (let f = 0; f < 5; f++)
      for (let j = 0; j < 3; j++) {
        const name = n + "Digit" + f + "_" + j,
          p = j === 0 ? B[n + "Hand"] : B[n + "Digit" + f + "_" + (j - 1)];
        const b = (B[name] = new T.Bone());
        b.name = name;
        p.add(b);
      }
  function pose(frame, options = {}) {
    const f = min(603, max(0, Math.round(frame))),
      t = f / 48;
    source.seek(f);
    const C = source.controls;
    const pt = (n) => {
      let a = C[n].getWorldPosition(V());
      return V(0, a.y / 0.003, -a.x / 0.003);
    };
    const deg = (n) => {
      let r = C[n].getWorldQuaternion(Q());
      return (((2 * Math.atan2(r.z, r.w)) / D + 540) % 360) - 180;
    };
    const [, , , travel, turn, run, grip, ...atk] = data.direction[f];
    const fight = sm(324, 356, f),
      leap = sm(220, 238, f) * (1 - sm(304, 323, f)),
      punch = atk[0] - atk[1] + atk[2] - atk[3];
    const g = cos((f / 24) * Math.PI) * (1 - sm(90, 118, f)),
      h = sin((f / 24) * Math.PI) * (1 - sm(90, 118, f));
    const root = pt("Pelvis"),
      z = root.z;
    root.z = 0;
    root.x = 6 * h + 3 * punch + 4 * sin(t * 5) * fight;
    const lean = deg("Chest"),
      pitch = deg("Head");
    const yaw = mix(turn * 1.13, -turn * 0.96, fight),
      hipyaw = mix(-turn * 0.73, -10 - 10 * punch, fight);
    const roll = -1.9 * h - 2.3 * punch + run * 1.6 * sin(t * 9.4);
    const upper = rot(lean, yaw, roll, "XZY"),
      hips = rot(0, hipyaw, -roll * 0.6);
    const chest = local(root, upper),
      hip = local(root, hips);
    let headYaw =
      8 * ga(f, 12, 24) -
      8 * ga(f, 60, 16) +
      3 * sin(t * 4) * (1 - fight) +
      punch * -3;
    let headQ = rot(pitch, headYaw, -1.3 * h + 2.6 * punch - 0.9, "YXZ");
    const neck = chest(V(0, 184, 3)),
      head = chest(V(0, 201, 7));
    const neckQ = upper.clone().slerp(headQ, 0.38);
    place(B.Pelvis, root, hips);
    place(B.Chest, chest(V(0, 26, 0)), upper);
    place(B.Neck, neck, neckQ);
    place(B.Head, head, headQ);
    place(B.Sash, chest(V(0, 39, 0)), upper);
    const legs = [],
      arms = [];
    for (let j = 0; j < 2; j++) {
      const side = 1 - 2 * j,
        n = j ? "Far" : "Near",
        foot = pt(n + "Foot"),
        p = hip(V(27 * side, 0, 0));
      foot.z -= z;
      foot.y += 4 * side;
      foot.x = (23 + 24 * (j ? sm(252, 288, f) : sm(328, 350, f))) * side;
      const roll = deg(n + "Foot");
      // Convert the authored heel/ball contact onto the measured support
      // function of the digit mesh. Keep the yaw change in the airborne phase.
      const c = cos(roll * D),
        sr = sin(roll * D),
        pivot = roll > 0 ? 48 : -17;
      const air = max(0, foot.y - (22 * c + pivot * sr));
      foot.y = contact(roll) + air;
      const toeYaw = side * (5 + (j ? 26 * sm(252, 288, f) : 0));
      const shift = pivot * (1 - c) + 22 * sr;
      foot.x += sin(toeYaw * D) * shift;
      foot.z += (cos(toeYaw * D) - 1) * shift;
      let toe = rot(roll, toeYaw);
      const knee = sphereKnee(p, foot, V((0.08 + 0.19 * fight) * side, 0, 1));
      const thigh = dif(p, knee).normalize(),
        shin = dif(knee, foot).normalize();
      const A = axes(thigh, cross(X, thigh)), // fixed lateral hinge
        K = axes(shin, cross(X, shin));
      place(B[n + "Thigh"], p, A);
      place(B[n + "Shin"], knee, K);
      place(B[n + "Foot"], foot, toe);
      legs.push({ side, p, knee, foot, A, K, toe });
      const a = deg(n + "UpperArm"),
        b = deg(n + "Forearm") + 22.5 * (atk[1 - j] + atk[3 - j]);
      const drive = atk[j] + atk[j + 2];
      const S = chest(V(61 * side, 153, 0));
      const lift = 0.093 + 0.035 * sin(t * 6 + j) + 0.04 * run + 0.06 * leap;
      const eX =
        side * mix(lift * 99 + run * 9 + leap * 6, 20 - 15 * drive, fight);
      const E = plus(
        S,
        V(
          eX,
          -cos(a * D) * sqrt(99 ** 2 - eX ** 2),
          -sin(a * D) * sqrt(99 ** 2 - eX ** 2),
        ),
      );
      const bring = sm(-12, -62, b);
      // Open up the hand arc around the knot in the passing pose.
      const z0 = E.z - sin(b * D) * 88,
        y0 = E.y - root.y - cos(b * D) * 88;
      const back = sm(-42, -126, z0);
      const forward = sm(48, 144, z0);
      const open = sm(103, 1, y0);
      const nearKnee =
        (1 - sm(-15, 36, y0)) * sm(215, 241, f) * (1 - sm(316, 345, f));
      let wanted =
        (j ? 84 : 92) +
        nearKnee * 9 -
        20 * back -
        42 * forward * (1 - 0.76 * nearKnee) -
        12 * (1 - open);
      let wX = mix(
        (wanted + side * root.x) * side - E.x,
        side * (-30 - 11 * drive + 5 * ga(f, 366, 6)),
        fight,
      );
      const W = plus(
        E,
        V(
          wX,
          -cos(b * D) * sqrt(88 ** 2 - wX ** 2),
          -sin(b * D) * sqrt(88 ** 2 - wX ** 2),
        ),
      );
      const ex = dif(S, E).normalize(),
        wr = dif(E, W).normalize();
      const U = axes(ex, cross(X, ex)),
        L = axes(wr, cross(X, wr));
      const gripA =
        options.grip ?? min(1, grip * 0.95 + 0.055 * sin(4 * t + j) + 0.045);
      const handQ = L.clone().multiply(
        rot(
          3 + leap * 5,
          -side * (10 + drive * 61 + run * 9),
          -side * (2 + bring * 3),
        ),
      );
      place(B[n + "UpperArm"], S, U);
      place(B[n + "Forearm"], E, L);
      place(B[n + "Hand"], W, handQ);
      arms.push({ n, side, S, E, W, U, L, handQ, grip: gripA, drive });
    }
    const blink = max(
      ...[63, 210, 290, 339, 456, 562].map((k) => ga(f, k, 2.2)),
    );
    return {
      t,
      f,
      root,
      z,
      upper,
      hips,
      head,
      headQ,
      neck,
      neckQ,
      blink,
      fight,
      run,
      leap,
      arms,
      legs,
      atk,
      B,
      place,
      drive: max(...atk),
    };
  }
  return { pose, B };
}
