/* Actual Three.js r180 GLB scene and PerspectiveCamera projection; pass real
   Three.js world/screen coordinates to deterministic C++ raster. No WebGL. */
import fs from 'node:fs';
import * as THREE from '../work/vendor/three.module.min.js';
const role=process.argv[2],cfg=JSON.parse(fs.readFileSync(process.argv[3])),out=process.argv[4];
const file=role+'.glb',raw=fs.readFileSync('output/'+role+'/'+file),dv=new DataView(raw.buffer,raw.byteOffset,raw.byteLength);
if(dv.getUint32(0,true)!==0x46546c67||dv.getUint32(4,true)!==2)throw Error('GLB');
const len=dv.getUint32(12,true),m=JSON.parse(raw.subarray(20,20+len).toString()),offset=20+len+8,bin=raw.subarray(offset);
function get(i,type){const q=m.bufferViews[m.accessors[i].bufferView];const b=bin.subarray(q.byteOffset,q.byteOffset+q.byteLength);return new type(b.buffer.slice(b.byteOffset,b.byteOffset+b.byteLength))}
const p=get(0,Float32Array),c=get(1,Float32Array),ix=get(2,Uint32Array);
const geo=new THREE.BufferGeometry();geo.setAttribute('position',new THREE.BufferAttribute(p,3));geo.setAttribute('color',new THREE.BufferAttribute(c,3));geo.setIndex(new THREE.BufferAttribute(ix,1));geo.computeVertexNormals();const mesh=new THREE.Mesh(geo,new THREE.MeshToonMaterial({vertexColors:true,side:THREE.DoubleSide}));mesh.rotation.x=Math.PI/2;const scene=new THREE.Scene();scene.add(mesh);scene.updateMatrixWorld(true);
const wp=new Float32Array(p.length),cv=new Float32Array(c.length),vec=new THREE.Vector3();
for(let i=0;i<p.length;i+=3){vec.fromArray(p,i).applyMatrix4(mesh.matrixWorld);wp.set(vec.toArray(),i);for(let k=0;k<3;k++){let x=c[i+k];cv[i+k]=x<=.0031308?12.92*x:1.055*x**(1/2.4)-.055}}
fs.mkdirSync(out,{recursive:true});fs.writeFileSync(out+'/world.bin',Buffer.from(wp.buffer));fs.writeFileSync(out+'/color.bin',Buffer.from(cv.buffer));fs.writeFileSync(out+'/indices.bin',Buffer.from(ix.buffer));
let checks=[];
for(let i=0;i<cfg.cameras.length;i++){const k=cfg.cameras[i];const eye=new THREE.Vector3(...k.eye),target=new THREE.Vector3(...k.target);const dist=eye.distanceTo(target);const fov=THREE.MathUtils.radToDeg(2*Math.atan(k.h/(2*dist)));const camera=new THREE.PerspectiveCamera(fov,cfg.w/cfg.height,.001,dist*100);camera.up.set(0,0,1);camera.position.copy(eye);camera.lookAt(target);camera.updateMatrixWorld(true);camera.updateProjectionMatrix();
const q=new Float32Array(p.length),v=new THREE.Vector3(),s=new THREE.Vector3();let invalid=0;
for(let j=0;j<wp.length;j+=3){v.fromArray(wp,j);s.copy(v).project(camera);v.applyMatrix4(camera.matrixWorldInverse);q[j]=(s.x*.5+.5)*cfg.w-.5;q[j+1]=(-s.y*.5+.5)*cfg.height-.5;q[j+2]=1/(-v.z);if(!(q[j+2]>0))invalid++}
if(invalid)throw Error('point behind camera '+invalid);fs.writeFileSync(out+'/projected_'+i+'.bin',Buffer.from(q.buffer));checks.push({angle_deg:k.angle,actual_camera_fov:fov,three_projection_matrix:camera.projectionMatrix.toArray(),three_view_matrix:camera.matrixWorldInverse.toArray(),finite_projected_coordinates:q.every(Number.isFinite)})}
fs.writeFileSync(out+'/three_scene_QA.json',JSON.stringify({role,three_revision:THREE.REVISION,vertices:p.length/3,triangles:ix.length/3,scene_meshes:scene.children.length,actual_three_scene_projection:true,actual_WebGL:false,cameras:checks},null,2));
