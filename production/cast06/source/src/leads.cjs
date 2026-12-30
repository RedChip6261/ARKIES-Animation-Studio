// Run the built-in headless engine and pose exporter from the approved local stage.
const fs=require('fs'), path=require('path');
process.chdir(path.join(__dirname,'..'));
const html=fs.readFileSync('leads/approved_stage.html','utf8');
const code=html.split('<script>')[1].split('var Ac=Promise.all')[0];
const adapter=html.slice(html.indexOf('function episode(id, motion'),html.indexOf('function getId(){const id=String(state.name'));
const init=code+ 'globalThis.engine=m6;})();';
const az=0,el=4,state={zoom:1},clamp=(n,a,b)=>Math.max(a,Math.min(b,n));
eval(init); eval(adapter);
fs.mkdirSync('cache',{recursive:true});
(async()=>{for(let id of ['krishna','shiva']){
const stage=engine(null);
for(let f=0;f<+(process.argv[2]||1);f++){
let e=episode(id,process.argv[3] ? (id=='krishna'?'reach':'block') : 'breathe','neutral');
let r=stage.draw(e,f*2,{quality:1,effects:false,rig:false});
let buf=Buffer.from(await stage.exportPose().arrayBuffer());
if(!f&&!process.argv[3]){console.log(id,r.verts,r.bones,buf.length);fs.writeFileSync('leads/'+id+'.glb',buf)}
fs.writeFileSync('cache/'+id+'-'+String(f).padStart(3,'0')+'.glb',buf);
}
}})()
