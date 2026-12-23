// Projection and face mattes are re-evaluated at every sample, including reverse seeks.
// Extended with 3D volumetric Golden Adrishya Agni energy manifestation attached to joints.
import {T,V,D,sin,cos,TAU} from './weave.js';
export const FX=['none','strike','glimmer','ember','invisible','aura','circulation','mandala','shockwave','lightning','rain','dust','mist','speed','ripples','wind','blade','trail','agni'];
const frag=`
precision highp float;
uniform float aspect,t,amp,r,phase;
uniform int mode,faces;
uniform vec3 heads[8];
uniform vec2 center,start,tip;
varying vec2 xy;
float hash(vec2 p){return fract(51.043*fract(dot(p,vec2(.06711,.005837))));}
float aa(float d,float w){return 1.-smoothstep(w,w+max(fwidth(d),.0007),abs(d));}
float line(vec2 p,vec2 a,vec2 b){vec2 h=b-a;return length(p-a-h*clamp(dot(h,p-a)/max(dot(h,h),.000001),0.,1.));}
void main(){
 vec2 p=xy*vec2(aspect,1.);
 float protect=1.;
 for(int j=0;j<8;++j){if(j>=faces)break;vec3 s=heads[j];float fR=s.z*(mode==18?0.95:1.0);protect*=mix(mode==18?0.18:0.0,1.0,smoothstep(fR*.55,fR*1.32,length((s.xy-p)*vec2(1.,.81))));}
 vec2 v=(p-center)/max(.001,r);float d=length(v),a=atan(v.y,v.x),hot=0.;
 vec3 c=vec3(1.,.48,.11);float w=t*4.;
 float rip=sin(a*6.+w)*.045+sin(a*11.-w*2.)*.023;
 if(mode==2){hot=exp(-7.*d*d)+.42*exp(-1.5*d);c=vec3(1.,.65,.18);}
 if(mode==3){float y=v.y; float q=length(vec2(v.x+.13*sin(7.*y-w*3.)*y,(y-.42)*.54));hot=exp(-q*4.)+aa(q-.29+.155*y+rip,.018)*.5+exp(-d*3.)*.65;}
 if(mode==4){hot=exp(-24.*abs(d-.36+rip))*.42+exp(-14.*abs(d-.66+2.*rip))*.19;c=vec3(.92,.8,.66);}
 if(mode==5||mode==6){float q=length(v*vec2(1.23,.58));hot=exp(-12.*abs(q-.85+rip))*.74+.08*exp(-q);if(mode==6){hot+=.9*exp(-57.*abs(q-.62+rip))*(.5+.5*sin(a*5.+w));c=vec3(.37,.79,1.);}}
 if(mode==7){a+=t*.24;hot=.85*aa(d-.94,.009)+.67*aa(d-1.,.009)+.68*aa(d-.63,.01)+.86*aa(d-.425-.42*abs(cos(a*6.)),.011)+.66*aa(d-.5-.33*abs(sin(a*6.)),.01)+.12*exp(-d);hot+=.87*aa(d-.9,.023)*pow(abs(cos(a*24.)),14.);}
 if(mode==8){float s=phase;hot=exp(-36.*abs(d-s*1.45))*(1.-s)*1.5;}
 if(mode==9){float e=v.x-.045*sin(v.y*22.+w)-.03*cos(v.y*54.-w)-.17*sin(v.y*5.+w);hot=exp(-98.*abs(e))+.54*exp(-14.*abs(e));hot*=smoothstep(-.05,.1,v.y);c=vec3(.53,.71,1.);}
 if(mode==10||mode==11||mode==15){vec2 g=vec2(p.x+p.y*.14,p.y);if(mode==11)g.x+=.12*sin(t*.6+p.y*6.);g+=vec2(mode==15?t*.6:0.,mode==10?t*.87:-t*.079);g*=mode==10?vec2(54.,9.):mode==15?vec2(4.,32.):vec2(29.,29.);vec2 cell=floor(g);float h=hash(cell);vec2 l=fract(g)-.5;hot=step(.75,h)*exp(-dot(l,l)*(mode==11?100.:14.))*exp(-abs(mode==10?l.x:mode==15?l.y:0.)*28.);if(mode!=11)c=vec3(.7,.81,.98);}
 if(mode==12){hot=(.47+.3*sin(p.x*9.+p.y*12.+t)+.23*sin(p.y*34.-t*.73))*.46*(1.-p.y);c=vec3(.81,.77,.84);}
 if(mode==13){hot=pow(max(0.,sin(107.*a+sin(56.*a)*3.+w)),14.)*smoothstep(.18,.61,length(p-vec2(aspect*.5,.5)))*.71;c=vec3(1.,.87,.56);}
 if(mode==14){float di=length(v*vec2(1.,4.));hot=pow(max(0.,cos(di*33.-t*6.)),12.)*exp(-di*1.4)*.9;c=vec3(.62,.78,1.);}
 if(mode==16||mode==17){float h=line(p,start,tip);hot=exp(-76.*h)*.57+exp(-340.*h)*1.19;if(mode==17)hot*=.63;}
 if(mode==18){
  // Golden Adrishya Agni: rich saffron-amber chakra petals + restrained glowing core + rising wisps.
  float ar=a+t*.92;
  float flameShape=abs(sin(ar*6.+sin(t*3.1)*0.45));
  float outerPetal=aa(d-.72-.22*flameShape+rip,.018)*.72;
  float innerRing=aa(d-.44-.08*abs(cos(ar*9.-t*1.25)),.015)*.64;
  float sunSpokes=aa(d-.60,.028)*pow(abs(cos(ar*12.)),10.)*.62;
  float coreGlow=exp(-8.5*d*d)*0.72+exp(-2.8*d)*0.24;
  float y=v.y;
  float wisp=exp(-pow((v.x+0.15*sin(6.8*y-w*2.6)*clamp(y+0.3,0.,1.5))/0.22,2.0))*smoothstep(-0.25,0.18,y)*(1.0-smoothstep(0.65,1.35,y))*0.48;
  hot=(coreGlow+outerPetal+innerRing+sunSpokes+wisp)*0.86;
  c=mix(vec3(1.,.38,.05),vec3(1.,.82,.26),clamp(coreGlow*.85+wisp*.35,0.,1.));
 }
 gl_FragColor=vec4(c*hot*amp*protect,1.);
}`;

// 3D orbiting golden Adrishya Agni ribbons & ascending sparks anchored directly to Krishna's hand/chest.
function createAgni3D(scene){
 const group=new T.Group();
 group.name='AdrishyaAgni3D';
 group.visible=false;
 scene.add(group);

 const ribbonMat=new T.MeshBasicMaterial({
  color:0xff8f1e,
  transparent:true,
  opacity:0.68,
  blending:T.AdditiveBlending,
  depthWrite:false,
  side:T.DoubleSide,
 });
 const coreMat=new T.MeshBasicMaterial({
  color:0xffd452,
  transparent:true,
  opacity:0.72,
  blending:T.AdditiveBlending,
  depthWrite:false,
 });

 // 3 tilted torus-arc energy rings orbiting the manifestation anchor.
 const rings=[0,1,2].map(i=>{
  const r=26+i*16;
  const g=new T.TorusGeometry(r,i===0?2.1:1.4,8,64,TAU*0.72);
  const m=new T.Mesh(g,i===0?coreMat:ribbonMat);
  m.renderOrder=12;
  group.add(m);
  return m;
 });

 // Inner radiant flame core octahedron shell softened by additive blending.
 const core=new T.Mesh(new T.IcosahedronGeometry(10,2),coreMat);
 core.renderOrder=11;
 group.add(core);

 // 54 deterministic 3D ascending golden sparks.
 const sparkCount=54;
 const sparkGeo=new T.BufferGeometry();
 const sparkPos=new Float32Array(sparkCount*3);
 sparkGeo.setAttribute('position',new T.BufferAttribute(sparkPos,3));
 const sparkMat=new T.ShaderMaterial({
  uniforms:{px:{value:1}},
  vertexShader:`
   uniform float px;
   void main(){
    gl_Position=projectionMatrix*viewMatrix*vec4(position,1.);
    gl_PointSize=clamp(px*1800./max(gl_Position.w,160.),2.0,18.0);
   }`,
  fragmentShader:`
   void main(){
    float d=length((gl_PointCoord-0.5)*2.);
    float glow=exp(-3.4*d*d)*0.85+(1.0-smoothstep(0.1,0.35,d))*0.6;
    gl_FragColor=vec4(1.0,0.82,0.34,glow);
   }`,
  transparent:true,
  depthWrite:false,
  blending:T.AdditiveBlending,
 });
 const sparks=new T.Points(sparkGeo,sparkMat);
 sparks.frustumCulled=false;
 sparks.renderOrder=13;
 group.add(sparks);

 const rnd=n=>{const h=sin(n*91.713+2.4)*4375.54;return h-Math.floor(h)};

 return function updateAgni(visible,anchor,t,power=1,pixelScale=1){
  group.visible=visible&&power>0.01;
  if(!group.visible)return;
  group.position.copy(anchor);
  ribbonMat.opacity=0.72*power;
  coreMat.opacity=0.86*power;
  const pulse=1.0+0.12*sin(t*11.0)+0.06*cos(t*19.0);
  core.scale.setScalar(pulse*(0.75+0.4*power));
  core.rotation.set(t*1.8,t*2.4,t*0.9);
  rings.forEach((ring,i)=>{
   ring.rotation.set(
    (i===0?0.45:i===1?-0.68:0.95)+sin(t*(1.4+i*.3))*0.22,
    t*(2.1-i*0.45)+i*2.1,
    i*1.05+cos(t*1.8)*0.15
   );
   ring.scale.setScalar((0.72+0.48*power)*(1.0+0.06*sin(t*7.5+i*2.0)));
  });
  sparkMat.uniforms.px.value=pixelScale;
  const arr=sparkGeo.attributes.position.array;
  for(let i=0;i<sparkCount;i++){
   const seed=rnd(i),seed2=rnd(i+113),seed3=rnd(i+277);
   const cycle=(t*0.85+seed)%1.0;
   const theta=seed2*TAU+t*(1.6+seed3*1.2)+cycle*2.8;
   const rad=(16+78*seed3)*(0.45+0.75*cycle)*power;
   arr[i*3]=cos(theta)*rad;
   arr[i*3+1]=-18+cycle*165+sin(t*5.0+i)*8;
   arr[i*3+2]=sin(theta)*rad;
  }
  sparkGeo.attributes.position.needsUpdate=true;
 };
}

export function effects(scene){
 const u=Object.fromEntries(Object.entries({aspect:.5625,t:0,amp:0,r:.1,phase:0,mode:0,heads:Array.from({length:8},()=>V()),faces:0,center:new T.Vector2(),start:new T.Vector2(),tip:new T.Vector2()}).map(([k,value])=>[k,{value}]));
 const mesh=new T.Mesh(new T.PlaneGeometry(2,2),new T.ShaderMaterial({uniforms:u,transparent:true,depthTest:false,depthWrite:false,blending:T.AdditiveBlending,fragmentShader:frag,vertexShader:'varying vec2 xy;void main(){xy=position.xy*.5+.5;gl_Position=vec4(position.xy,0.,1.);}'}));
 mesh.renderOrder=15;mesh.frustumCulled=false;scene.add(mesh);
 const updateAgni=createAgni3D(scene);
 // Metal follows the wrist frame. The hilt and tapered cutting edge are actual geometry.
 const blade=new T.Group();scene.add(blade);
 function part(g,color,y){const m=new T.Mesh(g,new T.MeshBasicMaterial({color}));m.position.y=y;m.renderOrder=4;blade.add(m);return m}
 part(new T.CylinderGeometry(4,4,54,12),0x482732,0);
 part(new T.CylinderGeometry(21,21,4,16),0xdba856,24).scale.z=.36;
 part(new T.CylinderGeometry(.3,10,202,4),0xfff2bc,127).scale.z=.37;
 return function(c,cam,cast,focus,f,target,renderHeight=1280){
  const mode=FX.indexOf(c.fx);const selected=focus||cast[0];
  mesh.visible=mode>=2&&!!selected&&c.power>0;
  blade.visible=!!selected&&(c.fx==='blade'||selected.action.motion==='sword');
  updateAgni(mode===18&&!!selected&&c.power>0,target,f/48,c.power??0,renderHeight/1280);
  if(!mesh.visible&&!blade.visible)return;
  const which=c.side??(selected.action.motion==='sword'?'Near':'Far');
  const A=selected.k.arms[which==='Near'?0:1];
  const origin=A.weapon??V(-9*A.side,-20,0).applyQuaternion(A.handQ).add(A.W);
  const point=selected.map(origin);
  const dir=selected.map(origin.clone().add(A.weaponDirection??V(0,0,1).applyQuaternion(A.handQ))).sub(point).normalize();
  blade.position.copy(point);blade.quaternion.setFromUnitVectors(V(0,1,0),dir);
  if(!mesh.visible)return;
  const h=1/(2*Math.tan(cam.fov*D/2)),asp=cam.aspect;
  function project(vec){const p=vec.clone().project(cam);return new T.Vector2(.5*(1+p.x)*asp,.5*(1+p.y))}
  const center=mode===5||mode===6?selected.chest:mode===14?selected.foot:target;
  u.center.value.copy(project(center));u.start.value.copy(project(point));u.tip.value.copy(project(point.clone().addScaledVector(dir,228)));
  if(mode===17)u.tip.value.copy(project(selected.map(A.E)));
  u.r.value=(mode===2?15:mode===18?82:mode===5||mode===6?227:mode===7?142:93)*h/Math.max(12,center.distanceTo(cam.position));
  u.t.value=f/48;u.amp.value=c.power;u.mode.value=mode;u.aspect.value=asp;u.phase.value=(f%34)/34;
  let count=0;for(const a of cast){const p=project(a.face);u.heads.value[count++].set(p.x,p.y,47*h/a.face.distanceTo(cam.position))}
  u.faces.value=count;
 }
}
