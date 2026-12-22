// Pleated angavastram. Cross sections follow front ribs, shoulder and
// rear, with free travel below the lower back. Ends have closed edges.
import {V,PI,TAU,curve,mix,sm,ga,sat,sin,cos,rgb,plus,dif,local,rot,Z,X,Y} from "./weave.js";
const stations=[
  // x y z half width | width y, z slope | outward y z | free
  [-39,28,32,7,-.3,.44,0,1,0],
  [-33,42,36,13,-.38,.48,0,1,0],
  [-24,52,42,16,-.42,.29,0,1,0],
  [-8,65,44,18,-.52,.1,0,1,0],
  [8,80,44,19,-.53,-.06,0,1,0],
  [19,99,45,19,-.54,-.21,0,1,0],
  [29,118,44,18,-.41,-.34,.05,1,0],
  [36,138,40,18,-.37,-.36,.2,.96,0],
  [39,156,32,17,-.22,-.27,.45,.85,0],
  [40,172,20,16,-.12,-.11,.78,.6,0],
  [40,179,2,16,-.07,0,1,0,0],
  [39,174,-17,16,-.16,.02,.84,-.56,0],
  [38,159,-30,17,-.19,.18,.43,-.9,0],
  [37,137,-37,18,-.1,.31,.2,-1,.1],
  [34,109,-42,20,.1,.24,0,-1,.2],
  [28,73,-45,23,.12,.12,0,-1,.31],
  [24,41,-49,24,.18,.06,0,-1,.43],
  [21,8,-54,25,.25,.04,0,-1,.54],
  [19,-23,-58,26,.47,.05,0,-1,.66],
  [17,-50,-61,26,.56,-.02,0,-1,.79],
  [16,-74,-62,27,.66,-.06,0,-1,.93],
  [15,-88,-63,27,.7,-.1,0,-1,1]
];
export function angavastram(m,k,d){
  const M=(stations.length-1)*5,phase=k.t*4.5,drive=k.run+.55*k.leap+.5*k.drive;
  let r,q;
  m.grid(64,M,(u,t,i,j)=>{
    if(i===0){
      r=curve(stations,j/5);
      q=k.hips.clone().slerp(k.upper,sm(0,135,r[1])*.73+.27);
    }
    const [cx,cy,cz,width,sy,sz,ny,nz,free]=r;
    const a=TAU*u,v=sin(a),back=cos(a);
    const fold=1.22*sin(v*7.12+1.55*t+.3*sin(t*12))+.73*cos(v*13.6+2*t);
    const thickness=(1.31*back+fold)*(1+.31*free);
    const span=v*width;
    let x=cx+span;
    let y=cy+span*sy+ny*thickness;
    let z=cz+span*sz+nz*thickness;
    // Slide over the ribcage instead of cutting a flat diagonal through it.
    if (j<48) {
      let rx=52+11*sm(70,123,y),rz=38+6*sm(74,108,y);
      if(d.id==="ila"){rx-=6.5*ga(y,70,22);rz-=3.5*ga(y,70,22);}
      else if(d.id==="tata"){rx+=3*ga(y,48,22)-3*sm(80,140,y);rz+=5.2*ga(y,48,22);}
      const envelope=rz*Math.sqrt(Math.max(.01,1-(x/rx)**2));
      z=mix(z,Math.max(z,4+thickness+envelope),sm(19,43,y)*sm(169,145,y));
    }else if(d.id==="tata"){
      z-=6.0*ga(y,126,26);
    }
    const swing=free*free;
    x+=swing*(7*sin(phase-t*11)+4*cos(7*t+phase*.5)+14*drive);
    y+=swing*(5*sin(v*3+phase)+25*drive-1.7*fold);
    z+=swing*(5*cos(phase-t*7+v)-58*drive-3*fold);
    let p=V(x,y,z).applyQuaternion(q).add(k.root);
    // A tuck near the hip, arced lead edge and a loose hem behind.
    if(free>.42) {
      for (const leg of k.legs) {
        const delta=dif(leg.knee,leg.p);
        const probe=plus(leg.p,delta,sat(delta.dot(dif(p,leg.p))/delta.lengthSq()));
        const diff=dif(p,probe),r=diff.length();
        if(r<46&&r>1e-5)p.addScaledVector(diff,sm(.42,.57,free)*(46/r-1));
      }
    }
    if(k.graspCloth&&j<35&&i>26){
      // The pinch travels with a material vertex. Spring return and asymmetric
      // falloff keep the other edge, hip tuck and shoulder attached.
      const h=k.graspCloth, dx=i-48,dy=j-15;
      const span=width*(1+v);
      const fall=sm(23,2,span)*sm(0,13,j)*sm(34,16,j);
      p.addScaledVector(h.offset,fall*h.close);
      const clamp=sm(14,7,Math.abs(dx))*sm(9,3,Math.abs(dy))*h.close;
      if(clamp>0){
        const fold=h.pin.clone().addScaledVector(h.along,dy*4.35)
          .addScaledVector(h.across,span+6*sm(0,-2,dy))
          .addScaledVector(h.normal,.607*Math.tanh(dx*.53));
        p.lerp(fold,clamp);
      }
    }
    const edge=((v>.52&&v<.74)||(v>.79&&v<.91));
    const hem=(j>=96&&j<99)||(j>=101&&j<103);
    const color=edge||hem?d.stripe:Math.abs(v)>.97||j>103?rgb(d.wrap,.81):d.wrap;
    return [p,.95+.055*fold+.032*cos(v*15-1.3*t)-.13*sm(.82,1,Math.abs(v)),color];
  },d.wrap,.48,.038);
}
export function braid(m,k,d){
  const start=V(0,34,-40).applyQuaternion(k.headQ).add(k.head);
  const pts=[];
  for(let j=0;j<=40;j++){
    const t=j/40,r=10.4-4*t;
    const p=V(7*t+Math.sin(t*6-k.t*3.1)*t*13,229-221*t,-46-13*t-30*k.run*t*t).applyQuaternion(k.upper).add(k.root);
    p.lerp(start,sm(.14,0,t));
    pts.push([p,r]);
  }
  for(let i=0;i<3;i++){
    let thread=[];
    for(let j=0;j<pts.length;j++){
      const [p,r]=pts[j],a=i*TAU/3+j*.96;
      thread.push([p.x+.65*r*sin(a),p.y,p.z+.46*r*cos(a),r*.63,r*.58]);
    }
    m.lock(thread,rgb(d.hair,1+i*.16),.38,.09,Z,10,2);
    if(!i)m.lock(thread.map(([x,y,z,w])=>[x-w*.7,y,z-w*.6,.82]),0xd6e1e7,.15,.48,Z,6,2);
  }
  m.move(local(pts.at(-1)[0],rot()),()=>{
    m.loft([[-25,3,2],[-20,6,5],[-6,4,3],[-2,5,5],[1,4,4]],d.hair,.52,.082,20);
    m.loft([[-4,7,7],[-1,7.5,7.5],[3,7,7]],0xc8d8de,.42,.4,22);
  });
}
