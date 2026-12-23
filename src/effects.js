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
 if(mode==2){float ray=.55+.45*pow(max(0.,cos(a*8.+t*2.4)),6.);hot=exp(-9.*d*d)*1.35+.55*exp(-2.1*d)*ray+.25*exp(-1.1*d);c=mix(vec3(1.,.58,.14),vec3(1.,.88,.48),exp(-5.*d*d));}
 if(mode==3){float y=v.y; float q=length(vec2(v.x+.13*sin(7.*y-w*3.)*y,(y-.42)*.54));hot=exp(-q*4.)+aa(q-.29+.155*y+rip,.018)*.5+exp(-d*3.)*.65;}
 if(mode==4){hot=exp(-24.*abs(d-.36+rip))*.42+exp(-14.*abs(d-.66+2.*rip))*.19;c=vec3(.92,.8,.66);}
 if(mode==5||mode==6){float q=length(v*vec2(1.23,.58));hot=exp(-12.*abs(q-.85+rip))*.74+.08*exp(-q);if(mode==6){hot+=.9*exp(-57.*abs(q-.62+rip))*(.5+.5*sin(a*5.+w));c=vec3(.37,.79,1.);}}
 if(mode==7){a+=t*.24;hot=.95*aa(d-.94,.012)+.75*aa(d-1.02,.011)+.74*aa(d-.63,.012)+.95*aa(d-.425-.42*abs(cos(a*6.)),.013)+.72*aa(d-.5-.33*abs(sin(a*6.)),.011)+.28*exp(-1.8*d);hot+=.95*aa(d-.9,.025)*pow(abs(cos(a*24.)),12.)+.36*exp(-4.*abs(d-.85));c=mix(vec3(.22,.68,1.),vec3(.95,.88,.55),smoothstep(.45,.0,d));}
 if(mode==8){float s=phase;hot=exp(-36.*abs(d-s*1.45))*(1.-s)*1.5;}
 if(mode==9){float e=v.x-.045*sin(v.y*22.+w)-.03*cos(v.y*54.-w)-.17*sin(v.y*5.+w);hot=exp(-98.*abs(e))+.54*exp(-14.*abs(e));hot*=smoothstep(-.05,.1,v.y);c=vec3(.53,.71,1.);}
 if(mode==10||mode==11||mode==15){vec2 g=vec2(p.x+p.y*.14,p.y);if(mode==11)g.x+=.18*sin(t*.55+p.y*5.5);g+=vec2(mode==15?t*.6:mode==11?t*.03:0.,mode==10?t*.87:-t*.085);g*=mode==10?vec2(54.,9.):mode==15?vec2(4.,32.):vec2(14.,14.);vec2 cell=floor(g);float h=hash(cell);vec2 l=fract(g)-.5;if(mode==11){float tw=.5+.5*sin(t*2.8+h*41.);hot=step(.75,h)*exp(-dot(l,l)*64.)*tw*.58;c=mix(vec3(1.,.78,.42),vec3(1.,.93,.72),h);}else{hot=step(.75,h)*exp(-dot(l,l)*14.)*exp(-abs(mode==10?l.x:l.y)*28.);c=vec3(.7,.81,.98);}}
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
  u.r.value=(mode===2?15:mode===5||mode===6?227:mode===7?142:93)*h/Math.max(12,center.distanceTo(cam.position));
  u.t.value=f/48;u.amp.value=c.power;u.mode.value=mode;u.aspect.value=asp;u.phase.value=(f%34)/34;
  let count=0;for(const a of cast){const p=project(a.face);u.heads.value[count++].set(p.x,p.y,47*h/a.face.distanceTo(cam.position))}
  u.faces.value=count;
 }
}
