// Export diagnostic independent geometry; not a skinned rig or approved asset.
// Usage: node tools/codezero_cast_export.mjs /tmp/cast-meshes.json
import fs from 'node:fs';
import {buildAnatomy} from '../src/anatomy.js';
const input=JSON.parse(fs.readFileSync(new URL('../production/cast/anatomy.json',import.meta.url),'utf8'));
const ids=new Set(['shiva','tata','lakshmi']);
const out=input.identities.filter(i=>ids.has(i.id)).map(i=>{
  const b=buildAnatomy(i.anatomy);
  return {id:i.id,name:i.name,color:i.color,positions:Array.from(b.positions),normals:Array.from(b.geometry.attributes.normal.array),regions:b.regions,bounds:b.bounds,joints:b.rig,hash:b.hash};
});
if(out.length!==3)throw Error('Missing diagnostic cast members');
fs.writeFileSync(process.argv[2]??'cast-meshes.json',JSON.stringify(out));
console.log(out.map(m=>({id:m.id,hash:m.hash,jointMarkers:m.joints.length})));
