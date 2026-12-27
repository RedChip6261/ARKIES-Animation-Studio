import * as THREE from './vendor/three.module.min.js';
import fs from 'node:fs';
const data = JSON.parse(fs.readFileSync('inventory.json','utf8'));
let rows=0,tris=0;const results=[];
for (const e of data){
 const payload=JSON.parse(fs.readFileSync('renders/'+e.id+'.mesh.json','utf8')),group=new THREE.Group();
 for (const row of payload){
  let g=new THREE.BufferGeometry();
  g.setAttribute('position',new THREE.Float32BufferAttribute(row.vertices.flatMap(v=>[v[0],v[2],-v[1]]),3));
  if(row.uv)g.setAttribute('uv',new THREE.Float32BufferAttribute(row.uv.flat(),2));
  if(row.vertex_colors)g.setAttribute('color',new THREE.Float32BufferAttribute(row.vertex_colors.flat(),3));
  if(row.texture && !fs.existsSync('renders/'+row.texture))throw Error('missing texture '+e.id);
  const mats=row.colors.map(c=>new THREE.MeshStandardMaterial({color:new THREE.Color(c[0],c[1],c[2]),vertexColors:!!row.vertex_colors,side:THREE.DoubleSide}));
  const idx=[];for(let k=0;k<mats.length;k++){let st=idx.length;for(let i=0;i<row.indices.length;i++)if((row.face_material[i]||0)===k)idx.push(...row.indices[i]);g.addGroup(st,idx.length-st,k);}
  if(idx.length!==row.indices.length*3)throw Error('missing triangle '+e.id);
  g.setIndex(idx);g.computeVertexNormals();g.computeBoundingBox();g.computeBoundingSphere();
  if(!Number.isFinite(g.boundingSphere.radius))throw Error('invalid sphere '+e.id);
  group.add(new THREE.Mesh(g,mats));rows++;tris+=idx.length/3;
 }
 group.updateMatrixWorld(true);const bb=new THREE.Box3().setFromObject(group),size=bb.getSize(new THREE.Vector3());
 if(!Number.isFinite(size.length())||size.length()<=0||size.length()>3)throw Error('bad bounding volume '+e.id);
 results.push({id:e.id,sections:group.children.length,normalized_size:size.toArray()});
}
if(data.length!==67)throw Error("unexpected count "+data.length);
console.log(JSON.stringify({Three_revision:THREE.REVISION,assets:data.length,sections:rows,triangles:tris,result:"PASS",limitations:"Three.js actual BufferGeometry/material construction, index coverage and finite bounds in Node; WebGL rendering / physical Android not tested",results},null,2));
