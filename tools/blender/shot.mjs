// Bake a single constant-topology cut through the editor's own actor and lens evaluator.
// Node 22.12+ only. No browser, GPU, editor build or npm install is required.
import fs from 'node:fs';
import path from 'node:path';
import {endianness} from 'node:os';
import {parseArgs} from 'node:util';
import {company} from '../../src/company.js';
import {episode2State} from '../../src/episode2.js';
import {base, fresh, getEpisode, validate, list} from '../../studio/project.js';
import {V, rot} from '../../src/weave.js';

const usage = 'node tools/blender/shot.mjs EPISODE CUT [--project FILE] [--offset N] [--frames N] [--out DIR]';
const {values: args, positionals} = parseArgs({
  allowPositionals:true, options:{
    project:{type:'string'}, out:{type:'string'}, frames:{type:'string'},
    offset:{type:'string',default:'0'}, step:{type:'string',default:'1'}, help:{type:'boolean',short:'h'}
  }
});
if (args.help) { console.log(usage+'\nCut is 1-based. Offset counts ticks into this cut at 48 fps. Use a fresh directory.'); process.exit(0); }
const [id,number] = positionals;
function check(condition,message) { if(!condition) throw Error(message); }
function integer(value,minimum=0) {
  const n=Number(value);
  check(/^\d+$/.test(value)&&Number.isSafeInteger(n)&&n>=minimum,'Expected an integer from '+minimum);
  return n;
}
check(positionals.length===2&&list.some(e=>e.id===id),usage);
check(endianness()==='LE','This PC2 writer requires a little-endian host');
const index=integer(number,1);
const folder=path.resolve(args.out??path.join('blender_shots',id+'_'+String(index).padStart(3,'0')));
const file=name=>path.join(folder,name);

function fromProject() {
  if(!args.project) return base(id);
  const data=JSON.parse(fs.readFileSync(args.project,'utf8'));
  // Accept the editor's project, queue wrapper, full episode export or a direction file.
  if(Array.isArray(data?.cuts)){
    check(data.id===id,'Direction file and selected episode differ');
    const p=fresh();
    p.active=id;
    p.edits[id]={...base(id),...data};
    return getEpisode(validate(p),id);
  }
  return getEpisode(validate(data.project??data),id);
}
const episode=fromProject(),cut=episode.cuts[index-1];
check(episode.fps===48,'Expected 48 Hz project data');
check(cut&&!cut.unassigned,'Select an assigned shot by its one-based cut number');
check(cut.actors.length,'The selected shot has no cast to bake');
const start=cut.start+integer(args.offset), span=args.frames===undefined?cut.end-start:integer(args.frames,1);
const step=integer(args.step,1);check([1,2].includes(step),'Step must be 1 or 2');
const count=Math.ceil(span/step);
check(count>0&&start+span<=cut.end,'The selected range must fit inside one cut');
check(!fs.existsSync(folder),'Output exists. Use --out with a fresh directory.');
const stage=company(null), unit=.003, up=rot(90);
const toBlender=p=>[p.x*unit,-p.z*unit,p.y*unit];
const cameras=[], checks=[], report=[], slots=[], slices=[], bones=[], views=[], propFrames=[];
const probeFrames=new Set([0,1,Math.floor(count/2),count-1]);
let vertexCount=0,triangleCount=0;

// Only the painted surfaces carry geometry. Ink shares the same buffers.
function initialize() {
  for (const [slot,a] of stage.active.entries()) {
    const label=String(slot+1).padStart(2,'0')+' '+a.id;
    const names=Object.keys(a.k.B);
    slots.push({label,character:a.id,boneCount:names.length,firstBone:bones.length});
    bones.push(...names.map(n=>label+' / '+n));
    a.object.traverseVisible(m=>{
      if(!m.isMesh||m.renderOrder!==2) return;
      const g=m.geometry, n=g.attributes.position.count;
      check(n>0&&g.index.count%3===0&&n===g.attributes.tint.count,'Inconsistent surface '+m.name);
      const name=label+' / '+m.name.split(' • ').at(-1);
      slices.push({slot,name,start:vertexCount,count:n});
      views.push({m,g,index:g.index,position:g.attributes.position});
      vertexCount+=n;triangleCount+=g.index.count/3;
    });
  }
  check(slots.length===cut.actors.length&&vertexCount>0&&bones.length>0,'Empty or incomplete pose');
}

function writeAll(fd,arr) {
  const buf=Buffer.from(arr.buffer,arr.byteOffset,arr.byteLength);
  for (let at=0;at<buf.length;) {
    const n=fs.writeSync(fd,buf,at,buf.length-at);
    check(n>0,'Incomplete PC2 file write');
    at+=n;
  }
}

function topology() {
  const tints=fs.openSync(file('tint.f32'),'wx');
  const tris=fs.openSync(file('triangles.u32'),'wx');
  try {
    for(const [i,{g}] of views.entries()) {
      const s=slices[i];
      const tint=Float32Array.from(g.attributes.tint.array,x=>Math.max(0,Math.min(1,x))**2.2);
      const index=Uint32Array.from(g.index.array,x=>x+s.start);
      check(tint.every(Number.isFinite)&&g.index.array.every(x=>x<s.count),'Bad vertex attributes for '+s.name);
      writeAll(tints,tint);
      writeAll(tris,index);
    }
  } finally {fs.closeSync(tints);fs.closeSync(tris)}
}

function capture(t) {
  const stats=stage.draw(episode,start+t*step,{width:1080,height:1920});
  if(cut.e2Staging){
     const p=episode2State(start+t*step).props;
     p.knot=stage.active[0]?.knot?.toArray();
     const q=stage.active[1]?.wk?.headQ;
     const direction=v=>[v.x,-v.z,v.y];
     if(q)p.lakshmiHead={forward:direction(V(0,0,1).applyQuaternion(q)),up:direction(V(0,1,0).applyQuaternion(q))};
     // Actual bone/mesh evaluation, world pattern units. Retargeted elderly
     // mesh differs from source proxy; report that distinction separately.
     p.propContacts=[];p.handRig={};
     for(const actor of stage.active){p.handRig[actor.id]={};for(const arm of actor.k.arms){
       if(arm.fingerMarkers)p.handRig[actor.id][arm.n]={profile:arm.interaction?.profile??'relax',weight:arm.interaction?.weight??0,digits:arm.fingerMarkers.map(path=>path.map(x=>actor.map(V(...x)).toArray()))};
       const hit=actor.action.contact?.[arm.n];
       if(!hit?.prop)continue;
       const tip=(j)=>arm.fingerMarkers?.[j]?.at(-1)?actor.map(V(...arm.fingerMarkers[j].at(-1))).toArray():null;
       const actual=actor.map(arm.palm??arm.W).toArray();
       p.propContacts.push({prop:hit.prop,actor:actor.id,side:arm.n,profile:hit.profile,weight:hit.weight,ideal:hit.ideal,desiredFingerPoint:hit.fingerPoint??null,actual,tipIndex:tip(0),tipThumb:tip(4),proxyClearance:arm.fingerClearance??[],owner:p.owner,anchorSemantics:'palm',geometry:'evaluated source hand proxy'});
     }}
     propFrames.push(p);
   }
  if(stats?.warnings?.length) report.push({frame48:start+t*step,warnings:stats.warnings});
}
capture(0);
initialize();
const header=Buffer.alloc(32);
header.write('POINTCACHE2');
header.writeInt32LE(1,12);
header.writeInt32LE(vertexCount,16);
header.writeFloatLE(0,20);
header.writeFloatLE(1,24);
header.writeInt32LE(count,28);
const positions=new Float32Array(3*vertexCount), joints=new Float32Array(3*bones.length);
const p=V(), clip=V();
fs.mkdirSync(path.dirname(folder),{recursive:true});
// Atomically claim the destination and publish the description last.
fs.mkdirSync(folder);
topology();
const geometry=fs.openSync(file('Shot.pc2'),'wx'), markers=fs.openSync(file('joints.f32'),'wx');
try {
  writeAll(geometry,header);
  for(let t=0;t<count;t++) {
    if(t) capture(t);
    const cam=stage.view;
    const pose=[t+1,...toBlender(cam.position),...cam.quaternion.clone().premultiply(up).toArray(),cam.fov];
    check(pose.every(Number.isFinite)&&cam.fov>0&&cam.fov<180,'Invalid camera at sample '+t);
    cameras.push(pose);
    const probe=probeFrames.has(t)?{f:t,points:[],uv:[]}:null;
    let offset=0;
    for(const [i,{m,g,index,position}] of views.entries()) {
      const s=slices[i];
      check(m.geometry===g&&g.index===index&&position===g.attributes.position&&position.count===s.count&&
        stage.active[s.slot].object.getObjectById(m.id)===m,'Topology changed at sample '+t);
      for(let j=0;j<s.count;j++){
        p.fromBufferAttribute(position,j).applyMatrix4(m.matrixWorld);
        positions[offset++]=unit*p.x;positions[offset++]=-unit*p.z;positions[offset++]=unit*p.y;
        if(probe&&(j===0||j===(s.count>>1)||j===s.count-1)){
          const vertex=s.start+j;
          probe.points.push([vertex,...positions.subarray(offset-3,offset)]);
          // Compare the live WebGL projection against Blender at reload.
          clip.copy(p).applyMatrix4(cam.matrixWorldInverse);
          if(-clip.z>cam.near&&-clip.z<cam.far) {
            clip.applyMatrix4(cam.projectionMatrix);
            if(Math.max(Math.abs(clip.x),Math.abs(clip.y))<3)
              probe.uv.push([vertex,(1+clip.x)/2,(1+clip.y)/2]);
          }
        }
      }
    }
    check(offset===positions.length&&positions.every(Number.isFinite),'Bad geometry at sample '+t);
    offset=0;
    for(const [slot,a] of stage.active.entries()){
      check(slots[slot].character===a.id,'Cast changed during a shot');
      for(const [name,bone] of Object.entries(a.k.B)) {
        check(bones[offset/3]===slots[slot].label+' / '+name,'Joint order changed at sample '+t);
        joints.set(toBlender(a.map(bone.getWorldPosition(p))),offset);
        offset+=3;
      }
    }
    check(offset===joints.length&&joints.every(Number.isFinite),'Bad joints at sample '+t);
    writeAll(geometry,positions);
    writeAll(markers,joints);
    if(probe) checks.push(probe);
  }
  check(fs.fstatSync(geometry).size===32+positions.byteLength*count&&
        fs.fstatSync(markers).size===joints.byteLength*count,'Incomplete bake');
} finally {fs.closeSync(geometry);fs.closeSync(markers)}
const save=(name,data)=>fs.writeFileSync(file(name),JSON.stringify(data,null,2)+'\n',{flag:'wx'});
save('camera.json',cameras);
if(cut.e2Staging)save('props.json',propFrames);
save('checks.json',checks);
save('description.json',{format:'arkies-shot/1',episode:id,cut:index,label:cut.label,
  frame48:[start,start+span],count,fps:48/step,vertexCount,triangleCount,slots,slices,bones,
  cameraNear:stage.view.near*unit,cameraFar:stage.view.far*unit,metersPerUnit:unit,report});
console.log(JSON.stringify({episode:id,cut:index,frame48:[start,start+span],count,
  actors:slots.map(s=>s.character),vertexCount,triangleCount,joints:bones.length,
  probes:checks.length,framesWithWarnings:report.length,output:folder}));
