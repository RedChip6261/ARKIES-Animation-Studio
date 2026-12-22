// A shared material point on Shiva's front hem drives the two-actor gesture.
// Neither actor depends on evaluation order or the previously drawn frame.
import {V,X,Z,T,rot,dif,cross,axes,sm,mix,sin,ga,PI} from './weave.js';
import {perform} from './performance.js';
import {createDriver} from './driver.js';
import {characterScale} from './cast.js';

let secondary;
const contactInHand=V(-15.45,-25.94,11.34); // between thumb and index, Near hand
const grip=[.530,.29,.315,.33,.432];
const axis=q=>axes(q,Z);
function actorToWorld(a) {
  return new T.Matrix4().compose(V(a.x||0,a.y||0,a.z||0),rot(0,a.yaw||0),V(...characterScale(a.id)));
}
function localPose(a,t) {
  secondary??=createDriver();
  return perform(secondary,Math.max(0,t+(a.offset||0)),{...a,character:a.id});
}
function clothFrame(k,a,t) {
  const close=sm(22,39,t)*(1-sm(81,97,t));
  const draw=sm(41,61,t)*(1-sm(72,93,t));
  const tug=draw*(1+.10*sin((t-61)*.26));
  const relax=ga(t,96,6)*sin((t-96)*.41);
  // Row 15 is below the ribs. The shoulder remains fixed and only the
  // wearer's forward edge lifts off the tunic during the reach.
  const m=actorToWorld(a);
  const rest=V(-26,74.36,42).applyQuaternion(k.hips.clone().slerp(k.upper,.61)).add(k.root);
  const offset=V(-7-16*tug+1.6*relax,2-5*tug,13+7*tug+1.3*relax);
  const anchor=rest.clone().applyMatrix4(m).add(offset);
  const normal=V(-.9,.10+.15*tug,.46-.04*tug).normalize();
  const across=V(.12,-.91,.49);across.addScaledVector(normal,-normal.dot(across)).normalize();
  const along=cross(normal,across);
  const q=new T.Quaternion().setFromRotationMatrix(new T.Matrix4().makeBasis(across.clone().negate(),normal,along));
  const inv=m.clone().invert();
  const local=d=>d.clone().add(anchor).applyMatrix4(inv).sub(pin);
  const pin=anchor.clone().applyMatrix4(inv);
  return {anchor,q,pin,normal:local(normal),across:local(across),along:local(along),
    offset:dif(pin,rest),close,tug};
}

function reach(k,a,t,cloth) {
  const A=k.arms[0], inv=actorToWorld(a).invert();
  const hand=rot(0,-(a.yaw||0)).multiply(cloth.q);
  const point=cloth.anchor.clone().applyMatrix4(inv);
  const wrist=point.clone().sub(contactInHand.clone().applyQuaternion(hand));
  const u=sm(2,37,t)*(1-sm(85,116,t));
  const hold=sm(28,42,t)*(1-sm(80,92,t));
  const flex=sm(13,30,t)*(1-sm(94,110,t));
  const rest=A.S.clone().add(V(28-11*sm(89,106,t),-177,28+25*sm(90,105,t)));
  const W=rest.lerp(wrist,u);
  W.z+=31*sin(PI*u);
  W.x-=14*sin(PI*u);
  W.addScaledVector(X.clone().applyQuaternion(hand),40*(1-Math.exp(-8.6*(1-u)))*sm(.23,.87,u));
  // Two fixed lengths. An elbow pole on the camera side lets the arm pass
  // in front of Shiva's hanging arm as the fingers roll into opposition.
  const dir=dif(W,A.S),len=dir.length();dir.normalize();
  if(len>186.99||len<11.01){k.report.push('Saffron hem outside arm reach');return}
  const d=(99**2-88**2+len*len)/(2*len);
  const pole=V(-.1,-.75,1).lerp(V(-.28,-.71,1.45),u);
  pole.addScaledVector(dir,-pole.dot(dir)).normalize();
  const E=A.S.clone().addScaledVector(dir,d).addScaledVector(pole,Math.sqrt(Math.max(0,99**2-d*d)));
  const U=axis(dif(A.S,E).normalize()),L=axis(dif(E,W).normalize());
  const handQ=L.clone().multiply(rot(2,-8,-3)).slerp(hand,sm(.1,.93,u));
  const curls=grip.map((x,i)=>mix(mix([.12,.17,.21,.25,.14][i],[.25,.28,.32,.41,.13][i],flex),x,hold));
  const p=(x,y,z)=>V(x,y,z).applyQuaternion(handQ).add(W);
  Object.assign(A,{E,W,U,L,handQ,curls,grip:curls[1],palm:p(-7,-17,0),
    palmNormal:V(-1,0,0).applyQuaternion(handQ),knuckles:p(-4,-28,0),
    weapon:p(-9,-20,0),weaponDirection:Z.clone().applyQuaternion(handQ)});
  k.place(k.B.NearUpperArm,A.S,U);k.place(k.B.NearForearm,E,L);k.place(k.B.NearHand,W,handQ);
  k.graspPoint=p(...contactInHand.toArray());
}
export function graspPose(k,a,c,t) {
  if(!c.grasp)return;
  const shiva=c.actors.find(x=>x.id==='shiva'&&x.motion==='idle');
  const krishna=c.actors.find(x=>x.id==='krishna'&&x.motion==='pull');
  if(!shiva||!krishna||(![krishna,shiva].includes(a))||krishna.ikSide==='Near'||krishna.fingers?.Near)return;
  const cloth=clothFrame(a===shiva?k:localPose(shiva,t),shiva,t);
  if(a===shiva)k.graspCloth=cloth;
  if(a===krishna)reach(k,a,t,cloth);
}
