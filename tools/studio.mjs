import fs from 'node:fs';
import {build} from 'esbuild';
const result=await build({entryPoints:['studio/app.js'],bundle:true,format:'iife',charset:'utf8',target:'es2022',minify:true,write:false,
  loader:{'.mp3':'dataurl','.ttf':'dataurl','.woff2':'dataurl'},legalComments:'inline'});
let html=fs.readFileSync('studio/layout.html','utf8').replace('/*CSS*/',()=>fs.readFileSync('studio/style.css','utf8')).replace('/*APP*/',()=>result.outputFiles[0].text.replace(/<\/script/ig,'<\\/script'));
fs.writeFileSync('ARKIES_Studio.html',html);
console.log('ARKIES Studio', Buffer.byteLength(html),'bytes');
