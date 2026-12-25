// E002 staging: a single absolute episode clock drives pose, object ownership,
// and contact. Camera cuts are coverage, never resets of the action.
import {V,T,rot,sm,mix,sat} from './weave.js';
import {characterScale,threadAnchor} from './cast.js';
import {createDriver} from './driver.js';
import {perform} from './performance.js';
const refDriver=createDriver(),G=(t,a,b)=>sm(a,b,t), vec=a=>V(...a);
const interp=(a,b,v)=>a.map((x,i)=>mix(x,b[i],v));
const curve=(t,keys)=>{for(let i=1;i<keys.length;i++)if(t<=keys[i][0])return interp(keys[i-1][1],keys[i][1],G(t,keys[i-1][0],keys[i][0]));return keys.at(-1)[1]};
const window=(t,a,b,c,d)=>G(t,a,b)*(1-G(t,c,d));
function person(id,p,yaw,motion,expression,f){
 return {id,x:p[0],y:0,z:p[1],yaw,motion,expression,root:false,hand:'relaxed',thread:id==='krishna',offset:f,seed:id==='krishna'?.15:1.13,contact:{}};
}
function matrix(a){return new T.Matrix4().compose(V(a.x,0,a.z),rot(0,a.yaw,0),V(...characterScale(a.id)))}
function contact(a,side,point,normal,fingers,weight,curls){
 if(weight<.001)return;
 const inv=matrix(a).invert();
 a.contact[side]={point:vec(point).applyMatrix4(inv).toArray(),normal:vec(normal).transformDirection(inv).toArray(),
  fingers:vec(fingers).transformDirection(inv).toArray(),weight,curls};
}
function gaze(a,p){a.lookAt=vec(p).applyMatrix4(matrix(a).invert()).toArray()}
const hold=[.50,.56,.58,.57,.62], pinch=[.62,.26,.60,.67,.72], support=[.12,.20,.26,.31,.30];
const handCup=(a,side,pos,sign,weight)=>contact(a,side,[pos[0]+sign*16,pos[1]+2,pos[2]],[-sign,0,0],[0,-.1,1],weight,hold);
export function episode2State(frame48){
 const t=frame48/48;let K,L,cup,pitcher,owner='table',pour=0,pitch=0,pot=0,cupTilt=0;
 if(t<50){
   // Krishna approaches and settles on the raised threshold. No ground meditation.
   const arriving=t<1.45, leaving=t>46.5;
   const kp=t<1.45?curve(t,[[0,[-165,44]],[1.45,[-75,0]]]):leaving?curve(t,[[46.5,[-75,0]],[48.05,[-75,0]],[50,[-115,40]]]):[-75,0];
   K=person('krishna',kp,arriving?110:20,arriving?'walk':leaving&&t>48.05?'walk':'stepSit',t>24?'worry':'disappointed',frame48);
   K.seatBlend=G(t,1.45,2.65)*(1-G(t,46.5,48.05));K.lean=mix(3,9,K.seatBlend);K.headPitch=t<6.9?10:4;
   const lp=curve(t,[[0,[133,55]],[15.8,[133,55]],[18.5,[104,65]],[21.5,[45,65]],[42,[45,65]],[46,[104,65]],[50,[95,40]]]);
   L=person('lakshmi',lp,-62,'idle',t<36?'worry':'resolve',frame48);L.lean=7;
   cup=curve(t,[[0,[45,233,140]],[44,[45,233,140]],[46.1,[27,295,142]],[50,[25,302,140]]]);
   owner=t<45?'table':'lakshmi';
   pitcher=curve(t,[[0,[79,263,145]],[16.6,[79,263,145]],[17.65,[79,320,145]],[18.65,[79,320,145]],[19.25,[79,263,145]],[50,[79,263,145]]]);pitch= -62*window(t,17.1,17.75,18.65,19.25);pour=window(t,17.6,17.9,18.55,18.8);
   // Show a grasp, tip, restore and release before attending to the knot.
   const rotPitch=pitch*Math.PI/180, hx=36*Math.cos(rotPitch)+36*Math.sin(rotPitch), hy=-36*Math.sin(rotPitch)+36*Math.cos(rotPitch);
   const handlePoint=[pitcher[0]+hx+4,pitcher[1]-137/3+hy,pitcher[2]+3];
   contact(L,'Near',handlePoint,[-1,0,0],[0,-1,.05],window(t,15.8,17.1,19.15,20),[.72,.72,.75,.78,.70]);
   const w=window(t,19.4,23.4,42.1,45.4);
   contact(K,'Far',[-35,279,111],[0,1,0],[.8,0,.5],w,support);
   // Resolve her hands against the actual wrist seal mesh, not a floating hand.
   const k=perform(refDriver,frame48,{...K,character:'krishna',thread:true});
   const anchor=threadAnchor(k).applyMatrix4(matrix(K));
   const weight=window(t,23.9,26.6,39.1,42.3);
   const wrist=k.arms[1].W.clone().applyMatrix4(matrix(K)), elbow=k.arms[1].E.clone().applyMatrix4(matrix(K));
   const towardElbow=elbow.sub(wrist).normalize();
   contact(L,'Far',anchor.clone().addScaledVector(towardElbow,7).add(V(3,-14,-2)).toArray(),[0,1,0],[-.8,0,.6],weight,support);
   const knot=anchor.clone().add(V(18+2*Math.sin(t*5.2),12+2*Math.sin(t*3.8),-4));
   contact(L,'Near',knot.toArray(),[-.15,-.85,.4],[-.85,-.4,.1],window(t,26.5,28.9,35.2,38),pinch);
   handCup(L,'Near',cup,1,G(t,44.2,46.1));
   gaze(K,t>19&&t<42?anchor.toArray():t<6.9||t>11.3&&t<17.2?[-55,155,175]:[L.x,455,L.z]);
   gaze(L,t>19&&t<42?anchor.toArray():[K.x,410,K.z]);
 }else if(t<100){
   K=person('krishna',[-115,40],18,'idle',t<64?'disappointed':'worry',frame48);
   L=person('lakshmi',[95,40],-62,'idle',t<82?'worry':'resolve',frame48);L.lean=7;
   cup=curve(t,[[50,[25,302,140]],[80.5,[25,302,140]],[83.8,[-31,320,145]],[85,[-43,319,151]],[100,[-43,319,151]]]);
   owner=t<82.5?'lakshmi':t<84?'shared':'krishna';
   handCup(L,'Near',cup,1,1-G(t,82.7,84.6));handCup(K,'Near',cup,-1,G(t,81.7,83.8));
   contact(K,'Far',[-83,329,142],[0,1,0],[.6,0,.8],window(t,59.1,62.0,70.4,72.1),support);
   // Portrait straightening with the free hand; cup remains in her other hand.
   contact(L,'Far',[66,425,-4],[0,0,-1],[0,1,0],window(t,76.8,78.9,80.6,82.5),support);
   gaze(K,t<64.6?[-105,470,-120]:[L.x,456,L.z]);gaze(L,t>76&&t<82?[66,425,-4]:[K.x,490,K.z]);
 }else{
   K=person('krishna',[-115,40],18,'idle',t<135?'worry':'resolve',frame48);
   L=person('lakshmi',curve(t,[[100,[95,40]],[130,[95,40]],[134,[35,69]],[145,[35,69]],[150,[95,40]]]),t<130?40:-65,'idle',t<134?'disappointed':'smile',frame48);L.lean=8;
   // He waits without a sip as specified, until the final reassuring answer.
   const sip=window(t,140.4,142,143.1,145.1);
   const mouthPose=perform(refDriver,frame48,{...K,character:'krishna'});
   const lip=V(0,3.5,27).applyQuaternion(mouthPose.headQ).add(mouthPose.head).applyMatrix4(matrix(K));
   cup=interp([-43,319,151],lip.add(V(0,-13,17)).toArray(),sip);
   cupTilt=-24*sip;
   owner='krishna';handCup(K,'Near',cup,-1,1);
   const w=window(t,110.5,113,129.1,131.4)+window(t,145.1,146.8,149.6,150);
   contact(K,'Far',[-83,339,141],[0,1,0],[.55,0,.85],sat(w),support);
   contact(L,'Near',[149,315,143],[0,-1,0],[0,0,1],window(t,100,101.2,108.8,110),support);
   pot=.9*window(t,100,112,130,134);
   const ref=perform(refDriver,frame48,{...K,character:'krishna'});
   const h=ref.head.clone().add(V(23,20,1)).applyMatrix4(matrix(K));
   contact(L,'Far',h.toArray(),[0,-1,0],[-1,0,.15],window(t,132.1,134.65,136.5,138.3),support);
   gaze(K,t>145?[-83,339,141]:[L.x,456,L.z]);
   gaze(L,t<130?[150,300,143]:[K.x,490,K.z]);
 }
 return {actors:[K,L],props:{cup,pitcher: pitcher??[85,263,145],pitch,pour,pot,cupTilt,owner,scene:t<50?1:t<100?2:3}};
}
export function stageEpisode2(c,f){
  if(!c.e2Staging)return c;
  const state=episode2State(f);
  // company evaluates actor offset relative to the cut; preserve global action time.
  c.offset=0;
  c.actors=state.actors.map(a=>({...a,offset:c.start}));
  c.e2Props=state.props;
  return c;
}
