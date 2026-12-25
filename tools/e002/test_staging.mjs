import assert from 'node:assert/strict';
import fs from 'node:fs';
import {episode2State} from '../../src/episode2.js';
import {createDriver} from '../../src/driver.js';
import {perform} from '../../src/performance.js';
import {lines,validate} from '../../studio/project.js';
const p=validate(JSON.parse(fs.readFileSync('projects/E002_staging_review.json'))),e=p.edits.E002;
assert.equal(e.frames,7200);assert.equal(e.cuts.length,35);assert.equal(lines(e).length,17);
const drivers=[createDriver(),createDriver()];let frames=0,owned=0;
for(let f=0;f<7200;f+=2){
 const {actors,props}=episode2State(f);assert.equal(actors.length,2);
 assert.ok(props.cup.every(Number.isFinite));assert.ok(props.scene>=1&&props.scene<=3);
 for(const [i,a] of actors.entries()){
  const k=perform(drivers[i],f,{...a,character:a.id});
  assert.equal(k.report.length,0,`${f} ${a.id} ${k.report}`);
  if(a.id==='krishna'&&f>=144&&f<2200){
   assert.equal(a.motion,'stepSit');assert.ok(k.legs.every(l=>Math.abs(l.foot.y-21.99)<.01));
  }
 }
 owned+=props.owner==='krishna';frames++;
}
assert.equal(frames,3600);assert.ok(owned>1200);
console.log(JSON.stringify({frames,cuts:e.cuts.length,dialogue:lines(e).length,poseWarnings:0,scope:'numerical source pose and contact paths only; not mesh collision or artistic approval'}));
