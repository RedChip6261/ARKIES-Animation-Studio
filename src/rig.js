// Supply your project's own THREE namespace. The rig is a hierarchy of
// motion controls, not a visible character mesh or a texture animation.
export function createKrishnaRig(THREE, hierarchy, data) {
  const root = new THREE.Group();
  root.name = "Krishna";
  const controls = {};
  for (const [name, parent] of Object.entries(hierarchy)) {
    const control = new THREE.Object3D();
    control.name = name;
    controls[name] = control;
    (parent ? controls[parent] : root).add(control);
  }
  const tracks = data.tracks.map((t) => {
    const Track =
      t.type === "vector"
        ? THREE.VectorKeyframeTrack
        : THREE.QuaternionKeyframeTrack;
    return new Track(t.name, t.times, t.values);
  });
  const clip = new THREE.AnimationClip(data.name, data.duration, tracks);
  if (!clip.validate()) throw new Error("Invalid Krishna clip");
  const mixer = new THREE.AnimationMixer(root);
  const action = mixer.clipAction(clip);
  action.setLoop(THREE.LoopOnce, 1);
  action.clampWhenFinished = true;
  action.play();
  function seek(frame) {
    if (!Number.isFinite(frame)) throw new Error("Expected a frame number");
    action.paused = false;
    mixer.setTime(Math.min(603, Math.max(0, frame)) / 48);
    root.updateMatrixWorld(true);
  }
  seek(0);
  return { root, controls, clip, mixer, action, seek };
}
