// Grounded contact shadow decals for every active actor in ensemble mode.
// Uses soft radial AO ellipses locked to Y = 1.6 on the ground plane beneath
// each foot + subtle torso ground shadow projected opposite the sun vector.
import { T, V } from './weave.js';

function makeShadowTexture() {
  const c = document.createElement('canvas');
  c.width = 128;
  c.height = 128;
  const ctx = c.getContext('2d');
  const g = ctx.createRadialGradient(64, 64, 6, 64, 64, 62);
  g.addColorStop(0.0, 'rgba(32, 16, 42, 0.56)');
  g.addColorStop(0.45, 'rgba(36, 18, 48, 0.28)');
  g.addColorStop(0.78, 'rgba(42, 22, 54, 0.08)');
  g.addColorStop(1.0, 'rgba(42, 22, 54, 0.0)');
  ctx.fillStyle = g;
  ctx.fillRect(0, 0, 128, 128);
  const t = new T.CanvasTexture(c);
  t.minFilter = T.LinearFilter;
  t.magFilter = T.LinearFilter;
  return t;
}

export function createContactShadows(world, maxActors = 8) {
  const group = new T.Group();
  group.name = 'ContactShadows';
  world.add(group);
  const tex = makeShadowTexture();
  const geo = new T.PlaneGeometry(1, 1);
  geo.rotateX(-Math.PI / 2);

  // Each actor gets 2 crisp foot AO ovals + 1 soft directional body cast shadow.
  const slots = [];
  for (let i = 0; i < maxActors; i++) {
    const entry = {
      feet: [0, 1].map(() => {
        const mat = new T.MeshBasicMaterial({
          map: tex,
          transparent: true,
          depthWrite: false,
          opacity: 0.72,
        });
        const m = new T.Mesh(geo, mat);
        m.renderOrder = -2;
        m.visible = false;
        group.add(m);
        return m;
      }),
      body: (() => {
        const mat = new T.MeshBasicMaterial({
          map: tex,
          transparent: true,
          depthWrite: false,
          opacity: 0.42,
        });
        const m = new T.Mesh(geo, mat);
        m.renderOrder = -3;
        m.visible = false;
        group.add(m);
        return m;
      })(),
    };
    slots.push(entry);
  }

  function update(active, lightDir, enabled = true, nightfall = 0) {
    group.visible = !!enabled;
    if (!enabled) return;
    const sunX = -(lightDir?.x ?? -0.5);
    const sunZ = -(lightDir?.z ?? 0.6);
    const sunAngle = Math.atan2(sunX, sunZ);
    const fadeNight = 1.0 - nightfall * 0.42;

    for (let i = 0; i < slots.length; i++) {
      const s = slots[i];
      const actor = active[i];
      if (!actor) {
        s.feet[0].visible = s.feet[1].visible = s.body.visible = false;
        continue;
      }
      const sc = actor.scale || 1;
      for (let j = 0; j < 2; j++) {
        const foot = actor.wk?.legs?.[j]?.foot;
        const m = s.feet[j];
        if (!foot) {
          m.visible = false;
          continue;
        }
        const h = Math.max(0, foot.y - 21.99);
        const falloff = Math.max(0, 1.0 - h / 110.0);
        m.visible = falloff > 0.04;
        m.position.set(foot.x + sunX * h * 0.14, 1.9, foot.z + sunZ * h * 0.14);
        const size = (46 + h * 0.28) * sc;
        m.scale.set(size * 0.92, 1, size * 1.28);
        m.rotation.y = sunAngle;
        m.material.opacity = 0.72 * falloff * fadeNight;
      }
      const rootPos = actor.map(V(0, 0, 0));
      const b = s.body;
      b.visible = true;
      b.position.set(rootPos.x + sunX * 62 * sc, 1.4, rootPos.z + sunZ * 62 * sc);
      b.scale.set(118 * sc, 1, 205 * sc);
      b.rotation.y = sunAngle;
      b.material.opacity = 0.40 * fadeNight;
    }
  }

  return { update, group };
}
