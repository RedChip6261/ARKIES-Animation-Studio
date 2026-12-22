import {createDriver} from '../src/driver.js';
import {V,Q,Weave,rot} from '../src/weave.js';
import {MOTIONS,EXPRESSIONS,HANDS,VISEMES,teluguVisemes,speechAt,perform} from '../src/performance.js';
import {arms} from '../src/arms.js';
import {portrait} from '../src/portrait.js';
import {wardrobe} from '../src/costume.js';
import {writeFileSync,mkdirSync} from 'node:fs';
import assert from 'node:assert/strict';
const d=createDriver(), armMesh=new Weave('Arms'),cloth=new Weave('Wardrobe'),hair=new Weave('Head'),face=new Weave('Face');
let all={},poses=0,samples=0,margins=[],failures=[];
for(const id of MOTIONS){
 const metrics=all[id]={};let prev=null;
 function peak(key,value,frame,which=''){
  if(!Number.isFinite(value))throw Error(id+' '+key+' '+frame+' is not finite');
  if(!metrics[key]||value>metrics[key].value)metrics[key]={value,frame,which}
 }
 const count=id==='sunforge'?604:id==='combo'?263:152;
 for(let i=0;i<count;i++){
   const k=perform(d,i,{motion:id});
   ++poses;
   if(k.report.length){metrics.clamps=(metrics.clamps||0)+1;metrics.clampExample=k.report}
   for(let j=0;j<2;j++){
     const a=k.arms[j],l=k.legs[j];
     const lengths=[a.S.distanceTo(a.E)-99,a.E.distanceTo(a.W)-88,l.p.distanceTo(l.knee)-142,l.knee.distanceTo(l.foot)-136];
     peak('lengthError',Math.max(...lengths.map(Math.abs)),i);
     if(prev){
       const A=prev.arms[j],L=prev.legs[j];
       for(const id of ['E','W'])peak('delta',a[id].distanceTo(A[id]),i,id+j);
       for(const id of ['knee','foot'])peak('delta',l[id].distanceTo(L[id]),i,id+j);
       for(const id of ['U','L','handQ'])peak('angular',a[id].angleTo(A[id])*180/Math.PI,i,id+j);
       for(const id of ['K','A','toe'])peak('angular',l[id].angleTo(L[id])*180/Math.PI,i,id+j);
       if(Math.abs(l.foot.y-21.99)<.001&&Math.abs(L.foot.y-21.99)<.001){
         peak('adjacentPlant',Math.hypot(l.foot.x-L.foot.x,l.foot.z+k.z-L.foot.z-prev.z),i,j)
       }
     }
     if(i>=60&&(id==='stone'||id==='stoneOne'&&j)){
       peak('contact',a.palm.distanceTo(V(50*a.side,410,180)),i,j);
       peak('normal',a.palmNormal.distanceTo(V(0,0,1)),i,j)
     }
   }
   if(i%24===0||i===count-1){
     ++samples;
     portrait(hair,face,k);arms(armMesh,k);wardrobe(cloth,k);
     for(let j=0;j<cloth.n;j++)peak('floorPenetration',Math.max(0,-cloth.pos[3*j+1]),i);
     if(id==='stone'||id==='stoneOne'||id==='wipe'||id==='withdraw'){
       for(let j=0;j<armMesh.n;j++)peak('wallPenetration',Math.max(0,armMesh.pos[3*j+2]-180),i,j);
     }
     for(const g of [armMesh,cloth,hair,face])assert(g.pos.subarray(0,3*g.n).every(Number.isFinite));
     assert(Object.keys(k.B).length===47);
   }
   prev=k;
 }
 const info=key=>metrics[key]?metrics[key].value.toFixed(3)+'/'+metrics[key].frame+'/'+metrics[key].which:'-';
 console.log(id,info('angular'),info('delta'),info('floorPenetration'),info('wallPenetration'),info('adjacentPlant'),metrics.clamps||0,metrics.clampExample?.join(',')||'');
 if(metrics.lengthError.value>1e-5||metrics.contact?.value>.01||metrics.normal?.value>.01||metrics.adjacentPlant?.value>.01||metrics.angular.value>45||metrics.floorPenetration.value>1||metrics.wallPenetration?.value>.1)failures.push(id);
}
const cues=teluguVisemes('నీ వంతు వచ్చాక భయపడకు మామా. నేను ఇక్కడే ఉంటా.',5.667);
assert(cues.length>12&&cues.some(c=>c.viseme==='M'));
for(let i=0;i<EXPRESSIONS.length;i++){
 const k=perform(d,i,{motion:'idle',expression:EXPRESSIONS[i],hand:HANDS[i%HANDS.length],...speechAt(cues,i*.33)});
 portrait(hair,face,k);arms(armMesh,k);
 assert(face.pos.subarray(0,face.n*3).every(Number.isFinite));
}
for(let i=0;i<VISEMES.length;i++){
 const k=perform(d,i,{motion:'talk',viseme:VISEMES[i],mouth:1});
 portrait(hair,face,k);assert(face.pos.subarray(0,face.n*3).every(Number.isFinite))
}
for(let i=0;i<=24;i++){
 const k=perform(d,i,{motion:'talk',fromMotion:'idle',fromFrame:i,blend:i/24,ik:{Near:[72,383,114]}});
 assert(k.arms[0].W.distanceTo(V(72,383,114))<1e-4);
}
mkdirSync('qa',{recursive:true});
writeFileSync('qa/performance.json',JSON.stringify({poses,samples,limits:'Each motion 48 Hz at local clock. Arm and leg lengths and rotations excluding fingers. Floor and arm versus wall on sampled meshes only. Plant means both consecutive ankle heights within .001 of 21.99.',all,failures},null,2));
console.log({poses,samples,failures});
if(failures.length)process.exitCode=1;
