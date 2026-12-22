// Named editorial matches on either side of hard cuts. A cut may intentionally
// change position, so this supplements the within-shot audit only at known joins.
import fs from 'node:fs';
import {createDriver} from '../src/driver.js';
import {perform} from '../src/performance.js';
import {characterScale} from '../src/cast.js';
import {evaluate} from '../studio/project.js';
const base=JSON.parse(fs.readFileSync(process.argv[2]||'projects/E001.json','utf8'));
const d=createDriver(), pairs=[];
function world(f,id,point){
 const src=base.cuts.find(c=>f>=c.start&&f<c.end);
 const cut=evaluate(src,f),a=cut.actors.find(c=>c.id===id);
 if(!a)throw Error('Missing '+id+' at frame '+f);
 const [sx,sy,sz]=characterScale(id),yaw=a.yaw*Math.PI/180;
 const k=perform(d,Math.max(0,f-src.start+(cut.offset||0)+(a.offset||0)),{...a,character:id,thread:id==='krishna',stoneX:50/sx,stoneY:410/sy,stoneZ:180/sz});
 const p=point==='wrist'?k.arms[1].W.toArray():[0,0,0];
 const x=p[0]*sx,z=(p[2]+(a.root===false?0:k.z))*sz;
 return [a.x+x*Math.cos(yaw)+z*Math.sin(yaw),(a.y||0)+p[1]*sy,a.z+z*Math.cos(yaw)-x*Math.sin(yaw)];
}
function pair(from,to,ids,point='anchor',limit=4){
 for(const id of ids){
  const before=world(from,id,point),after=world(to,id,point);
  const distance=Math.hypot(...before.map((p,i)=>p-after[i]));
  pairs.push({from,to,id,point,before,after,distance,limit,pass:distance<=limit});
 }
}
pair(4711,4712,['krishna','shiva']);
pair(5499,5500,['shiva'],'wrist',.5);
pair(6329,6330,['krishna','shiva']);
pair(6473,6474,['krishna']);
pair(6473,6810,['shiva']);
pair(6535,6536,['krishna']);
pair(6639,6640,['krishna']);
pair(6809,6810,['krishna']);
pair(7041,7042,['krishna']);
const report={timebase:48,scope:'Selected matching world anchors and one planted wrist. Excludes posture, gaze, footsteps, off-camera acting and lens continuity.',pairs,pass:pairs.every(r=>r.pass)};
if(process.argv[3])fs.writeFileSync(process.argv[3],JSON.stringify(report,null,2)+'\n');
for(const m of pairs)console.log(m.id,m.from,m.to,m.point,m.distance.toFixed(4),m.pass?'pass':'review');
if(!report.pass)process.exitCode=1;
