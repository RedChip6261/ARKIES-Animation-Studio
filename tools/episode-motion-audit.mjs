import {writePose} from '../src/writing.js';
import {graspPose} from '../src/grasp.js';
// Inspect the E001 blocking file without rasterizing. Only actor-local tracks
// and stationary stone clearance are tested. Camera framing needs a render.
import {createDriver} from "../src/driver.js";
import {characterScale} from "../src/cast.js";
import {evaluate} from '../studio/project.js';
import {Weave} from "../src/weave.js";
import {perform} from "../src/performance.js";
import {arms} from "../src/arms.js";
import fs from 'node:fs';
const episode = JSON.parse(fs.readFileSync(process.argv[2] || 'projects/E001.json','utf8'));
const summary={target:episode.id,sampledFrames:0,actorPoses:0,wallArmMeshes:0,wallPenetration:0,
 unmeasured:[],largestAdjacentTranslation:0,largestAdjacentAngle:0,largestLengthError:0,clamps:0,issues:[]};
const rigs=new Map();
const report=(msg)=>{if(summary.issues.length<24)summary.issues.push(msg)};
for (const src of episode.cuts) {
 let last=[];
 for(let f=src.start;f<src.end;f++){
   const cut=evaluate(src,f);
   ++summary.sampledFrames;
   for(const [i,a] of cut.actors.entries()){
     const key=i+'-'+a.id;
     if(!rigs.has(key))rigs.set(key,createDriver());
     const [sx,sy,sz]=characterScale(a.id);
     const t=Math.max(0,f-cut.start+(cut.offset||0)+(a.offset||0));
     const opts={...a,character:a.id,thread:a.id==="krishna",stoneX:50/sx,stoneY:410/sy,stoneZ:180/sz};
     const k=perform(rigs.get(key),t,opts);++summary.actorPoses;
     writePose(k,a,cut);if(cut.grasp)graspPose(k,a,cut,f-cut.start+(cut.offset||0));
     if(k.report.length){summary.clamps++;report({frame:f,id:a.id,detail:k.report})}
     if(['stone','stoneOne','wipe','withdraw'].includes(a.motion)&&a.yaw===180&&a.z===0){
       const m=rigs.get(key);m.mesh??=new Weave("wall");arms(m.mesh,k);++summary.wallArmMeshes;
       for(let j=0;j<m.mesh.n;j++)summary.wallPenetration=Math.max(summary.wallPenetration,m.mesh.pos[3*j+2]*sz-180);
     }
     const prev=last[i];
     for(let j=0;j<2;j++){
       const a=k.arms[j],l=k.legs[j];
       summary.largestLengthError=Math.max(summary.largestLengthError,...[a.S.distanceTo(a.E)-99,a.E.distanceTo(a.W)-88,l.p.distanceTo(l.knee)-142,l.knee.distanceTo(l.foot)-136].map(Math.abs));
       if(prev){
         const A=prev.arms[j],L=prev.legs[j];
         for(const [p,q] of [[a.S,A.S],[a.E,A.E],[a.W,A.W],[l.knee,L.knee],[l.foot,L.foot]]){
           summary.largestAdjacentTranslation=Math.max(summary.largestAdjacentTranslation,p.distanceTo(q));
         }
         for(const [p,q] of [[a.U,A.U],[a.L,A.L],[a.handQ,A.handQ],[l.A,L.A],[l.K,L.K],[k.headQ,prev.headQ]]){
           const angle=p.angleTo(q)*180/Math.PI;
           summary.largestAdjacentAngle=Math.max(summary.largestAdjacentAngle,angle);
           if(angle>45)report({frame:f,detail:"angle exceeds 45 degrees",angle});
         }
       }
     }
     last[i]=k;
   }
 }
}
summary.valid=summary.sampledFrames===episode.frames&&summary.clamps===0&&summary.largestLengthError<.001&&summary.largestAdjacentAngle<45&&summary.wallPenetration<.10;
summary.scope="Pose-only local transforms, no camera, no expression, no dialogue. Deltas exclude cut boundaries. Arm-wall evaluation uses the static z = -180 courtyard stone.";
fs.mkdirSync("qa",{recursive:true});fs.writeFileSync("qa/E001-motion.json",JSON.stringify(summary,null,2));console.log(summary);
if(!summary.valid)process.exitCode=1;
