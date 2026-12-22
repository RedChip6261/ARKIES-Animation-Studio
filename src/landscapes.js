// Additional set dressing for the Sunforge stage. All coordinates are in the
// same local pattern units as the cast. The three lands never change a script.
import {T,PI,TAU,sin,cos,mix} from './weave.js';
export const LANDSCAPES=[
 ['stairs','Mountain stairway'],
 ['river','River and falls'],
 ['cave','Cave mouth']
];

// This variant is compiled only for the three new locations. Contact shadows,
// the sunlight mask, the panorama and the day-to-night grading stay shared.
export function dressLand(terrain,U){
 const land=terrain.clone();
 land.uniforms={...terrain.uniforms,land:{value:0}};
 const add=`
   float strata=noise(p*.0032+vec2(0.,noise(p*.0041)*3.));
   float fine=noise(p*.031);
   float lightPool=0.;
   if(land>2.5){
    // Cool limestone with light reaching the floor from the outer opening.
    float directSun=1.-smoothstep(170.,1110.,abs(p.x+.16*p.y+140.*(strata-.48)));
    float hole=directSun*(1.-smoothstep(-960.,900.,p.y+235.*fine));
    float trail=length(vec2(abs(p.x)-425.,p.y+505.));
    lightPool=exp(-.007*trail);
    dustRoad=mix(vec3(.175,.158,.211),vec3(.503,.464,.501),strata)*(.59+.54*hole)+vec3(.49,.335,.198)*hole;
    dustRoad+=vec3(.53,.239,.069)*lightPool;
   }else{
    vec3 earth=mix(vec3(.36,.304,.262),vec3(.827,.647,.444),strata);
    float soil=smoothstep(280.,942.,abs(p.x)+195.*(k-1.));
    dustRoad=mix(earth,mix(vec3(.21,.31,.212),vec3(.42,.484,.258),strata),soil);
    dustRoad+=.038*cos(.018*p.y+12.*strata)*fine;
    dustRoad+=.042*exp(-.0018*abs(p.x));
   }
   dustRoad*=.839+.084*k+.115*fine;
   dustRoad+=.118*smoothstep(.76,.88,noise(p*.093));
 `;
 const pool=`
   if(land>1.5 && land<2.5){
    float d=p.y+430.+62.*sin(p.x*.003)+.055*p.x+45.*(strata-.5)+19.*(fine-.5);
    if(d<53.){
     float fall=length(vec2(max(0.,abs(p.x-133.)-315.),p.y+1945.));
     float broad=noise(p*vec2(.008,.032)+vec2(-.42*seconds,.16*seconds));
     float rip=noise(p*vec2(.017,.091)+vec2(-1.1*seconds,.29*seconds));
     float flow=noise(p*vec2(.011,.043)+vec2(-.78*seconds,-.32*seconds));
     float dr=fall+26.*broad-112.*seconds;
     float caustic=pow(max(0.,cos(dr*.059)),10.)*exp(-fall*.0036);
     vec3 ref=normalize(vec3(ray.x+.041*(broad-.5),-ray.y+.092*(rip-.46),ray.z));
     vec2 rt=vec2(.5+atan(-ref.x,-ref.z)/6.283185,.453+asin(ref.y)*.89);
     vec3 skyReflection=moonSky(textureLod(pan,rt,1.65).rgb,ref);
     vec3 water=mix(vec3(.065,.285,.307),vec3(.19,.553,.574),.66*broad+.34*flow);
     water=mix(water,skyReflection,.24+.27*rip);
     float shine=(1.-smoothstep(92.,435.,abs(p.x-133.+(rip-.5)*633.)));
     water+=vec3(.145,.244,.218)*(shine*(.18+.89*flow)+caustic);
     float turbulence=1.-smoothstep(0.,193.,fall+142.*(flow-.5));
     float foam=smoothstep(.645,.87,rip*.56+flow*.44)+turbulence*(.5+.52*rip);
     foam+=.4*(1.-smoothstep(0.,19.,abs(d-9.*cos(seconds*2.+flow*4.))));
     water=mix(water,vec3(.91,.985,.94),min(1.,foam));
     water*=1.-.35*fixedSun;
     water*=mix(vec3(1.),vec3(.264,.47,.68),night);
     c=mix(c*(1.-.21*(1.-smoothstep(1.,49.,abs(d)))),water,1.-smoothstep(-9.,10.,d));
    }
   }
 `;
 land.fragmentShader='uniform float land;\n'+terrain.fragmentShader
  .replace('c=mix(c,dustRoad',add+'c=mix(c,dustRoad')
  .replace('sky=moonSky(sky,ray);',pool+'sky=moonSky(sky,ray);');
 return land
}

// Irregular connected rings preserve a continuous silhouette. The same radial
// seed crosses every course to keep strata coherent, with a separate moss cap.
function rock(b,r,x,y,z,w,h,d,C=0x645b5d,moss=true,lean=0){
 const N=13,angle=r(-.19,.19);
 const scale=Array.from({length:N},()=>r(.85,1.13));
 const crest=scale.map(()=>r(-.065,.058));
 let last;
 for(const [level,girth,gain] of [[-.07,.94,.54],[.21,1,.75],[.59,.88,.9],[.81,.82,.89],[.964,.63,1.03],[1,.46,1.25],[1.01,0,1.28]]){
  const ring=scale.map((s,j)=>{
   const a=TAU*j/N+angle,L=girth*(s+r(-.066,.066));
   return [x+w*L*sin(a)+lean*level,y+h*(level+crest[j]*girth),z+d*L*cos(a),gain*(.91-.23*sin(a))]
  });
  if(last)for(let j=0;j<N;j++){
   const n=(j+1)%N;
   b.quad(last[j],last[n],ring[n],ring[j],moss&&level>=1?0x6b763d:C,r(.92,1.07))
  }
  last=ring
 }
}
function spray(b,r,x,y,z,s=1){
 // Folded leaves with light and dark halves around a wandering central vein.
 for(let j=0;j<14;j++){
  const a=2.39996*j,u=cos(a),v=sin(a),l=r(60,154)*s,h=r(.65,1.59)*l;
  const p=[x+u*l*.49,y+h*.72,z+v*l*.49,1,1],tip=[x+u*l,y+h*r(.51,1.2),z+v*l,1.24,1.6];
  for(const side of [-1,1]){
   const w=r(.1,.17)*side*l;
   b.quad([x,y,z,.52,0],[p[0]+v*w,p[1]-8,p[2]-u*w,.78,1],tip,p,side===1?0x60913e:0x91ae48,.94,4)
  }
 }
}
function lamp(b,x,y,z,s=1){
 const f=(profile,C)=>b.lathe(x,y,z,profile.map(([dy,r,g])=>[dy*s,r*s,g]),C,16);
 f([[0,46],[13,46],[19,39],[22,33],[33,31],[65,18],[69,20],[79,17],[102,12],[156,9],[171,17],[181,13],[204,30],[213,49],[220,51],[225,48],[224,0,.68]],0xc3843c);
 f([[225,10],[233,13],[248,9],[275,0]],0xff7229);
 f([[225,10],[233,10],[252,0]],0xffdf66);
 b.lathe(x,y+227*s,z+9*s,[[0,5*s],[9*s,7*s],[23*s,0]],0xfff5b5)
}
function stairs({asset,r,box,bounds,gate,tamarind,border}){
 const step=39,run=106;
 asset('Two flights of weathered stone',0,0,0,b=>{
  for(let flight=0;flight<2;flight++){
   const offset=flight*1280;
   for(let i=0;i<9;i++){
    const rise=(flight*9+i+1)*step,z=-350-offset-i*run-run*.5;
    const w=735+14*cos(i*1.61);
    const t=r(-214,180),stone=[0x907b72,0x97827a,0x86736d][i%3];
    for(const [a,q] of [[-w/2,t-1.5],[t+1.5,w/2]]){
     b.box((a+q)/2,rise-44,z,q-a,44,run+1,stone,r(.91,1.06));
     b.box((a+q)/2,rise-7,z+run/2,q-a,6,8,0xc7ab8d);
     b.box((a+q)/2,rise-39,z+run/2,q-a,7,6,0x594542)
    }
    b.box(0,-9,z-20,734,rise-4,run+24,0x66504a);
    bounds.push({name:'Step '+(9*flight+i+1),min:[-w/2,0,z-run/2],max:[w/2,rise,z+run/2]});
    for(const side of [-1,1]){
     const x=side*393;
     b.box(x,-6,z,85,rise+57,run+1,0x68575a);
     b.box(x,rise+51,z,97,10,run,0xb08a6b);
     if(i%3===0){
      b.lathe(x,rise+61,z,[[0,41],[15,41],[24,28],[51,22],[74,25],[85,30],[97,22],[112,18],[129,0]],0xb98353,12);
      b.lathe(x,rise+141,z,[[0,31],[6,31]],0xf7bd5a,12)
     }
     if(i%2===0)spray(b,r,x+side*42,rise+25,z,.56);
    }
   }
   const top=(flight+1)*351;
   b.box(0,-6,-1467-offset,972,top+6,327,0x94766a);
   for(const side of [-1,1])lamp(b,side*410,top,-1466-offset,1.08);
  }
  b.box(0,-3,-3210,1860,704,655,0x655055);
 });
 for(const side of [-1,1]){
  asset('Foothill ledges',0,0,0,b=>{
   for(let j=0;j<18;j++){
    const z=285-j*222,x=side*r(683,826);
    const h=Math.max(100,-z*.268+r(80,470));
    rock(b,r,x,-5,z,Math.abs(x)-451,h,r(200,347),0x75605d);
    rock(b,r,side*r(1440,2070),-5,z,678,h*r(1.01,2.16),492,0x625b66);
    spray(b,r,side*r(432,732),0,z,r(1.12,1.81))
   }
   for(let j=0;j<69;j++)rock(b,r,side*r(377,1100),0,r(-354,1356),r(11,92),r(17,79),r(15,66),0x826964,j%4===1);
   lamp(b,side*381,0,-251,1.39)
  });
  border(side*885,262,1.57);tamarind(side*1263,-478,1821);tamarind(side*1468,-3360,2578,true);
  tamarind(side*1540,1769,1744);
  box('Foothill',side*1145,-1770,1294,3280,568)
 }
 const shrine=asset('Summit pavilion',0,-3210,0,b=>gate(b,784,r,true));
 shrine.position.y=702;
 bounds.push({name:'Pavilion lintel',min:[-912,1486,-3366],max:[912,1980,-3054]});
 for(const x of [-735,-462,462,735])box('Pavilion pier',x,-3210,185,185,1486);
 box('Upper landing',0,-3100,1820,866,699);
 box('Mid landing',0,-1467,970,326,351)
}
// The water leaves the lip with horizontal velocity, drops quadratically and
// broadens as it falls. UV.y is flight time. Stitch strips in space so the
// silhouette still reads in profile. A shader animates the falling highlights.
function cataract(group,U,r,x,z,height,width,reach,phase){
 const geometry=new T.BufferGeometry(),positions=[],uv=[],index=[],N=34,L=22;
 const grooves=Array.from({length:N+1},()=>r(-13,13));
 for(let j=0;j<=L;j++){
  const v=j/L;
  for(let i=0;i<=N;i++){
   const u=i/N,d=grooves[i],q=u-.5;
   positions.push(x+width*q*(1.+.26*v*v)+v*sin(u*13+v)*17,
     height*(1.-v*v)+d*(1.-v)-8,z+v*reach+d*(.58+v));
   uv.push(u,v);
   if(i&&j){
    const a=j*(N+1)+i;
    index.push(a-N-2,a-N-1,a,a-N-2,a,a-1)
   }
  }
 }
 geometry.setAttribute('position',new T.Float32BufferAttribute(positions,3));
 geometry.setAttribute('uv',new T.Float32BufferAttribute(uv,2));geometry.setIndex(index);
 const mat=new T.ShaderMaterial({side:T.DoubleSide,uniforms:{...U,phase:{value:phase}},
  vertexShader:`
   varying vec2 q;uniform float seconds,phase;
   void main(){
    q=uv;vec3 p=position;
    float a=seconds*6.+phase-uv.y*14.+uv.x*35.;
    p.x+=uv.y*8.*sin(a);
    p.z+=uv.y*8.*sin(.54*a);
    gl_Position=projectionMatrix*modelViewMatrix*vec4(p,1.);
   }`,
  fragmentShader:`
   varying vec2 q;uniform float seconds,night,phase;uniform sampler2D grain;
   void main(){
    float t=phase-seconds*.81+q.y;
    vec2 uv=vec2(q.x*.21,t*.023);
    float r=texture2D(grain,uv).r;
    float n=texture2D(grain,uv*vec2(.36,.53)+vec2(.3,-.021*seconds)).r;
    float strand=.52+.22*sin(q.x*83.+n*2.)+.11*cos(q.x*188.+t*4.)+.28*n;
    vec3 c=mix(vec3(.17,.51,.584),vec3(.588,.825,.863),strand);
    c+=.17*max(0.,n-.49)+.08*sin(q.x*43.+q.y*.88);
    float edge=1.-smoothstep(.01,.069,min(q.x,1.-q.x));
    float white=smoothstep(.765,.93,r*.28+n*.28+strand*.44);
    white+=.75*smoothstep(.75,1.02,q.y+.092*r)+.45*(1.-smoothstep(.0,.21,q.y));
    c=mix(c,vec3(.923,.985,.985),min(1.,white+.4*edge));
    gl_FragColor=vec4(c*mix(vec3(1.),vec3(.32,.57,.78),night),1.);
   }`
 });
 const fall=new T.Mesh(geometry,mat);fall.name='Falling stream';fall.renderOrder=-3;
 fall.userData.skipBake=true;group.add(fall)
}
// Crest rolls across an irregular semicircular bank of whitewater. All motion
// is procedural in world time and does not depend on the previous sample.
function foam(group,U){
 const g=new T.PlaneGeometry(1,1,124,21);
 const m=new T.ShaderMaterial({side:T.DoubleSide,uniforms:U,vertexShader:`
  varying vec2 q;uniform float seconds;
  void main(){
   q=uv;
   float u=uv.x,w=uv.y;
   float a=3.14159265*w;
   float t=seconds*3.64;
   float crest=cos(u*49.+1.5*sin(u*8.)+.34*sin(t+u*88.));
   float churn=sin(u*84.-t+3.*w)+.45*sin(u*187.+t*.69);
   float slope=smoothstep(.0,.137,u)*(1.-smoothstep(.846,1.,u));
   float h=(56.+19.*crest+12.*churn)*slope;
   vec3 p=vec3(-342.+882.*u,h*sin(a)-4.,-1952.+cos(a)*(87.+h*.8)+14.*churn);
   gl_Position=projectionMatrix*modelViewMatrix*vec4(p,1.);
  }`,fragmentShader:`
  varying vec2 q;uniform float seconds,night;uniform sampler2D grain;
  void main(){
   float n=texture2D(grain,q*vec2(.39,.052)+vec2(.0,.03*seconds)).r;
   float foam=smoothstep(.0,.55,q.y+.34*(n-.33));
   vec3 c=mix(vec3(.355,.638,.673),vec3(.947,.989,.968),foam);
   gl_FragColor=vec4(c*mix(vec3(1.),vec3(.28,.50,.65),night),1.);
  }`
 });
 const mesh=new T.Mesh(g,m);mesh.name='Tumbling foam';mesh.frustumCulled=false;
 mesh.userData.skipBake=true;mesh.renderOrder=-3;group.add(mesh)
}
function river({group,U,r,asset,tamarind,box,border}){
 asset('Cliff folds and moss',0,0,0,b=>{
  for(let j=-10;j<=10;j++){
   const x=j*378+132,y=Math.abs(j)<2?1383:r(1340,2406);
   rock(b,r,x,-42,-2830,411,y,467,0x514d5d,true,r(-56,96));
   rock(b,r,x+11,-52,-3690,786,y*r(1.03,1.66),614,0x505063);
   if(Math.abs(j)>=2)rock(b,r,x+r(-34,72),0,-2021,r(220,388),r(197,1026),r(282,569),0x706267);
   for(let k=0;k<5;k++){
    const u=x+r(-110,110);
    if(Math.abs(x)<552){spray(b,r,u,y-210,-2880,.52)}
    else spray(b,r,u,y-90,-2670,1.24)
   }
  }
  for(const side of [-1,1]){
   for(let j=0;j<19;j++){
    const x=r(529,2717)*side,z=r(-2180,-1640);
    rock(b,r,x,-8,z,r(51,256),r(38,184),r(104,200),0x625258);
    spray(b,r,x,4,z+138,.7)
   }
   for(let j=0;j<24;j++){
    const x=r(368,2011)*side,z=-430-62*sin(.003*x)-.055*x+r(18,190);
    rock(b,r,x,-11,z,r(39,142),r(13,122),r(49,114),0x6c5651,j%4===0);
    spray(b,r,x,3,z+24,r(.4,1.48))
   }
  }
  for(let j=0;j<74;j++){
   const x=r(-432,444),z=-410-62*sin(.003*x)-.055*x+r(-15,59);
   rock(b,r,x,-4,z,r(4,25),r(6,20),r(5,16),0x72605d,false)
  }
  // Rounded lip projects over the cliff wall.
  rock(b,r,123,0,-2710,704,1344,548,0x584658,false);
  for(const side of [-1,1])for(let j=0;j<6;j++){
   const x=side*(587+134*sin(j*.84))+115;
   const y=j*246,z=-2287+r(-83,112);
   const w=Math.min(221,Math.abs(x-113)-353);
   rock(b,r,x,y-118,z,w,274,171,j%2?0x403544:0x584b53,j%3!==1,side*36);
   if(j%3!==1)spray(b,r,x,y+108,z+29,.8)
  }
 });
 foam(group,U);
 cataract(group,U,r,55,-2300,1308,402,376,0);
 cataract(group,U,r,377,-2335,1317,132,378,1.72);
 cataract(group,U,r,-240,-2306,1323,59,419,2.53);
 for(const side of [-1,1]){
  tamarind(side*1211,-190,1616);tamarind(side*1826,1432,1987);
  tamarind(side*1483,-3280,3164);border(side*1092,526,1.43);
  box('Riverside outcrop',side*1660,-2118,2138,638,331)
 }
 box('Waterfall cliff',0,-2880,6940,1000,1572)
}
function cave({r,asset,tamarind,box,bounds,border}){
 // Open horseshoe tunnel. Different radial profiles keep the chamber broad
 // near the cast, taper to the mouth, and expose a view into the canopy.
 const layers=21,count=38,rows=[];
 asset('Limestone vault',0,0,0,b=>{
  const grooves=Array.from({length:count+1},()=>r(.91,1.08));
  for(let j=0;j<=layers;j++){
   const z=3100-252*j,k=1.-Math.min(1,Math.max(0,(-z-775)/1180));
   const h=1085+430*k+112*sin(1.7*j),w=686+744*k+66*sin(j*.8);
   const f=Array.from({length:count+1},(_,i)=>{
    const a=PI*i/count,scale=grooves[i]*r(.925,1.075);
    const X=w*cos(a)*scale+135*sin(z*.002),Y=h*sin(a)*scale-61;
    const light=.35+.16*r()+.27*k+.39*(1.-k)+.29*Math.max(0,-cos(a));
    return [X,Y,z+r(-77,73),light]
   });
   if(j)for(let i=0;i<count;i++){
    const g=rows[j-1];
    const c=[0x634856,0x51465a,0x443a51,0x58465a,0x796068][Math.floor(r(0,5))];
    b.quad(f[i],g[i],g[i+1],f[i+1],c,.94);
    if(i>4&&i<count-4&&r()<.32){
     const [x,y,z]=f[i],d=r(87,345);
     b.lathe(x,y,z,[[-d,0,.48],[-d*.53,24,.72],[-11,61],[134,104]],c,9)
    }
   }
   rows.push(f)
  }
 });
 asset('Calcite terraces and weathered niches',0,0,0,b=>{
  for(const s of [-1,1]){
   for(let i=0;i<24;i++){
    const z=2440-i*211,d=z< -1230?r(490,789):r(975,1282),x=s*d;
    const h=r(209,538);
    rock(b,r,x,-8,z,r(.25,.38)*d,h,r(175,452),0x504158,false);
    if(i%3===0)b.lathe(x*.77,0,z,[[0,83,.61],[172,59],[334,29],[r(347,655),0,1.25]],0x675669);
    if(i%2===0)rock(b,r,x*.62,-2,z,r(59,167),r(29,147),r(39,228),0x604d5a,false);
    if(z< -1510)spray(b,r,x*.66,0,z,1.2)
   }
   for(let j=0;j<65;j++){
    const x=s*r(390,910);
    rock(b,r,x,-12,r(-1460,937),r(7,54),r(14,85),r(9,47),0x624d59,false)
   }
   lamp(b,s*425,0,-505,1.64);
   lamp(b,s*367,0,-1260,1.13);
   for(let j=0;j<13;j++){
    const x=s*r(288,641),z=r(-2400,-2090),h=r(186,771);
    const pts=[];
    for(let i=0;i<8;i++)pts.push([x+16*sin(i*1.08+j),1290-i*h*.143,z+i*1.54,7-.77*i]);
    b.branch(pts,0x3c352d,5)
   }
  }
 });
 for(const s of [-1,1]){
  tamarind(s*1098,-3246,2535);border(s*705,-2651);border(s*1162,-2986);
  box('Cave wall',s*1393,472,850,3110,1310);
  box('Cave mouth',s*941,-1760,919,1252,939)
 }
 bounds.push({name:'Cave ceiling',min:[-1299,1430,-1390],max:[1299,1900,2765]})
}
export function landscape(id,kit){
 const build={stairs,river,cave}[id];
 if(!build)throw Error('Unknown set '+id);
 build(kit)
}
