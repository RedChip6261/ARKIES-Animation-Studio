// Optional WebGL2 lens pass. Input colours are the output of the existing cel shaders.
// Depth comes from the very same rasterization as the characters and the scenery.
import {T} from './weave.js';
export function optics(renderer) {
  let rt;
  const quad = new T.Scene(), eye = new T.Camera();
  const u = {
    sceneMap:{value:null}, zMap:{value:null},px:{value:new T.Vector2()},
    clip:{value:new T.Vector2()}, focusPlane:{value:1}, radius:{value:0}, glow:{value:0}
  };
  const mat = new T.ShaderMaterial({
    depthTest:false,depthWrite:false,uniforms:u,
    vertexShader:`varying vec2 st;
      void main(){ st=position.xy*.5+.5; gl_Position=vec4(position.xy,0.,1.); }`,
    fragmentShader:`
      precision highp float;
      varying vec2 st;
      uniform sampler2D sceneMap,zMap;
      uniform vec2 px,clip;
      uniform float focusPlane,radius,glow;
      float distanceAt(vec2 q){
        float z=texture2D(zMap,q).r;
        return clip.x*clip.y/max(.001,clip.y-z*(clip.y-clip.x));
      }
      vec3 source(vec3 rgb){
        float power=dot(rgb,vec3(.22,.61,.17));
        return rgb*smoothstep(.90,1.0,power);
      }
      void main(){
        vec3 col=texture2D(sceneMap,st).rgb;
        float z=distanceAt(st);
        float coc=radius*smoothstep(.11,.86,abs(1.-focusPlane/z));
        vec3 blur=col, halo=vec3(0.);
        float weight=1.;
        if(coc>.35||glow>0.){
          vec2 unit=vec2(1.,0.);
          for(int i=0;i<18;i++){
            unit=mat2(-.737369,.675490,-.675490,-.737369)*unit;
            vec2 d=unit*sqrt((float(i)+.5)/18.)*px;
            if(coc>.35){
              vec2 q=st+d*coc;
              // Avoid dragging ink from the sharp foreground into distant scenery.
              float w=smoothstep(.92,.996,distanceAt(q)/z);
              blur+=texture2D(sceneMap,q).rgb*w;
              weight+=w;
            }
            if(glow>0.)halo+=source(texture2D(sceneMap,st+d*14.).rgb);
          }
        }
        vec3 outColor=blur/weight;
        gl_FragColor=vec4(outColor+(1.-outColor)*halo*(glow/18.),1.);
      }`
  });
  const plane=new T.Mesh(new T.PlaneGeometry(2,2),mat);
  plane.frustumCulled=false;quad.add(plane);
  return function render(world,camera,w,h,lens,dist,glow=0){
    const blur=T.MathUtils.clamp(lens.defocus||0,0,14);
    if(!blur&&!glow){
      if(rt){rt.dispose();rt=null;u.sceneMap.value=u.zMap.value=null}
      renderer.render(world,camera);return {...renderer.info.render};
    }
    if(!rt)rt=new T.WebGLRenderTarget(w,h,{
      depthTexture:new T.DepthTexture(w,h,T.UnsignedIntType),depthBuffer:true,
      samples:Math.min(4,renderer.capabilities.maxSamples),
      minFilter:T.LinearFilter,magFilter:T.LinearFilter,generateMipmaps:false
    });
    rt.setSize(w,h);
    u.sceneMap.value=rt.texture;u.zMap.value=rt.depthTexture;
    u.px.value.set(1.0/w,1.0/h);u.clip.value.set(camera.near,camera.far);
    u.focusPlane.value=Math.max(camera.near,dist+(lens.focusOffset||0));
    u.radius.value=blur*h/960;
    u.glow.value=T.MathUtils.clamp(glow,0,1.5);
    try{renderer.setRenderTarget(rt);renderer.render(world,camera)}
    finally{renderer.setRenderTarget(null)}
    const stats={...renderer.info.render,focusDistance:u.focusPlane.value,blurPx:u.radius.value,bloom:u.glow.value};
    renderer.render(quad,eye);
    return stats;
  }
}
