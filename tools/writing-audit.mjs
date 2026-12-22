// Inspect every authored 48 Hz sample of E001's writing insert in Node.
import assert from 'node:assert/strict';
import {T,V} from '../src/weave.js';
import {base,evaluate} from '../studio/project.js';
import {company} from '../src/company.js';
import {createPen} from '../src/writing.js';
const e=base('E001'),shot=e.cuts.find(c=>c.start===1799),stage=company(null),world=new T.Scene();
const show=createPen(world),pen=world.getObjectByName('Roll call • reed pen');
const result={frames:0,contactFrames:0,tipError:0,anchorError:0,handBoneError:0,
  lengthError:0,closestHandToInk:Infinity,maxWristBendDeg:0,largestWristStepDeg:0,
  minShaftClearance:Array(5).fill(Infinity),maxShaftClearance:Array(5).fill(-Infinity)};
let prior=null;
const axis=V(),p=V(),q=V(),edge=V(),v=V();
// Project finger triangles to the plane orthogonal to the reed. A disjoint
// triangle's closest point to the axis lies on its projected boundary.
function checkPads(mesh,actor){
 const pos=mesh.geometry.attributes.position,idx=mesh.geometry.index.array;
 const tip=pen.position, radius=1.75*pen.scale.x;
 const d=axis.set(0,1,0).applyQuaternion(pen.quaternion);
 const per=10*12*6, first=idx.length-5*per;
 const project=(point,i)=>{
  point.fromBufferAttribute(pos,idx[i]).applyMatrix4(actor.object.matrixWorld).sub(tip);
  return point.addScaledVector(d,-point.dot(d));
 };
 for(let j=0;j<5;j++){
  let least=Infinity;
  for(let i=first+j*per;i<first+(j+1)*per;i+=3){
   let pos=false, neg=false;
   for(let l=0;l<3;l++){
    project(p,i+l);project(q,i+(l+1)%3);
    const sign=v.crossVectors(p,q).dot(d);
    pos||=sign>0;neg||=sign<0;
    const a=edge.subVectors(q,p),t=Math.min(1,Math.max(0,-p.dot(a)/Math.max(1e-16,a.lengthSq())));
    least=Math.min(least,p.addScaledVector(a,t).length()-radius);
   }
   assert(pos&&neg,'Reed axis crossed a finger');
  }
  assert(least>=-1e-4,'Finger crossed shaft');
  if([0,1,4].includes(j))assert(least<.025,'Lost tripod grip');
  result.minShaftClearance[j]=Math.min(result.minShaftClearance[j],least);
  result.maxShaftClearance[j]=Math.max(result.maxShaftClearance[j],least);
 }
}
for(let f=shot.start;f<shot.end;f++){
 const c=evaluate(shot,f), sample=stage.draw(e,f),actor=stage.active[0];
 assert.deepEqual(sample.warnings,[]);show(stage.active,c);assert(pen.visible);
 const {k,map}=actor,arm=k.arms[1],mesh=actor.object.children.find(o=>o.isMesh&&o.renderOrder===2&&o.name.endsWith('arms'));
 const tip=pen.localToWorld(V()), grip=pen.localToWorld(V(0,23,0));
 const error=tip.distanceTo(k.writing.target);
 result.tipError=Math.max(result.tipError,error);
 result.anchorError=Math.max(result.anchorError,grip.distanceTo(map(arm.weapon)));
 result.handBoneError=Math.max(result.handBoneError,map(k.B.FarHand.getWorldPosition(V())).distanceTo(map(arm.W)));
 result.lengthError=Math.max(result.lengthError,Math.abs(arm.S.distanceTo(arm.E)-99),Math.abs(arm.E.distanceTo(arm.W)-88));
 result.maxWristBendDeg=Math.max(result.maxWristBendDeg,V(0,1,0).applyQuaternion(arm.handQ)
    .angleTo(V(0,1,0).applyQuaternion(arm.L))*180/Math.PI);
 if(prior)result.largestWristStepDeg=Math.max(result.largestWristStepDeg,arm.handQ.angleTo(prior)*180/Math.PI);
 prior=arm.handQ.clone();
 const pos=mesh.geometry.attributes.position;
 for(let i=0;i<pos.count;i++){
  v.fromBufferAttribute(pos,i).applyMatrix4(actor.object.matrixWorld);
  if(v.x>=263&&v.x<=557&&v.z>=-317&&v.z<=-123)result.closestHandToInk=Math.min(result.closestHandToInk,v.y-331);
 }
 checkPads(mesh,actor);
 if(f>=1824&&f<=1856){
  assert(tip.distanceTo(V(436+54*c.dash,331,-191.25))<1e-6);result.contactFrames++;
 }else assert(tip.y>331);
 result.frames++;
}
show([],{});assert(world.children.every(mesh=>!mesh.visible));
assert.equal(result.frames,81);assert.equal(result.contactFrames,33);
assert(result.lengthError<1e-6&&result.handBoneError<1e-6&&result.anchorError<1e-6&&result.tipError<1e-6);
assert(result.closestHandToInk>0&&result.maxWristBendDeg<35&&result.largestWristStepDeg<3);
console.log(JSON.stringify(result,null,2));
