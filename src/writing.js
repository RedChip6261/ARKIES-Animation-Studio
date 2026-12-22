// Register insert. The teacher's right fingers, nib and ink all use the same stroke.
import {T,V,rot,sm,sat,axes,X,Z,cross,dif,local} from './weave.js';
import {characterScale} from './cast.js';

export const teacher = {
  id:'guru', motion:'idle', expression:'neutral', seed:9, write:true,
  x:514, z:-392, yaw:-9, lean:8, headPitch:30, gazeY:-.89, gazeX:-.28
};
// A reed tangent to the thumb, index and middle pads on the existing mesh.
// The hand frame uses +Z toward the index and -Y down the fingers.
const grip=V(19.30444823,-27,7.10311812), shaft=V(-.1744675,.32095939,.93088461).normalize();
const nib=grip.clone().addScaledVector(shaft,-23);
const radius=1.75;
const basis=v=>axes(v,Math.abs(v.x)<.9999?cross(X,v):cross(Z,v));

export function writePose(k,a,c){
 if(!a.write||a.id!=='guru'||c.environment!=='courtyard'||!c.register)return;
 const f=k.t*48, approach=1-sm(1,25,f), lift=sm(57,80,f), u=sat(c.dash??0);
 // places.js builds the dash from x=26 to x=80 in the register frame.
 const target=V(436+54*u-15*approach+9*lift,331+24*approach+31*lift,
   -191.25-14*approach-19*lift-(c.travel||0));
 const scale=V(...characterScale(a.id)), inverse=rot(0,-(a.yaw||0));
 const toLocal=p=>p.clone().sub(V(a.x||0,a.y||0,a.z||0)).applyQuaternion(inverse).divide(scale);
 const handQ=inverse.clone().multiply(rot(0,-4+14*u,-31+3*lift))
  .multiply(rot(-90+5*approach+7*lift));
 const arm=k.arms[1], S=arm.S;
 const W=toLocal(target).sub(nib.clone().applyQuaternion(handQ));
 const line=dif(W,S), distance=line.length();
 if(distance>186.99||distance<11.01){
  k.report.push('Register beyond reach of right hand');
  return;
 }
 const axis=line.divideScalar(distance), pole=V(-.52,-.44,-1);
 pole.addScaledVector(axis,-pole.dot(axis)).normalize();
 const along=(99**2-88**2+distance**2)/(2*distance);
 const E=S.clone().addScaledVector(axis,along).addScaledVector(pole,Math.sqrt(Math.max(0,99**2-along**2)));
 const U=basis(dif(S,E).normalize()),L=basis(dif(E,W).normalize());
 const point=local(W,handQ);
 Object.assign(arm,{E,W,U,L,handQ,flat:0,spread:0,grip:.51,curls:[.5172,.5023,.61,.66,.2995],
  palmNormal:X.clone().applyQuaternion(handQ),palm:point(V(7,-17,0)),knuckles:point(V(4,-28,0)),
  weapon:point(grip.clone()),weaponDirection:shaft.clone().applyQuaternion(handQ)});
 k.place(k.B.FarUpperArm,S,U);
 k.place(k.B.FarForearm,E,L);
 k.place(k.B.FarHand,W,handQ);
 k.writing={tip:point(nib.clone()),grip:arm.weapon,target,contact:f>=25&&f<=57};
}

export function createPen(world){
 // The lathed shaft has a cut nib, tied gold bands and a dark lacquer cap.
 const profile=[[.02,0],[.48,.72],[1.46,5.6],[1.57,7.8],[1.83,8.3],[1.83,10.4],
 [radius,11],[radius,47],[1.96,47.4],[1.96,51],[1.73,51.5],[1.53,70],[1.91,70.4],
 [1.91,73.4],[1.36,74.6],[.02,75]];
 const shape=new T.LatheGeometry(profile.map(([r,h])=>new T.Vector2(r,h)),32);
 const pen=new T.Mesh(shape,new T.ShaderMaterial({
  vertexShader:`varying vec3 N;varying float h;
   void main(){h=position.y;N=mat3(modelMatrix)*normal;
     gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,
  fragmentShader:`varying vec3 N;varying float h;
   void main(){
    vec3 color=vec3(.33,.14,.078);
    if(h<5.8||h>73.4)color=vec3(.087,.046,.087);
    if((h>8.2&&h<10.4)||(h>47.2&&h<51.)||(h>53.&&h<54.4)||(h>70.&&h<73.4))color=vec3(1.,.692,.23);
    float shade=dot(normalize(N),normalize(vec3(-.54,.72,.63)));
    gl_FragColor=vec4(color*(.7+.43*smoothstep(-.2,.37,shade))+.075*smoothstep(.78,.95,shade),1.);
   }`
 }));
 pen.name='Roll call • reed pen';pen.visible=false;pen.renderOrder=4;world.add(pen);
 const uniforms={tip:{value:V()},end:{value:V()},wrist:{value:V()},palm:{value:V()}};
 const contact=new T.Mesh(new T.PlaneGeometry(219.5,149.5),new T.ShaderMaterial({
  uniforms,transparent:true,depthWrite:false,depthTest:true,
  vertexShader:`varying vec2 p;void main(){p=(modelMatrix*vec4(position,1.)).xz;
   gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,
  fragmentShader:`uniform vec3 tip,end,wrist,palm;varying vec2 p;
   float trace(vec3 a,vec3 b,float w){
     vec2 d=b.xz-a.xz;float t=clamp(dot(d,p-a.xz)/max(dot(d,d),.001),0.,1.);
     float h=max(0.,mix(a.y,b.y,t)-331.);
     float x=length(p-a.xz-t*d)/(w+h*.077);
     return exp(-x*x-h*.032);
   }
   void main(){float alpha=.42*trace(tip,end,2.)+.36*trace(palm,wrist,16.);
    gl_FragColor=vec4(.14,.077,.12,alpha);}`
 }));
 contact.name='Roll call • contact light';contact.rotation.x=-Math.PI/2;
 contact.visible=false;contact.renderOrder=3;world.add(contact);
 return function update(active,c){
  const actor=active.find(a=>a.k.writing);
  contact.visible=pen.visible=!!actor;
  if(!actor)return;
  const {map,k}=actor, tip=map(k.writing.tip), grip=map(k.writing.grip), direction=dif(grip,tip).normalize();
  pen.position.copy(tip);pen.scale.setScalar(actor.scale);
  pen.quaternion.setFromUnitVectors(V(0,1,0),direction);
  contact.position.set(410,331.12,-220-(c.travel||0));
  const project=(out,p)=>out.value.copy(p).addScaledVector(V(.31,0,-.17),Math.max(0,p.y-331));
  project(uniforms.tip,tip);
  project(uniforms.end,tip.clone().addScaledVector(direction,75*actor.scale));
  project(uniforms.wrist,map(k.arms[1].W));
  project(uniforms.palm,map(k.arms[1].palm));
 };
}
