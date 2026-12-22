// The tracer is projected from the knuckles, not keyed to a screen position.
import { T, V, sm, sin, cos, TAU, ga, sat } from "./weave.js";
function screen(P, camera, w, h) {
  const a = P.clone().project(camera);
  return new T.Vector2((0.5 * (a.x + 1) * w) / h, 0.5 * (a.y + 1));
}
const vertexShader = `varying vec2 coords;
 void main(){coords=position.xy*.5+.5;gl_Position=vec4(position.xy,0.,1.);}`;
export function atmosphere(world, U) {
  let attr = {
    pt: { value: new T.Vector2() },
    head: { value: new T.Vector2() },
    extent: { value: 0 },
    amount: { value: 0 },
    aspect: { value: 0.5625 },
    time: { value: 0 },
    exposure: { value: 0 },
  };
  const overlay = new T.Mesh(
    new T.PlaneGeometry(2, 2),
    new T.ShaderMaterial({
      uniforms: attr,
      vertexShader,
      depthTest: false,
      depthWrite: false,
      transparent: true,
      fragmentShader: `
     varying vec2 coords;uniform vec2 head,pt;uniform float aspect,exposure;
     void main(){
       vec2 d=(coords-.5)*1.37;
       float grade=smoothstep(.45,1.18,dot(d,d));
       gl_FragColor=vec4(.12,.052,.18,grade*.28);
     }`,
    }),
  );
  const mag = new T.Mesh(
    overlay.geometry,
    new T.ShaderMaterial({
      uniforms: attr,
      vertexShader,
      depthTest: false,
      depthWrite: false,
      transparent: true,
      blending: T.AdditiveBlending,
      fragmentShader: `
     varying vec2 coords;uniform vec2 head,pt;uniform float extent,time,amount,aspect,exposure;
     void main(){
       vec2 u=coords*vec2(aspect,1.);
       vec2 delta=u-pt;
       float d=length(delta),a=atan(delta.y,delta.x);
       float safety=smoothstep(.064,.096,distance(u,head));
       float r=extent*.086+.030;
       float arc=max(0.,.76*cos(3.*a+time*16.)+.47*cos(a*7.-time*23.)+.34);
       float ring=1.-smoothstep(.001,.0045,abs(r+.003*sin(a*8.+time*21.)-d));
       float rim=exp(-55.*abs(d-.028));
       float hot=exp(-26.*d);
       vec3 c=vec3(1.,.26,.022)*hot*.68+vec3(1.,.57,.09)*(.16*rim+ring*arc*.68);
       c*=amount*safety;
       gl_FragColor=vec4(c+exposure*vec3(.11,.063,.028),1.);
     }`,
    }),
  );
  overlay.frustumCulled = mag.frustumCulled = false;
  overlay.renderOrder = 8;
  mag.renderOrder = 9;
  world.add(overlay, mag);
  const dots = new T.BufferGeometry(),
    count = 114;
  const pos = new T.BufferAttribute(new Float32Array(count * 3), 3),
    style = new T.BufferAttribute(new Float32Array(count * 2), 2);
  dots.setAttribute("position", pos);
  dots.setAttribute("diam", style);
  const embers = new T.Points(
    dots,
    new T.ShaderMaterial({
      uniforms: { pixels: { value: 1 }, head: attr.head, aspect: attr.aspect },
      vertexShader: `
      attribute vec2 diam;varying float light;uniform float pixels;uniform vec2 head;uniform float aspect;
      void main(){
       gl_Position=projectionMatrix*viewMatrix*vec4(position,1.);
       vec2 p=(gl_Position.xy/gl_Position.w+.5+.5)*.5*vec2(aspect,1.);
       light=diam.y*smoothstep(.067,.10,distance(p,head));
       gl_PointSize=diam.x*pixels*1200./max(gl_Position.w,300.);
      }`,
      fragmentShader: `
      varying float light;
      void main(){
       float d=length((gl_PointCoord-.5)*2.);
       float glow=exp(-3.*d*d)*.39+.75*(1.-smoothstep(.15,.27,d));
       gl_FragColor=vec4(1.,.71,.23,glow*light);
      }`,
      transparent: true,
      depthWrite: false,
      blending: T.AdditiveBlending,
    }),
  );
  embers.frustumCulled = false;
  embers.renderOrder = 10;
  world.add(embers);
  let rnd = (n) => {
    let h = sin(n * 128.393 + 1.2) * 3417.43;
    return h - Math.floor(h);
  };
  const impact = [379, 430, 533, 584];
  return (k, camera, w, h, opts) => {
    attr.aspect.value = w / h;
    attr.time.value = k.t;
    embers.material.uniforms.pixels.value = h / 1500;
    let i = 0;
    for (let j = 1; j < 4; j++)
      if (Math.abs(k.f - impact[j]) < Math.abs(k.f - impact[i])) i = j;
    let dt = k.f - impact[i],
      A = k.arms[i % 2],
      p = V(-A.side * 4, -29, 0)
        .applyQuaternion(A.handQ)
        .add(A.W);
    let energy =
      opts.effects === false ? 0 : sm(-13, -1, dt) * (1 - sm(1, 14, dt));
    attr.extent.value = sat((dt + 3) / 16);
    attr.amount.value = energy;
    attr.pt.value = screen(p, camera, w, h);
    attr.head.value = screen(k.head.clone().add(V(0, 24, 10)), camera, w, h);
    attr.exposure.value =
      opts.effects === false ? 0 : ga(dt, 0, 2) + 0.42 * ga(k.f, 289, 3);
    U.torch.value.copy(p);
    U.strength.value = energy * 0.62;
    mag.visible = attr.exposure.value > 0.001 || energy > 0.001;
    overlay.visible = opts.effects !== false;
    embers.visible = opts.effects !== false;
    for (let j = 0; j < count; j++) {
      const jx = rnd(j),
        jy = rnd(j + 360),
        jz = rnd(j + 143);
      const drift = k.t * 0.94 + jy * 6;
      if (j < 76) {
        const z = ((jz * 3950 + 5200 - k.z) % 3950) - 1950;
        pos.setXYZ(
          j,
          1510 * (jx - 0.5) + 37 * cos(drift),
          (jy * 756 + k.t * 15) % 756,
          z,
        );
        style.setXY(
          j,
          6 + 12 * jz,
          (0.19 + 0.14 * cos(drift * 2)) * sm(700, 350, Math.abs(z)),
        );
      } else {
        let r = (0.62 + jx * 0.74) * (30 + sat((dt + 6) / 15) * 83),
          a = jy * TAU;
        pos.setXYZ(
          j,
          p.x + cos(a) * r,
          p.y + sin(a) * r + (dt + 5) * 1.77,
          p.z + r * (jz * 1.6 - 0.38),
        );
        style.setXY(j, 6 + 23 * jz, energy * (0.43 + jy * 0.63));
      }
    }
    pos.needsUpdate = style.needsUpdate = true;
  };
}
