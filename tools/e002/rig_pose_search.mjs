// Copy into repository tools/e002/rig_pose_search.mjs. Run from the NO production commit candidate.
// Usage node tools/e002/rig_pose_search.mjs hair|pour > rankings.json
import {episode2State} from '../../src/episode2.js';
import {V,T,rot,sm} from '../../src/weave.js';
import {perform} from '../../src/performance.js';
import {createDriver} from '../../src/driver.js';
import {characterScale} from '../../src/cast.js';
const task=process.argv[2]||'hair',d=createDriver(),rad=180/Math.PI;
const matrix=a=>new T.Matrix4().compose(V(a.x,0,a.z),rot(0,a.yaw,0),V(...characterScale(a.id)));
const samples=task==='hair'?[133.5,134,134.5,134.75,135,135.75,136.25,136.5,136.75,137,137.25,137.5]:[16.5,17.1,17.25,17.75,18.333,18.7,19,19.25,19.7];
const coarse=task==='hair'?[134,134.75,135.75,136.5,137.5]:[17.25,17.75,18.333,19];
const norm=x=>V(...x).normalize(), clone=o=>JSON.parse(JSON.stringify(o));
function segDist(p1,q1,p2,q2){ // exact closest points, incl endpoint fallback
 const d1=q1.clone().sub(p1),d2=q2.clone().sub(p2),r=p1.clone().sub(p2),a=d1.dot(d1),e=d2.dot(d2),f=d2.dot(r),eps=1e-9;
 const clip=v=>Math.max(0,Math.min(1,v));let s,t;
 if(a<=eps&&e<=eps)return p1.distanceTo(p2);
 if(a<=eps){s=0;t=clip(f/e);}else{const c=d1.dot(r);if(e<=eps){t=0;s=clip(-c/a);}else{const b=d1.dot(d2),den=a*e-b*b;s=den>eps?clip((b*f-c*e)/den):0;t=(b*s+f)/e;if(t<0){t=0;s=clip(-c/a);}else if(t>1){t=1;s=clip((b-c)/a);}}}
 return p1.clone().addScaledVector(d1,s).distanceTo(p2.clone().addScaledVector(d2,t));
}
function worldArm(a,m){return [a.S,a.E,a.W].map(v=>v.clone().applyMatrix4(m));}
function geomCache(times){const cache={};for(let t of times){let f=Math.round(t*48),state=episode2State(f),K=state.actors[0],L=state.actors[1],kp=perform(d,f,{...K,character:'krishna'}),km=matrix(K),arms=kp.arms.map(a=>worldArm(a,km));
 // Root and upper torso center from actual source joints, not scene position.
 const chest=kp.root.clone().add(V(0,125,0).applyQuaternion(kp.upper)).applyMatrix4(km),hip=kp.root.clone().applyMatrix4(km);
 const Kseg=arms.flatMap(a=>[[a[0],a[1],30],[a[1],a[2],24]]);Kseg.push([hip,chest,49]);
 cache[t]={f,K,L,kp,km,Kseg};}return cache;}
const cache=geomCache([...new Set([...samples,...coarse])]);
// Pose-only ranking: target anchor deltas expressed in Krishna local head coordinates;
// normal/fingers are world vectors; pole local to elder; stance is an optional outward
// delta relative to the source candidate (not a root-motion animation edit).
function evalOne(t,p){const {f,L,kp,km,Kseg}=cache[t],o=clone(L),side=task==='hair'?'Far':'Near',h=o.contact?.[side];if(!h||h.prop!==(task==='hair'?'hair':'pitcher'))return null;
 const original=matrix(o),point=V(...h.point).applyMatrix4(original),look=o.lookAt?V(...o.lookAt).applyMatrix4(original):null;
 if(task==='hair'){const w=sm(128,134,t)*(1-sm(136.4,139.2,t));o.x+=p.stance[0]*w;o.z+=p.stance[1]*w;o.yaw+=p.stance[2]*w;o.lean+=p.stance[3]*w;
 const delta=V(...p.anchor).applyQuaternion(kp.headQ).applyMatrix4(km).sub(V().applyMatrix4(km));if(delta.lengthSq())point.add(delta);}
 const M=matrix(o),I=M.clone().invert();if(look)o.lookAt=look.applyMatrix4(I).toArray();h.point=point.clone().applyMatrix4(I).toArray();h.ideal=point.toArray();h.normal=norm(p.normal).transformDirection(I).toArray();h.fingers=norm(p.fingers).transformDirection(I).toArray();h.elbowPole=p.pole;
 const pose=perform(d,f,{...o,character:'lakshmi'}),a=pose.arms[side==='Near'?0:1],arm=worldArm(a,M);const wr=a.W.clone().sub(a.E).angleTo(V(0,-1,0).applyQuaternion(a.handQ))*rad,el=a.E.clone().sub(a.S).angleTo(a.W.clone().sub(a.E))*rad;
 // Minimum signed capsule clearance to actual Krishna centerlines in world units.
 let clearance=Infinity;for(let i=0;i<2;i++)for(const [u,v,r] of Kseg)clearance=Math.min(clearance,segDist(arm[i],arm[i+1],u,v)-r-(i===0?15:12));
 const reach=a.palm.clone().applyMatrix4(M).distanceTo(point);const raise=a.E.y-a.S.y;
 // At full weight the contact may not move away from prop/target by more than numeric epsilon.
 const warnings=pose.report?.filter(x=>/wrist clamped|palm contact residual/.test(x))??[];
 const bad=h.weight>.999&&reach>.08||warnings.length;
 return {t,wr,el,clearance,reach,raise,weight:h.weight,bad:!!bad};}
const anchors=task==='hair'?[[0,0,0],[8,-5,-5],[12,-8,-12],[16,-12,-16],[12,-4,5]]:[[0,0,0]];
const orient=task==='hair'?[[[-.64,-.76,-.1],[-.84,.42,-.10]],[[-.9,-.34,.12],[-.3,.83,.12]],[[-.8,-.45,.3],[-.47,.84,0]],[[-.8,-.55,.05],[-.58,.81,.10]]]:[[[-1,0,0],[0,-1,.05]],[[-.9,.35,-.24],[-.30,-.94,.10]],[[-.82,.35,-.45],[-.35,-.94,.05]],[[-.95,.16,-.25],[-.17,-.98,.05]],[[-.88,-.25,-.40],[.15,-.97,.05]]];
const poles=task==='hair'?[[.88,-.45,-.75],[.9,-.18,-.9],[.8,.15,-1],[.75,.4,-1],[.65,-.5,-1],[.9,-.8,-.4],[1,0,-.5],[.7,.2,-.6],[1,.4,-.3],[-.5,.5,-1],[.6,-.6,1],[.7,.8,-1]]:[[.43,-.82,1],[.32,-.55,.88],[.25,-.25,.8],[.22,.10,.75],[.1,.4,.65],[.35,-.05,1],[0,0,1],[.2,-.3,.5],[.5,.15,.7],[.3,-.6,.5],[.43,-.4,1]];
const stances=task==='hair'?[[0,0,0,0],[-5,0,0,0],[-8,6,0,1],[0,-8,3,1]]:[[0,0,0,0]];
function evaluate(p,times){let rows=times.map(t=>evalOne(t,p)).filter(Boolean);if(!rows.length)return {score:1e9,rows};const maxWr=Math.max(...rows.map(r=>r.wr)),maxEl=Math.max(...rows.map(r=>r.el)),minEl=Math.min(...rows.map(r=>r.el)),minClear=Math.min(...rows.map(r=>r.clearance)),maxRaise=Math.max(...rows.map(r=>r.raise)),bad=rows.filter(r=>r.bad).length;
 const clamp=Math.max(0,-minClear),wrist=Math.max(0,maxWr-50),fold=Math.max(0,maxEl-135),straight=Math.max(0,8-minEl),raise=task==='pour'?Math.max(0,maxRaise+10):0;
 const score=bad*10000+clamp*8+wrist*2+fold*4+straight*1.5+raise*4+maxWr*.1;
 return {score,summary:{maxWr,maxEl,minEl,minClear,maxRaise,bad},rows};}
let pool=[];for(const anchor of anchors)for(const [normal,fingers]of orient)for(const pole of poles)for(const stance of stances){const p={anchor,normal,fingers,pole,stance};pool.push({p,...evaluate(p,coarse)});}pool.sort((a,b)=>a.score-b.score);
const top=pool.slice(0,40).map(({p})=>({p,...evaluate(p,samples)})).sort((a,b)=>a.score-b.score).slice(0,12);
console.log(JSON.stringify({scope:'Source capsule ranking of exact pose evaluator. Not actual rendered collision certification. Stance delta requires reauthoring path/gaze/feet and full staging test.',task,total:pool.length,coarse,samples,top},null,2));
