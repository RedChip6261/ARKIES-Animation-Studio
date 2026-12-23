import {writePose,createPen} from './writing.js';
import {graspPose} from './grasp.js';
import {optics} from './optics.js';
// Ensemble extension of Sunforge. The legacy createStage and its fixed shot path stay available.
import {T,V,rot,D,Weave} from './weave.js';
import {createDriver} from './driver.js';
import {portrait} from './portrait.js';
import {arms} from './arms.js';
import {wardrobe} from './costume.js';
import {vertexShader,fragmentShader,createStage} from './look.js';
import {skeletonView,poseGLB} from './model.js';
import {direct} from './lens.js';
import {buildWorld} from './terrace.js';
import {atmosphere} from './light.js';
import {createPlaces} from './places.js';
import {effects} from './effects.js';
import {perform} from './performance.js';
import {characterScale,threadAnchor} from './cast.js';
import {teluguVisemes,speechAt} from './speech.js';
import {at,lines,beats,evaluate} from '../studio/project.js';
import wave from '../audio/voices/E001.json' with {type:'json'};
const cues=new Map();
export function originalSound(e){
 const d=lines(e);
 return e.id==='SUN'||(e.id==='E001'&&d.length===wave.dialogue.length&&d.every((l,i)=>['characterId','text_te','start','end'].every(k=>l[k]===wave.dialogue[i][k])))
}
function mouth(line,f,master){
 if(!line)return {};
 let l=line;
 if(master){
  const a=wave.dialogue.find(d=>d.start===l.start);
  if(a?.phrases?.length)l=at(a.phrases,f);
  if(!l)return {viseme:'rest',mouth:0}
 }
 const key=l.text_te+(l.end-l.start);
 if(!cues.has(key))cues.set(key,teluguVisemes(l.text_te,(l.end-l.start)/48));
 const v=speechAt(cues.get(key),(f-l.start)/48);
 if(master)v.mouth*=.56+.44*(wave.activity[f]||0);
 return v;
}
export function company(canvas){
 const sun=canvas?createStage(canvas):{};
 const {renderer}=sun;
 const world=new T.Scene(),camera=new T.PerspectiveCamera(33,9/16,5,20000);
 world.background=new T.Color(0xf6cf9c);
 const uniforms={light:{value:V()},rim:{value:V()},torch:{value:V()},strength:{value:0},power:{value:1},castLight:{value:V(1,.43,.065)},nightfall:{value:0}};
 const fragment=fragmentShader.replace('uniform vec3 light;', 'uniform float power,nightfall;uniform vec3 castLight;uniform vec3 light;')
 .replace('vec3(1.,.43,.065)*(strength','castLight*(strength')
 .replace('vec4(c,1.)','vec4(c*power*mix(vec3(1.),vec3(.68,.78,1.06),nightfall),1.)');
 const ink=new T.ShaderMaterial({vertexShader,fragmentShader:fragment,uniforms,defines:{INK:1},side:T.BackSide});
 const paint=new T.ShaderMaterial({vertexShader,fragmentShader:fragment,uniforms});
 const troupe=new T.Group();world.add(troupe);
 const overlay=canvas&&skeletonView(world), flashes=canvas&&atmosphere(world,uniforms);
 const backdrop=canvas&&buildWorld(world,troupe,renderer), places=canvas&&createPlaces(world), fx=canvas&&effects(world);
 const pen=canvas&&createPen(world);
 const lensPass=canvas&&optics(renderer);
 const cache=new Map();
 let active=[],selected=null,original=false;
 function actor(id,key,thread,palette){
  const object=new T.Group(),skull=new T.Group(),driver=createDriver();
  object.name=id;object.add(skull);troupe.add(object);
  const geo=[];
  function piece(group,name,cap,dual=true){
   const b=new Weave(id+' • '+name,cap);geo.push(b);
   for(const material of dual?[ink,paint]:[paint]){
    const m=new T.Mesh(b.g,material);m.name=b.name;m.renderOrder=material===paint?2:1;m.frustumCulled=false;group.add(m)
   }return b;
  }
  const face=piece(skull,'portrait',62000),expression=piece(skull,'expression',9600,false),hands=piece(object,'arms',24000),fabric=piece(object,'costume',52000);
  const map=p=>p.clone().applyMatrix4(object.matrixWorld);
  function update(a,t,dialogue,c){
   const [sx,sy,sz]=characterScale(id);
   const o={...a,thread,character:id,stoneX:50/sx,stoneY:410/sy,stoneZ:180/sz,...dialogue};
   if(a.ikSide&&a.ikSide!=='off')o.ik={[a.ikSide]:[a.ikX??90,a.ikY??395,a.ikZ??82]};
   const k=perform(driver,Math.max(0,(t+(a.offset||0))),o);k.character=id;k.thread=!!thread;k.palette=palette;
   writePose(k,a,c);if(c.grasp)graspPose(k,a,c,t);
   portrait(face,expression,k);skull.position.copy(k.head);skull.quaternion.copy(k.headQ);
   wardrobe(fabric,k);arms(hands,k);
   object.visible=true;object.scale.set(sx,sy,sz);object.rotation.y=(a.yaw||0)*D;
   object.position.set(a.x||0,a.y||0,a.z||0);
   if(a.motion!=='sunforge'&&a.root!==false)object.translateZ(k.z*sz);
   object.updateMatrixWorld(true);
   const orientation=object.quaternion;
   const wk={...k,head:map(k.head),headQ:orientation.clone().multiply(k.headQ),z:a.motion==='sunforge'?k.z:0,
    legs:k.legs.map(l=>({...l,foot:map(l.foot),toe:orientation.clone().multiply(l.toe)})),
    arms:k.arms.map(l=>({...l,W:map(l.W),handQ:orientation.clone().multiply(l.handQ)}))};
   const arm=k.arms[c.side==='Near'?0:1],hand=map(arm.palm||V(-5*arm.side,-16,4).applyQuaternion(arm.handQ).add(arm.W));
   const knot=thread&&id==='krishna'?map(threadAnchor(k)):map(k.arms[1].W);
   return {id,action:a,k,wk,map,object,face:map(V(0,21,5).applyQuaternion(k.headQ).add(k.head)),hand,knot,
    scale:sy,chest:map(V(0,106,0).applyQuaternion(k.upper).add(k.root)),foot:map(k.legs[0].foot),verts:geo.reduce((n,g)=>n+g.n,0)};
  }
  return {key,object,update,dispose(){for(let b of geo)b.g.dispose();troupe.remove(object)}};
 }
 function draw(e,f,o={}){
  const w=o.width||360,h=o.height||Math.round(w*16/9);
  const shot=at(e.cuts,f),b=at(beats(e),f),line=at(lines(e),f);
  const c=evaluate(shot,f);if(o.camera)Object.assign(c.camera,o.camera);
  const age=f-shot.start+(c.offset||0);
  const warnings=[];
  const tag={shotId:(b?.id||e.id)+'-'+shot.start,frame48:f,warnings,cut:c.label};
  original=!!canvas&&e.id==='SUN'&&c.camera.mode==='director'&&!c.edited&&!o.camera&&e.cuts.length===1;
  if(original){
    const r=sun.draw(f,{width:w,height:h,mode:'film',effects:o.effects!==false&&c.fx==='strike',rig:o.rig});
    return {...tag,...r,bones:47,actors:1}
  }
  if(canvas&&(canvas.width!==w||canvas.height!==h))renderer.setSize(w,h,false);
  for(let v of cache.values())v.object.visible=false;
  const count={};active=[];
  const speaking=mouth(line,f,originalSound(e));
  if(c.unassigned)warnings.push('Unassigned shot');
  for(const a of c.actors){
   const thread=a.id==='krishna'&&(a.thread??e.id!=='SUN');
   const key=JSON.stringify([a.id,count[a.id]=(count[a.id]||0)+1,thread,a.palette]);
   if(!cache.has(key))cache.set(key,actor(a.id,key,thread,a.palette));
   const entry=cache.get(key);
   const node=entry.update(a,age,line?.characterId===a.id&&!a.mute?speaking:{},c);
   active.push(node);
   for(const r of node.k.report||[])warnings.push(a.id+' '+(typeof r==='string'?r:JSON.stringify(r)));
  }
  if(cache.size>9)for(const [k,v] of cache)if(!v.object.visible){v.dispose();cache.delete(k);if(cache.size<=9)break}
  const m=c.camera;
  selected=active[m.focus||0]||active[0];
  const k=selected?.wk??{f:0,t:0,head:V(0,-2000,0),z:0,legs:[],arms:[]};
  let look=V(0,290,0),dist=m.dist||1360,az=m.az??0,el=m.el??4;
  if(m.mode==='director'&&selected){
   const lens=direct(k,{});look=lens.look;dist=lens.dist;az=lens.a/D;el=lens.e/D
  }else if(m.mode==='fixed')look=V(0,0,0);
  else if(selected){
   if(m.mode==='full')look=selected.map(V(0,288,0));
   if(m.mode==='portrait')look=selected.face.clone().add(V(0,-45,0));
   if(m.mode==='face')look=selected.face.clone();
   if(m.mode==='hand')look=selected.hand.clone();
   if(m.mode==='wrist')look=selected.knot.clone();
   if(m.mode==='feet')look=selected.foot.clone().add(V(0,40,0));
   if(m.mode==='chest')look=selected.chest.clone();
  }
  look.add(V(m.x||0,m.y||0,m.z||0));
  const ray=V(0,0,1).applyQuaternion(rot(-el,az,0));camera.position.copy(look).addScaledVector(ray,dist);
  camera.aspect=w/h;camera.fov=m.fov||33;camera.updateProjectionMatrix();camera.lookAt(look);if(m.roll)camera.rotateZ(m.roll*D);camera.updateMatrixWorld();
  if(!canvas){
   // A CPU mesh bake and the WebGL stage use the same transforms, voice cues and camera.
   troupe.updateMatrixWorld(true);
   return {...tag,verts:active.reduce((n,a)=>n+a.verts,0),bones:active.length*47,actors:active.length,eye:camera.position.toArray(),look:look.toArray()};
  }
  const night=c.night??(c.environment==='pond'?1:0);
  uniforms.light.value.set(-.54,.72,.63).normalize().applyAxisAngle(V(0,1),((c.sun??0)+(c.environment==='terrace'?az:0))*D);
  uniforms.rim.value.set(.87,.44,-.53).normalize().applyAxisAngle(V(0,1),az*D);
  uniforms.power.value=2**(c.light||0);uniforms.nightfall.value=night;
  const enabled=o.effects!==false;
  const emitter=active[c.emitter??m.focus??0]||selected;
  const target=emitter?(c.fx==='glimmer'?emitter.knot:c.fx==='aura'?emitter.chest:emitter.hand):V();
  if(emitter)flashes(emitter.wk,camera,w,h,{effects:enabled&&c.fx==='strike'});
  else flashes({...k,arms:[{W:V(),side:1,handQ:new T.Quaternion()},{W:V(),side:-1,handQ:new T.Quaternion()}]},camera,w,h,{effects:false});
  uniforms.castLight.value.set(1,.43,.065);
  if(enabled&&c.stoneGlow>0){uniforms.torch.value.set(0,410,-171);uniforms.castLight.value.set(.09,.55,1);uniforms.strength.value=c.stoneGlow*.83}
  if(enabled&&emitter&&['glimmer','ember','mandala','blade','aura'].includes(c.fx)){
   uniforms.torch.value.copy(target);uniforms.strength.value=(c.power??1)*(c.fx==='glimmer'?.13:.46);
  }
  fx(enabled?c:{...c,fx:'none',power:0},camera,active,emitter,f,target);
  const env={...c,night,time:f/48,stoneGlow:enabled?c.stoneGlow:0};
  // Reset primary contact uniforms when a cut deliberately contains no cast.
  if(!selected)k.legs=[-1,1].map(s=>({foot:V(0,5000,0),toe:new T.Quaternion()}));
  pen(active,c);
  places.update(k,camera,env);
  backdrop(k,camera);
  const renderStats=lensPass(world,camera,w,h,m,dist,enabled?c.bloom:0);
  const tracked=active[o.actor??0]||selected;
  if(o.rig&&tracked){
   const markers={};for(let [n,bone] of Object.entries(tracked.k.B))markers[n]={getWorldPosition:()=>tracked.map(bone.getWorldPosition(V()))};
   for(let [n,bone] of Object.entries(tracked.k.B))if(bone.parent)markers[n].parent=markers[bone.parent.name];
   overlay(markers,true,renderer,camera);
  }
  const eye=camera.position;
  const hitSegment=(a,b,box,pad=4)=>{
   const mn=[box.min.x+pad,box.min.y+pad,box.min.z+pad],mx=[box.max.x-pad,box.max.y-pad,box.max.z-pad];
   if(mn[0]>=mx[0]||mn[1]>=mx[1]||mn[2]>=mx[2])return false;
   let t0=0.02,t1=0.96;const s=[a.x,a.y,a.z],d=[b.x-a.x,b.y-a.y,b.z-a.z];
   for(let i=0;i<3;i++){
    if(Math.abs(d[i])<1e-6){if(s[i]<mn[i]||s[i]>mx[i])return false}
    else{let u=(mn[i]-s[i])/d[i],v=(mx[i]-s[i])/d[i];if(u>v)[u,v]=[v,u];t0=Math.max(t0,u);t1=Math.min(t1,v);if(t0>t1)return false}
   }
   return true;
  };
  const touchingStone=active.some(a=>['stone','stoneOne','wipe','withdraw'].includes(a.action.motion));
  for(const b of places.bounds||[]){
   const rect=new T.Box3(V(...b.min),V(...b.max));
   if(rect.containsPoint(eye))warnings.push('Camera inside '+b.name);
   else if(!(touchingStone&&b.name==='Shakti Stone')){
    const targetPt=selected&&['face','portrait','chest'].includes(m.mode)?selected.face:look;
    if(hitSegment(eye,targetPt,rect))warnings.push('Camera occluded by '+b.name);
   }
  }
  if(selected&&['face','portrait','full','chest'].includes(m.mode)){
   const p=selected.face.clone().project(camera);
   if(Math.abs(p.x)>.96||Math.abs(p.y)>.97||p.z>=1)warnings.push('Check face framing');
  }
  const facts=active.map(a=>({id:a.id,plant:a.k.legs.map(l=>Math.abs(l.foot.y-21.99)<0.005),elbows:a.k.arms.map(l=>a.map(l.E).toArray()),knees:a.k.legs.map(l=>a.map(l.knee).toArray()),root:a.map(a.k.root).toArray(),headQ:a.k.headQ.toArray(),motion:a.action.motion,head:a.face.toArray(),wrist:a.knot.toArray(),feet:a.wk.legs.map(l=>l.foot.toArray()),palms:a.k.arms.map(l=>a.map(l.palm||l.W).toArray())}));
  return {...tag,...renderStats,verts:active.reduce((n,a)=>n+a.verts,0),bones:active.length*47,actors:active.length,poses:facts,eye:eye.toArray(),look:look.toArray()}
 }
 return {draw,renderer,exportPose:()=>poseGLB(original?sun.figure:troupe,'ARKIES'),get active(){return active},get original(){return original},get view(){return original?sun.camera:camera}};
}
