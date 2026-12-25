// Stateless actor evaluation. Frames use the original 48 Hz pattern clock.
// The Sunforge action stays on its own unmodified driver path.
import {T,V,Q,X,Y,Z,rot,local,plus,dif,cross,mix,mixv,axes,sm,ga,sat,D,sin,cos,PI} from "./weave.js";
import {INTERACTIONS} from "./handInteraction.js";
import {dhotiLapSurface} from "./costume.js";
export {VISEMES,teluguVisemes,speechAt} from "./speech.js";
export const MOTIONS = ["sunforge","idle","breathe","talk","walk","run","sprint","jump","land","kneel","sit","stepSit","meditate","train","sword","strike","combo","dodge","block","fall","hurt","cultivate","awaken","reach","beckon","react","stone","stoneOne","withdraw","wipe","support","rub","wrist","laugh","point","pull"];
export const EXPRESSIONS=["neutral","determined","disappointed","shocked","smile","pain","resolve","blink","awakening","angry","worry","laugh"];
export const HANDS=["auto","relaxed","open","spread","fist","point","support","sword","pinch"];
// Clip windows in the approved motion source. Non-looping clips stop on follow-through.
export const CLIPS={
 walk:[0,48,true,1],run:[160,192,true,1],sprint:[160,192,true,1.2],
 jump:[228,327,false,1],land:[282,327,false,1],strike:[352,403,false,1],
 combo:[352,603,false,1]
};
const {min,max,abs,sqrt,floor}=Math, limit=(x,l,h)=>min(h,max(l,x));
const sideName=j=>j?"Far":"Near", rotate=(a,b,u)=>a.clone().slerp(b,u);
const table=new WeakMap();
const boneQ=(dir)=>axes(dir,abs(dir.x)<.9999?cross(X,dir):cross(Z,dir));
function chain(start,end,pole,a,b,report,label){
  let delta=dif(end,start), d=delta.length(), reach=limit(d,abs(a-b)+.05,a+b-.002);
  if(abs(reach-d)>.01)report.push(label+" clamped by "+abs(d-reach).toFixed(2));
  const y=d>1e-7?delta.divideScalar(d):V(0,-1,0);
  const along=(a*a-b*b+reach*reach)/(2*reach);
  const h=sqrt(max(0,a*a-along*along));
  let perp=plus(pole,y,-pole.dot(y));
  if(perp.lengthSq()<1e-8)perp=cross(y,abs(y.x)<.85?X:Z);
  const mid=plus(plus(start,y,along),perp.normalize(),h);
  return [mid,plus(start,y,reach)];
}
function legPose(k,j,p,foot,toe,pole){
  const [knee,F]=chain(p,foot,pole,142,136,k.report,sideName(j)+" ankle");
  return {side:j?-1:1,p,knee,foot:F,toe,A:boneQ(dif(p,knee).normalize()),K:boneQ(dif(knee,F).normalize())};
}
function armPose(k,j,S,W,pole,grip,drive=0){
  const [E,F]=chain(S,W,pole,99,88,k.report,sideName(j)+" wrist");
  const U=boneQ(dif(S,E).normalize()),L=boneQ(dif(E,F).normalize()),side=j?-1:1;
  return {n:sideName(j),side,S,E,W:F,U,L,grip,drive,handQ:L.clone().multiply(rot(2,-side*8,-side*3))};
}
// Hand frame: -side*X is the palm normal, -Y is the finger direction.
function orient(side,normal,fingers){
  let x=normal.clone().normalize().multiplyScalar(-side);
  let y=fingers.clone().normalize().negate();
  let z=cross(x,y).normalize();
  return Q().setFromRotationMatrix(new T.Matrix4().makeBasis(x,cross(z,x),z));
}
function contacts(a) {
  a.palmNormal=V(-a.side,0,0).applyQuaternion(a.handQ);
  a.palm=V(-7*a.side,-17,0).applyQuaternion(a.handQ).add(a.W);
  a.knuckles=V(-4*a.side,-28,0).applyQuaternion(a.handQ).add(a.W);
  a.weapon=V(-9*a.side,-20,0).applyQuaternion(a.handQ).add(a.W);
  a.weaponDirection=Z.clone().applyQuaternion(a.handQ);
}
function rigUpdate(k){
  const {B,place,root,hips,upper,headQ}=k, chest=local(root,upper);
  k.neck=chest(V(0,184,3)); k.head=chest(V(0,201,7)); k.neckQ=rotate(upper,headQ,.38);
  place(B.Pelvis,root,hips);place(B.Chest,chest(V(0,26,0)),upper);
  place(B.Neck,k.neck,k.neckQ);place(B.Head,k.head,headQ);place(B.Sash,chest(V(0,39,0)),upper);
  for(let j=0;j<2;j++){
    const a=k.arms[j], l=k.legs[j], n=sideName(j);
    place(B[n+"Thigh"],l.p,l.A);place(B[n+"Shin"],l.knee,l.K);place(B[n+"Foot"],l.foot,l.toe);
    place(B[n+"UpperArm"],a.S,a.U);place(B[n+"Forearm"],a.E,a.L);place(B[n+"Hand"],a.W,a.handQ);
  }
}
function combine(a,b,u){
  if(u<=0)return a;if(u>=1)return b;
  const k={...b,report:[...a.report,...b.report],arms:[],legs:[]};
  for(const id of ["z","run","fight","leap","drive","blink"])k[id]=mix(a[id],b[id],u);
  for(const id of ["upper","headQ","hips"])k[id]=rotate(a[id],b[id],u);
  k.root=mixv(a.root,b.root,u);
  for(let j=0;j<2;j++){
    const L=a.legs[j],M=b.legs[j],A=a.arms[j],B=b.arms[j];
    const p=local(k.root,k.hips)(V(L.side*27,0,0));
    const foot=mixv(L.foot,M.foot,u);
    const knee=mixv(L.knee,M.knee,u);
    k.legs.push(legPose(k,j,p,foot,rotate(L.toe,M.toe,u),dif(knee,p)));
    const S=mixv(A.S,B.S,u),E=mixv(A.E,B.E,u),W=mixv(A.W,B.W,u);
    const arm=armPose(k,j,S,W,dif(E,S),mix(A.grip,B.grip,u),mix(A.drive,B.drive,u));
    arm.handQ=rotate(A.handQ,B.handQ,u);
    arm.flat=mix(A.flat||0,B.flat||0,u);
    arm.spread=mix(A.spread||0,B.spread||0,u);
    arm.curls=Array.from({length:5},(_,n)=>mix(A.curls?.[n]??A.grip,B.curls?.[n]??B.grip,u));
    k.arms.push(arm);
  }
  return k;
}
function source(driver,fr,motion){
  if(motion==="sunforge")return {...driver.pose(fr),report:[]};
  const [start,end,loop,speed]=CLIPS[motion],len=end-start;
  if(!table.has(driver))table.set(driver,{});
  const cached=table.get(driver);
  if(!cached[motion])cached[motion]=[driver.pose(start).z,driver.pose(end).z];
  const [begin,finish]=cached[motion];
  const phase=fr*speed;
  function sample(i){
    const laps=loop?floor(i/len):0,f=start+(loop?i%len:min(i,len));
    let k=driver.pose(f);k.report=[];k.z+=laps*(finish-begin)-begin;
    if(loop) {
      // Keep the gait's authored contacts. Independently phased upper-body detail
      // removes the head and finger reset at the stride boundary.
      const t=i/48;
      k.headQ=rot(motion==="walk"?1.2+1.1*cos(t*6.28):7+1.15*sin(t*8.6),2.21*sin(t*2.7),-.7*sin(t*3.1));
      for(const a of k.arms)a.grip=(motion==="walk"?.13:.74)+.043*sin(4*t+a.side);
    }
    return k;
  }
  const idx=floor(phase),u=phase-idx;
  let k=sample(idx);
  if(u>.000001)k=combine(k,sample(idx+1),u);
  k.t=fr/48;
  return k;
}
const palmDown=V(0,-1,0);
const handPresets={
 relaxed:[.095,.115,.14,.19,.12],open:[0,0,.02,.032,.02],spread:[0,0,0,0,0],
 fist:[1,1,1,1,1],point:[0,.84,.9,.95,.78],support:[.21,.27,.32,.33,.28],
 sword:[.71,.77,.81,.81,.75],pinch:[.48,.22,.32,.43,.6],
 agni:[.12,.06,.18,.68,.82]
};
function standing(driver,fr,motion,o){
  const k=driver.pose(0),t=fr/48,phase=(o.seed||0)*2.39996+(o.character==="shiva"?1.28:0);
  const breath=sin(1.97*t+phase)+.16*sin(4.05*t+phase+.37),wave=sin(2.63*t+phase);
  const has=(...names)=>names.includes(motion);
  const act=has("stone","stoneOne","withdraw","wipe");
  const reach=motion==="withdraw"?1-sm(.1,1.38,t):motion==="wipe"?1-sm(1.69,2.62,t):sm(.13,1.18,t);
  const support=has("support","pull")?sm(.08,1,t):0;
  const kneel=has("kneel")?sm(.05,1.57,t):has("fall")?sm(.1,.63,t):0;
  const stepSeat=has("stepSit"), seat=sat(o.seatBlend??1), seated=has("sit","stepSit","meditate"), meditate=has("meditate");
  const combat=has("train","dodge","block","sword");
  let strike=0, recoil=0;
  if(has("train","sword")){strike=ga(t,.93,.205)+.83*ga(t,2.19,.23);recoil=ga(t,.51,.21)+.76*ga(t,1.81,.25)}
  const dodge=has("dodge")?ga(t,.68,.36):0;
  const hurt=has("hurt","fall")?ga(t,.26,.14)+.64*ga(t,.74,.37):0;
  const talk=has("talk","point","beckon")?1:0;
  const energy=has("awaken","cultivate")?sm(.22,1.57,t):0;
  const rub=has("rub","wrist")?sm(.05,.94,t):0;
  const laugh=has("laugh")?sin(19*t)*(.50+.49*wave):0;
  const h0=seated?(stepSeat?mix(275,200,seat):meditate?89:90):combat?269:293;
  const height=h0+breath*(seated?.7:has("breathe")?2.47:1.45)-kneel*130-13*hurt-40*dodge-6*strike+4*laugh;
  const lateral=(2.45*wave+1.4*sin(t*1.44+phase))*(seated?.12:1)+12*support+29*dodge-9*hurt;
  const lean=1.5-4.5*has("react")*ga(t,.41,.22)+(act?7.2*reach:0)+.58*breath+4*combat+5*strike+12*hurt-13*dodge+12*kneel+(has("fall")?28*kneel:0)+5*rub+3*laugh+.65*talk*sin(4*t);
  const roll=-1.2*wave-10*dodge-9*hurt-4*support-3*strike;
  const yaw=1.9*sin(1.84*t+phase)+1.4*talk+4*combat-21*strike+13*recoil+7*support+5*rub;
  const headPitch=1.9+1.1*wave+1.32*talk*sin(6.7*t)-4*has("react")*ga(t,.45,.17)+12*hurt+19*rub+(act?12*reach:0)+6*kneel+6*meditate-8*energy-5*laugh;
  const headYaw=3.6*sin(t*1.5+phase)+6*talk*sin(t*2.1)+28*support-12*rub+8*has("react")*sm(.21,.55,t);
  k.root=V(lateral,height,0);k.z=0;k.f=0;k.t=t;k.hips=rot(0,-yaw*.41,-roll*.23);
  k.upper=rot(lean,yaw,roll);k.headQ=rot(headPitch,headYaw,-.84*wave-.64+3*support+2.1*talk);
  k.run=k.leap=0;k.fight=combat?1:0;k.drive=strike;k.atk=[strike,0,0,0];
  k.legs=[];k.arms=[];k.report=[];
  for(let j=0;j<2;j++){
    let s=j?-1:1;
    const p=local(k.root,k.hips)(V(s*27,0,0));
    let foot=V((combat?51:34)*s,21.99,(combat?55:12)*s);
    let toe=rot(0,s*(combat?18:9)),pole=V(s*(combat?.28:.13),0,1);
    if(kneel){
      if(j){
        const sweep=sin(PI*kneel);
        foot.lerp(V(-36,41.70,-59),kneel);foot.z-=40*sweep;
        foot.y+=34*sweep;toe.slerp(rot(105,-9),kneel);
      } else {
        const u=sm(0,.47,kneel);
        foot.lerp(V(44,21.99,130),u);foot.y+=40*sin(PI*u);
      }
    }
    if(seated){
      foot=stepSeat?V(s*39,21.99,mix(80,124,seat)):meditate?V(s*30,21.99,127):V(s*55,21.99,242);
      pole=stepSeat?V(s*.13,.05,1):meditate?V(s*1,.57,.24):V(s*.15,1,.55);
      toe=rot(0,s*(meditate?-45:8));
    }
    k.legs.push(legPose(k,j,p,foot,toe,pole));
    const stoneArm=act&&(!has("stoneOne","wipe")||j===1);
    const phaseArm=t*2+phase+.91*j;
    const lift=(stoneArm?3.3*reach:0)+(j?0:4*support)+(has("breathe")?2.31:.97)*breath;
    let S=local(k.root,k.upper)(V(s*61,153+lift,(stoneArm?3*reach:0)));
    let W=plus(S,V(s*(j?20:28)+2*sin(phaseArm),-181+1.9*wave,12+4*wave+3*sin(phaseArm)));
    let elbow=V(s*.27,-.7,-1),grip=.11+.025*sin(phaseArm*.7);
    let orientation=null,turn=0,flat=0,spread=0,curls=null;
    const turnTo=(q,u)=>{orientation=q;turn=u};
    const target=(p,u)=>{W.lerp(p,u)};
    if(stoneArm){
      let x=(o.stoneX??50)*s;
      // Reach the exact starting point of the dust wipe in the return shot.
      if(has("stoneOne") && o.wipeLead)x*=.3;
      if(has("wipe"))x*=.3+1.4*sm(.05,1.42,t);
      const touch=V(x,(o.stoneY??410)-17,(o.stoneZ??180)-7);
      target(touch,reach);W.z-=14*sin(PI*reach);
      elbow=V(s*.44,-1,-.92);
      turnTo(orient(s,Z,Y),reach);flat=sm(.42,.92,reach);
      spread=reach;grip*=1-reach;
    }else if(!j&&has("support","pull")){
      const touch=V(...(o.shoulder??(has("pull")?[136,315,30]:[144,462,0])));
      const q=orient(s,palmDown,Z);
      const dest=touch.sub(V(-7*s,-17,0).applyQuaternion(q));
      target(dest,support);W.y+=26*sin(PI*support);
      elbow=V(s*.29,-1,-1.3);
      turnTo(q,support);grip+=support*(has("pull")?.51:.12);
    } else if(has("talk","beckon","reach","point")&&!j){
      const amount=has("talk")?.32+.52*(.5+.5*sin(2.6*t+phase)):sm(.04,.87,t);
      const bend=has("beckon")?sin(t*8.6):0;
      target(V(67+8*wave,has("reach")?385:369+13*wave+14*bend,124+17*sin(2.1*t)+12*bend),amount);
      turnTo(orient(s,has("point")?X:Y,V(-.2,.16,1)),amount);
      grip+=has("beckon")?.26*(1-bend)*amount:0;
      if(has("point"))curls=handPresets.point.map(x=>mix(grip,x,amount));
    } else if(has("rub","wrist")&&(j||has("rub"))){
      const rubHand=has("rub");
      target(j?V(rubHand?-19:-47,rubHand?353:387+3*wave,119):
        V(13+5*wave,370+3*sin(t*6.8),119+8*sin(t*6.8)),rub);
      turnTo(orient(s,j?Y:palmDown,V(-s*.83,0,.57)),rub);
      grip=j&&!rubHand?.12+.80*sm(1.41,2.18,t):.09;
      if(j&&!rubHand&&o.curlSequence)curls=[.15,.09,.042,0,.21].map((delay,i)=>
        mix(.12,i===4?.71:.94,sm(1.41+delay,1.94+delay,t)));
    }else if(seated||has("cultivate","awaken","kneel","fall")){
      const u=seated?1:has("fall","kneel")?kneel:energy;
      let w=V(s*46,height+89+breath*3,116);
      if(seated)w=stepSeat?V(s*39,height-5,63):V(s*(meditate?86:106),height+(meditate?99:48),105);
      if(has("fall","kneel"))w=V(s*106,height+24,115);
      if(has("awaken"))w=V(s*108,height+102+22*wave,132);
      target(w,u);turnTo(stepSeat?orient(s,palmDown,V(0,0,1)):orient(s,Y,V(-s*.36,0,1)),u);
      grip=.11+u*(has("awaken")?-.08:.08);
    }else if(combat){
      W=V(s*62,height+130+6*wave,117+12*cos(phaseArm));grip=.91;
      if(!j&&has("train","sword")){
        W.z+=102*strike-40*recoil;W.y+=9*strike+55*recoil;W.x-=28*strike;
        if(has("sword")){grip=.78;turnTo(rot(-98+42*strike-39*recoil,-9-15*strike,8),1)}
      }
      if(has("block"))W.lerp(V(32*s,height+163,138+j*19),sm(.06,.41,t));
      if(has("dodge"))W.x+=36*dodge;
    } else if(has("hurt","laugh")&&!j){
      const u=has("hurt")?sm(.12,.51,t):sm(.10,.73,t);
      target(V(9,height+111,94+1.4*laugh),u);
      grip+=.34*u;
    }
    const arm=armPose(k,j,S,W,elbow,grip,j?0:strike);
    if(orientation){
      // Approach a vertical palm via a forward reach, avoiding a 180° wrist flip.
      if(stoneArm){
        const mid=orient(s,V(-s,.75,.1),Z);
        arm.handQ=rotate(rotate(arm.handQ,mid,sm(0,.53,turn)),orientation,sm(.39,.98,turn));
      } else arm.handQ.slerp(orientation,turn);
    }
    Object.assign(arm,{flat,spread,curls});k.arms.push(arm);
  }
  return k;
}
const acting={
 // brow lift, inner tilt, lid opening, mouth corner, mouth opening
 neutral:[0,0,0,0,0],determined:[-.47,-1.2,-.13,-.36,.06],
 disappointed:[-.77,1.6,-.14,-1.63,0],shocked:[2.41,.72,.32,-.73,.54],
 smile:[.67,.32,-.09,2.34,.06],pain:[-.78,1.6,-.44,-1.42,.33],
 resolve:[-.32,-.91,-.06,.04,0],blink:[0,0,0,0,0],
 awakening:[.18,-1.12,.16,-.44,.14],angry:[-.74,-1.62,-.15,-1.1,.23],
 worry:[.86,1.84,.06,-1.10,.20],laugh:[1.04,.27,-.3,2.78,.67]
};
const shapes={rest:[0,1],A:[1,1],I:[.36,1.18],O:[.78,.63],U:[.54,.54],
 M:[0,.90],E:[.6,1.12],F:[.13,.95],S:[.19,1.04],L:[.37,.94]};
function expression(k,o) {
 const {t}=k;
 const cur=acting[k.expression]||acting.neutral;
 const prev=o.fromExpression&&acting[o.fromExpression]?acting[o.fromExpression]:cur;
 const eb=o.fromExpression?sm(0,1,sat(o.expressionBlend??1)):1;
 let [lift,brow,lid,smile,gap]=cur.map((v,i)=>mix(prev[i],v,eb));
 const c=o.coarticulation, v=o.viseme||"rest",g=o.mouth??(v==="rest"?0:1);
 function shape(id,w){
   const [open,width]=shapes[id]||shapes.rest;
   return [mix(gap,open,sat(w)),mix(1,width,sat(w))];
 }
 let [open,width]=shape(v,g);
 if(c){
   const [p,q]=shape(c.viseme,c.mouth);
   open=mix(open,p,sat(c.blend));width=mix(width,q,sat(c.blend));
 }
 if(o.facialWeights){
   const q=o.facialWeights;
   open=sat(q.jaw*(1-q.close));width=1+.19*q.wide-.38*q.round-.1*q.close;
   lift+=.055*q.warmth-.06*q.concern;brow+=.10*q.warning-.08*q.concern;
   smile+=.1*q.warmth;lid+=.03*q.concern;
 }
 const seed=(o.seed||0)+({"shiva":.63,"guru":1.4,"boy":2.17}[o.character]||0);
 const blink=()=>{let value=0;
   const n0=floor(t/3.37);
   for(let j=n0-1;j<=n0+1;j++){
     const at=3.37*j+1.44+.72*sin(5.54*j+seed*1.45);
     value=max(value,ga(t,at,t<at?.038:.069));
   }
   return value;
 };
 const auto= k.motion==="sunforge"?k.blink:blink();
 k.blink=sat(o.facialWeights?.blink??o.blink??(k.expression==="blink"?1:k.motion==="meditate"?.995:auto));
 let focusX=0,focusY=0;
 if(o.lookAt){
   const headWorld=local(k.root,k.upper)(V(0,201,7));
   const g=V(...o.lookAt).sub(headWorld).applyQuaternion(k.headQ.clone().invert());
   const rawX=Math.atan2(g.x,max(1,g.z));
   const rawY=Math.atan2(g.y-22,max(1,g.z));
   // Subtle gaze-driven head coupling (eyes lead, head gently follows ~34%).
   if(o.headFollow!==false&&k.motion!=="sunforge"){
     const yawFollow=limit(rawX*19.5,-20,20);
     const pitchFollow=limit(-rawY*12.0,-12,12);
     k.headQ.multiply(rot(pitchFollow,yawFollow,0));
   }
   if(o.facialWeights){
     const corrected=V(...o.lookAt).sub(headWorld).applyQuaternion(k.headQ.clone().invert());
     focusX=Math.atan2(corrected.x,max(1,corrected.z))/.56;
     focusY=Math.atan2(corrected.y-22,max(1,corrected.z))/.38;
   }else{focusX=rawX/.56;focusY=rawY/.38;}
 }
 const eyeX=limit(o.gazeX??focusX,-1,1)*3.1+.24*Math.tanh(sin(t*2.57+seed)*5);
 const eyeY=limit(o.gazeY??focusY,-1,1)*1.52+.12*cos(t*3.1+seed);
 k.face={lift,brow,lid,smile,open,width,eyeX,eyeY};
}
function editPose(k,o){
  if(o.e2Hands&&o.bodyDrop){
    const drop=Math.max(0,Math.min(10,o.bodyDrop));k.root.y-=drop;
    for(const a of k.arms)for(const p of [a.S,a.E,a.W])p.y-=drop;
    for(const l of k.legs)l.p.y-=drop;
  }
  if(o.lean){
    const old=k.upper.clone().invert();k.upper.multiply(rot(limit(o.lean,-35,35)));
    const q=k.upper.clone().multiply(old);
    for(const a of k.arms){
      for(const p of [a.S,a.E,a.W])p.sub(k.root).applyQuaternion(q).add(k.root);
      for(const m of [a.handQ,a.U,a.L])m.premultiply(q);
    }
  }
  if(o.headPitch||o.headYaw||o.headRoll)
    k.headQ.multiply(rot(limit(o.headPitch||0,-32,32),limit(o.headYaw||0,-65,65),limit(o.headRoll||0,-25,25)));
  for(let j=0;j<2;j++){
    let a=k.arms[j];const {n,side:s}=a,ik=o.ik?.[n],fk=o.fk?.[n];
    if(fk){
      // Degree offsets in shoulder and elbow coordinates.
      const u=a.U.clone().multiply(rot(...fk.slice(0,3)));
      const l=u.clone().multiply(rot(...fk.slice(3,6)));
      a.E=local(a.S,u)(V(0,-99,0));a.W=local(a.E,l)(V(0,-88,0));a.U=u;a.L=l;a.handQ=l.clone();
    }
    if(ik){
      const p=o.elbow?.[n]?V(...o.elbow[n]):V(s*.48,-1,-.92);
      const target=armPose(k,j,a.S,V(...ik),p,a.grip,a.drive);
      Object.assign(a,target);a.flat=0;
    }
    const foot=o.ik?.[n+"Foot"];
    if(foot){
      const F=V(...foot);F.y=max(21.99,F.y);
      k.legs[j]=legPose(k,j,k.legs[j].p,F,rot(0,s*7),V(s*.15,0,1));
    }
    if(o.wrist?.[n])a.handQ.multiply(rot(...o.wrist[n]));
    if(o.e2Hands&&o.guideHandQ?.[n])a.handQ.slerp(new T.Quaternion().fromArray(o.guideHandQ[n].q),sat(o.guideHandQ[n].weight));
    const hand=typeof o.hand==="string"?o.hand:o.hand?.[n];
    if(handPresets[hand]){
      a.curls=handPresets[hand];a.grip=a.curls[1];a.spread=hand==="spread"?1:0;a.flat=hand==="spread"?1:0;
    }
    if(o.grip!=null){
      a.grip=sat(o.grip);a.curls=null;a.flat=0;
    }
    if(o.fingers?.[n])a.curls=o.fingers[n].map(x=>sat(x));
    const hit=o.contact?.[n];
    // E002-only resting hand: derive the dorsal cloth surface from the
    // same actual dhoti mesh grid, orient palm into it and digits forward.
    // The existing story/contact IK runs afterwards and supersedes the rest
    // target smoothly when the thread or cup is being actively handled.
    if(o.e2Hands&&k.character==='krishna'&&k.motion==='stepSit'&&!ik&&!fk){
      const w=sm(.06,.42,o.seatBlend??1),lap=dhotiLapSurface(k,j);
      if(lap&&w>0){
        const normal=lap.normal.clone().negate(),tangent=lap.tangent.clone();
        tangent.y+=.12;tangent.normalize();
        const q=orient(s,normal,tangent),p=lap.surface.clone().addScaledVector(lap.normal,3.6);
        let wrist=p.clone().sub(V(-7*s,-17,0).applyQuaternion(q));
        wrist=a.W.clone().lerp(wrist,w);
        const delta=wrist.clone().sub(a.S);if(delta.length()>185.5)wrist.copy(a.S).add(delta.setLength(185.5));
        const rest=armPose(k,j,a.S,wrist,V(s*.65,-.82,-.45),a.grip,a.drive),oldQ=a.handQ.clone();
        Object.assign(a,rest);a.handQ=oldQ.slerp(q,w);
        a.curls=[.07,.10,.13,.15,.10];a.spread=.32;
      }
    }
    if(o.e2Hands&&k.character==='lakshmi'&&!ik&&!fk){
      // Avoid idle forearm/hand entering the fitted sari at her hip while
      // turning away. Small outward and forward rest target, preserving
      // shoulder/forearm lengths and all authored full-contact poses.
      const old=a.W.clone(),target=old.clone();
      target.x=k.root.x+s*Math.max(111,Math.abs(old.x-k.root.x));
      target.z=Math.max(20,old.z);target.y+=4;
      const d=target.clone().sub(a.S);if(d.length()>184.8)target.copy(a.S).add(d.setLength(184.8));
      const clear=armPose(k,j,a.S,target,V(s*.50,-.88,-.6),a.grip,a.drive);
      Object.assign(a,clear);a.handQ=orient(s,V(-s,0,.12),V(.03*s,-1,.16));
    }
    if(hit){
      const amount=sat(hit.weight??1), before=a.curls?.slice()??INTERACTIONS.relax.curl.slice(), q=orient(s,V(...hit.normal),V(...hit.fingers));
      const aim=V(...hit.point).sub(V(-7*s,-17,0).applyQuaternion(q));
      const wanted=a.W.clone().lerp(aim,amount);
      const pole=V(s*.43,-.82,1);if(hit.elbowPole)pole.lerp(V(...hit.elbowPole),sm(0,1,amount));
      if(o.e2Hands&&hit.prop==='hair'){const wristQ=a.handQ.clone().slerp(q,amount),dir=V(0,-1,0).applyQuaternion(wristQ);const optimal=wanted.clone().addScaledVector(dir,-88).sub(a.S).normalize();pole.lerp(optimal,sm(.04,.22,amount)*(1-sm(.80,.98,amount)));}
      const arm=armPose(k,j,a.S,wanted,pole,a.grip,a.drive);
      const oldQ=a.handQ.clone();
      Object.assign(a,arm);a.handQ=oldQ.slerp(q,amount);
      a.curls=hit.curls?.map((x,i)=>mix(o.e2Hands?before[i]:a.grip,x,amount))??a.curls;
      if(o.e2Hands){
        const profile=(o.character==="lakshmi"&&hit.profile==="pinch"?INTERACTIONS.elderPinch:INTERACTIONS[hit.profile])??INTERACTIONS.support;
        // Reach, wrap, release in joint space; preserve independent thumb flex.
        const phase=amount*amount*(3-2*amount);
        a.curls=before.map((x,i)=>mix(x,profile.curl[i],phase));
        a.interaction={profile:hit.profile??"support",weight:amount,oppose:mix(before[4],profile.oppose,phase),spread:mix(.45,profile.spread,phase),obstacle:amount>.8?hit.obstacle:undefined,prop:hit.prop,ideal:hit.ideal};
        if(o.character==='lakshmi'&&hit.releaseOpen&&((hit.prop==='thread'&&hit.profile==='pinch')||(!hit.prop&&hit.profile==='pitcher'))){const u=sat(hit.releaseOpen);a.curls=a.curls.map((x,i)=>mix(x,INTERACTIONS.relax.curl[i],u));a.interaction.oppose=mix(a.interaction.oppose,INTERACTIONS.relax.oppose,u);a.interaction.spread=mix(a.interaction.spread,INTERACTIONS.relax.spread,u);}
      }
      a.flat=0; a.spread=0;
    }
    if(o.e2Hands&&!a.interaction){
      const c=a.curls??INTERACTIONS.relax.curl;
      a.interaction={profile:"relax",weight:0,oppose:c[4],spread:.45};
    }
    contacts(a);
    if(hit&&hit.weight>=.999999){
      const err=a.palm.distanceTo(V(...hit.point));
      if(err>.05)k.report.push(n+" palm contact residual "+err.toFixed(2));
    }
  }
}
// Returns one complete driver pose. Caller places the figure in scene space,
// drawing geometry in local coordinates after evaluation.
export function perform(driver,frame48,o={}){
 if(!Number.isFinite(frame48))throw Error("Frame must be finite");
 const motion=o.motion||"sunforge",fr=max(0,frame48*(o.speed??1));
 function sample(name,at){
   if(!MOTIONS.includes(name))throw Error("Unknown motion "+name);
   return name==="sunforge"||CLIPS[name]?source(driver,at,name):standing(driver,at,name,o);
 }
 let k=sample(motion,fr);
 if(o.fromMotion&&o.blend<1){
   const a=sample(o.fromMotion,max(0,o.fromFrame??fr));
   if(o.fromZ!=null)a.z+=o.fromZ;
   k=combine(a,k,sm(0,1,o.blend));
 }
 k.motion=motion;k.character=o.character||"krishna";k.thread=!!o.thread;
 k.expression=o.expression||({hurt:"pain",fall:"pain",laugh:"laugh",react:"shocked",awaken:"awakening",wrist:"worry"}[motion]||"neutral");
 if(motion!=="sunforge"||k.expression!=="neutral"||o.viseme&&o.viseme!=="rest"||o.blink!=null||o.gazeX||o.gazeY||o.lookAt||k.character!=="krishna"){
   expression(k,o);
 }
 if(motion!=="sunforge"){
   const force=.39+1.06*k.run+1.3*k.drive+.8*k.leap, x=k.t*5.73+(o.seed||0)+.6;
   k.hairMotion={x:force*(.82*sin(x)+.34*sin(2.81*x)),y:.57*force*cos(1.4*x),z:force*(.57*sin(x-.61)-.67)-.69*k.run};
 }
 editPose(k,o);
 if(motion!=="sunforge"||o.headPitch||o.headYaw||o.headRoll||o.lean||o.ik||o.fk||o.wrist||o.fromMotion)rigUpdate(k);
 return k;
}
