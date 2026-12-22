// A distant, wrapped sky frieze, drawn procedurally at startup. Ground,
// contact penumbrae, architecture and the character use different depths.
import { T, V, D, sm, ga, mix, cos, sin, PI, TAU, rot } from "./weave.js";
function rng(seed) {
  return () =>
    (seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0) / 4294967296;
}
function vista() {
  const c = document.createElement("canvas");
  const w = (c.width = 6144),
    h = (c.height = 1100),
    C = c.getContext("2d");
  const R = rng(129),
    rr = (a, b) => a + (b - a) * R();
  const poly = (pts, color) => {
    C.fillStyle = color;
    C.beginPath();
    pts.forEach(([x, y], i) => (i ? C.lineTo(x, y) : C.moveTo(x, y)));
    C.closePath();
    C.fill();
  };
  function grad(Y1, Y2, stops) {
    let g = C.createLinearGradient(0, Y1, 0, Y2);
    for (const [pos, c] of stops) g.addColorStop(pos, c);
    return g;
  }
  C.fillStyle = grad(0, h, [
    [0, "#505590"],
    [0.265, "#7979aa"],
    [0.452, "#ef9b78"],
    [0.544, "#ffdfa2"],
    [0.615, "#ffda9e"],
    [0.728, "#ead2b4"],
    [1, "#fad2a7"],
  ]);
  C.fillRect(0, 0, w, h);
  // long bands of high clouds
  for (let j = 0; j < 140; j++) {
    let x = R() * w,
      y = 254 + R() * 342,
      d = rr(54, 380),
      h = rr(3, 16);
    let color = "rgba(255,227,179," + rr(0.035, 0.17) + ")";
    let row = Array.from({ length: 47 }, (_, i) => [
      x + (i * d) / 46,
      y -
        h *
          sin((PI * i) / 46) *
          (0.38 +
            0.28 * sin(0.4 * i + 6 * j) +
            R() * 0.24 +
            0.1 * cos(i * 1.7)),
    ]);
    for (let s of [0, -w])
      poly(
        row.map(([x, y]) => [x + s, y]),
        color,
      );
  }
  for (let x of [w * 0.594]) {
    let y = 540;
    const glow = C.createRadialGradient(x, y, 31, x, y, 402);
    glow.addColorStop(0, "rgba(255,248,189,.93)");
    glow.addColorStop(0.48, "rgba(255,203,125,.37)");
    glow.addColorStop(1, "rgba(255,213,143,0)");
    C.fillStyle = glow;
    C.fillRect(x - 408, y - 408, 816, 816);
    C.fillStyle = "#fffbe0";
    C.beginPath();
    C.arc(x, y, 41, 0, TAU);
    C.fill();
  }
  // Terraced shikharas and pillared mandapas on the ridges
  function temple(x, y, s, c) {
    C.save();
    C.translate(x, y);
    C.scale(s, s);
    C.fillStyle = c;
    function rect(x, y, a, b) {
      C.fillRect(x, y, a, b);
    }
    rect(-52, -11, 104, 46);
    rect(-38, -21, 76, 11);
    for (let r = 0; r < 7; r++) {
      let y = -21 - r * 9,
        w = 32 - 3.6 * r;
      rect(-w, y - 8, 2 * w, 8);
      rect(-w - 3, y - 2, 2 * w + 6, 2.6);
      for (let k = -1; k <= 1; k++) rect(w * k - 1.8, y - 10.5, 3.6, 4.5);
    }
    poly(
      [
        [-13, -83],
        [-13, -88],
        [-7, -96],
        [0, -99],
        [8, -96],
        [13, -88],
        [13, -83],
      ],
      c,
    );
    rect(-1.7, -110, 3.4, 20);
    for (let j of [-1, 1]) {
      let x = j * 45;
      rect(x - 13, -25, 26, 4);
      for (let k of [-1, 0, 1]) rect(x + 9 * k - 1.7, -22, 3.4, 15);
      poly(
        [
          [x - 15, -26],
          [x - 10, -32],
          [x, -39],
          [x + 10, -33],
          [x + 15, -26],
        ],
        c,
      );
      rect(x - 1, -44, 2, 11);
    }
    C.restore();
  }
  const colors = ["#e7ac8a", "#cd9290", "#a07d89", "#806981"];
  colors.forEach((color, j) => {
    const a = rr(0, 6),
      b = rr(0, 6);
    const mountain = (x) => {
      const t = (TAU * x) / w;
      return (
        564 +
        j * 35 +
        27 * sin(9 * t + a) +
        24 * cos(16 * t - b) +
        7 * cos(46 * t + 3 * a) +
        5 * sin(71 * t + 7 * b) +
        2.5 * sin(177 * t + a) +
        1.6 * sin(339 * t - b)
      );
    };
    const pts = [];
    for (let x = 0; x <= w; x += 2) pts.push([x, mountain(x) + R() * 3.6]);
    poly([...pts, [w, h], [0, h]], color);
    if (j === 1 || j === 3)
      for (let i = 0; i < 11; i++) {
        const x = ((i + 0.22 + 0.32 * R()) * w) / 11;
        if (Math.abs(x - w * 0.594) < 100) continue;
        temple(
          x,
          mountain(x) + 7,
          j === 1 ? rr(0.2, 0.43) : rr(0.44, 0.84),
          color,
        );
      }
    C.fillStyle = grad(486 + j * 35, 642 + j * 29, [
      [0, "#ffd59e00"],
      [0.45, "#ffdcad47"],
      [1, "#ffdebbca"],
    ]);
    C.fillRect(0, 460 + j * 35, w, h);
  });
  const tex = new T.CanvasTexture(c);
  tex.wrapS = T.RepeatWrapping;
  tex.anisotropy = 2;
  return tex;
}
const vs = `
 varying vec3 P;
 void main(){
   P=(modelMatrix*vec4(position,1.)).xyz;
   gl_Position=projectionMatrix*viewMatrix*vec4(P,1.);
 }`;
const terrace = `
 varying vec3 P;
 uniform sampler2D mask;uniform sampler2D pan;
 uniform vec3 footA,footB;
 uniform float travel;
 float hash(vec2 v){ vec3 p=fract(vec3(v.xyx)*vec3(.1031,.1030,.0973));p+=dot(p,p.yzx+33.33);return fract((p.x+p.y)*p.z); }
 float noise(vec2 v){
  vec2 i=floor(v);vec2 p=fract(v);p=p*p*(3.-2.*p);
  return mix(mix(hash(i),hash(i+vec2(1.,0.)),p.x),mix(hash(i+vec2(0.,1.)),hash(i+vec2(1.,1.)),p.x),p.y);
 }
 float line(float d,float w){ float a=max(fwidth(d)*.7,.38);return (1.-smoothstep(w-a,w+a,abs(d)))*clamp(3.*w/a,.0,1.); }
 float oc(vec3 f){vec2 sep=(P.xz-f.xz)/vec2(25.,58.);
   return .40*exp(-1.38*dot(sep,sep))*clamp(1.-(f.y-18.)*.012,0.,1.);}
 void main(){
  vec2 p=P.xz+vec2(0.,travel);
  float dist=distance(P,cameraPosition),haze=smoothstep(1100.,3600.,dist);
  vec2 tiles=vec2(220,200);
  vec2 a=p+vec2(110,100);a.x+=mod(floor(a.y/tiles.y),2.)*110.;
  vec2 d=abs(mod(a,tiles)-.5*tiles)-tiles*.5;
  float stone=hash(floor(a/tiles))-.5;
  float k=noise(p*.022)+noise(p*.14)*.33+noise(p*.006);
  float n=1.+.076*(k-1.1)+stone*.05;
  n-=line(max(d.x,d.y),1.1)*.133;
  n+=line(max(d.x,d.y)+2.4,.72)*.106;
  vec2 r=vec2(p.x,mod(p.y+635.,1270.)-635.);
  float angle=atan(r.x,r.y),u=length(r);
  float seal=max(max(line(u-363.,2.),line(u-375.,.91)),line(u-308.,.9));
  seal=max(seal,.75*line(u-335.-21.*abs(cos(angle*24.)),1.35));
  seal=max(seal,.9*line(u-326.-13.*abs(cos(angle*24.)),1.15));
  seal=max(seal,line(length(vec2(357.-u,cos(angle*24.)*17.))-3.6,1.39));
  vec3 c=mix(vec3(.686,.49,.443)*n,vec3(.98,.763,.434),seal*.83);
  c+=vec3(.153,.109,.043)*smoothstep(12.,1000.,P.x+.7*P.z);
  vec2 q=P.xz/1360.+.5;
  vec2 sh=texture2D(mask,q).rg;
  float amp=sh.x;
  float b=2.8/1360.;
  for(int i=0;i<7;i++){
    float a=float(i)*2.39996;
    amp+=texture2D(mask,q+vec2(sin(a),cos(a))*b).r;
  }
  float s=(.31*amp/8.+sh.x*.145);
  float contact=oc(footA)+oc(footB)+.12*exp(-dot(P.xz,P.xz)/24400.);
  c*=1.-vec3(1.,1.,.71)*min(.71,s+contact);
  vec3 mist=mix(vec3(.91,.70,.587),vec3(1.,.788,.635),smoothstep(2500.,4400.,dist));
  vec3 ray=normalize(P-cameraPosition);
  vec2 t=vec2(.5+atan(-ray.x,-ray.z)/6.283185,.453+asin(ray.y)*.89);
  vec3 sky=textureLod(pan,t,.14).rgb;
  vec3 farColor=mix(c,mist,haze*.91);
  farColor=mix(farColor,sky,smoothstep(1900.,3950.,dist));
  gl_FragColor=vec4(farColor,1.);
 }`;
export function buildWorld(world, figure, renderer) {
  const tex = vista();
  const sky = new T.Mesh(
    new T.SphereGeometry(10600, 64, 36),
    new T.ShaderMaterial({
      vertexShader: vs,
      side: T.BackSide,
      depthWrite: false,
      uniforms: { pan: { value: tex } },
      fragmentShader: `
    varying vec3 P;uniform sampler2D pan;
    void main(){
      vec3 d=normalize(P-cameraPosition);
      vec2 t=vec2(.5+atan(-d.x,-d.z)/6.283185,.453+asin(d.y)*.89);
      vec3 c=textureLod(pan,t,.14).rgb;
      gl_FragColor=vec4(c,1.);
    }`,
    }),
  );
  sky.name = "Pallavapadu / sky";
  sky.renderOrder = -10;
  world.add(sky);
  const mask = new T.WebGLRenderTarget(768, 768, { depthBuffer: false });
  const shade = new T.ShaderMaterial({
    side: T.DoubleSide,
    vertexShader: `
    void main(){
     vec3 p=(modelMatrix*vec4(position,1.)).xyz;
     gl_Position=vec4((p.xz+vec2(.67,-.38)*p.y)/680.,0.,1.);
    }`,
    fragmentShader: "void main(){gl_FragColor=vec4(1.,0.,0.,1.);}",
  });
  const U = {
    pan: { value: tex },
    travel: { value: 0 },
    mask: { value: mask.texture },
    footA: { value: V() },
    footB: { value: V() },
  };
  const stone = new T.Mesh(
    new T.PlaneGeometry(11200, 11200),
    new T.ShaderMaterial({
      uniforms: U,
      vertexShader: vs,
      fragmentShader: terrace,
    }),
  );
  stone.name = "Terrace";
  stone.rotation.x = -PI * 0.5;
  stone.position.y = -0.6;
  stone.renderOrder = -9;
  world.add(stone);
  return function update(k, camera) {
    sky.position.copy(camera.position);
    U.travel.value = k.z;
    k.legs.forEach((l, i) => {
      U[i ? "footB" : "footA"].value.copy(
        V(0, 0, 13).applyQuaternion(l.toe).add(l.foot),
      );
    });
    // Render only the filled hero surfaces to a contact projection.
    const bg = world.background;
    world.background = null;
    const c = renderer.getClearColor(new T.Color());
    renderer.setClearColor(0, 1);
    renderer.setRenderTarget(mask);
    renderer.clear();
    const toggle = [];
    world.traverse((o) => {
      if ((o.isMesh && o.renderOrder !== 2) || o.isPoints) {
        if (o.visible) {
          o.visible = false;
          toggle.push(o);
        }
      }
    });
    world.overrideMaterial = shade;
    renderer.render(world, camera);
    world.overrideMaterial = null;
    for (const o of toggle) o.visible = true;
    renderer.setRenderTarget(null);
    renderer.setClearColor(c, 1);
    world.background = bg;
  };
}
