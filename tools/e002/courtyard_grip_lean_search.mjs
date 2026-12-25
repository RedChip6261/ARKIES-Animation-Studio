// Copy to tools/e002/courtyard_grip_search.mjs, run on APPLIED joint50 staging
// candidate. node tools/e002/courtyard_grip_search.mjs knot|cup
import {episode2State} from '../../src/episode2.js';import {V,T,rot,sm} from '../../src/weave.js';import {perform} from '../../src/performance.js';import {createDriver} from '../../src/driver.js';import {characterScale,threadAnchor} from '../../src/cast.js';import {INTERACTIONS,fingerCurve,thumbCurve,FINGER_WIDTH,solveDigit} from '../../src/handInteraction.js';
const mode=process.argv[2]||'knot',d=createDriver(),rad=180/Math.PI,clone=o=>JSON.parse(JSON.stringify(o)),mat=a=>new T.Matrix4().compose(V(a.x,0,a.z),rot(0,a.yaw,0),V(...characterScale(a.id)));
const coarse=mode==='knot'?[26.6,28.9,30.4,34.5,35]:[44.88,45.58,46.04,46.46];const dense=mode==='knot'?[23.9,25,26.6,28.33,28.9,29.17,30,30.4,30.83,31.62,34,34.5,35,35.5,36.25,37.0]:[44.2,44.5,44.88,45.2,45.58,46.04,46.46,47,48,49];
const C={};for(const t of new Set([...coarse,...dense])){let f=Math.round(t*48),{actors}=episode2State(f),[K,L]=actors,k=perform(d,f,{...K,character:'krishna'}),km=mat(K),anchor=threadAnchor(k).applyMatrix4(km),wrist=k.arms[1].W.clone().applyMatrix4(km),elbow=k.arms[1].E.clone().applyMatrix4(km),toward=elbow.clone().sub(wrist).normalize(),r=anchor.clone().sub(wrist);r.addScaledVector(toward,-r.dot(toward)).normalize();const palm=k.arms[1].palm.clone().applyMatrix4(km),knuckles=k.arms[1].knuckles.clone().applyMatrix4(km);C[t]={f,K,L,k,km,anchor,wrist,elbow,toward,r,palm,knuckles};}
const pointDist=(p,a,b)=>{const v=b.clone().sub(a),h=v.lengthSq()?Math.max(0,Math.min(1,p.clone().sub(a).dot(v)/v.lengthSq())):0;return p.distanceTo(a.clone().addScaledVector(v,h));};
function orient(s,normal,fingers){const x=V(...normal).normalize().multiplyScalar(-s),y=V(...fingers).normalize().negate(),z=V().crossVectors(x,y).normalize();return new T.Quaternion().setFromRotationMatrix(new T.Matrix4().makeBasis(x,V().crossVectors(z,x),z));}
function frame(h,I,normal,fingers){h.normal=V(...normal).transformDirection(I).toArray();h.fingers=V(...fingers).transformDirection(I).toArray();}
function pinchPoint(h,I,fp){const p=INTERACTIONS.elderPinch,s=1,q=orient(s,h.normal,h.fingers),i=V(...fingerCurve(0,s,p.curl[0],p.spread).at(-1)),th=V(...thumbCurve(s,p.oppose,p.spread).at(-1));const off=i.add(th).multiplyScalar(.5).sub(V(-7*s,-17,0)).applyQuaternion(q),target=fp.clone().applyMatrix4(I);h.point=target.sub(off).toArray();h.fingerPoint=fp.toArray();}
function evaluateOne(t,p){const c=C[t],o=clone(c.L),M=mat(o),I=M.clone().invert();const near=o.contact?.Near,far=o.contact?.Far;
 if(mode==='knot'){
  o.lean=(o.lean??7)+(p.lean??0)*sm(23.4,26.4,t)*(1-sm(35.9,37.15,t));
  if(far?.prop==='thread'){const v=c.wrist.clone().addScaledVector(c.toward,p.along).add(V(1,p.below,p.z));far.point=v.clone().applyMatrix4(I).toArray();far.ideal=v.toArray();frame(far,I,p.farNormal,p.farFingers);far.elbowPole=p.farPole;}
  if(near?.prop==='thread'&&near.fingerPoint){frame(near,I,p.normal,p.fingers);near.elbowPole=p.pole;pinchPoint(near,I,V(...near.fingerPoint).addScaledVector(c.r,p.radial));}
 }else if(near?.prop==='cup'){frame(near,I,p.normal,p.fingers);near.elbowPole=p.pole;}
 const pose=perform(d,c.f,{...o,character:'lakshmi'});let w=0,eFold=0,clear=Infinity,goal=Infinity,body=Infinity,warnings=(pose.report??[]).filter(x=>/wrist clamped|palm contact residual/.test(x));const metrics={};
 for(let j=0;j<2;j++){const a=pose.arms[j],h=o.contact?.[j?'Far':'Near'];if(!h||(mode==='knot'?h.prop!=='thread':h.prop!=='cup'))continue;let wr=a.W.clone().sub(a.E).angleTo(V(0,-1,0).applyQuaternion(a.handQ))*rad,el=a.E.clone().sub(a.S).angleTo(a.W.clone().sub(a.E))*rad,err=a.palm.clone().distanceTo(V(...h.point));w=Math.max(w,wr);eFold=Math.max(eFold,el);if(h.weight>.999&&err>.08)warnings.push('full palm residual '+err.toFixed(3));const curls=a.curls??INTERACTIONS.relax.curl,spread=a.interaction?.spread??.15,oppose=a.interaction?.oppose??curls[4],scale=Math.max(...characterScale('lakshmi'));let localClear=Infinity,tip=[];
  for(let i=0;i<5;i++){const curve=i===4?thumbCurve(a.side,oppose,spread):fingerCurve(i,a.side,curls[i],spread),width=(i===4?4.17:FINGER_WIDTH[i])*scale;
   if(mode==='cup'&&h.obstacle){const out=solveDigit(i,a.side,i===4?oppose:curls[i],spread,a.handQ,a.W,h.obstacle);localClear=Math.min(localClear,out.clearance);}
   else{const pts=curve.map(v=>V(...v).applyQuaternion(a.handQ).add(a.W).applyMatrix4(M));tip.push(pts.at(-1));for(let m=0;m<pts.length-1;m++)for(const u of [.2,.5,.8]){const v=pts[m].clone().lerp(pts[m+1],u);const dc=pointDist(v,c.wrist,c.elbow)-13-width,pc=pointDist(v,c.wrist,c.knuckles)-10-width;localClear=Math.min(localClear,dc,pc);}}
  }
  if(mode==='knot'){const palm=a.palm.clone().applyMatrix4(M),kn=a.knuckles.clone().applyMatrix4(M);body=Math.min(body,pointDist(palm,c.wrist,c.elbow)-19,pointDist(kn,c.wrist,c.knuckles)-17);if(j===0&&h.fingerPoint&&tip.length===5){const target=V(...h.fingerPoint),mid=tip[0].clone().add(tip[4]).multiplyScalar(.5);goal=Math.min(goal,mid.distanceTo(target));}}
  clear=Math.min(clear,localClear);metrics[j?'far':'near']={wr,el,err,clear:localClear,weight:h.weight};
 }
 return {t,w,eFold,clear,goal,body,warnings,metrics};}
function evalP(p,ts){let rows=ts.map(t=>evaluateOne(t,p)),wr=Math.max(...rows.map(x=>x.w)),el=Math.max(...rows.map(x=>x.eFold)),cl=Math.min(...rows.map(x=>x.clear)),body=Math.min(...rows.map(x=>x.body)),goal=Math.min(...rows.map(x=>x.goal)),bad=rows.reduce((a,x)=>a+x.warnings.length,0);const score=10000*bad+Math.max(0,wr-60)*2+Math.max(0,el-135)*3+Math.max(0,-cl)*5+(mode==='knot'?Math.max(0,-body)*3+Math.min(100,goal)*.5:0);return {score,summary:{wr,el,cl,body,goal,bad},rows};}
let pool=[];
if(mode==='cup'){
 const orients=[[[-1,0,0],[0,-.65,.76]],[[-1,0,0],[0,-.82,.57]],[[-1,0,0],[0,-1,.05]],[[-.8,.35,-.45],[-.35,-.94,.05]],[[-.9,.15,-.35],[.17,-.94,.28]],[[-.9,-.2,.2],[.1,-.7,.7]],[[-.6,.6,-.5],[-.5,-.8,.2]],[[-.8,.2,.5],[-.2,-.9,.4]]];
 for(const [normal,fingers]of orients)for(const pole of [[.43,-.82,1],[.4,-.35,.65],[.3,-.6,.7],[.43,-.4,1],[.2,.05,.7],[.7,-.6,.3],[.3,-.2,-.7],[.55,-.1,.8],[0,.15,1]]){let p={normal,fingers,pole};pool.push({p,...evalP(p,coarse)});}
}else{
 const near={normal:[.7,-.5,-.5],fingers:[-.65,-.55,.5],pole:[0,-.2,1],radial:6};
 const farO=[[[0,1,0],[-.8,0,.6]],[[.1,.95,-.2],[-.85,.1,.5]],[[.15,.85,.4],[-.8,0,.6]],[[0,.95,.32],[-.65,-.1,.75]]];
 const farP=[[-.43,-.82,1],[-.4,-.3,1],[-.65,-.2,.6],[-.1,-.6,-.65],[-.2,.15,.8]];
 // Natural forward lean of the elder without translating hips or planted feet.
 // Keep actual knot target fixed and vary only stabilizing palm below wrist.
 for(const [farNormal,farFingers]of farO)for(const farPole of farP)for(const along of [8,12,16,20])for(const below of [-18,-20,-24])for(const lean of [7,11,15,17]){const p={...near,farNormal,farFingers,farPole,along,below,z:-4,lean};pool.push({p,...evalP(p,coarse)});}

}
pool.sort((a,b)=>a.score-b.score);const top=pool.slice(0,15).map(({p})=>({p,...evalP(p,dense)})).sort((a,b)=>a.score-b.score).slice(0,10);console.log(JSON.stringify({scope:'Source-only grip ranking (finger curves vs K wrist/palm capsule or existing cup cylinder proxy); actual CC0 skin, cuff, ceramic and all camera checks mandatory. Apply elderPinch solver to actual source.',mode,total:pool.length,top},null,2));
