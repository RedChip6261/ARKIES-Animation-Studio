import { createStage } from "./look.js";
import { poseGLB } from "./model.js";
import { direct } from "./lens.js";
import { D, T } from "./weave.js";
import score from "../data/preview.mp3";
import manrope from "../data/font.woff2";
const $ = (id) => document.getElementById(id),
  canvas = document.querySelector("canvas");
let stage;
try {
  stage = createStage(canvas);
  window.app = stage;
  window.snap = (f, opts) => {
    const stats = stage.draw(f, opts);
    return [stats, canvas.toDataURL("image/jpeg", 0.985).split(",")[1]];
  };
  if (!location.search.includes("render")) setup();
} catch (e) {
  $("help").hidden = true;
  $("warn").hidden = false;
  $("warn").textContent =
    "This viewer needs WebGL 2. Open the file in a full browser or use the MP4.";
  console.error(e);
  throw e;
}
function setup() {
  const font = new FontFace("Manrope", "url(" + manrope + ")", {
    weight: "200 800",
  });
  document.fonts.add(font);
  font.load();
  const ic = {
    play: "M6 4L20 12 6 20Z",
    pause: "M6 5H9V19H6ZM15 5H18V19H15Z",
    audio: "M3 9H7L12 5V19L7 15H3ZM16 9Q19 12 16 15M19 5Q25 12 19 19",
    muted: "M3 9H7L12 5V19L7 15H3ZM16 10L21 15M21 10L16 15",
    back: "M6 5V19M18 5L8 12 18 19Z",
    step: "M18 5V19M6 5L16 12 6 19Z",
    expand: "M4 9V4H9M15 4H20V9M20 15V20H15M9 20H4V15",
    film: "M4 5H14Q16 5 16 7V17Q16 19 14 19H4Q2 19 2 17V7Q2 5 4 5M16 10L22 6V18L16 14",
    free: "M19 7A9 9 0 1 0 21 13M19 3V8H14M15 12A3 3 0 1 1 9 12A3 3 0 1 1 15 12",
    close:
      "M4 9V4H9M15 4H20V9M20 15V20H15M9 20H4V15M9 10V11M15 10V11M9 15Q12 17 15 15",
    hand: "M7 13V5Q8.5 2 10 5V11V3Q11.5 .5 13 3V11V5Q14.5 2 16 5V12V8Q17.5 5 19 8V15Q19 21 13 21H11Q8 21 6 18L3 13Q2 10 5 11L7 13",
    glb: "M12 3V16M7 11L12 16 17 11M4 16V20H20V16",
    rig: "M15 4A3 3 0 1 1 9 4A3 3 0 1 1 15 4M12 7V14M4 8L12 10 20 8M7 21L12 14 17 21",
    effects:
      "M11 3Q11 12 3 13Q11 14 11 22Q12 14 20 13Q12 12 11 3ZM19 2V8M16 5H22",
  };
  const svg = (key) =>
    '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="' +
    ic[key] +
    '"/></svg>';
  for (let e of document.querySelectorAll("button"))
    if (ic[e.id || e.dataset.cam])
      e.innerHTML = svg(e.id || e.dataset.cam) + e.innerHTML;
  let frame = 0,
    playing = false,
    speed = 1,
    audible = true,
    waiting = false,
    origin,
    at,
    cam = "film",
    yaw,
    pitch,
    zoom = 1;
  const sound = new Audio(score);
  sound.preload = "auto";
  sound.loop = true;
  const opts = { rig: false, effects: true };
  const go = (n, lo, hi) => Math.min(hi, Math.max(lo, n));
  const hs = $("help"),
    hide = () => (hs.style.opacity = 0);
  const cuts = [...document.querySelectorAll("[data-cut]")],
    views = [...document.querySelectorAll("[data-cam]")];
  function mark(e, on) {
    e.classList.toggle("selected", on);
    e.setAttribute("aria-pressed", String(on));
  }
  function draw() {
    const w = Math.max(
      240,
      Math.round(
        Math.min(
          playing ? 586 : 1080,
          canvas.clientWidth *
            (devicePixelRatio > 1 ? Math.min(2, devicePixelRatio) : 1.5),
        ),
      ),
    );
    stage.draw(frame, {
      ...opts,
      mode: cam,
      az: yaw,
      el: pitch,
      width: w,
      height: Math.round((w * 16) / 9),
      zoom,
    });
    $("seek").value = frame;
    $("seek").style.setProperty("--at", (frame / 603) * 100 + "%");
    $("timer").innerHTML = "<b>" + (frame / 48).toFixed(2) + "</b> / 12.58";
    for (let i = 0; i < 4; i++)
      mark(
        cuts[i],
        frame >= +cuts[i].dataset.cut &&
          (i === 3 || frame < +cuts[i + 1].dataset.cut),
      );
    for (let e of views) mark(e, cam === e.dataset.cam);
  }
  function next() {
    if (!waiting) {
      waiting = true;
      requestAnimationFrame((t) => {
        waiting = false;
        if (playing) {
          frame = Math.floor(
            (at + Math.max(0, t - origin) * speed * 0.048) % 604,
          );
          if (
            audible &&
            !sound.paused &&
            Math.abs(sound.currentTime - frame / 48) > 0.16
          )
            sound.currentTime = frame / 48;
        }
        draw();
        if (playing) next();
      });
    }
  }
  function sync() {
    origin = performance.now();
    at = frame;
    $("audio").innerHTML = svg(audible ? "audio" : "muted");
    $("audio").setAttribute("aria-pressed", audible);
    $("play").innerHTML = svg(playing ? "pause" : "play");
    $("play").title = playing ? "Pause" : "Play";
    $("play").setAttribute("aria-label", $("play").title);
    if (playing && audible) {
      sound.currentTime = frame / 48;
      sound.playbackRate = speed;
      sound.play().catch(() => {
        if (playing && audible) {
          audible = false;
          $("audio").innerHTML = svg("muted");
        }
      });
    } else sound.pause();
    next();
  }
  function stopAt(f) {
    hide();
    playing = false;
    frame = go(f, 0, 603);
    sync();
  }
  $("play").onclick = () => {
    hide();
    playing = !playing;
    sync();
  };
  $("step").onclick = () => stopAt(frame + 1);
  $("back").onclick = () => stopAt(frame - 1);
  $("seek").oninput = () => stopAt(+$("seek").value);
  $("audio").onclick = () => {
    audible = !audible;
    sync();
  };
  $("rate").onclick = () => {
    speed = speed === 1 ? 0.5 : speed === 0.5 ? 0.25 : 1;
    $("rate").textContent = speed + "×";
    sync();
  };
  for (const e of cuts)
    e.onclick = () => {
      frame = +e.dataset.cut;
      sync();
    };
  for (const e of views)
    e.onclick = () => {
      hide();
      cam = e.dataset.cam;
      zoom = 1;
      if (cam === "film") {
        yaw = undefined;
        pitch = undefined;
      } else if (cam === "close") {
        yaw = -20;
        pitch = 4;
      } else if (cam === "hand") {
        yaw = 52;
        pitch = 8;
      } else {
        yaw = 0;
        pitch = 5;
      }
      next();
    };
  for (const key of ["rig", "effects"]) {
    mark($(key), opts[key]);
    $(key).onclick = () => {
      hide();
      mark($(key), (opts[key] = !opts[key]));
      next();
    };
  }
  $("glb").onclick = () => {
    stopAt(frame);
    draw();
    const name = "Krishna_F" + String(frame).padStart(3, "0");
    const blob = poseGLB(stage.figure, name);
    const link = document.createElement("a");
    link.href = URL.createObjectURL(blob);
    link.download = name + ".glb";
    document.body.appendChild(link);
    link.click();
    link.remove();
    setTimeout(() => URL.revokeObjectURL(link.href), 5000);
  };
  $("expand").onclick = () => {
    document.body.classList.toggle("focus");
    next();
  };
  addEventListener("keydown", (e) => {
    if (e.code === "Escape") {
      document.body.classList.remove("focus");
      next();
    }
    if (e.target.tagName === "INPUT" || e.target.tagName === "BUTTON") return;
    if (e.code === "Space") {
      e.preventDefault();
      $("play").click();
    }
    if (e.key === "ArrowLeft") $("back").click();
    if (e.key === "ArrowRight") $("step").click();
  });
  const pointers = new Map();
  function startOrbit() {
    if (cam !== "film") return;
    const lens = direct(stage.driver.pose(frame), {});
    yaw = lens.a / D;
    pitch = lens.e / D;
    cam = "free";
  }
  canvas.onpointerdown = (e) => {
    canvas.setPointerCapture(e.pointerId);
    pointers.set(e.pointerId, [e.clientX, e.clientY]);
    hide();
  };
  canvas.onpointermove = (e) => {
    if (!pointers.has(e.pointerId)) return;
    const [x, y] = pointers.get(e.pointerId),
      dx = e.clientX - x,
      dy = e.clientY - y;
    if (pointers.size === 1) {
      startOrbit();
      yaw -= (dx * 245) / canvas.clientWidth;
      pitch = go(pitch + (dy * 102) / canvas.clientHeight, -10, 62);
    } else if (pointers.size === 2) {
      const [x1, y1] = Array.from(pointers).find(([k]) => e.pointerId !== k)[1];
      zoom = go(
        (zoom * Math.hypot(x1 - e.clientX, y1 - e.clientY)) /
          Math.max(1, Math.hypot(x1 - x, y1 - y)),
        0.62,
        cam === "hand" ? 1.72 : 2.75,
      );
    }
    pointers.set(e.pointerId, [e.clientX, e.clientY]);
    next();
  };
  canvas.onpointercancel =
    canvas.onlostpointercapture =
    canvas.onpointerup =
      (e) => pointers.delete(e.pointerId);
  canvas.onwheel = (e) => {
    e.preventDefault();
    zoom = go(
      zoom * Math.exp(-e.deltaY * 0.0015),
      0.62,
      cam === "hand" ? 1.72 : 2.75,
    );
    hide();
    next();
  };
  document.addEventListener("visibilitychange", () => {
    if (document.hidden) stopAt(frame);
  });
  new ResizeObserver(() => next()).observe(canvas);
  draw();
  setTimeout(hide, 4400);
}
