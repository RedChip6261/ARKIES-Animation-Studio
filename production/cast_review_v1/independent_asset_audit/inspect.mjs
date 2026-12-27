import fs from 'node:fs';
const source=fs.readFileSync(new URL('./anatomy_original.mjs',import.meta.url),'utf8');
// Reuse exact procedural positions, not an alternate geometry generator.
// Only instrument stage boundaries, while a small BufferGeometry adapter provides the exact
// bounding-box and typed-array API without downloading/replacing the source algorithm.
const adapter=`
class Attribute { constructor(array,itemSize){this.array=array;this.itemSize=itemSize;} }
class Geometry {
 setAttribute(k,a){this.attributes={[k]:a};}
 computeVertexNormals(){}
 computeBoundingBox(){const a=this.attributes.position.array,mn=[Infinity,Infinity,Infinity],mx=[-Infinity,-Infinity,-Infinity];for(let i=0;i<a.length;i+=3)for(let j=0;j<3;j++){mn[j]=Math.min(mn[j],a[i+j]);mx[j]=Math.max(mx[j],a[i+j]);}
 this.boundingBox={min:{x:mn[0],y:mn[1],z:mn[2]},max:{x:mx[0],y:mx[1],z:mx[2]}};}
}
const T={BufferGeometry:Geometry,Float32BufferAttribute:Attribute};
`;
const annotated=source.replace("import * as T from '../vendor/three.module.min.js';",adapter)
 .replace('const headStart = pos.length;', 'const headStart = pos.length;')
 .replace('hair(pos, profile);\n  cloth(pos, profile);','const hairStart=pos.length; hair(pos, profile); const clothStart=pos.length; cloth(pos, profile);')
 .replace('return {geometry, positions: flat, vertices:', 'return {headStart,hairStart,clothStart, geometry, positions: flat, vertices:');
fs.writeFileSync(new URL('./instrumented_native_positions.mjs',import.meta.url),annotated);
const {buildAnatomy}=await import('./instrumented_native_positions.mjs');
const profiles=JSON.parse(fs.readFileSync(new URL('./anatomy.json',import.meta.url),'utf8')).identities;
function bounds(a,lo=0,hi=a.length){
 let min=[Infinity,Infinity,Infinity],max=[-Infinity,-Infinity,-Infinity];
 for(let i=lo;i<hi;i+=3)for(let j=0;j<3;j++){min[j]=Math.min(min[j],a[i+j]);max[j]=Math.max(max[j],a[i+j]);}
 return {min,max};
}
let results=[];
for(const p of profiles){
 const m=buildAnatomy(p.anatomy), v=m.positions;
 const head=bounds(v,m.headStart,m.hairStart),hair=bounds(v,m.hairStart,m.clothStart),cloth=bounds(v,m.clothStart,v.length);
 results.push({id:p.id,sourceHeight:p.designHeightM,actualHash:m.hash,rawVertexCount:m.vertices,head,hair,cloth,hairToHeadGapMetres:head.min[1]-hair.max[1],hairAboveFootMetres:hair.max[1],hairOnHead:hair.max[1]>=head.min[1],actualWardrobeIgnored:true});
 // Preserve exact raw position sample for key candidates, not a production model.
 if(['tata','ila','karthik'].includes(p.id)){fs.writeFileSync(new URL('./'+p.id+'_blockout_positions.json',import.meta.url),JSON.stringify({status:'unapproved exact raw blockout, no rig or surface validity',id:p.id,positions:[...v],headStart:m.headStart,hairStart:m.hairStart,clothStart:m.clothStart}));}
}
fs.writeFileSync(new URL('./MEASURED_NATIVE_BLOCKOUT_AUDIT.json',import.meta.url),JSON.stringify({source:'src/anatomy.js exact procedural vertex positions instrumented; no new meshes substituted',anatomy:'production/cast/anatomy.json',count:results.length,results},null,2));
for(const r of results)console.log(r.id,r.rawVertexCount,'hairheadgap',r.hairToHeadGapMetres.toFixed(3),r.hairOnHead);
