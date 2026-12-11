import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';

const W = 1080, H = 1920, FOV = 35, Z0 = 30.5, SLAB_Y = 3.2;
const T_LOGO = 1.7, T_HOOK = 3.0, T_START = 4.7, T_DREAM = 3.6, T_RET = 1.2, T_CYCLE = 4.8, T_END_START = 51.5;
const tanH = Math.tan(FOV * Math.PI / 360);
const visH = d => 2 * d * tanH;
const ease = t => { t = Math.max(0, Math.min(1, t)); return t * t * (3 - 2 * t); };
const backOut = t => { t = Math.max(0, Math.min(1, t)) - 1; const c = 1.70158; return 1 + (c + 1) * t ** 3 + c * t ** 2; };
const rgb = c => new THREE.Color(c[0] / 255, c[1] / 255, c[2] / 255);

// deterministic random
function rng(seed) { let s = seed >>> 0 || 1; return () => (s = (s * 1664525 + 1013904223) >>> 0) / 4294967296; }

const renderer = new THREE.WebGLRenderer({ canvas: document.getElementById('c'), antialias: true, preserveDrawingBuffer: true });
renderer.setPixelRatio(1); renderer.setSize(W, H, false);
renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 0.95;
const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(FOV, W / H, 0.1, 600);
scene.add(camera);

// ---------- textures
function glowTex(inner = 'rgba(255,255,255,1)', outer = 'rgba(255,255,255,0)') {
  const c = document.createElement('canvas'); c.width = c.height = 256;
  const x = c.getContext('2d'); const g = x.createRadialGradient(128, 128, 0, 128, 128, 128);
  g.addColorStop(0, inner); g.addColorStop(1, outer); x.fillStyle = g; x.fillRect(0, 0, 256, 256);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
}
function raysTex() {
  const c = document.createElement('canvas'); c.width = c.height = 512; const x = c.getContext('2d');
  x.translate(256, 256);
  for (let k = 0; k < 14; k++) { x.beginPath(); x.moveTo(0, 0); x.arc(0, 0, 256, k * 2 * Math.PI / 14, k * 2 * Math.PI / 14 + Math.PI / 14); x.closePath(); x.fillStyle = 'rgba(255,255,255,.5)'; x.fill(); }
  const m = x.createRadialGradient(0, 0, 0, 0, 0, 256); m.addColorStop(0, 'rgba(0,0,0,1)'); m.addColorStop(1, 'rgba(0,0,0,0)');
  x.globalCompositeOperation = 'destination-in'; x.fillStyle = m; x.fillRect(-256, -256, 512, 512);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
}
const GLOW = glowTex(), RAYS = raysTex();
const GLOW_GOLD = glowTex('rgba(255,226,150,1)', 'rgba(255,226,150,0)');

function skyTex(th) {
  const c = document.createElement('canvas'); c.width = 64; c.height = 512; const x = c.getContext('2d');
  const g = x.createLinearGradient(0, 0, 0, 512);
  g.addColorStop(0, `rgb(${th.top})`); g.addColorStop(1, `rgb(${th.bot})`); x.fillStyle = g; x.fillRect(0, 0, 64, 512);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
}

// ---------- dream worlds
const worlds = [];
function buildWorld(sc, k) {
  const th = sc, g = new THREE.Group(); g.visible = false; scene.add(g);
  const r = rng(k * 77 + 5);
  // sky
  const sky = new THREE.Mesh(new THREE.PlaneGeometry(260, 420), new THREE.MeshBasicMaterial({ map: skyTex(th), fog: false, toneMapped: false }));
  sky.position.set(0, 0, -130); g.add(sky);
  const sd = Z0 + 130, sH = visH(sd);
  const sun = new THREE.Sprite(new THREE.SpriteMaterial({ map: GLOW, color: rgb(th.glow), blending: THREE.AdditiveBlending, transparent: true, opacity: th.glow[3] * 0.55, depthWrite: false, fog: false, toneMapped: false }));
  sun.scale.set(sH * 1.1, sH * 1.1, 1); sun.position.set((th.gpos[0] - 0.5) * sH * 0.5625, (0.5 - th.gpos[1]) * sH, -128); g.add(sun);
  // hills (depth ribbons)
  th.hills.forEach((h, i) => {
    const z = -8 - i * 26 - 4, d = Z0 - z, vh = visH(d), vw = vh * 0.5625;
    const y0 = (0.5 - h[0]) * vh, amp = h[1] / 1920 * vh * 1.6;
    const sh = new THREE.Shape(); const f1 = 0.7 / vw * (1 + r()), f2 = 2.2 / vw * (1 + r()), p1 = r() * 6, p2 = r() * 6;
    const N = 60, xs = -vw * 1.1, xe = vw * 1.1; sh.moveTo(xs, y0 - vh);
    for (let j = 0; j <= N; j++) { const x = xs + (xe - xs) * j / N; sh.lineTo(x, y0 + amp * Math.sin(x * f1 * 6.28 + p1) + amp * 0.35 * Math.sin(x * f2 * 6.28 + p2)); }
    sh.lineTo(xe, y0 - vh); sh.closePath();
    const m = new THREE.Mesh(new THREE.ShapeGeometry(sh), new THREE.MeshBasicMaterial({ color: rgb(h[2]), toneMapped: false }));
    m.position.z = z; g.add(m);
  });
  // particles
  const parts = [];
  const mats = {};
  const geoms = {
    dot: new THREE.SphereGeometry(0.5, 12, 8), petal: new THREE.SphereGeometry(0.5, 14, 10), fruit: new THREE.SphereGeometry(0.5, 20, 14),
    stick: new THREE.CylinderGeometry(0.5, 0.5, 1, 10), strand: new THREE.CylinderGeometry(0.5, 0.5, 1, 6), ring: new THREE.CylinderGeometry(0.5, 0.5, 0.12, 28),
  };
  for (const [kind, col, n, smin, smax] of th.parts) {
    for (let i = 0; i < n; i++) {
      let mesh;
      const size = (smin + r() * (smax - smin)) * 0.0104;
      const c = new THREE.Color(col[0] / 255, col[1] / 255, col[2] / 255);
      if (kind === 'smoke') {
        mesh = new THREE.Sprite(new THREE.SpriteMaterial({ map: GLOW, color: c, transparent: true, opacity: 0.16, depthWrite: false }));
        mesh.scale.set(size * 2.4, size * 2.4, 1);
      } else if (kind === 'dot') {
        mesh = new THREE.Mesh(geoms.dot, new THREE.MeshBasicMaterial({ color: c }));
        mesh.scale.setScalar(size * 0.6);
      } else {
        const mat = new THREE.MeshStandardMaterial({ color: c, roughness: kind === 'fruit' ? 0.3 : 0.55, metalness: kind === 'fruit' ? 0.1 : 0, emissive: c, emissiveIntensity: kind === 'petal' ? 0.25 : 0.12, side: THREE.DoubleSide });
        mesh = new THREE.Mesh(geoms[kind], mat);
        if (kind === 'petal') mesh.scale.set(size * 0.8, size * 0.12, size * 1.5);
        else if (kind === 'stick') mesh.scale.set(size * 0.14, size * 1.3, size * 0.14);
        else if (kind === 'strand') mesh.scale.set(size * 0.05, size * 1.2, size * 0.05);
        else if (kind === 'ring') mesh.scale.set(size, size, size);
        else mesh.scale.setScalar(size);
      }
      parts.push({ mesh, kind, x0: (r() - 0.5) * 34, y0: r() * 44, z: -42 + r() * 62, vy: (1.1 + r() * 2.8) * (kind === 'smoke' ? 0.4 : 1), sway: 0.3 + r() * 1.4, sf: 0.4 + r() * 1.2, ph: r() * 6.28, spin: new THREE.Vector3((r() - .5) * 3, (r() - .5) * 3, (r() - .5) * 3) });
      g.add(mesh);
    }
  }
  const fogC = rgb(th.bot).lerp(rgb(th.top), 0.35);
  return { g, parts, fog: new THREE.Fog(fogC, 55, 190), th };
}

// ---------- corridor (boutique)
const corridor = new THREE.Group(); corridor.visible = false; scene.add(corridor);
const cLights = new THREE.Group(); corridor.add(cLights);
(function buildCorridor() {
  const profile = (pts) => new THREE.LatheGeometry(pts.map(p => new THREE.Vector2(p[0], p[1])), 24);
  const colored = (geo, c) => { const n = geo.attributes.position.count, a = new Float32Array(n * 3); for (let i = 0; i < n; i++) { a[i * 3] = c[0]; a[i * 3 + 1] = c[1]; a[i * 3 + 2] = c[2]; } geo.setAttribute('color', new THREE.BufferAttribute(a, 3)); return geo; };
  const gold = [1.0, 0.78, 0.35], glass = [1, 1, 1];
  const mk = (body, cap, capY, h) => { const b = colored(body.toNonIndexed(), glass), cp = cap.toNonIndexed(); cp.translate(0, capY + h / 2, 0); return mergeGeometries([b, colored(cp, gold)]); };
  const geos = [
    mk(profile([[0, 0], [0.5, 0], [0.56, 0.1], [0.56, 1.6], [0.36, 1.9], [0.18, 2.0], [0.18, 2.3]]), new THREE.CylinderGeometry(0.24, 0.24, 0.5, 16), 2.3, 0.5),
    mk(profile([[0, 0], [0.46, 0], [0.46, 2.2], [0.3, 2.4], [0.15, 2.5]]), new THREE.CylinderGeometry(0.27, 0.27, 0.6, 16), 2.5, 0.6),
    mk(profile([[0, 0], [0.35, 0.02], [0.72, 0.3], [0.85, 0.8], [0.72, 1.4], [0.35, 1.7], [0.2, 1.85], [0.2, 2.1]]), new THREE.CylinderGeometry(0.26, 0.2, 0.5, 16), 2.1, 0.5),
    mk(profile([[0, 0], [0.34, 0], [0.38, 0.1], [0.38, 2.7], [0.2, 2.9], [0.16, 3.0], [0.16, 3.2]]), new THREE.CylinderGeometry(0.2, 0.2, 0.5, 16), 3.2, 0.5),
    mk(new RoundedBoxGeometry(1.1, 2.2, 0.7, 3, 0.14).translate(0, 1.1, 0), new THREE.BoxGeometry(0.5, 0.45, 0.4), 2.2, 0.45),
  ];
  const mat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.22, metalness: 0.25, emissive: new THREE.Color(0.28, 0.17, 0.06), emissiveIntensity: 0.45 });
  const palette = [0xffd89a, 0xf0b866, 0xe8c8a0, 0xc9a66b, 0xf6e2c0, 0xd98c5f, 0x9fc5c0, 0xf3b6b0].map(c => new THREE.Color(c));
  const rows = [-5.4, -1.8, 1.8, 5.4, 9.0], r = rng(11);
  const per = geos.map(() => []);
  for (const side of [-1, 1]) for (const y of rows) for (let z = 12; z > -130; z -= 1.75) {
    if (r() < 0.12) continue; per[Math.floor(r() * 5)].push({ x: side * (7.4 + (r() - .5) * 0.4), y: y + 0.08, z: z + (r() - .5) * 0.3, s: 0.85 + r() * 0.35, ry: r() * 6.28, c: palette[Math.floor(r() * palette.length)] });
  }
  geos.forEach((geo, gi) => {
    const im = new THREE.InstancedMesh(geo, mat, per[gi].length); const m = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler();
    per[gi].forEach((p, i) => { e.set(0, p.ry, 0); q.setFromEuler(e); m.compose(new THREE.Vector3(p.x, p.y, p.z), q, new THREE.Vector3(p.s, p.s, p.s)); im.setMatrixAt(i, m); im.setColorAt(i, p.c); });
    corridor.add(im);
  });
  const shelfMat = new THREE.MeshStandardMaterial({ color: 0xd9a84e, roughness: 0.25, metalness: 0.8, emissive: 0x3a2508, emissiveIntensity: 0.4 });
  for (const side of [-1, 1]) {
    for (const y of rows) { const b = new THREE.Mesh(new THREE.BoxGeometry(2.4, 0.16, 150), shelfMat); b.position.set(side * 7.5, y - 0.1, -60); corridor.add(b); }
    for (let z = 14; z > -130; z -= 12) { const p = new THREE.Mesh(new THREE.BoxGeometry(0.3, 26, 0.3), shelfMat); p.position.set(side * 6.4, 2, z); corridor.add(p); }
    const wall = new THREE.Mesh(new THREE.PlaneGeometry(150, 30), new THREE.MeshStandardMaterial({ color: 0x4a3418, roughness: 0.8, emissive: 0x2b1a08, emissiveIntensity: 1.0 }));
    wall.rotation.y = -side * Math.PI / 2; wall.position.set(side * 9.1, 2, -60); corridor.add(wall);
  }
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(40, 160), new THREE.MeshStandardMaterial({ color: 0x4a3622, roughness: 0.18, metalness: 0.5 }));
  floor.rotation.x = -Math.PI / 2; floor.position.set(0, -8, -60); corridor.add(floor);
  const ceil = new THREE.Mesh(new THREE.PlaneGeometry(40, 160), new THREE.MeshStandardMaterial({ color: 0x2a1c0e, roughness: 0.8 }));
  ceil.rotation.x = Math.PI / 2; ceil.position.set(0, 12.5, -60); corridor.add(ceil);
  for (let z = 10; z > -130; z -= 7) { const s = new THREE.Mesh(new THREE.BoxGeometry(5, 0.1, 1.2), new THREE.MeshBasicMaterial({ color: 0xfff1cc })); s.position.set(0, 12.3, z); corridor.add(s); }
  const back = new THREE.Mesh(new THREE.PlaneGeometry(40, 30), new THREE.MeshBasicMaterial({ color: 0xffe6b0 })); back.position.set(0, 2, -135); corridor.add(back);
  cLights.add(new THREE.AmbientLight(0xffe2b0, 0.8));
  for (const z of [4, -22, -48, -74]) { const p = new THREE.PointLight(0xffd9a0, 1100, 0, 2); p.position.set(0, 9, z); cLights.add(p); }
})();

// ---------- slabs (product photo cards)
const SC = await (await fetch('assets/scenes.json')).json();
function cardTexture(src) {
  return new Promise(res => {
    const im = new Image(); im.onload = () => {
      const c = document.createElement('canvas'); c.width = 560 * 2; c.height = 610 * 2; const x = c.getContext('2d');
      x.fillStyle = '#fff'; x.fillRect(0, 0, c.width, c.height);
      const s = (im.height / im.width > 1.4) ? c.height / im.height : c.width / im.width;
      x.drawImage(im, (c.width - im.width * s) / 2, (c.height - im.height * s) / 2, im.width * s, im.height * s);
      const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; res(t);
    }; im.src = src;
  });
}
const slabs = [];
for (let k = 0; k < SC.length; k++) {
  const tex = await cardTexture(`assets/p${SC[k].idx}.jpg`);
  const g = new THREE.Group(); g.visible = false;
  const photo = new THREE.Mesh(new RoundedBoxGeometry(5.6, 6.1, 0.5, 5, 0.38), new THREE.MeshBasicMaterial({ map: tex, toneMapped: false }));
  const frame = new THREE.Mesh(new RoundedBoxGeometry(5.95, 6.45, 0.34, 5, 0.42), new THREE.MeshStandardMaterial({ color: 0xe0b45a, roughness: 0.22, metalness: 0.95, emissive: 0x4a3008, emissiveIntensity: 0.6 }));
  frame.position.z = -0.2; g.add(frame, photo);
  const glow = new THREE.Sprite(new THREE.SpriteMaterial({ map: GLOW, color: 0xffe6a8, blending: THREE.AdditiveBlending, transparent: true, opacity: 0.38, depthWrite: false, fog: false }));
  glow.scale.set(17, 17, 1); glow.position.z = -1.2; g.add(glow);
  const rays = new THREE.Mesh(new THREE.PlaneGeometry(30, 30), new THREE.MeshBasicMaterial({ map: RAYS, transparent: true, opacity: 0.22, blending: THREE.AdditiveBlending, depthWrite: false, fog: false }));
  rays.position.z = -2.4; g.add(rays);
  const ring = new THREE.Mesh(new THREE.TorusGeometry(4.7, 0.06, 12, 120), new THREE.MeshBasicMaterial({ color: 0xffe08a, fog: false }));
  g.add(ring);
  const orb = []; const orbG = new THREE.Group(); g.add(orbG);
  for (let i = 0; i < 16; i++) { const o = new THREE.Mesh(new THREE.SphereGeometry(0.11 + (i % 3) * 0.04, 10, 8), new THREE.MeshBasicMaterial({ color: 0xffeaa8, fog: false })); orb.push(o); orbG.add(o); }
  g.userData = { photo, frame, glow, rays, ring, orb };
  scene.add(g); slabs.push(g);
}
// spray burst (child of camera)
const spray = new THREE.Group(); camera.add(spray); spray.visible = false;
const sprayP = [];
for (let i = 0; i < 40; i++) { const m = new THREE.Mesh(new THREE.SphereGeometry(0.16, 8, 6), new THREE.MeshBasicMaterial({ color: 0xffe3a0, transparent: true, fog: false })); spray.add(m); sprayP.push({ m, a: i * 2.399, v: 0.6 + (i % 7) * 0.18, e: ((i * 37) % 17 - 8) / 8 }); }

const dreamLights = new THREE.Group(); scene.add(dreamLights);
dreamLights.add(new THREE.AmbientLight(0xffffff, 0.9));
const dir = new THREE.DirectionalLight(0xffe9c8, 1.8); dir.position.set(6, 12, 20); dreamLights.add(dir);
const pl = new THREE.PointLight(0xffe0a0, 500, 0, 2); pl.position.set(0, 5, 12); dreamLights.add(pl);
worlds.push(...SC.map((s, k) => buildWorld(s, k)));

// ---------- DOM
const $ = id => document.getElementById(id);
const titleEl = $('title'), notesEl = $('notes'), hookEl = $('hook'), logoEl = $('logo'), endEl = $('end'), veil = $('veil'), canvasEl = $('c');
const pillSets = SC.map((s) => s.notes.map(n => { const d = document.createElement('div'); d.className = 'pill'; d.innerHTML = `<img src="assets/${n.icon}"><div style="font-size:${n.ar.length > 8 ? 38 : 50}px;${n.ar.length > 8 ? 'top:244px;white-space:nowrap' : ''}">${n.ar}</div>`; d.style.display = 'none'; notesEl.appendChild(d); return d; }));
const lum = c => 0.299 * c[0] + 0.587 * c[1] + 0.114 * c[2];
function setTitle(k) {
  const s = SC[k]; const mid = [0, 1, 2].map(i => s.top[i] * 0.5 + s.bot[i] * 0.5); const dark = lum(mid) < 150;
  titleEl.querySelector('.brand').textContent = s.brand;
  const nm = titleEl.querySelector('.name'); nm.textContent = s.name; nm.style.fontSize = '72px';
  let fs = 72; while (nm.scrollWidth > 940 && fs > 34) { fs -= 2; nm.style.fontSize = fs + 'px'; }
  titleEl.style.color = dark ? '#fff' : '#46341f'; titleEl.style.textShadow = dark ? '0 4px 18px rgba(0,0,0,.55)' : '0 2px 10px rgba(255,255,255,.45)';
}
const glintMask = (el) => { el.style.webkitMaskImage = 'url(assets/logo.png)'; el.style.webkitMaskSize = '100% auto'; el.style.webkitMaskRepeat = 'no-repeat'; };
glintMask($('lg1')); glintMask($('lg2'));
function glint(el, u) { const p = -30 + 160 * u; el.style.background = `linear-gradient(105deg, rgba(255,230,160,0) ${p - 14}%, rgba(255,236,170,.95) ${p}%, rgba(255,230,160,0) ${p + 14}%)`; }

// ---------- camera paths in the corridor (for the returns)
const RET = ['right', 'left', 'front', 'back', 'up', 'down', 'cabinet', 'choose', 'window'];
const FLY = { right: [10, 0, 0], left: [-10, 0, 0], front: [0, 0, -90], back: [0, -1.2, -130], up: [0, 11, 0], down: [0, -15, 0], cabinet: [-7, -7, -20], choose: [0, -13, -15], window: [0, 0, -60] };
const DIR = { right: 1, left: -1, front: 1, back: -1, up: 1, down: -1, cabinet: 1, choose: -1, window: 1 };
function corridorCam(kind, u) { // u 0..1 (eased)
  const L = (a, b, t) => a + (b - a) * t;
  let p = [0, 0, 10], tg = [0, 0, -30];
  switch (kind) {
    case 'right': p = [L(-3, 3, u), 0, 8]; tg = [L(-2, 7, u), 0, -24]; break;
    case 'left': p = [L(3, -3, u), 0, 8]; tg = [L(2, -7, u), 0, -24]; break;
    case 'front': p = [0, 0, L(12, -10, u)]; tg = [0, 0, L(-20, -42, u)]; break;
    case 'back': p = [0, 0, L(-12, 10, u)]; tg = [0, 0, L(-44, -22, u)]; break;
    case 'up': p = [0, L(-5, 6, u), 8]; tg = [0, L(-3, 8, u), -26]; break;
    case 'down': p = [0, L(6, -5, u), 8]; tg = [0, L(8, -3, u), -26]; break;
    case 'cabinet': p = [L(-3, 3, u), L(-3, 3, u), 8]; tg = [L(-6, 6, u), L(-5, 5, u), -22]; break;
    case 'choose': { const a = u < 0.5 ? ease(u / 0.5) : 1 - 0.55 * ease((u - 0.5) / 0.5); p = [L(-3, 3, a), 0, 8]; tg = [L(-2, 7, a), 0, -24]; break; }
    case 'window': { const an = L(-0.5, 0.45, u); p = [Math.sin(an) * 10, 0, -6 + Math.cos(an) * 10]; tg = [0, 0, -6]; break; }
  }
  camera.position.set(...p); camera.lookAt(...tg);
}

// ---------- frame
let lastMode = '';
function show(mode, k) { // visibility of 3D groups
  canvasEl.style.visibility = (mode === 'none') ? 'hidden' : 'visible';
  corridor.visible = mode === 'corridor'; dreamLights.visible = mode === 'dream';
  worlds.forEach((w, i) => w.g.visible = (mode === 'dream' && i === k));
  slabs.forEach((s, i) => s.visible = (mode === 'dream' && i === k) || (mode === 'corridor' && i === k));
  if (mode === 'dream') { scene.background = null; scene.fog = worlds[k].fog; }
  else if (mode === 'corridor') { scene.background = new THREE.Color(0x1d1209); scene.fog = new THREE.Fog(0x1d1209, 25, 140); }
}
function slabAnim(s, t, mode) {
  const u = s.userData; u.ring.rotation.set(1.15, 0.2, t * 0.9);
  u.rays.rotation.z = t * 0.2;
  u.orb.forEach((o, i) => { const a = t * (0.9 + (i % 4) * 0.12) + i * 0.4, r = 5.4 + (i % 3) * 0.9; o.position.set(Math.cos(a) * r, Math.sin(a * 1.3) * 3.6, Math.sin(a) * 1.8); });
}

window.render = (t) => {
  veil.style.opacity = 0; hookEl.style.opacity = 0; logoEl.style.opacity = 0; endEl.style.opacity = 0;
  titleEl.style.opacity = 0; notesEl.style.display = 'none'; spray.visible = false;
  pillSets.forEach(a => a.forEach(p => p.style.display = 'none'));
  const stage = $('stage');
  if (t < T_LOGO) {
    show('none', 0); stage.style.background = '#f4f0e4'; logoEl.style.opacity = ease(t / 0.35); glint($('lg1'), ease((t - 0.3) / 1.2));
    if (t > T_LOGO - 0.25) veil.style.opacity = 0;                                    // keep it clean, cut into the hook
  } else if (t < T_START) {
    const h = t - T_LOGO; show('corridor', 0); slabs.forEach(s => s.visible = false);
    camera.position.set(0, 0, 12 - 7 * (h / T_HOOK)); camera.lookAt(0, 0, -30);
    hookEl.style.opacity = ease(h / 0.25) * (1 - ease((h - 2.75) / 0.25));
    const s = 0.82 + 0.18 * backOut(h / 0.4); hookEl.style.transform = `scale(${s})`;
    hookEl.querySelector('.line').style.width = (600 * ease((h - 0.25) / 0.3)) + 'px';
    hookEl.querySelector('.sub').style.opacity = ease((h - 0.5) / 0.3);
    veil.style.background = '#f4f0e4'; veil.style.opacity = 0.0 + (h < 0.25 ? 1 - ease(h / 0.25) : 0);
    // soft cream veil over the corridor so the title is readable
    canvasEl.style.opacity = 0.35 + 0.65 * ease((h - 2.4) / 0.6);
  } else if (t < T_END_START + 0.0001 || true) {
    canvasEl.style.opacity = 1; veil.style.background = '#fffcf0';
    if (t >= T_END_START) { // end card
      const e = t - T_END_START; show('none', 0); stage.style.background = '#f4f0e4';
      endEl.style.opacity = ease(e / 0.45); glint($('lg2'), ease((e - 0.4) / 1.3));
      return renderOut();
    }
    const rel = t - T_START, k = Math.min(9, Math.floor(rel / T_CYCLE)), lt = rel - k * T_CYCLE;
    if (lt < T_DREAM) {
      show('dream', k); const w = worlds[k]; const s = slabs[k];
      scene.add(s); s.position.set(0, SLAB_Y, 0); s.scale.setScalar(1);
      const first = k === 0; const sc = first ? 0.55 + 0.45 * backOut(lt / 0.6) : 1;
      s.scale.setScalar(sc);
      s.rotation.set(0.05 * Math.sin(lt * 1.1), 0.3 * Math.sin(lt * 1.4) , 0);
      s.position.y = SLAB_Y + 0.12 * Math.sin(lt * 2.2); slabAnim(s, lt, 'dream');
      s.userData.photo.material.opacity = 1;
      // camera drift (zero at lt=0 so the return's landing pose matches)
      camera.position.set(2.2 * Math.sin(lt * 0.5), 0.5 * Math.sin(lt * 0.45), Z0 - 1.6 * (lt / T_DREAM)); camera.lookAt(0, 0, 0);
      w.parts.forEach(p => {
        const y = ((p.y0 - p.vy * lt) % 44 + 44) % 44 - 18;
        p.mesh.position.set(p.x0 + p.sway * Math.sin(p.sf * lt * 2 + p.ph), y, p.z);
        if (p.kind !== 'smoke' && p.kind !== 'dot') p.mesh.rotation.set(p.spin.x * lt + p.ph, p.spin.y * lt, p.spin.z * lt);
      });
      pl.position.set(0, 5, 12);
      // overlay text
      if (lt < 0.01 || lastMode !== 'd' + k) { setTitle(k); lastMode = 'd' + k; }
      titleEl.style.opacity = ease((lt - 0.1) / 0.45); titleEl.style.transform = `translateY(${(1 - ease((lt - 0.1) / 0.45)) * 30}px)`;
      notesEl.style.display = 'block';
      pillSets[k].forEach((p, i) => { const q = (lt - (0.7 + i * 0.55)) / 0.5; if (q <= 0) return; p.style.display = 'block'; const sc2 = Math.max(0.05, backOut(q)); p.style.left = (60 + i * 330) + 'px'; p.style.transform = `scale(${sc2})`; p.style.opacity = Math.min(1, q * 3); });
      if (k > 0) veil.style.opacity = 1 - ease(lt / 0.25);
      if (k === 0) veil.style.opacity = 1 - ease(lt / 0.2) ;
      if (k === 9 && lt > 3.15) { veil.style.opacity = ease((lt - 3.15) / 0.45); }
    } else {
      const rt = (lt - T_DREAM) / T_RET, kn = k + 1, kind = RET[k]; show('corridor', kn);
      const s = slabs[kn]; camera.add(s);
      const u = ease(rt / 0.8); corridorCam(kind, u);
      const e = ease((rt - 0.12) / 0.68), f = FLY[kind];
      s.position.set(f[0] * (1 - e), SLAB_Y + f[1] * (1 - e), -Z0 + f[2] * (1 - e));
      s.rotation.set(0.05 * Math.sin(0), (1 - e) * 1.6 * DIR[kind], 0); s.scale.setScalar(1); slabAnim(s, rt * 1.2, 'ret');
      if (rt > 0.68) { spray.visible = true; const sp = (rt - 0.68) / 0.32; sprayP.forEach(q => { const r = 2.5 + 12 * ease(sp) * q.v; q.m.position.set(Math.cos(q.a) * r, SLAB_Y + 1.5 + Math.sin(q.a) * r * 0.9 + q.e, -Z0 + 1); q.m.material.opacity = 1 - sp; q.m.scale.setScalar(1 - 0.6 * sp); }); }
      veil.style.opacity = ease((rt - 0.82) / 0.18);
    }
  }
  return renderOut();
};
function renderOut() {
  renderer.render(scene, camera);
  return 'ok';
}
window.ready = true;
