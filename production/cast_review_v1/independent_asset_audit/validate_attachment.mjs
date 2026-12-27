import fs from 'node:fs';
const source=fs.readFileSync(new URL('./anatomy_recovery_WIP.mjs',import.meta.url),'utf8');
const adapter=`class Attribute{constructor(array,itemSize){this.array=array;this.itemSize=itemSize}} class Geometry{setAttribute(k,a){this.attributes={[k]:a}} computeVertexNormals(){} computeBoundingBox(){const a=this.attributes.position.array,mn=[Infinity,Infinity,Infinity],mx=[-Infinity,-Infinity,-Infinity];for(let i=0;i<a.length;i+=3)for(let j=0;j<3;j++){mn[j]=Math.min(mn[j],a[i+j]);mx[j]=Math.max(mx[j],a[i+j]);}this.boundingBox={min:{x:mn[0],y:mn[1],z:mn[2]},max:{x:mx[0],y:mx[1],z:mx[2]}};}}const T={BufferGeometry:Geometry,Float32BufferAttribute:Attribute};`;
fs.writeFileSync(new URL('./recovery_instrumented.mjs',import.meta.url),source.replace("import * as T from '../../../vendor/three.module.min.js';",adapter));
const {buildAnatomy,geometryHash}=await import('./recovery_instrumented.mjs');
const profiles=JSON.parse(fs.readFileSync(new URL('./anatomy.json',import.meta.url),'utf8')).identities;
function range(a,lo,hi){let min=Infinity,max=-Infinity;for(let i=lo+1;i<hi;i+=3){min=Math.min(min,a[i]);max=Math.max(max,a[i])}return [min,max]}
let rows=[];
for(const p of profiles){
 if(p.id==='chinni'){try{buildAnatomy({...p.anatomy,castId:p.id});throw Error('unexpected')}catch(e){rows.push({id:p.id,status:'separate creature gate',error:String(e)})}continue}
 const m=buildAnatomy({...p.anatomy,castId:p.id}),head=range(m.positions,m.headStart,m.hairStart),hair=range(m.positions,m.hairStart,m.hairEnd);
 rows.push({id:p.id,headY:head,hairY:hair,hairOverlapsHead:hair[0]<head[1]&&hair[1]>head[0],wardrobeVertices:(m.positions.length-m.clothStart)/3,wardrobeHash:geometryHash(m.positions.slice(m.clothStart)),wholeModelHash:m.hash,rawVertexCount:m.vertices});
}
if(!rows.filter(r=>r.hairOverlapsHead!==undefined).every(r=>r.hairOverlapsHead))throw Error('hair still detached');
fs.writeFileSync(new URL('./RECOVERED_BLOCKOUT_AUDIT.json',import.meta.url),JSON.stringify({status:'native blockout attachment only; visual/anatomical/rig gates remain RED; no hero source touched',rows},null,2));
console.log(rows.map(r=>[r.id,r.hairOverlapsHead,r.wardrobeVertices,r.wardrobeHash]))
