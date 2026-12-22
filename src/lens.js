import { V, sin, cos, D, mix, sm, sat, ga, across } from "./weave.js";
const keys = [
  [0, -36, 4, 1530, 281, 0],
  [48, 1, 8, 1405, 290, 2],
  [96, 33, 12, 1390, 286, 12],
  [130, 56, 7, 1453, 287, 26],
  [176, 83, 1, 1455, 269, 39],
  [210, 98, 5, 1410, 264, 34],
  [240, 113, 7, 1270, 224, 46],
  [258, 128, -1, 1560, 324, 34],
  [270, 141, -4, 1590, 374, 20],
  [288, 152, -3, 1492, 288, 13],
  [303, 160, -1, 1375, 233, 36],
  [336, 183, 2, 1360, 290, 9],
  [375, 213, 6, 1407, 267, 32],
  [412, 237, 9, 1322, 264, 51],
  [435, 253, 4, 1380, 259, 70],
  [467, 272, 0, 1335, 263, 65],
  [500, 285, -1, 1280, 259, 48],
  [535, 299, -4, 1330, 265, 72],
  [564, 312, 0, 1300, 251, 57],
  [586, 320, -3, 1268, 258, 62],
  [603, 329, -4, 1220, 276, 52],
];
export function direct(k, options) {
  let [f, yaw, pitch, dist, y, z] = across(keys, k.f);
  let look = V(0, y, z);
  if (options.mode === "head") {
    look = k.head.clone().add(V(0, 32, 0));
    dist = 232;
  }
  if (options.mode === "full") {
    look = V(0, 288, 0);
    dist = 1290;
  }
  if (options.mode === "close") {
    look = k.head.clone().add(V(0, -28, 0));
    dist = 585;
  }
  if (options.mode === "hand") {
    look = k.arms[0].W.clone();
    dist = 240;
  }
  if (options.mode === "free") {
    look = V(0, y, z * 0.36);
    dist = 1470;
  }
  let a = (options.az ?? yaw) * D,
    e = (options.el ?? pitch) * D;
  const radial = V(sin(a) * cos(e), sin(e), cos(a) * cos(e));
  return { look, radial, dist, a, e };
}
