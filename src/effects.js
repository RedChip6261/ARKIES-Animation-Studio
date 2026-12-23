// Projection and face mattes are re-evaluated at every sample, including reverse seeks.
import {T,V,D} from './weave.js';
export const FX=['none','strike','glimmer','ember','invisible','aura','circulation','mandala','shockwave','lightning','rain','dust','mist','speed','ripples','wind','blade','trail'];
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
 for(int j=0;j<8;++j){if(j>=faces)break;vec3 s=heads[j];protect*=smoothstep(s.z*.85,s.z*1.15,length((s.xy-p)*vec2(1.,.81)));}
 vec2 v=(p-center)/max(.001,r);float d=length(v),a=atan(v.y,v.x),hot=0.;
 vec3 c=vec3(1.,.48,.11);float w=t*4.;
 float rip=sin(a*6.+w)*.045+sin(a*11.-w*2.)*.023;
 if(mode==2){
  // Tight Adrishya Agni wrist seal spark: white-gold core, amber halo, subtle 4-pt star & rising embers.
  float r2=dot(v,v);
  float core=exp(-18.*r2)*1.65;
  float halo=exp(-3.4*r2)*.68;
  float star=(exp(-58.*abs(v.x))*exp(-6.*abs(v.y))+exp(-58.*abs(v.y))*exp(-6.*abs(v.x)))*.85*exp(-1.5*d);
  float pulse=.82+.18*sin(t*7.5);
  float rune=aa(d-.95,.055)*(.55+.45*sin(a*6.+t*3.2))*.72*exp(-.6*d);
  float embers=0.;
  for(int e=0;e<8;e++){
   float fi=float(e);
   float cyc=fract(t*.48+fi*.127);
   vec2 ep=vec2(sin(fi*4.7+cyc*5.2)*(.32+cyc*.58),cyc*2.35-.15);
   float er=length(v-ep);
   embers+=exp(-70.*er*er)*(1.-cyc)*.95;
  }
  hot=(core+halo+star+rune+embers)*pulse;
  c=mix(vec3(1.,.46,.08),vec3(1.,.95,.70),clamp(core*.65+star*.4+embers*.3,0.,1.));
 }
 if(mode==3){float y=v.y; float q=length(vec2(v.x+.13*sin(7.*y-w*3.)*y,(y-.42)*.54));hot=exp(-q*4.)+aa(q-.29+.155*y+rip,.018)*.5+exp(-d*3.)*.65;}
 if(mode==4){hot=exp(-24.*abs(d-.36+rip))*.42+exp(-14.*abs(d-.66+2.*rip))*.19;c=vec3(.92,.8,.66);}
 if(mode==5||mode==6){float q=length(v*vec2(1.23,.58));hot=exp(-12.*abs(q-.85+rip))*.74+.08*exp(-q);if(mode==6){hot+=.9*exp(-57.*abs(q-.62+rip))*(.5+.5*sin(a*5.+w));c=vec3(.37,.79,1.);}}
 if(mode==7){a+=t*.24;hot=.95*aa(d-.94,.012)+.75*aa(d-1.02,.011)+.74*aa(d-.63,.012)+.95*aa(d-.425-.42*abs(cos(a*6.)),.013)+.72*aa(d-.5-.33*abs(sin(a*6.)),.011)+.28*exp(-1.8*d);hot+=.95*aa(d-.9,.025)*pow(abs(cos(a*24.)),12.)+.36*exp(-4.*abs(d-.85));c=mix(vec3(.22,.68,1.),vec3(.95,.88,.55),smoothstep(.45,.0,d));}
 if(mode==8){float s=phase;hot=exp(-36.*abs(d-s*1.45))*(1.-s)*1.5;}
 if(mode==9){float e=v.x-.045*sin(v.y*22.+w)-.03*cos(v.y*54.-w)-.17*sin(v.y*5.+w);hot=exp(-98.*abs(e))+.54*exp(-14.*abs(e));hot*=smoothstep(-.05,.1,v.y);c=vec3(.53,.71,1.);}
 if(mode==10){vec2 g=vec2(p.x+p.y*.14,p.y+t*.87)*vec2(54.,9.);vec2 cell=floor(g);float h=hash(cell);vec2 l=fract(g)-.5;hot=step(.75,h)*exp(-dot(l,l)*14.)*exp(-abs(l.x)*28.);c=vec3(.7,.81,.98);}
 if(mode==11){
  // Crisp circular golden sunlight dust motes (aspect-correct, subtle & sparse).
  vec2 g=vec2(p.x+.06*sin(t*.42+p.y*4.5)+t*.014,p.y-t*.032)*16.;
  vec2 cell=floor(g);float h=hash(cell);
  vec2 off=vec2(hash(cell+11.3),hash(cell+27.7))*.5-.25;
  vec2 l=fract(g)-.5-off;
  float tw=.45+.55*sin(t*2.4+h*37.);
  hot=step(.82,h)*exp(-dot(l,l)*190.)*tw*.52;
  c=mix(vec3(1.,.80,.46),vec3(1.,.94,.76),h);
 }
 if(mode==15){
  // Soft warm chalk-powder dust wisps sweeping across the handprint (no horizontal scan lines).
  vec2 dp=p-center;
  float puff=0.;
  for(int k=0;k<6;k++){
   float fk=float(k);
   float cyc=fract(t*.42+fk*.17);
   vec2 wp=vec2(-.02+cyc*.24,.02*sin(cyc*4.5+fk*1.9)+(fk-2.5)*.022);
   vec2 q=(dp-wp)*vec2(1.,2.1);
   puff+=exp(-dot(q,q)*120.)*sin(3.14159*cyc)*.55;
  }
  float speck=0.;
  vec2 sg=(dp+vec2(-t*.12,0.))*48.;
  vec2 sc=floor(sg);float sh=hash(sc);vec2 sl=fract(sg)-.5;
  speck=step(.86,sh)*exp(-dot(sl,sl)*120.)*exp(-dot(dp,dp)*26.)*.7;
  hot=(puff+speck)*.75;
  c=vec3(.96,.88,.72);
 }
 if(mode==12){hot=(.47+.3*sin(p.x*9.+p.y*12.+t)+.23*sin(p.y*34.-t*.73))*.46*(1.-p.y);c=vec3(.81,.77,.84);}
 if(mode==13){hot=pow(max(0.,sin(107.*a+sin(56.*a)*3.+w)),14.)*smoothstep(.18,.61,length(p-vec2(aspect*.5,.5)))*.71;c=vec3(1.,.87,.56);}
 if(mode==14){float di=length(v*vec2(1.,4.));hot=pow(max(0.,cos(di*33.-t*6.)),12.)*exp(-di*1.4)*.9;c=vec3(.62,.78,1.);}
 if(mode==16||mode==17){float h=line(p,start,tip);hot=exp(-76.*h)*.57+exp(-340.*h)*1.19;if(mode==17)hot*=.63;}
 gl_FragColor=vec4(c*hot*amp*protect,1.);
}`;
export function effects(scene){
 const u=Object.fromEntries(Object.entries({aspect:.5625,t:0,amp:0,r:.1,phase:0,mode:0,heads:Array.from({length:8},()=>V()),faces:0,center:new T.Vector2(),start:new T.Vector2(),tip:new T.Vector2()}).map(([k,value])=>[k,{value}]));
 const mesh=new T.Mesh(new T.PlaneGeometry(2,2),new T.ShaderMaterial({uniforms:u,transparent:true,depthTest:false,depthWrite:false,blending:T.AdditiveBlending,fragmentShader:frag,vertexShader:'varying vec2 xy;void main(){xy=position.xy*.5+.5;gl_Position=vec4(position.xy,0.,1.);}'}));
 mesh.renderOrder=15;mesh.frustumCulled=false;scene.add(mesh);
 // Metal follows the wrist frame. The hilt and tapered cutting edge are actual geometry.
 const blade=new T.Group();scene.add(blade);
 function part(g,color,y){const m=new T.Mesh(g,new T.MeshBasicMaterial({color}));m.position.y=y;m.renderOrder=4;blade.add(m);return m}
 part(new T.CylinderGeometry(4,4,54,12),0x482732,0);
 part(new T.CylinderGeometry(21,21,4,16),0xdba856,24).scale.z=.36;
 part(new T.CylinderGeometry(.3,10,202,4),0xfff2bc,127).scale.z=.37;
 return function(c,cam,cast,focus,f,target){
  const mode=FX.indexOf(c.fx);const selected=focus||cast[0];
  mesh.visible=mode>=2&&!!selected&&c.power>0;
  blade.visible=!!selected&&(c.fx==='blade'||selected.action.motion==='sword');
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
  u.r.value=(mode===2?22:mode===5||mode===6?227:mode===7?142:93)*h/Math.max(12,center.distanceTo(cam.position));
  u.t.value=f/48;u.amp.value=c.power;u.mode.value=mode;u.aspect.value=asp;u.phase.value=(f%34)/34;
  let count=0;for(const a of cast){const p=project(a.face);u.heads.value[count++].set(p.x,p.y,47*h/a.face.distanceTo(cam.position))}
  u.faces.value=mode===2?0:count;
 }
}
