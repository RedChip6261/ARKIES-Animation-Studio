// Two-actor gesture verification. Sample rendered mesh coordinates, including
// curved digit pads, after world-space rotation and the wearer's nonuniform scale.
import assert from 'node:assert/strict';
import {createDriver} from '../src/driver.js';
import {perform} from '../src/performance.js';
import {V,Weave,Y,D,T,rot} from '../src/weave.js';
import {arms} from '../src/arms.js';
import {characterScale,design} from '../src/cast.js';
import {wardrobe} from '../src/costume.js';
import {angavastram} from '../src/drape.js';
import {base,evaluate} from '../studio/project.js';
import {graspPose} from '../src/grasp.js';
const shot=base('E001').cuts.find(s=>s.start===4028);
assert.equal(shot.grasp,true);
const d1=createDriver(),d2=createDriver();
const outfit1=new Weave('Krishna vest'),outfit2=new Weave('Shiva vest');
const hand=new Weave('Actor 1 arms'),cloth=new Weave('Actor 2 drape'),arm2=new Weave('Actor 2 arms');
function mat(a){return new T.Matrix4().compose(V(a.x,a.y,a.z),rot(0,a.yaw),V(...characterScale(a.id)))}
const coord=(mesh,i,m)=>V().fromArray(mesh.pos,i*3).applyMatrix4(m);
const show=process.argv.includes('--verbose');
const summary={frames:0,locked:0,maxAnchorDrift:0,maxForearmError:0,maxUpperArmError:0,maxBendDegrees:0,maxRotationDegrees:0,maxWristStep:0,indexGap:0,thumbGap:0,intersections:0,otherArm:0,otherCostume:0,ownForearmCostume:0};
let last;
function pairs(mesh,m){
 const out=[];
 for(let i=0;i<mesh.n;i++)out.push(coord(mesh,i,m));
 return out;
}
function gap(body,point) {
  let min=Infinity;for(const p of body){const d=p.distanceTo(point);if(d<min)min=d}return min
}
// Test cloth triangles against edges in a region of interest.
function intersect(h,p,body,clothPts,skipShoulder=false) {
 const idx=h.g.index.array,idx2=body.g.index.array;
 const box=new T.Box3(),box2=new T.Box3(),ray=new T.Ray(),tmp=V();
 const bins=new Map(),center=new T.Box3().setFromPoints(p.slice(0,end));
 function bounds(a,b,c,box){box.min.copy(a).min(b).min(c);box.max.copy(a).max(b).max(c)}
 function visit(box,fn){
  for(let x=Math.floor(box.min.x/8);x<=Math.floor(box.max.x/8);x++)
   for(let y=Math.floor(box.min.y/8);y<=Math.floor(box.max.y/8);y++)
    for(let z=Math.floor(box.min.z/8);z<=Math.floor(box.max.z/8);z++)fn(x+y*4096+z*16777216);
 }
 for(let i=0;i<idx2.length;i+=3) {
   const a=clothPts[idx2[i]],b=clothPts[idx2[i+1]],c=clothPts[idx2[i+2]];
   bounds(a,b,c,box);if(!center.intersectsBox(box))continue;
   const tri={bounds:box.clone(),d:a,e:b,f:c,k:idx2[i],last:-1};
   visit(box,k=>{if(!bins.has(k))bins.set(k,[]);bins.get(k).push(tri)});
 }
 let count=0,inds={},js={};
 function hit(a,b,c,d,e) {
   const len=a.distanceToSquared(b);if(len<1e-12)return false;
   ray.origin.copy(a);ray.direction.subVectors(b,a).normalize();
   return ray.intersectTriangle(c,d,e,false,tmp)&&tmp.distanceToSquared(a)<len;
 }
 for(let i=0;i<idx.length;i+=3){
   const id=idx[i];if(id>=end||(skipShoulder&&id>=26*20&&id<1170))continue;
   const a=p[id],b=p[idx[i+1]],c=p[idx[i+2]];bounds(a,b,c,box2);
   visit(box2,g=>{for(const tri of bins.get(g)||[]){
     if(tri.last===i||!box2.intersectsBox(tri.bounds))continue;
     tri.last=i;const {d,e,f,k}=tri;
     if(hit(a,b,d,e,f)||hit(b,c,d,e,f)||hit(c,a,d,e,f)||hit(d,e,a,b,c)||hit(e,f,a,b,c)||hit(f,d,a,b,c)){
       count++;let n=Math.floor((id-digits)/130);inds[n]=(inds[n]||0)+1;js[Math.floor(k/64)]=1;
     }
   }});
 }
 return [count,inds,Object.keys(js)]
}
let digits,end;
for(let frame=shot.start;frame<shot.end;frame++){
  
  const c=evaluate(shot,frame),t=frame-shot.start,[a,b]=c.actors;
  const K=perform(d1,t,{...a,character:'krishna',thread:true}),S=perform(d2,t,{...b,character:'shiva'});
  graspPose(K,a,c,t);graspPose(S,b,c,t);
  assert.deepEqual(K.report,[]);assert.deepEqual(S.report,[]);
  arms(hand,K);arms(arm2,S);cloth.begin();angavastram(cloth,S,design(S));cloth.end();
  const A=K.arms[0],m=mat(a),n=mat(b),grip=K.graspPoint.clone().applyMatrix4(m);
  // The black thread affects the right arm only. Locate the left index by its actual marker.
  const i0=K.B.NearDigit0_0.getWorldPosition(V());
  if(!digits){
   let best=Infinity;
   for(let i=0;i<hand.n/2;i+=2){
    const p=V();for(let j=0;j<10;j++)p.add(V().fromArray(hand.pos,(i+j)*3));
    const d=p.multiplyScalar(.1).distanceTo(i0);if(d<best){best=d;digits=i}
   }
   assert(best<.01);end=digits+650;
  }
  const hp=pairs(hand,m),cp=pairs(cloth,n),op=pairs(arm2,n);
  const drift=grip.distanceTo(cp[15*64+48]);
  const idx=hp.slice(digits,digits+130),th=hp.slice(digits+520,end);
  const d0=gap(idx,cp[15*64+45]),d1gap=gap(th,cp[15*64+51]);
  const [crossed,fingers,rows]=intersect(hand,hp,cloth,cp);
  const [other,idxs]=intersect(hand,hp,arm2,op);if(show&&other)console.log("otherarm",t,idxs);
  wardrobe(outfit1,K);wardrobe(outfit2,S);
  const [own,joints]=intersect(hand,hp,outfit1,pairs(outfit1,m),true);
  const [outfit,regions]=intersect(hand,hp,outfit2,pairs(outfit2,n));
  summary.otherCostume+=outfit;summary.ownForearmCostume+=own;
  if(show&&(own||outfit))console.log(t,'own',own,joints,'other',outfit,regions);
  if(show&&(t%5===0||crossed||other))console.log(t,d0.toFixed(3),d1gap.toFixed(3),drift.toFixed(3),crossed,fingers,rows.join(','),other);
  summary.frames++;summary.intersections+=crossed;summary.otherArm+=other;
  if(t>=42&&t<=80){
    summary.locked++;summary.maxAnchorDrift=Math.max(summary.maxAnchorDrift,drift);
    summary.indexGap=Math.max(summary.indexGap,d0);summary.thumbGap=Math.max(summary.thumbGap,d1gap);
  }
  summary.maxForearmError=Math.max(summary.maxForearmError,Math.abs(A.E.distanceTo(A.W)-88));
  summary.maxUpperArmError=Math.max(summary.maxUpperArmError,Math.abs(A.S.distanceTo(A.E)-99));
  summary.maxBendDegrees=Math.max(summary.maxBendDegrees,A.E.clone().sub(A.W).angleTo(Y.clone().applyQuaternion(A.handQ))/D);
  if(last){
    summary.maxRotationDegrees=Math.max(summary.maxRotationDegrees,last.handQ.angleTo(A.handQ)/D);
    summary.maxWristStep=Math.max(summary.maxWristStep,last.W.distanceTo(A.W));
  }last=A;
}
console.log(JSON.stringify(summary,null,2));
assert.equal(summary.frames,110);
assert.equal(summary.locked,39);
assert(summary.maxAnchorDrift<.001&&summary.thumbGap<.5&&summary.indexGap<.5);
assert(summary.maxUpperArmError<1e-6&&summary.maxForearmError<1e-6);
assert(summary.maxRotationDegrees<12&&summary.maxWristStep<13&&summary.maxBendDegrees<45);
assert.equal(summary.intersections+summary.otherArm+summary.ownForearmCostume+summary.otherCostume,0);
