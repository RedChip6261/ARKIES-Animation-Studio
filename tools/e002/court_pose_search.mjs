// Copy to tools/e002/court_pose_search.mjs. Run on d83439fa or corresponding
// current production candidate; no file writes. Source ranking only.
import {episode2State} from '../../src/episode2.js';
import {V,T,rot,sm,mix} from '../../src/weave.js';
import {perform} from '../../src/performance.js';
import {createDriver} from '../../src/driver.js';
import {characterScale} from '../../src/cast.js';
const d=createDriver(),rad=180/Math.PI,clone=o=>JSON.parse(JSON.stringify(o));
const mat=a=>new T.Matrix4().compose(V(a.x,0,a.z),rot(0,a.yaw,0),V(...characterScale(a.id)));
const window=(t,a,b,c,e)=>sm(a,b,t)*(1-sm(c,e,t));
function segDist(p1,q1,p2,q2){const d1=q1.clone().sub(p1),d2=q2.clone().sub(p2),r=p1.clone().sub(p2),a=d1.dot(d1),e=d2.dot(d2),f=d2.dot(r),eps=1e-9,clip=v=>Math.max(0,Math.min(1,v));let s,t;if(a<=eps&&e<=eps)return p1.distanceTo(p2);if(a<=eps){s=0;t=clip(f/e);}else{const c=d1.dot(r);if(e<=eps){t=0;s=clip(-c/a);}else{const b=d1.dot(d2),den=a*e-b*b;s=den>eps?clip((b*f-c*e)/den):0;t=(b*s+f)/e;if(t<0){t=0;s=clip(-c/a);}else if(t>1){t=1;s=clip((b-c)/a);}}}return p1.clone().addScaledVector(d1,s).distanceTo(p2.clone().addScaledVector(d2,t));}
const pre=process.argv[2]==='pre';const coarse=pre?[23.9,26.6,28.9,31,34,36.25,39.5]:[35.05,35.8,36.25,37.25,38.5,39.5,41.0];
const times=pre?[21.5,23.0,23.9,25,26.6,28,28.9,29.5,31,33,34.5,35.05,36.25,37,38.5,39.5,41,42,43,44,45]:[34.8,35.05,35.4,35.8,36.12,36.25,36.5,36.75,37,37.5,38,38.5,39,39.5,40,41,42,42.3,43,44,45];
const C={};for(const t of new Set([...coarse,...times])){const f=Math.round(t*48),{actors}=episode2State(f),[K,L]=actors,kp=perform(d,f,{...K,character:'krishna'}),km=mat(K),seg=[];for(const l of kp.legs){const toe=l.foot.clone().add(V(0,0,31).applyQuaternion(l.toe));const a=[l.p,l.knee,l.foot,toe].map(v=>v.clone().applyMatrix4(km));seg.push([a[0],a[1],31],[a[1],a[2],24]);if(a[3])seg.push([a[2],a[3],19]);else seg.push([a[2],a[2].clone().add(V(0,0,31)),19]);}C[t]={f,K,L,kp,km,seg};}
function evalOne(t,p){const {f,L,seg}=C[t],o=clone(L),M0=mat(o),w=sm(p.start,p.end,t)*(1-sm(42,46,t));o.x+=p.dx*w;o.z+=p.dz*w;o.yaw+=p.dyaw*window(t,p.start,p.end,42,44);const M=mat(o),I=M.clone().invert();
 if(o.lookAt)o.lookAt=V(...o.lookAt).applyMatrix4(M0).applyMatrix4(I).toArray();
 for(const h of Object.values(o.contact??{})){
  h.point=V(...h.point).applyMatrix4(M0).applyMatrix4(I).toArray();h.normal=V(...h.normal).transformDirection(M0).transformDirection(I).toArray();h.fingers=V(...h.fingers).transformDirection(M0).transformDirection(I).toArray();
  if(h.obstacle){h.obstacle.center=V(...h.obstacle.center).applyMatrix4(M0).applyMatrix4(I).toArray();h.obstacle.axis=V(...h.obstacle.axis).transformDirection(M0).transformDirection(I).toArray();}
 }
 const l=perform(d,f,{...o,character:'lakshmi'}),bodySeg=[];for(const a of l.legs){const v=[a.p,a.knee,a.foot].map(q=>q.clone().applyMatrix4(M));bodySeg.push([v[0],v[1],24],[v[1],v[2],18]);}
 // Approximate skirt envelope as central pelvis/feet line, with overlapping
 // radii sized for the CC0 fitted wrap; actual deformed mesh still gates.
 const pelvis=l.legs[0].p.clone().add(l.legs[1].p).multiplyScalar(.5).applyMatrix4(M),foot=l.legs[0].foot.clone().add(l.legs[1].foot).multiplyScalar(.5).applyMatrix4(M),mid=pelvis.clone().lerp(foot,.45);
 bodySeg.push([pelvis,mid,47],[mid,foot,60]);let clear=Infinity;for(const [a,b,r] of bodySeg)for(const [c,e,q] of seg)clear=Math.min(clear,segDist(a,b,c,e)-r-q);
 let warnings=l.report?.filter(v=>/wrist clamped|palm contact residual/.test(v))??[],contact={};for(let j=0;j<2;j++){const h=o.contact?.[j?'Far':'Near'];if(!h)continue;let a=l.arms[j],res=a.palm.clone().distanceTo(V(...h.point));contact[j?'Far':'Near']={weight:h.weight,res,flex:a.W.clone().sub(a.E).angleTo(V(0,-1,0).applyQuaternion(a.handQ))*rad};if(h.weight>.999&&res>.05)warnings.push('full contact residual '+res.toFixed(3));}
 return {t,clear,warnings,contact,root:[o.x,o.z,o.yaw]};}
function evaluate(p,tx){const rows=tx.map(t=>evalOne(t,p)),critical=rows.filter(r=>r.t>=(pre?26.6:36.25)&&r.t<=39.54),clear=Math.min(...critical.map(r=>r.clear)),bad=rows.reduce((n,r)=>n+r.warnings.length,0),wr=Math.max(...rows.flatMap(r=>Object.values(r.contact).map(c=>c.flex)),0);return {score:bad*10000+Math.max(0,-clear)*15+Math.max(0,wr-55)*.5+Math.abs(p.dx)*.015,summary:{clear,bad,maxWrist:wr},rows};}
const pool=[];for(const dx of [25,35,45,50,60,70])for(const dz of [-10,0,15,25,35])for(const yaw of [-18,-30,-42,-54,-62])for(const [start,end]of (pre?[[21.5,23.8],[22,25.0],[23.0,26.5],[24.0,27.5]]:[[34.8,36.25],[35.05,36.25],[35.6,36.35],[35.9,36.6]])){const p={dx,dz,dyaw:yaw+62,start,end};pool.push({p,...evaluate(p,coarse)});}pool.sort((a,b)=>a.score-b.score);const top=pool.slice(0,40).map(({p})=>({p,...evaluate(p,times)})).sort((a,b)=>a.score-b.score).slice(0,12);
console.log(JSON.stringify({scope:'Source-only capsule ranking over courtyard lower body, wrist constraint residuals. Root delta must be integrated into lpKeys + walkWindow and rerun all 3600; actual BVH/alternate camera remains mandatory.',total:pool.length,top},null,2));
