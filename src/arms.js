import {design,prepare,sealThread} from "./cast.js";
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
import {solveDigit} from "./handInteraction.js";
function hand(m, k, A) {
  const {skin}=design(k);
  const { W, side: s, handQ: q, n, grip: g } = A;
  const marker = local(W, q);
  const interaction=A.interaction;
  if(interaction){ A.fingerMarkers=[]; A.fingerClearance=[]; }
  // Hand +Z runs from little finger to index. -X*side is the palm.
  const flat=A.flat||0;
  // The wall-facing plane is seven local units from the wrist. Compress only
  // soft pads during contact. The straightened thumb fans toward +local Z.
  const pad=p=>{
    if(flat&&-s*p.x>6.61){
      const depth=6.61+.39*Math.tanh((-s*p.x-6.61)/.39);
      p.x=mix(p.x,-s*depth,flat);
    }
    return marker(p);
  };
  m.move(pad, () => {
    m.loft(
      [
        [-28, 2, 8, 2],
        [-26, 4.8, 11.6, 1],
        [-24, 6.6, 13, 1],
        [-19, 6.94, 13.6, 0.45],
        [-12, 6.6, 12.6, 0],
        [-6, 6.4, 10.4],
        [1, 6.45, 10.55],
        [6, 6.6, 10.4],
      ],
      skin,
      0.69,
      0.034,
      22,
      2,
      (p, a, t) => {
        p.x += s * ((-1.36 * p.z ** 2) / 160 - 0.74 * sm(-13, -27, p.y));
        return [p, 1 - 0.14 * sm(-21, -28, p.y)];
      },
    );
    m.loft(
      [
        [-21, 0.2, 0.25, 7, -s * 3.1],
        [-17, 4.4, 5.9, 7.3, -s * 3.6],
        [-12, 4.6, 6.4, 7.8, -s * 3.4],
        [-6, 3.3, 4.7, 6.71, -s * 3.28],
        [0, 0.8, 1, 6, -s * 3],
      ],
      rgb(skin, 0.99),
      0.22,
      0.04,
      14,
      2,
    );
    const finger = (j, arr, width, dir) => {
      if(interaction){
        const curl=j===4?interaction.oppose:(A.curls?.[j]??g);
        const solved=solveDigit(j,s,curl,interaction.spread,q,W,interaction.obstacle);
        arr=solved.curve;
        A.fingerMarkers[j]=arr.map(p=>marker(V(...p)).toArray());
        A.fingerClearance[j]=Number.isFinite(solved.clearance)?solved.clearance:null;
      }
      for (let i = 0; i < 3; i++) {
        const a = arr[i],
          b = arr[i + 1],
          p = V(...a),
          an = V(...b)
            .sub(p)
            .normalize();
        k.place(
          k.B[n + "Digit" + j + "_" + i],
          marker(p),
          q.clone().multiply(axes(an, dir)),
        );
      }
      const refined=k.character==='krishna'&&!!interaction;
      // Keep animated centerlines and all mesh index counts; taper the
      // distal pad and flatten oversize knuckles only for E002 Krishna.
      const rr=refined?[1.08,.90,.76,.55,.01]:[1.23,.99,.88,.73,.01];
      const rz=refined?[1.06,.91,.74,.54,.01]:[1.13,.97,.86,.73,.01];
      const ww=refined&&j===4?width*.88:width;
      const pts = arr.map(([x, y, z], i) => [
        x,
        y,
        z,
        ww*rr[i],
        ww*rz[i],
      ]);
      m.lock(pts, skin, 0.385, 0.025, dir, 10, 3, false, (p, a, f, r) => [
        p,
        refined?0.95+0.045*sin(PI*f)+0.022*cos(a):0.91 + 0.115 * sin(PI * f) + 0.03 * cos(a),
      ]);
    };
    for (let j = 0; j < 4; j++) {
      const len = [24.2, 26.7, 24.6, 20][j],
        w = [3.42, 3.52, 3.37, 2.95][j];
      const a = [9.36, 2.94, -3.26, -9.25][j],
        x = (1.12 - 0.02 * a * a) * s,
        y = [-22, -23.9, -23.1, -21.5][j];
      const curve = [[x, y, a]];
      let p = V(x, y, a),
        spread = (1 - (A.curls?.[j]??g)) * D * [6,1,-3,-10][j]*(1+.59*(A.spread||0));
      for (let i = 0; i < 4; i++) {
        const theta =
          D *
          mix(
            [4, 14, 21, 28][i] + j * 3.5,
            [69, 152, 220, 226][i] + j * 1.6,
            A.curls?.[j]??g,
          );
        p.addScaledVector(
          V(-s * sin(theta), -cos(theta), sin(spread)).normalize(),
          len * [0.46, 0.3, 0.16, 0.08][i],
        );
        curve.push(p.toArray());
      }
      finger(j, curve, w, Z);
    }
    // Thumb opposition: the thumb wraps across the middle and index, not inside them.
    const rest = [
      [-3, -8, 8],
      [-7.2, -13.6, 13.5],
      [-10.6, -19.9, 16.5],
      [-12.9, -25.5, 16.3],
      [-13.8, -27.5, 15.85],
    ];
    const clench = [
      [-4, -8, 8],
      [-10, -13, 13.45],
      [-14.46, -18.91, 9.14],
      [-16, -22, 3.2],
      [-16, -22.9, 1],
    ];
    const pressed=[[-3,-8,8],[-4,-12.7,14.7],[-4.7,-18.7,19.1],[-4.9,-24.1,23.2],[-4.9,-25.8,24.5]];
    finger(
      4,
      rest.map((a, i) =>
        a.map((x, j) => mix(mix(x, clench[i][j], A.curls?.[4]??g),pressed[i][j],flat) * (j ? 1 : s)),
      ),
      4.17,
      X,
    );
  });
}
export function arms(m, k) {
  const d=design(k),{skin}=d;
  const build=d.build;const tied=d.id==="krishna"&&!!k.thread;
  prepare(m,d.id+(tied?":thread":""));
  m.begin();
  for (const A of k.arms) {
    const { side: s, S, E, W, U, L, handQ, drive } = A;
    // One deltoid-to-wrist mesh. Distances from the elbow; interior stations
    // use radial interpolation at the hinge instead of two overlapping solids.
    const stations = [
      [-88.8, 6.4, 9.4],
      [-84, 7.2, 10],
      [-70, 8.24, 10.9],
      [-53, 10.67, 13.24],
      [-35, 14.19, 15.69],
      [-26, 15.2, 16.3],
      [-16, 14.5, 15.43],
      [-8, 13.75, 14.84],
      [0, 13.56, 14],
      [10, 13.5, 14.47],
      [20, 14.33, 16],
      [36, 15.6, 18],
      [47, 16.12, 18.66],
      [57, 16.2, 18.41],
      [64, 16.65, 18.32],
      [73, 18.36, 20.6],
      [86, 21.2, 23],
      [97, 22.44, 23.4],
      [105, 21.76, 22.4],
      [113, 18.46, 19.2],
      [119, 12.54, 13.4],
      [122, 6, 6.5],
      [123, 0.1, 0.1],
    ];
    const a0 = dif(S, E).normalize(),
      a1 = dif(E, W).normalize();
    let row;
    m.grid(
      26,
      (stations.length - 1) * 2,
      (u, v, i, j) => {
        if (!i) row = curve(stations, j / 2);
        let [h, w, d] = row,
          a = TAU * u,
          x = sin(a),
          z = cos(a),
          delta = sm(-19, 19, h);
        const flex = 1 - a0.dot(a1);
        const y = h;
        const q = L.clone().slerp(U, delta);
        const c0 = plus(E, a1, h),
          c1 = plus(E, a0, h);
        let center = mixv(c0, c1, delta);
        center.addScaledVector(dif(a0, a1), ga(h, 0, 12) * 1.5);
        const bicep = ga(h, 43, 17) * max(z, 0);
        const carve = ga(h, 64 + x * s * 6, 5) * ga(x * s, 0.68, 0.32);
        const r = (1 - 0.034 * carve)*(1+(build-1)*sm(-24,42,h)*sm(130,85,h));
        // transition to an inward, broader cap at the acromion
        const cap = sm(99, 126, h);
        let pos = V(
          x * w * r - s * cap * 6,
          0,
          z * (d * r + 1.5 * bicep * flex) -
            2.3 * ga(h, 2, 9) -
            0.9 * ga(h, 87, 23),
        );
        pos.z -= max(0, z) * ga(h, 0, 16) * flex * 3;
        pos.applyQuaternion(q).add(center);
        return [
          pos,
          1 +
            0.038 * bicep -
            0.09 * carve -
            0.12 * ga(h, 0, 7) * max(0, z) -
            0.112 * ga(h, 84, 37) * max(0, -s * x),
        ];
      },
      skin,
      0.91,
      0.048,
    );
    // Layered linen bracers, narrow gilt stops and russet binding.
    if(tied && s===-1)sealThread(m,A,k.threadTightness);
    if(d.id==="shiva"||d.id==="ila"||d.id==="guru"){
      m.move(local(W,L),()=>{
        const metal=d.id==="ila",h=metal?8:d.id==="guru"?5:27;
        for(let i=0;i<4;i++){
          const y=3+i*h/4,w=8.36+.131*y,z=11.6+.137*y;
          m.loft([[y-.3,w-.6,z-.5],[y,w,z],[y+1,w+.6,z+.65],[y+h/4,w+.87,z+.86],[y+h/4+.4,w,z]],metal?0xbcd8e7:d.id==="guru"?0x63332a:rgb(0x51312a,1-.086*(i%2)),.58,metal?.42:.035,24,2,
            (p,a)=>{p.y+=sin(a)*1.16;return [p,1+.064*cos(3*a)]});
        }
      });
    }
    if(d.id==="krishna")m.move((p)=>{
      if(tied&&s===-1)p.y+=7*sm(46,0,p.y);
      return p.applyQuaternion(L).add(W);
    }, () => {
      const braces = [
        [1.88, 6, 9],
        [2, 7.3, 10.45],
        [3, 8.9, 12],
        [6, 9.2, 12],
        [8, 8.71, 11.9],
        [12, 9.16, 12.3],
        [18, 10.56, 12.79],
        [27, 11.34, 14.34],
        [37, 13, 15.4],
        [44, 14.87, 16.53],
        [50, 15.86, 17.63],
        [53, 15.99, 17.66],
        [55, 14.78, 16.7],
        [55.02, 12.62, 13.5],
      ];
      m.loft(braces, steel, 0.79, 0.077, 24, 2);
      for (let j = 0; j < 5; j++) {
        const y = 4 + j * 11,
          trim = j === 0 || j === 4;
        const strip = [-0.2, 0, 0.52, 1, 1.6, 2.15].map((d, i) => {
          const [h, w, z] = across(braces, y + d),
            off = [0, 0.57, 0.85, 0.96, 0.65, 0.065][i];
          return [h, w + off, z + off];
        });
        m.loft(
          strip,
          trim ? gold : 0x1c192b,
          0.23,
          trim ? 0.45 : 0.07,
          24,
          1,
          (p, a, t) => {
            p.y += trim ? 0.5 : 2.86 * cos(a) * s;
            return [
              p,
              1,
              trim
                ? t > 0.55
                  ? 0xd58437
                  : gold
                : t > 0.5
                  ? 0x494357
                  : 0x1c192b,
            ];
          },
        );
      }
    });
    hand(m, k, A);
  }
  m.end();
}
