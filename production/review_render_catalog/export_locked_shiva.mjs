import fs from 'node:fs';
import {T,Weave} from './src/weave.js';
import {createDriver} from './src/driver.js';
import {portrait} from './src/portrait.js';
import {arms} from './src/arms.js';
import {wardrobe} from './src/costume.js';
import {poseGLB} from './src/model.js';
import {characterScale} from './src/cast.js';
let id='shiva',f=38,driver=createDriver(),k=driver.pose(f,{mode:'full',effects:false});
k.character=id;k.thread=true;k.face=undefined;
let figure=new T.Group(),head=new T.Group();figure.add(head);
figure.scale.set(...characterScale(id));
const base=new Weave("Hair and face",56000),face=new Weave("Expression",4096),bArms=new Weave("Arms"),outfit=new Weave("Wardrobe");
portrait(base,face,k);head.position.copy(k.head);head.quaternion.copy(k.headQ);wardrobe(outfit,k);arms(bArms,k);
for(const [parent,w] of [[head,base],[head,face],[figure,bArms],[figure,outfit]]){const mesh=new T.Mesh(w.g,new T.MeshBasicMaterial());mesh.name=w.name;mesh.renderOrder=2; parent.add(mesh);}
const blob=poseGLB(figure,id);let array=await blob.arrayBuffer();fs.writeFileSync('../pose_exports/Shiva_Frame038_Locked_Source.glb',Buffer.from(array));console.log(id,array.byteLength,JSON.stringify(characterScale(id)));
