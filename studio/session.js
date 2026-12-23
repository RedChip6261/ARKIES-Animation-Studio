import manrope from '../data/font.woff2';
import telugu from '../audio/fonts/NotoSansTelugu-Bold.ttf';
import {company} from '../src/company.js';
import {getQualityPreset,DEFAULT_QUALITY_LEVEL} from '../src/quality.js';
import {at,info,base,copy,getEpisode,validate,lines,beats,fresh} from './project.js';
export const fontReady=Promise.all([['Manrope',manrope],['Noto Sans Telugu',telugu]].map(async ([name,url])=>{const face=new FontFace(name,'url('+url+')',{weight:name==='Manrope'?'200 800':'700'});document.fonts.add(face);await face.load()}));
export function episodeStudio(canvas){
 const stage=company(canvas);
 const composite=document.createElement('canvas'),ctx=composite.getContext('2d');
 let e;
 function load(project=null,id='E001'){if(project)validate(project);e=getEpisode(project||fresh(),id);return fontReady.then(()=>info(e))}
 function draw(f,opts={}){
  if(!Number.isInteger(f)||f<0||f>=e.frames)throw Error('Frame outside episode');
  const q=opts.quality!=null?getQualityPreset(opts.quality):null;
  const outW=opts.outWidth||opts.width||(q?q.width:canvas.width);
  const outH=opts.outHeight||opts.height||(q?q.height:canvas.height);
  const renderW=opts.renderWidth||(q?Math.round(outW*q.supersample):outW);
  const renderH=opts.renderHeight||(q?Math.round(outH*q.supersample):outH);
  const data=stage.draw(e,f,{...opts,width:renderW,height:renderH,quality:q?q.level:(opts.quality??DEFAULT_QUALITY_LEVEL)});
  const title=at(beats(e),f)?.onscreen_title;
  const line=at(lines(e),f);
  const w=outW,h=outH;
  const target=opts.target||composite;
  if(target.width!==w||target.height!==h){target.width=w;target.height=h}
  const g=target===composite?ctx:target.getContext('2d');
  // High-quality supersampled resolve from WebGL internal resolution down to target resolution.
  g.save();
  g.imageSmoothingEnabled=true;
  g.imageSmoothingQuality='high';
  g.drawImage(canvas,0,0,canvas.width,canvas.height,0,0,w,h);
  g.restore();
  if(opts.subtitles!==false){
   function titleText(txt,y,small){
    g.save();g.textAlign='center';g.textBaseline='middle';
    let size=w*(small?.050:.044),rows;
    do{g.font='700 '+size+'px "Noto Sans Telugu", Manrope, sans-serif';rows=[''];
     for(let word of txt.trim().split(/\s+/)){
      let test=(rows.at(-1)+' '+word).trim();
      if(g.measureText(test).width>.875*w&&rows.at(-1))rows.push(word);else rows[rows.length-1]=test;
     }
     if(rows.length<=2)break;size*=.94;
    }while(size>w*.032);
    let lh=size*1.51,top=y*h-(rows.length-1)*lh*.5;
    if(!small&&rows.length>2)data.warnings.push('Long subtitle');
    let width=Math.min(w*.956,Math.max(...rows.map(r=>g.measureText(r).width))+size*1.28);
    g.fillStyle=small?'#241526bc':'#181325d8';g.beginPath();g.roundRect(w/2-width/2,top-lh*.68,width,lh*(rows.length+.29),size*.28);g.fill();
    g.fillStyle=small?'#ffda93':'#fff7e8';
    rows.forEach((r,i)=>g.fillText(r,w*.5,top+i*lh,.9*w));g.restore()
   }
   if(line)titleText(line.caption??line.text_te,line.y??.85,false);
   if(title&&f>=title.start&&f<title.end)titleText(title.text,.056,true);
  }
  return {...data,outputWidth:w,outputHeight:h,renderWidth:canvas.width,renderHeight:canvas.height};
 }
 async function snap(f,o={}){
  await fontReady;
  const data=draw(f,o);
  const fmt=o.format==='png'?'image/png':'image/jpeg';
  const quality=fmt==='image/png'?undefined:0.985;
  return [data,composite.toDataURL(fmt,quality).split(',')[1]]
 }
 return {load,draw,snap,stage,canvas,composite,script:()=>e,info:()=>info(e),set:ep=>{e=ep}}
}
