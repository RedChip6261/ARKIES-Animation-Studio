import {contactSheet} from './sheets.js';
import bible from '../CHARACTER_BIBLE.json' with {type:'json'};
import {localQueue} from './queue.js';
import {episodeStudio,fontReady} from './session.js';
import {at,base,copy,getEpisode,validate,lines,beats,fresh,list,evaluate,read,write,key,sample,split,info} from './project.js';
import {characterIds,characterSpec} from '../src/cast.js';
import {MOTIONS,EXPRESSIONS,HANDS,VISEMES} from '../src/performance.js';
import {PLACES} from '../src/places.js';
import {FX} from '../src/effects.js';
import {originalSound} from '../src/company.js';
import rollout from '../story/continuity.json' with {type:'json'};
import wave from '../audio/voices/E001.json' with {type:'json'};
import recording from '../audio/voices/E001.mp3';
import demo from '../data/preview.mp3';
const $=id=>document.getElementById(id), el=(tag,attrs={},parent)=>{const n=document.createElement(tag);Object.assign(n,attrs);parent?.append(n);return n};
const esc=v=>String(v??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const clamp=(v,a,b)=>Math.max(a,Math.min(b,v)), pad=(n,k=2)=>String(n).padStart(k,'0');
const clock=f=>[pad(Math.floor(f/2880)),pad(Math.floor(f/48)%60),pad(f%48)].join(':');
const $text=(id,s)=>$(id).textContent=s, on=(id,b)=>$(id).classList.toggle('on',!!b), click=(id,fn)=>$(id).onclick=fn;
function download(name,b){const a=el('a',{href:URL.createObjectURL(b),download:name},document.body);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(a.href),4500)}
function json(name,x){download(name+'.json',new Blob([JSON.stringify(x,null,2)],{type:'application/json'}))}
let timer;function toast(s){clearTimeout(timer);$text('toast',s);$('toast').hidden=false;timer=setTimeout(()=>$('toast').hidden=true,3700)}
function fatal(err){console.error(err);$('message').hidden=false;$text('message',err.message||String(err))}
async function boot(){
 const engine=episodeStudio(document.createElement('canvas'));
 window.arkies=engine;
 if(location.search.includes('render'))return;
 await fontReady;
 let P=fresh(),ep,f=0,actor=0,tab='Scene',view='Shots',zoom=false,orbit=null,rig=false,subs=true,playing=false,rate=1,muted=false,stats={},revisionKey='arkies.studio.autosave.v1',pending=false;
 const undo=[],redo=[],screen=$('screen'),audio=new Audio(),left=$('library'),right=$('inspector');
 let path='camera.dist',ease='smooth',origin=0,from=0,lineIndex=-1,audioOK=false;
 const shot=()=>at(ep.cuts,f),beat=()=>at(beats(ep),f),actorKey=p=>'actors.'+actor+'.'+p;
 const store=(k,v)=>{try{localStorage.setItem(k,JSON.stringify(v));return true}catch{return false}};
 function restore(k){try{return JSON.parse(localStorage.getItem(k))}catch{return null}}
 function autosave(){const ok=store(revisionKey,P);$text('saveState',ok?'Saved locally · r'+P.revision:'Export to keep changes');$('undo').disabled=!undo.length;$('redo').disabled=!redo.length}
 const snapshot=()=>({p:copy(P),f,actor});
 function remember(){undo.push(snapshot());if(undo.length>38)undo.shift();redo.length=0}
 function changed(rebuild=true,keepView=false){
  P.edits[ep.id]=ep;shot().edited=true;if(!keepView)orbit=null;
  if(ep.id==='E001'&&originalSound(ep)!==audioOK)initAudio();
  autosave();if(rebuild)refresh();else{paint();timeline()}
 }
 function mutate(fn,keepView=false){stop();remember();fn();changed(true,keepView)}
 function goBack(a,b){if(!a.length)return;stop();b.push(snapshot());const s=a.pop();P=s.p;openEpisode(P.active,s.f,s.actor);autosave()}
 function initAudio(){
  audio.pause();audio.removeAttribute('src');audioOK=originalSound(ep);if(audioOK)audio.src=ep.id==='SUN'?demo:recording;
  $('sound').disabled=!audioOK;$text('sound',audioOK?(muted?'Muted':'Audio'):'No mix');on('sound',audioOK&&!muted)
 }
 function openEpisode(id,t=0,i=0){
  stop();P.active=id;ep=getEpisode(P,id);engine.set(ep);f=clamp(t,0,ep.frames-1);actor=i;initAudio();
  orbit=null;lineIndex=-1;path='camera.dist';$('episode').value=id;$('clock').max=ep.frames-1;refresh();autosave()
 }
 function sync(){
  $text('play',playing?'Ⅱ':'▶︎');$('clock').value=f;$text('timecode',clock(f));$text('shotName',shot().label);
  $text('projectName',P.name);on('rig',rig);on('subs',subs);on('director',!orbit);
  $text('director',orbit?'Reset view':'Camera');$text('rate',rate+'×');$text('zoom',zoom?'Shot zoom':'Whole sequence');
  $text('epInfo',`${ep.cuts.length} cuts   ·   ${(ep.frames/48).toFixed(2)} s   ·   48 fps`);
  $text('range',zoom?clock(shot().start)+' – '+clock(shot().end):'0 — '+(ep.frames-1)+' f');
  $('split').disabled=f===shot().start;
 }
 function draw(){
  pending=false;const w=playing?270:Math.min(648,Math.max(324,Math.round(screen.clientHeight*.79)));
  try{
   stats=engine.draw(f,{width:w,height:Math.round(w*16/9),target:screen,rig,actor,subtitles:subs,camera:orbit});
   $('message').hidden=!shot().unassigned;
   if(shot().unassigned)$text('message','Script only · Stage this shot from Scene');
   if(tab==='QA')qa();
  }catch(err){playing=false;audio.pause();fatal(err)}
 }
 function paint(){if(!pending){pending=true;requestAnimationFrame(draw)}}
 function refresh(){actor=clamp(actor,0,Math.max(0,shot().actors.length-1));sync();browser();inspect();timeline();paint()}
 function seek(n,manual=true){
  if(manual)stop();const before=shot(),old=at(lines(ep),f);f=clamp(Math.round(n)||0,0,ep.frames-1);
  if(shot()!==before){actor=0;lineIndex=-1;orbit=null;path='camera.dist';refresh()}
  else{if(!playing||old!==at(lines(ep),f)){if(tab==='Dialogue')lineIndex=-1;inspect()}sync();timeline();paint()}
 }
 function stop(){playing=false;audio.pause();$text('play','▶︎')}
 function animate(t){
  if(!playing)return;
  const n=from+Math.floor((t-origin)*.048*rate);
  if(n>=ep.frames){stop();seek(ep.frames-1);return}
  if(n!==f)seek(n,false);requestAnimationFrame(animate)
 }
 function play(){
  if(playing){stop();inspect();return}
  if(f>=ep.frames-1)seek(0);playing=true;from=f;origin=performance.now();
  if(audioOK&&!muted){audio.currentTime=f/48;audio.playbackRate=rate;audio.play().catch(()=>toast('Audio playback was blocked'))}
  sync();requestAnimationFrame(animate)
 }
 function tabs(id,labels,active,fn){const box=$(id);box.replaceChildren();for(const k of labels)btn(box,k,()=>fn(k),active===k?'on':'')}
 function btn(box,text,fn,className=''){return el('button',{type:'button',textContent:text,onclick:fn,className},box)}
 const row=box=>el('div',{className:'row'},box);
 const hint=(s,box=right)=>el('p',{className:'hint',textContent:s},box);
 function options(vals,v){return vals.map(x=>{const [id,label]=Array.isArray(x)?x:[x,x];return `<option value="${esc(id)}" ${String(id)===String(v)?'selected':''}>${esc(label)}</option>`}).join('')}
 function browser(){
  tabs('browser',['Shots','Script','Models','Canon'],view,k=>{view=k;browser()});
  const prev=left.scrollTop;left.replaceChildren();
  if(view==='Shots'){
   ep.cuts.forEach((s,i)=>{
    const b=btn(left,'',()=>{seek(s.start);$('left').classList.remove('open')},'clip'+(s===shot()?' on':''));
    b.innerHTML=`<span class="idx">${pad(i+1)}</span><div><strong>${esc(s.label)}</strong><small>${clock(s.start)}  ·  ${s.unassigned?'Unassigned':esc(s.environment)}</small></div>`;
   });
   left.scrollTop=prev;const n=left.querySelector('.on');if(n&&(n.offsetTop<left.scrollTop||n.offsetTop+n.clientHeight>left.scrollTop+left.clientHeight))n.scrollIntoView({block:'nearest'})
  }else if(view==='Models'){
   const present=shot().actors;
   el('h4',{textContent:'Model library'},left);
   hint('Select a 3D model to inspect its design or stage it in this cut.',left);
   for(const id of characterIds){
    const spec=characterSpec(id),a=present.findIndex(a=>a.id===id);
    const b=btn(left,'',()=>modelDialog(id,a),'clip');
    const palette=el('span',{className:'sample'},b);
    for(const v of [spec.hair,spec.vest,spec.wrap??spec.sash,spec.dhoti]){
     const x=el('i',{},palette);x.style.background='#'+v.toString(16).padStart(6,'0')
    }
    const title=el('div',{},b);
    el('strong',{textContent:spec.label},title);el('small',{textContent:a<0?'View model sheet':'On stage · '+(a+1)},title);
   }
   el('h4',{textContent:'Other script roles'},left);
   hint('Reference entries only. These roles have no model assigned.',left);
   const other=bible.characters.filter(v=>!characterIds.includes(v.id));
   const select=el('select',{innerHTML:options(other.map(v=>[v.id,v.name]),other[0].id),ariaLabel:'Story role'},left);
   const detail=el('div',{},left);
   const describe=()=>{
    const role=other.find(r=>r.id===select.value);
    detail.replaceChildren();
    for(const t of [role.storyProfile?.Role,role.design?.look,role.voice?.direction,role.source])if(t)hint(t,detail)
   };select.onchange=describe;describe();
  }else if(view==='Script'){
   for(const s of ep.scenes){
    el('h4',{textContent:'Scene '+s.scene+' • '+s.location},left);
    for(const b of s.shots){
     btn(left,b.beat+'  '+clock(b.start),()=>{seek(b.start);$('left').classList.remove('open')},'clip'+(b===beat()?' on':''));
     el('p',{textContent:b.action},left);
     for(const l of b.dialogue)btn(left,l.speaker_te+' · '+l.text_te,()=>{tab='Dialogue';seek(l.start);$('left').classList.remove('open');$('right').classList.add('open')},'clip')
    }
   }left.scrollTop=prev
  }else{
   el('h3',{textContent:ep.title_te||ep.title},left);hint(ep.continuity||'Outside series canon.',left);
   const state={};for(const e of rollout.events)if(ep.number&&e.shot<=beat().id)state[e.key]=e;
   for(const [k,v] of Object.entries(state)){el('h4',{textContent:k+' · '+v.shot},left);hint(v.value,left)}
   hint('Selected milestones only. See the continuity file for source conflicts.',left);left.scrollTop=prev
  }
 }
 function setting(box,name,p,type,fallback,fn){
  const b=shot(),o=evaluate(b,f),v=read(o,p)??fallback;
  const l=el('label',{className:path===p?'active':''},box),caption=el('span',{textContent:name+(b.keys[p]?.length?' ◆':'')},l);
  const set=(x,rerender=true)=>{
   if(fn){fn(x);return}
   if(typeof x==='number'&&!Number.isFinite(x))return;
   if(b.keys[p]?.length)key(b,p,f-b.start,x,ease);else write(b,p,x);changed(rerender)
  };
  if(type?.range){
   const sp=el('div',{},l),[min,max,step=1]=type.range;
   const r=el('input',{type:'range',min,max,step,value:v,title:name},sp);
   const n=el('input',{type:'number',min,max,step,value:+Number(v).toFixed(3),title:name},sp);
   caption.title='Select curve for '+name;
   const select=()=>{path=p;right.querySelectorAll('label.active').forEach(s=>s.classList.remove('active'));l.classList.add('active');timeline()};
   caption.onclick=e=>{e.preventDefault();select();tab='Curves';inspect()};
   for(const c of [r,n]){
    c.onfocus=select;c.onpointerdown=select;
    c.oninput=()=>{if(c.value==='')return;stop();if(!c.dataset.edit){remember();c.dataset.edit='1'}
     const x=clamp(+c.value,min,max);(c===r?n:r).value=x;set(x,false)};
    c.onchange=()=>{c.dataset.edit='';n.value=r.value;sync();if(tab==='Curves')inspect()}
   }
  }else{
   const c=Array.isArray(type)?el('select',{innerHTML:options(type,v)},l):el('input',{type,value:v??''},l);
   if(type==='checkbox')c.checked=!!v;
   c.onchange=()=>{stop();remember();set(type==='checkbox'?c.checked:c.value)}
  }
 }
 const field=(...args)=>setting(right,...args),num=(title,p,v,...a)=>field(title,p,{range:a},v);
 function section(t){el('h4',{textContent:t},right)}
 function inspect(){
  const y=right.scrollTop;right.replaceChildren();tabs('panels',['Scene','Cast','Pose','Camera','Light & FX','Dialogue','Curves','QA'],tab,t=>{tab=t;right.scrollTop=0;inspect()});
  const s=shot(),o=evaluate(s,f),a=o.actors[actor],who=actorKey,cur=beat();
  if(['Cast','Pose'].includes(tab)&&a){
   const b=row(right);s.actors.forEach((q,i)=>btn(b,characterSpec(q.id).label,()=>{actor=i;inspect();paint()},i===actor?'on':''))
  }
  if(tab==='Scene'){
   el('h3',{textContent:s.label},right);hint(cur.action);field('Shot name','label','text','');
   field('Location','environment',PLACES.map(l=>[l.id,l.label]),'terrace',x=>{s.environment=x;s.night=x==='pond'?1:0;changed()});
   if(s.unassigned){hint('The script is intact. Choose a set and cast before rendering.');btn(right,'Use this set as an empty shot',()=>mutate(()=>s.unassigned=false))}
   section('On stage');s.actors.forEach((a,i)=>btn(right,characterSpec(a.id).label+'  /  '+a.motion,()=>{actor=i;tab='Cast';inspect()},'clip'));
   const b=row(right),select=el('select',{innerHTML:options(characterIds.map(x=>[x,characterSpec(x).label]),'krishna')},b);
   btn(b,'＋ Actor',()=>mutate(()=>{actor=s.actors.length;s.actors.push({id:select.value,motion:'idle',x:actor*195,z:0,yaw:0});s.unassigned=false;tab='Cast'})).disabled=s.actors.length>=8;
   section('Source direction');hint(cur.camera||'Original lens path');hint(cur.audio||'');btn(right,'Restore episode direction',()=>{if(confirm('Restore the entire episode including dialogue? Undo remains available.')){remember();delete P.edits[ep.id];openEpisode(ep.id,f)}});
  }
  if(tab==='Cast'||tab==='Pose'){
   if(!a){hint('Add an actor under Scene to begin.');return}
   const spec=characterSpec(a.id);
   if(tab==='Cast'){
    field('Model',who('id'),characterIds.map(x=>[x,characterSpec(x).label]),a.id,x=>{s.actors[actor].id=x;delete s.actors[actor].palette;changed()});
    hint(spec.source);btn(right,'Model sheet',()=>modelDialog(a.id,actor));
    field('Motion',who('motion'),MOTIONS,'idle');field('Expression',who('expression'),EXPRESSIONS,'neutral');field('Hands',who('hand'),HANDS,'auto');
    num('Speed',who('speed'),1,.05,2.5,.05);num('Start frame',who('offset'),0,0,7200);field('Root motion',who('root'),'checkbox',true);
    field('Blend from',who('fromMotion'),[['','None'],...MOTIONS],'');num('Blend',who('blend'),1,0,1,.01);
    section('Transform');for(const [p,title,limit] of [['x','Across',2200],['z','Depth',3000],['yaw','Facing',360]])num(title,who(p),0,-limit,limit);
    section('Wardrobe');for(const p of (spec.wrap?['vest','dhoti','sash','wrap']:['vest','dhoti','sash']))field(p,who('palette.'+p),'color','#'+spec[p].toString(16).padStart(6,'0'));
    if(a.id==='krishna')field('Seal thread',who('thread'),'checkbox',ep.id!=='SUN');
    btn(right,'Remove actor',()=>mutate(()=>{s.actors.splice(actor,1);const keys={};for(const [k,v]of Object.entries(s.keys)){const m=k.match(/^actors\.(\d+)\./);if(!m||+m[1]<actor)keys[k]=v;else if(+m[1]>actor)keys[k.replace(/^actors\.\d+/, 'actors.'+(+m[1]-1))]=v}s.keys=keys;
      for(const [obj,name] of [[s.camera,'focus'],[s,'emitter']]){
       if(obj[name]===actor)delete obj[name];else if(obj[name]>actor)obj[name]--;
      }actor=0;path='camera.dist'}));
   }else{
    field('Expression',who('expression'),EXPRESSIONS,'neutral');field('Hand pose',who('hand'),HANDS,'auto');
    for(const p of ['headYaw','headPitch','headRoll','lean'])num(p,who(p),0,-38,38);
    for(const p of ['gazeX','gazeY'])num(p,who(p),0,-1,1,.02);
    field('Mouth',who('viseme'),[['','Auto'],...VISEMES],'');num('Open',who('mouth'),0,0,1,.01);
    hint('Spoken dialogue drives the mouth during a line.');field('Ignore line',who('mute'),'checkbox',false);
    section('IK target • actor space');field('Control',who('ikSide'),[['off','Off'],['Near','Left wrist'],['Far','Right wrist'],['NearFoot','Left ankle'],['FarFoot','Right ankle']],'off',x=>{const a=s.actors[actor],foot=x.endsWith('Foot');Object.assign(a,{ikSide:x,ikX:(x.startsWith('Near')?1:-1)*(foot?27:90),ikY:foot?22:395,ikZ:foot?0:82});changed()});
    if(a.ikSide&&a.ikSide!=='off'){num('X',who('ikX'),90,-240,240);num('Y',who('ikY'),395,0,655);num('Z',who('ikZ'),82,-225,225)}
    section('Individual fingers');
    for(const side of ['Near','Far']){const q='fingers.'+side;if(!a.fingers?.[side])btn(right,'Edit '+(side==='Near'?'left':'right'),()=>mutate(()=>write(s,who(q),[.18,.17,.15,.28,.18])));else{
     section(side==='Near'?'Left':'Right');['Index','Middle','Ring','Little','Thumb'].forEach((n,i)=>num(n,who(q+'.'+i),.15,0,1,.01));btn(right,'Restore hand motion',()=>mutate(()=>{delete s.actors[actor].fingers[side];for(const k of Object.keys(s.keys))if(k.startsWith(who(q)))delete s.keys[k]}))
    }}
   }
  }

  if(tab==='Camera'){
   el('h3',{textContent:'Lens & framing'},right);
   if(orbit){hint('Preview orbit is temporary.');btn(right,'Apply orbit',()=>mutate(()=>{Object.assign(s.camera,orbit);for(const p of ['az','el','dist'])delete s.keys['camera.'+p]}));btn(right,'Revert view',()=>{orbit=null;refresh()})}
   const distances={full:1390,portrait:592,face:297,feet:430,hand:255,wrist:214,chest:690,fixed:1400,director:1400};
   field('Framing','camera.mode',Object.keys(distances),'full',x=>{
    s.camera.mode=x;s.camera.dist=distances[x];s.camera.x=0;s.camera.y=x==='fixed'?290:0;s.camera.z=0;
    for(const k of ['x','y','z','dist'])delete s.keys['camera.'+k];changed()
   });
   if(o.camera.mode!=='director'){
    if(s.actors.length&&o.camera.mode!=='fixed')field('Follow','camera.focus',s.actors.map((a,i)=>[i,characterSpec(a.id).label]),0,v=>{s.camera.focus=+v;changed()});
    if(o.camera.mode==='hand')field('Hand','side',[['Near','Left'],['Far','Right']],'Far');
    num('Azimuth','camera.az',0,-360,360);num('Elevation','camera.el',4,-65,88);num('Distance','camera.dist',1370,90,3900);num('Lens °','camera.fov',33,13,75);num('Roll °','camera.roll',0,-90,90,.1);
    num('Defocus','camera.defocus',0,0,14,.25);
    num('Focus offset','camera.focusOffset',0,-1500,2000,1);
    if(o.camera.defocus>0)hint('Focus follows the aim point. Negative offsets pull focus toward the camera.');
    for(const p of ['x','y','z'])num('Aim '+p.toUpperCase(),'camera.'+p,0,-1660,1660);
    hint('Select a parameter name to edit its keyframes. Drag the image to orbit.');
   }else hint('The Sunforge director lens follows the original motion clock.')
  }
  if(tab==='Light & FX'){
   num('Exposure','light',0,-1.8,1.3,.02);num('Key angle','sun',0,-180,180);num('Night','night',s.environment==='pond'?1:0,0,1,.01);num('Wind','wind',1,0,2,.01);
   field('Effect','fx',FX,'none');num('Intensity','power',.7,0,1.5,.01);num('Bloom','bloom',0,0,1.5,.01);
   field('Emitter','side',[['Far','Right hand'],['Near','Left hand']],o.actors[o.emitter??o.camera.focus??0]?.motion==='sword'?'Near':'Far');
   if(s.actors.length)field('Actor','emitter',s.actors.map((a,i)=>[i,characterSpec(a.id).label]),o.camera.focus||0,v=>{s.emitter=+v;changed()});
   if(s.environment==='courtyard'){
    section('Testing ceremony');num('Blue light','stoneGlow',0,0,1,.01);num('Dust','streak',0,0,1,.01);num('Reveal','prints',0,0,1,.01);
    field('Results','board','checkbox',true);field('Register','register','checkbox',false);num('Dash','dash',0,0,1,.01)
   }
   hint('Strike uses the four Sunforge impact windows. Glimmer follows the seal. Blade follows the selected hand.');
  }
  if(tab==='Dialogue'){
   const all=lines(ep),active=at(all,f)||all.find(l=>l.start>f)||all.at(-1);
   if(lineIndex<0||lineIndex>=all.length)lineIndex=all.indexOf(active);
   const l=all[lineIndex];
   if(l){
    el('select',{innerHTML:options(all.map((l,i)=>[i,clock(l.start)+' '+l.speaker_te+' '+l.text_te]),lineIndex),onchange:x=>{const v=+x.target.value;seek(all[v].start);lineIndex=v;inspect()}},right);
    section(l.speaker_te+' • '+l.characterId);
    const textArea=el('textarea',{value:l.text_te,lang:'te',ariaLabel:'Dialogue'},right);
    textArea.onchange=()=>{if(!textArea.value.trim())return;mutate(()=>l.text_te=textArea.value.trim())};
    for(const [p,title] of [['start','In frame'],['end','Out frame']]){
     const label=el('label',{textContent:title},right);
     const i=el('input',{type:'number',value:l[p]},label);
     i.onchange=()=>{const v=+i.value,lo=p==='start'?all[lineIndex-1]?.end??0:l.start+1,hi=p==='end'?all[lineIndex+1]?.start??ep.frames:l.end-1;
      if(!Number.isInteger(v)||v<lo||v>hi){i.value=l[p];toast('Use a frame between '+lo+' and '+hi);return}mutate(()=>l[p]=v)}
    }
    section('Subtitle override');
    el('textarea',{value:l.caption??'',placeholder:'Leave empty to follow dialogue',onchange:x=>mutate(()=>{const t=x.target.value.trim();if(t)l.caption=t;else delete l.caption})},right);
    const lab=el('label',{textContent:'Screen Y'},right);
    el('input',{type:'range',min:.1,max:.92,step:.01,value:l.y??.85,onchange:x=>mutate(()=>l.y=+x.target.value)},lab);
    btn(right,'Go to line',()=>seek(l.start));
    btn(right,'Remove line',()=>mutate(()=>{const b=beats(ep).find(x=>x.dialogue.includes(l));b.dialogue.splice(b.dialogue.indexOf(l),1);lineIndex=-1}));
   }
   const b=row(right),cast=el('select',{innerHTML:options([...new Set([...characterIds,'narrator',...all.map(l=>l.characterId)])],'krishna')},b);
   const tx=el('textarea',{placeholder:'New Telugu line at playhead',lang:'te'},right);
   btn(right,'Insert line',()=>{
    const end=Math.min(cur.end,f+120,all.find(l=>l.start>=f)?.start??ep.frames);
    if(at(all,f)||end-f<6||!tx.value.trim()){toast('Enter text and choose a gap of at least six frames');return}
    const id=cast.value;mutate(()=>{cur.dialogue.push({id:cur.id+'_A'+f,start:f,end,characterId:id,speaker_te:all.find(l=>l.characterId===id)?.speaker_te||id,text_te:tx.value.trim()});cur.dialogue.sort((a,b)=>a.start-b.start);lineIndex=-1})
   });
   section('Sound cues');const box=row(right),kind=el('select',{innerHTML:options(['step','swish','impact','strike','bell','pluck','heartbeat','spark','thunder','water','cloth','hum'],'step')},box);
   if(ep.id!=='SUN')btn(box,'＋ Cue',()=>mutate(()=>ep.audioCues.push({at:f,kind:kind.value,gain:.7,pan:0})));else box.remove();
   for(const [i,x]of ep.audioCues.entries()){const box=row(right);btn(box,clock(x.at)+' '+x.kind,()=>seek(x.at));btn(box,'Delete',()=>mutate(()=>ep.audioCues.splice(i,1)))}
   hint('Preview uses the original mix while the spoken script and timing match. Text and timing changes require voice takes. Added sound cues are mixed on CPU export.');
  }
  if(tab==='Curves'){
   const attrs=['camera.az','camera.el','camera.dist','camera.fov','camera.roll','camera.defocus','camera.focusOffset','bloom','camera.x','camera.y','camera.z','light','sun','night','wind','power','stoneGlow','prints','streak','dash',...s.actors.flatMap((a,i)=>['x','z','yaw','speed','headYaw','headPitch','headRoll','lean','gazeX','gazeY','grip','mouth','blink','blend','ikX','ikY','ikZ'].map(p=>'actors.'+i+'.'+p)),...Object.keys(s.keys)];
   if(!attrs.includes(path)&&!Number.isFinite(read(o,path)))path='camera.dist';
   el('select',{innerHTML:options([...new Set([path,...attrs])],path),onchange:e=>{path=e.target.value;inspect();timeline()}},right);
   const g=el('canvas',{id:'graph'},right);
   const ks=s.keys[path]||[],t=f-s.start,idx=ks.findIndex(k=>k.f===t);
   const b=row(right),v=el('input',{type:'number',step:'any',ariaLabel:'Key value',value:+Number(read(o,path)??(path==='camera.fov'?33:path.endsWith('.speed')?1:0)).toFixed(4)},b);
   const e=el('select',{innerHTML:options(['smooth','linear','hold'],ks[idx]?.ease??ease),onchange:()=>ease=e.value},b);
   btn(right,idx<0?'Add key':'Update key',()=>{if(v.value==='')return;mutate(()=>key(s,path,t,+v.value,e.value))},'hot');
   if(idx>=0)btn(right,'Delete key',()=>mutate(()=>{ks.splice(idx,1);if(!ks.length)delete s.keys[path]}));
   hint('Select a diamond or scrub the curve. Easing controls the interval that follows each key.');
   for(const k of ks)btn(right,'◆  '+clock(s.start+k.f)+'    '+Number(k.v.toFixed(3))+'  ·  '+k.ease,()=>seek(s.start+k.f),'clip'+(k.f===t?' on':''));
   requestAnimationFrame(()=>graph(g,ks,s,t))
  }
  if(tab==='QA')qa();
  right.scrollTop=y
 }
 function qa(){
  const s=info(ep);
  right.innerHTML=`<h3>Frame ${f}</h3><dl>${[['WebGL',engine.stage.renderer.getContext().getParameter(7938).split(' (')[0]],['Actors',stats.actors],['Positions',stats.verts?.toLocaleString()],['Bones',stats.bones],['Triangles',stats.triangles?.toLocaleString()],['Preview',screen.width+' × '+screen.height],['Unassigned cuts',s.unassigned.length],['Original audio',audioOK?'Available':'Missing or edited']].map(([n,v])=>'<dt>'+n+'</dt><dd>'+esc(v)+'</dd>').join('')}</dl>`;
  hint(stats.warnings?.join(' • ')||'No live warnings on this frame. Check contacts and silhouettes in motion.');
  btn(right,'Export frame QA',()=>json(ep.id+'_f'+f,{...info(ep),stats}));
  section('Interchange');btn(right,'Save pose GLB',()=>{stop();draw();download(ep.id+'_f'+f+'.glb',engine.stage.exportPose())}).disabled=!stats.actors;
  hint('Static vertex-coloured mesh. Export this cut as PC2 with the Blender tools in the source package.');
 }
 function ctx(canvas){
  const w=canvas.clientWidth,h=canvas.clientHeight,dpr=Math.min(2,devicePixelRatio);canvas.width=w*dpr;canvas.height=h*dpr;const c=canvas.getContext('2d');c.scale(dpr,dpr);c.font='10px Manrope';return [c,w,h]
 }
 function graph(g,ks,s,t){
  const [c,w,h]=ctx(g);if(!w)return;const n=Math.max(s.end-s.start-1,1),x=a=>10+(w-20)*a/n;
  const a=ks.map(k=>k.v),lo=Math.min(...a),hi=Math.max(...a),y=v=>hi===lo?h/2:h-16-(h-32)*(v-lo)/(hi-lo);
  c.strokeStyle='#333540';for(let j=1;j<6;j++){c.beginPath();c.moveTo(0,j*h/6);c.lineTo(w,j*h/6);c.stroke()}
  if(ks.length){c.beginPath();for(let i=0;i<w;i++)c.lineTo(x(i*n/(w-1)),y(sample(ks,i*n/(w-1))));c.strokeStyle='#a1d7d3';c.lineWidth=2;c.stroke();
   c.fillStyle='#ffca8c';for(const k of ks){c.save();c.translate(x(k.f),y(k.v));c.rotate(.785);c.fillRect(-4,-4,8,8);c.restore()}}
  else{c.fillStyle='#a8abbc';c.fillText('Add a key to begin',16,30)}
  c.fillStyle='#ec9c61';c.fillRect(x(t),0,1,h);
  g.onpointerdown=e=>{const p=e.clientX-g.getBoundingClientRect().left;seek(s.start+(ks.find(k=>Math.abs(x(k.f)-p)<8)?.f??clamp(Math.round((p-10)*n/(w-20)),0,n)))}
 }
 function timeline(){
  const g=$('timeline'),[c,w,h]=ctx(g),s=shot(),a=zoom?s.start:0,b=zoom?s.end:ep.frames;
  if(!w||!h)return;const X=t=>clamp((t-a)/(b-a)*w,0,w),mid=h*.52;
  c.fillStyle='#12141b';c.fillRect(0,0,w,h);
  for(let i=0;i<w/85;i++){const t=a+Math.round((b-a)*i/Math.ceil(w/85));c.fillStyle='#9d9ead';c.fillText(clock(t),X(t)+4,11);c.fillStyle='#383a46';c.fillRect(X(t),14,1,h-14)}
  for(const [i,b]of ep.cuts.entries()){
   const x=X(b.start),d=X(b.end)-x;if(d<=0)continue;
   c.fillStyle=b.unassigned?'#393844':b===s?'#865533':i%2?'#383855':'#434063';c.fillRect(x+1,17,Math.max(d-2,1),mid-19);
   if(d>22&&mid>28){c.save();c.beginPath();c.rect(x,17,d-2,mid-19);c.clip();c.fillStyle='#f3ece6';c.fillText(pad(i+1)+'  '+b.label,x+6,mid*.5+12);c.restore()}
  }
  for(const l of lines(ep)){c.fillStyle='#558d8c';c.fillRect(X(l.start),mid+1,Math.max(0,X(l.end)-X(l.start)-1),h*.12)}
  if(ep.id==='E001'&&audioOK||peaks&&ep.id==='SUN'){
   const samples=ep.id==='E001'?wave.peaks:peaks;c.fillStyle='#9cc9c1';
   for(let i=0;i<w;i+=2){const k=Math.floor(a+(b-a)*i/w);const z=Math.max(1,Math.min(1,Math.sqrt(samples[k]||0))*h*.14);c.fillRect(i,h*.833-z,1,2*z)}
  }
  c.fillStyle='#ffce96';for(const k of s.keys[path]||[]){c.save();c.translate(X(s.start+k.f),mid-6);c.rotate(.785);c.fillRect(-3,-3,6,6);c.restore()}
  c.fillStyle='#ffb15f';const p=X(f);c.fillRect(p,0,1.6,h);c.fillRect(p-4,0,9,5);
  g.onpointerdown=e=>{g.setPointerCapture(e.pointerId);const move=ev=>seek(clamp(a+(ev.clientX-g.getBoundingClientRect().left)/w*(b-a),a,b-1));move(e);g.onpointermove=move};
  g.onpointerup=g.onlostpointercapture=()=>g.onpointermove=null
 }

 function modal(name){
  stop();$text('heading',name);const d=$('dialog');if(!d.open)d.showModal();const box=$('modal');box.replaceChildren();return box
 }
 function modelDialog(id,index){
  const spec=characterSpec(id), entry=bible.characters.find(c=>c.id===id);
  const b=modal(spec.label);
  const actorSpec=index<0?{id}:copy(evaluate(shot(),f).actors[index]);
  if(index>=0&&id==='krishna')actorSpec.thread??=ep.id!=='SUN';
  const vanish=()=>$('dialog').close();
  hint((entry?.design?.look||spec.source),b);
  if(entry?.design?.costume)hint(entry.design.costume,b);
  if(entry?.voice?.direction)hint('Voice · '+entry.voice.direction,b);
  const buttons=row(b);
  if(index>=0)btn(buttons,'Edit this actor',()=>{
   vanish();actor=index;tab='Cast';$('left').classList.remove('open');$('right').classList.add('open');refresh()
  });
  else btn(buttons,'Add to shot',()=>{
   vanish();$('left').classList.remove('open');$('right').classList.add('open');
   mutate(()=>{const c=shot();actor=c.actors.length;c.actors.push({id,motion:'idle',x:actor*195,z:0,yaw:0});c.unassigned=false;tab='Cast'})
  }).disabled=shot().actors.length>=8;
  const info=hint('Render four views, twelve expressions, four Telugu sounds and eight hand poses. Uses the selected wardrobe.',b);
  const capture=btn(buttons,'Render sheet',async()=>{
   capture.disabled=true;
   const d=$('dialog');
   const stillHere=()=>d.open&&info.isConnected;
   try{
    const result=await contactSheet(engine,actorSpec,(n,total)=>{
     if(!stillHere())return false;
     info.textContent='Rendering view '+Math.min(n+1,total)+' of '+total+'…';return true
    });
    if(!stillHere())return;
    info.textContent='28 views from the live rig. Full-body cameras use one scale for the cast.';
    const save=btn(buttons,'Save sheet',()=>result.toBlob(blob=>download('ARKIES_'+id+'_sheet.jpg',blob),'image/jpeg',.96),'hot');
    result.className='model-sheet';b.append(result);capture.remove();save.focus()
   }catch(error){
    if(stillHere()){info.textContent=error.message;capture.disabled=false}
   }finally{paint()}
  },'hot');
 }
 function manager(){
  const b=modal('Project manager');
  const name=el('input',{value:P.name,ariaLabel:'Project name'},b);
  const r=row(b);
  btn(r,'Rename',()=>{remember();P.name=name.value.trim()||P.name;autosave();sync();$('dialog').close()});
  btn(r,'New project',()=>{remember();P=fresh(name.value.trim()||'Untitled');openEpisode('PERF');$('dialog').close()});
  btn(r,'Import JSON',()=>$('upload').click());
  btn(r,'Save version',()=>{
   remember();P.revision++;const v=restore('arkies.versions')||[];
   if(!store('arkies.versions',[{date:new Date().toLocaleString(),project:P},...v.slice(0,5)])){toast('Local storage full. Download a copy.');return}
   autosave();manager()
  },'hot');
  hint('Autosave uses this browser. Download a project JSON to move between devices or keep a permanent copy.',b);
  btn(b,'Download project',()=>$('save').click());btn(b,'Export episode data',()=>json(ep.id+'_direction',ep));
  const v=restore('arkies.versions')||[];
  if(v.length)el('h4',{textContent:'Recent versions'},b);
  for(const snap of v)btn(b,snap.project.name+'  r'+snap.project.revision+' · '+snap.date,()=>{remember();P=validate(snap.project);openEpisode(P.active);$('dialog').close()},'clip')
 }
 function renderDialog(){
  const b=modal('Render queue');hint(window.ARKIES_LOCAL?'Export a still, or add ranges and start the local CPU renderer.':'Export a still or a queue file. Open the editor with python3 tools/launch_studio.py to render directly on this computer.',b);
  const field=(name,value,type='number')=>{const lab=el('label',{textContent:name},b);return type==='select'?el('select',{innerHTML:options(value,value[0][0])},lab):el('input',{type,value},lab)};
  const w=field('Size',[[540,'540 × 960'],[360,'360 × 640'],[720,'720 × 1280'],[1080,'1080 × 1920']],'select'),fps=field('Frames / s',[[24,24],[48,48]],'select');
  const start=field('First frame',zoom?shot().start:0),end=field('End exclusive',zoom?shot().end:ep.frames);
  const n=field('Output name',ep.id+'_'+pad(P.queue.length+1),'text');
  const status=hint('Frame numbers are always on the 48 Hz timeline. The CC setting controls the subtitle pass.',b);
  const r=row(b);
  btn(r,'Current frame',()=>{try{engine.draw(f,{width:+w.value,subtitles:subs});engine.composite.toBlob(blob=>download(ep.id+'_'+pad(f,4)+'.png',blob))}catch(e){status.textContent=e.message}});
  btn(r,'Queue shot',()=>{start.value=shot().start;end.value=shot().end;add()});
  function add(){
   let a=+start.value,z=+end.value,stem=n.value.trim();
   if(!/^[A-Za-z0-9_-]{1,80}$/.test(stem)||P.queue.some(j=>j.name.toLowerCase()===stem.toLowerCase()))return status.textContent='Use 1–80 unique filename characters with letters, digits, dashes or underscores.';
   if(!Number.isInteger(a)||!Number.isInteger(z)||a<0||z>ep.frames||z<=a)return status.textContent='Check the frame range.';
   if(info(ep).unassigned.some(([x,y])=>x<z&&y>a))return status.textContent='Assign all shots in this range before queueing.';
   remember();P.queue.push({name:stem,episodeId:ep.id,width:+w.value,fps:+fps.value,start:a,end:z,subtitles:subs});autosave();renderDialog()
  }
  btn(r,'Add range',add,'hot');
  P.queue.forEach((j,i)=>{const q=row(b);hint(`${j.name} · ${j.start}–${j.end-1} · ${j.width}p / ${j.fps} fps`,q);btn(q,'Remove',()=>{remember();P.queue.splice(i,1);autosave();renderDialog()})});
  if(P.queue.length){
   btn(b,'Download queue.json',()=>json('queue',{version:1,project:P,jobs:P.queue}),'hot');
   if(!window.ARKIES_LOCAL)el('pre',{textContent:'python3 tools/render_studio.py --queue queue.json'},b)
  }
  localQueue(b,{version:1,project:P,jobs:P.queue});
 }
 click('project',manager);click('render',renderDialog);click('save',()=>json('ARKIES_r'+P.revision,P));click('close',()=>$('dialog').close());
 $('upload').onchange=async e=>{try{const file=e.target.files?.[0];if(!file)return;const obj=JSON.parse(await file.text());const p=validate(obj.project||obj);remember();P=p;openEpisode(P.active);$('dialog').close()}catch(err){$('dialog').close();toast(err.message)}finally{e.target.value=''}};
 click('undo',()=>goBack(undo,redo));click('redo',()=>goBack(redo,undo));
 click('play',play);click('previous',()=>seek(ep.cuts[Math.max(0,ep.cuts.indexOf(shot())-1)].start));click('following',()=>seek(shot().end));click('next',()=>seek(f+1));click('back',()=>seek(f-1));
 click('rate',()=>{const run=playing;stop();rate=rate===1?.5:rate===.5?.25:1;sync();if(run)play()});
 click('sound',()=>{const run=playing;stop();muted=!muted;initAudio();if(run)play()});
 click('zoom',()=>{zoom=!zoom;sync();timeline()});click('max',()=>document.body.classList.toggle('focus'));
 click('subs',()=>{subs=!subs;sync();paint()});click('rig',()=>{rig=!rig;sync();paint()});
 click('director',()=>{if(orbit){orbit=null;sync();paint()}else{tab='Camera';inspect();$('right').classList.add('open');$('left').classList.remove('open')}});
 click('split',()=>mutate(()=>split(ep,f)));
 click('addKey',()=>{const c=shot(),x=read(evaluate(c,f),path);tab='Curves';$('right').classList.add('open');$('left').classList.remove('open');
  if(Number.isFinite(x))mutate(()=>key(c,path,f-c.start,x,ease));else inspect()});
 click('drawer',()=>{$('left').classList.toggle('open');$('right').classList.remove('open')});
 click('controls',()=>{$('right').classList.toggle('open');$('left').classList.remove('open')});
 $('episode').innerHTML=options(list.map(e=>[e.id,(e.number?pad(e.number,3)+' · ':'')+e.title]),'PERF');
 $('episode').onchange=e=>openEpisode(e.target.value);
 $('clock').onchange=e=>seek(+e.target.value);
 const pointers=new Map();
 function viewStart(){
  if(orbit)return;
  const m=evaluate(shot(),f).camera;orbit={...m};
  if(m.mode==='director'){const c=engine.stage.view,dir=c.getWorldDirection(new (c.position.constructor)()).negate();Object.assign(orbit,{mode:'full',dist:1440,az:Math.atan2(dir.x,dir.z)*180/Math.PI,el:Math.asin(dir.y)*180/Math.PI})}
 }
 screen.onpointerdown=e=>{stop();screen.setPointerCapture(e.pointerId);pointers.set(e.pointerId,[e.clientX,e.clientY]);$('left').classList.remove('open');$('right').classList.remove('open')};
 screen.onpointermove=e=>{if(!pointers.has(e.pointerId))return;
  const [x,y]=pointers.get(e.pointerId);viewStart();
  if(pointers.size===1){orbit.az-=(e.clientX-x)*206/screen.clientWidth;orbit.el=clamp(orbit.el+(e.clientY-y)*106/screen.clientHeight,-68,87)}
  else{const [a,b]=[...pointers].find(v=>v[0]!==e.pointerId)[1];orbit.dist=clamp(orbit.dist*Math.hypot(a-x,b-y)/Math.max(1,Math.hypot(a-e.clientX,b-e.clientY)),96,3890)}
  pointers.set(e.pointerId,[e.clientX,e.clientY]);sync();paint()
 };
 screen.onpointerup=screen.onpointercancel=screen.onlostpointercapture=e=>{pointers.delete(e.pointerId);if(tab==='Camera')inspect()};
 screen.onwheel=e=>{e.preventDefault();viewStart();orbit.dist=clamp(orbit.dist*Math.exp(e.deltaY*.0015),96,3890);sync();paint();if(tab==='Camera')inspect()};
 document.addEventListener('visibilitychange',()=>{if(document.hidden)stop()});
 window.addEventListener('keydown',e=>{
  if($('dialog').open||/INPUT|TEXTAREA|SELECT/.test(e.target.tagName))return;
  if(e.key==='Escape'){document.body.classList.remove('focus');$('left').classList.remove('open');$('right').classList.remove('open');return}
  const k=(e.metaKey||e.ctrlKey)?({z:e.shiftKey?'redo':'undo',y:'redo',s:'save'}[e.key.toLowerCase()]):({ArrowLeft:'back',ArrowRight:'next',' ':'play',k:'addKey'}[e.key]);
  if(k){e.preventDefault();$(k).click()}
 });
 new ResizeObserver(()=>{timeline();paint()}).observe($('plate'));
 try{const p=restore(revisionKey);if(p)P=validate(p);else P.active='PERF'}catch{P=fresh();P.active='PERF';toast('Previous data did not validate. Loaded defaults.')}
 openEpisode(P.active,P.active==='PERF'?48:0);
}
boot().catch(fatal);
import peaks from '../data/peaks.json' with {type:'json'};

