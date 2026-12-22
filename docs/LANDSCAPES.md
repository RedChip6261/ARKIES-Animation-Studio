# Mountain and river sets

Choose a location in Scene. These three studies extend the set library without assigning any story scene. All areas use the Sunforge actor scale, perspective camera, cel palette, ink geometry and live cast shadow target. The existing terrace and eight village sets continue to use their own materials. New landmarks use the same shared geometry builder, grain texture and seeded vegetation as the village.

## Framing

Set Framing to fixed, then apply these starting values to the camera. Distances are pattern units. Angles and vertical field of view are degrees. The 9:16 camera looks toward negative Z at zero azimuth. For an establishing view place no actor, or start one near the origin with root motion off.

| ID | Aim X | Aim Y | Aim Z | Distance | Azimuth | Elevation | Lens |
|---|---:|---:|---:|---:|---:|---:|---:|
| stairs | 0 | 410 | 0 | 2060 | 0 | 2 | 39 |
| river | 0 | 410 | 0 | 1970 | −4 | 8 | 40 |
| cave | 0 | 438 | 0 | 1850 | 0 | 3 | 42 |

Keep moving shots clear of stone and water. Camera warnings test the coarse bounds of selected landmarks. They cannot find every obstruction or check every small branch.

## Stage geometry

- **Mountain stairway** has two flights of nine steps, 39 units of rise and 106 units of run per tread. The first riser is at Z = −350. The flights have a flat landing between them. Model heights include the summit pavilion and its piers. The forecourt at the origin is level. A stair climb needs explicit foot and pelvis keys. There is no automatic terrain following.
- **River and falls** uses a curved foreground bank near Z = −430. Three triangulated streams leave a cliff, accelerate toward the pool and widen near impact. Striations, a rolling crest of foam, the horizontal current and impact waves use absolute shot time. Reflections sample the panorama. Characters, local geometry and moving lights are omitted from those reflections. Ground contact and scene collision are unchanged under the river.
- **Cave mouth** has a broad limestone chamber opening toward negative Z. Its arch, hanging roots, stalactites, calcite ledges and oil lamps are geometry. Warm light on the floor and cool shadows are designed into the material. Lamps do not independently illuminate the cast. The back of the chamber is open for camera access.

## Editing and regression

Geometry lives in src/landscapes.js. The set loader in src/places.js allocates the additional floor shader on demand and releases group geometry and waterfall materials when switching locations. Keep the set order in LANDSCAPES synchronized with the numeric floor variants. Assign new identifiers to new designs so existing project JSON continues to resolve.

A Node CPU check rebuilt each study twice through createPlaces using a stub canvas. It checked finite mesh attributes, index bounds and repeatable vertex-buffer digests. The counts below exclude the cast, base floor and sky. The CPU check does not exercise shader compilation.

| Set | Meshes | Triangles | Camera warning boxes |
|---|---:|---:|---:|
| stairs | 12 | 92,284 | 33 |
| river | 13 | 97,751 | 9 |
| cave | 8 | 63,899 | 7 |

The CPU comparison against the frozen 1.1.0 working copy matched all nine existing scene identifiers. It compared the set group's vertex attributes, object transforms, material shader source and registered collision boxes. That comparison excludes the canvas texture contents. For repeatable geometry checks run this in the extracted project directory.

```sh
node --input-type=module <<'NODE'
import {T} from './src/weave.js';
import {createPlaces} from './src/places.js';
import {createHash} from 'node:crypto';
import assert from 'node:assert/strict';
const blank=()=>new Proxy({
  canvas:{},createImageData:(w,h)=>({data:new Uint8ClampedArray(w*h*4)})
},{get:(o,p)=>o[p]??(()=>{})});
globalThis.document={createElement:()=>({getContext:()=>blank()})};
const scene=new T.Scene();
for(const name of ['Terrace','Pallavapadu / sky']){
 const mesh=new T.Mesh(new T.PlaneGeometry(10,10),new T.ShaderMaterial());
 mesh.name=name;
 scene.add(mesh);
}
const places=createPlaces(scene), prior={};
for(const id of ['stairs','river','cave','river','stairs','cave']){
 const sha=createHash('sha256');
 let meshes=0,triangles=0;
 places.update({t:.2},null,{environment:id});
 places.root.traverse(mesh=>{
  if(!mesh.isMesh) return;
  meshes++;
  const g=mesh.geometry;
  triangles+=(g.index??g.attributes.position).count/3;
  for(const a of Object.values(g.attributes)){
   assert(a.array.every(Number.isFinite),mesh.name);
   sha.update(a.array);
  }
  if(g.index)assert(g.index.array.every(i=>i<g.attributes.position.count));
 });
 const digest=sha.digest('hex');
 if(prior[id])assert.equal(prior[id],digest);
 prior[id]=digest;
 console.log(id,meshes,triangles,places.bounds.length,digest.slice(0,16));
}
places.dispose();
NODE
```

Use `python3 tools/look_test.py land` in a working copy to capture a clean view and a breathing pose per set. Check the new images in `qa/look` to judge framing and lighting on your renderer.

## Captured review

Reviewed six WebGL frames at 360 × 640, a clean plate at frame 420 and Krishna at 446 for each location. The revised waterfall has a clear lip and a rolling crest in place of the pointed foam seen in the first review. All three views kept Krishna's head, hands and feet in frame. The runtime returned no warnings for those samples. Two small green leaf tips overlap the left side of the stair treads. Inspect vegetation intersections before staging a climb. These views do not establish continuous motion or collision clearance.
