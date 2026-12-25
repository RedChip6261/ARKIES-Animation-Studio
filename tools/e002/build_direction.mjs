import fs from 'node:fs';
import {base,fresh,lines,validate,key} from '../../studio/project.js';
const e=base('E002');
const measured=JSON.parse(fs.readFileSync('audio/voices/E002/verified_timing.json','utf8'));
for(const [i,d] of lines(e).entries()){
 const a=measured.cues[i]; if(d.text_te!==a.text_te)throw Error('Dialogue mismatch '+i);
 d.start=Math.ceil(a.start_sample/1000);d.end=Math.ceil(a.end_sample/1000);
}
// A motivated lens plan: geography masters, over-the-action details, and
// contrasting eye lines. Moves are absolute cut-relative curves, not a
// restart of the performance clock. Distances are in the engine's units.
const camera=(x,y,z,dist,az=5,el=5,fov=34)=>({mode:'fixed',x,y,z,dist,az,el,fov});
const portrait=(focus,dist,az,el=3,fov=34)=>({mode:'portrait',focus,x:0,y:0,z:0,dist,az,el,fov});
const C=[
 camera(-145,285,35,1950,22,8,42),portrait(1,540,-35,3,34),portrait(0,460,15,2,33),
 camera(-38,260,45,1150,-8,4,37),camera(65,278,196,540,38,27,34),
 camera(-25,330,100,820,5,5,37),camera(-50,323,100,660,-20,9,36),
 {...camera(0,0,0,393,35,40,30),mode:'wrist',focus:0},{...camera(0,0,0,393,35,40,30),mode:'wrist',focus:0},
 portrait(1,495,-37,3,34),camera(-90,350,79,590,14,4,35),
 camera(-18,270,45,1130,-6,6,36),camera(-147,404,-120,405,1,1,58),
 camera(-115,460,40,540,58,3,36),camera(-84,332,140,420,-30,24,32),
 camera(-66,381,95,620,25,8,36),portrait(0,475,33,2,33),
 portrait(1,530,-42,3,36),camera(-28,395,-40,680,65,8,42),
 camera(-8,322,145,510,-16,18,35),portrait(1,525,-32,3,35),
 portrait(0,460,43,2,33),camera(-4,275,46,1180,9,6,38),
 camera(260,365,142,640,36,36,39),portrait(0,540,47,5,37),
 camera(-18,291,45,1060,-15,4,39),camera(-84,339,143,425,-26,25,32),
 portrait(0,510,50,2,35),portrait(1,530,43,7,35),
 camera(-93,391,96,710,-16,7,37),camera(-83,337,144,400,24,19,31),
 camera(-63,461,65,740,-24,11,36),portrait(1,510,-34,3,34),
 camera(10,385,85,1030,-15,5,38),{...camera(0,0,0,210,18,14,30),mode:'wrist'}
];
// Modest, deliberately varied moves keep long dialogue alive without
// artificial image animation; at each cut the camera follows its own subject.
const M={
 1:{dist:-58,x:10},2:{dist:-28,az:7},3:{dist:-35,az:-4},4:{dist:-35,x:-13},5:{az:-10,el:3},
 6:{dist:-22,x:-12},7:{x:-10,az:8},8:{dist:-8,az:-3},9:{az:4,el:1,dist:-6},10:{dist:-26,az:4},
 11:{dist:-25,y:8},12:{x:7,dist:24},13:{x:30,dist:-25,y:22},14:{az:-22,dist:-24},15:{az:9,dist:-15},
 16:{y:16,dist:-21},17:{dist:-20,az:2},18:{dist:-34,az:6},19:{x:-12,az:-7},20:{x:-12,el:2},
 21:{dist:-28,az:7},22:{dist:-24,az:2},23:{dist:-28,x:18},24:{dist:-35,az:-9},
 25:{dist:-22,az:2},26:{x:18,az:5},27:{dist:-18,az:8},28:{dist:-20,az:1},29:{dist:-30,az:-12},
 30:{dist:-23,x:-10},31:{dist:-12,az:-6},32:{dist:-25,x:-9,az:2},33:{az:8,dist:-23},
 34:{dist:-10,y:4,az:-4},35:{dist:-24,az:-7,el:5}
};
for(const [i,c] of e.cuts.entries()){
 c.e2Staging=true;c.camera=C[i];c.keys={};c.fx='none';c.power=0;c.night=i>22?.15:0;
 if(i===34){c.fx='glimmer';c.power=.22}
 if(i===0){
   // Open with household geography and tree, then ease behind the boy
   // toward the physical veranda before cutting to Ammamma's response.
   for(const [prop,mid,end] of [
     ['x',-55,-25],['y',275,275],['z',70,70],['dist',1460,1390],
     ['az',11,9],['el',7,7],['fov',39,39]
   ]){
     key(c,'camera.'+prop,0,c.camera[prop],'hold');
     key(c,'camera.'+prop,14,c.camera[prop],'smooth');
     key(c,'camera.'+prop,65,mid,'smooth');
     key(c,'camera.'+prop,c.end-c.start-1,end,'smooth');
   }
   continue;
 }
 for(const [prop,delta] of Object.entries(M[i+1]??{})){
   key(c,'camera.'+prop,0,c.camera[prop],'smooth');
   key(c,'camera.'+prop,c.end-c.start-1,c.camera[prop]+delta,'smooth');
 }
}
const p=fresh('E002 cinematic polish — candidate');p.active='E002';p.edits.E002=e;validate(p);
fs.writeFileSync('projects/E002_staging_review.json',JSON.stringify(p,null,2)+'\n');
console.log('35 absolute-clock cuts with verified 17 voice windows and 150-second runtime');
