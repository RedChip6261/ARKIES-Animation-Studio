// Character dimensions are actor-local. Apply root scale once.
// Unnamed village roles use distinct proposed wardrobes.
import {V,local,rgb,sm,ga,mix,sin,cos,PI,TAU,curve,sat,dif,plus,Z,X,Y,rot} from "./weave.js";
const people = {
  krishna: {label:"Krishna",scale:[1,1,1], vest:0x24335c, dhoti:0xf4debb, sash:0xad3621, trim:0xe6a343, skin:0xc87b51, hem:0x842629, build:1, hair:0x231f33, knot:1, source:"Sunforge"},
  shiva: {label:"Shiva",scale:[48/42,179/170,179/170], vest:0x643927, dhoti:0xc35331, sash:0x7c2921, trim:0xc17c34, skin:0xc6814e, hem:0x8a3624, build:1.125, hair:0x2b2028, knot:-1, wrap:0xf5a234, stripe:0x9c3820, source:"Character bible p. 2"},
  guru: {label:"Village teacher",scale:[1.02,1.02,1.02], vest:0xd5b581, dhoti:0xe3c38e, sash:0x704435, trim:0x784232, skin:0xa66442, hem:0x884834, build:.932, hair:0x544c4a, knot:1, wrap:0xdb7b26, stripe:0x713920, source:"E001 teacher · proposed wardrobe"},
  boy: {label:"Teasing boy",scale:[.905,.93,.93], vest:0x4f7254, dhoti:0xe0bf8f, sash:0x63412b, trim:0x344c3b, skin:0xa05a38, hem:0x7c5935, build:.89, hair:0x241821, knot:1, plain:true, source:"E001 schoolboy · proposed wardrobe"},
  student: {label:"Testing student",scale:[.865,.90,.90], vest:0x994939, dhoti:0xd8b277, sash:0x714828, trim:0x73342f, skin:0xc97843, hem:0x945129, build:.82, hair:0x362222, knot:-1, plain:true, source:"E001 pupil · proposed wardrobe"},
  ila: {label:"Ila",scale:[.86,.964,.94], vest:0x527aa3, dhoti:0x99c7e1, sash:0x395e7f, trim:0xddf3fc, skin:0xb77550, hem:0x4a7298, build:.79, hair:0x232039, knot:-1, wrap:0xa9d7ec, stripe:0x437ca4, source:"Cast sheets · proposed model"},
  tata: {label:"Tata Rudrayya",scale:[.94,.975,.96], vest:0xa46847, dhoti:0xe8dcc2, sash:0x517085, trim:0xa46847, skin:0xa46847, hem:0xa89777, build:.84, hair:0xddd5bc, knot:-1, wrap:0x7793a1, stripe:0xd0c6ac, source:"Cast sheets · proposed model"}
};
export const characterIds=Object.freeze(Object.keys(people));
export function characterSpec(id="krishna"){
  const key=String(id).toLowerCase();
  if(!Object.hasOwn(people,key))throw Error("No 3D design for "+key);
  return {...people[key],id:key,scale:people[key].scale.slice()};
}
export function characterScale(id){return characterSpec(id).scale}
export function design(k){
  const spec=characterSpec(k.character);
  for(const key of ["vest","dhoti","sash","wrap"]){
    const v=k.palette?.[key];
    if(spec[key]===undefined||v==null)continue;
    if(Number.isInteger(v)&&v>=0&&v<=0xffffff)spec[key]=v;
    else if(typeof v==="string"&&/^#[0-9a-f]{6}$/i.test(v))spec[key]=parseInt(v.slice(1),16);
  }
  return spec;
}
// Character changes rebuild the index and normal buffers of the shared Mesh.
export function prepare(m,id){
  if(m.ready&&m.characterVariant!==id){
    m.g.dispose();m.g.deleteAttribute("normal");
    m.g.boundingSphere=m.g.boundingBox=null;
    m.ready=false;delete m.hairRest;
  }
  m.characterVariant=id;
}
export function threadAnchor(k){
  const a=k.arms[1];
  return local(a.W,a.L)(V(-3.7,3.15,10.7));
}
export function sealThread(m,a){
  m.move(local(a.W,a.L),()=>{
    const yarn=0x1c1217;
    for(let i=0;i<2;i++){
      const y=2.8+i*1.6;
      m.loft([[-1,6.74,10.66],[-.7,7.44,11.16],[0,7.77,11.52],[.7,7.52,11.27],[1,6.67,10.61]].map(([h,x,z])=>[h+y,x,z]),yarn,.31,.04,26,1,
        (p,b)=>{p.y+=.52*sin(2*b+i)+.33*cos(3*b+1.3);return [p,1+.11*cos(11*b)]});
    }
    m.move(local(V(-3.7,3.15,10.7),rot(-21,-18,29)),()=>{
      m.loft([[-2.8,.3],[-2,1.9],[-.8,2.17],[0,1.95],[1,2.04],[2,1.8],[2.7,.01]],yarn,.36,.13,14,2);
      m.lock([[-.8,-1,1,1],[-2.2,-3,1.3,.88],[-2.55,-5,1.4,.73],[-4,-6.8,1.45,.19]],yarn,.25,.06,Z,8);
      m.lock([[1,-1,1,.81],[1.2,-3.3,1.4,.8],[1,-5.6,1.8,.65],[2.2,-7.7,2,.12]],yarn,.23,.08,Z,8);
    });
  });
}
// Face/height warp factors per variant: [wide, jaw, chin, nose, cheek, tall].
// Exported so metric sheets can report the authoring scale without guessing.
export function morphFactors(id){return morphs[id]?Object.freeze({wide:morphs[id][0],jaw:morphs[id][1],chin:morphs[id][2],nose:morphs[id][3],cheek:morphs[id][4],tall:morphs[id][5]}):null}
// A common continuous warp keeps brows, eyes and mouth on the skin.
export function morph(p,id){
  if(id==="krishna")return p;
  const {x,y,z}=p,r=Math.abs(x);
  const [wide,jaw,chin,nose,cheek,tall]=morphs[id];
  const mask=sm(-2,21,z);
  p.x*=wide*(1+jaw*ga(y,1,11)+cheek*ga(y,15,7));
  p.z+=mask*(nose*ga(y,14,7)*ga(r,0,5)+chin*ga(y,-4,7)*ga(r,0,11)+1.2*cheek*ga(y,14,7));
  p.y=y*tall+mask*(id==="shiva"?.62*ga(y,3,3)*sm(2,9,r):0);
  return p;
}
const morphs={
  shiva:[.946,.155,1.25,1.03,.008,1],
  guru:[.986,.045,.5,2.33,-.026,1.052],
  boy:[1.024,.07,-.53,-1.54,.046,.973],
  student:[1.012,-.075,-.21,-.67,-.01,1.036],
  ila:[1.052,-.125,-1.18,-1.34,.02,1.008],
  tata:[1.028,.038,.95,3.07,-.07,1.034]
};
