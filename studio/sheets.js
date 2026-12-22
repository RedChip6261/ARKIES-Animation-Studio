// Contact sheets are rendered from the same pose solver, mesh, shader and camera as the cut.
import {characterSpec} from '../src/cast.js';
import {base} from './project.js';
import {EXPRESSIONS,HANDS} from '../src/performance.js';
const names={'I':'ఈ','A':'ఆ','O':'ఓ','M':'మ్'};
export async function contactSheet(engine,actor,callback=()=>true){
 const spec=characterSpec(actor.id), scale=spec.scale[1];
 const target=document.createElement('canvas');
 const tw=320,th=238,pad=34,gap=10,cols=4;
 target.width=tw*cols+pad*2+gap*(cols-1);
 target.height=2480;
 const g=target.getContext('2d');
 const text=(v,x,y,size=22,colour='#f7eee1',weight=600)=>{
  g.fillStyle=colour;g.font=weight+' '+size+'px Manrope, "Noto Sans Telugu", sans-serif';g.fillText(v,x,y);
 };
 g.fillStyle='#191926';g.fillRect(0,0,target.width,target.height);
 const gold='#ffbc79',grey='#c7becb';
 text('ARKIES   /   ADRISHYA AGNI      +      CHARACTER DEPARTMENT',pad,47,17,gold,800);
 text(spec.label,pad,108,46,'#fff1dd',770);
 text(actor.id+'   •   '+(actor.id==='krishna'?'Sunforge model':'Model study')+'   /   47 controls',pad,149,19,grey);
 const swatches=['vest','dhoti','sash','wrap','hair','skin','trim'].filter(k=>k in spec);
 swatches.forEach((key,i)=>{
  const x=target.width-pad-(swatches.length-i)*86;
  const colour=actor.palette?.[key]??spec[key];
  g.fillStyle=typeof colour==='number'?'#'+colour.toString(16).padStart(6,'0'):colour;
  g.fillRect(x,70,80,48);text(key,x,143,16,grey)
 });
 const ep=base('PERF'),frame=62;
 let count=0;
 const cut=ep.cuts[0];ep.cuts=[cut];
 Object.assign(cut,{actors:[],environment:'terrace',keys:{},fx:'none',board:false,register:false});
 const a={id:actor.id,motion:'idle',seed:1,thread:actor.thread??true,palette:actor.palette};
 const next=()=>new Promise(r=>setTimeout(r,0));
 async function tile(label,i,top,h,camera,setting={}){
   if(callback(count,28)===false)throw Error('Sheet cancelled');
   cut.actors=[{...a,...setting}];cut.camera=camera;
   const stats=engine.stage.draw(ep,frame,{width:tw,height:h,effects:false});
   if(!stats.verts||stats.actors!==1)throw Error('Character draw failed');
   const x=pad+i%cols*(tw+gap),y=top+Math.floor(i/cols)*(h+43);
   g.drawImage(engine.canvas,x,y);
   text(label,x+2,y+h+27,18);
   count++;
   await next();
 }
 let i=0;
 for(const [az,n]of [[0,'Front'],[40,'Three-quarter'],[90,'Profile'],[180,'Back']]){
   await tile(n+'     /     '+az+'°',i++,181,578,{mode:'fixed',x:0,y:309,z:0,dist:1240,az,el:3});
 }
 text('ACTING',pad,854,17,gold,800);
 i=0;
 for(const expression of EXPRESSIONS){
   await tile(expression[0].toUpperCase()+expression.slice(1),i++,877,th,
     {mode:'face',dist:247*scale,y:9,az:8,el:1},{expression,blink:expression==='blink'?1:0});
 }
 text('TELUGU MOUTH SHAPES',pad,1750,17,gold,800);
 i=0;
 for(const viseme of ['A','I','O','M']){
   await tile(names[viseme]+'     /     '+viseme,i++,1772,174,
     {mode:'face',dist:155*scale,y:-11,az:2,el:-2},{expression:'neutral',viseme,mouth:1,blink:0});
 }
 text('LEFT HAND',pad,2028,17,gold,800);
 i=0;cut.side='Near';
 for(const hand of HANDS.slice(1)){
   await tile(hand[0].toUpperCase()+hand.slice(1),i++,2050,154,
      {mode:'hand',dist:154*scale,az:53,el:51},{motion:'reach',hand});
 }
 text('Matched scale across full views   /   Lead costume colours follow the selected actor.',pad,2469,16,grey);
 callback(count,28);return target;
}
