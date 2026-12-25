// E002 interaction rig: joint-separated MCP/PIP/DIP flexion, articulated
// thumb opposition, controlled spread and local proxy obstacle checks.
// All coordinates are pattern units and never alter non-E002 hand meshes.
import {V,D,sat,mix} from './weave.js';
export const INTERACTIONS = Object.freeze({
  relax: {curl:[.095,.115,.14,.19,.12], spread:.45, oppose:.12},
  cup: {curl:[.46,.53,.57,.60,.47],spread:.08,oppose:.54},
  pitcher: {curl:[.68,.73,.77,.80,.54],spread:.05,oppose:.68},
  churn:{curl:[.58,.63,.67,.71,.61],spread:.07,oppose:.68},
  pinch: {curl:[.50,.32,.53,.61,.65],spread:.16,oppose:.71},
  elderPinch: {curl:[.50,.74,.78,.81,.65],spread:.16,oppose:.71},
  support:{curl:[.14,.21,.27,.32,.25],spread:.5,oppose:.22},
  receive:{curl:[.27,.33,.37,.42,.32],spread:.23,oppose:.34},
  touch:{curl:[.11,.16,.20,.28,.17],spread:.38,oppose:.16},
  lid:{curl:[.19,.24,.29,.35,.24],spread:.27,oppose:.26},
  portrait:{curl:[.08,.13,.16,.22,.14],spread:.45,oppose:.13}
});
export const FINGER_LENGTH=[24.2,26.7,24.6,20], FINGER_WIDTH=[3.42,3.52,3.37,2.95];
const LIMITS=[[0,83],[0,108],[0,75]];
const clamp=(v,l,h)=>Math.max(l,Math.min(h,v));
// Separate joint angle targets rather than blending all joints toward a fist.
export function flexAngles(curl, digit, weight=1){
  const c=sat(curl), g=[0,1,2].map((i)=>clamp(mix([5+digit*2,10+digit*.7,7][i], [74,100,70][i], c),...LIMITS[i]));
  return [g[0],g[0]+g[1],g[0]+g[1]+g[2],g[0]+g[1]+g[2]+3*c];
}
export function fingerCurve(j,side,curled,spread=.15){
  const z=[9.36,2.94,-3.26,-9.25][j], x=(1.12-.02*z*z)*side, y=[-22,-23.9,-23.1,-21.5][j];
  const p=V(x,y,z), out=[p.toArray()], a=flexAngles(curled,j), s=(1-curled)*D*[6,1,-3,-10][j]*(1+.59*spread);
  for(let i=0;i<4;i++){
    const theta=a[i]*D;
    p.addScaledVector(V(-side*Math.sin(theta),-Math.cos(theta),Math.sin(s)).normalize(),FINGER_LENGTH[j]*[.46,.3,.16,.08][i]);
    out.push(p.toArray());
  }
  return out;
}
export function thumbCurve(side, oppose, spread=.15){
  const rest=[[-3,-8,8],[-7.2,-13.6,13.5],[-10.6,-19.9,16.5],[-12.9,-25.5,16.3],[-13.8,-27.5,15.85]];
  // Opposition rotates the thumb toward index/middle pads, not clenching
  // every joint at once. Conservative across the local pad arc.
  const clench=[[-4,-8,8],[-9.7,-13,14],[-14.1,-19.2,10.7],[-15.7,-23.1,6.3],[-15.9,-24.7,4.6]];
  return rest.map((p,i)=>p.map((v,j)=>mix(v,clench[i][j],sat(oppose))*(j?1:side)+(j===2?spread*(i>1?1.6:0):0)));
}
// Proxy vessel test: each segment is sampled at three locations. The profile
// changes only if it reduces deep finger-pad penetration, while retaining the
// authored grip pose and preventing all fingers collapsing onto one point.
export function cylinderClearance(curve, transform, obstacle, width){
  if(!obstacle)return Infinity;
  const c=V(...obstacle.center), axis=V(...obstacle.axis).normalize();let low=Infinity;
  for(let i=0;i<curve.length-1;i++)for(const t of [.15,.5,.85]){
    const p=transform(V(...curve[i]).lerp(V(...curve[i+1]),t)).sub(c), h=p.dot(axis);
    if(h<obstacle.minH||h>obstacle.maxH)continue;
    const rad=mix(obstacle.radius0,obstacle.radius1,sat((h-obstacle.minH)/(obstacle.maxH-obstacle.minH)));
    const thick=width*[1,.91,.83,.65][i];low=Math.min(low,p.addScaledVector(axis,-h).length()-rad-thick);
  }
  return low;
}
export function solveDigit(j,side,curl,spread,q,w,obstacle){
  const transform=p=>p.applyQuaternion(q).add(w), width=j===4?4.17:FINGER_WIDTH[j];
  const make=c=>j===4?thumbCurve(side,c,spread):fingerCurve(j,side,c,spread);
  let best={c:curl,curve:make(curl),clearance:Infinity,cost:Infinity};
  for(const d of obstacle?[0,-.055,.055,-.11,.11,-.17,.17,-.23,.23]:[0]){
    const c=sat(curl+d),curve=make(c),clearance=cylinderClearance(curve,transform,obstacle,width);
    const cost=Math.max(0,-(clearance+1.1))*1.2+Math.abs(c-curl)*4.5;
    if(cost<best.cost)best={c,curve,clearance,cost};
  }
  if(obstacle&&best.clearance<-.25){
    // Collision-aware bounded joint steering: preserve every phalanx length
    // and pick a nearby angular candidate when the proxy cuts through the
    // vessel. This is a source-volume guard, not a final skinned-mesh stamp.
    const source=best.curve, result=[source[0]], inv=q.clone().invert();
    const axes=[V(1,0,0),V(0,1,0),V(0,0,1)];
    let prev=null;
    for(let i=0;i<4;i++){
      const start=V(...result.at(-1)), base=V(...source[i+1]).sub(V(...source[i])), len=base.length(), orig=base.normalize();
      let b=null;
      const dirs=[orig.clone()];
      for(const axis of axes)for(const angle of [-55,-40,-25,-12,12,25,40,55])dirs.push(orig.clone().applyAxisAngle(axis,angle*D));
      // Also test direction toward a physically clear exterior tangent.
      const world=transform(start.clone()), center=V(...obstacle.center),axis=V(...obstacle.axis).normalize();
      const radial=world.clone().sub(center);radial.addScaledVector(axis,-radial.dot(axis));
      if(radial.lengthSq()>.0001){radial.normalize().applyQuaternion(inv);for(const a of [.25,.5,.8])dirs.push(orig.clone().addScaledVector(radial,a).normalize());}
      for(const d of dirs){
        if(prev&&prev.angleTo(d)>110*D)continue;
        const end=start.clone().addScaledVector(d,len);
        const clearance=cylinderClearance([start.toArray(),end.toArray()],transform,obstacle,width*[1,.91,.83,.65][i]);
        const angle=orig.angleTo(d),c=Math.max(0,-clearance-.15)*3+angle*.65;
        if(!b||c<b.cost)b={d,end,clearance,cost:c};
      }
      if(!b)b={d:orig,end:start.clone().addScaledVector(orig,len)};
      result.push(b.end.toArray());prev=b.d;
    }
    const c=cylinderClearance(result,transform,obstacle,width);
    if(c>best.clearance+.01)best={...best,curve:result,clearance:c};
  }
  return best;
}
