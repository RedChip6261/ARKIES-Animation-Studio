// Swept locks, not repeated spheres. Bias the hooks by a deterministic
// azimuth so their silhouette reads differently from each camera.
import {V,cos,sin,PI,TAU,sm,ga,mix,rgb,local,rot,X,Y,Z,gold,amber} from "./weave.js";
function tuft(m,points,c,dir=Z,edge=.49){
  m.lock(points,c,edge,.09,dir,11,3,false,(p,a,f,s)=>[p,s*(.84+.16*cos(a)+.13*ga(f,.45,.2)+.053*cos(a*5+f*2))]);
}
function hairCap(m,d){
  const cropped=d.id==="boy"||d.id==="guru"||d.id==="tata";
  const apex=cropped?66:69;
  m.grid(64,25,(u,v)=>{
    const a=TAU*u,c=cos(a),start=(cropped?8:2)+sm(-.4,.80,c)*(cropped?36:40)-1.63*sin(a*4+.82);
    const y=mix(start,apex,v),r=Math.pow(Math.max(1e-7,1-((y-33)/(apex-33))**2),.436);
    return [V((cropped?32.4:34)*r*sin(a),y,-3.8+(cropped?35.5:37)*r*c),.78+.08*sin(11*a+v*4)];
  },d.hair,.8,.05);
  const sh=d.id==="shiva",n=cropped?19:21;
  for(let j=0;j<n;j++){
    const a=(j+.47)*TAU/n,x=sin(a),z=cos(a),s=sm(-.65,.58,z),rnd=sin(9.1*j+3.35),hook=sh?7.2:2.6;
    const r=(b,h,t,w,g)=>[b*x+t*z,h,b*z-t*x-4,w,g];
    const tint=rgb(d.hair,.98+.14*sin(4*j));
    const top=sh?68:cropped?63:66;
    tuft(m,[
      r(4,top,-3,4,1),r(18,top-3,2,7,sh?5.3:3.5),
      r(29,top-12+4*s,5,8.6,sh?6.6:4),
      r(cropped?31:34,32+12*s+rnd*2,3,sh?9.3:7.2,sh?6:3),
      r(cropped?30:33,19+20*s+rnd*3,-1,7,sh?5:3),
      r(cropped?27:31,10+24*s+rnd*3,-hook,4,sh?3.5:2.2),
      r((cropped?24:34)+rnd*2,(cropped?7:3)+31*s+rnd*4, -hook*1.76,.01,.01),
    ],tint,V(x,.05,z));
  }
}
function curls(m,d){
  for(let j=0;j<7;j++){
    const s=j%2===0?1:-1,dy=sin(j*7.4)*3,r=14+j*2.9;
    tuft(m,[[4*s,58+dy,-3,2],[s*(7+j*2),68+dy,-15,6,4.8],
            [s*r,65+dy,-24,7.6,5.9],[s*(r+5),57+dy,-25,6.7,5.2],
            [s*(r+8),53+dy,-20,4,3],[s*(r+11),57+dy,-17,2,1.9],
            [s*(r+11.5),62+dy,-15,.02]],rgb(d.hair,1.16+.14*cos(j*4)),Z);
  }
  // Shallow arcs from crown to temple, each turning back into its neighbour.
  for(let s of [-1,1]){
    for(let i=0;i<5;i++){
      const a=.54-i*.51,h=sin(i*7.3+s)*3.8;
      const r=(rad,y,offset,w,z)=>[s*(rad*cos(a)-offset*sin(a)),y,-5+rad*sin(a)+offset*cos(a),w,z];
      const b=sm(.37,.84,sin(a)),length=3*sin(i*5.2+s*2.3);
      tuft(m,[
        r(13,63+h,-8,2,1),r(24,59+h,4,7.2,5.4),r(33,50+h,8,8.3,5.7),
        r(36,43+5*b+h,2,8,5.6),r(38+length,35+5*b+h,-6,6.6,4.3),
        r(42+length,33+6*b+h,-11,3.7,2.9),r(42+length,38+9*b+h,-14,.02,.03)
      ],rgb(d.hair,1.11+.11*sin(4*i+s)),V(s*cos(a),.1,sin(a)));
    }
    for(let j=0;j<5;j++){
      const a=-(.16+.34*j),c=cos(a),z=sin(a),h=3*sin(j*5+s),r=(n,y,t,w,k)=>[s*(n*c-t*z),y,n*z+t*c-4,w,k];
      tuft(m,[r(20,46,1,3,2),r(29,38,1,7.6,5),r(34,25+h,6,8.1,5.8),r(33,15+h,3,6.6,4.8),r(35,11+h,-4,4.2,2.9),r(39,14+h,-6,1.9,1.3),r(39,19+h,-8,.02,.02)],rgb(d.hair,.92+.18*cos(4*j)),V(s*c,.1,z));
    }
    tuft(m,[[s*18,49,18,3],[s*27,39,19,7,5],[s*30.2,28,12,5,4],[s*28,19,8,3,2],[s*32,14,10,.04]],d.hair,V(s,0,.52));
  }
  // Open the part directly over the tilak, keep all hooks clear of the eyes.
  const front=[
    [[11,57,20,2],[6,59,29,9,6],[-5,51,34,10,6],[-14,43,32,8,5],[-24,39,28,6,4],[-35,40,20,3,2],[-39,45,13,.01]],
    [[12,56,19,1],[6,55,29,5,4],[-4,49,33,6,5],[-10,38,34,4,3],[-16,32,32,2,1.6],[-23,33,28,.01]],
    [[5,55,26,2],[14,55,30,8,6],[21,47,28,7.6,5.2],[24,38,23,6.1,4],[33,35,17,3.6,2.1],[42,38,10,.01]],
    [[8,60,22,.01],[17,62,24,6,4],[24,59,20,7,4.8],[33,52,17,6,3.8],[41,51,12,2.8,2.1],[45,57,9,.01]],
    [[9,60,22,.1],[4,68,21,6,4],[-7,70,19,7,5],[-18,64,18,6,4],[-28,57,17,5,3],[-36,59,14,3,2],[-38,65,12,.03]],
    [[8,57,23,.2],[9,64,28,5,4],[3,72,22,4,3],[-5,75,15,2,1.8],[-11,76,7,.01]],
    [[11,56,26,.3],[10,60,32,3,2],[0,53,38,2.1,1.9],[-8,41,39,1.7,1.2],[-11,31,36,1,.8],[-18,29,33,.02]],
    [[14,56,25,.3],[20,55,33,2.5,2.3],[26,43,29,2,1.9],[30,38,25,1.6,1.1],[40,41,17,.03]]
  ];
  front.forEach((p,i)=>tuft(m,p,rgb(d.hair,1.08+.14*cos(i*3.1)),Z,i>5?.26:.58));
}
function crop(m,d){
  const swept=d.id==="student";
  if(!swept&&d.id!=="boy"&&d.id!=="ila"&&d.id!=="lakshmi")return;
  const s=swept?1:-1;
  for(let j=0;j<7;j++){
    const off=(j-3)*6.6;
    const deep=(d.id==="ila"||d.id==="lakshmi"?4:swept?10:1)+2.7*sin(j*4);
    const curve=swept?11:5;
    const reach=off+curve;
    tuft(m,[[(off-curve)*s*.8,59,16,3,1.5],[(off-curve*.5)*s,55+2*sin(j),25,7,4.5],[off*s,48,31-Math.abs(off)*.3,6,4],[(reach-1)*s,43-deep*.5,32-Math.abs(reach)*.37,4.1,3],[s*(reach+2),38-deep,32-Math.abs(reach)*.41,.02,.02]],rgb(d.hair,1.16+.15*cos(5*j)));
  }
}
export function groom(m,d){
  if (d.id==="shiva") {
    m.move(p=>{
      // Raise only the centre of the hairline to expose the red tilak.
      const strength=sm(12,31,p.z)*sm(22,5,Math.abs(p.x))*sm(59,26,p.y);
      p.y+=13.8*strength;
      p.z-=2.8*strength;
      return p;
    },()=>hairCap(m,d));
  }else if(d.id==="lakshmi"){
    m.grid(64,30,(u,v)=>{
      const a=TAU*u,f=cos(a),low=mix(5,39,sm(-.55,.65,f))+2.1*ga(sin(a),0,.15)*sm(.2,.95,f);
      const y=mix(low,65.2,v),r=Math.pow(Math.max(1e-7,1-((y-33)/(65.2-33))**2),.44);
      const strand=.86+.12*cos(37*a+.6*sin(v*8))+.065*cos(71*a);
      return [V(31.7*r*sin(a),y,-3.4+34.1*r*cos(a)),strand];
    },d.hair,.55,.025);
    // Thin combed-back locks follow the scalp toward the nape.
    for(const side of [-1,1])for(let i=0;i<10;i++){
      let a=(i+.7)/10*PI;
      tuft(m,[[side*2,64,0,1.5],[side*(12+5*sin(a)),60,17*cos(a),2.1,1.3],
        [side*(25+3*sin(a)),47,30*cos(a),2.2,1.2],
        [side*30*sin(a),31,-22-6*sin(a),2.5,1.4],[side*8,19,-36,.1,.1]],
        rgb(d.hair,.86+.08*cos(i*3)),V(side,0,.25),.2);
    }
  }else hairCap(m,d);
  if(d.id==="shiva")curls(m,d);else if(d.id!=="lakshmi")crop(m,d);
  if(d.id==="guru"||d.id==="ila"||d.id==="lakshmi"){
    const y=d.id==="ila"?45:d.id==="lakshmi"?22:31;
    m.move(local(V(0,y,-36),rot(-18)),()=>{
      m.loft([[-15,1,2],[-11,11,9],[-4,15.3,13.5],[6,16.4,13.8],[12,11,10],[15,.02]],d.hair,.55,.043,24);
      for(let i=0;i<10;i++){
        let a=i*TAU/10,c=cos(a),s=sin(a);
        tuft(m,[[5*s,-12,5*c,1],[14*s,-8,12*c,5,3],[16*s,0,14*c,5,2],[13*s,9,11*c,5,2],[0,15,0,.1]],rgb(d.hair,1+.17*cos(4*i)),V(s,.12,c));
      }
    });
  }
}
export function moveHair(m,k){
  if(!k.hairMotion&&!m.animatedHair)return;
  const {x=0,y=0,z=0}=k.hairMotion||{};
  const rest=m.hairRest||(m.hairRest=m.pos.slice(0,3*m.n));
  for(let i=m.hairStart*3;i<rest.length;i+=3){
    const u=rest[i],v=rest[i+1],w=rest[i+2],edge=sm(29,45,Math.hypot(u,w));
    const gain=.8*sm(72,15,v)*edge+.9*sm(15,-13,v)+.32*sm(55,90,v);
    m.pos[i]=u+x*gain;m.pos[i+1]=v+y*gain;m.pos[i+2]=w+z*gain;
  }
  m.animatedHair=!!k.hairMotion;
  m.g.attributes.position.needsUpdate=true;m.g.computeVertexNormals();
}
