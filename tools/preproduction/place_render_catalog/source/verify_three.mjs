import fs from 'node:fs';import path from 'node:path';import * as THREE from '../vendor/three.module.min.js';
const folder=process.argv[2];let rows=[];
for(const file of fs.readdirSync(folder).filter(x=>x.endsWith('.json')).sort()){
 const model=JSON.parse(fs.readFileSync(path.join(folder,file),'utf8'));let verts=0,faces=0;let bounds=new THREE.Box3(),pass=true;
 for(const m of model.meshes){
  const g=new THREE.BufferGeometry();const a=new Float32Array(m.vertices_mm.map(q=>q/1000));
  g.setAttribute('position',new THREE.BufferAttribute(a,3));g.setIndex(m.indices);g.computeVertexNormals();g.computeBoundingBox();g.computeBoundingSphere();
  if(!a.every(Number.isFinite)||!g.attributes.normal.array.every(Number.isFinite)||m.indices.some(i=>!Number.isInteger(i)||i<0||i>=a.length/3))pass=false;
  verts+=g.attributes.position.count;faces+=g.index.count/3;bounds.union(g.boundingBox);g.dispose()
 }
 let size=new THREE.Vector3();bounds.getSize(size);if(!model.occurrence||verts<10||faces<10||size.x<10||size.y<7||size.z<.2)pass=false;
 rows.push({id:model.occurrence,verts,triangles:faces,bounds:[size.x,size.y,size.z].map(x=>Math.round(x*1000)/1000),pass})
}
console.log(JSON.stringify({three_revision:THREE.REVISION,scenes:rows.length,passed:rows.filter(x=>x.pass).length,rows},null,2));
if(rows.some(x=>!x.pass))process.exitCode=1;
