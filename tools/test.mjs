import assert from 'node:assert/strict';
import fs from 'node:fs';
import {createHash} from 'node:crypto';
import {fresh,base,list,copy,validate,beats,lines,at,evaluate,info,split,key,sample,read} from '../studio/project.js';
import {createDriver} from '../src/driver.js';
import {MOTIONS,perform} from '../src/performance.js';
import {T} from '../src/weave.js';
import {characterIds} from '../src/cast.js';
import {PLACES} from '../src/places.js';
import {QUALITY_LEVELS,DEFAULT_QUALITY_LEVEL,getQualityPreset} from '../src/quality.js';
import {FX} from '../src/effects.js';
const digest=f=>createHash('sha256').update(fs.readFileSync(f)).digest('hex');
const ref=JSON.parse(fs.readFileSync('qa/reference/QA_REPORT.json'));
assert.equal(ref.source_sha256,digest('baseline/approved.zip'));
assert.equal(T.REVISION,'180');
assert.equal(list.length,111);
assert.equal(DEFAULT_QUALITY_LEVEL,4);
assert.equal(Object.keys(QUALITY_LEVELS).length,5);
assert.equal(getQualityPreset(4).internalWidth,1620);
assert.equal(getQualityPreset(5).width,2160);
assert.equal(getQualityPreset(5).supersample,1.0);
assert(FX.includes('agni'));
const P=fresh();
let n=0, captions=0, samples=0;
for(const ep of list){
 const e=base(ep.id);
 P.edits[ep.id]=e;
 if(!ep.number)continue;
 assert.equal(e.frames,7200);assert.equal(e.scenes.length,3);assert.equal(beats(e).length,9);
 assert.equal(info(e).ready,e.number===1||e.number===2);
 captions+=lines(e).length;n++;
 for(const b of beats(e))assert.equal(at(beats(e),b.start).id,b.id);
}
validate(P);assert.equal(captions,1496);assert.equal(n,108);
const d=createDriver();
assert.equal(Object.keys(d.B).length,47);
for(const id of ['E001','E002','PERF','SUN','BENCH15']){
 const e=P.edits[id];
 for(const c of e.cuts){
  assert(PLACES.some(q=>q.id===c.environment));
  for(const a of c.actors){
   assert(characterIds.includes(a.id));assert(MOTIONS.includes(a.motion));
   for(const t of [0,15,68]){const k=perform(d,t,a);assert(Number.isFinite(k.head.y));samples++}
  }
  for(const f of [c.start,c.end-1]){
   let pose=evaluate(c,f);
   for(const name in c.keys)assert(Number.isFinite(read(pose,name)));
  }
 }
}
const e=copy(P.edits.E001),s=e.cuts[0];
assert.equal(e.cuts.length,54);
assert.equal(e.cuts.find(c=>c.start===800).actors[0].id,'shiva');
assert(e.cuts.filter(c=>c.actors.some(a=>a.motion==='stone')).every(c=>!c.stoneGlow&&!c.keys.stoneGlow));
assert(e.cuts.filter(c=>c.fx==='glimmer').every(c=>c.start>=6474&&c.actors[0].id==='krishna'));
assert(e.cuts.filter(c=>c.start<5500).every(c=>!c.prints&&!c.keys.prints));
assert(split(e,44));validate({...P,edits:{E001:e}});
key(s,'light',0,0,'linear');key(s,'light',40,1);assert.equal(sample(s.keys.light,20),.5);
assert.throws(()=>read({},'__proto__.x'));
const bad=base('E003');bad.cuts[0].start=6;assert.throws(()=>validate({...P,edits:{E003:bad}}));
console.log(JSON.stringify({webglLibrary:T.REVISION,sourceKitVerified:true,episodes:n,captions,samples,qualityLevels:5,defaultLevel:DEFAULT_QUALITY_LEVEL,benchmarkReady:true,edits:'cut, curve, ordering, unassigned and protected path tests passed',cuts:P.edits.E001.cuts.length},null,2))
