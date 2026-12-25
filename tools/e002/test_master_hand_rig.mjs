import assert from 'node:assert/strict';
import {createDriver} from '../../src/driver.js';
import {episode2State} from '../../src/episode2.js';
import {perform} from '../../src/performance.js';
import {characterScale} from '../../src/cast.js';
import {V,T,rot} from '../../src/weave.js';
import {INTERACTIONS,solveDigit,flexAngles,FINGER_LENGTH} from '../../src/handInteraction.js';
const driver=createDriver();let active=0,full=0,maxPalm=0,ankleWarnings=0,stancePairs=0,maxStanceDrift=0,last=null;
const matrix=a=>new T.Matrix4().compose(V(a.x,0,a.z),rot(0,a.yaw,0),V(...characterScale(a.id)));
for(let f=0;f<7200;f+=2){
 const st=episode2State(f), lk=st.actors[1],actor=perform(driver,f,{...lk,character:lk.id}),m=matrix(lk);
 if(actor.report.length)ankleWarnings+=actor.report.length;
 for(const a of st.actors){const k=perform(driver,f,{...a,character:a.id});for(const arm of k.arms){const hit=a.contact[arm.n];if(hit){active++;if(hit.weight>.999999){full++;maxPalm=Math.max(maxPalm,arm.palm.distanceTo(V(...hit.point)));}}}}
 // Evaluate ground contacts during explicit authored walk windows. Ignore
 // nearby swing-lift samples and path ends; measure actual world ankle drift.
 const feet=actor.legs.map(x=>x.foot.clone().applyMatrix4(m));
 const local=actor.legs.map(x=>x.foot.y);if(last&&lk.motion==='walk'&&last.motion==='walk')for(let j=0;j<2;j++)if(Math.abs(local[j]-21.99)<.0001&&Math.abs(last.local[j]-21.99)<.0001){stancePairs++;maxStanceDrift=Math.max(maxStanceDrift,feet[j].distanceTo(last.feet[j]));}
 last={feet,local,motion:lk.motion};
}
for(const [name,p] of Object.entries(INTERACTIONS))for(let j=0;j<5;j++){
 const r=solveDigit(j,1,j===4?p.oppose:p.curl[j],p.spread,rot(),V(),null);assert.equal(r.curve.length,5);assert(r.curve.flat().every(Number.isFinite));
 if(j<4){let len=0;for(let i=1;i<5;i++)len+=V(...r.curve[i]).distanceTo(V(...r.curve[i-1]));assert(Math.abs(len-FINGER_LENGTH[j])<1e-8);const a=flexAngles(p.curl[j],j);assert(a[0]<=83&&a[1]-a[0]<=108&&a[2]-a[1]<=75);}
}
assert.equal(ankleWarnings,0);assert(maxPalm<.05);
console.log(JSON.stringify({activeContactArms:active,fullWeightContacts:full,maxFullWeightLocalPalmResidualUnits:maxPalm,ankleWarnings,groundedAdjacentStanceSamples:stancePairs,maxWorldStanceDriftUnits:maxStanceDrift,scope:'source proxy anchor and joint arc only; cannot certify actual retargeted mesh collisions or artistic quality'},null,2));
