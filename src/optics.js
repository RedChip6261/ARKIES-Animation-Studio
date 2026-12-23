// Multi-stage WebGL2 cinematic anime post-processing compositor.
// Supports: supersampling resolve, bokeh Depth of Field (with foreground ink bleed guard),
// selective dual-radius Bloom, controlled directional Motion Blur, optional FXAA,
// ACES Filmic tone mapping, and anime color grading.
import { T } from './weave.js';

export function optics(renderer) {
  let rt = null;
  let rtW = 0, rtH = 0, rtSamples = 0;
  const quad = new T.Scene();
  const eye = new T.Camera();
  const u = {
    sceneMap: { value: null },
    zMap: { value: null },
    px: { value: new T.Vector2() },
    clip: { value: new T.Vector2() },
    focusPlane: { value: 1 },
    radius: { value: 0 },
    glow: { value: 0 },
    motionVec: { value: new T.Vector2(0, 0) },
    motionAmt: { value: 0 },
    gradeAmt: { value: 0 },
    nightfall: { value: 0 },
    fxaaAmt: { value: 0 },
    vignetteAmt: { value: 0 },
  };
  const mat = new T.ShaderMaterial({
    depthTest: false,
    depthWrite: false,
    uniforms: u,
    vertexShader: `
      varying vec2 st;
      void main() {
        st = position.xy * 0.5 + 0.5;
        gl_Position = vec4(position.xy, 0.0, 1.0);
      }`,
    fragmentShader: `
      precision highp float;
      varying vec2 st;
      uniform sampler2D sceneMap, zMap;
      uniform vec2 px, clip, motionVec;
      uniform float focusPlane, radius, glow, motionAmt, gradeAmt, nightfall, fxaaAmt, vignetteAmt;

      float distanceAt(vec2 q) {
        float z = texture2D(zMap, clamp(q, vec2(0.0005), vec2(0.9995))).r;
        return clip.x * clip.y / max(0.001, clip.y - z * (clip.y - clip.x));
      }

      float luma(vec3 c) {
        return dot(c, vec3(0.2126, 0.7152, 0.0722));
      }

      // Selective bloom threshold: isolates bright golden Agni flames and sunlit rims
      // without washing out skin tones or pastel skies.
      vec3 brightExtract(vec3 rgb) {
        float p = luma(rgb);
        float knee = smoothstep(0.76, 1.06, p);
        float warmth = smoothstep(0.05, 0.35, rgb.r - rgb.b) * 0.25 + 0.75;
        return rgb * knee * warmth;
      }

      // Subtle ACES Filmic approximation preserving vivid anime hues.
      vec3 acesFilm(vec3 x) {
        const float a = 2.51;
        const float b = 0.03;
        const float c = 2.43;
        const float d = 0.59;
        const float e = 0.14;
        return clamp((x * (a * x + b)) / (x * (c * x + d) + e), 0.0, 1.0);
      }

      // Gentle anime vibrance boost (lifts muted midtones without clipping brights).
      vec3 vibrance(vec3 c, float amt) {
        float mx = max(c.r, max(c.g, c.b));
        float mn = min(c.r, min(c.g, c.b));
        float sat = mx - mn;
        float avg = (c.r + c.g + c.b) / 3.0;
        return mix(vec3(avg), c, 1.0 + amt * (1.0 - sat));
      }

      void main() {
        vec2 uv = clamp(st, vec2(0.0005), vec2(0.9995));
        vec3 col = texture2D(sceneMap, uv).rgb;

        // 1. Optional lightweight FXAA (used on Level 2/3 non-supersampled passes).
        if (fxaaAmt > 0.01) {
          vec3 nN = texture2D(sceneMap, uv + vec2(0.0, -px.y)).rgb;
          vec3 nS = texture2D(sceneMap, uv + vec2(0.0,  px.y)).rgb;
          vec3 nW = texture2D(sceneMap, uv + vec2(-px.x, 0.0)).rgb;
          vec3 nE = texture2D(sceneMap, uv + vec2( px.x, 0.0)).rgb;
          float lM = luma(col);
          float lMin = min(lM, min(min(luma(nN), luma(nS)), min(luma(nW), luma(nE))));
          float lMax = max(lM, max(max(luma(nN), luma(nS)), max(luma(nW), luma(nE))));
          float contrast = lMax - lMin;
          if (contrast > 0.045) {
            vec3 avg = (nN + nS + nW + nE) * 0.25;
            col = mix(col, avg, clamp((contrast - 0.045) * 1.8, 0.0, 0.42) * fxaaAmt);
          }
        }

        // 2. Bokeh Depth of Field + Dual-Radius Selective Bloom (16-tap golden-angle disk).
        float z = distanceAt(uv);
        float coc = radius * smoothstep(0.11, 0.85, abs(1.0 - focusPlane / z));
        vec3 blur = col;
        vec3 haloTight = vec3(0.0);
        vec3 haloWide = vec3(0.0);
        float weight = 1.0;
        if (coc > 0.35 || glow > 0.001) {
          vec2 unit = vec2(1.0, 0.0);
          for (int i = 0; i < 16; i++) {
            // Golden angle rotation matrix
            unit = mat2(-0.737369, 0.675490, -0.675490, -0.737369) * unit;
            float rNorm = sqrt((float(i) + 0.5) / 16.0);
            vec2 d = unit * rNorm * px;
            if (coc > 0.35) {
              vec2 q = uv + d * coc;
              float zq = distanceAt(q);
              // Prevent foreground ink from smearing into defocused background scenery.
              float w = smoothstep(0.91, 0.995, zq / z);
              blur += texture2D(sceneMap, clamp(q, vec2(0.0005), vec2(0.9995))).rgb * w;
              weight += w;
            }
            if (glow > 0.001) {
              vec2 qt = clamp(uv + d * 6.5, vec2(0.0005), vec2(0.9995));
              vec2 qw = clamp(uv + d * 20.0, vec2(0.0005), vec2(0.9995));
              haloTight += brightExtract(texture2D(sceneMap, qt).rgb);
              haloWide += brightExtract(texture2D(sceneMap, qw).rgb);
            }
          }
        }
        vec3 outColor = blur / weight;

        // 3. Controlled directional motion blur (shutter clamped so action remains crisp).
        float mvLen = length(motionVec);
        if (motionAmt > 0.005 && mvLen > 0.0004) {
          vec2 dir = motionVec / mvLen * min(mvLen * motionAmt, 0.0065);
          vec3 mAcc = outColor * 2.0;
          float mW = 2.0;
          for (int i = -2; i <= 2; i++) {
            if (i == 0) continue;
            vec2 q = clamp(uv + dir * (float(i) * 0.5), vec2(0.0005), vec2(0.9995));
            float zq = distanceAt(q);
            float sameDepth = smoothstep(0.65, 0.95, min(z, zq) / max(z, zq));
            mAcc += texture2D(sceneMap, q).rgb * sameDepth;
            mW += sameDepth;
          }
          outColor = mAcc / mW;
        }

        // 4. Composite restrained dual-radius selective bloom.
        if (glow > 0.001) {
          vec3 bloom = (haloTight * 0.62 + haloWide * 0.38) / 16.0;
          // Screen-style soft blend prevents blown-out white clipping.
          outColor = outColor + (1.0 - outColor) * bloom * glow;
        }

        // 5. Cinematic anime color grading + ACES Filmic shoulder.
        if (gradeAmt > 0.01) {
          vec3 graded = outColor;
          // Lift shadows subtly cool-indigo, push highlights subtly warm golden.
          float lum = luma(graded);
          vec3 shadowPush = mix(vec3(0.008, 0.003, 0.018), vec3(0.002, 0.010, 0.028), nightfall);
          vec3 highPush = mix(vec3(1.035, 1.008, 0.962), vec3(0.94, 0.99, 1.05), nightfall);
          graded = mix(graded + shadowPush, graded * highPush, smoothstep(0.20, 0.85, lum));
          // Mild filmic shoulder only on very bright pixels so midtones stay crisp & vibrant.
          vec3 mapped = acesFilm(graded * 1.12);
          graded = mix(graded, mapped, 0.36 * smoothstep(0.32, 1.0, lum));
          graded = vibrance(graded, 0.14);
          // Subtle cinematic vignette (never darkens scene heavily).
          vec2 vd = (uv - 0.5) * 1.32;
          float vig = 1.0 - smoothstep(0.48, 1.28, dot(vd, vd)) * vignetteAmt;
          graded *= vig;
          outColor = mix(outColor, graded, gradeAmt);
        }

        gl_FragColor = vec4(clamp(outColor, 0.0, 1.0), 1.0);
      }`,
  });
  const plane = new T.Mesh(new T.PlaneGeometry(2, 2), mat);
  plane.frustumCulled = false;
  quad.add(plane);

  function ensureTarget(w, h, requestedSamples) {
    const samples = Math.min(requestedSamples ?? 4, renderer.capabilities.maxSamples || 0);
    if (!rt || rtW !== w || rtH !== h || rtSamples !== samples) {
      if (rt) rt.dispose();
      rt = new T.WebGLRenderTarget(w, h, {
        depthTexture: new T.DepthTexture(w, h, T.UnsignedIntType),
        depthBuffer: true,
        samples,
        minFilter: T.LinearFilter,
        magFilter: T.LinearFilter,
        generateMipmaps: false,
      });
      rtW = w;
      rtH = h;
      rtSamples = samples;
    }
  }

  return function render(world, camera, w, h, lens = {}, dist = 1000, glow = 0, opts = {}) {
    const blur = T.MathUtils.clamp(lens.defocus || 0, 0, 14);
    const gradeAmt = opts.colorGrading ? 1.0 : 0.0;
    const fxaaAmt = opts.fxaa ? 1.0 : 0.0;
    const motionAmt = opts.motionBlur || 0;
    const samples = opts.msaa ?? 4;
    const needPass = blur > 0 || glow > 0 || gradeAmt > 0 || fxaaAmt > 0 || motionAmt > 0;
    if (!needPass) {
      if (rt) {
        rt.dispose();
        rt = null;
        u.sceneMap.value = u.zMap.value = null;
        rtW = rtH = rtSamples = 0;
      }
      renderer.render(world, camera);
      return { ...renderer.info.render, postPass: false };
    }
    ensureTarget(w, h, samples);
    u.sceneMap.value = rt.texture;
    u.zMap.value = rt.depthTexture;
    u.px.value.set(1.0 / w, 1.0 / h);
    u.clip.value.set(camera.near, camera.far);
    u.focusPlane.value = Math.max(camera.near, dist + (lens.focusOffset || 0));
    u.radius.value = (blur * h) / 960;
    u.glow.value = T.MathUtils.clamp(glow, 0, 1.2);
    u.motionAmt.value = motionAmt;
    if (opts.motionVec) u.motionVec.value.set(opts.motionVec[0], opts.motionVec[1]);
    else u.motionVec.value.set(0, 0);
    u.gradeAmt.value = gradeAmt;
    u.nightfall.value = opts.nightfall || 0;
    u.fxaaAmt.value = fxaaAmt;
    u.vignetteAmt.value = opts.vignette ?? 0.16;

    try {
      renderer.setRenderTarget(rt);
      renderer.render(world, camera);
    } finally {
      renderer.setRenderTarget(null);
    }
    const stats = {
      ...renderer.info.render,
      postPass: true,
      focusDistance: u.focusPlane.value,
      blurPx: u.radius.value,
      bloom: u.glow.value,
      colorGrading: !!opts.colorGrading,
      msaa: rtSamples,
    };
    renderer.render(quad, eye);
    return stats;
  };
}
