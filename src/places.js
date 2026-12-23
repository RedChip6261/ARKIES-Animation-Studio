// Pallavapadu scene kit. Coordinates are Sunforge units, Y up and +Z forward.
// Run once after buildWorld. Only the requested set is resident. Authored
// geometry is batched by landmark, with one shared wind / lighting shader.
import {T,V,rgb,PI,TAU,cos,sin,mix,sat} from './weave.js';
import {LANDSCAPES,landscape,dressLand} from './landscapes.js';
export const PLACES=[
 ['terrace','Sunforge terrace'],['courtyard','Shakti Stone courtyard'],
 ['village','Pallavapadu lane'],['home','Lakshmi’s courtyard'],
 ['gurukul','Gurukul'],['training','Training ground'],
 ['pond','Lotus pond'],['temple','Marri Mandapam'],['forest','Forest path'],...LANDSCAPES
].map(([id,label])=>({id,label}));
function random(s){return (a=0,b=1)=>a+(b-a)*((s=(Math.imul(s,1664525)+1013904223)>>>0)/4294967296)}
function paper(w,h){
 const c=document.createElement('canvas'); c.width=w;c.height=h;
 return c.getContext('2d');
}
function tex(ctx){
 const t=new T.CanvasTexture(ctx.canvas);t.anisotropy=2; return t;
}
const red=0xb55135, gold=0xe7ad55, sienna=0x82422e, teak=0x603632, cream=0xffdfa8, soot=0x372431, slate=0x555565;
// A batch contains geometry, never a billboard or an image of a character.
function batch(parent,mat,name,x,z,yaw=0,y=0){
 const p=[],cols=[],co=cos(yaw),si=sin(yaw);
 function tri(a,b,c,color,k=1,wind=0){
  const v=rgb(color,k);
  for(const q of [a,b,c]){
   p.push(q[0],q[1],q[2]);
   const gain=q[3]??1;
   cols.push(v[0]*gain,v[1]*gain,v[2]*gain,wind*(q[4]??1));
  }
 }
 function quad(a,b,c,d,C,k=1,w=0){tri(a,b,c,C,k,w);tri(a,c,d,C,k,w)}
 function box(u,h,v,W,H,D,C,k=1,top=W,depth=D){
  const ring=(r,d,f)=>[[-1,1],[1,1],[1,-1],[-1,-1]].map(([a,b])=>[u+r*a*.5,f,v+d*b*.5]);
  let r=ring(W,D,h),s=ring(top,depth,h+H);
  for(let i=0;i<4;i++){
   const j=(i+1)%4;
   quad(r[i],r[j],s[j],s[i],C,k*[.94,.76,.84,.99][i])
  }
  quad(...s,C,k*1.09);quad(...r,C,k*.65);
 }
 function lathe(u,h,v,rows,C,N=10){
  let old;
  for(const [height,r,g=1,shift=0,dx=0] of rows){
   let f=[];
   for(let i=0;i<N;i++){
    const a=TAU*i/N;
    f.push([u+dx+r*sin(a),h+height,v+shift+r*cos(a),g*(.85+.16*cos(a+yaw+1))])
   }
   if(old)for(let i=0;i<N;i++){
    const j=(i+1)%N;
    quad(old[i],old[j],f[j],f[i],C)
   }
   old=f
  }
 }
 function branch(pts,C,N=7){
  let old;const guide=V(0,0,1);
  pts.forEach((p,i)=>{
   const t=V(...pts[Math.min(pts.length-1,i+1)]).sub(V(...pts[Math.max(0,i-1)])).normalize();
   if(Math.abs(t.dot(guide))>.97)guide.set(1,0,0);
   const a=V().crossVectors(guide,t).normalize(),b=V().crossVectors(t,a);
   const f=Array.from({length:N},(_,j)=>{
    const ang=j*TAU/N;
    const q=V(...p).addScaledVector(a,cos(ang)*p[3]).addScaledVector(b,sin(ang)*p[3]);
    return [q.x,q.y,q.z,(p[4]||1)*(.86+.18*sin(ang+.8))]
   });
   if(old)for(let j=0;j<N;j++){
    const k=(j+1)%N;quad(old[j],old[k],f[k],f[j],C)
   }
   old=f;
  })
 }
 function finish(){
  const g=new T.BufferGeometry();
  g.setAttribute('position',new T.Float32BufferAttribute(p,3));
  g.setAttribute('pigment',new T.Float32BufferAttribute(cols,4));
  const m=new T.Mesh(g,mat);m.position.set(x,y,z);m.rotation.y=yaw;
  m.name=name;m.renderOrder=-4;parent.add(m);return m;
 }
 return {tri,quad,box,lathe,branch,finish,
  at:(u,h,v)=>[x+co*u+si*v,y+h,z-si*u+co*v]}
}
const wash=`
uniform float night;
vec3 wash(vec3 c,vec3 P){
 vec3 blue=c*vec3(.28,.41,.61)+vec3(.013,.025,.083);
 c=mix(c,blue,night);
 float fog=smoothstep(800.,7900.,distance(P,cameraPosition));
 vec3 dust=mix(vec3(1.,.809,.639),vec3(.165,.29,.41),night);
 return mix(c,dust,min(.8,.1*fog+sqrt(fog)*.66));
}`;
function surface(uniforms){
 return new T.ShaderMaterial({uniforms,side:T.DoubleSide,
  vertexShader: `
   attribute vec4 pigment; varying vec3 C,P;
   uniform float breeze,seconds;
   ${wash}
   void main(){
    P=(modelMatrix*vec4(position,1.)).xyz;
    float n=sin(P.x*.012+seconds*1.87+P.z*.008)+.37*cos(seconds*3.8+P.y*.022);
    P.xz+=vec2(1.,.38)*n*breeze*pigment.a;
    C=wash(pigment.rgb,P);gl_Position=projectionMatrix*viewMatrix*vec4(P,1.);
   }`,
  fragmentShader:`
   varying vec3 C,P;uniform sampler2D grain;
   void main(){
    vec2 uv=(P.xy+P.zy*.63+P.zx*vec2(.36,.17))*.0025;
    vec3 n=texture2D(grain,uv).rgb;
    gl_FragColor=vec4(C*(.923+.15*n.x),1.);
   }`
 })
}
function makeGrain(){
 const c=paper(256,256), r=random(87), a=c.createImageData(256,256);
 for(let i=0;i<a.data.length;i+=4){a.data[i]=r(0,256);a.data[i+3]=255}
 c.putImageData(a,0,0);
 const t=tex(c);t.wrapS=t.wrapT=T.RepeatWrapping;return t;
}
// Project the static courtyard meshes onto one sun mask. Animated actors retain
// the original live render target. The movable plinth has its own contact field.
function bake(root){
 const c=paper(1024,1024),scale=1024/10000;
 c.fillStyle='#000';c.fillRect(0,0,1024,1024);c.fillStyle='#fff';
 root.updateMatrixWorld(true);
 root.traverse(m=>{
  if(!m.isMesh || m.userData.skipBake)return;
  const a=m.geometry.attributes.position.array;
  const mat=m.matrixWorld.elements;
  c.beginPath();
  const p=[];
  for(let i=0;i<a.length;i+=3){
   const x=a[i], y=a[i+1]+mat[13], z=a[i+2];
   p.push(512+(mat[0]*x+mat[8]*z+mat[12]+.67*y)*scale,512+(mat[2]*x+mat[10]*z+mat[14]-.38*y)*scale);
   if(p.length===6){
    const [u,v,b,d,e,f]=p;
    c.moveTo(u,v);
    if((b-u)*(f-v)>(d-v)*(e-u)){c.lineTo(b,d);c.lineTo(e,f)}
    else{c.lineTo(e,f);c.lineTo(b,d)}
    c.closePath();p.length=0;if(i%576===6){c.fill();c.beginPath()}
   }
  }
  c.fill()
 });
 return tex(c)
}
// Preserve the cel panorama and paving. The extended shaders are separate
// materials which share the original target, foot uniforms and sky texture.
function dress(base,sky,U){
 const out=base.clone();
 out.uniforms={...base.uniforms,...U};
 const common=`
 uniform float night,seconds;
 vec3 moonSky(vec3 c,vec3 ray){
  float l=dot(c,vec3(.24,.58,.18));
  vec3 b=mix(vec3(.022,.044,.132),vec3(.14,.30,.46),pow(l,2.3));
  b*=1.-smoothstep(.10,.48,ray.y)*.6;
  float m=length(ray-vec3(.067,.139,-.988));
  b+=vec3(.37,.56,.66)*exp(-20.*m)+vec3(.67,.66,.58)*(1.-smoothstep(.030,.0315,m));
  vec2 cell=ray.xy*215.;
  vec2 f=fract(cell)-.5;
  float id=fract(sin(dot(floor(cell),vec2(48.125,129.13)))*3641.18);
  b+=.5*smoothstep(.12,.22,ray.y)*(1.-smoothstep(.02,.22,length(f)))*step(.987,id);
  return mix(c,b,night);
 }`;
 if(sky){
  out.fragmentShader=common+base.fragmentShader.replace('gl_FragColor=vec4(c,1.);','gl_FragColor=vec4(moonSky(c,d),1.);')
 }else{
  out.fragmentShader=common+`
 uniform sampler2D sunmask;
 uniform vec2 altar;
 uniform float afloat,hasStone,road,scroll;
 `+base.fragmentShader
   .replace('vec2 p=P.xz+vec2(0.,travel);','vec2 p=P.xz+vec2(0.,scroll);')
   .replace('smoothstep(1100.,3600.,dist)','smoothstep(1300.,7600.,dist)')
   .replace('float contact=oc',`
   s*=1.-smoothstep(.489,.50,max(abs(q.x-.5),abs(q.y-.5)));
   float contact=oc`)
   .replace('vec3 mist=mix',`
   vec2 uv=vec2(.5)+p*vec2(.0001,-.0001);
   float fixedSun=texture2D(sunmask,uv,1.35).r;
   fixedSun*=1.-smoothstep(.47,.495,max(abs(uv.x-.5),abs(uv.y-.5)));
   vec2 baseP=p-altar;
   vec2 rP=baseP+vec2(0.,89.);
   float rayH=clamp((-baseP.y-54.)/.38,0.,697.);
   vec2 smask=abs(rP-vec2(.67,-.38)*rayH)-vec2(205.-70.*smoothstep(435.,713.,rayH),106.);
   vec2 bbox=max(abs(rP)-vec2(197.,119.),vec2(0.));
   float stoneAO=hasStone*(.32*exp(-length(bbox)*.019)+.38*(1.-smoothstep(-28.,22.,max(smask.x,smask.y))));
   vec3 dustRoad=vec3(.793,.51,.325)*n+.027*k;
   c=mix(c,dustRoad*(1.-vec3(1.,1.,.71)*min(.71,s+contact)),road);
   c*=1.-vec3(.97,.92,.68)*min(.65,stoneAO+.35*fixedSun);
   c=mix(c,c*vec3(.24,.37,.62)+vec3(.008,.018,.054),night);
   vec3 mist=mix`)
   .replace('vec3 farColor=mix',`
   if(afloat>.5 && p.y < -112.+14.*sin(p.x*.006)){
    float rip=noise(p*vec2(.013,.079)+vec2(0.,-.75*seconds));
    float swell=noise(p*vec2(.009,.029)+vec2(-.18*seconds,.48*seconds));
    vec3 reflectRay=normalize(vec3(ray.x+.026*(rip-.5),-ray.y+.088*(swell-.5),ray.z));
    vec2 tc=vec2(.5+atan(-reflectRay.x,-reflectRay.z)/6.283185,.453+asin(reflectRay.y)*.89);
    vec3 sh=moonSky(textureLod(pan,tc,1.8).rgb,reflectRay);
    vec3 pool=mix(vec3(.111,.346,.327),vec3(.027,.127,.218),night);
    c=mix(pool,sh,.35+.20*rip)+vec3(.31,.38,.45)*smoothstep(.70,.91,rip*swell);
    float rho=length(p-vec2(105.,-396.));
    float ring=mod(rho-49.*seconds,160.);
    c+=vec3(.37,.46,.56)*exp(-.008*rho)*line(ring-87.-6.*swell,1.7);
    c*=1.-.34*fixedSun;
   }
   sky=moonSky(sky,ray);
   mist=mix(mist,vec3(.166,.281,.412),night);
   vec3 farColor=mix`)
   .replace('smoothstep(1900.,3950.,dist)','smoothstep(5700.,8200.,dist)')
 }
 return out
}
// Generate the weathered granite and radiating lotus inlay in stone coordinates.
// This texture is used only by the carved contact surface, never the cast.
function engrave(){
 const c=paper(1024,1728),r=random(237);
 c.setTransform(1024/340,0,0,-1728/582,512,1728*285/582);
 c.fillStyle='#4c5361';c.fillRect(-170,-297,340,582);
 for(const s of [12,28,62,174,471,970]){
  const g=paper(s,2*s);
  const a=g.createImageData(s,2*s);
  for(let j=0;j<a.data.length;j+=4){
   const v=r(14,149);a.data[j]=v+5;a.data[j+1]=v+6;a.data[j+2]=v+16;a.data[j+3]=72
  }
  g.putImageData(a,0,0);c.drawImage(g.canvas,-170,-297,340,582)
 }
 function fissure(x,y,ang,n){
  c.save();c.strokeStyle='rgba(33,27,36,.72)';c.lineWidth=.62;c.beginPath();c.moveTo(x,y);
  for(let i=0;i<n;i++){
   x+=4.4*cos(ang)+r(-2,2);y+=4.4*sin(ang)+r(-1.7,1.7);
   c.lineTo(x,y);
   if(r()<.2){
    for(let j=0;j<4;j++){c.fillStyle=r()<.5?'#8b8b56aa':'#adb3646f';c.fillRect(x+r(-2,2),y+r(-2,2),r(.2,2),r(.7,2.6))}
   }
  }
  c.stroke();c.restore()
 }
 for(let i=0;i<14;i++)fissure(r(-234,180),r(-303,235),r(.48,.97),r(7,57));
 function path(gain=1){
  c.lineJoin='round';c.lineWidth=1.5*gain;c.strokeStyle='#332a32';c.stroke();c.fillStyle='#bf9553';c.fill();
  c.lineWidth=.29;c.strokeStyle='#f1c86f';c.stroke()
 }
 function disk(x,y,d){
  c.beginPath();c.arc(x,y,d,0,TAU);path(.55)
 }
 const ring=(rad,width)=>{
  c.beginPath();c.arc(0,0,rad,0,TAU);
  c.lineWidth=width+1.6;c.strokeStyle='#352933';c.stroke();
  c.lineWidth=width;c.strokeStyle='#c49851';c.stroke();
 };
 for(let j=0;j<16;j++){
  c.rotate(TAU/16);c.beginPath();c.moveTo(-5,26);
  c.bezierCurveTo(-7,38,6,46,0,73);c.bezierCurveTo(12,55,3,44,6,26);c.closePath();path();
  c.beginPath();c.moveTo(-20,87);c.bezierCurveTo(-22,108,-4,114,0,129);
  c.bezierCurveTo(4,114,22,108,20,87);c.lineTo(15,88);
  c.bezierCurveTo(16,100,6,110,0,119);c.bezierCurveTo(-6,110,-16,100,-15,88);c.closePath();path(.85);
  c.beginPath();c.moveTo(-8,90);c.quadraticCurveTo(0,99,0,109);c.quadraticCurveTo(1,99,8,90);c.closePath();path(.56)
 }
 ring(78,2.1);ring(89,2.2);
 for(let i=0;i<64;i++)disk(83.5*sin(i*TAU/64),83.5*cos(i*TAU/64),1.75);
 disk(0,0,25);ring(28,2);
 for(let j=0;j<4;j++){
  c.rotate(PI/2);
  for(const q of [-1,1]){
   c.save();c.scale(q,1);c.beginPath();c.moveTo(4,136);c.bezierCurveTo(8,166,34,154,25,147);c.bezierCurveTo(18,142,15,158,5,128);path(.8);
   for(let i=0;i<7;i++){
    c.translate(10,-3.2-i*.58);c.beginPath();c.moveTo(0,135);c.quadraticCurveTo(8,139,7,144);c.quadraticCurveTo(-2,142,0,135);path(.4)
   }
   c.restore();
  }
 }
 for(let j=0;j<25000;j++){
  c.fillStyle=j%2?'rgba(23,17,31,.23)':'rgba(245,212,144,.15)';
  c.fillRect(r(-168,168),r(-297,285),r(.1,.9),r(.1,1.4))
 }
 return tex(c)
}
function shakti(g,mat,U){
 const root=new T.Group();root.name='Shakti Stone';g.add(root);
 const b=batch(root,mat,'Granite, lotus plinth and fresh marigolds',0,0),r=random(243);
 const profile=[];
 // Crown radius and edge chamfer keep the palm field flat.
 profile.push([-157,113],[157,113],[168,130],[168,503]);
 for(let i=0;i<=40;i++){
  const a=i*PI/40;
  profile.push([166*cos(a)+r(-1,1),527+168*sin(a)+r(-1.9,1.9)])
 }
 profile.push([-169,506],[-168,136]);
 const geo=[],uv=[];
 function add([x,y]){
  geo.push(x,y,0);uv.push(x/340+.5,(y-410+297)/582)
 }
 for(let i=0;i<profile.length;i++){
  const f=profile[i],l=profile[(i+1)%profile.length];
  add([0,410]);add(f);add(l);
  const side=([x,y],k,z)=>[x*k,410+(y-410)*k,z];
  b.quad(side(f,1,0),side(l,1,0),side(l,1.053,-24),side(f,1.053,-24),slate,r(1.05,1.24));
  b.quad(side(f,1.053,-24),side(l,1.053,-24),side(l,1.02,-162),side(f,1.02,-162),slate,r(.76,.91));
  b.quad(side(f,1.02,-162),side(l,1.02,-162),side(l,.968,-185),side(f,.968,-185),slate,.77);
  b.tri([0,410,-185],side(f,.968,-185),side(l,.968,-185),slate,.81)
 }
 for(const [y,h,w,d,k] of [[0,27,435,280,.78],[27,12,420,255,1.15],[39,44,388,220,.78],[83,9,400,228,.99],[92,16,411,241,1.15],[108,10,402,232,.86],[118,7,384,213,1.14]]){
  b.box(0,y,-93,w,h,d,slate,k,w-4,d-4)
 }
 for(let i=-5;i<=5;i++){
  const x=i*34;
  for(let s of [-1,1]){
   b.quad([x,40,20],[x+s*15,51,23],[x+s*9,68,20],[x,81,19],slate,s<0?1.26:.98);
   b.tri([x,43,24],[x+s*9,56,25],[x,73,22],slate,.78)
  }
 }
 const cord=[];
 for(let i=0;i<23;i++){
  const t=i/22, x=(t-.5)*208,y=654-52*sin(PI*t);
  cord.push([x,y,-2,2]);
  const shade=i%4<2?0xff9425:0xffc22e;
  for(let j=0;j<7;j++){
   const a=j*TAU/7;
   const v=j===0?0:6;
   b.lathe(x+v*sin(a),y+v*cos(a),j?6:13,[[-5,0,.65],[0,r(4.1,5.8),.92],[4.2,2.8,1.15],[5,0,1.27]],shade,5)
  }
 }
 b.branch(cord,teak);b.finish();
 const geom=new T.BufferGeometry();
 geom.setAttribute('position',new T.Float32BufferAttribute(geo,3));geom.setAttribute('uv',new T.Float32BufferAttribute(uv,2));
 const sigil=engrave();
 const m=new T.Mesh(geom,new T.ShaderMaterial({uniforms:{...U,stoneMap:{value:sigil}},
  vertexShader:`varying vec3 P;varying vec2 t;void main(){P=position;t=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,
  fragmentShader:`
   varying vec3 P;varying vec2 t;
   uniform float night,blue,dust,prints,seconds;
   uniform sampler2D stoneMap;
   float pad(vec2 q,vec2 a,vec2 scale){
    vec2 d=(q-a)/scale;
    return 1.-smoothstep(.56,1.28,length(d)+.075*sin(q.y*8.+q.x*3.));
   }
   void main(){
    vec2 q=P.xy-vec2(0.,410.);
    vec3 c=texture2D(stoneMap,t).rgb;
    float r=length(q);
    float ang=atan(q.y,q.x);
    float mark=smoothstep(.055,.21,c.r-c.b);
    float hot=exp(-.0078*r);
    float ring1=exp(-pow((r-mod(seconds*155.,240.))/11.,2.))*smoothstep(240.,140.,r);
    float ring2=exp(-pow((r-mod(seconds*155.+120.,240.))/14.,2.))*smoothstep(240.,155.,r);
    float rays=.55+.45*pow(max(0.,cos(ang*12.-seconds*1.6)),6.);
    float inner=exp(-.00025*r*r)*rays;
    float wisp=smoothstep(.45,.95,sin(q.x*.12+sin(q.y*.06-seconds*2.8)*1.8))*exp(-abs(q.x)*.008)*smoothstep(-160.,190.,q.y);
    c*=mix(vec3(1.),vec3(.46,.58,.83),night);
    vec3 energy=vec3(.07,.48,1.0)*hot*1.55
      +mark*mix(vec3(.08,.76,1.0),vec3(.92,.97,1.0),smoothstep(140.,0.,r))*1.45
      +vec3(.18,.82,1.0)*(ring1+ring2*.75)*(.55+.65*mark)
      +vec3(.45,.91,1.0)*inner*.48
      +vec3(.24,.78,1.0)*wisp*.20;
    c+=blue*energy*(.96+.06*sin(9.*seconds));
    float a=pad(q,vec2(38.,28.),vec2(3.,4.3))+pad(q,vec2(46.5,32.8),vec2(3.3,4.1))
      +pad(q,vec2(55.,29.5),vec2(3.,4.3))+pad(q,vec2(65.2,23.),vec2(2.5,3.8))+pad(q,vec2(25.,11.),vec2(3.5,4.2));
    float clean=1.-smoothstep(8.+70.*prints,15.+70.*prints,q.x);
    float trace=pad(q,vec2(50.,14.),vec2(47.,27.));
    float grain=texture2D(stoneMap,fract(t*16.)).g;
    float sweep=exp(-pow(abs(q.y-12.-.26*(q.x-50.)-1.9*sin(q.x*.091))*.138,2.));
    float powder=trace*(.34+.66*grain)*(.67*sweep+.18);
    c=mix(c,vec3(.91,.779,.616),dust*(1.-clean)*powder);
    c=mix(c,vec3(.925,.806,.665),a*clean*min(1.,.31+.98*grain));
    gl_FragColor=vec4(c,1.);
   }`
 }));
 m.name='Sun seal • plane Z=0';m.renderOrder=-3;root.add(m);return root
}
function lettering(parent,name,C,x,y,z,w,h,rx=0,ry=0){
 const g=new T.PlaneGeometry(w,h),m=new T.Mesh(g,new T.ShaderMaterial({
  uniforms:{art:{value:tex(C)}},
  vertexShader:'varying vec2 t; void main(){t=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
  fragmentShader:'uniform sampler2D art;varying vec2 t;void main(){gl_FragColor=texture2D(art,t);}'
 }));
 m.position.set(x,y,z);m.rotation.set(rx,ry,0);m.renderOrder=-3;
 m.userData.skipBake=true;m.name=name;parent.add(m);return m
}
function register(root,mat){
 const g=new T.Group();root.add(g);g.name='Teacher’s roll';g.position.set(410,0,-220);
 const b=batch(g,mat,'Teak writing desk',0,0);
 b.box(0,303,0,293,23,194,teak);
 for(const x of [-124,124])for(const z of [-78,78]){
  b.lathe(x,0,z,[[0,15],[17,17],[29,10],[211,11],[226,15],[239,13],[280,13],[307,20]],teak);
  b.lathe(x,230,z,[[0,16],[5,16]],gold)
 }
 b.box(0,326,0,222,3.8,152,cream);b.finish();
 const c=paper(1100,750);
 c.fillStyle='#f3d69b';c.fillRect(0,0,1100,750);c.lineWidth=4;c.strokeStyle='#ad6f49';
 c.strokeRect(27,27,1046,696);
 for(const y of [191,388,615]){
  c.beginPath();c.moveTo(27,y);c.lineTo(1071,y);c.stroke()
 }
 c.beginPath();c.moveTo(598,190);c.lineTo(598,721);c.stroke();
 c.fillStyle='#593532';c.font="bold 94px 'Noto Sans Telugu', sans-serif";c.textAlign='center';
 c.fillText('శక్తి పరీక్ష',550,145);c.fillText('శివ',318,343);c.fillText('కృష్ణ',318,554);
 c.strokeStyle='#265767';c.lineWidth=11;c.beginPath();c.moveTo(761,302);c.lineTo(812,345);c.lineTo(892,242);c.stroke();
 lettering(g,'Test register',c,0,330,0,220,150,-PI/2);
 const mark=batch(g,mat,'Result dash',26,30,0,331);
 mark.quad([0,0,-1],[54,0,-2.6],[54,0,.1],[0,0,1.8],soot);const dash=mark.finish();
 return {g,dash}
}
function board(root,mat){
 const b=batch(root,mat,'Village results board',-520,720);
 for(const q of [-1,1]){
  b.box(q*218,0,26,19,615,30,teak);b.lathe(q*218,615,26,[[0,10],[9,14],[24,2]],gold)
 }
 b.box(0,268,14,427,311,30,teak);
 b.box(0,579,11,482,18,79,sienna);b.box(0,597,11,491,28,82,red,1,406,15);b.finish();
 const c=paper(1024,730);c.fillStyle='#3e3340';c.fillRect(0,0,1024,730);
 c.strokeStyle='#c6975c';c.lineWidth=4;c.strokeRect(19,19,986,692);
 c.fillStyle='#ffd893';c.font="bold 110px 'Noto Sans Telugu', sans-serif";c.textAlign='center';
 c.fillText('పరీక్ష ఫలితాలు',512,180);c.fillStyle='#fff1cc';c.fillText('శివ',512,377);
 for(let y of [242,430,566])c.fillRect(52,y,925,3);
 lettering(root,'E001 • results',c,-520,423,711,410,292,0,PI)
}
function column(b,x,z,h,c){
 const s=h/800;
 for(const [y,w,k] of [[0,193,.69],[31,170,.94],[59,151,.76],[83,163,1.07],[110,118,.8],[636,127,.79],[665,165,1.02],[690,202,.88],[723,232,.94],[755,273,.73]])
  b.box(x,s*y,z,w*s,46*s,w*s,c,k);
 b.lathe(x,0,z,[[111,70,.77],[147,69],[172,50,.9],[210,56],[228,41],[492,37],[515,51],[531,49],[539,38],[560,43],[598,61],[619,67],[643,55]].map(([y,r,k])=>[y*s,r*s,k]),c,12);
 for(const y of [192,514,607])b.lathe(x,y*s,z,[[0,53*s],[9*s,54*s]],gold);
}
function toran(b,y,z,w,r,flags=false){
 const pts=[],N=flags?18:46;
 for(let j=0;j<=N;j++){
  const t=j/N,x=w*(t-.5),h=y-.12*w*sin(PI*t);
  pts.push([x,h,z,3]);
  if(flags&&j<N){
   const k=r(65,135);
   b.tri([x,h,z,1,0],[x+w/N,h-7,z,1,0],[x+.62*w/N,h-k,z+26,.87,1],[red,0xcd2935,gold,cream][j%4],1,17)
  }else if(!flags){
   const v=r(12,21);
   b.lathe(x,h,z,[[-v,0,.8],[-v*.4,v,.87],[v*.5,v,1.1],[v,0]],j%5<3?0xff9414:0xffc23d,5)
  }
 }
 b.branch(pts,teak,4)
}
function gate(b,h,r,pale=false){
 const c=pale?0xf7dbc3:0xc4986d;
 for(const x of [-735,-462,462,735])column(b,x,0,h,c);
 for(const [y,w,d,k] of [[0,1690,266,.73],[42,1760,290,.94],[75,1710,269,.83],[106,1820,316,1.09],[139,1785,280,.9]]){
  b.box(0,h+y,0,w,42,d,c,k)
 }
 for(let i=-10;i<=10;i++){
  b.box(i*80,h+74,148,43,34,34,gold,.95,32,29)
 }
 for(let i=0;i<4;i++){
  const w=874-155*i;
  b.box(0,h+177+i*73,0,w,59,286,c,.8,w-57,239);
  b.box(0,h+226+i*73,0,w+40,25,304,c);
  for(let j=-1;j<=1;j++)b.box(.29*w*j,h+182+i*73,142,48,39,45,sienna)
 }
 for(const x of [-741,-518,-106,0,106,518,741]){
  const a=h+(Math.abs(x)>400?177:472);
  b.lathe(x,a,0,[[0,35],[18,19],[39,34],[54,27],[85,3]],gold)
 }
 toran(b,h-53,115,914,r);
}
function home(b,r,thatch=false){
 const wall=r()<.5?0xf0c992:0xf4dfb3;
 b.box(0,0,0,1760,739,1070,wall);b.box(0,0,0,1772,163,1080,red);
 b.box(0,163,0,1775,20,1085,cream);
 b.box(0,619,0,1778,112,1098,wall,.72);
 for(let i=0;i<3;i++)b.box(-153,28*i,818,642-i*47,28,548-i*143,red,.88);
 b.box(0,0,693,1860,83,321,0xc78858);
 for(const x of [-805,-402,271,813]){
  b.lathe(x,82,782,[[0,42],[37,38],[64,18],[500,19],[530,36],[556,35],[582,45]],teak,8);
  b.box(x,630,782,192,32,80,sienna)
 }
 b.box(-93,83,542,333,519,35,sienna);
 b.box(-93,83,563,289,498,25,soot);
 for(const x of [-189,-142,-95])b.box(x,83,586,44,488,18,teak);
 for(const y of [182,444])b.box(-142,y,596,139,24,12,gold,.75);
 for(const x of [-590,553]){
  b.box(x,282,542,247,240,21,sienna);b.box(x,294,556,207,210,16,soot);
  for(let i=-3;i<=3;i++)b.box(x+i*28,294,574,8,208,10,teak,1.3);
  b.box(x,270,557,272,19,88,wall)
 }
 const tile=thatch?0xc88d47:0xc45133;
 b.box(0,664,0,1978,342,1880,tile,1,1290,62);
 // Roof courses, decorated ends, raised terracotta ridges or bundles of thatch.
 for(const s of [-1,1]){
  for(let j=0;j<8;j++){
   const y=665+42*j,w=1001-j*43,z=s*(965-j*112);
   b.quad([-w,y,z],[w,y,z],[w-39,y+50,z-135*s],[-w+39,y+50,z-135*s],tile,r(.76,1.09));
  }
  for(let j=-23;j<=23;j++){
   const x=42.2*j;
   b.branch([[x,658+r(-9,10),951*s,13],[x*.66,1014,29*s,11]],tile,5)
  }
 }
 b.box(0,1001,0,1382,41,91,tile,.91,1322,52);
 if(!thatch)toran(b,634,811,668,r,true);
}
function tree(b,r,h=1590,temple=false){
 const bark=temple?0x58403c:0x734534;
 const R=h*(temple?.089:.05);
 const u=r(-90,70);
 b.lathe(0,0,0,[[-15,R*1.73],[68,R*1.25],[h*.27,R,.85,16,-57],[h*.44,R*.84,.91,11,u],[h*.64,R*.49,.95,36,u+74],[h*.87,5]],bark,16);
 for(let j=0;j<9;j++){
  const a=j*TAU/9,d=r(2,4);
  b.branch([[u+R*.72*cos(a),h*.4,R*.64*sin(a),R*.15],[-47+R*cos(a),h*.22,R*sin(a),R*.21],[R*1.4*cos(a),47,R*1.4*sin(a),R*.37],[R*d*cos(a),-5,R*d*sin(a),R*.1]],bark)
 }
 function canopy(x,y,z,w){
  // Leaves form overlapping, individually articulated sprays around branches.
  const shade=[0x355445,0x436443,0x587238,0x718834,0xa5a338,0xd2b13f];
  for(let j=0;j<91;j++){
   const a=TAU*j*.618,beta=r(-1,1),d=w*Math.sqrt(1-beta*beta)*r(.69,1.13),X=x+d*sin(a),Z=z+d*cos(a),Y=y+beta*.59*w;
   const tint=shade[Math.max(0,Math.min(5,Math.floor(1.9+beta*1.45+r(-1,1.55))))];
   const span=w*r(.18,.42);
   for(let q=0;q<6;q++){
    const A=TAU*q/6,B=A+TAU/6,L=span*r(.76,1.33);
    b.tri([X,Y+span*.55,Z,1.03],[X+span*cos(A),Y,Z+span*sin(A),.95],[X+span*cos(B),Y,Z+span*sin(B),.95],tint,.97,5);
    if(j%2===0)b.tri([X,Y+9,Z],[X+L*cos(A),Y-26,Z+L*sin(A)],[X+L*.6*cos(A+.36),Y-7,Z+L*.6*sin(A+.36)],tint,1.27,9)
   }
  }
 }
 for(let j=0;j<7;j++){
  const a=j*2.4,d=h*r(.27,.53),X=d*cos(a),Z=d*sin(a),Y=h*(.69+j*.056);
  b.branch([[u,h*.38,0,R*.58],[u+X*.35,h*.54,Z*.36,R*.48],[X*.86,Y*.81,Z*.76,R*.24],[X,Y,Z,9]],bark);
  canopy(X,Y,Z,h*r(.208,.309));
  if(temple)for(let f=0;f<8;f++){
   const t=r(.59,.9),yy=r(0,Y*.55);
   b.branch([[X*t,Y*.81,Z*t,6],[X*t+12,Y*.65,Z*t-23,5],[X*t+22,yy,Z*t+24,1]],bark,4)
  }
 }
}
function hedge(b,r,count=20){
 for(let i=0;i<count;i++){
  const x=r(-633,633),y=r(53,190),z=r(-103,103);
  for(let j=0;j<12;j++){
   const a=j*2.4,s=r(33,90);
   const h=r(.58,1.4)*y;
   const p=[x+s*cos(a),h,z+s*sin(a)],c=r()<.33?0x839341:0x4c723c;
   b.quad([x,0,z,.66],[p[0]-16,h*.6,p[2]-16,.85],p,[p[0]+16,h*.6,p[2]+16,1.07],c,1,4);
   if(r()<.19)b.tri(p,[p[0]+13,h+19,p[2]-17],[p[0]-12,h+15,p[2]+11],r()<.4?gold:0xf66b46,1,4)
  }
 }
}
function lotus(b,r){
 for(let i=0;i<97;i++){
  const x=r(-2490,2490),z=r(-2480,-186),s=r(35,94),u=r(-2,2);
  for(let j=0;j<13;j++){
   const a=u+TAU*j/14,t=a+TAU/14;
   b.tri([x,.7,z,.87],[x+s*cos(a),6,z+s*.76*sin(a)],[x+s*cos(t),7,z+s*.76*sin(t)],0x59965b,r(.85,1.11))
  }
  if(i%4===0||i===3){
   const H=r(38,57);
   b.branch([[x,0,z,3],[x,H,z,2]],0x609761,5);
   for(let j=0;j<18;j++){
    const a=2.4*j,d=39-j*1.7,h=H+24+j*1.2,c=j>13?0xffdaa5:0xff97a8;
    const l=[x+cos(a)*d,H+5,z+sin(a)*d,.77];
    for(const f of [-1,1])b.quad([x,H-9,z,.67],l,[l[0]+sin(a)*f*13,H+18,l[2]-cos(a)*f*13],[x+cos(a)*d*1.13,h,z+sin(a)*d*1.13,1.32],c)
   }
  }
 }
 for(const s of [-1,1])for(let j=0;j<163;j++){
  const x=s*r(295,2250),z=r(-243,-107),h=r(43,221),u=r(-48,48);
  b.tri([x-6,0,z,.63],[x+6,0,z,.7],[x+u,h,z+18,1.3,2],0x76903f,r(.73,1.06),5)
 }
}
function build(id,group,mat,U){
 const bounds=[],r=random(71523);
 const asset=(name,x,z,yaw,draw)=>{
  const b=batch(group,mat,name,x,z,yaw);
  draw(b); const mesh=b.finish();return mesh
 };
 const box=(name,x,z,w,d,h)=>bounds.push({name,min:[x-w/2,0,z-d/2],max:[x+w/2,h,z+d/2]});
 function house(x,z,a,thatch){
  asset(thatch?'Mud and thatch':'Pallavapadu • tiled verandah',x,z,a,b=>home(b,r,thatch));
  const c=Math.abs(cos(a)),s=Math.abs(sin(a));
  box('House',x,z,1780*c+1250*s,1780*s+1250*c,1000)
 }
 function tamarind(x,z,h,large=false){
  asset(large?'Banyan':'Tamarind',x,z,0,b=>tree(b,r,h,large));
  box('Tree trunk',x,z,h*.12,h*.12,h*.78)
 }
 function border(x,z,a=0){asset('Flowering hedge',x,z,a,b=>hedge(b,r))}
 function arch(x,z,h,pale=false){
  asset('Mandapa',x,z,0,b=>gate(b,h,r,pale));
  for(const u of [-735,-462,462,735])box('Carved pier',x+u,z,185,185,h)
  bounds.push({name:'Lintel',min:[x-910,h,z-150],max:[x+910,h+492,z+150]})
 }
 const lamp=(x,z,h=150)=>asset('Brass lamp stand',x,z,0,b=>{
  b.lathe(0,0,0,[[0,28],[12,24],[24,10],[h-24,9],[h-12,24],[h,36],[h+8,34],[h+12,18,.5]],gold,10);
  b.lathe(0,h+10,0,[[0,10,1.2],[14,13,1.35],[32,5,1.5],[42,0,1.6]],0xffc65a,8);
 });
 const jarSet=(x,z,a=0)=>asset('Terracotta pots',x,z,a,b=>{
  for(const [ox,oz,s] of [[-46,0,1],[34,26,.78],[4,-34,.62]]){
   b.lathe(ox,0,oz,[[0,24*s],[24*s,38*s],[56*s,36*s],[82*s,18*s],[90*s,24*s],[94*s,17*s,.4]],red,12);
  }
 });
 if(LANDSCAPES.some(([name])=>id===name)){
  landscape(id,{group,U,r,asset,gate,tamarind,box,border,bounds});
 }else if(id==='courtyard'){
  arch(250,-3680,810);arch(0,3260,804);
  for(const s of [-1,1]){
   house(s*1950,-2340,-s*.72,s===-1);house(s*2700,620,-s*1.52,s===1);
   tamarind(s*1140,-2550,s===-1?1775:1410);tamarind(s*1720,2240,1610);
   border(s*1330,-2070);border(s*1590,1810);border(s*2020,-80,-s*1.47);
   lamp(s*465,-165,162);lamp(s*520,2850,178);jarSet(s*1190,1150,s*.4);
  }
  asset('Marigold petals',0,0,0,b=>{
   for(let i=0;i<56;i++){
    const ang=TAU*i/56+r(-.08,.08),rad=r(280,590),px=rad*cos(ang),pz=rad*sin(ang)-80;
    const sz=r(7,13),col=i%3===0?0xff8c24:i%3===1?0xffc633:0xd9482e;
    b.tri([px,2,pz],[px+sz,2,pz+sz*.5],[px-sz*.4,3,pz+sz],col,1.05);
   }
  });
  asset('Welcome pennants',0,-2168,0,b=>toran(b,1110,0,2860,r,true));
  asset('Exit pennants',0,2680,0,b=>toran(b,1160,0,2640,r,true));
  const boardGroup=new T.Group();boardGroup.name='Results';group.add(boardGroup);board(boardGroup,mat);box('Noticeboard',-520,736,456,58,636)
 }else if(id==='village'||id==='home'){
  const d=id==='home'?1820:2500;
  for(const s of [-1,1]){
   for(let j=-1;j<=1;j++){
    house(s*d,j*2120,-s*1.54,(j+s)%2===0);
    if(id==='village'){
     lamp(s*(d-920),j*1420+240,158);
     jarSet(s*(d-980),j*2120-480,s*1.4);
    }
   }
   tamarind(s*(d-720),s*1030,1700);border(s*(d-1060),-910,-s*1.56);
   if(id==='village')border(s*(d-1040),1340,-s*1.55);
  }
  if(id==='home'){
   house(-90,-2430,.04,true);border(755,-1300);
   asset('Water jars and threshold',-441,-1350,.18,b=>{
    for(const x of [-59,79])b.lathe(x,0,0,[[0,41],[36,64],[87,61],[126,29],[136,39],[141,31],[128,18,.36],[122,0,.23]],red,18);
    b.box(0,0,296,434,104,118,teak)
   });
  }else{
   arch(180,-5210,847);
   asset('Lane pennants north',0,-1680,0,b=>toran(b,1140,0,2720,r,true));
   asset('Lane pennants mid',0,420,0,b=>toran(b,1140,0,2680,r,true));
   asset('Lane pennants south',0,2380,0,b=>toran(b,1140,0,2720,r,true));
   asset('Lane stones',0,0,0,b=>{
    for(const s of [-1,1])for(let j=-12;j<=12;j++){
     const pz=j*310,px=s*(1140+r(-18,18));
     b.box(px,0,pz,78,24,185,slate,r(.82,1.08));
    }
   });
  }
 }else if(id==='temple'||id==='forest'){
  for(const s of [-1,1]){
   for(let j=-2;j<=2;j++)tamarind(s*r(1340,2450),j*1380,r(1420,2550));
   for(let j=-1;j<=1;j++)border(s*r(785,1400),j*1420,1.53);
  }
  if(id==='temple'){
   tamarind(-660,-2150,2860,true);arch(80,-1580,906);
   asset('Temple steps',0,-1270,0,b=>{
    for(let j=0;j<5;j++)b.box(0,52*j,-j*116,2000-50*j,52,671-85*j,slate);
   })
  }else tamarind(688,-4090,2720)
 }else if(id==='pond'){
  arch(-850,-4420,775);
  house(1500,-3880,-.39,true);tamarind(-1640,-3190,2480,true);tamarind(768,-2870,1620);
  for(const s of [-1,1]){tamarind(s*1890,1110,2120);border(s*1170,298)}
  asset('Lotus, reeds and pads',0,0,0,b=>lotus(b,r))
 }else{
  const academy=id==='gurukul';
  arch(0,-2810,946,academy);arch(0,3030,905,academy);
  for(const s of [-1,1]){
   tamarind(s*1430,-2170,1790);border(s*1450,-1590);
   asset('Colonnade',s*2060,0,s*PI/2,b=>{
    for(let j=-3;j<=3;j++)column(b,j*551,0,960,academy?cream:0xc08058);
    b.box(0,953,0,3850,87,621,red);b.box(0,1040,0,3895,287,702,red,.87,3452,94);
    toran(b,879,77,3064,r,true)
   });
   for(let j=-3;j<=3;j++)box('Pier',s*2060,j*551,195,195,955);
   if(!academy)asset('Practice targets',s*695,-1080,-s*.49,b=>{
    for(let j=-1;j<=1;j++){
     b.lathe(j*256,0,0,[[0,24],[442,18]],teak);
     for(let i=0;i<4;i++){
      const a=99-24*i;
      for(let k=0;k<28;k++){
       const u=k*TAU/28,v=(k+1)*TAU/28;
       b.tri([j*256,364,33+i],[j*256+a*sin(u),364+a*cos(u),33+i],[j*256+a*sin(v),364+a*cos(v),33+i],i%2?red:cream)
      }
     }
    }
   })
  }
  if(academy)asset('Bronze gong',545,-1489,0,b=>{
   for(const x of [-220,220])b.box(x,0,0,37,790,49,teak);
   b.box(0,754,0,563,56,67,teak);
   for(const x of [-91,91])b.box(x,541,0,7,222,8,sienna);
   for(const [j,d] of [189,179,168,72,59].entries())for(let k=0;k<52;k++){
    const u=k*TAU/52,v=(k+1)*TAU/52;
    b.tri([0,407,10+j*6,1.16],[d*cos(u),407+d*sin(u),j*3,.77],[d*cos(v),407+d*sin(v),j*3,.79],j%2?0x835335:gold,.9+.14*cos(u))
   }
  })
 }
 U.sunmask.value=bake(group);
 if(id==='courtyard')return {bounds,stone:shakti(group,mat,U),roll:register(group,mat)};
 return {bounds}
}
export function createPlaces(world){
 const floor=world.getObjectByName('Terrace'), sky=world.getObjectByName('Pallavapadu / sky');
 if(!floor||!sky)throw Error('createPlaces needs the Sunforge terrace');
 const original=[floor.material,sky.material];
 const U={};
 for(const n of ['seconds','night','blue','dust','prints','hasStone','afloat','road','scroll','breeze'])U[n]={value:0};
 U.altar={value:new T.Vector2()};U.sunmask={value:null};U.grain={value:null};
 const root=new T.Group();root.name='Pallavapadu';world.add(root);
 let mat,terrain,land,heavens,active,data;
 const bounds=[];
 function clear(){
  root.traverse(m=>{
   if(!m.isMesh)return;m.geometry.dispose();
   if(m.material!==mat){
    for(const k of ['stoneMap','art'])m.material.uniforms[k]?.value?.dispose();
    m.material.dispose()
   }
  });
  root.clear();U.sunmask.value?.dispose();U.sunmask.value=null;active=null
 }
 function update(k,camera,opts={}){
  const id=opts.environment||'terrace';bounds.length=0;
  if(!PLACES.some(x=>x.id===id))throw Error('Unknown location '+id);
  if(id==='terrace'){
   root.visible=false;floor.material=original[0];sky.material=original[1];return
  }
  if(!mat){
   U.grain.value=makeGrain();mat=surface(U);
   terrain=dress(original[0],false,U);heavens=dress(original[1],true,U);
  }
  if(active!==id){
   clear();root.position.set(0,0,0);data=build(id,root,mat,U);active=id
  }
  root.visible=true;floor.material=terrain;sky.material=heavens;
  const variant=LANDSCAPES.findIndex(([name])=>id===name);
  if(variant!==-1){
   if(!land)land=dressLand(terrain,U);
   land.uniforms.land.value=variant+1;
   floor.material=land
  }
  const z=opts.travel??0;
  root.position.z=-z;U.scroll.value=z;
  U.night.value=sat(opts.night??(id==='pond'||id==='temple'?1:0));
  U.seconds.value=opts.time??k.t;U.breeze.value=opts.wind??1;
  U.afloat.value=+(id==='pond');U.road.value=+(variant!==-1||['forest','village','home'].includes(id));
  U.hasStone.value=+!!data.stone;
  for(const a of data.bounds)if(a.name!=='Noticeboard'||opts.board!==false)bounds.push({name:a.name,min:[a.min[0],a.min[1],a.min[2]-z],max:[a.max[0],a.max[1],a.max[2]-z]});
  if(data.stone){
   const x=opts.stoneX??0,h=opts.stoneZ??-180;
   data.stone.position.set(x,0,h);U.altar.value.set(x,h);
   U.blue.value=sat(opts.stoneGlow??0);U.dust.value=sat(opts.streak??0);U.prints.value=sat(opts.prints??0);
   data.roll.g.visible=!!opts.register;
   root.getObjectByName('Results').visible=opts.board!==false;
   data.roll.dash.scale.x=sat(opts.dash??0);data.roll.dash.visible=data.roll.dash.scale.x>0;
   bounds.push({name:'Shakti Stone',min:[x-177,121,h-185-z],max:[x+177,696,h-z]},{name:'Plinth',min:[x-218,0,h-234-z],max:[x+218,125,h+48-z]});
   if(opts.register)bounds.push({name:'Register',min:[263,0,-318-z],max:[557,332,-122-z]})
  }
 }
 function dispose(){
  floor.material=original[0];sky.material=original[1];clear();world.remove(root);
  terrain?.dispose();land?.dispose();heavens?.dispose();mat?.dispose();U.grain.value?.dispose()
 }
 return {update,dispose,bounds,root}
}
