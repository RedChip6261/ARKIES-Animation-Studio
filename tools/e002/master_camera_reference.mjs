// Exact baseline camera evaluation, same 48 Hz source clock and actor evaluator
// as tools/blender/shot.mjs, without writing redundant mesh point caches.
import fs from 'node:fs';
import path from 'node:path';
import {pathToFileURL} from 'node:url';
const [root,cutNo,startText,endText,out]=process.argv.slice(2);
if(!root||!out)throw Error('usage ROOT CUT START24 END24 camera.json');
const src=p=>import(pathToFileURL(path.resolve(root,p))).then(x=>x);
const {company}=await src('src/company.js');
const {getEpisode,validate}=await src('studio/project.js');
const {rot}=await src('src/weave.js');
const p=JSON.parse(fs.readFileSync(path.join(root,'projects/E002_staging_review.json'),'utf8'));
const e=getEpisode(validate(p),'E002'); const stage=company(null),unit=.003,up=rot(90);
const cut=e.cuts[Number(cutNo)-1],start=Number(startText),end=Number(endText);
if(start*2<cut.start||end>Math.ceil(cut.end/2)||end<=start)throw Error('bad camera range');
const rows=[];
for(let f=start;f<end;f++){
 stage.draw(e,f*2,{width:1080,height:1920});const c=stage.view;
 rows.push([f-start+1,c.position.x*unit,-c.position.z*unit,c.position.y*unit,...c.quaternion.clone().premultiply(up).toArray(),c.fov]);
}
if(!rows.flat().every(Number.isFinite))throw Error('non-finite camera');
fs.writeFileSync(out,JSON.stringify(rows,null,2)+'\n');
