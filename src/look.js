import { skeletonView } from "./model.js";
import { atmosphere } from "./light.js";
import { buildWorld } from "./terrace.js";
import { direct } from "./lens.js";
import { arms } from "./arms.js";
import { wardrobe } from "./costume.js";
import { T, V, rot, sm, mix, cos, sin, max, D } from "./weave.js";
import { Weave } from "./weave.js";
import { portrait } from "./portrait.js";
import { createDriver } from "./driver.js";
export const vertexShader = `
 attribute vec3 tint;
 attribute vec2 style;
 varying vec3 albedo, N, P; varying vec2 mask;
 void main(){
  vec3 p=position;
  #ifdef INK
   p+=normal*(style.x*0.81);
  #endif
  mask=style; albedo=tint;
  N=mat3(modelMatrix)*normal;
  P=(modelMatrix*vec4(p,1.)).xyz;
  gl_Position=projectionMatrix*viewMatrix*vec4(P,1.);
  #ifdef INK
   gl_Position.z+=.000033*gl_Position.w;
  #endif
 }`;
export const fragmentShader = `
 precision highp float;
 varying vec3 albedo,N,P; varying vec2 mask;
 uniform vec3 light; uniform vec3 rim;uniform vec3 torch; uniform float strength;
 void main(){
  #ifdef INK
   if(mask.x<0.01)discard;
   gl_FragColor=vec4(vec3(.079,.049,.106)+albedo*.041,1.);
   return;
  #endif
  vec3 n=normalize(N),v=normalize(cameraPosition-P);
  vec3 c=albedo;
  if(mask.y>=0.){
   float a=dot(n,light),b=dot(n,rim),nv=clamp(dot(n,v),0.,1.);
   float t=mix(.068,.404,smoothstep(-.5,.15,a))+.34*smoothstep(.025,.15,a)+.17*smoothstep(.47,.73,a)+.12*smoothstep(.66,1.,a);
   float sh=pow(max(0.,dot(n,normalize(light+v))),36.);
   c*=mix(vec3(.53,.50,.64),vec3(1.089,1.068,1.015),t);
   c+=vec3(.031,.026,.056)*(.87+.5*n.y)*(1.-t);
   c+=vec3(1.,.84,.63)*mask.y*(.12*sh+.33*smoothstep(.38,.47,sh));
   c+=vec3(1.,.565,.263)*(.17+.66*smoothstep(.53,.66,b))*smoothstep(.05,.75,b)*pow(1.-nv,1.62);
   c+=vec3(.048,.095,.22)*max(0.,n.y)*pow(1.-nv,2.2);
   vec3 ab=torch-P;
   c+=vec3(1.,.43,.065)*(strength*1.7/(1.+dot(ab,ab)*.00039))*(.35+.6*max(0.,dot(n,normalize(ab))));
  }
  gl_FragColor=vec4(c,1.);
 }`;
export function createStage(canvas) {
  const renderer = new T.WebGLRenderer({
    canvas,
    preserveDrawingBuffer: true,
    antialias: true,
    alpha: false,
    powerPreference: "high-performance",
  });
  renderer.setPixelRatio(1);
  const world = new T.Scene(),
    camera = new T.PerspectiveCamera(33, 9 / 16, 24, 20000);
  world.background = new T.Color(0xf6cf9c);
  const driver = createDriver(),
    rigLayer = skeletonView(world);
  const uniforms = {
    light: { value: V() },
    rim: { value: V() },
    strength: { value: 0 },
    torch: { value: V() },
  };
  const ink = new T.ShaderMaterial({
    vertexShader,
    fragmentShader,
    uniforms,
    defines: { INK: 1 },
    side: T.BackSide,
  });
  const paint = new T.ShaderMaterial({
    vertexShader,
    fragmentShader,
    uniforms,
  });
  const base = new Weave("Hair and face", 56000),
    face = new Weave("Expression", 4096);
  const figure = new T.Group(),
    skull = new T.Group();
  figure.add(skull);
  world.add(figure);
  const surfaces = [];
  function surface(g, b, withInk = true) {
    surfaces.push(b);
    for (let mat of withInk ? [ink, paint] : [paint]) {
      const obj = new T.Mesh(b.g, mat);
      obj.frustumCulled = false;
      obj.name = b.name;
      obj.renderOrder = mat === ink ? 1 : 2;
      g.add(obj);
    }
  }
  surface(skull, base);
  surface(skull, face, false);
  const bArms = new Weave("Arms");
  surface(figure, bArms);
  const outfit = new Weave("Wardrobe");
  surface(figure, outfit);
  const lightFx = atmosphere(world, uniforms);
  const backdrop = buildWorld(world, figure, renderer);
  function draw(f, options = {}) {
    const w = options.width || 720,
      h = options.height || Math.round((w * 16) / 9);
    if (canvas.width != w || canvas.height != h) renderer.setSize(w, h, false);
    const k = driver.pose(f, options);
    portrait(base, face, k);
    skull.position.copy(k.head);
    skull.quaternion.copy(k.headQ);
    wardrobe(outfit, k);
    arms(bArms, k);
    const { t } = k;
    const { a, e, radial, dist, look } = direct(k, options);
    camera.position
      .copy(look)
      .addScaledVector(radial, dist / (options.zoom || 1));
    camera.aspect = w / h;
    camera.updateProjectionMatrix();
    camera.lookAt(look);
    camera.updateMatrixWorld();
    uniforms.light.value
      .set(-0.54, 0.72, 0.63)
      .normalize()
      .applyAxisAngle(V(0, 1), a);
    uniforms.rim.value
      .set(0.87, 0.44, -0.53)
      .normalize()
      .applyAxisAngle(V(0, 1), a);
    lightFx(k, camera, w, h, options);
    backdrop(k, camera);
    renderer.render(world, camera);
    rigLayer(k.B, options.rig, renderer, camera);
    return {
      verts: surfaces.reduce((n, g) => n + g.n, 0),
      ...renderer.info.render,
    };
  }
  return { draw, driver, world, renderer, figure, camera, skull, surfaces };
}
