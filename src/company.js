import {stageEpisode2} from './episode2.js';
import {writePose,createPen} from './writing.js';
import {graspPose} from './grasp.js';
import {optics} from './optics.js';
import {createContactShadows} from './contactShadows.js';
import {animeVertexShader,animeFragmentShader} from './animeShader.js';
import {getQualityPreset,DEFAULT_QUALITY_LEVEL} from './quality.js';
// Ensemble extension of Sunforge. The legacy createStage and its fixed shot path stay available.
import {T,V,rot,D,Weave} from './weave.js';
import {createDriver} from './driver.js';
import {portrait} from './portrait.js';
import {arms} from './arms.js';
import {wardrobe} from './costume.js';
import {createStage} from './look.js';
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
function mouth(line,f,master,customWave){
 if(!line)return {};
 let l=line;
 const w=customWave|| (master?wave:null);
 if(w?.dialogue){
  const a=w.dialogue.find(d=>d.start===l.start||d.id===l.id);
  if(a?.phrases?.length)l=at(a.phrases,f);
  if(!l)return {viseme:'rest',mouth:0}
 }
 const key=l.text_te+(l.end-l.start);
 if(!cues.has(key))cues.set(key,teluguVisemes(l.text_te,(l.end-l.start)/48));
 const v=speechAt(cues.get(key),(f-l.start)/48);
 if(w?.activity)v.mouth*=.52+.48*(w.activity[f]||0);
 return v;
}
function makeShaderUniforms(shared,overrides={}){
 return {...shared,...overrides};
}
export function company(canvas){
 const sun=canvas?createStage(canvas):{};
 const {renderer}=sun;
 const world=new T.Scene(),camera=new T.PerspectiveCamera(33,9/16,5,20000);
 world.background=new T.Color(0xf6cf9c);
 const shared={
  light:{value:V()},
  rim:{value:V()},
  torch:{value:V()},
  strength:{value:0},
  power:{value:1},
  castLight:{value:V(1,.43,.065)},
  nightfall:{value:0},
  inkScale:{value:1.0},
  variableInk:{value:1.0},
  faceShadowControl:{value:1.0},
  ambientOcclusion:{value:1.0},
  fogDensity:{value:0.75},
  fogColor:{value:new T.Color(0xf6cf9c)},
 };
 const bodyUniforms=makeShaderUniforms(shared,{headWorld:{value:V()},isHead:{value:0},isHair:{value:0},actorScale:{value:1}});
 const inkBody=new T.ShaderMaterial({vertexShader:animeVertexShader,fragmentShader:animeFragmentShader,uniforms:bodyUniforms,defines:{INK:1},side:T.BackSide});
 const paintBody=new T.ShaderMaterial({vertexShader:animeVertexShader,fragmentShader:animeFragmentShader,uniforms:bodyUniforms});

 const troupe=new T.Group();world.add(troupe);
 const overlay=canvas&&skeletonView(world), flashes=canvas&&atmosphere(world,shared);
 const backdrop=canvas&&buildWorld(world,troupe,renderer), places=canvas&&createPlaces(world), fx=canvas&&effects(world);
 const pen=canvas&&createPen(world);
 const contactShadows=canvas&&createContactShadows(world,8);
 const lensPass=canvas&&optics(renderer);
 const cache=new Map();
 let active=[],selected=null,original=false;

 function actor(id,key,thread,palette){
  const object=new T.Group(),skull=new T.Group(),driver=createDriver();
  object.name=id;object.add(skull);troupe.add(object);
  const headU=makeShaderUniforms(shared,{headWorld:{value:V()},isHead:{value:1},isHair:{value:0},actorScale:{value:1}});
  const inkHead=new T.ShaderMaterial({vertexShader:animeVertexShader,fragmentShader:animeFragmentShader,uniforms:headU,defines:{INK:1},side:T.BackSide});
  const paintHead=new T.ShaderMaterial({vertexShader:animeVertexShader,fragmentShader:animeFragmentShader,uniforms:headU});
  const exprU=makeShaderUniforms(shared,{headWorld:{value:V()},isHead:{value:0},isHair:{value:0},actorScale:{value:1}});
  const paintExpr=new T.ShaderMaterial({vertexShader:animeVertexShader,fragmentShader:animeFragmentShader,uniforms:exprU});
  const geo=[];
  function piece(group,name,cap,inkMat,paintMat){
   const b=new Weave(id+' • '+name,cap);geo.push(b);
   const list=inkMat?[inkMat,paintMat]:[paintMat];
   for(const material of list){
    const m=new T.Mesh(b.g,material);m.name=b.name;m.renderOrder=material===paintMat?2:1;m.frustumCulled=false;group.add(m)
   }return b;
  }
  const face=piece(skull,'portrait',62000,inkHead,paintHead);
  const expression=piece(skull,'expression',9600,null,paintExpr);
  const hands=piece(object,'arms',24000,inkBody,paintBody);
  const fabric=piece(object,'costume',52000,inkBody,paintBody);
  const map=p=>p.clone().applyMatrix4(object.matrixWorld);
  function update(a,t,dialogue,c){
   const [sx,sy,sz]=characterScale(id);
   const o={...a,thread,character:id,stoneX:50/sx,stoneY:410/sy,stoneZ:180/sz,...dialogue};
   if(a.ikSide&&a.ikSide!=='off')o.ik={[a.ikSide]:[a.ikX??90,a.ikY??395,a.ikZ??82]};
   const k=perform(driver,Math.max(0,(t+(a.offset||0))),o);k.character=id;k.thread=!!thread;k.palette=palette;k.threadTightness=a.threadTightness||0;
   writePose(k,a,c);if(c.grasp)graspPose(k,a,c,t);
   portrait(face,expression,k);skull.position.copy(k.head);skull.quaternion.copy(k.headQ);
   wardrobe(fabric,k);arms(hands,k);
   object.visible=true;object.scale.set(sx,sy,sz);object.rotation.y=(a.yaw||0)*D;
   object.position.set(a.x||0,a.y||0,a.z||0);
   if(a.motion!=='sunforge'&&a.root!==false)object.translateZ(k.z*sz);
   object.updateMatrixWorld(true);
   const headWorldPos=map(k.head);
   headU.headWorld.value.copy(headWorldPos);
   headU.actorScale.value=sy;
   exprU.headWorld.value.copy(headWorldPos);
   exprU.actorScale.value=sy;
   const orientation=object.quaternion;
   const wk={...k,head:headWorldPos,headQ:orientation.clone().multiply(k.headQ),z:a.motion==='sunforge'?k.z:0,
    legs:k.legs.map(l=>({...l,foot:map(l.foot),toe:orientation.clone().multiply(l.toe)})),
    arms:k.arms.map(l=>({...l,W:map(l.W),handQ:orientation.clone().multiply(l.handQ)}))};
   const arm=k.arms[c.side==='Near'?0:1],hand=map(arm.palm||V(-5*arm.side,-16,4).applyQuaternion(arm.handQ).add(arm.W));
   const knot=thread&&id==='krishna'?map(threadAnchor(k)):map(k.arms[1].W);
   return {id,action:a,k,wk,map,object,face:map(V(0,21,5).applyQuaternion(k.headQ).add(k.head)),hand,knot,
    scale:sy,chest:map(V(0,106,0).applyQuaternion(k.upper).add(k.root)),foot:map(k.legs[0].foot),verts:geo.reduce((n,g)=>n+g.n,0)};
  }
  return {key,object,update,dispose(){for(let b of geo)b.g.dispose();inkHead.dispose();paintHead.dispose();paintExpr.dispose();troupe.remove(object)}};
 }

 function draw(e,f,o={}){
  const qPreset=getQualityPreset(o.quality??DEFAULT_QUALITY_LEVEL);
  const w=o.width||360,h=o.height||Math.round(w*16/9);
  const shot=at(e.cuts,f),b=at(beats(e),f),line=at(lines(e),f);
  const c=stageEpisode2(evaluate(shot,f),f);if(o.camera)Object.assign(c.camera,o.camera);
  const age=f-shot.start+(c.offset||0);
  const warnings=[];
  const tag={shotId:(b?.id||e.id)+'-'+shot.start,frame48:f,warnings,cut:c.label,qualityLevel:qPreset.level};
  original=!!canvas&&e.id==='SUN'&&c.camera.mode==='director'&&!c.edited&&!o.camera&&e.cuts.length===1;
  if(original){
    const r=sun.draw(f,{width:w,height:h,mode:'film',effects:o.effects!==false&&c.fx==='strike',rig:o.rig});
    return {...tag,...r,bones:47,actors:1}
  }
  if(canvas&&(canvas.width!==w||canvas.height!==h))renderer.setSize(w,h,false);
  for(let v of cache.values())v.object.visible=false;
  const count={};active=[];
  const speaking=mouth(line,f,originalSound(e),e.voiceEnvelope);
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

  // Deterministic camera motion vector for subtle shutter motion blur (no cross-frame state).
  let motionVec=[0,0];
  if(qPreset.motionBlur>0 && f>shot.start){
   const prevC=evaluate(shot,f-1);
   const daz=((c.camera.az??0)-(prevC.camera.az??0));
   const del=((c.camera.el??4)-(prevC.camera.el??4));
   motionVec=[daz*0.008,-del*0.008];
  }

  if(!canvas){
   troupe.updateMatrixWorld(true);
   return {...tag,verts:active.reduce((n,a)=>n+a.verts,0),bones:active.length*47,actors:active.length,eye:camera.position.toArray(),look:look.toArray()};
  }
  const night=c.night??(c.environment==='pond'?1:0);
  shared.light.value.set(-.54,.72,.63).normalize().applyAxisAngle(V(0,1),((c.sun??0)+(c.environment==='terrace'?az:0))*D);
  shared.rim.value.set(.87,.44,-.53).normalize().applyAxisAngle(V(0,1),az*D);
  shared.power.value=2**(c.light||0);shared.nightfall.value=night;
  shared.variableInk.value=qPreset.variableInk?1.0:0.0;
  shared.faceShadowControl.value=qPreset.faceShadowControl?1.0:0.0;
  shared.ambientOcclusion.value=qPreset.ambientOcclusion?1.0:0.0;
  shared.fogDensity.value=night?0.82:0.68;
  shared.fogColor.value.setHex(night?0x223859:0xf8cfa2);

  const enabled=o.effects!==false;
  const emitter=active[c.emitter??m.focus??0]||selected;
  const target=emitter?(c.fx==='glimmer'?emitter.knot:c.fx==='aura'||c.fx==='agni'?emitter.hand:emitter.hand):V();
  if(emitter)flashes(emitter.wk,camera,w,h,{effects:enabled&&c.fx==='strike'});
  else flashes({...k,arms:[{W:V(),side:1,handQ:new T.Quaternion()},{W:V(),side:-1,handQ:new T.Quaternion()}]},camera,w,h,{effects:false});
  shared.castLight.value.set(1,.43,.065);
  if(enabled&&c.stoneGlow>0){shared.torch.value.set(0,410,-171);shared.castLight.value.set(.09,.55,1);shared.strength.value=c.stoneGlow*.83}
  if(enabled&&emitter&&['glimmer','ember','mandala','blade','aura','agni'].includes(c.fx)){
   shared.torch.value.copy(target);
   shared.castLight.value.set(1.0,0.58,0.14);
   shared.strength.value=(c.power??1)*(c.fx==='glimmer'?.18:c.fx==='agni'?.78:.46);
  }
  fx(enabled?c:{...c,fx:'none',power:0},camera,active,emitter,f,target,h);
  const env={...c,night,time:f/48,stoneGlow:enabled?c.stoneGlow:0};
  if(!selected)k.legs=[-1,1].map(s=>({foot:V(0,5000,0),toe:new T.Quaternion()}));
  pen(active,c);
  places.update(k,camera,env);
  contactShadows.update(active,shared.light.value,qPreset.contactShadows,night);
  backdrop(k,camera);
  const effectiveBloom=enabled?Math.max(c.bloom||0,qPreset.bloom*(c.fx==='agni'?1.2:c.fx==='glimmer'?0.8:0.35)):0;
  const effectiveLens=qPreset.dof?m:{...m,defocus:0};
  const renderStats=lensPass(world,camera,w,h,effectiveLens,dist,effectiveBloom,{
   colorGrading:qPreset.colorGrading,
   fxaa:qPreset.fxaa,
   msaa:qPreset.msaa,
   motionBlur:qPreset.motionBlur,
   motionVec,
   nightfall:night,
   vignette:0.15,
  });
  const tracked=active[o.actor??0]||selected;
  if(o.rig&&tracked){
   const markers={};for(let [n,bone] of Object.entries(tracked.k.B))markers[n]={getWorldPosition:()=>tracked.map(bone.getWorldPosition(V()))};
   for(let [n,bone] of Object.entries(tracked.k.B))if(bone.parent)markers[n].parent=markers[bone.parent.name];
   overlay(markers,true,renderer,camera);
  }
  const eye=camera.position;
  for(const b of places.bounds||[]){
   const rect=new T.Box3(V(...b.min),V(...b.max));
   if(rect.containsPoint(eye))warnings.push('Camera inside '+b.name)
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
