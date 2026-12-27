"""Isolated geometry source instrumentation; never changes locked art or original WIP."""
from pathlib import Path
s=Path('production/cast_review_v1/independent_asset_audit/anatomy_recovery_WIP.mjs').read_text()
s=s.replace("../../../vendor/three.module.min.js","../../vendor/three.module.min.js").replace("const shape = {","const shape = a.hairShape || {").replace("const style=styles[id];","const style=a.clothStyle || styles[id];")
# material-region tags on actual emitted vertices, for render only
s=s.replace("function faceOrgans(pos, a) {","function faceOrgans(pos, a) {\n const marks=[];const mark=(kind,start)=>marks.push([kind,start,pos.length]);")
s=s.replace("const rings = [];","const eyeStart=pos.length; const rings = [];",1)
s=s.replace("for (let i = 0; i < rings.length - 1; i++) stitch(pos, rings[i], rings[i + 1]);","for (let i = 0; i < rings.length - 1; i++) stitch(pos, rings[i], rings[i + 1]);mark('eye',eyeStart);",1)
s=s.replace("tube(pos, lidStations, 6, 1.8);","{let p=pos.length;tube(pos, lidStations, 6, 1.8);mark('lid',p);}")
s=s.replace("tube(pos, browStations, 6, 2.0);","{let p=pos.length;tube(pos, browStations, 6, 2.0);mark('brow',p);}")
s=s.replace("tube(pos, st, 8, 2.0);","{let p=pos.length;tube(pos, st, 8, 2.0);mark('lip',p);}",1)
s=s.replace("tube(pos, bridge, 6, 1.8);\n}","tube(pos, bridge, 6, 1.8);\n return marks;\n}")
s=s.replace("faceOrgans(pos, profile);","const organMarks=faceOrgans(pos, profile);")
# expanded hairstyle shapes, not palette-only: actual pigtails, hood/turban caps, wrap cloth, headband
at="  } else if(shape==='crown'){"
s=s.replace(at,"""  } else if(shape==='pigtails'){
    for(let side of [-1,1]){let prev=null;for(let j=0;j<=20;j++){let t=j/20;let r=.015*(1-.5*t);let rr=ring(side*(W*.78+.012*Math.sin(t*2)),H*.79-H*.90*t,-D*.49-.045*t,r,r*.8,12,2);if(prev)stitch(pos,prev,rr);prev=rr}}
  } else if(['hood','turban','wrap','longwrap','band'].includes(shape)){
    let prev=null;const ext=shape==='hood'?1.20:shape==='turban'?1.13:1.04;
    const zs=shape==='hood'?[-.01,-.008,-.01,-.016]:[0,0,-.002,-.004];
    for(let j=0;j<4;j++){const t=j/3;const base=shape==='band'?.67:shape==='hood'?.52:.72;let rr=ring(0,H*(base+.27*t),zs[j],W*ext*(1-.31*t*t),D*ext*(1-.35*t*t),24,2.2);if(prev)stitch(pos,prev,rr);prev=rr}
    if(shape==='hood'||shape==='longwrap'){let prev=null;for(let j=0;j<10;j++){let t=j/9;let rr=ring(W*.64,H*.70-H*1.1*t,-D*.77-.045*t,.013*(1-.45*t),.016*(1-.3*t),14,2);if(prev)stitch(pos,prev,rr);prev=rr}}
""" + at)
# actual garment styles and accessory shape per role, retain original existing profiles
s=s.replace("const long=['long-hollow-robe','stiff-robe','war-cloak','sari'].includes(style);","const long=['long-hollow-robe','stiff-robe','war-cloak','sari','frock','delegate-robe','scribe-robe','patient-robe','king-robe','wind-robe','healer-robe','mountain-robe','traveller-robe','gatekeeper-robe','spy-robe'].includes(style);")
s=s.replace("const armored=['gold-armour-tunic','scale-armor'].includes(style);","const armored=['gold-armour-tunic','scale-armor','guard-armour'].includes(style);")
s=s.replace("const flare=style==='long-hollow-robe'?1.65:style==='war-cloak'?1.4:1.14;","const flare=({'long-hollow-robe':1.65,'war-cloak':1.4,'frock':1.60,'delegate-robe':1.24,'scribe-robe':1.02,'patient-robe':1.18,'king-robe':1.55,'wind-robe':1.44,'healer-robe':1.16,'mountain-robe':1.30,'traveller-robe':1.20,'gatekeeper-robe':1.15,'spy-robe':1.04})[style]||1.14;")
s=s.replace("const hem=style==='sari'?.07:.10;","const hem=style==='sari'?.07:style==='frock'?hip*.45:style==='scribe-robe'?hip*.29:style==='gatekeeper-robe'?hip*.18:.10;")
s=s.replace("const hem=style==='farmer-dhoti'?hip*.54:style==='short-tunic'?hip*.47:ankle+.07;","const hem=style==='farmer-dhoti'?hip*.54:style==='boatman-dhoti'?hip*.58:style==='short-tunic'?hip*.47:style==='competitor'?hip*.68:ankle+.07;")
# mark garment pieces; render per-piece palette not changing geometry
s=s.replace("  function shell(sections, sides=28){","  const marks=[];\n  function shell(sections, sides=28){const start=pos.length;")
s=s.replace("if(prev)stitch(pos,prev,rr);prev=rr;}\n  }\n  const sw","if(prev)stitch(pos,prev,rr);prev=rr;}\n  marks.push(['shell',start,pos.length]);}\n  const sw")
# identify existing ribbon parts separately via wrapper
s=s.replace("function ribbon(pos, points, width, depth=.003)","function rawRibbon(pos, points, width, depth=.003)")
s=s.replace("  const sw=torso.shoulderWidthM", "  function ribbon(pos,points,width,depth){let start=pos.length;rawRibbon(pos,points,width,depth);marks.push(['ribbon',start,pos.length]);}\n  const sw=torso.shoulderWidthM")
s=s.replace("\n  }\n}\n\nfunction applyStoop","\n  }\n  // Distinct construction details for new wardrobe role types.\n  const Y=hip+L*.42;const Z=cd*1.12;\n  if(['delegate-robe','king-robe','scribe-robe','healer-robe','gatekeeper-robe'].includes(style)) {ribbon(pos,[[-sw*.85,hip+L*.92,Z*.55],[-sw*.48,Y,Z],[-sw*.10,waist,Z]],style==='king-robe'?.13:.055,.009);ribbon(pos,[[sw*.85,hip+L*.92,Z*.55],[sw*.48,Y,Z],[sw*.10,waist,Z]],style==='king-robe'?.13:.055,.009);}\n  if(['messenger','traveller-robe','spy-robe','festival','follower','wind-robe','patient-robe'].includes(style)) {ribbon(pos,[[sw*.72,hip+L*.98,-cd*.40],[sw*.50,hip+L*.85,Z],[0,Y,Z],[-hw*.72,waist,Z*.8]],style==='festival'?.11:.07,.008);}\n  if(['king-robe','wind-robe','traveller-robe','spy-robe'].includes(style))ribbon(pos,[[0,hip+L*.98,-cd],[0,Y,-cd*1.2],[0,hip*.63,-cd*1.25],[0,hip*.17,-cd]],hw*1.6,.008);\n  return marks;\n}\n\nfunction applyStoop")
s=s.replace("cloth(pos, profile);","const clothMarks=cloth(pos, profile);")
s=s.replace("return {headStart,hairStart,hairEnd,clothStart,geometry,","return {headStart,hairStart,hairEnd,clothStart,organMarks,clothMarks,geometry,")
Path('production/review_render_catalog/anatomy_catalog.mjs').write_text(s)
