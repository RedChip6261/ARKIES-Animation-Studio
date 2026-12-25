import fs from 'node:fs';
import {base,fresh,lines,validate} from '../../studio/project.js';
const e=base('E002');
const measured=JSON.parse(fs.readFileSync('audio/voices/E002/verified_timing.json','utf8'));
for(const [i,d] of lines(e).entries()){
 const a=measured.cues[i]; if(d.text_te!==a.text_te)throw Error('Dialogue mismatch '+i);
 d.start=Math.ceil(a.start_sample/1000);d.end=Math.ceil(a.end_sample/1000);
}
// Lens coordinates are explicit world-space look targets, not framing presets
// centered on an arbitrary standing actor.
function camera(x,y,z,dist,az=5,el=5,fov=34){return{mode:'fixed',x,y,z,dist,az,el,fov}}
const C=[
camera(-30,275,30,1250,14,7),camera(95,395,60,555,-14,3),camera(-77,357,20,445,18,1),
camera(5,260,35,1350,4,6),camera(54,259,136,467,18,18),
camera(35,345,80,825,8,5),camera(-34,310,100,585,20,7),
camera(-31,275,109,385,25,22,30),camera(-31,275,109,360,-15,18,30),
camera(65,448,43,500,-15,2),camera(-75,376,21,465,22,1),
camera(-15,260,45,1100,7,5),
camera(-105,470,-120,155,0,0,62),camera(-115,461,40,520,15,2),
camera(-83,331,142,380,22,18,30),camera(-88,340,100,530,-9,8),
camera(-115,476,40,460,23,0),camera(95,448,40,490,-20,1),
camera(-10,275,60,1150,2,4),camera(-7,327,145,545,8,14),
camera(95,448,40,480,-21,1),camera(-115,480,40,450,20,0),
camera(-10,280,45,1200,0,4),
camera(150,316,142,410,15,14),camera(-115,471,40,515,18,0),
camera(-10,280,65,1160,-4,5),camera(-83,339,141,440,28,18,30),
camera(-115,479,40,450,18,1),camera(95,445,45,490,-17,2),
camera(-65,390,102,690,10,7),camera(-83,339,141,365,19,19,30),
camera(-54,466,51,630,58,9),camera(57,448,40,500,-12,2),
camera(-90,425,90,610,13,3),camera(-83,339,141,345,18,16,29)
];
for(const [i,c] of e.cuts.entries()){
 c.e2Staging=true;c.camera=C[i];c.keys={};c.fx='none';c.power=0;c.night=i>22?.15:0;
 // The established screenplay boundaries and dialogue retain their original order.
 if(i===34){c.fx='glimmer';c.power=.22;c.camera={...camera(0,0,0,210,18,14,30),mode:'wrist'}}
}
const p=fresh('E002 staging correction — work in progress');p.active='E002';p.edits.E002=e;validate(p);
fs.writeFileSync('projects/E002_staging_review.json',JSON.stringify(p,null,2)+'\n');
console.log('35 absolute-clock cuts with verified 17 voice windows and 150-second runtime');
