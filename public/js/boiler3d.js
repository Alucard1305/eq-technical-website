// Real-time 3D three-pass boiler for the hero stage.
// Built from primitives after the catalogue's 3-pass boiler: steel shell, front door with burner,
// top platform with railing, ladder, valves, gauges, control panel, chimney and feed pump.
import * as THREE from 'three';
import { RoomEnvironment } from './RoomEnvironment.js';

export function mountBoiler(stage) {
  const RM = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const canvas = document.createElement('canvas');
  canvas.className = 'b3d';
  canvas.setAttribute('aria-hidden', 'true');
  let renderer;
  try {
    renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true, powerPreference: 'high-performance' });
  } catch (e) { return null; }
  renderer.setPixelRatio(Math.min(devicePixelRatio || 1, 2));
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.05;
  renderer.setClearColor(0x000000, 0);

  const scene = new THREE.Scene();
  const pmrem = new THREE.PMREMGenerator(renderer);
  scene.environment = pmrem.fromScene(new RoomEnvironment(renderer), 0.04).texture;

  const camera = new THREE.PerspectiveCamera(26, 1100 / 750, 0.1, 100);

  // ---------- materials ----------
  const brushed = (() => {
    const c = document.createElement('canvas'); c.width = 512; c.height = 64;
    const g = c.getContext('2d'); g.fillStyle = '#808080'; g.fillRect(0, 0, 512, 64);
    for (let i = 0; i < 1400; i++) { const v = 100 + Math.random() * 60; g.fillStyle = `rgba(${v},${v},${v},.35)`; g.fillRect(Math.random() * 512, Math.random() * 64, 40 + Math.random() * 160, 1); }
    const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(2, 6); return t;
  })();
  const M = {
    steel: new THREE.MeshStandardMaterial({ color: 0xd4d7db, metalness: 0.9, roughness: 0.3, roughnessMap: brushed }),
    steelDark: new THREE.MeshStandardMaterial({ color: 0x8b9096, metalness: 0.85, roughness: 0.38 }),
    black: new THREE.MeshStandardMaterial({ color: 0x151517, metalness: 0.4, roughness: 0.55 }),
    frame: new THREE.MeshStandardMaterial({ color: 0x1d1f24, metalness: 0.55, roughness: 0.45 }),
    blue: new THREE.MeshStandardMaterial({ color: 0x1f56c4, metalness: 0.35, roughness: 0.32 }),
    chrome: new THREE.MeshStandardMaterial({ color: 0xffffff, metalness: 1, roughness: 0.12 }),
    grey: new THREE.MeshStandardMaterial({ color: 0xb9bcc0, metalness: 0.5, roughness: 0.45 }),
    glass: new THREE.MeshStandardMaterial({ color: 0xdfe8f0, metalness: 0.1, roughness: 0.05, transparent: true, opacity: 0.45 }),
    face: new THREE.MeshStandardMaterial({ color: 0xf2f2f2, metalness: 0, roughness: 0.6 }),
    ledG: new THREE.MeshStandardMaterial({ color: 0x0a2a10, emissive: 0x31d158, emissiveIntensity: 2 }),
    ledR: new THREE.MeshStandardMaterial({ color: 0x2a0a0a, emissive: 0xff453a, emissiveIntensity: 0 }),
    ledA: new THREE.MeshStandardMaterial({ color: 0x2a1a0a, emissive: 0xffb340, emissiveIntensity: 1.2 }),
  };

  const boiler = new THREE.Group();
  scene.add(boiler);
  const add = (geo, mat, x = 0, y = 0, z = 0, rx = 0, ry = 0, rz = 0, parent = boiler) => {
    const m = new THREE.Mesh(geo, mat); m.position.set(x, y, z); m.rotation.set(rx, ry, rz); parent.add(m); return m;
  };
  const cyl = (r, h, seg = 32) => new THREE.CylinderGeometry(r, r, h, seg);
  const box = (w, h, d) => new THREE.BoxGeometry(w, h, d);
  const tube = (pts, r, mat, seg = 64) => add(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts.map(p => new THREE.Vector3(...p)), false, 'catmullrom', 0.05), seg, r, 10), mat);
  const bar = (a, b, r, mat) => { // straight cylinder from a to b
    const A = new THREE.Vector3(...a), B = new THREE.Vector3(...b), d = B.clone().sub(A);
    const m = add(cyl(r, d.length(), 10), mat); m.position.copy(A.add(B).multiplyScalar(0.5));
    m.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.normalize()); return m;
  };

  // ---------- shell (axis along X, burner at -X) ----------
  const R = 1.25, L = 5.6, CY = 1.55; // radius, length, centre height
  add(new THREE.CylinderGeometry(R, R, L, 128, 1, true), M.steel, 0, CY, 0, 0, 0, Math.PI / 2);
  [-1.4, 0, 1.4].forEach(x => add(new THREE.TorusGeometry(R + 0.004, 0.008, 6, 128), M.steelDark, x, CY, 0, 0, Math.PI / 2, 0));
  // rear dished end
  const dish = add(new THREE.SphereGeometry(R, 96, 24, 0, Math.PI * 2, 0, 0.55), M.steel, L / 2, CY, 0, 0, 0, -Math.PI / 2);
  dish.scale.set(1, 0.45, 1); dish.position.x = L / 2 - Math.cos(0.55) * R * 0.45;
  add(new THREE.TorusGeometry(R, 0.03, 8, 128), M.steelDark, L / 2, CY, 0, 0, Math.PI / 2, 0);
  // rear smoke box and inspection door
  add(cyl(0.32, 0.2, 48), M.black, L / 2 + 0.33, CY - 0.35, 0, 0, 0, Math.PI / 2);
  // front door
  add(cyl(R + 0.06, 0.32, 128), M.black, -L / 2 - 0.16, CY, 0, 0, 0, Math.PI / 2);
  add(new THREE.TorusGeometry(R + 0.06, 0.025, 8, 128), M.frame, -L / 2 - 0.32, CY, 0, 0, Math.PI / 2, 0);
  [0.7, -0.7].forEach(z => add(box(0.14, 0.5, 0.12), M.frame, -L / 2 - 0.1, CY, z * 1.7)); // hinges
  // burner
  const bx = -L / 2 - 0.32;
  add(cyl(0.34, 0.5, 48), M.frame, bx - 0.25, CY - 0.1, 0, 0, 0, Math.PI / 2);
  const housing = add(new THREE.CylinderGeometry(0.62, 0.62, 0.62, 64), M.blue, bx - 0.75, CY - 0.18, 0, 0, 0, Math.PI / 2);
  housing.scale.set(1, 1, 0.9);
  add(cyl(0.48, 0.08, 64), M.black, bx - 1.1, CY - 0.18, 0, 0, 0, Math.PI / 2);
  add(new THREE.TorusGeometry(0.4, 0.008, 6, 64), M.grey, bx - 1.145, CY - 0.18, 0, 0, Math.PI / 2, 0);
  add(box(0.5, 0.42, 0.36), M.blue, bx - 0.7, CY + 0.42, 0.3); // fan motor block
  add(cyl(0.14, 0.4, 24), M.black, bx - 0.7, CY + 0.42, 0.55, Math.PI / 2, 0, 0);
  add(box(0.2, 0.16, 0.12), M.black, bx - 1.0, CY - 0.75, 0.35); // gas train stub
  bar([bx - 1.0, CY - 0.75, 0.35], [bx - 1.0, 0.25, 0.35], 0.05, M.frame);

  // ---------- supports ----------
  [-1.8, 1.8].forEach(x => {
    add(box(0.28, 0.85, 1.9), M.frame, x, 0.42, 0);
    add(box(0.6, 0.08, 2.1), M.frame, x, 0.04, 0);
  });
  add(box(L - 0.6, 0.12, 0.14), M.frame, 0, 0.06, 0.95);
  add(box(L - 0.6, 0.12, 0.14), M.frame, 0, 0.06, -0.95);
  // drain valve under shell
  bar([-0.4, CY - R, 0.2], [-0.4, 0.5, 0.2], 0.05, M.frame);
  add(box(0.22, 0.16, 0.18), M.blue, -0.4, 0.55, 0.2);

  // ---------- top platform ----------
  const PY = CY + R + 0.42, PX0 = -2.4, PX1 = 1.9, PZ = 0.85;
  add(box(PX1 - PX0, 0.06, PZ * 2), M.frame, (PX0 + PX1) / 2, PY, 0);
  [PX0 + 0.3, (PX0 + PX1) / 2, PX1 - 0.3].forEach(x => [-0.5, 0.5].forEach(z => bar([x, CY + R - 0.05, z], [x, PY, z], 0.035, M.frame)));
  const posts = [];
  for (let x = PX0; x <= PX1 + 0.01; x += (PX1 - PX0) / 4) posts.push(x);
  [-PZ, PZ].forEach(z => {
    posts.forEach(x => bar([x, PY, z], [x, PY + 0.95, z], 0.028, M.frame));
    bar([PX0, PY + 0.95, z], [PX1, PY + 0.95, z], 0.028, M.frame);
    bar([PX0, PY + 0.5, z], [PX1, PY + 0.5, z], 0.022, M.frame);
    add(box(PX1 - PX0, 0.12, 0.02), M.frame, (PX0 + PX1) / 2, PY + 0.09, z);
  });
  [PX0].forEach(x => { bar([x, PY + 0.95, -PZ], [x, PY + 0.95, PZ], 0.028, M.frame); bar([x, PY + 0.5, -PZ], [x, PY + 0.5, PZ], 0.022, M.frame); });

  // ---------- ladder (front side, toward camera) ----------
  const LX = 1.55, LZ = R + 0.38;
  [-0.25, 0.25].forEach(dx => bar([LX + dx, 0, LZ], [LX + dx, PY + 1.0, LZ - 0.12], 0.03, M.frame));
  for (let y = 0.3; y < PY; y += 0.3) bar([LX - 0.25, y, LZ - y * 0.12 / (PY + 1)], [LX + 0.25, y, LZ - y * 0.12 / (PY + 1)], 0.018, M.frame);
  bar([LX - 0.25, PY, LZ - 0.1], [LX - 0.25, PY, PZ], 0.025, M.frame);
  bar([LX + 0.25, PY, LZ - 0.1], [LX + 0.25, PY, PZ], 0.025, M.frame);

  // ---------- valves on top ----------
  const valve = (x, z, h, mat) => {
    bar([x, CY + R - 0.05, z], [x, CY + R + h, z], 0.07, M.steelDark);
    add(box(0.26, 0.18, 0.18), mat, x, CY + R + h, z);
    add(cyl(0.12, 0.03, 24), M.frame, x, CY + R + h + 0.2, z);
    bar([x, CY + R + h, z], [x, CY + R + h + 0.2, z], 0.015, M.frame);
  };
  valve(-0.2, -0.3, 0.55, M.blue);
  [0.5, 0.85].forEach(x => { bar([x, CY + R - 0.05, -0.25], [x, CY + R + 0.75, -0.25], 0.06, M.chrome); add(cyl(0.09, 0.22, 24), M.chrome, x, CY + R + 0.6, -0.25); });

  // ---------- side fittings (front-facing +Z) ----------
  const SZ = R + 0.02;
  // level gauges
  [-1.3, -1.0].forEach(x => {
    bar([x, CY + 0.95, SZ + 0.1], [x, CY + 0.25, SZ + 0.1], 0.035, M.glass);
    add(cyl(0.06, 0.08, 16), M.frame, x, CY + 0.95, SZ + 0.1);
    add(cyl(0.06, 0.08, 16), M.frame, x, CY + 0.25, SZ + 0.1);
    add(box(0.08, 0.08, 0.06), M.blue, x + 0.06, CY + 0.2, SZ + 0.14);
  });
  // pressure gauge
  bar([-2.0, CY + 0.6, SZ + 0.05], [-2.0, CY + 1.25, SZ + 0.05], 0.025, M.frame);
  add(cyl(0.16, 0.06, 48), M.chrome, -2.0, CY + 1.3, SZ + 0.12, Math.PI / 2, 0, 0);
  add(cyl(0.135, 0.065, 48), M.face, -2.0, CY + 1.3, SZ + 0.125, Math.PI / 2, 0, 0);
  const needle = add(box(0.008, 0.11, 0.01), M.black, -2.0, CY + 1.3, SZ + 0.165);
  needle.geometry.translate(0, 0.045, 0);
  // feed water line with check valve
  tube([[0.5, CY + 0.8, SZ + 0.05], [0.5, CY - 0.1, SZ + 0.08], [0.55, CY - 0.5, SZ - 0.1]], 0.045, M.frame);
  add(box(0.24, 0.18, 0.18), M.blue, 0.5, CY + 0.1, SZ + 0.1);
  add(cyl(0.11, 0.05, 24), M.frame, 0.5, CY + 0.1, SZ + 0.22, Math.PI / 2, 0, 0);
  // horizontal steam header stub
  bar([0.9, CY + 0.95, SZ + 0.1], [2.5, CY + 0.95, SZ + 0.1], 0.04, M.frame);
  [0.9, 1.5].forEach(x => add(cyl(0.1, 0.05, 24), M.frame, x, CY + 0.95, SZ + 0.1, 0, 0, Math.PI / 2));

  // ---------- rear: control panel, chimney, feed pump ----------
  add(box(0.7, 0.9, 0.5), M.grey, L / 2 - 0.4, PY + 0.55, -0.25);
  add(box(0.02, 0.8, 0.44), M.steelDark, L / 2 - 0.05, PY + 0.55, -0.25);
  const leds = [add(cyl(0.03, 0.02, 16), M.ledG, L / 2 - 0.04, PY + 0.8, -0.4, 0, 0, Math.PI / 2),
    add(cyl(0.03, 0.02, 16), M.ledA, L / 2 - 0.04, PY + 0.8, -0.3, 0, 0, Math.PI / 2),
    add(cyl(0.03, 0.02, 16), M.ledR, L / 2 - 0.04, PY + 0.8, -0.2, 0, 0, Math.PI / 2)];
  add(box(0.02, 0.2, 0.3), M.black, L / 2 - 0.04, PY + 0.5, -0.25);
  // chimney from rear smokebox
  const chX = L / 2 - 0.05, chZ = 0.55;
  add(box(0.5, 0.5, 0.6), M.steelDark, chX, CY + R - 0.05, chZ);
  add(cyl(0.22, 2.0, 48), M.steel, chX, CY + R + 1.15, chZ);
  add(new THREE.TorusGeometry(0.22, 0.02, 8, 48), M.steelDark, chX, CY + R + 2.15, chZ, Math.PI / 2, 0, 0);
  // vertical pipe and blue valves at rear corner
  bar([L / 2 + 0.25, 0.25, R * 0.75], [L / 2 + 0.25, CY + 1.0, R * 0.75], 0.06, M.frame);
  [0.6, 1.3, 2.0].forEach(y => add(box(0.2, 0.22, 0.2), M.blue, L / 2 + 0.25, y, R * 0.75));
  // feed pump
  const PXp = L / 2 + 0.55, PZp = R * 0.75 + 0.1;
  add(box(0.7, 0.08, 0.5), M.frame, PXp, 0.04, PZp);
  [-0.12, 0.12].forEach(d => { add(cyl(0.11, 0.8, 32), M.chrome, PXp + d, 0.5, PZp); add(cyl(0.13, 0.25, 32), M.black, PXp + d, 1.02, PZp); });

  // ---------- floor glow ----------
  const glow = (() => {
    const c = document.createElement('canvas'); c.width = c.height = 256; const g = c.getContext('2d');
    const gr = g.createRadialGradient(128, 128, 0, 128, 128, 128); gr.addColorStop(0, 'rgba(255,255,255,.16)'); gr.addColorStop(1, 'rgba(255,255,255,0)');
    g.fillStyle = gr; g.fillRect(0, 0, 256, 256); return new THREE.CanvasTexture(c);
  })();
  const floor = add(new THREE.PlaneGeometry(10, 5), new THREE.MeshBasicMaterial({ map: glow, transparent: true, depthWrite: false }), 0, 0.001, 0, -Math.PI / 2);
  const shade = (() => {
    const c = document.createElement('canvas'); c.width = c.height = 256; const g = c.getContext('2d');
    const gr = g.createRadialGradient(128, 128, 0, 128, 128, 128); gr.addColorStop(0, 'rgba(0,0,0,.85)'); gr.addColorStop(1, 'rgba(0,0,0,0)');
    g.fillStyle = gr; g.fillRect(0, 0, 256, 256); return new THREE.CanvasTexture(c);
  })();
  add(new THREE.PlaneGeometry(7.5, 3.2), new THREE.MeshBasicMaterial({ map: shade, transparent: true, depthWrite: false }), 0, 0.003, 0, -Math.PI / 2);

  // ---------- steam from the chimney ----------
  const puffTex = (() => {
    const c = document.createElement('canvas'); c.width = c.height = 128; const g = c.getContext('2d');
    const gr = g.createRadialGradient(64, 64, 0, 64, 64, 64); gr.addColorStop(0, 'rgba(255,255,255,.55)'); gr.addColorStop(.5, 'rgba(255,255,255,.18)'); gr.addColorStop(1, 'rgba(255,255,255,0)');
    g.fillStyle = gr; g.fillRect(0, 0, 128, 128); return new THREE.CanvasTexture(c);
  })();
  const puffs = [];
  for (let i = 0; i < 26; i++) {
    const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: puffTex, transparent: true, depthWrite: false, opacity: 0, blending: THREE.AdditiveBlending }));
    s.userData.t = i / 26; boiler.add(s); puffs.push(s);
  }
  const chTop = new THREE.Vector3(chX, CY + R + 2.2, chZ);

  // ---------- lights ----------
  const key = new THREE.DirectionalLight(0xffffff, 2.2); key.position.set(-4, 7, 6); scene.add(key);
  const rim = new THREE.DirectionalLight(0xbcd4ff, 1.6); rim.position.set(6, 3, -6); scene.add(rim);
  scene.add(new THREE.AmbientLight(0xffffff, 0.15));

  // centre the model
  boiler.position.set(-0.25, -1.55, 0);

  // ---------- interaction ----------
  let narrow = 0, yaw = -0.5, target = -0.5, drag = null, scrollK = 0, intro = RM ? 1 : 0, visible = true, t0 = performance.now();
  canvas.addEventListener('pointerdown', e => { drag = { x: e.clientX, y: target }; canvas.setPointerCapture(e.pointerId); canvas.classList.add('grab'); });
  canvas.addEventListener('pointermove', e => { if (drag) target = drag.y + (e.clientX - drag.x) * 0.008; });
  const end = () => { drag = null; canvas.classList.remove('grab'); };
  canvas.addEventListener('pointerup', end); canvas.addEventListener('pointercancel', end);

  const resize = () => {
    const w = canvas.clientWidth, h = canvas.clientHeight; if (!w || !h) return;
    renderer.setSize(w, h, false); narrow = w < 560 ? 2.6 : 0; camera.aspect = w / h; camera.updateProjectionMatrix();
  };
  new ResizeObserver(resize).observe(canvas);
  new IntersectionObserver(es => { visible = es[0].isIntersecting; if (visible) loop(); }, { rootMargin: '100px' }).observe(stage);

  let raf = 0, last = performance.now();
  function frame(now) {
    raf = 0;
    const dt = Math.min(0.05, (now - last) / 1000); last = now;
    const t = (now - t0) / 1000;
    if (intro < 1) intro = Math.min(1, intro + dt / 2.4);
    const ease = 1 - Math.pow(1 - intro, 3);
    if (!drag && !RM) target += dt * 0.12; // slow turntable
    yaw += (target - yaw) * Math.min(1, dt * 4);
    boiler.rotation.y = yaw + scrollK * 0.9 - (1 - ease) * 0.9;
    // camera: dolly in on load, rise slightly on scroll
    const dist = 13.8 + narrow + (1 - ease) * 6;
    camera.position.set(0, 3.2 + scrollK * 2.2, dist);
    camera.lookAt(0, 0.75 - scrollK * 0.3, 0);
    renderer.toneMappingExposure = 0.25 + ease * 0.8;
    // gauge needle and lights
    needle.rotation.z = -0.8 - ease * 1.4 + Math.sin(t * 1.3) * 0.04;
    M.ledR.emissiveIntensity = (Math.sin(t * 3) > 0.6) ? 2 : 0;
    M.ledG.emissiveIntensity = 1.6 + Math.sin(t * 2) * 0.4;
    // steam
    if (!RM) puffs.forEach(p => {
      p.userData.t = (p.userData.t + dt * 0.18) % 1; const k = p.userData.t;
      p.position.set(chTop.x + Math.sin(k * 6 + p.id) * 0.15 + k * 0.6, chTop.y + k * 1.7, chTop.z + Math.cos(k * 5 + p.id) * 0.1);
      const s = 0.3 + k * 1.2; p.scale.set(s, s, s);
      p.material.opacity = Math.sin(Math.PI * k) * 0.35 * ease;
    });
    renderer.render(scene, camera);
    if (visible && !RM) loop();
  }
  function loop() { if (!raf) raf = requestAnimationFrame(frame); }
  loop();

  return {
    canvas,
    setScroll(k) { scrollK = k; if (RM) loop(); },
  };
}
