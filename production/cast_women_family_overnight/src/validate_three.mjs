import fs from 'node:fs';
import * as THREE from '../work/vendor/three.module.min.js';
const file=process.argv[2],raw=fs.readFileSync(file),dv=new DataView(raw.buffer,raw.byteOffset,raw.byteLength);
if(dv.getUint32(0,true)!==0x46546c67||dv.getUint32(4,true)!==2)throw Error('GLB');
const len=dv.getUint32(12,true),m=JSON.parse(raw.subarray(20,20+len).toString());
const offset=20+len+8,bin=raw.subarray(offset),a=m.accessors;
function get(idx,type){const q=m.bufferViews[a[idx].bufferView];const b=Buffer.from(bin.subarray(q.byteOffset,q.byteOffset+q.byteLength));return new type(b.buffer.slice(b.byteOffset,b.byteOffset+b.byteLength))}
const p=get(0,Float32Array),c=get(1,Float32Array),ix=get(2,Uint32Array),g=new THREE.BufferGeometry();
if(!p.every(Number.isFinite)||!c.every(Number.isFinite)||!ix.every(i=>i<p.length/3))throw Error('invalid geometry');
g.setAttribute('position',new THREE.BufferAttribute(p,3));g.setAttribute('color',new THREE.BufferAttribute(c,3));g.setIndex(new THREE.BufferAttribute(ix,1));g.computeVertexNormals();g.computeBoundingBox();g.computeBoundingSphere();
console.log(JSON.stringify({file,three_revision:THREE.REVISION,vertices:p.length/3,triangles:ix.length/3,finite_normals:g.attributes.normal.array.every(Number.isFinite),bounds:[g.boundingBox.min.toArray(),g.boundingBox.max.toArray()],sphere_radius:g.boundingSphere.radius,source:'actual GLB mapped into Three.js BufferGeometry'}));
