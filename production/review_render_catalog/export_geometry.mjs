import fs from 'node:fs';
import {buildAnatomy} from './anatomy_catalog.mjs';
const rows=JSON.parse(fs.readFileSync('production/review_render_catalog/profiles.json'));let manifest=[]
for(const p of rows){let m=buildAnatomy(p.anatomy),pts=m.positions, n=pts.length/3;
 const file='../native_drafts/'+p.id+'.f32';fs.writeFileSync(file,Buffer.from(pts.buffer));manifest.push({...p,positionsFile:p.id+'.f32',sourceHash:m.hash,bounds:m.bounds,vertices:n,headStart:m.headStart,hairStart:m.hairStart,hairEnd:m.hairEnd,clothStart:m.clothStart,organMarks:m.organMarks,clothMarks:m.clothMarks});}
fs.writeFileSync('../native_drafts/manifest.json',JSON.stringify(manifest,null,2));
console.log('Native Three.js actual meshes',manifest.length,'unique geometry',new Set(manifest.map(x=>x.sourceHash)).size,manifest.every(x=>x.organMarks&&x.clothMarks));
