// E002 staging: a single absolute episode clock drives pose, object ownership,
// and contact. Camera cuts are coverage, never resets of the action.
import {V,T,rot,sm,mix,sat} from './weave.js';
import {characterScale,threadAnchor} from './cast.js';
import {createDriver} from './driver.js';
import {perform} from './performance.js';
import {INTERACTIONS,fingerCurve,thumbCurve} from './handInteraction.js';
import {teluguPerformance} from './master_telugu_timeline.mjs';
const refDriver=createDriver(),G=(t,a,b)=>sm(a,b,t), vec=a=>V(...a);
const interp=(a,b,v)=>a.map((x,i)=>mix(x,b[i],v));
const curve=(t,keys)=>{for(let i=1;i<keys.length;i++)if(t<=keys[i][0])return interp(keys[i-1][1],keys[i][1],G(t,keys[i-1][0],keys[i][0]));return keys.at(-1)[1]};
const window=(t,a,b,c,d)=>G(t,a,b)*(1-G(t,c,d));
function person(id,p,yaw,motion,expression,f){
 return {id,x:p[0],y:0,z:p[1],yaw,motion,expression,root:false,hand:'relaxed',thread:id==='krishna',offset:f,seed:id==='krishna'?.15:1.13,contact:{},e2Hands:true};
}
function matrix(a){return new T.Matrix4().compose(V(a.x,0,a.z),rot(0,a.yaw,0),V(...characterScale(a.id)))}
function contact(a,side,point,normal,fingers,weight,curls,profile,prop,shape,fingerPoint){
 if(weight<.001)return;
 const inv=matrix(a).invert();
 a.contact[side]={point:vec(point).applyMatrix4(inv).toArray(),normal:vec(normal).transformDirection(inv).toArray(),
  fingers:vec(fingers).transformDirection(inv).toArray(),weight,curls,profile:profile??"support",prop,ideal:point.slice()};
 if(fingerPoint&&profile==="pinch"){
   // Solve the opposing index/thumb pads against the actual knot. The old
   // authored target was only a palm waypoint, ~25 units off the seal.
   const h=a.contact[side], sign=side==='Near'?1:-1;
   const x=V(...h.normal).normalize().multiplyScalar(-sign), y=V(...h.fingers).normalize().negate(), z=V().crossVectors(x,y).normalize();
   const q=new T.Quaternion().setFromRotationMatrix(new T.Matrix4().makeBasis(x,V().crossVectors(z,x),z));
   const p=a.id==='lakshmi'?INTERACTIONS.elderPinch:INTERACTIONS.pinch, i=V(...fingerCurve(0,sign,p.curl[0],p.spread).at(-1)),th=V(...thumbCurve(sign,p.oppose,p.spread).at(-1));
   const target=vec(fingerPoint).applyMatrix4(inv), offset=i.add(th).multiplyScalar(.5).sub(V(-7*sign,-17,0)).applyQuaternion(q);
   h.point=target.sub(offset).toArray();h.fingerPoint=fingerPoint.slice();h.ideal=V(...h.point).applyMatrix4(matrix(a)).toArray();
 }
 if(shape){
  const scale=characterScale(a.id), k=Math.max(...scale);
  a.contact[side].obstacle={center:vec(shape.center).applyMatrix4(inv).toArray(),axis:vec(shape.axis).transformDirection(inv).toArray(),minH:shape.minH/k,maxH:shape.maxH/k,radius0:shape.radius0/k,radius1:shape.radius1/k};
 }
}
function gaze(a,p){a.lookAt=vec(p).applyMatrix4(matrix(a).invert()).toArray()}
const hold=[.50,.56,.58,.57,.62], pinch=[.62,.26,.60,.67,.72], support=[.12,.20,.26,.31,.30];
const handCup=(a,side,pos,sign,weight,tilt=0)=>{
 // Cup's body rotates with its rim. Hold the side of the vessel, and
 // let the hand orientation follow its shallow sipping tilt.
 const v=tilt*Math.PI/180, axis=[0,Math.cos(v),Math.sin(v)];
 // Blender cup is pivoted at its base, 16 source units below its authored
 // position. Apply the exact transformed vessel center for tilt and rim.
 const center=[pos[0],pos[1]-16+16*axis[1],pos[2]+16*axis[2]], y=-2*axis[1],z=-2*axis[2];
 contact(a,side,[center[0]+sign*17.4,center[1]+y,center[2]+z],[-sign,0,0],[0,-.1*Math.cos(v)-Math.sin(v),Math.cos(v)-.1*Math.sin(v)],weight,hold,"cup","cup",{center,axis,minH:-13,maxH:16,radius0:10.6,radius1:17.2});
};
// Absolute-world stance anchors: alternating swing arcs follow the actual
// blocked path instead of a fast source walk looping under a slow root.
function walkWindow(a,t,ranges,pathKeys,yawAt=()=>a.yaw,endFoot=null){
 let blend=0;
 for(const [start,end] of ranges){
   blend=Math.max(blend,window(t,start,start+.24,end-.24,end));
   if(t<start||t>end||!pathKeys)continue;
   const p0=curve(start,pathKeys),p1=curve(end,pathKeys),dist=Math.hypot(p1[0]-p0[0],p1[1]-p0[1]);
   const count=Math.max(2,Math.ceil(dist/28/2)*2),dt=(end-start)/count;
   const inv=matrix(a).invert(),sc=characterScale(a.id),floor=21.99*sc[1];
   const footAt=(at,side)=>{
     const [x,z]=curve(at,pathKeys),yaw=yawAt(at)*Math.PI/180;
     return V(x+side*(34*sc[0]*Math.cos(yaw)+12*sc[2]*Math.sin(yaw)),floor,z+side*(12*sc[2]*Math.cos(yaw)-34*sc[0]*Math.sin(yaw)));
   };
   for (const [name,side,j] of [['Near',1,0],['Far',-1,1]]){
     let last=footAt(start,side), foot=last.clone();
     for(let i=j;i<count;i+=2){
       const a0=start+i*dt, b0=start+(i+1)*dt;
       const next=i>=count-2&&endFoot?endFoot(side):footAt(i>=count-2?end:Math.min(end,b0+dt*.35),side);
       if(t<a0){foot=last.clone();break;}
       if(t<=b0){const u=sat((t-a0)/dt);foot=last.clone().lerp(next,G(u,0,1));foot.y+=Math.sin(Math.PI*u)**2*9.3*sc[1];break;}
       last=next;foot=last.clone();
     }
     (a.ik??={})[name+'Foot']=foot.applyMatrix4(inv).toArray();
   }
 }
 if(blend>.0001){a.motion='walk';a.fromMotion='idle';a.blend=blend;a.fromFrame=Math.round(t*48)}
}
function headBeat(a,t,yaw=0,pitch=0,roll=0){a.headYaw=yaw;a.headPitch=pitch;a.headRoll=roll}

export function episode2State(frame48){
 const t=frame48/48;let K,L,cup,pitcher,owner='table',pour=0,pitch=0,pot=0,cupTilt=0,portraitTilt=0;
 // The churn and support remain one static world-space object from first
 // work stroke through the entire courtyard scene. Keep its radius clear of
 // skirt/body and table; the same coordinates drive the real handle contact.
 const churn=[184,205,193],churnHandle=[184,270+8*Math.sin(Math.min(t,.9)*5.4),193];
 if(t<50){
   // Krishna approaches and settles on the raised threshold. No ground meditation.
   const arriving=t<1.45, leaving=t>46.5;
   // Approach along the open courtyard in front of the step. Back into
   // the seat only once both feet can stay planted in front of its riser.
   const kpKeys=[[0,[-165,145]],[1.45,[-125,105]],[2.65,[-125,0]],
     [46.5,[-125,0]],[48.05,[-125,105]],[50,[-115,135]]];const kp=curve(t,kpKeys);
   const kyaw=arriving?mix(103,20,G(t,.82,1.45)):mix(20,132,G(t,48.1,49.6));
   K=person('krishna',kp,kyaw,arriving?'walk':leaving&&t>48.05?'walk':'stepSit',t>24?'worry':'disappointed',frame48);
   if(arriving){
     const seatM=new T.Matrix4().compose(V(-125,0,0),rot(0,20,0),V(1,1,1));
     walkWindow(K,t,[[0,1.45]],kpKeys,at=>mix(103,20,G(at,.82,1.45)),side=>V(side>0?10:-50,21.99,124).applyMatrix4(seatM));
     K.bodyDrop=7*window(t,.87,1.04,1.3,1.45);
   }
   if(t>=1.45&&t<2.1){K.fromMotion='walk';K.fromFrame=1.45*48;K.blend=G(t,1.45,2.1)}
   if(t>48.05&&t<48.8){K.fromMotion='stepSit';K.fromFrame=48.05*48;K.blend=G(t,48.05,48.8)}
   K.seatBlend=G(t,1.45,2.65)*(1-G(t,46.5,48.05));K.lean=mix(3,9,K.seatBlend);K.headPitch=t<6.9?10:4;
   if(t>=1.45&&t<=48.05){
     const seatM=new T.Matrix4().compose(V(-125,0,0),rot(0,20,0),V(1,1,1));
     const inv=matrix(K).invert();
     K.ik={};
     for(const [side,x] of [['Near',10],['Far',-50]]){
       const f=V(x,21.99,124).applyMatrix4(seatM).applyMatrix4(inv);
       K.ik[side+'Foot']=f.toArray();
     }
   }
   const lpKeys=[[0,[133,55]],[15.2,[133,55]],[17.15,[153,65]],[19.48,[153,65]],[21.5,[55,65]],[42,[55,65]],[46,[104,65]],[50,[95,65]]];const lp=curve(t,lpKeys);
   L=person('lakshmi',lp,-62,'idle',t<36?'worry':'resolve',frame48);L.lean=7+7*window(t,23.4,26.4,35.9,37.15)-2*window(t,26.2,28.8,35.05,36.4);
   walkWindow(L,t,[[15.2,17.15],[19.48,21.5],[42,46],[46,50]],lpKeys);
   // Finish the churn stroke, lift the hand clear of the ceramic rim, then
   // withdraw toward the body before fading to idle. The disengaged hand
   // waypoint is not a prop owner, so the spindle stays in its vessel.
   const churnRelease=G(t,.75,1.30);
   const churnHand=[churnHandle[0]-8*churnRelease,churnHandle[1]+40*churnRelease,churnHandle[2]-45*churnRelease];
   contact(L,'Near',churnHand,[-1,0,0],[0,-1,.05],1-G(t,.95,1.95),hold,"churn",t<=.75?"churn":undefined);
   headBeat(L,t,6*window(t,1.6,2.3,5.2,6.3),-4*window(t,2,2.6,4,5.2),2*window(t,9,10,12,13));
   cup=curve(t,[[0,[45,233,200]],[44,[45,233,200]],[46.1,[27,295,142]],[50,[25,302,140]]]);
   owner=t<45?'table':'lakshmi';
   pitcher=curve(t,[[0,[79,263,205]],[16.6,[79,263,205]],[17.65,[79,320,205]],[18.65,[79,320,205]],[19.25,[79,263,205]],[50,[79,263,205]]]);pitch= -62*window(t,17.1,17.75,18.65,19.25);pour=window(t,17.6,17.9,18.55,18.8);
   // Show a grasp, tip, restore and release before attending to the knot.
   const rotPitch=pitch*Math.PI/180, hx=36*Math.cos(rotPitch)+36*Math.sin(rotPitch), hy=-36*Math.sin(rotPitch)+36*Math.cos(rotPitch);
   const gripClearance=16;const handlePoint=[pitcher[0]+hx+4+gripClearance*Math.cos(rotPitch),pitcher[1]-137/3+hy-gripClearance*Math.sin(rotPitch),pitcher[2]+3];
   contact(L,'Near',handlePoint,[-.82,.35,-.45],[-.35,-.94,.05],window(t,15.8,17.1,19.25,19.48),[.72,.72,.75,.78,.70],"pitcher","pitcher");
   if(L.contact.Near)L.contact.Near.elbowPole=interp([1,-.25,.25],[.25,-.75,-1],G(t,19,19.45));
   // Set a supported pitcher down, then lift the disengaged hand above and back from the churn before walking.
   if(t>=19.25&&t<20.05){
     const mf=matrix(L),home=V(90,340,-8).applyMatrix4(mf),clear=V(handlePoint[0]-9,handlePoint[1]+42,handlePoint[2]-40);
     const p=t<19.47?interp(handlePoint,clear.toArray(),G(t,19.25,19.47)):interp(clear.toArray(),home.toArray(),G(t,19.47,19.75));
     const turnHome=G(t,19.47,19.75),normal=V(-.82,.35,-.45).lerp(V(-1,0,0).transformDirection(mf),turnHome).normalize(),fingers=V(-.35,-.94,.05).lerp(V(0,-1,0).transformDirection(mf),turnHome).normalize();
     contact(L,'Near',p,normal.toArray(),fingers.toArray(),1-G(t,19.75,20.05),hold,"pitcher");
     if(L.contact.Near){L.contact.Near.elbowPole=interp([1,-.25,.25],[.25,-.75,-1],G(t,19,19.45));L.contact.Near.releaseOpen=G(t,19.27,19.62);}
   }
   const w=window(t,19.4,23.4,42.1,45.4);
   const turn=window(t,33.9,35.1,36.8,38.1);
   // A small weight shift opens her near forearm away from the knot while
   // preserving the world-anchored contact points and planted-foot constraint.
   L.x+=12*turn;L.z+=4*turn;
   const inspect=G(t,37.15,37.8);
   contact(K,'Far',[-35-60*inspect,279+3*turn-12*inspect,111+3*turn-20*inspect],[-.17*turn,1,.12*turn],[.8,-.12*turn,.5],w,support,"support","thread");
   // Resolve her hands against the actual wrist seal mesh, not a floating hand.
   const k=perform(refDriver,frame48,{...K,character:'krishna',thread:true});
   const anchor=threadAnchor(k).applyMatrix4(matrix(K));
   const weight=window(t,23.9,26.6,35.9,37.15);
   const wrist=k.arms[1].W.clone().applyMatrix4(matrix(K)), elbow=k.arms[1].E.clone().applyMatrix4(matrix(K));
   const towardElbow=elbow.sub(wrist).normalize();
   const radial=anchor.clone().sub(wrist);radial.addScaledVector(towardElbow,-radial.dot(towardElbow)).normalize();
   contact(L,'Far',wrist.clone().addScaledVector(towardElbow,8).add(V(1,-24,-4)).toArray(),[0,1,0],[-.8,0,.6],weight,support,"support","thread");
   if(L.contact.Far?.prop==="thread")L.contact.Far.elbowPole=[-.1,-.6,-.65];
   // A shaped reach, pinch, short draw and release rather than a static
   // overlapping fist. Wrist support remains steady during the pull.
   const draw=window(t,29.1,30.4,31.3,32.4);
   const knot=anchor.clone().add(V(18+9*draw+11*turn,12+3*draw+9*turn,-5-4*draw-3*turn));
   contact(L,'Near',knot.toArray(),[.55,-.45,-.7],[-.65,-.45,.55],window(t,26.5,28.9,35.05,36.12),pinch,"pinch","thread",null,anchor.clone().add(V(2+4*draw+3*turn,2+2*draw+2*turn,-1)).addScaledVector(radial,6).toArray());
   if(L.contact.Near?.prop==='thread'){L.contact.Near.elbowPole=[-.75,-.25,-.25];L.contact.Near.releaseOpen=G(t,35.08,35.5);}
   // Krishna begins to inspect the loose end only after her pinch clears;
   // he withdraws when she looks at him, so no crossed hand/finger pile.
   const curious=anchor.clone().add(V(23,10,9));
   contact(K,'Near',curious.toArray(),[-.7,-.25,-.35],[-.65,-.4,.6],window(t,37.7,38.6,39.25,40.5),pinch,"pinch","thread",null,anchor.clone().add(V(3,4,2)).addScaledVector(radial,3).toArray());
   if(K.contact.Near?.prop==='thread')K.contact.Near.elbowPole=[-.15,-.8,.8];
   // Guide free arms beside the elder during the warning and step-away, not through the stool or Krishna's lap.
   const restFrame=matrix(L);
   for(const [side,sign,restEase] of [['Near',1,window(t,36.12,36.55,43.65,44.2)],['Far',-1,window(t,37.15,37.65,45.1,45.7)]]){
     const point=V(sign*91,285,-6).applyMatrix4(restFrame),normal=V(-sign,0,0).transformDirection(restFrame),fingers=V(0,-1,0).transformDirection(restFrame);
     contact(L,side,point.toArray(),normal.toArray(),fingers.toArray(),restEase,support,"support");
   }
   handCup(L,'Near',cup,1,G(t,44.2,46.1));
   if(L.contact.Near?.prop==='cup'){L.contact.Near.fingers=V(0,-1,.05).transformDirection(matrix(L).invert()).toArray();L.contact.Near.elbowPole=[.2,.05,.7];}
   gaze(K,t>19&&t<42?anchor.toArray():t<6.9||t>11.3&&t<17.2?[-55,155,175]:[L.x,455,L.z]);
   gaze(L,t>19&&t<38?anchor.toArray():[K.x,t<2?475:410,K.z]);
   // Her hidden sari hem must not conceal feet walking through the same
   // solid step. Preserve each evaluated stride, correcting only the
   // ankle's minimum depth relative to the known front riser.
   const lPose=perform(refDriver,frame48,{...L,character:'lakshmi'});
   const lm=matrix(L),li=lm.clone().invert();
   for(const [j,leg] of lPose.legs.entries()){
     const p=leg.foot.clone().applyMatrix4(lm);
     if(p.z<55){p.z=55;(L.ik??={})[(j?'Far':'Near')+'Foot']=p.applyMatrix4(li).toArray()}
   }
 }else if(t<100){
   // Krishna turns from the portrait into the spoken exchange. The
   // portrait and courtyard remain separate physical locations.
   const kyaw=mix(132,18,G(t,52.1,58.7));
   K=person('krishna',[-115,40],kyaw,'idle',t<64?'disappointed':'worry',frame48);
   const lpKeys=[[50,[95,40]],[58.3,[95,40]],[62,[67,67]],[70,[67,67]],[73.2,[95,40]],[75.8,[95,40]],[78,[44,1]],[80.8,[44,1]],[82.5,[95,40]],[100,[95,40]]];const lp=curve(t,lpKeys);
   const lookPortrait=window(t,75.8,78,80.8,82.5);
   L=person('lakshmi',lp,mix(-62,-112,lookPortrait),'idle',t<82?'worry':'resolve',frame48);L.lean=7;
   walkWindow(L,t,[[58.3,62],[70,73.2],[75.8,78],[80.8,82.5]],lpKeys,at=>mix(-62,-112,window(at,75.8,78,80.8,82.5)));
   // Cup follows its owner during the step to the portrait and returns
   // to the exchange plane; never remains hanging in the old world point.
   cup=curve(t,[[50,[25,302,140]],[58.3,[25,302,140]],[62,[9,301,153]],[70,[9,301,153]],[73.2,[25,302,140]],[75.8,[25,302,140]],[78,[-8,305,82]],[80.8,[-8,305,82]],[82.5,[25,302,140]],[83.8,[-31,320,145]],[85,[-43,319,151]],[100,[-43,319,151]]]);
   owner=t<83.1?'lakshmi':t<84?'shared':'krishna';
   handCup(L,'Near',cup,1,1-G(t,83.8,84.6));handCup(K,'Near',cup,-1,G(t,82.5,83.8));
   contact(K,'Far',[-83,329,142],[0,1,0],[.6,0,.8],window(t,59.1,62.0,70.4,72.1),support);
   const k=perform(refDriver,frame48,{...K,character:'krishna',thread:true});
   const anchor=threadAnchor(k).applyMatrix4(matrix(K));
   // She briefly checks the thread again while the cup stays in her
   // other hand; the point is computed from the actual sealed wrist.
   const check=anchor.clone().add(V(12,-9,7));
   contact(L,'Far',check.toArray(),[0,1,0],[-.8,0,.6],window(t,63,64.2,68.5,70.1),support,"support","thread");
   portraitTilt=-5*(1-G(t,79.1,81.05));
   // Right edge of frame in actual set coordinates, rotated with frame
   // (world portrait center -105,470,-119; front glass plane z=-107).
   const ang=portraitTilt*Math.PI/180;
   const edge=[-105+75*Math.cos(ang),470-75*Math.sin(ang),-107];
   contact(L,'Far',edge,[0,0,-1],[0,1,0],window(t,77.8,79.1,81.05,82.15),support,"portrait","portrait");
   gaze(K,t<59.1?[-105,470,-120]:t<72?[anchor.x,anchor.y,anchor.z]:[L.x,456,L.z]);
   gaze(L,t>76&&t<82?edge:t>63&&t<70?anchor.toArray():[K.x,490,K.z]);
   headBeat(K,t,-4*window(t,56,58,62,63),5*window(t,62,64,69,70),2*window(t,72,74,78,80));
   headBeat(L,t,3*window(t,70,72,74,75),5*window(t,82,83,84,85),2*window(t,88,89,91,92));
 }else{
   K=person('krishna',[-115,40],18,'idle',t<135?'worry':'resolve',frame48);
   const lpKeys=[[100,[95,115]],[125.6,[95,115]],[128,[95,40]],[134,[42,82]],[136.4,[42,82]],[137.3,[60,108]],[139.2,[102,86]],[145,[102,86]],[150,[95,40]]];const lp=curve(t,lpKeys);
   const toward=window(t,128,132,137.7,140.0);
   L=person('lakshmi',lp,mix(40,-63,toward),'idle',t<134?'disappointed':t<138?'smile':'worry',frame48);L.lean=8+3*toward;
   walkWindow(L,t,[[125.6,128],[128,134],[136.4,139.2],[145,150]],lpKeys,at=>mix(40,-63,window(at,128,132,137.7,140.0)));
   // Wait, then a modest side-angle sip after reassurance. Cup centre
   // stays below the lips; the angled rim touches rather than covers the face.
   const sip=window(t,140.4,142,142.9,144.5);
   K.headPitch=8*sip;
   const mouthPose=perform(refDriver,frame48,{...K,character:'krishna'});
   const lip=V(0,3.5,27).applyQuaternion(mouthPose.headQ).add(mouthPose.head).applyMatrix4(matrix(K));
   const reassuranceHold=window(t,132.3,133.65,137.6,139.0);
   const heldCup=interp([-43,319,151],[-75,305,130],reassuranceHold);
   cup=interp(heldCup,lip.add(V(10,-26,16)).toArray(),sip);
   cupTilt=-15*sip;
   owner='krishna';handCup(K,'Near',cup,-1,1,cupTilt);
   // Remain on the raised wrist across the final cut; allow only a small
   // change of palm angle as the gold pulse arrives. No cut-induced reset.
   const w=window(t,110.5,113,129.1,131.4)+G(t,143.2,144.8);
   const pulse=G(t,147.7,148.45);
   contact(K,'Far',[-83,339+3*pulse,141+4*pulse],[-.12*pulse,1,.13*pulse],[.55,-.04*pulse,.85],sat(w),support);
   // At the stove, hand comes to the lid's top edge, not through the jar.
   const lidLift=G(t,108.8,109.5);
   contact(L,'Near',[271-12*lidLift,351+22*lidLift,143],[0,-1,0],[1,0,0],window(t,100,101.2,108.8,110),support,"lid","lid");
   pot=.9*window(t,100,112,130,134);
   const ref=perform(refDriver,frame48,{...K,character:'krishna'});
   const h=ref.head.clone().add(V(52,42,-8).applyQuaternion(ref.headQ)).applyMatrix4(matrix(K));
   const riseArc=window(t,133.0,133.65,134.18,134.65);h.add(V(104*riseArc,28*riseArc,68*riseArc));
   const withdrawal=G(t,136.5,137.18);h.add(V(62*withdrawal,-34*withdrawal,25*withdrawal));
   const hairExtend=G(t,133,134.65);
   const hairGuide=V(-90,315,-8).applyMatrix4(matrix(L));
   const hairPalm=hairGuide.lerp(h,hairExtend);
   contact(L,'Far',hairPalm.toArray(),interp([-.4,.05,-.9],[-.8,-.45,.3],hairExtend),interp([0,-1,0],[-.47,.84,0],hairExtend),window(t,130.8,131.45,137.05,137.8),support,"touch",hairExtend>.99?"hair":undefined);
   // Keep her raised elbow on the outside of Krishna's shoulder while
   // preserving the exact upper-hair contact target and motion timing.
   if(L.contact.Far)L.contact.Far.elbowPole=[.88,-.45,-.75];
   // After the completed hair touch, use an actual free wrist arc rather
   // than a contact blend whose chord passes through the shoulder/torso.
   if(t>136.65&&t<137.8&&L.contact.Far){
     const old=perform(refDriver,frame48,{...L,character:'lakshmi'}),rest=perform(refDriver,frame48,{...L,contact:{},character:'lakshmi'}),m=matrix(L),inv=m.clone().invert();
     const a=rest.arms[1],S=a.S.clone().applyMatrix4(m),restW=a.W.clone().applyMatrix4(m),q=G(t,136.65,137.78),theta=Math.PI*q;
     let guide=S.clone().add(V(20*Math.sin(Math.PI*q)-20*(1-q),160*Math.cos(theta),125*Math.sin(theta))).lerp(restW,G(t,137.24,137.68));
     // Land beside the actual guarded far hip, not through the forward skirt.
     const land=window(t,137.24,137.48,137.62,137.8);if(land>0){const v=guide.clone().applyMatrix4(inv),out=v.clone();out.x=Math.min(out.x,-128);out.z=Math.min(out.z,-8);v.lerp(out,land);const delta=v.clone().sub(a.S);if(delta.length()>185.5)v.copy(a.S).add(delta.setLength(185.5));guide=v.applyMatrix4(m);}
     const oldW=old.arms[1].W.clone().applyMatrix4(m).lerp(guide,G(t,136.65,136.91));
     delete L.contact.Far;(L.ik??={}).Far=oldW.applyMatrix4(inv).toArray();(L.elbow??={}).Far=V(.88,-.45,-.75).lerp(V(-.5,-.3,1),G(t,136.65,136.91)).toArray();
     const ease=G(t,136.65,136.93);L.guideHandQ={Far:{q:old.arms[1].handQ.toArray(),weight:1-ease}};
     (L.fingers??={}).Far=(old.arms[1].curls??INTERACTIONS.support.curl).map((x,i)=>mix(x,INTERACTIONS.relax.curl[i],ease));
   }
   // The free arm comes down beside her own body while she turns to conceal the tear,
   // instead of sweeping through Krishna's outer thigh. This is a free-space pose, not a prop attachment.
   const returnEase=window(t,137.8,137.98,138.25,138.72);
   const returnPoint=V(-90,315,-8).applyMatrix4(matrix(L));
   contact(L,'Far',returnPoint.toArray(),[-.4,.05,-.9],[0,-1,0],returnEase,support,"support");
   // One comforting glance, then avert her head while keeping the tear
   // unseen by Krishna. His final gaze leads from portrait down to seal.
   gaze(K,t>145?[-83,339,141]:t>138?[-105,470,-120]:[L.x,456,L.z]);
   gaze(L,t<128?[300,340,143]:t<137.8?[K.x,500,K.z]:[300,365,143]);
   headBeat(L,t,8*window(t,133,134,136,137)-12*G(t,137.8,139.1),-5*window(t,131,132,134,135)+10*G(t,137.7,139.9),3*window(t,134,135,136,137));
   K.headRoll=2*window(t,134.8,135.9,137.3,138.5);
 }
 // The same black yarn stays on Krishna's wrist. Tightening accumulates
 // after the retie, then responds subtly to the final concealed pulse.
 K.threadTightness=.35*G(t,28,34)+.40*G(t,125,133)+.15*G(t,147.95,148.65)-.035*G(t,149.25,150);
 K.facialWeights=teluguPerformance(frame48,'krishna');
 L.facialWeights=teluguPerformance(frame48,'lakshmi');
 return {actors:[K,L],props:{cup,pitcher: pitcher??[85,263,145],pitch,pour,pot,cupTilt,owner,portraitTilt,churn,churnHandle,scene:t<50?1:t<100?2:3}};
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
