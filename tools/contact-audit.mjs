// Test real geometry, including fingers, thread, arm and wrist, for all
// transition frames at the flat face of the testing stone.
import {createDriver} from '../src/driver.js';
import {V,Q,Weave} from '../src/weave.js';
import {perform} from '../src/performance.js';
import {arms} from '../src/arms.js';
import {characterScale} from '../src/cast.js';
import fs from 'node:fs';
const clips=[
 ['krishna','stone',0,74],['krishna','withdraw',0,75],
 ['shiva','stoneOne',0,74],['shiva','wipe',0,136]
];
let results=[],failed=false;
for(const [character,motion,start,end] of clips){
 let driver=createDriver(),[sx,sy,sz]=characterScale(character),g=new Weave("Arms");
 let best=0,frame=null,index=0,error=0,normalError=0,issues=0;
 for(let i=start;i<end;i++){
   const k=perform(driver,i,{motion,character,thread:character==='krishna',stoneX:50/sx,stoneY:410/sy,stoneZ:180/sz});
   arms(g,k);
   issues+=k.report.length;
   for(let j=0;j<g.n;j++){
    const depth=sz*g.pos[3*j+2]-180;
    if(depth>best){best=depth;frame=i;index=j}
   }
   if((motion==='stone'||motion==='stoneOne')&&i>=57||motion==='wipe'&&i<=80||motion==='withdraw'&&i<4){
    for(let j=character==='shiva'?1:0;j<2;j++){
     const a=k.arms[j],p=a.palm.clone().multiply(V(sx,sy,sz));
     error=Math.max(error,p.distanceTo(V(motion==="wipe"?p.x:a.side*50,410,180)));
     normalError=Math.max(normalError,a.palmNormal.distanceTo(V(0,0,1)));
    }
   }
 }
 let item={character,motion,start,end,penetration:best,frame,index,centerError:error,normalError,issues};
 results.push(item);console.log(item);
 if(best>.1||error>.01||normalError>.001||issues)failed=true;
}
fs.mkdirSync('qa',{recursive:true});fs.writeFileSync('qa/contacts.json',JSON.stringify({results,failed},null,2));if(failed)process.exitCode=1;
