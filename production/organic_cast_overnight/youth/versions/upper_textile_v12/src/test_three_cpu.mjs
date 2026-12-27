/* Actual Three.js CPU runtime verifies the embedded HTML module and payload.
   WebGL raster/browser user interaction are explicitly not tested here. */
import fs from 'node:fs';import path from 'node:path';import zlib from 'node:zlib';import crypto from 'node:crypto';
const role=process.argv[2],o=path.resolve('output',role);
const html=fs.readFileSync(path.join(o,role+'_360.html'),'utf8');
const payloads=[...html.matchAll(/decode\('([A-Za-z0-9+/=]+)'\)/g)].map(m=>zlib.gunzipSync(Buffer.from(m[1],'base64')));
if(payloads.length!==3)throw new Error('Three.js data payload count: '+payloads.length);
const [core,mod,body]=payloads;
const coreURL='data:text/javascript;base64,'+core.toString('base64');
const txt=mod.toString('utf8').replaceAll('./three.core.min.js',coreURL);
const T=await import('data:text/javascript;base64,'+Buffer.from(txt).toString('base64'));
const c=html.match(/const n=(\d+),nt=(\d+)/),n=+c[1],nt=+c[2];
const m=html.match(/\/30000\+\(a%3===2\?([0-9.]+):0\)/),center=+m[1];
let f=new Int32Array(nt*3);for(let i=0;i<f.length;i++){f[i]=body.readInt32LE(i*4)+(i?f[i-1]:0);if(f[i]<0||f[i]>=n)throw new Error('Index out of actual geometry bounds');}
const g=new T.BufferGeometry();g.setIndex(new T.BufferAttribute(Uint32Array.from(f),1));const rgba=new Uint8Array(body.subarray(12*nt,12*nt+n*4));g.setAttribute('ink',new T.BufferAttribute(rgba,4));
const q0=12*nt+4*n,q1=q0+6*n;const p=new Float32Array(3*n),base=new Float32Array(3*n);
function choose(k){for(let i=0;i<p.length;i++)p[i]=(((body.readInt16LE(q0+2*i)+(k?body.readInt16LE(q1+2*i):0))<<16)>>16)/30000+(i%3===2?center:0);g.setAttribute('position',new T.BufferAttribute(p,3));g.computeVertexNormals();g.computeBoundingBox();g.computeBoundingSphere();}
choose(0);base.set(p);const bound0=g.boundingBox.clone();
const mesh=new T.Mesh(g,new T.MeshBasicMaterial({side:T.DoubleSide}));mesh.updateMatrixWorld();const ray=new T.Raycaster(new T.Vector3(0,-3,center),new T.Vector3(0,1,0));const hits=ray.intersectObject(mesh,false);
if(!hits.length)throw new Error('Actual Three.js center ray misses native mesh');
choose(1);let moved=0,max=0;for(let i=0;i<n;i++){let d=Math.hypot(p[i*3]-base[i*3],p[i*3+1]-base[i*3+1],p[i*3+2]-base[i*3+2]);if(d>0.00005)moved++;max=Math.max(max,d);}
if(!moved)throw new Error('Native probe pose did not move');choose(0);let err=0;for(let i=0;i<p.length;i++)err=Math.max(err,Math.abs(p[i]-base[i]));if(err!==0)throw new Error('Neutral restore differs');
const qa=JSON.parse(fs.readFileSync(path.join(o,'three_viewer_qa.json'),'utf8'));
qa.three_cpu_runtime={pass:true,revision:T.REVISION,actual_embedded_geometry_vertices:g.getAttribute('position').count,triangles:g.index.count/3,normals:g.getAttribute('normal').count,native_pose_moved_vertices:moved,max_pose_motion_m:max,neutral_restore_error_m:err,front_ray_hits:hits.length,bound_min:bound0.min.toArray(),bound_max:bound0.max.toArray(),exact_embedded_module_sha256:crypto.createHash('sha256').update(mod).digest('hex')};
qa.browser_runtime='UNVERIFIED WebGL browser: local Chromium binary absent, official download 403; actual Three.js CPU module data and pose round-trip tested, not browser rendering';
fs.writeFileSync(path.join(o,'three_viewer_qa.json'),JSON.stringify(qa,null,2));
console.log(role,'actual Three.js CPU PASS',T.REVISION,n,nt,moved);
