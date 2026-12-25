// Absolute episode clock invariant: one fixed supported churn, same handle
// coordinate throughout courtyard, no camera-dependent object teleport.
import {episode2State} from '../../src/episode2.js';
import assert from 'node:assert/strict';
let min=Infinity,when=0,active=0,first=null;
for(let frame=0;frame<2400;frame++){
 const s=episode2State(frame); const p=s.props,elder=s.actors.find(a=>a.id==='lakshmi');
 if(!elder)throw Error('missing actual courtyard elder');
 if(!first)first=p.churn.slice();
 assert.deepEqual(p.churn,first,'churn changed position during courtyard');
 assert.equal(p.churnHandle[0],p.churn[0]);assert.equal(p.churnHandle[2],p.churn[2]);
 const distance=Math.hypot(elder.x-p.churn[0],elder.z-p.churn[2])*.003;
 if(distance<min){min=distance;when=frame/48}
 if(Object.values(elder.contact??{}).some(x=>x.prop==='churn'))active++;
}
const centerX=first[0]*.003,footRadius=.092,tableRight=.173+.43/2;
assert(centerX-footRadius>tableRight,'stand footprint crosses table');
assert(min>.32,'chosen churn center too close to root blocking');
assert(active>0,'work grip not represented');
console.log(JSON.stringify({source_ticks:2400,constant_churn_units:first,minimum_elder_root_to_churn_center_m:min,time_s:when,table_edge_clearance_m:centerX-footRadius-tableRight,active_churn_contact_ticks:active,scope:'source-clock placement and footprint only; actual garment/prop surfaces checked separately by BVH and visual render'},null,2));
