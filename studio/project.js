// Project files are compact deltas. The delivered 108 scripts remain read-only.
import scripts from '../story/episodes.json' with {type:'json'};
import episodeOne from '../projects/E001.json' with {type:'json'};
import episodeTwo from '../projects/E002.json' with {type:'json'};
import preview from '../projects/PERF.json' with {type:'json'};
import bench15 from '../projects/BENCH15.json' with {type:'json'};
import bench15Wave from '../audio/voices/BENCH15.json' with {type:'json'};
export const copy = x=>structuredClone(x);
export function fresh(name='Adrishya Agni'){return {format:'arkies/1',name,revision:1,active:'E001',edits:{},queue:[]}}
export const list=[{id:'SUN',title:'Sunforge',title_te:'',frames:604},{id:'PERF',title:'Character study',title_te:'',frames:preview.frames},{id:'BENCH15',title:bench15.title,title_te:bench15.title_te,frames:bench15.frames},...scripts];
export function cut(start,end,character='krishna',motion='idle',environment='terrace'){
 return {start,end,label:'New shot',environment,actors:character?[{id:character,motion,x:0,z:0,yaw:0,expression:'neutral',hand:'auto'}]:[],camera:{mode:'full',az:0,el:4,dist:1370},light:0,wind:1,fx:'none',power:0.7,keys:{}}
}
export function base(id){
 if(id==='BENCH15'){
  const n=bench15.frames;
  const shots=[{id:'BENCH15',beat:'15s Cinematic Benchmark',start:0,end:n,onscreen_title:{start:0,end:110,text:'అదృశ్య అగ్ని • బెంచ్‌మార్క్'},dialogue:copy(bench15Wave.dialogue),action:'Facial close-up, full-body walk, hand gesture, golden Adrishya Agni manifestation, Telugu dialogue.'}];
  return {id:'BENCH15',title:bench15.title,title_te:bench15.title_te,frames:n,duration:n/48,fps:48,scenes:[{id:'BENCH15',scene:1,location:'Pallavapadu Courtyard',start:0,end:n,shots}],cuts:copy(bench15.cuts),audioCues:[],voiceEnvelope:{dialogue:copy(bench15Wave.dialogue),activity:bench15Wave.activity}}
 }
 if(id==='SUN'||id==='PERF'){
  const info=list.find(a=>a.id===id),n=info.frames;
  const shots=[{id,beat:info.title,start:0,end:n,dialogue:[],action:id==='SUN'?'Approved 604-frame walk, run, jump and four strikes.':'Character performance reel. Outside series continuity.'}];
  const one=cut(0,n,'krishna','sunforge');one.camera.mode='director';one.label='Sunforge • original';one.fx='strike';
  return {...info,duration:n/48,fps:48,scenes:[{id,scene:1,location:'Sunforge',start:0,end:n,shots}],cuts:id==='SUN'?[one]:copy(preview.cuts),audioCues:[]}
 }
 const e=copy(scripts.find(a=>a.id===id));
 if(!e)throw Error('Unknown episode ID');
 e.cuts=id==='E001'?copy(episodeOne.cuts):id==='E002'?copy(episodeTwo.cuts):e.scenes.flatMap(s=>s.shots.map(b=>({...cut(b.start,b.end,null),label:b.beat,unassigned:true})));
 e.audioCues=[];return e;
}
export const lines=e=>e.scenes.flatMap(s=>s.shots.flatMap(b=>b.dialogue));
export const beats=e=>e.scenes.flatMap(s=>s.shots);
export const at=(arr,f)=>arr.find(i=>i.start<=f&&f<i.end);
export function getEpisode(project,id){return project.edits[id]??base(id)}
export function info(e){
 const unassigned=e.cuts.filter(a=>a.unassigned).map(c=>[c.start,c.end]);
 return {episodeId:e.id,fps:48,frames:e.frames,duration:e.frames/48,unassigned,ready:!unassigned.length}
}
const forbidden=new Set(['__proto__','prototype','constructor']);
function parts(path){
 const p=path.split('.');
 if(p.some(k=>forbidden.has(k)||!/^\w+$/.test(k)))throw Error('Unsafe track path');
 return p;
}
export function read(o,path){return parts(path).reduce((v,k)=>v?.[k],o)}
export function write(o,path,value){let p=parts(path),k=p.pop();for(let n of p)o=o[n]??={};o[k]=value}
export function sample(track,t){
 if(t<=track[0].f)return track[0].v;
 for(let i=1;i<track.length;i++)if(t<=track[i].f){
  const a=track[i-1],b=track[i],u=(t-a.f)/(b.f-a.f);
  const x=a.ease==='hold'?+(u>=1):a.ease==='linear'?u:u*u*(3-2*u);
  return a.v+(b.v-a.v)*x;
 }
 return track.at(-1).v;
}
export function evaluate(c,f){const tmp=copy(c);for(let [p,ks] of Object.entries(c.keys||{}))if(ks.length)write(tmp,p,sample(ks,f-c.start));return tmp}
export function key(c,p,t,v,ease='smooth'){
 const ks=(c.keys[p]??=[]),old=ks.find(k=>k.f===t);
 if(old)Object.assign(old,{v,ease});else ks.push({f:t,v,ease});
 ks.sort((a,b)=>a.f-b.f)
}
export function split(e,f){
 const c=at(e.cuts,f);if(!c||f<=c.start||f>=c.end)return false;
 const n=copy(c),dt=f-c.start;n.start=f;n.label+=' · B';n.offset=(c.offset||0)+dt;c.end=f;
 for(let [p,ks] of Object.entries(c.keys)){
  if(!ks.length)continue;
  const first=sample(ks,dt),last=sample(ks,dt-1);
  n.keys[p]=ks.filter(k=>k.f>=dt).map(k=>({...k,f:k.f-dt}));
  c.keys[p]=ks.filter(k=>k.f<dt);
  if(!n.keys[p].some(k=>!k.f))key(n,p,0,first);
  if(!c.keys[p].some(k=>k.f===dt-1))key(c,p,dt-1,last);
 }
 e.cuts.splice(e.cuts.indexOf(c)+1,0,n);return true
}
export function validate(p){
 if(!p||p.format!=='arkies/1'||!p.edits||typeof p.name!=='string'||!list.some(x=>x.id===p.active)||!Array.isArray(p.queue))throw Error('Expected an ARKIES project');
 for(const [id,e] of Object.entries(p.edits)){
  if(list.find(a=>a.id===id)?.frames!==e.frames||id!==e.id||!Array.isArray(e.cuts))throw Error('Unknown episode or length');
  let t=0;
  for(const c of e.cuts){
   if(c.start!==t||!Number.isInteger(c.end)||c.end<=t||!Array.isArray(c.actors)||c.actors.length>8||!c.camera)throw Error('Shot gap, overlap or invalid cast in '+id);
   for(const [path,ks] of Object.entries(c.keys)){parts(path);if(!Array.isArray(ks)||ks.some((k,i)=>!Number.isFinite(k.v)||!Number.isInteger(k.f)||k.f<0||k.f>=c.end-t||(i&&ks[i-1].f>=k.f)))throw Error('Invalid curve '+path)}
   t=c.end
  }
  if(t!==e.frames)throw Error('Incomplete cut list');
  for(const l of lines(e))if(!(0<=l.start&&l.start<l.end&&l.end<=t&&typeof l.text_te==='string'))throw Error('Dialogue outside episode');
 }
 return p
}
