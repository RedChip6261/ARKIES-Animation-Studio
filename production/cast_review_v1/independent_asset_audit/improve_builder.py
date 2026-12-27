"""Create isolated recovered blockout source from exact existing source.
Fix head-relative hair, apply shared stoop to cloth and hair, branch native wardrobe
sections by role. This remains blockout, not organic production topology."""
from pathlib import Path
p=Path('anatomy_original.mjs');s=p.read_text()
s=s.replace('  faceOrgans(pos, profile);\n  // Lift the head onto the neck.', '  faceOrgans(pos, profile);\n  const hairStart = pos.length;\n  hair(pos, profile);\n  const hairEnd = pos.length;\n  // Lift both facial components AND local hair onto the neckline.')
s=s.replace('  applyStoop(pos, profile.ageMarks?.stoopDeg ?? 0, torsoInfo.hipY);\n\n  // Hair and cloth (appended in body space before fit).\n  hair(pos, profile);\n  cloth(pos, profile);','  const clothStart = pos.length;\n  cloth(pos, profile);\n  // Use the same body-space transform for all native components.\n  applyStoop(pos, profile.ageMarks?.stoopDeg ?? 0, torsoInfo.hipY);')
s=s.replace('  if (!profile?.skull || !profile?.limbs) throw', "  if (profile?.castId === 'chinni') throw Error('Chinni requires independent spirit-cub topology; humanoid builder forbidden');\n  if (!profile?.castId) throw Error('castId required to select distinct hair and wardrobe');\n  if (!profile?.skull || !profile?.limbs) throw")
start=s.index('function hair(pos, a)');end=s.index('function applyStoop(',start)
s=s[:start]+'''// Role-specific editable native blockout geometry. Use canonical cast ids instead
// of copying Krishna/one generic vest. Hair coordinates local to skull and are
// lifted with head. This is construction geometry, not finished sculpt.
function hair(pos, a) {
  const q=a.castId,H=a.skull.lengthM,W=a.skull.widthM/2,D=a.skull.depthM/2;
  const shape = {
    krishna: 'knot', shiva: 'curl', tata: 'elder-crop', ila: 'braid',
    karthik: 'neat', kalanemi: 'crown', vishakha: 'veil',
    lakshmi: 'bun', devadatta: 'warrior', dronavarma: 'silver-crop',
    guru: 'small-knot', boy: 'tuft', student: 'short', villager: 'part'
  }[q];
  if(!shape)throw Error('No independently specified native hair design: '+q);
  // Crown from the head profile, not a ring floating above it.
  let pr=null; const sections = shape.includes('crop') ? [0.67,.75,.85,.95,.99] : [.61,.72,.84,.95,1.01];
  for(const t of sections){
    const rx=W*(.9+.10*Math.sin(Math.PI*(t-.61)/.40))*(1-.72*Math.max(0,(t-.88)/.13));
    const r=ring(0,H*t,-.004,Math.max(.003,rx),Math.max(.004,D*(.97-.65*Math.max(0,(t-.87)/.14))),24,2.1);
    if(pr)stitch(pos,pr,r);pr=r;
  }
  cap(pos,pr,[0,H*1.04,-.004]);
  if(shape==='knot'||shape==='small-knot'||shape==='bun'){
    const y=shape==='bun'?H*.45:H*1.1,z=shape==='bun'?-D*.89:-D*.06;
    let prev=null;
    for(let j=0;j<=8;j++){const t=j/8,rad=(shape==='bun'?.045:.034)*Math.sin(Math.PI*t);if(rad<.0005)continue;
      const rr=ring(0,y+(t-.5)*.075,z,rad,rad*.80,18,2);
      if(prev)stitch(pos,prev,rr);prev=rr;}
    if(prev)cap(pos,prev,[0,y+.04,z]);
  } else if(shape==='braid'){
    let prev=null;
    for(let j=0;j<=34;j++){const t=j/34, y=H*.60-.39*t, r=.016*(1-.38*t);
      const rr=ring(.015*Math.sin(t*2),y,-D*.91-.022*t,r,r*.88,12,2);
      if(prev)stitch(pos,prev,rr);prev=rr;}
  } else if(shape==='crown'){
    let pr2=null;
    for(let j=0;j<=4;j++){const t=j/4;const r=ring(0,H*(.80+.29*t),-.005,W*(1.10+.12*t),D*(1.08+.1*t),12,3);
      for(let k=0;k<r.length;k++)if(j===4&&k%2===0)r[k][1]+=.025;
      if(pr2)stitch(pos,pr2,r);pr2=r;}
  } else {
    const locks=shape==='curl'?13:shape==='veil'?4:shape.includes('crop')?5:8;
    for(let k=0;k<locks;k++){
      const theta=2*Math.PI*k/locks, x=Math.cos(theta)*W*.82,z=Math.sin(theta)*D*.75;
      const len=shape==='veil'?H*.56:shape==='curl'?H*.27:shape==='tuft'?H*.18:H*.14;
      tube(pos,[[x,H*.91,z,.011],[x*.98,H*.91-len*.46,z-.005,.009],[x*.85,H*.91-len,z-.012,.004]],8,2);
    }
  }
}
function ribbon(pos, points, width, depth=.003) {
 let prev=null;
 for(let j=0;j<points.length;j++){
   const [x,y,z]=points[j];const w=width*(.87+.13*Math.sin(Math.PI*j/(points.length-1)));
   const aa=[[x-w/2,y,z],[x+w/2,y,z],[x+w/2,y,z+depth],[x-w/2,y,z+depth]];
   if(prev){for(let k=0;k<4;k++){let l=(k+1)%4; pos.push(...prev[k],...prev[l],...aa[l],...prev[k],...aa[l],...aa[k])}}
   prev=aa;
 }
}
function cloth(pos,a) {
  const {torso,limbs}=a, id=a.castId, hip=limbs.legLengthM,L=torso.lengthM;
  const styles={
   krishna:'vest-dhoti', shiva:'angavastram-dhoti', tata:'bare-shoulder-dhoti', ila:'movement-wrap',
   karthik:'gold-armour-tunic', kalanemi:'long-hollow-robe', vishakha:'scale-armor', lakshmi:'sari',
   devadatta:'war-cloak', dronavarma:'stiff-robe', guru:'plain-teacher', boy:'short-tunic',
   student:'academy-tunic',villager:'farmer-dhoti'
  };
  const style=styles[id];if(!style)throw Error('Missing own wardrobe: '+id);
  function shell(sections, sides=28){
   let prev=null;for(const [cx,y,rx,rz,z] of sections){const rr=ring(cx,y,z,rx,rz,sides,2.15);if(prev)stitch(pos,prev,rr);prev=rr;}
  }
  const sw=torso.shoulderWidthM*.5,hw=torso.hipWidthM*.5,cd=torso.chestDepthM*.5;
  const waist=hip+L*.17;
  const long=['long-hollow-robe','stiff-robe','war-cloak','sari'].includes(style);
  const armored=['gold-armour-tunic','scale-armor'].includes(style);
  if(long){
    const flare=style==='long-hollow-robe'?1.65:style==='war-cloak'?1.4:1.14;
    const hem=style==='sari'?.07:.10;
    shell([[0,hem,hw*flare,cd*1.18,0],[0,hip*.54,hw*1.20,cd*1.11,0],[0,hip,hw*1.1,cd*1.1,0],[0,waist,hw*.96,cd*1.03,0],[0,hip+L*.6,sw*.88,cd*1.10,0],[0,hip+L*.98,sw,cd*.89,0]]);
    if(style==='sari'){
      // continuous shoulder-to-waist ribbon, actual distinct nonplanar wrap body, not final cloth solved.
      ribbon(pos,[[sw*.64,hip+L*.98,-cd*.45],[sw*.52,hip+L*.83,cd*.98],[0,hip+L*.59,cd*1.16],[-hw*.66,waist,cd*.82],[-hw*.40,waist-.16,cd*.75]],.10,.006);
      ribbon(pos,[[-sw*.55,hip+L*.98,-cd*.63],[-sw*.53,hip+L*.62,-cd*1.12],[-hw*.13,hip*.68,-cd*.93]],.11,.005);
    }
    if(style==='war-cloak'||style==='long-hollow-robe')ribbon(pos,[[0,hip+L*.99,-cd*.73],[0,hip+L*.72,-cd*1.2],[0,hip*.66,-cd*1.36],[0,.12,-cd*1.2]],hw*2.25,.009);
  }else{
    const ankle=Math.max(.07,limbs.thighM-limbs.shinM);
    const hem=style==='farmer-dhoti'?hip*.54:style==='short-tunic'?hip*.47:ankle+.07;
    const dhoti=style.includes('dhoti')||style==='movement-wrap';
    for(const side of [-1,1]){
      const x=side*hw*.56, width=dhoti?hw*.72:hw*.53;
      shell([[x,hem,width*.45,cd*.53,.003],[x,hip*.46,width*.88,cd*.76,.004],[x,hip*.74,width*1.08,cd*.82,.005],[x*.83,hip*.94,width*.9,cd*.80,0],[x*.5,hip+L*.06,width*.76,cd*.66,0]],20);
    }
    if(style!=='bare-shoulder-dhoti'){
      const shoulder=armored?1.10:1.02;
      const lo=style==='gold-armour-tunic'?hip-.12:style==='short-tunic'?hip-.07:waist-.04;
      shell([[0,lo,hw*.93,cd*.99,0],[0,waist,hw*.94,cd*1.02,0],[0,hip+L*.6,sw*.93,cd*1.08,0],[0,hip+L*.96,sw*shoulder,cd*.91,0]],24);
      if(armored)for(const sign of [-1,1])shell([[sign*sw*.75,hip+L*.70,sw*.28,cd*.45,0],[sign*sw*.86,hip+L*.93,sw*.32,cd*.52,0],[sign*sw*.76,hip+L*.99,sw*.22,cd*.37,0]],16);
    }
    if(['angavastram-dhoti','bare-shoulder-dhoti','farmer-dhoti','movement-wrap'].includes(style)){
      const sign=style==='movement-wrap'?1:-1, w=style==='bare-shoulder-dhoti'?.085:.10;
      ribbon(pos,[[sign*sw*.75,hip+L*.96,-cd*.35],[sign*sw*.60,hip+L*.82,cd*.79],[0,hip+L*.53,cd*1.10],[-sign*hw*.72,waist,cd*.96]],w,.006);
      if(style==='bare-shoulder-dhoti')ribbon(pos,[[sign*sw*.73,hip+L*.96,-cd*.51],[sign*sw*.48,hip+L*.58,-cd*.99],[0,hip-.08,-cd*.90]],.09,.005);
    }
  }
}

''' + s[end:]
s=s.replace('return {geometry, positions: flat, vertices:', 'return {headStart,hairStart,hairEnd,clothStart,geometry, positions: flat, vertices:')
Path('anatomy_recovery_WIP.mjs').write_text(s)
