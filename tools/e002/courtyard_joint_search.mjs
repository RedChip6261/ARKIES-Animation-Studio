// tools/e002/courtyard_joint_search.mjs; run on 00f75717 or selected derivative
// node tools/e002/courtyard_joint_search.mjs standing|seated > joint-ranking.json
// No rendering approval. Reauthor root paths/foot plants in winning staging candidate.
import {episode2State} from '../../src/episode2.js';import {V,T,rot,sm} from '../../src/weave.js';import {perform} from '../../src/performance.js';import {createDriver} from '../../src/driver.js';import {characterScale,threadAnchor} from '../../src/cast.js';
const mode=process.argv[2]||'standing',d=createDriver(),rad=180/Math.PI,clone=o=>JSON.parse(JSON.stringify(o));const mat=a=>new T.Matrix4().compose(V(a.x,0,a.z),rot(0,a.yaw,0),V(...characterScale(a.id)));const win=(t,a,b,c,e)=>sm(a,b,t)*(1-sm(c,e,t));
const coarse=[26.6,29.5,32,35,37.25,39.5,17.75,18.333,45.5];const dense=[17.1,17.25,17.75,18.333,18.7,19,19.5,21.5,23.9,26.6,28.9,29.5,30.4,31.3,32,33.9,35.05,36.12,36.25,37.25,38.6,39.5,40.5,41.8,42.3,44.2,45.5,46.1];
function segDist(p1,q1,p2,q2){const d1=q1.clone().sub(p1),d2=q2.clone().sub(p2),r=p1.clone().sub(p2),a=d1.dot(d1),e=d2.dot(d2),f=d2.dot(r),eps=1e-9,clip=v=>Math.max(0,Math.min(1,v));let s,t;if(a<=eps&&e<=eps)return p1.distanceTo(p2);if(a<=eps){s=0;t=clip(f/e);}else{const c=d1.dot(r);if(e<=eps){t=0;s=clip(-c/a);}else{const b=d1.dot(d2),den=a*e-b*b;s=den>eps?clip((b*f-c*e)/den):0;t=(b*s+f)/e;if(t<0){t=0;s=clip(-c/a);}else if(t>1){t=1;s=clip((b-c)/a);}}}return p1.clone().addScaledVector(d1,s).distanceTo(p2.clone().addScaledVector(d2,t));}
function legSeg(k,m,r1,r2,r3){let out=[];for(let l of k.legs){const [p,n,f]=[l.p,l.knee,l.foot].map(v=>v.clone().applyMatrix4(m));const toe=l.foot.clone().add(V(0,0,27).applyQuaternion(l.toe)).applyMatrix4(m);out.push([p,n,r1],[n,f,r2],[f,toe,r3]);}return out;}
function orbit(h,old,I,shift=V()){h.point=V(...h.point).applyMatrix4(old).add(shift).applyMatrix4(I).toArray();h.normal=V(...h.normal).transformDirection(old).transformDirection(I).toArray();h.fingers=V(...h.fingers).transformDirection(old).transformDirection(I).toArray();if(h.ideal)h.ideal=V(...h.ideal).add(shift).toArray();if(h.fingerPoint)h.fingerPoint=V(...h.fingerPoint).add(shift).toArray();if(h.obstacle){h.obstacle.center=V(...h.obstacle.center).applyMatrix4(old).add(shift).applyMatrix4(I).toArray();h.obstacle.axis=V(...h.obstacle.axis).transformDirection(old).transformDirection(I).toArray();}}
function worldAnchor(k,o){return threadAnchor(k).applyMatrix4(mat(o));}
function report(o,k){let warnings=(k.report??[]).filter(s=>/wrist clamped|palm contact residual|ankle clamped/.test(s)),wrist=0;for(let j=0;j<2;j++){let h=o.contact?.[j?'Far':'Near'],a=k.arms[j];if(!h)continue;let err=a.palm.clone().distanceTo(V(...h.point));if(h.weight>.999&&err>.08)warnings.push('full anchor '+err.toFixed(3));wrist=Math.max(wrist,a.W.clone().sub(a.E).angleTo(V(0,-1,0).applyQuaternion(a.handQ))*rad);}return {warnings,wrist};}
// Rectangular proxy for actual work stool/table; keep legs and skirt out of
// its footprint while below table top. Conservative (real legs leave gaps).
function boxClear(seg,dz){const xmin=-14,xmax=130,zmin=85+dz,zmax=202+dz;let c=Infinity;for(const [a,b,r] of seg)for(let q=0;q<=8;q++){const v=a.clone().lerp(b,q/8);if(v.y>217+r)continue;const dx=Math.max(xmin-v.x,0,v.x-xmax),d=Math.max(zmin-v.z,0,v.z-zmax);let ds=Math.hypot(dx,d);if(!ds)ds=-Math.min(v.x-xmin,xmax-v.x,v.z-zmin,zmax-v.z);c=Math.min(c,ds-r);}return c;}
const C={};for(const t of new Set([...coarse,...dense])){const f=Math.round(t*48),{actors}=episode2State(f),[K,L]=actors,k0=perform(d,f,{...K,character:'krishna'});C[t]={t,f,K,L,k0,anchor:worldAnchor(k0,K)};}
function evalOne(t,p){const {f,K:K0,L:L0,k0,anchor:oldA}=C[t],K=clone(K0),L=clone(L0),km0=mat(K),lm0=mat(L);
 K.x+=p.kdx;const km=mat(K),ki=km.clone().invert();if(K.lookAt)K.lookAt=V(...K.lookAt).applyMatrix4(km0).applyMatrix4(ki).toArray();
 // K planted feet: same original seat yaw and front-edge depth; local X
 // re-authored symmetrically/asymmetrically while whole seat moves left.
 if(K.motion==='stepSit'&&K.ik){const seat=new T.Matrix4().compose(V(-75+p.kdx,0,0),rot(0,20,0),V(1,1,1));for(const [s,x]of [['Near',p.near],['Far',p.far]])K.ik[s+'Foot']=V(x,21.99,p.footZ).applyMatrix4(seat).applyMatrix4(ki).toArray();}
 for(const h of Object.values(K.contact??{}))orbit(h,km0,ki);
 let kp=perform(d,f,{...K,character:'krishna'}),newA=worldAnchor(kp,K),delta=newA.clone().sub(oldA);
 if(K.contact?.Near?.prop==='thread'){const h=K.contact.Near;orbit(h,km,ki,delta);kp=perform(d,f,{...K,character:'krishna'});newA=worldAnchor(kp,K);delta=newA.clone().sub(oldA);}
 // L new staging only during knot/late warning. Pour-time block remains
 // as original except purposeful table/prop forward shift being ranked.
 const w=win(t,19.2,21.5,42,46),yawW=win(t,19.2,21.5,42,45),seatW=win(t,21.5,23.9,42.3,44.2);
 L.x+=p.ldx*w;L.z+=p.ldz*w;L.yaw+=(p.yaw+62)*yawW;L.lean+=p.lean*w;
 if(mode==='seated'&&seatW>.001){L.motion='stepSit';L.seatBlend=seatW;L.z=(1-seatW)*L.z;L.ik={};L.lean=9;}
 const lm=mat(L),li=lm.clone().invert();if(L.lookAt)L.lookAt=V(...L.lookAt).applyMatrix4(lm0).add(t>19&&t<38?delta:V()).applyMatrix4(li).toArray();
 for(const [side,h]of Object.entries(L.contact??{})){
  let off=V();if(h.prop==='thread')off=delta.clone();if(h.prop==='pitcher')off=V(0,0,p.tableZ);if(h.prop==='cup')off=V(0,0,p.tableZ*(1-sm(44.2,46.1,t)));
  orbit(h,lm0,li,off);
  // Exact canonical wrist support point from newly evaluated Krishna seal
  // and elbow direction; do not preserve stale old arm-relative tangent.
  if(side==='Far'&&h.prop==='thread'){const a=kp.arms[1],toward=a.E.clone().applyMatrix4(km).sub(a.W.clone().applyMatrix4(km)).normalize(),point=newA.clone().addScaledVector(toward,17).add(V(1,-15,-12));h.point=point.clone().applyMatrix4(li).toArray();h.ideal=point.toArray();if(p.release)h.weight=win(t,23.9,26.6,35.9,37.15);}
 }
 // Seated prototype feet: same source seat height and front spacing, no
 // buried riser. This is only a source pose rank; actual elderly cloth and
 // transition must be reconstructed before rendering and reviewed.
 if(mode==='seated'&&seatW>.001){const seat=new T.Matrix4().compose(V(L.x,0,0),rot(0,L.yaw,0),V(...characterScale('lakshmi')));for(const [side,x]of [['Near',31],['Far',-35]])L.ik[side+'Foot']=V(x,21.99,120).applyMatrix4(seat).applyMatrix4(li).toArray();}
 const lp=perform(d,f,{...L,character:'lakshmi'}),ks=legSeg(kp,km,31,24,19),ls=legSeg(lp,lm,24,18,16);
 const pelvis=lp.legs[0].p.clone().add(lp.legs[1].p).multiplyScalar(.5).applyMatrix4(lm),foot=lp.legs[0].foot.clone().add(lp.legs[1].foot).multiplyScalar(.5).applyMatrix4(lm),mid=pelvis.clone().lerp(foot,.45);ls.push([pelvis,mid,47],[mid,foot,mode==='seated'?51:60]);
 let cross=Infinity;for(const [a,b,r]of ls)for(const [c,e,q]of ks)cross=Math.min(cross,segDist(a,b,c,e)-r-q);let table=Math.min(boxClear(ks,p.tableZ),boxClear(ls,p.tableZ));const kr=report(K,kp),lr=report(L,lp);return {t,cross,table,warnings:[...kr.warnings,...lr.warnings],wrist:Math.max(kr.wrist,lr.wrist),roots:[[K.x,K.z],[L.x,L.z,L.yaw]],Kseat:[p.near,p.far,p.footZ]};}
function evaluate(p,times){const rows=times.map(t=>evalOne(t,p)),knot=rows.filter(r=>r.t>=23.9&&r.t<=41.8),cross=Math.min(...knot.map(r=>r.cross)),table=Math.min(...rows.map(r=>r.table)),bad=rows.reduce((a,r)=>a+r.warnings.length,0),maxWrist=Math.max(...rows.map(r=>r.wrist));return {score:bad*10000+Math.max(0,-cross)*20+Math.max(0,-table)*10+Math.max(0,maxWrist-60)*1.5,summary:{cross,table,bad,maxWrist},rows};}
const pool=[];for(const kdx of [-20,-35,-50])for(const [near,far,footZ]of [[20,-50,124],[10,-50,124],[25,-45,114],[30,-55,124]])for(const ldx of [10,20,35])for(const ldz of mode==='seated'?[0]:[-15,0,15])for(const yaw of mode==='seated'?[-15,-30,-45]:[-30,-45,-62])for(const tableZ of [0,45,60]){const p={kdx,near,far,footZ,ldx,ldz,yaw,lean:0,tableZ,release:true};pool.push({p,...evaluate(p,coarse)});}pool.sort((a,b)=>a.score-b.score);const top=pool.slice(0,24).map(({p})=>({p,...evaluate(p,dense)})).sort((a,b)=>a.score-b.score).slice(0,12);console.log(JSON.stringify({scope:'Source joint seating/elder/prop search; conservative capsule and table footprint ranking, not rendered mesh proof. Exact original K Far world point, recomputed thread support/anchor and preserved grip. Seated is prototype only.',mode,total:pool.length,top},null,2));
