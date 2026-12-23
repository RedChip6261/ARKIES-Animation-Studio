// Upgraded custom anime cel-shading and distance-aware variable-width ink shaders.
// Used by the ensemble runtime (company.js). The legacy Sunforge shader in look.js
// remains untouched so baseline/approved.zip stays byte-identical.

export const animeVertexShader = `
 attribute vec3 tint;
 attribute vec2 style;
 varying vec3 vAlbedo, vWorldN, vLocalN, vWorldP, vLocalP;
 varying vec2 vMask;
 varying float vViewDist;
 uniform float inkScale;
 uniform float variableInk;
 void main(){
  vec3 p = position;
  vec3 nWorld = normalize(mat3(modelMatrix) * normal);
  vec4 wp = modelMatrix * vec4(p, 1.0);
  float dist = length(cameraPosition - wp.xyz);
  #ifdef INK
   // Distance-aware variable-width ink: crisp fine lines on macro close-ups,
   // stable legible silhouettes on wide shots without turning into heavy blobs.
   float adaptive = mix(1.0, clamp(pow(dist / 620.0, 0.34), 0.56, 1.62), variableInk);
   // Slightly thicker on steep silhouette/grazing creases, thinner on inner detail.
   vec3 viewDir = normalize(cameraPosition - wp.xyz);
   float graze = 1.0 - abs(dot(nWorld, viewDir));
   float profile = mix(0.86, 1.18, smoothstep(0.25, 0.92, graze));
   float stroke = style.x * 0.78 * inkScale * adaptive * profile;
   p += normal * stroke;
   wp = modelMatrix * vec4(p, 1.0);
  #endif
  vMask = style;
  vAlbedo = tint;
  vLocalN = normalize(normal);
  vWorldN = nWorld;
  vLocalP = position;
  vWorldP = wp.xyz;
  vViewDist = dist;
  gl_Position = projectionMatrix * viewMatrix * wp;
  #ifdef INK
   // Subtle clip-space depth bias eliminates z-fighting on overlapping locks/folds.
   gl_Position.z += (0.000034 + 0.000018 * variableInk) * gl_Position.w;
  #endif
 }`;

export const animeFragmentShader = `
 precision highp float;
 varying vec3 vAlbedo, vWorldN, vLocalN, vWorldP, vLocalP;
 varying vec2 vMask;
 varying float vViewDist;

 uniform vec3 light;
 uniform vec3 rim;
 uniform vec3 torch;
 uniform vec3 castLight;
 uniform float strength;
 uniform float power;
 uniform float nightfall;
 uniform float faceShadowControl;
 uniform float ambientOcclusion;
 uniform float fogDensity;
 uniform vec3 fogColor;
 uniform vec3 headWorld;
 uniform float isHead;
 uniform float isHair;
 uniform float actorScale;

 float hash2(vec2 p){
  return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453123);
 }

 void main(){
  #ifdef INK
   if(vMask.x < 0.01) discard;
   // Harmonious anime ink tint: deep plum-brown/indigo influenced by local albedo
   // and key light warmth rather than dead flat black.
   vec3 nInk = normalize(vWorldN);
   float warmRim = smoothstep(0.35, 0.95, dot(nInk, light)) * 0.04;
   vec3 inkCol = vec3(0.088, 0.052, 0.118) + vAlbedo * 0.075 + vec3(0.06, 0.032, 0.012) * warmRim;
   inkCol = mix(inkCol, inkCol * vec3(0.76, 0.84, 1.08), nightfall * 0.65);
   // Subtle aerial fade on distant outlines so background actors sit naturally in fog.
   float inkFog = smoothstep(1400.0, 6800.0, vViewDist) * fogDensity * 0.55;
   inkCol = mix(inkCol, fogColor * 0.68, inkFog);
   gl_FragColor = vec4(inkCol, 1.0);
   return;
  #endif

  vec3 n = normalize(vWorldN);
  vec3 v = normalize(cameraPosition - vWorldP);
  vec3 c = vAlbedo;

  // Mask.y < 0 denotes unlit emissive/eye-catchlight/linework details.
  if(vMask.y >= 0.0){
   // 1. Face-specific shadow normal blending (idealized anime head ellipsoid):
   // eliminates ugly nose/socket blotches during close-ups & 3/4 rotations.
   vec3 nShade = n;
   float faceZone = 0.0;
   float albedoLum = dot(vAlbedo, vec3(0.299, 0.587, 0.114));
   float hairAuto = max(isHair, step(0.5, isHead) * (1.0 - smoothstep(0.18, 0.30, albedoLum)) * smoothstep(20.0, 32.0, vLocalP.y));
   if(isHead > 0.5 && faceShadowControl > 0.01){
    vec3 rel = vWorldP - (headWorld + vec3(0.0, 16.0 * actorScale, 0.0));
    vec3 ellipsoid = normalize(rel * vec3(0.95, 0.82, 0.90) + vec3(0.0, 0.0, 4.0 * actorScale));
    // Protect the front facial skin plane (eyes, cheeks, jaw) from harsh geometric shadows.
    float frontFace = smoothstep(-2.0 * actorScale, 14.0 * actorScale, vLocalP.z) *
                      smoothstep(-14.0, 6.0, vLocalP.y) *
                      (1.0 - smoothstep(32.0, 48.0, vLocalP.y)) *
                      (1.0 - hairAuto);
    faceZone = frontFace * faceShadowControl;
    nShade = normalize(mix(n, ellipsoid, faceZone * 0.72));
   }

   float ndl = dot(nShade, light);
   float ndr = dot(n, rim);
   float nv = clamp(dot(n, v), 0.0, 1.0);

   // 2. Multi-band artistic cel shading (4 crisp anime value stops with clean pen edge).
   // Band 0: Deep ambient cool shadow (0.04)
   // Band 1: Core shadow (0.36)
   // Band 2: Midlit local tone (0.76)
   // Band 3: Bright key plane (1.00)
   float band1 = smoothstep(-0.36, -0.22, ndl);
   float band2 = smoothstep(0.02, 0.11, ndl);
   float band3 = smoothstep(0.46, 0.58, ndl);
   float band4 = smoothstep(0.76, 0.90, ndl);
   float cel = 0.08 + 0.30 * band1 + 0.34 * band2 + 0.18 * band3 + 0.10 * band4;
   // Soften face shadow transitions slightly for flattering close-up anime skin.
   if(faceZone > 0.01){
    float faceCel = mix(0.28, 1.02, smoothstep(-0.28, 0.18, ndl) * 0.78 + smoothstep(0.35, 0.72, ndl) * 0.22);
    cel = mix(cel, faceCel, faceZone * 0.72);
   }

   // 3. Crevice Ambient Occlusion (light-aware downward/grazing cavity darkening).
   float ao = 1.0;
   if(ambientOcclusion > 0.01){
    float cavity = smoothstep(0.0, 0.55, 1.0 - max(0.0, n.y * 0.45 + 0.55));
    float grazeAO = smoothstep(0.0, 0.45, nv) * 0.12 + 0.88;
    // Less AO on bright faces so eyes & cheekbones stay luminous.
    float aoStrength = ambientOcclusion * mix(0.22, 0.07, faceZone) * (1.0 - 0.35 * smoothstep(0.55, 0.92, albedoLum));
    ao = mix(1.0, (1.0 - cavity * 0.38) * grazeAO, aoStrength);
   }

   // 4. Artistic color shift: cool plum-violet shadows vs warm golden-hour key.
   vec3 shadowTint = mix(vec3(0.56, 0.50, 0.67), vec3(0.34, 0.43, 0.68), nightfall);
   vec3 litTint = mix(vec3(1.10, 1.06, 0.99), vec3(0.84, 0.92, 1.12), nightfall);
   c *= mix(shadowTint, litTint, cel) * ao;

   // 5. Anime subsurface terminator warmth (classic Naruto/Ufotable sunlit skin bleed).
   float terminator = exp(-pow((ndl - 0.02) / 0.16, 2.0));
   float isSkinLike = smoothstep(0.08, 0.24, vAlbedo.r - vAlbedo.b) * smoothstep(0.22, 0.58, vAlbedo.r);
   vec3 sssTint = mix(vec3(0.95, 0.40, 0.20), vec3(0.28, 0.36, 0.65), nightfall);
   c += sssTint * terminator * (0.08 + 0.11 * isSkinLike) * (1.0 - nightfall * 0.55);

   // 6. Cool upper-hemisphere sky bounce inside shadow planes.
   c += vec3(0.036, 0.036, 0.072) * (0.78 + 0.44 * n.y) * (1.0 - cel);

   // 7. Restrained matte anime specular (eliminates plastic skin) + hair anisotropic "angel ring".
   vec3 h = normalize(light + v);
   float specRaw = pow(max(0.0, dot(n, h)), mix(52.0, 26.0, hairAuto));
   vec3 specCol = mix(vec3(1.0, 0.87, 0.68), vec3(0.76, 0.88, 1.0), nightfall);
   c += specCol * vMask.y * (0.045 * specRaw + 0.13 * smoothstep(0.46, 0.56, specRaw));

   if(hairAuto > 0.05){
    // Soft stepped anime hair sheen band tilted horizontally around crown.
    float bandH = sin(clamp(vLocalP.y * 0.068 - 1.15, -1.5, 1.5));
    float hairRing = smoothstep(0.74, 0.84, 1.0 - abs(bandH - 0.35 + v.y * 0.32));
    c += mix(vec3(0.32, 0.26, 0.44), vec3(0.20, 0.29, 0.48), nightfall) * hairRing * hairAuto * smoothstep(-0.2, 0.7, ndl) * 0.32;
   }

   // 8. Clean Fresnel rim highlight + secondary sky grazing rim.
   float rimMask = (0.20 + 0.68 * smoothstep(0.46, 0.60, ndr)) * smoothstep(0.04, 0.72, ndr) * pow(1.0 - nv, 1.58);
   vec3 rimCol = mix(vec3(1.0, 0.62, 0.30), vec3(0.45, 0.72, 1.0), nightfall);
   c += rimCol * rimMask;
   c += vec3(0.055, 0.11, 0.25) * max(0.0, n.y) * pow(1.0 - nv, 2.3);

   // 9. Dynamic localized energy/torch bounce (Golden Adrishya Agni or Shakti Stone).
   vec3 toTorch = torch - vWorldP;
   float d2 = dot(toTorch, toTorch);
   float atten = strength * 2.15 / (1.0 + d2 * 0.00028);
   vec3 tDir = normalize(toTorch);
   float wrap = clamp(0.38 + 0.62 * max(0.0, dot(n, tDir)), 0.0, 1.0);
   float celEnergy = smoothstep(0.22, 0.54, wrap) * 0.65 + wrap * 0.35;
   c += castLight * atten * celEnergy;
   // Hot rim edge facing the energy source.
   float energyRim = pow(1.0 - nv, 2.0) * max(0.0, dot(n, tDir)) * atten * 0.52;
   c += castLight * 1.25 * energyRim;
  }

  // Exposure + nightfall mood grade.
  c *= power * mix(vec3(1.0), vec3(0.70, 0.80, 1.08), nightfall);

  // 10. Atmospheric perspective (aerial distance fog keeps far actors seated in world).
  float fog = smoothstep(950.0, 7200.0, vViewDist) * fogDensity;
  c = mix(c, fogColor, min(0.72, fog * 0.62));

  gl_FragColor = vec4(c, 1.0);
 }`;
