import fs from 'node:fs';
import {T,Weave} from './src/weave.js';
import {createDriver} from './src/driver.js';
import {portrait} from './src/portrait.js';
import {wardrobe} from './src/costume.js';
import {arms} from './src/arms.js';
import {poseGLB} from './src/model.js';
const driver=createDriver(), k={...driver.pose(1),character:'krishna'};
const head=new Weave('Hair and face',56000),face=new Weave('Expression',4096),arm=new Weave('Arms'),outfit=new Weave('Wardrobe');
portrait(head,face,k);arms(arm,k);wardrobe(outfit,k);
const figure=new T.Group(),skull=new T.Group();figure.add(skull);skull.position.copy(k.head);skull.quaternion.copy(k.headQ);
for(const [q,g]of[[head,skull],[face,skull],[arm,figure],[outfit,figure]]){let o=new T.Mesh(q.g,new T.MeshBasicMaterial());o.renderOrder=2;o.name=q.name;g.add(o);console.log(q.name,q.n,q.g.index.count)}
const blob=poseGLB(figure,'Krishna original source reproduction');fs.writeFileSync('results/krishna_source_repro.glb',Buffer.from(await blob.arrayBuffer()));
let n=0;for(const [q,g]of[[head,skull],[face,skull],[arm,figure],[outfit,figure]]){const oo=g.children.find(x=>x.isMesh&&x.name===q.name);figure.updateMatrixWorld(true);const p=q.g.attributes.position.clone().applyMatrix4(oo.matrixWorld),normal=q.g.attributes.normal.clone().transformDirection(oo.matrixWorld);const out=new Float32Array(q.n*11);for(let j=0;j<q.n;j++){out.set(p.array.subarray(j*3,j*3+3),j*11);out.set(normal.array.subarray(j*3,j*3+3),j*11+3);out.set(q.col.subarray(j*3,j*3+3),j*11+6);out.set(q.params.subarray(j*2,j*2+2),j*11+9)}fs.writeFileSync(`results/krishna_v${n}.bin`,Buffer.from(out.buffer));fs.writeFileSync(`results/krishna_i${n}.bin`,Buffer.from(q.g.index.array.buffer,q.g.index.array.byteOffset,q.g.index.array.byteLength));n++}
