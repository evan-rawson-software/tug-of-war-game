// Tug of War: the 3D scenes for the menus and run screens (title, run map, war table, build board, battle report,
// rewards, market, event, forge, run end). Merged from the 3D screens concept, driven by the real game data.
// One three.js renderer moves between the screens' stage boxes (.s3host). The HTML screens stay underneath:
// when 3D can't start, or a scene fails, the stage box stays hidden and the screen works as before.
// The game calls window.S3.show(host, scene, data, onPick) (set up in index.html); this module does the drawing.
import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { buildingModel, modelPending, shapeTiles, tileRects, edgeBars, teamColors, warbandTower } from './buildings3d.js';

const DATA = window.DATA, CFG = DATA.CFG, FACTIONS = DATA.FACTIONS, ELEMENTS = DATA.ELEMENTS;
const DEF = Object.fromEntries(DATA.BUILDINGS.map(b => [b.id, b]));
const FCOL = { Humans: '#3F6FB5', Dwarves: '#A8742A', Elves: '#2E8B57', Orcs: '#8A4B2A', Undead: '#6B5B95', Demons: '#A12F3B' };
const ECOL = { Fire: '#F28A3C', Frost: '#9FD8F5', Storm: '#D9C8FF', Earth: '#C9A66B', Shadow: '#B9A4E6', Light: '#F2E3A0' };
const RCOL = { Bronze: '#c0804a', Silver: '#c9cdd6', Gold: '#e8b84f' };
const TEAM = [{ main: '#3d6fd6', trim: '#263f7d', glow: '#8fd0ff' }, { main: '#cc4538', trim: '#7c2a22', glow: '#ffb27a' }];
// team colours follow Settings > Accessibility (colourblind-safe: blue against orange); scenes drawn after a change use the new ones
const syncTeam = () => { teamColors().forEach((c, i) => { TEAM[i].main = c.main; TEAM[i].trim = c.trim; }); };
syncTeam(); addEventListener('access-change', syncTeam);
// Calm effects (Settings) stills moving parts the same way the system's reduced-motion setting does
const calm = () => still.matches || !!(window.GameAccess && window.GameAccess.calm);
const P = { steel: '#b9c1c9', gold: '#e3b24f', wood: '#a5713f', woodD: '#6a4428', stone: '#bdb09a', stoneD: '#8f8372', dark: '#4a4350', ink: '#231c26', grass: '#7db24b', dirt: '#c99a63', dirtD: '#a57b4c',
  leaf: '#4f9a45', leaf2: '#72b14c', bark: '#6e4a2e', rock: '#9b968d', cream: '#f1e6cf', hay: '#d8b85a', smoke: '#e2ddd3', bone: '#e6dcc4', red: '#b23a2e', cloth: '#7a2f3a', moss: '#5f8a3c' };
const WALL = { Humans: ['#ece0c4', 'cloth'], Dwarves: ['#a79c8c', 'stone'], Elves: ['#d6c497', 'wood'], Orcs: ['#9a6b45', 'wood'], Undead: ['#77727e', 'stone'], Demons: ['#4a2a30', 'stone'] };
// glyphs: one stroked path per faction and element, painted on banner cloth and runestones
const GLY = { Humans: 'M12 3v18M6 9h12M8 20h8', Dwarves: 'M5 5h11v5H5zM10.5 10v11', Elves: 'M12 3C5 9 6 16 12 21C18 16 19 9 12 3M12 7v13', Orcs: 'M7 4c-3 6-1 12 4 15M17 4c3 6 1 12-4 15',
  Undead: 'M6 11a6 6 0 1 1 12 0v4H6zM9 15v4M12 15v4M15 15v4M9.5 10h.1M14.5 10h.1', Demons: 'M5 3c0 6 3 8 7 8s7-2 7-8M7 21l5-8 5 8',
  Fire: 'M12 3c4 5 6 8 6 11a6 6 0 0 1-12 0c0-3 2-4 3-6c1 2 1 3 3 4c0-3-1-6 0-9', Frost: 'M12 3v18M4 7.5l16 9M4 16.5l16-9', Storm: 'M14 2L6 13h6l-2 9 8-12h-6z',
  Earth: 'M3 20L10 8l4 6 2-3 5 9z', Shadow: 'M15 3a9 9 0 1 0 6 13A7 7 0 0 1 15 3', Light: 'M12 8a4 4 0 1 1 0 8a4 4 0 1 1 0-8M12 2v3M12 19v3M2 12h3M19 12h3M5 5l2 2M17 17l2 2M5 19l2-2M17 7l2-2' };
const tagCol = t => FCOL[t] || ECOL[t] || '#c9a0ff';
const fmt = n => Math.round(n).toLocaleString('en-US');
const still = matchMedia('(prefers-reduced-motion: reduce)');
const paint = (hex, k, n, edge) => window.paintCanvas ? window.paintCanvas(hex, k, n, edge) : (() => { const c = document.createElement('canvas'); c.width = c.height = 4; const x = c.getContext('2d'); x.fillStyle = hex; x.fillRect(0, 0, 4, 4); return c; })();

// ---------- painted materials ----------
const texCache = new Map();
function ptex(hex, k, rx = 1, ry = 1) {
  const key = hex + k + rx + 'x' + ry; if (texCache.has(key)) return texCache.get(key);
  const t = new THREE.CanvasTexture(paint(hex, k, 128, !(rx > 1 || ry > 1))); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4;
  if (rx > 1 || ry > 1) { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(rx, ry); }
  t.userData.keep = 1; texCache.set(key, t); return t;
}
// a baked ambient-occlusion darkening toward the ground, so small models read as solid
function ao(m, min = .6, h = .9) {
  m.onBeforeCompile = sh => {
    sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nvarying float vAOy;').replace('#include <project_vertex>', '#include <project_vertex>\n\tvAOy=transformed.y;');
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nvarying float vAOy;').replace('#include <opaque_fragment>', `outgoingLight*=mix(${min.toFixed(2)},1.0,smoothstep(0.0,${h.toFixed(2)},vAOy));\n#include <opaque_fragment>`);
  };
  m.customProgramCacheKey = () => 'ao' + min + h; return m;
}
const matCache = new Map();
function mat(hex, k = 'cloth') { const key = hex + k; let m = matCache.get(key); if (!m) { m = ao(new THREE.MeshLambertMaterial({ map: ptex(hex, k) })); m.userData.keep = 1; matCache.set(key, m); } return m; }
const groundMat = (hex, k, rx, ry) => new THREE.MeshLambertMaterial({ map: ptex(hex, k, rx, ry) });
const glowCache = new Map();
function glow(hex, shared = true, opacity = 1) {
  if (shared && glowCache.has(hex + opacity)) return glowCache.get(hex + opacity);
  const m = new THREE.MeshBasicMaterial({ color: hex, transparent: opacity < 1, opacity, depthWrite: opacity >= 1, toneMapped: false });
  if (shared) { m.userData.keep = 1; glowCache.set(hex + opacity, m); } return m;
}
const M = (g, m, x = 0, y = 0, z = 0) => { const o = new THREE.Mesh(g, m); o.position.set(x, y, z); return o; };
function gableGeo(w, h, d) { const s = new THREE.Shape(); s.moveTo(-w / 2, 0); s.lineTo(w / 2, 0); s.lineTo(0, h); s.closePath(); const g = new THREE.ExtrudeGeometry(s, { depth: d, bevelEnabled: false }); g.translate(0, 0, -d / 2); g.scale(1, 1, 1); return g; }
function latheGeo(pts, seg = 12) { return new THREE.LatheGeometry(pts.map(([r, y]) => new THREE.Vector2(r, y)), seg); }
const K = {
  box: (w, h, d, hex, k, x, y, z) => M(new THREE.BoxGeometry(w, h, d), mat(hex, k), x, y, z),
  rbox: (w, h, d, hex, k, x, y, z, r = .06) => { const rr = Math.min(r, Math.min(w, h, d) / 2 - .004); return M(rr > .02 ? new RoundedBoxGeometry(w, h, d, 1, rr) : new THREE.BoxGeometry(w, h, d), mat(hex, k), x, y, z); },
  ball: (r, hex, k, x, y, z, ws = 10, hs = 7) => M(new THREE.SphereGeometry(r, ws, hs), mat(hex, k), x, y, z),
  cyl: (rt, rb, h, hex, k, x, y, z, seg = 12) => M(new THREE.CylinderGeometry(rt, rb, h, seg), mat(hex, k), x, y, z),
  cone: (r, h, hex, k, x, y, z, seg = 10) => M(new THREE.ConeGeometry(r, h, seg), mat(hex, k), x, y, z),
  cap: (r, l, hex, k, x, y, z) => M(new THREE.CapsuleGeometry(r, l, 2, 8), mat(hex, k), x, y, z),
  torus: (r, t, m, x, y, z) => { const o = M(new THREE.TorusGeometry(r, t, 6, 24), m, x, y, z); o.rotation.x = Math.PI / 2; return o; },
  gem: (r, m, x, y, z) => M(new THREE.OctahedronGeometry(r), m, x, y, z),
  gable: (w, h, d, hex, k, x, y, z) => M(gableGeo(w, h, d), mat(hex, k), x, y, z),
  lathe: (pts, hex, k, x, y, z, seg) => M(latheGeo(pts, seg), mat(hex, k), x, y, z),
};
const grp = (x = 0, y = 0, z = 0) => { const g = new THREE.Group(); g.position.set(x, y, z); return g; };
// a moving part: name of an entry in ANIM, run every frame (kept as a string so cloned models keep it)
const dyn = (o, anim, base) => { o.userData.dyn = true; if (anim) { o.userData.anim = anim; o.userData.y0 = base != null ? base : o.position.y; } return o; };
// merge every static mesh of a group into one mesh per material, to keep draw calls low on phones
function bake(g) {
  g.updateMatrixWorld(true);
  const inv = g.matrixWorld.clone().invert(), by = new Map(), rm = [];
  g.traverse(o => {
    if (!o.isMesh) return;
    for (let p = o; p && p !== g; p = p.parent) if (p.userData.dyn) return;
    let geo = o.geometry.clone().applyMatrix4(new THREE.Matrix4().multiplyMatrices(inv, o.matrixWorld)); if (geo.index) geo = geo.toNonIndexed();
    for (const a of Object.keys(geo.attributes)) if (!['position', 'normal', 'uv'].includes(a)) geo.deleteAttribute(a);
    if (!geo.attributes.uv) geo.setAttribute('uv', new THREE.BufferAttribute(new Float32Array(geo.attributes.position.count * 2), 2));
    if (!by.has(o.material)) by.set(o.material, []); by.get(o.material).push(geo); rm.push(o);
  });
  for (const o of rm) { o.parent.remove(o); o.geometry.dispose(); }
  for (const [m, gs] of by) { const me = new THREE.Mesh(mergeGeometries(gs), m); gs.forEach(x => x.dispose()); if (m.transparent) me.renderOrder = 2; g.add(me); }
  return g;
}
// soft round shadow under a model
const blobTex = (() => { const c = document.createElement('canvas'); c.width = c.height = 64; const x = c.getContext('2d'), gr = x.createRadialGradient(32, 32, 0, 32, 32, 32);
  gr.addColorStop(0, 'rgba(30,20,25,.6)'); gr.addColorStop(.5, 'rgba(30,20,25,.3)'); gr.addColorStop(1, 'rgba(30,20,25,0)'); x.fillStyle = gr; x.fillRect(0, 0, 64, 64); return new THREE.CanvasTexture(c); })();
const blobMat = new THREE.MeshBasicMaterial({ map: blobTex, transparent: true, depthWrite: false }); blobMat.userData.keep = 1;
const blob = (r, x = 0, z = 0, y = .02) => { const m = M(new THREE.PlaneGeometry(2 * r, 2 * r), blobMat, x, y, z); m.rotation.x = -Math.PI / 2; m.userData.dyn = true; m.renderOrder = 1; return m; };
function plane(w, d, m, y = 0, x = 0, z = 0) { const p = M(new THREE.PlaneGeometry(w, d), m, x, y, z); p.rotation.x = -Math.PI / 2; return p; }
// text on a painted plaque, as a sprite that always faces the camera
function label(text, o = {}) {
  const c = document.createElement('canvas'), x = c.getContext('2d'), fs = o.fs || 44, font = `700 ${fs}px Cinzel, Georgia, serif`; x.font = font;
  const w = Math.ceil(x.measureText(text).width) + (o.bg === false ? 16 : 44), h = fs + 26; c.width = w; c.height = h; x.font = font;
  if (o.bg !== false) { x.fillStyle = o.bg || '#3b2a1f'; x.strokeStyle = o.edge || '#c9932f'; x.lineWidth = 5; x.beginPath(); if (x.roundRect) x.roundRect(3, 3, w - 6, h - 6, 12); else x.rect(3, 3, w - 6, h - 6); x.fill(); x.stroke(); }
  x.fillStyle = o.color || '#f8dc93'; x.textAlign = 'center'; x.textBaseline = 'middle'; if (o.bg === false) { x.shadowColor = '#000'; x.shadowBlur = 8; } x.fillText(text, w / 2, h / 2 + 2);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace;
  const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: t, depthTest: o.depth !== false, toneMapped: false }));
  const H = o.h || .45; s.scale.set(H * w / h, H, 1); s.userData.dyn = true; s.renderOrder = 5; return s;
}
// banner cloth with a crest
const bannerCache = new Map();
function bannerMat(hex, glyph, stroke = '#fff') {
  const key = hex + glyph + stroke; if (bannerCache.has(key)) return bannerCache.get(key);
  const c = paint(hex, 'cloth', 128), x = c.getContext('2d');
  if (GLY[glyph]) { x.save(); x.translate(28, 34); x.scale(3, 3); x.strokeStyle = stroke; x.lineWidth = 2.4; x.lineCap = x.lineJoin = 'round'; x.stroke(new Path2D(GLY[glyph])); x.restore(); }
  x.fillStyle = '#e3b24f'; x.fillRect(0, 0, 128, 8);
  for (let i = 0; i < 4; i++) { x.beginPath(); x.moveTo(i * 32, 128); x.lineTo(i * 32 + 16, 108); x.lineTo(i * 32 + 32, 128); x.fillStyle = '#000'; x.globalCompositeOperation = 'destination-out'; x.fill(); x.globalCompositeOperation = 'source-over'; }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace;
  const m = new THREE.MeshLambertMaterial({ map: t, side: THREE.DoubleSide, transparent: true, alphaTest: .5 }); m.userData.keep = 1; bannerCache.set(key, m); return m;
}
function banner(hex, glyph, h = 1.8, w = .7, stroke) {
  const g = grp(); g.add(K.cyl(.035, .045, h + .2, P.woodD, 'wood', 0, (h + .2) / 2, 0, 6), K.ball(.07, P.gold, 'metal', 0, h + .24, 0));
  const f = dyn(grp(0, h - .05, 0), 'flag'); const cl = M(new THREE.PlaneGeometry(w, w * 1.25, 4, 1), bannerMat(hex, glyph, stroke), w / 2 + .03, -w * .62, 0);
  const bar = K.cyl(.02, .02, w + .1, P.woodD, 'wood', w / 2, 0, 0, 5); bar.rotation.z = Math.PI / 2; f.add(cl, bar); g.add(f); return g;
}

// ---------- props ----------
function tower(team, s = 1) {
  const T = TEAM[team], g = grp();
  // Warband art: the Blender tower (when loaded), scaled so its crystal cradle sits where this one's crystal does
  const WT = warbandTower(team);
  if (WT) { const k = 7.6 / WT.crystal; WT.g.scale.setScalar(k); g.add(WT.g); const cr = dyn(K.gem(.42, glow(T.glow), 0, 7.6, 0), 'spinBob'); cr.scale.y = 1.5; g.add(cr); g.scale.setScalar(s); return g; }
  g.add(K.cyl(1.75, 1.95, 1.0, P.stone, 'stone', 0, .5, 0, 16), K.cyl(1.25, 1.45, 3.4, P.stone, 'stone', 0, 2.7, 0, 16), K.cyl(1.5, 1.5, .28, T.trim, 'wood', 0, 1.2, 0, 16), K.cyl(1.62, 1.38, .6, P.stone, 'stone', 0, 4.6, 0, 16));
  for (let i = 0; i < 8; i++) { const a = i / 8 * Math.PI * 2 + .2, c = K.rbox(.46, .5, .42, P.stone, 'stone', Math.sin(a) * 1.42, 5.15, Math.cos(a) * 1.42, .05); c.rotation.y = a; g.add(c); }
  g.add(K.cone(1.15, 1.9, T.main, 'roof', 0, 5.95, 0, 12), K.ball(.14, P.gold, 'metal', 0, 6.95, 0), K.rbox(.78, 1.2, .14, P.woodD, 'wood', 0, .62, 1.9, .04), K.rbox(.7, 1.3, .06, T.main, 'cloth', 0, 2.45, 1.41, .02));
  const cr = dyn(K.gem(.42, glow(T.glow), 0, 7.6, 0), 'spinBob'); cr.scale.y = 1.5; g.add(cr);
  bake(g); g.scale.setScalar(s); return g;
}
function tree(s = 1) { const g = grp(); g.add(K.cyl(.15, .22, 1, P.bark, 'wood', 0, .5, 0, 7), K.cone(1.0, 1.6, P.leaf, 'leaf', 0, 1.5, 0, 8), K.cone(.75, 1.3, P.leaf2, 'leaf', 0, 2.3, 0, 8)); g.scale.setScalar(s); return g; }
function rock(s = 1, hex = P.rock, r = Math.random) { const m = M(new THREE.DodecahedronGeometry(.4), mat(hex, 'stone')); m.scale.set(s * (.7 + r() * .6), s * (.5 + r() * .4), s * (.7 + r() * .6)); m.rotation.y = r() * 6; m.position.y = .1 * s; return m; }
function tent(hex, s = 1) { const g = grp(); const c = K.cone(.8, 1.1, hex, 'cloth', 0, .55, 0, 4); c.rotation.y = Math.PI / 4; g.add(c, K.box(.3, .5, .05, P.ink, 'wood', 0, .25, .55), K.cyl(.025, .025, 1.4, P.woodD, 'wood', 0, .8, 0, 5)); g.scale.setScalar(s); return g; }
function flame(s = 1) { const f = dyn(grp(), 'flame'); f.add(M(new THREE.ConeGeometry(.2 * s, .55 * s, 7), glow('#ffb347'), 0, .32 * s, 0), M(new THREE.ConeGeometry(.11 * s, .35 * s, 6), glow('#fff1a8'), 0, .25 * s, .03 * s)); return f; }
function fire() { const g = grp(); for (let i = 0; i < 6; i++) { const a = i / 6 * Math.PI * 2, l = K.cap(.05, .4, P.bark, 'wood', Math.cos(a) * .18, .08, Math.sin(a) * .18); l.rotation.set(Math.PI / 2, 0, a); g.add(l); } g.add(flame()); return g; }
function crate(s = 1, hex = P.wood) { return K.rbox(.6 * s, .5 * s, .5 * s, hex, 'wood', 0, .25 * s, 0, .04); }
function anvil(s = 1) {
  const g = grp(); g.add(K.rbox(.8, .3, .6, P.stoneD, 'stone', 0, .15, 0, .05), K.rbox(.36, .35, .3, '#55545c', 'metal', 0, .47, 0, .03), K.rbox(1.0, .24, .42, '#6a6a74', 'metal', .05, .76, 0, .04));
  const h = K.cone(.2, .5, '#6a6a74', 'metal', -.68, .78, 0, 6); h.rotation.z = Math.PI / 2; g.add(h); g.scale.setScalar(s); return g;
}
function stall(awning = P.red, s = 1) {
  const g = grp(), W = 3, D = 1.4;
  g.add(K.rbox(W, .7, D * .6, P.wood, 'wood', 0, .35, .2, .05), K.rbox(W + .1, .08, D * .6 + .1, P.woodD, 'wood', 0, .74, .2, .02));
  for (const x of [-W / 2 + .08, W / 2 - .08]) for (const z of [-D / 2, D / 2]) g.add(K.cyl(.05, .06, 1.9, P.woodD, 'wood', x, .95, z, 6));
  const aw = grp(0, 1.9, 0); aw.rotation.x = .28; const n = 8;
  for (let i = 0; i < n; i++) aw.add(K.box(W / n + .01, .06, D + .4, i % 2 ? P.cream : awning, 'cloth', -W / 2 + W / n * (i + .5), 0, .15));
  for (let i = 0; i < n; i++) { const t = K.cone(W / n / 2, .22, i % 2 ? P.cream : awning, 'cloth', -W / 2 + W / n * (i + .5), -.12, (D + .4) / 2 + .15, 3); t.rotation.x = Math.PI; aw.add(t); }
  g.add(aw, K.rbox(W, 1.2, .1, P.woodD, 'wood', 0, 1.3, -D / 2, .03)); g.scale.setScalar(s); return g;
}
function lantern() { const g = grp(); g.add(K.box(.16, .04, .16, P.ink, 'metal', 0, .22, 0), K.box(.16, .04, .16, P.ink, 'metal', 0, 0, 0), M(new THREE.BoxGeometry(.12, .18, .12), glow('#ffcf6a'), 0, .11, 0)); return g; }
const seeded = seed => { let a = seed >>> 0 || 1; return () => { a = (a * 1664525 + 1013904223) >>> 0; return a / 4294967296; }; };

// ---------- buildings as miniatures ----------
// Every building has its own model (buildings3d.js): its own shape, the faction's colours and materials, the element's
// effect, level-ups on the model and gold studs on the front edge for the level. rot: quarter turns clockwise, as placed.
function mini(def, o = {}) { return buildingModel(def, { team: o.team, lv: o.lv, rot: o.rot, f: o.f, e: o.e, path: o.path, noGuard: o.noGuard }); }

// ---------- moving parts, scenes and camera ----------
const ANIM = {
  flag: (o, t) => { o.rotation.y = Math.sin(t * 1.8 + o.id) * .25; },
  flame: (o, t) => { o.scale.y = 1 + Math.sin(t * 13 + o.id) * .15; },
  bob: (o, t) => { o.position.y = o.userData.y0 + Math.sin(t * 2 + o.id * .7) * .06; o.rotation.y = t * .8; },
  spinBob: (o, t) => { o.rotation.y = t; o.position.y = o.userData.y0 + Math.sin(t * 2 + o.id) * .15; },
  spin: (o, t) => { o.rotation.y = t * 1.2; },
  rim: (o, t) => { o.scale.y = 1 + .7 * Math.sin(t * 5 + o.id); }, // the glowing edge of a level 9 building's plinth
  pulse: (o, t) => { o.scale.setScalar(1 + .14 * Math.sin(t * 5 + o.id)); },
};
function baseScene(bg = '#cdbf98', fog = [40, 90], light = 1) {
  const sc = new THREE.Scene(); sc.background = new THREE.Color(bg); if (fog) sc.fog = new THREE.Fog(bg, fog[0], fog[1]);
  sc.add(new THREE.HemisphereLight('#fff1d8', '#5a4636', 1.8 * light)); const sun = new THREE.DirectionalLight('#fff0d0', 1.3 * light); sun.position.set(-6, 14, 9); sc.add(sun); return sc;
}
const cam = new THREE.PerspectiveCamera(40, 1, .1, 300);
let W = 1, H = 1;
// orbit-style view: a fixed target, a little sideways turning by drag, a slow sway when idle
function view(o) { return { tx: 0, ty: 0, tz: 0, dist: 12, el: 40, az: 0, range: 25, sway: 4, ...o, user: 0 }; }
function placeCam(v, t) {
  const asp = W / H, k = Math.max(1, (v.fitW || 1.2) / asp), d = v.dist * k, el = v.el * Math.PI / 180, az = (v.az + v.user + (v.sway ? Math.sin(t * .25) * v.sway : 0)) * Math.PI / 180;
  cam.position.set(v.tx + Math.sin(az) * Math.cos(el) * d, v.ty + Math.sin(el) * d, v.tz + Math.cos(az) * Math.cos(el) * d); cam.lookAt(v.tx, v.ty, v.tz); return k;
}
const scatter = (sc, n, seed, ok, area = [-14, 14, -14, 14], s = [.8, 1.3]) => {
  const r = seeded(seed), g = grp();
  for (let i = 0, tries = 0; i < n && tries < n * 20; tries++) { const x = area[0] + r() * (area[1] - area[0]), z = area[2] + r() * (area[3] - area[2]); if (!ok(x, z)) continue; i++; const t = tree(s[0] + r() * (s[1] - s[0])); t.position.set(x, 0, z); t.rotation.y = r() * 6; g.add(t, blob(1.1 * t.scale.x, x, z)); }
  bake(g); sc.add(g);
};
// empty a group, freeing what isn't shared with the model cache
function freeObj(o) { o.traverse(x => { if (x.geometry && !x.geometry.userData.keep) x.geometry.dispose(); if (x.material) [].concat(x.material).forEach(m => { if (m.userData.keep) return; if (m.map && !m.map.userData.keep) m.map.dispose(); m.dispose(); }); }); }
const clearG = g => { g.children.slice().forEach(c => { g.remove(c); freeObj(c); }); };
const defOr = (id, alt) => DEF[id] || DEF[alt] || DATA.BUILDINGS[0];

// TITLE: the two towers and the lane, with small soldiers marching
function sTitle() {
  const sc = baseScene('#c9b98f', [30, 70]);
  sc.add(plane(120, 120, groundMat(P.grass, 'grass', 22, 22)));
  const lane = plane(34, 3.6, groundMat(P.dirt, 'dirt', 9, 1), .01); lane.rotation.z = .62; sc.add(lane);
  const dir = new THREE.Vector3(Math.cos(.62), 0, -Math.sin(.62)), A = dir.clone().multiplyScalar(-14), B = dir.clone().multiplyScalar(14);
  const t0 = tower(0, .75), t1 = tower(1, .75); t0.position.copy(A); t1.position.copy(B); t0.rotation.y = .62 + Math.PI / 2; t1.rotation.y = .62 - Math.PI / 2; sc.add(t0, t1, blob(2, A.x, A.z), blob(2, B.x, B.z));
  [['u_storm', 'e_earth', 'o_frost'], ['h_frost', 'd_light', 'h_shadow']].forEach((ids, s) => ids.forEach((id, i) => {
    const m = mini(defOr(id), { team: s, lv: 1 + i }); const base = (s ? B : A).clone().addScaledVector(dir, (s ? -1 : 1) * (3.2 + i * 1.6));
    const perp = new THREE.Vector3(dir.z, 0, -dir.x).multiplyScalar(i % 2 ? 3.4 : -3.4); m.position.copy(base.add(perp)); m.scale.setScalar(1.4); m.rotation.y = .62; sc.add(m);
  }));
  const men = [];
  for (let s = 0; s < 2; s++) for (let i = 0; i < 7; i++) { const T = TEAM[s], g = grp(); g.add(K.cap(.22, .3, T.main, 'cloth', 0, .45, 0), K.ball(.2, '#e9b48f', 'skin', 0, .95, 0), K.cone(.22, .22, P.steel, 'metal', 0, 1.15, 0, 8), K.rbox(.08, .4, .32, T.trim, 'wood', .24 * (s ? -1 : 1), .5, 0, .03)); bake(g); g.add(blob(.35)); g.userData.k = i / 7; g.userData.s = s; g.userData.j = i; sc.add(g); men.push(g); }
  scatter(sc, 60, 3, (x, z) => Math.abs(z * Math.cos(.62) + x * Math.sin(.62)) > 4.5 && x * x + z * z < 700, [-26, 26, -26, 26]);
  const perp = new THREE.Vector3(dir.z, 0, -dir.x);
  return { sc, v: view({ ty: 1, dist: 24, el: 32, az: -20, range: 40, sway: 10, fitW: 1.3 }),
    tick(t) { for (const m of men) { const s = m.userData.s, k = (m.userData.k + t * .035) % 1; const pos = A.clone().lerp(B, s ? 1 - k * .5 : k * .5); m.position.copy(pos.addScaledVector(perp, ((m.userData.j % 5) - 2) * .35)); m.position.y = Math.abs(Math.sin(t * 8 + m.userData.j)) * .08; m.rotation.y = .62 + (s ? -1 : 1) * Math.PI / 2; } } };
}

// MAP: the campaign as a hand-painted diorama (named the Campaign Diorama). Rolling painted ground that turns from green
// meadows through autumn to the Ashen Warlord's scorched end; winding roads (gold where you walked, glowing chevrons where
// you can go); a painted badge over every stop so its kind reads at a glance; your warband walks the road when you travel.
// Drag to scroll (it glides on), pinch or ctrl+wheel to zoom, tap a stop to scout it. Everything static is merged into a few
// meshes, so a phone draws the whole map in well under a hundred draw calls.
const MAPS = 4.2, MAPW = 11.5, BOARDW = MAPW + 6, HERE = new THREE.Vector3(-.62, .2, .82);
const smooth = (a, b, x) => { const t = Math.max(0, Math.min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
const hashId = id => { let h = 0; String(id).split('').forEach(c => { h = (h * 31 + c.charCodeAt(0)) | 0; }); return h; };
// one stroked glyph per kind of stop, on a 24-unit grid like the faction glyphs
const BADGE = {
  battle: ['#9c2f26', 'M5 19L17 6M15 4l4-.5-.5 4M6.5 14.5l3 3M19 19L7 6M9 4L5 3.5l.5 4M17.5 14.5l-3 3'],
  elite: ['#4d2346', GLY.Undead + 'M4 6l2 3M20 6l-2 3'],
  boss: ['#2e1114', 'M4 18h16M4.5 18L3 8l5 4 4-7 4 7 5-4-1.5 10M12 13.5v.2'],
  // the mid-run boss's keep and the camp before the boss (Evan, 2026-12-19: "Both")
  midboss: ['#5a1f2a', 'M5.5 20V8.5h2.8v2.6h2.4V8.5h2.6v2.6h2.4V8.5h2.8V20zM10.3 20v-3.6a1.7 1.7 0 0 1 3.4 0V20'],
  camp: ['#2f5a3a', 'M2.5 19.5L9.5 6l7 13.5M9.5 6v13.5M6.8 19.5l2.7-4.6 2.7 4.6M19.4 19.5c-1.5 0-2.4-.9-2.4-2.1 0-1.5 1.5-2 1.8-3.7 1.3.9 3 2.2 3 3.7 0 1.2-1 2.1-2.4 2.1z'],
  shop: ['#8a5a14', 'M9.5 4h5l-1.5 3h-2zM12 7c-5 0-7 5-7 8a4.5 4 0 0 0 4.5 4h5a4.5 4 0 0 0 4.5-4c0-3-2-8-7-8M14 11.2h-2.6a1.3 1.3 0 0 0 0 2.6h1.2a1.3 1.3 0 0 1 0 2.6H10M12 10v1.2M12 16.4v1.2'],
  echo: ['#2f6f78', 'M12 10.4a1.6 1.6 0 1 0 .01 0M8.2 8.2a5.4 5.4 0 0 0 0 7.6M15.8 8.2a5.4 5.4 0 0 1 0 7.6M5.3 5.3a9.6 9.6 0 0 0 0 13.4M18.7 5.3a9.6 9.6 0 0 1 0 13.4'],
  event: ['#4b3c7a', 'M8.8 8.8a3.3 3.3 0 1 1 4.8 2.9c-1 .6-1.6 1.2-1.6 2.6M12 17.6v.4'],
  upgrade: ['#a24a1c', 'M3.5 8h11c.4 2.6 2.4 4 6 4v1.2h-6.3l.9 3.3h2v2.2H6.9v-2.2h2l.9-3.3H8.5C5 13.2 3.5 11.2 3.5 8z'],
};
const badgeCache = new Map();
function badgeTex(type, lit) {
  const key = type + lit; if (badgeCache.has(key)) return badgeCache.get(key);
  const [hex, path] = BADGE[type] || BADGE.battle, N = 128, c = document.createElement('canvas'); c.width = c.height = N; const x = c.getContext('2d');
  if (lit === true) { const g = x.createRadialGradient(64, 64, 30, 64, 64, 64); g.addColorStop(0, 'rgba(255,220,120,.9)'); g.addColorStop(1, 'rgba(255,200,80,0)'); x.fillStyle = g; x.fillRect(0, 0, N, N); }
  x.fillStyle = 'rgba(20,10,8,.45)'; x.beginPath(); x.arc(64, 68, 46, 0, 7); x.fill();
  const rim = x.createLinearGradient(0, 18, 0, 110); rim.addColorStop(0, '#fff0b8'); rim.addColorStop(.45, '#e3b24f'); rim.addColorStop(1, '#7a4f12');
  x.fillStyle = rim; x.beginPath(); x.arc(64, 64, 46, 0, 7); x.fill();
  const face = x.createRadialGradient(56, 52, 4, 64, 64, 40); face.addColorStop(0, '#ffffff38'); face.addColorStop(1, '#00000030');
  x.fillStyle = hex; x.beginPath(); x.arc(64, 64, 38, 0, 7); x.fill(); x.fillStyle = face; x.fill();
  x.save(); x.translate(64 - 12 * 2.5, 64 - 12 * 2.5); x.scale(2.5, 2.5); x.lineCap = x.lineJoin = 'round';
  x.strokeStyle = 'rgba(0,0,0,.45)'; x.lineWidth = 3.6; x.translate(.3, .5); x.stroke(new Path2D(path)); x.translate(-.3, -.5);
  x.strokeStyle = '#fff6dc'; x.lineWidth = 2.3; x.stroke(new Path2D(path)); x.restore();
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.userData.keep = 1;
  const m = new THREE.SpriteMaterial({ map: t, depthWrite: false, toneMapped: false, transparent: true, opacity: lit === 'past' ? .5 : 1 }); m.userData.keep = 1; badgeCache.set(key, m); return m;
}
// a soft round dot for the motes, embers and dust
const dotTex = (() => { const c = document.createElement('canvas'); c.width = c.height = 32; const x = c.getContext('2d'), g = x.createRadialGradient(16, 16, 0, 16, 16, 16);
  g.addColorStop(0, 'rgba(255,255,255,1)'); g.addColorStop(.35, 'rgba(255,255,255,.6)'); g.addColorStop(1, 'rgba(255,255,255,0)'); x.fillStyle = g; x.fillRect(0, 0, 32, 32); const t = new THREE.CanvasTexture(c); t.userData.keep = 1; return t; })();
// the three lands of the run, by how far up the map a point is (0 at your camp, 1 at the boss)
const LAND = [
  { at: 0, g: ['#6fa843', '#8cbf55', '#5a9038'], road: '#d8b27a' },
  { at: .5, g: ['#a7a446', '#c4a24a', '#8d8a3c'], road: '#d1a66e' },
  { at: .8, g: ['#7a6656', '#8d7666', '#5b4a44'], road: '#a8917c' },
];
const tmpC = new THREE.Color(), tmpC2 = new THREE.Color();
function landColor(u, n, out) {
  const a = u < LAND[1].at ? 0 : u < LAND[2].at ? 1 : 2, b = Math.min(2, a + 1);
  const span = a === 2 ? 1 : (LAND[b].at - LAND[a].at), w = a === 2 ? 0 : smooth(LAND[b].at - span * .25, LAND[b].at + .04, u);
  const pick = (L, k) => tmpC2.set(L.g[k]);
  const k = n > .3 ? 1 : n < -.3 ? 2 : 0;
  out.copy(pick(LAND[a], k)); if (w > 0) out.lerp(tmpC.set(LAND[b].g[k]), w); return out;
}
function sMap(d) {
  const floors = d.floors, F = floors.length, VIS = d.visited || [], REACH = d.reach || [], at = d.at;
  const top = (F - 1) * MAPS, L = top + 21, zc = (1 - top) / 2;
  const nodePos = n => { const len = floors[n.floor].length, h = hashId(n.id);
    return new THREE.Vector3(len > 1 ? MAPW * ((n.col + .5) / len - .5) + ((Math.abs(h >> 3) % 100) / 100 - .5) * 1.4 : 0, 0, -n.floor * MAPS + ((Math.abs(h >> 7) % 100) / 100 - .5) * .8); };
  const sc = baseScene('#c8b88f', [22, 46]);
  sc.children.forEach(o => { if (o.isHemisphereLight) { o.color.set('#ffeccc'); o.groundColor.set('#4a3a30'); o.intensity = 1.6; } if (o.isDirectionalLight) { o.color.set('#ffe2b0'); o.intensity = 1.55; o.position.set(-9, 12, 6); } });
  const rim = new THREE.DirectionalLight('#9fb4ff', .35); rim.position.set(8, 6, -10); sc.add(rim);
  const Pz = {}, nodes = [], curFloor = at != null ? floors.flat().concat([{ id: at, floor: -1 }]).find(n => n.id === at).floor : -1; floors.forEach(f => f.forEach(n => { Pz[n.id] = nodePos(n); nodes.push(n); }));
  const camp = new THREE.Vector3(0, 0, 4.4), hereP = at != null && Pz[at] ? Pz[at] : camp;
  const landU = z => Math.max(0, Math.min(1, -z / Math.max(1, top)));
  const noise = (x, z) => .5 * Math.sin(x * .52 + z * .23) + .3 * Math.sin(z * .41 - x * .37 + 1.3) + .2 * Math.sin(x * 1.31 + z * 1.07 + 2.1) + .12 * Math.sin(x * 2.7 - z * 2.3);

  // ---- roads: a gentle curve per road, kept so your warband can walk it ----
  const walked = {}; for (let i = 1; i < VIS.length; i++) walked[VIS[i - 1] + '>' + VIS[i]] = 1; if (VIS.length) walked['camp>' + VIS[0]] = 1;
  const curves = {}, roadList = [], roadPts = [];
  const addRoad = (fromId, toId, a, b, kind) => {
    const dv = b.clone().sub(a), len = dv.length(), side = new THREE.Vector3(dv.z, 0, -dv.x).normalize(), h = hashId(fromId + '>' + toId);
    const bend = ((Math.abs(h) % 100) / 100 - .5) * Math.min(1.4, len * .22);
    const c = new THREE.QuadraticBezierCurve3(a.clone(), a.clone().lerp(b, .5).addScaledVector(side, bend), b.clone());
    curves[fromId + '>' + toId] = c; roadList.push({ c, kind, len }); c.getSpacedPoints(Math.max(6, Math.round(len / .4))).forEach(p => roadPts.push(p.x, p.z));
  };
  nodes.forEach(n => (n.next || []).forEach(m => { if (Pz[m]) addRoad(n.id, m, Pz[n.id], Pz[m], walked[n.id + '>' + m] ? 'walk' : (n.id === at && REACH.includes(m)) ? 'reach' : 'far'); }));
  floors[0].forEach(n => addRoad('camp', n.id, camp, Pz[n.id], walked['camp>' + n.id] ? 'walk' : at == null ? 'reach' : 'far'));
  // distance to the nearest road or stop, on a coarse grid, so the ground can stay flat under them and roll elsewhere
  const GS = .5, gx0 = -BOARDW / 2, gz0 = zc - L / 2, GW = Math.ceil(BOARDW / GS) + 1, GH = Math.ceil(L / GS) + 1, near = new Float32Array(GW * GH).fill(99);
  const stamp = (x, z, r0) => { const i0 = Math.max(0, Math.floor((x - r0 - gx0) / GS)), i1 = Math.min(GW - 1, Math.ceil((x + r0 - gx0) / GS)), j0 = Math.max(0, Math.floor((z - r0 - gz0) / GS)), j1 = Math.min(GH - 1, Math.ceil((z + r0 - gz0) / GS));
    for (let j = j0; j <= j1; j++) for (let i = i0; i <= i1; i++) { const dd = Math.hypot(gx0 + i * GS - x, gz0 + j * GS - z) - r0 + 3; const k = j * GW + i; if (dd < near[k]) near[k] = dd; } };
  for (let i = 0; i < roadPts.length; i += 2) stamp(roadPts[i], roadPts[i + 1], .35);
  nodes.forEach(n => stamp(Pz[n.id].x, Pz[n.id].z, 1.3)); stamp(camp.x, camp.z, 2.2);
  const nearAt = (x, z) => { const i = Math.max(0, Math.min(GW - 2, (x - gx0) / GS)), j = Math.max(0, Math.min(GH - 2, (z - gz0) / GS)), i0 = Math.floor(i), j0 = Math.floor(j), fi = i - i0, fj = j - j0;
    const q = (a, b) => near[(j0 + b) * GW + i0 + a]; return ((q(0, 0) * (1 - fi) + q(1, 0) * fi) * (1 - fj) + (q(0, 1) * (1 - fi) + q(1, 1) * fi) * fj) - 3; };
  // ponds in open ground on the green and autumn floors
  const ponds = []; { const r = seeded(F * 131 + nodes.length); for (let tries = 0; tries < 300 && ponds.length < 3; tries++) {
    const x = (r() - .5) * (BOARDW - 3), z = gz0 + 3 + r() * (L - 6), rad = .9 + r() * .7;
    if (landU(z) > .72 || nearAt(x, z) < rad + .9 || ponds.some(p => Math.hypot(p.x - x, p.z - z) < p.r + rad + 3)) continue; ponds.push({ x, z, r: rad }); } }
  const pondAt = (x, z, wide) => { let v = 0; for (const p of ponds) v = Math.max(v, 1 - smooth(p.r * (wide ? 1 : .55), p.r * (wide ? 2.4 : 1.25), Math.hypot(x - p.x, z - p.z))); return v; };
  const edge = (x, z) => Math.min(BOARDW / 2 - Math.abs(x), L / 2 - Math.abs(z - zc));
  const heightAt = (x, z) => { const m = smooth(.4, 2.2, nearAt(x, z)) * smooth(.2, 1.6, edge(x, z)); const hl = Math.max(0, noise(x, z) + .25) * .85 * m * (1 - pondAt(x, z, 1)); return hl - pondAt(x, z) * .32; };

  // ---- the painted ground: one mesh, coloured per vertex by land, hills and pond shores ----
  const seg = [Math.round(BOARDW / .34), Math.round(L / .34)], tg = new THREE.PlaneGeometry(BOARDW, L, seg[0], seg[1]); tg.rotateX(-Math.PI / 2); tg.translate(0, 0, zc);
  const pos = tg.attributes.position, cols = new Float32Array(pos.count * 3), cc = new THREE.Color(), road = new THREE.Color(), shore = new THREE.Color('#cdb27e');
  for (let i = 0; i < pos.count; i++) {
    const x = pos.getX(i), z = pos.getZ(i), h = heightAt(x, z), u = landU(z), n = noise(x * 1.7 + 3, z * 1.7);
    pos.setY(i, h); landColor(u, n, cc);
    cc.multiplyScalar(.92 + Math.min(.22, h * .3) + (Math.sin(x * 3.1 + z * 2.3) * .03));
    const nr = nearAt(x, z); if (nr < .9) cc.lerp(road.set(LAND[u < .5 ? 0 : u < .8 ? 1 : 2].road).multiplyScalar(.85), (1 - smooth(.15, .9, nr)) * .15);
    const pv = pondAt(x, z); if (pv > 0) cc.lerp(shore, Math.min(1, pv * 1.6));
    if (u > .84) { const e = Math.max(0, Math.sin(x * 2.1 + z * 1.7) * Math.sin(x * .7 - z * 2.9)); if (e > .72) cc.lerp(tmpC.set('#d0531f'), (e - .72) * 2.4); }
    cols[i * 3] = cc.r; cols[i * 3 + 1] = cc.g; cols[i * 3 + 2] = cc.b;
  }
  tg.setAttribute('color', new THREE.BufferAttribute(cols, 3)); tg.computeVertexNormals();
  const ground = new THREE.Mesh(tg, new THREE.MeshLambertMaterial({ map: ptex('#e9eedd', 'grass', BOARDW / 2.6, L / 2.6), vertexColors: true })); sc.add(ground);
  // the board's cut edge, and the dark table it sits on
  const sides = grp(); for (const s of [-1, 1]) sides.add(K.box(.3, 1.6, L + .02, '#7c5a3a', 'dirt', s * (BOARDW / 2 - .14), -.8, zc), K.box(BOARDW + .02, 1.6, .3, '#7c5a3a', 'dirt', 0, -.8, zc + s * (L / 2 - .14)));
  sides.add(K.box(BOARDW + .5, .35, L + .5, '#4a3a2e', 'stone', 0, -1.45, zc)); bake(sides); sc.add(sides);
  sc.add(plane(260, 260, groundMat('#3e2c20', 'wood', 40, 40), -1.62));
  if (ponds.length) { const ws = ponds.map(p => { const g = new THREE.CircleGeometry(p.r * 1.02, 28); g.rotateX(-Math.PI / 2); g.translate(p.x, -.06, p.z); return g; });
    const water = new THREE.Mesh(mergeGeometries(ws), new THREE.MeshLambertMaterial({ color: '#4f8fb0', emissive: '#1d4a66', transparent: true, opacity: .88, map: ptex('#b9d6e4', 'cloth', 2, 2) })); ws.forEach(g => g.dispose()); water.renderOrder = 1; sc.add(water); }

  // ---- roads as ribbons that fade into the grass at their edges ----
  const KINDS = { walk: { w: .74, col: '#ecc983', y: .05 }, reach: { w: .66, col: '#e2bd84', y: .045 }, far: { w: .46, col: null, y: .035 } };
  const rp = [], rc = [], ruv = [], ri = []; let rv = 0;
  for (const rd of roadList) {
    const K2 = KINDS[rd.kind], N = Math.max(6, Math.round(rd.len / .3)), pts = rd.c.getSpacedPoints(N); let dist = 0;
    for (let i = 0; i <= N; i++) {
      const p = pts[i], q = pts[Math.min(N, i + 1)], o = pts[Math.max(0, i - 1)], tx = q.x - o.x, tz = q.z - o.z, tl = Math.hypot(tx, tz) || 1, sx = tz / tl, sz = -tx / tl;
      if (i) dist += p.distanceTo(pts[i - 1]);
      const u = landU(p.z), core = road.set(K2.col || LAND[u < .5 ? 0 : u < .8 ? 1 : 2].road); if (!K2.col) core.lerp(landColor(u, 0, tmpC2.clone()), .35).multiplyScalar(.9);
      for (const [s, a] of [[-1, 0], [-.55, 1], [.55, 1], [1, 0]]) {
        const x = p.x + sx * s * K2.w * .5 * (a ? 1 : 1.55), z = p.z + sz * s * K2.w * .5 * (a ? 1 : 1.55);
        rp.push(x, heightAt(x, z) + K2.y, z); landColor(landU(z), noise(x * 1.7 + 3, z * 1.7), cc).multiplyScalar(.9); if (a) cc.copy(core); rc.push(cc.r, cc.g, cc.b); ruv.push((s + 1) / 2, dist / 1.4);
      }
      if (i) for (let k = 0; k < 3; k++) { const b0 = rv + (i - 1) * 4 + k, b1 = rv + i * 4 + k; ri.push(b0, b1, b0 + 1, b0 + 1, b1, b1 + 1); }
    }
    rv += (N + 1) * 4;
  }
  const rgeo = new THREE.BufferGeometry(); rgeo.setAttribute('position', new THREE.Float32BufferAttribute(rp, 3)); rgeo.setAttribute('color', new THREE.Float32BufferAttribute(rc, 3)); rgeo.setAttribute('uv', new THREE.Float32BufferAttribute(ruv, 2)); rgeo.setIndex(ri); rgeo.computeVertexNormals();
  const roadMat = new THREE.MeshLambertMaterial({ map: ptex('#f2e8d8', 'dirt', 2, 2).clone(), vertexColors: true, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 });
  roadMat.map.repeat.set(1, 1); roadMat.map.needsUpdate = true; sc.add(new THREE.Mesh(rgeo, roadMat));
  // gold studs along walked roads, merged with the rest of the static dressing below
  const deco = grp();
  for (const rd of roadList) if (rd.kind === 'walk') { const n = Math.floor(rd.len / .8); for (let i = 1; i < n; i++) { const p = rd.c.getPoint(i / n), t = rd.c.getTangent(i / n), s = i % 2 ? .3 : -.3; deco.add(K.ball(.055, P.gold, 'metal', p.x + t.z * s, .07, p.z - t.x * s, 6, 4)); } }
  // glowing chevrons that march along the roads you can take: one instanced mesh
  const reachRoads = roadList.filter(r => r.kind === 'reach'), chev = [];
  reachRoads.forEach(r => { const n = Math.max(3, Math.floor(r.len / .7)); for (let i = 0; i < n; i++) chev.push({ c: r.c, k: i / n, len: r.len }); });
  let chevMesh = null;
  if (chev.length) { const sh = new THREE.Shape(); sh.moveTo(-.16, -.08); sh.lineTo(0, .1); sh.lineTo(.16, -.08); sh.lineTo(.16, .02); sh.lineTo(0, .2); sh.lineTo(-.16, .02); sh.closePath();
    const cg = new THREE.ShapeGeometry(sh); cg.rotateX(-Math.PI / 2); chevMesh = new THREE.InstancedMesh(cg, new THREE.MeshBasicMaterial({ color: '#ffe08a', transparent: true, opacity: .95, depthWrite: false, toneMapped: false }), chev.length); chevMesh.renderOrder = 3; sc.add(chevMesh); }

  // ---- stops ----
  const picks = [], badges = [], rings = [], props = grp();
  const pickGeo = new THREE.CylinderGeometry(1.25, 1.25, 3.2, 10);
  nodes.forEach(n => {
    const p = Pz[n.id], vis = VIS.includes(n.id), re = REACH.includes(n.id), g = nodeProp(n); g.position.copy(p); g.rotation.y = ((Math.abs(hashId(n.id)) % 7) - 3) * .08; props.add(g);
    if (vis && n.id !== at) { const pn = banner(TEAM[0].main, 'Humans', .8, .32); pn.position.set(p.x - .75, .2, p.z - .45); props.add(pn); props.add(K.torus(1.08, .05, glow('#c9932f'), p.x, .23, p.z)); }
    sc.add(blob(1.35, p.x, p.z, .03));
    if (re) { const r = dyn(K.torus(1.22, .08, glow('#ffd77a', false, .9), p.x, .27, p.z)); rings.push(r); sc.add(r);
      const pool = M(new THREE.CircleGeometry(1.7, 24), new THREE.MeshBasicMaterial({ map: dotTex, color: '#ffd47a', transparent: true, opacity: .55, depthWrite: false, blending: THREE.AdditiveBlending, toneMapped: false }), p.x, .3, p.z); pool.rotation.x = -Math.PI / 2; pool.renderOrder = 2; sc.add(dyn(pool));
      const beam = M(new THREE.CylinderGeometry(.55, 1.15, 3.4, 16, 1, true), new THREE.MeshBasicMaterial({ color: '#ffe3a0', transparent: true, opacity: .16, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending, toneMapped: false }), p.x, 1.9, p.z);
      dyn(beam); beam.renderOrder = 4; rings.push(beam); sc.add(beam); }
    if (!vis || n.id === at) { const past = !re && n.floor <= curFloor, s = dyn(new THREE.Sprite(past ? badgeTex(n.echo ? 'echo' : n.type, 'past') : badgeTex(n.echo ? 'echo' : n.type, re)), null); const big = n.type === 'boss' ? 1.6 : n.type === 'midboss' && !past ? 1.5 : re ? 1.45 : past ? .8 : 1.05;
      s.scale.set(big, big, 1); s.position.set(p.x, n.type === 'boss' ? 4.1 : n.type === 'midboss' ? 3.5 : re ? 2.9 : 2.45, p.z); s.renderOrder = 6; s.userData.y0 = s.position.y; s.userData.re = re; s.userData.k = hashId(n.id) % 10;
      if (n.id === at) s.visible = false; badges.push(s); sc.add(s); }
    if (n.type === 'boss') { const l = label((n.enemy && n.enemy.name) || 'Boss', { h: .55 }); l.position.set(p.x, 5, p.z); sc.add(l); }
    if (n.type === 'midboss') { const l = label((n.enemy && n.enemy.name) || 'Mid-run boss', { h: .45 }); l.position.set(p.x, 4.35, p.z); sc.add(l); }
    if (n.type === 'camp') { const l = label((window.Run && Run.NAMES && Run.NAMES.camp) || 'Camp', { h: .4 }); l.position.set(p.x, 2.2, p.z + 1.3); sc.add(l); }
    const pk = new THREE.Mesh(pickGeo); pk.position.set(p.x, 1.3, p.z); pk.updateMatrixWorld(true); pk.userData.pick = n.id; picks.push(pk);
  });
  // your camp
  const campG = grp(camp.x, 0, camp.z); [[-1.2, -.1], [1.2, 0], [0, 1.0]].forEach(([x, z]) => { const t = tent(TEAM[0].main, .9); t.position.set(x, 0, z); t.rotation.y = Math.atan2(-x, -z); campG.add(t); });
  for (let i = 0; i < 14; i++) { const a = i / 14 * Math.PI * 2; if (Math.abs(Math.sin(a)) > .93 && Math.cos(a) < 0) continue; const s = K.cyl(.06, .08, .7 + (i % 3) * .12, P.woodD, 'wood', Math.cos(a) * 2.2, .35, Math.sin(a) * 2.2, 5); campG.add(s); }
  campG.add(crate(.8), K.rbox(.5, .4, .4, P.wood, 'wood', -.7, .2, .9, .04)); campG.children[campG.children.length - 2].position.set(.75, 0, .8);
  props.add(campG); const fireG = fire(); fireG.position.set(camp.x, 0, camp.z - .1); sc.add(fireG);
  const cl = label('Your camp', { h: .45 }); cl.position.set(camp.x, 2.1, camp.z); sc.add(cl);
  // the floor numbers, painted on one strip of stone plaques down the left edge
  // (each row of the canvas is as tall, for its width, as a floor is on the board, and the plaque is drawn tall to make up
  // for the camera looking down at it)
  { const PW = .95, cw = 64, ph = Math.round(cw * MAPS / PW), c = document.createElement('canvas'); c.width = cw; c.height = ph * F; const x = c.getContext('2d');
    for (let f = 0; f < F; f++) { const y = (F - 1 - f) * ph + ph / 2; x.fillStyle = 'rgba(46,32,24,.88)'; x.strokeStyle = '#c9932f'; x.lineWidth = 4; x.beginPath(); if (x.roundRect) x.roundRect(5, y - 52, 54, 104, 12); else x.rect(5, y - 52, 54, 104); x.fill(); x.stroke();
      x.save(); x.translate(32, y); x.scale(1, 1.9); x.fillStyle = '#f8dc93'; x.font = '700 34px Cinzel, Georgia, serif'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillText(String(f + 1), 0, 2); x.restore(); }
    const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.generateMipmaps = false; t.minFilter = THREE.LinearFilter;
    const strip = M(new THREE.PlaneGeometry(PW, MAPS * F), new THREE.MeshBasicMaterial({ map: t, transparent: true, depthWrite: false, toneMapped: false }), -MAPW / 2 - .5, .32, -top / 2); strip.rotation.x = -Math.PI / 2; strip.renderOrder = 2; sc.add(strip); }

  // ---- dressing: trees by land, rocks, bushes and flowers, merged into a handful of meshes ----
  const clearOf = (x, z, r0) => nearAt(x, z) > r0 && pondAt(x, z) < .05 && Math.hypot(x - camp.x, z - camp.z) > 3;
  { const r = seeded(7 + F), area = [-BOARDW / 2 + .6, BOARDW / 2 - .6, gz0 + .6, gz0 + L - .6];
    for (let i = 0, tries = 0; i < 150 && tries < 3000; tries++) {
      const x = area[0] + r() * (area[1] - area[0]), z = area[2] + r() * (area[3] - area[2]); if (!clearOf(x, z, .9)) continue; i++;
      const u = landU(z), y = heightAt(x, z), s = .45 + r() * .35, t = u > .8 ? deadTree(s, r) : u > .5 && r() < .65 ? roundTree(s, r() < .5 ? '#d08a2e' : '#c9a23a') : r() < .35 ? roundTree(s, '#5d9a3e') : tree(s);
      t.position.set(x, y - .05, z); t.rotation.y = r() * 6; deco.add(t);
    }
    for (let i = 0, tries = 0; i < 70 && tries < 2000; tries++) { const x = area[0] + r() * (area[1] - area[0]), z = area[2] + r() * (area[3] - area[2]); if (!clearOf(x, z, .5)) continue; i++;
      const u = landU(z), k = r(); let o;
      if (k < .45) o = rock(.5 + r() * .6, u > .8 ? '#5e5452' : P.rock, r); else if (u < .8) { o = grp(); o.add(K.ball(.28, u > .5 ? '#8c8a36' : P.leaf2, 'leaf', 0, .18, 0, 8, 6), K.ball(.2, u > .5 ? '#a58a34' : P.leaf, 'leaf', .25, .13, .1, 8, 6)); if (u < .5 && r() < .6) for (let f = 0; f < 4; f++) o.add(K.ball(.05, ['#f3dd6f', '#f6f1e4', '#e58fb0'][f % 3], 'cloth', (r() - .5) * .8, .08, (r() - .5) * .8, 5, 4)); }
      else { o = grp(); o.add(K.cone(.12, .5, '#2e2426', 'stone', 0, .2, 0, 5)); }
      o.position.set(x, heightAt(x, z), z); o.rotation.y = r() * 6; deco.add(o); }
    // reeds and stones around the ponds
    for (const p of ponds) for (let i = 0; i < 9; i++) { const a = i / 9 * Math.PI * 2 + r(), x = p.x + Math.cos(a) * p.r * 1.12, z = p.z + Math.sin(a) * p.r * 1.12;
      deco.add(i % 3 ? K.cone(.05, .5 + r() * .3, '#6f8a3a', 'leaf', x, heightAt(x, z) + .22, z, 4) : rock(.35, P.rock, r)); if (!(i % 3)) deco.children[deco.children.length - 1].position.set(x, heightAt(x, z), z); }
  }
  // the boss's scorched end: a cracked rock spire either side of the fortress
  { const r = seeded(F * 17), zEnd = gz0 + 1.2; for (let i = 0; i < 16; i++) { const x = -BOARDW / 2 + 1 + i * (BOARDW - 2) / 15 + (r() - .5) * .8, z = zEnd + r() * 2.6, h = 2.6 + r() * 3 + (Math.abs(x) < 4 ? 1.5 : 0);
    const m = grp(x, 0, z); m.add(K.cone(1.3 + r() * .6, h, i % 2 ? '#4a3e3c' : '#3d3333', 'stone', 0, h / 2 - .1, 0, 6), K.cone(.9, h * .7, '#55484a', 'stone', (r() - .5) * 1.4, h * .35 - .1, 1, 5)); if (r() < .4) m.add(M(new THREE.ConeGeometry(.28, .5, 6), glow('#ff7a2a'), 0, h - .3, 0)); m.rotation.y = r() * 6; deco.add(m); } }
  const boss = nodes.find(n => n.type === 'boss'); if (boss) { const bp = Pz[boss.id]; for (const s of [-1, 1]) { const sp = grp(bp.x + s * 3.2, 0, bp.z - 1.2); sp.add(K.cone(.9, 3.2, '#4a3e3c', 'stone', 0, 1.5, 0, 6), K.cone(.55, 2.2, '#5b4d49', 'stone', s * .7, 1.0, .5, 5)); props.add(sp); } }
  bake(props); sc.add(props); bake(deco); sc.add(deco);

  // ---- your warband: the banner bearer and two soldiers, who walk the road when you travel ----
  const party = grp(); const bearer = banner(TEAM[0].main, 'Humans', 1.7, .7); bearer.position.set(.05, 0, 0); party.add(bearer);
  const man = (x, z, s = 1) => { const g = grp(x, 0, z); g.add(K.cap(.2 * s, .28 * s, TEAM[0].main, 'cloth', 0, .42 * s, 0), K.ball(.17 * s, '#e9b48f', 'skin', 0, .86 * s, 0), K.cone(.2 * s, .2 * s, P.steel, 'metal', 0, 1.04 * s, 0, 8), K.rbox(.07, .36 * s, .28 * s, TEAM[0].trim, 'wood', .2 * s, .45 * s, 0, .03)); return g; };
  const men = [man(-.32, .1, 1.05), man(-.55, .55), man(.35, .5)]; men.forEach(m => party.add(m));
  const pring = K.torus(.75, .05, glow('#8fd0ff', false, .8), 0, .06, .25); party.add(pring, blob(.9, 0, .25));
  party.position.copy(hereP).add(at != null ? HERE : new THREE.Vector3(0, .02, -1.9)); sc.add(party);

  // ---- motes over the meadows and embers near the boss: one points mesh ----
  const NP = 90, ppos = new Float32Array(NP * 3), pcol = new Float32Array(NP * 3), pseed = [];
  { const r = seeded(99); for (let i = 0; i < NP; i++) { const ember = i < 40; const x = (r() - .5) * BOARDW * .9, z = ember ? -top + (r() - .3) * 7 : gz0 + r() * (L * .75), c = tmpC.set(ember ? '#ff8a3a' : '#fff3a0');
    pseed.push({ x, z, y: .3 + r() * 2.2, k: r() * 6.28, ember }); pcol.set([c.r, c.g, c.b], i * 3); } }
  const pg = new THREE.BufferGeometry(); pg.setAttribute('position', new THREE.BufferAttribute(ppos, 3)); pg.setAttribute('color', new THREE.BufferAttribute(pcol, 3));
  const motes = new THREE.Points(pg, new THREE.PointsMaterial({ size: .16, map: dotTex, vertexColors: true, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, toneMapped: false })); motes.frustumCulled = false; motes.renderOrder = 7; sc.add(motes);
  // dust puffs under the warband's feet while it walks
  const NDUST = 14, dpos = new Float32Array(NDUST * 3), dust = new THREE.Points(new THREE.BufferGeometry().setAttribute('position', new THREE.BufferAttribute(dpos, 3)), new THREE.PointsMaterial({ size: .5, map: dotTex, color: '#d9c29a', transparent: true, opacity: .55, depthWrite: false, toneMapped: false }));
  dust.frustumCulled = false; dust.visible = false; dust.renderOrder = 3; sc.add(dust); const dustP = []; for (let i = 0; i < NDUST; i++) dustP.push({ x: 0, y: -9, z: 0, age: 9 });

  const selR = dyn(K.torus(1.38, .07, glow('#fff1b0', false, .95), 0, .3, 0)); selR.visible = false; sc.add(selR);

  // ---- camera: drag glides on after you let go, pinch zooms, and a scouted stop slides into view ----
  const zs = REACH.map(id => Pz[id] && Pz[id].z).filter(z => z != null);
  const clampZ = [-top + 1.5, 5.6], clampZoom = [.6, 1.3];
  const v = { cz: 0, czT: 0, cx: 0, cxT: 0, zoom: 1.1, zoomT: 1.1, vel: 0, velX: 0, held: false, lastT: null, lastMove: 0 };
  v.czT = v.cz = Math.max(clampZ[0], Math.min(clampZ[1], (zs.length ? zs.reduce((a, b) => a + b, 0) / zs.length : camp.z) + 2.4));
  const panX = () => Math.max(0, (BOARDW * .5 - 1) - 6.2 / v.zoom * Math.max(.75, Math.min(1.25, W / H / .56)));
  const bg = new THREE.Color(), BG = [new THREE.Color('#cbbb92'), new THREE.Color('#bba97e'), new THREE.Color('#6e4c42')];
  const obj = { sc, picks, map: true, v, busy: false,
    place(t) {
      const dt = v.lastT == null ? 1 / 60 : Math.min(.05, Math.max(0, t - v.lastT)); v.lastT = t;
      if (!v.held && !obj.walk) { if (Math.abs(v.vel) > .01) { v.czT += v.vel * dt; v.vel *= Math.exp(-dt * 3.2); } else v.vel = 0; if (Math.abs(v.velX) > .01) { v.cxT += v.velX * dt; v.velX *= Math.exp(-dt * 3.2); } else v.velX = 0; }
      // soft ends: past the first or last floor the map eases back
      const lo = clampZ[0], hi = clampZ[1]; if (!v.held) { if (v.czT < lo) { v.czT += (lo - v.czT) * Math.min(1, dt * 7); v.vel *= .8; } if (v.czT > hi) { v.czT += (hi - v.czT) * Math.min(1, dt * 7); v.vel *= .8; } }
      const px = panX(); v.cxT = Math.max(-px, Math.min(px, v.cxT));
      const e = still.matches ? 1 : 1 - Math.exp(-dt * 10); v.cz += (v.czT - v.cz) * e; v.cx += (v.cxT - v.cx) * e; v.zoom += (v.zoomT - v.zoom) * e;
      const asp = W / H, k = Math.max(1, 1.2 / asp) * v.zoom, tilt = .9 + .1 * v.zoom;
      cam.position.set(v.cx, 10.5 * k * tilt, v.cz + 7.5 * k * (1.12 - .12 * v.zoom)); cam.lookAt(v.cx * .92, 0, v.cz - 2.2 * v.zoom);
      // the air darkens toward the boss
      const u = landU(v.cz - 4); bg.copy(BG[0]).lerp(BG[1], smooth(.3, .6, u)).lerp(BG[2], smooth(.62, 1, u)); sc.background.copy(bg); sc.fog.color.copy(bg);
      return k;
    },
    grab() { v.held = true; v.vel = v.velX = 0; v.lastMove = performance.now(); },
    release() { v.held = false; if (performance.now() - v.lastMove > 90) v.vel = v.velX = 0; v.vel = Math.max(-28, Math.min(28, v.vel)); v.velX = Math.max(-14, Math.min(14, v.velX)); },
    drag(dx, dy) {
      if (obj.walk) return; const s = .028 * Math.max(1, 700 / H) * v.zoom, now = performance.now(), dtm = Math.max(8, now - v.lastMove) / 1000; v.lastMove = now;
      const dz = -dy * s, dxx = -dx * s * .8; let nz = v.czT + dz; if (nz < clampZ[0] || nz > clampZ[1]) nz = v.czT + dz * .35; v.czT = nz; v.cxT += dxx;
      v.vel = v.vel * .4 + (dz / dtm) * .6; v.velX = v.velX * .4 + (dxx / dtm) * .6;
    },
    // a controller's right stick: moves the view without the fling a finger drag leaves behind
    nudge(dx, dy) { if (obj.walk) return; const s = .028 * Math.max(1, 700 / H) * v.zoom; v.czT = Math.max(clampZ[0], Math.min(clampZ[1], v.czT - dy * s)); v.cxT -= dx * s * .8; v.vel = v.velX = 0; },
    zoom(f) { if (obj.walk) return; v.zoomT = Math.max(clampZoom[0], Math.min(clampZoom[1], v.zoomT / f)); },
    tick(t) {
      // Calm effects (Settings > Accessibility): nothing pulses, bobs or kicks up dust; the warband still glides along the road
      const calm = !!(window.GameAccess && window.GameAccess.calm);
      if (calm) { rings.forEach(r => { r.scale.set(1, 1, 1); r.material.opacity = r.geometry.type === 'TorusGeometry' ? .85 : .14; }); badges.forEach(b => { b.position.y = b.userData.y0; if (b.userData.re) b.scale.set(1.45, 1.45, 1); }); }
      else rings.forEach(r => { if (r.geometry.type === 'TorusGeometry') { const s = 1 + .06 * Math.sin(t * 3); r.scale.set(s, s, 1); r.material.opacity = .6 + .35 * Math.sin(t * 3); } else r.material.opacity = .1 + .07 * Math.sin(t * 2.4); });
      if (!calm) badges.forEach(b => { if (b.userData.re) { b.position.y = b.userData.y0 + Math.sin(t * 2.2 + b.userData.k) * .12; const s = 1.45 + .07 * Math.sin(t * 3 + b.userData.k); b.scale.set(s, s, 1); } });
      if (chevMesh) { const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), sv = new THREE.Vector3(), up = new THREE.Vector3(0, 1, 0);
        chev.forEach((c, i) => { const k = (c.k + t * .9 / c.len) % 1, p = c.c.getPoint(k), tg2 = c.c.getTangent(k), fade = Math.min(1, k * 6, (1 - k) * 5);
          q.setFromAxisAngle(up, Math.atan2(tg2.x, tg2.z) + Math.PI); sv.setScalar(Math.max(.01, fade)); m4.compose(new THREE.Vector3(p.x, heightAt(p.x, p.z) + .08, p.z), q, sv); chevMesh.setMatrixAt(i, m4); }); chevMesh.instanceMatrix.needsUpdate = true; }
      for (let i = 0; i < NP; i++) { const s = pseed[i], tt = t * (s.ember ? .5 : .3) + s.k; const y = s.ember ? ((s.y + t * .5 + s.k) % 3.2) + .2 : s.y + Math.sin(tt * 1.7) * .3;
        ppos[i * 3] = s.x + Math.sin(tt) * .6; ppos[i * 3 + 1] = y; ppos[i * 3 + 2] = s.z + Math.cos(tt * .8) * .5; }
      pg.attributes.position.needsUpdate = true; motes.material.size = calm ? .15 : .14 + .04 * Math.sin(t * 2);
      if (selR.visible) { const s = calm ? 1 : 1 + .05 * Math.sin(t * 5); selR.scale.set(s, s, 1); }
      // the warband: idle sway, or walking a road
      const w = obj.walk; let moving2 = false;
      if (w) { if (w.t0 == null) w.t0 = t; const k = Math.min(1, (t - w.t0) / w.dur), e2 = k < .5 ? 2 * k * k : 1 - Math.pow(-2 * k + 2, 2) / 2, p = w.c.getPoint(e2), tg2 = w.c.getTangent(Math.min(.999, e2));
        party.position.set(p.x, heightAt(p.x, p.z) + .05, p.z); party.rotation.y = Math.atan2(tg2.x, tg2.z) + Math.PI; v.czT = p.z + 4.2 * v.zoom; v.cxT = p.x * .45; moving2 = k < 1;
        if (k >= 1 && !w.ended) { w.ended = t; party.position.copy(w.to).add(HERE); party.rotation.y = 0; }
        if (w.ended && t - w.ended > .35) { obj.walk = null; obj.busy = false; const cb = w.done; w.done = null; if (cb) cb(); } }
      const bob = moving2 && !calm; men.forEach((m, i) => { m.position.y = bob ? Math.abs(Math.sin(t * 11 + i * 2)) * .12 : 0; m.rotation.z = bob ? Math.sin(t * 11 + i * 2) * .08 : 0; });
      bearer.position.y = bob ? Math.abs(Math.sin(t * 11 + 1)) * .1 : 0; pring.visible = !moving2;
      dust.visible = !!w || dustP.some(d => d.age < .9);
      if (dust.visible) { for (let i = 0; i < NDUST; i++) { const d2 = dustP[i]; if (bob && d2.age > .9 && Math.random() < .12) { d2.x = party.position.x + (Math.random() - .5) * .6; d2.z = party.position.z + (Math.random() - .5) * .6; d2.y = party.position.y + .1; d2.age = 0; }
        d2.age += 1 / 60; d2.y += .006; dpos[i * 3] = d2.x; dpos[i * 3 + 1] = d2.age > .9 ? -9 : d2.y; dpos[i * 3 + 2] = d2.z; } dust.geometry.attributes.position.needsUpdate = true; }
      if (w && w.flash) { w.flash.material.opacity = Math.max(0, .9 - (t - (w.ended || t)) * 2.6); const s = 1 + (w.ended ? (t - w.ended) * 2.2 : 0); w.flash.scale.set(s, s, 1); }
    },
    sync(d2) { const p = d2.sel != null && Pz[d2.sel]; selR.visible = !!p; if (p) selR.position.set(p.x, .3, p.z);
      // bring the scouted stop into view, so the sheet over the bottom of the map doesn't cover it
      if (p && d2.sel !== obj.lastSel) { v.czT = Math.max(clampZ[0], Math.min(clampZ[1], p.z + 4.5 * v.zoom)); v.cxT = p.x * .45; v.vel = v.velX = 0; } obj.lastSel = d2.sel; },
    // walk the warband to a stop you can reach, then call done; false when there's no road to walk
    travel(id, done) {
      const from = at != null ? at : 'camp', c = curves[from + '>' + id]; if (!c || still.matches) return false;
      selR.visible = false; const flash = K.torus(1.25, .09, glow('#fff1b0', false, .9), Pz[id].x, .3, Pz[id].z); dyn(flash); sc.add(flash);
      obj.walk = { c: new THREE.QuadraticBezierCurve3(party.position.clone().setY(0), c.v1.clone(), c.v2.clone()), to: Pz[id], dur: Math.max(1.1, Math.min(2.2, c.getLength() / 3.4)), done, flash, t0: null };
      obj.busy = true; v.vel = v.velX = 0; return true;
    },
  };
  obj.sync(d); return obj;
}
function roundTree(s, hex) { const g = grp(); g.add(K.cyl(.13, .19, .9, P.bark, 'wood', 0, .45, 0, 6), K.ball(.78, hex, 'leaf', 0, 1.45, 0, 9, 7), K.ball(.5, hex, 'leaf', .42, 1.2, .2, 8, 6)); g.scale.setScalar(s * 1.1); return g; }
function deadTree(s, r) { const g = grp(); g.add(K.cyl(.1, .2, 1.6, '#3b2e2c', 'wood', 0, .8, 0, 5)); for (let i = 0; i < 3; i++) { const b = K.cyl(.04, .07, .8, '#3b2e2c', 'wood', 0, 1 + i * .25, 0, 4); b.rotation.set(0, i * 2.1 + r(), .9); b.position.x = Math.cos(i * 2.1) * .25; b.position.z = Math.sin(i * 2.1) * .25; g.add(b); } g.scale.setScalar(s * 1.2); return g; }
// the model for each kind of stop, on a stone platform ringed with small stones
function nodeProp(n) {
  const g = grp(), e = n.enemy, ef = e && e.factions ? e.factions[0] : 'Humans', fc = FCOL[ef] || P.red, r = seeded(Math.abs(hashId(n.id)) + 1);
  g.add(K.cyl(1.0, 1.1, .22, P.stone, 'stone', 0, .1, 0, 16), K.cyl(.88, .95, .06, '#cfc3ab', 'stone', 0, .24, 0, 16));
  for (let i = 0; i < 9; i++) { const a = i / 9 * Math.PI * 2 + r(); const s = K.box(.2, .12 + r() * .06, .16, P.stoneD, 'stone', Math.sin(a) * 1.04, .14, Math.cos(a) * 1.04); s.rotation.y = a; g.add(s); }
  const pennant = (x, z, hex, h = 1.1) => g.add(K.cyl(.025, .03, h, P.woodD, 'wood', x, .25 + h / 2, z, 5), K.box(.34, .22, .02, hex, 'cloth', x + .18, .25 + h - .13, z));
  if (n.type === 'battle') {
    g.add(tent(fc, .78)); g.children[g.children.length - 1].position.set(-.1, .24, -.1);
    for (const s of [-1, 1]) { const sw = grp(.55 * s + .1, .26, .5); sw.rotation.set(0, 0, s * .5); sw.add(K.box(.06, .7, .02, P.steel, 'metal', 0, .38, 0), K.box(.22, .05, .05, P.gold, 'metal', 0, .05, 0)); g.add(sw); }
    g.add(K.rbox(.36, .28, .3, P.wood, 'wood', .6, .38, -.35, .03)); pennant(-.6, .45, fc);
  } else if (n.type === 'elite') {
    g.add(tent('#3a2a30', .9)); g.children[g.children.length - 1].position.y = .24;
    for (let i = 0; i < 10; i++) { const a = i / 10 * Math.PI * 2; if (Math.cos(a) > .8) continue; const s = K.cone(.06, .55, P.woodD, 'wood', Math.sin(a) * .85, .5, Math.cos(a) * .85, 5); s.rotation.set(Math.cos(a) * .35, 0, -Math.sin(a) * .35); g.add(s); }
    g.add(K.cyl(.05, .06, 1.6, P.woodD, 'wood', .55, 1.0, .35, 6), K.ball(.2, P.bone, 'skin', .55, 1.9, .35)); for (const s of [-1, 1]) { const h = K.cone(.06, .3, P.bone, 'wood', .55 + s * .2, 2.05, .35, 5); h.rotation.z = -s * .7; g.add(h); }
    g.add(K.box(.04, .5, .36, fc, 'cloth', .55, 1.4, .55), M(new THREE.SphereGeometry(.06, 6, 4), glow('#ff5a3a'), .48, 1.93, .52), M(new THREE.SphereGeometry(.06, 6, 4), glow('#ff5a3a'), .62, 1.93, .52));
  } else if (n.type === 'boss') {
    const s = 1.2; g.add(K.cyl(1.5, 1.9, .8, '#4a3e3c', 'stone', 0, .3, 0, 9), K.rbox(1.6 * s, 1.1 * s, 1.4 * s, '#5a5260', 'stone', 0, .8 + .55 * s, 0, .05));
    for (const x of [-1, 1]) for (const z of [-1, 1]) g.add(K.cyl(.28 * s, .34 * s, 1.9 * s, '#5a5260', 'stone', x * .8 * s, .8 + .95 * s, z * .7 * s, 8), K.cone(.4 * s, .6 * s, P.red, 'roof', x * .8 * s, .8 + 2.2 * s, z * .7 * s, 8));
    g.add(K.rbox(.42, .65, .06, P.ink, 'wood', 0, .8 + .33, .72 * s + .02, .02), K.gem(.24, glow('#ff6a4a'), 0, .8 + 1.75 * s, 0), K.torus(1.75, .07, glow('#ff6a2a'), 0, .72, 0));
    for (let i = 0; i < 4; i++) { const a = i / 4 * Math.PI * 2 + .4; g.add(K.cone(.08, .5, '#2a2022', 'stone', Math.sin(a) * 1.4, .9, Math.cos(a) * 1.4, 4)); }
  } else if (n.type === 'midboss') { // the mid-run boss: a dark keep on a raised mound, smaller than the boss's fortress
    g.add(K.cyl(1.25, 1.5, .5, '#5a4a44', 'stone', 0, .2, 0, 9), K.rbox(1.1, 1.3, 1.1, '#5d5560', 'stone', 0, .45 + .65, 0, .05));
    for (let i = 0; i < 4; i++) { const a = i / 4 * Math.PI * 2 + Math.PI / 4; g.add(K.box(.24, .26, .24, '#5d5560', 'stone', Math.sin(a) * .42, 1.88, Math.cos(a) * .42)); }
    g.add(K.cyl(.05, .06, 1.1, P.woodD, 'wood', 0, 2.3, 0, 5), K.box(.5, .32, .02, fc, 'cloth', .26, 2.65, 0), K.rbox(.36, .55, .06, P.ink, 'wood', 0, .45 + .28, .56, .02));
    g.add(K.gem(.16, glow('#ff6a4a'), 0, 1.45, .58), K.torus(1.4, .05, glow('#ff6a2a'), 0, .47, 0));
  } else if (n.type === 'camp') { // the camp before the boss: two tents round a fire
    for (const [x, z, ry] of [[-.5, -.35, .5], [.5, -.4, -.5]]) { const t = tent(TEAM[0].main, .6); t.position.set(x, .24, z); t.rotation.y = ry; g.add(t); }
    const f = fire(); f.position.set(0, .26, .4); g.add(f, K.rbox(.4, .22, .22, P.wood, 'wood', .65, .36, .45, .03));
  } else if (n.type === 'shop') {
    const st = stall(P.red, .45); st.position.y = .24; g.add(st, K.cyl(.16, .14, .34, P.wood, 'wood', .75, .41, .45, 8), K.cyl(.16, .14, .34, P.wood, 'wood', -.75, .41, .5, 8), K.ball(.12, P.gold, 'metal', -.75, .62, .5, 8, 6));
    const l = lantern(); l.position.set(.65, .9, -.45); g.add(l);
  } else if (n.type === 'event') {
    for (let i = 0; i < 5; i++) { const a = i / 5 * Math.PI * 2 + .4; const s = K.rbox(.24, .95 - .12 * (i % 3), .18, P.rock, 'stone', Math.sin(a) * .62, .7, Math.cos(a) * .62, .05); s.rotation.y = a; g.add(s); }
    g.add(K.cyl(.22, .26, .14, P.stoneD, 'stone', 0, .31, 0, 8), K.gem(.17, glow('#c9b6ff'), 0, .7, 0), K.torus(.5, .03, glow('#b9a4e6'), 0, .27, 0));
  } else if (n.type === 'upgrade') {
    const a = anvil(.7); a.position.set(-.1, .24, .1); g.add(a, K.rbox(.55, .6, .5, P.stoneD, 'stone', .55, .54, -.35, .04), M(new THREE.BoxGeometry(.3, .18, .05), glow('#ff9a3c'), .55, .5, -.09), K.cyl(.1, .12, .7, P.stoneD, 'stone', .6, 1.1, -.45, 6));
  }
  return g;
}
// WAR TABLE: the scouting report on a map table; your loadout as miniatures on the near side
function sWar(d) {
  const sc = baseScene('#2c211b', [18, 40], .8), e = d.enemy || {};
  sc.add(plane(18, 11, groundMat('#7a5232', 'wood', 6, 4), 0));
  const cloth = plane(12, 7.2, new THREE.MeshLambertMaterial({ map: ptex('#e2cfa3', 'parch', 2, 1) }), .01); cloth.rotation.z = .03; sc.add(cloth);
  const route = plane(.25, 7, new THREE.MeshBasicMaterial({ color: '#9a2a20', transparent: true, opacity: .55 }), .02); route.rotation.z = -.5; sc.add(route);
  const et = tower(1, .3); et.position.set(3.4, 0, -2.2); sc.add(et, blob(.7, 3.4, -2.2));
  if (e.towerHp) { const lab = label(fmt(e.towerHp) + ' life', { h: .4 }); lab.position.set(3.4, 2.75, -2.2); sc.add(lab); }
  (e.factions || []).forEach((f, i) => { const b = banner(FCOL[f] || P.red, f, 1.3, .55); b.position.set(-4.4 + i * 1.25, 0, -2.6); sc.add(b, blob(.3, -4.4 + i * 1.25, -2.6)); });
  const stones = grp(); (e.elements || []).forEach((el, i) => {
    const x = -4.6 + i * 1.05; stones.add(K.rbox(.6, .22, .45, P.rock, 'stone', x, .11, -1.15, .08));
    const c = document.createElement('canvas'); c.width = c.height = 64; const g = c.getContext('2d'); g.translate(8, 8); g.scale(2, 2); g.strokeStyle = ECOL[el] || '#fff'; g.lineWidth = 2.6; g.lineCap = g.lineJoin = 'round'; if (GLY[el]) g.stroke(new Path2D(GLY[el]));
    const tx = new THREE.CanvasTexture(c); const dec = plane(.4, .4, new THREE.MeshBasicMaterial({ map: tx, transparent: true, toneMapped: false, depthWrite: false }), .235, x, -1.15); dec.userData.dyn = true; sc.add(dec);
  }); bake(stones); sc.add(stones);
  for (let i = 0; i < (e.kinds || 0); i++) { const x = -4.6 + (i % 8) * .8, z = .05; sc.add(K.cyl(.3, .3, .08, P.woodD, 'wood', x, .04, z, 14)); const q = label('?', { h: .32, fs: 40 }); q.position.set(x, .32, z); sc.add(q); }
  if (e.startLevel > 1) { const l = label('Lv ' + e.startLevel, { h: .32 }); l.position.set(-4.6 + Math.min(e.kinds || 0, 8) * .8 + .2, .35, .05); sc.add(l); }
  const N = CFG.loadout || 6, gap = Math.min(1.5, 9 / N), x0 = -gap * (N - 1) / 2;
  const slots = grp(); for (let i = 0; i < N; i++) slots.add(K.cyl(.55, .6, .05, '#5a3d25', 'wood', x0 + i * gap, .03, 2.4, 18)); bake(slots); sc.add(slots);
  const minis = grp(); sc.add(minis); const picks = [];
  const candles = []; for (const [x, z] of [[-7.5, -4], [7.4, -3.8], [-7.6, 4.1], [7.5, 4.2]]) { const c = grp(x, 0, z); c.add(K.cyl(.14, .16, .5, P.cream, 'cloth', 0, .25, 0, 8)); const fl = M(new THREE.ConeGeometry(.08, .22, 6), glow('#ffd06a'), 0, .62, 0); fl.userData.dyn = true; c.add(fl); sc.add(c); candles.push(fl); }
  const pl = new THREE.PointLight('#ffb25a', 30, 14); pl.position.set(0, 4, 1); sc.add(pl);
  const obj = { sc, picks, v: view({ tz: .2, dist: 12, el: 58, range: 22, sway: 3, fitW: 1.25 }),
    sync(d2) { clearG(minis); picks.length = 0; (d2.picks || []).slice(0, N).forEach((def, i) => { const m = mini(def, { team: 0 }); m.scale.setScalar(Math.min(.95, 1.4 / Math.max(def.w, def.h))); m.position.set(x0 + i * gap, .05, 2.4); m.userData.pick = i; minis.add(m); picks.push(m); }); },
    tick(t) { candles.forEach((c, i) => { c.scale.y = 1 + Math.sin(t * 11 + i * 3) * .15; }); } };
  obj.sync(d); return obj;
}

// BUILD BOARD: your base as a carved stone board in front of your tower; grass where you can build, rubble where it's locked
// rule relic markers (Evan, 2026-12-18: "Markers only"): the relic's own icon on a dark round badge, floating over each
// building it affects. Icons come from run-ui.js (window.RelicIcons); textures are kept for the whole session.
const relicTex = new Map();
function relicMat(id) {
  if (relicTex.has(id)) return relicTex.get(id);
  const c = document.createElement('canvas'); c.width = c.height = 96; const x = c.getContext('2d');
  const disc = () => { x.clearRect(0, 0, 96, 96); x.fillStyle = '#1d1822'; x.strokeStyle = '#d9b45a'; x.lineWidth = 5; x.beginPath(); x.arc(48, 48, 44, 0, Math.PI * 2); x.fill(); x.stroke(); };
  disc();
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.userData.keep = true;
  const m = new THREE.SpriteMaterial({ map: t, toneMapped: false, depthTest: false }); m.userData.keep = true;
  const svg = window.RelicIcons && window.RelicIcons[id];
  if (svg) { const im = new Image(); im.onload = () => { disc(); x.drawImage(im, 18, 18, 60, 60); t.needsUpdate = true; };
    im.src = 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 20 20" width="120" height="120">' + svg + '</svg>'); }
  relicTex.set(id, m); return m;
}
function relicBadge(id, s = .4) { const sp = new THREE.Sprite(relicMat(id)); sp.scale.set(s, s, 1); sp.renderOrder = 6; sp.userData.dyn = true; return sp; }
// the build board itself (slab, tiles, buildings, gold mine), with nothing around it: the build screen sets it in its own
// scene, and the battle lane sets it behind your tower (Evan: "One battlefield", 2026-12-18). Centred on the origin, 1 unit per tile.
function basePiece(d) {
  const gw = d.gw || 5, gh = d.gh || 5, TX = x => x - (gw - 1) / 2, TZ = y => y - (gh - 1) / 2, g = grp();
  // the board: a bevelled slab with a darker carved rim and brass caps on the corners
  const slab = grp(); slab.add(K.rbox(gw + .9, .5, gh + .9, P.stoneD, 'stone', 0, .25, 0, .1), K.rbox(gw + .3, .06, gh + .3, '#6e6458', 'stone', 0, .5, 0, .03));
  for (const sx of [-1, 1]) for (const sz of [-1, 1]) slab.add(K.cyl(.16, .2, .14, P.gold, 'metal', sx * (gw / 2 + .3), .55, sz * (gh / 2 + .3), 10));
  bake(slab); g.add(slab);
  const tiles = grp(); g.add(tiles);
  const glows = [], frames = [];
  for (let y = 0; y < gh; y++) for (let x = 0; x < gw; x++) {
    const gl = plane(.9, .9, new THREE.MeshBasicMaterial({ color: '#ffd77a', transparent: true, opacity: 0, depthWrite: false }), .62, TX(x), TZ(y)); gl.userData.cell = x + ',' + y; gl.userData.pick = 'c' + x + ',' + y; gl.userData.dyn = true; g.add(gl); glows.push(gl);
    const fr = grp(TX(x), .63, TZ(y)); fr.userData.dyn = true; const fm = new THREE.MeshBasicMaterial({ color: '#ffe9a8', transparent: true, opacity: 0, depthWrite: false, toneMapped: false });
    for (const [w, dd, ox, oz] of [[.9, .04, 0, -.43], [.9, .04, 0, .43], [.04, .9, -.43, 0], [.04, .9, .43, 0]]) fr.add(M(new THREE.BoxGeometry(w, .02, dd), fm, ox, 0, oz));
    fr.userData.cell = x + ',' + y; g.add(fr); frames.push(fr);
  }
  const mine = grp(TX(0) - 2.3, 0, TZ(gh - 1) - 1);
  mine.add(K.rbox(1.6, 1.2, 1, '#8f8372', 'stone', 0, .6, -.3, .06), M(new THREE.BoxGeometry(.7, .75, .05), glow('#2a1d14'), 0, .38, .21), K.box(.12, .9, .12, P.woodD, 'wood', -.4, .45, .25), K.box(.12, .9, .12, P.woodD, 'wood', .4, .45, .25), K.box(1, .12, .14, P.woodD, 'wood', 0, .92, .25));
  mine.add(K.rbox(.6, .3, .4, '#55545c', 'metal', .1, .3, .8, .04)); for (let i = 0; i < 5; i++) mine.add(K.ball(.1, P.gold, 'metal', -.05 + i * .07, .5, .8)); bake(mine); g.add(mine);
  let ml = null;
  const holder = grp(); g.add(holder); const sel = grp(); g.add(sel); const marks = grp(); g.add(marks);
  const picks = []; let taken = {}, placing = false;
  const piece = { g, picks, gw, gh, mine: mine.position.clone(),
    sync(d2) {
      // tiles are rebuilt each time: tiles unlock between rounds, and placed buildings pave their tiles
      [tiles, holder, sel, marks].forEach(clearG); picks.length = 0;
      const unl = d2.unlocked || {}, occ = {}; (d2.placed || []).forEach(p => shapeTiles(p.def, p.rot).forEach(c => { occ[(p.x + c[0]) + ',' + (p.y + c[1])] = p.uid || 1; })); taken = occ; placing = !!d2.placing;
      const tg = grp(), rr = seeded(5);
      for (let y = 0; y < gh; y++) for (let x = 0; x < gw; x++) {
        const k = x + ',' + y, X = TX(x), Z = TZ(y);
        if (occ[k]) tg.add(K.rbox(.94, .07, .94, '#b8aa90', 'stone', X, .54, Z, .025));
        else if (unl[k]) { tg.add(K.rbox(.94, .08, .94, P.grass, 'leaf', X, .54, Z, .03)); for (let i = 0; i < 3; i++) tg.add(K.cone(.035, .1 + rr() * .06, i % 2 ? P.leaf2 : P.leaf, 'leaf', X + (rr() - .5) * .7, .62, Z + (rr() - .5) * .7, 4)); }
        else { tg.add(K.rbox(.94, .1, .94, '#5c5560', 'stone', X, .55, Z, .03)); for (let i = 0; i < 2; i++) { const m = rock(.28 + rr() * .2, '#6e6874', rr); m.position.set(X + (rr() - .5) * .55, .62, Z + (rr() - .5) * .55); tg.add(m); } }
      }
      bake(tg); tiles.add(tg);
      (d2.placed || []).forEach(p => {
        const m = mini(p.def, { team: 0, lv: p.level, rot: p.rot, path: p.path }); m.position.set(TX(p.x) + (p.w - 1) / 2, .58, TZ(p.y) + (p.h - 1) / 2); m.userData.pick = 'b' + p.uid; m.userData.uid = p.uid; const top = Math.max(1.2, Math.min(2.6, .58 + (m.userData.top || 1))) + .3, tiles = shapeTiles(p.def, p.rot).map(c => [p.x + c[0], p.y + c[1]]); holder.add(m); picks.push(m);
        if ((p.marks || []).length) {
          // over its tile nearest the middle: a corner of the box around its shape may be empty
          const mx = p.x + (p.w - 1) / 2, my = p.y + (p.h - 1) / 2, [bx, by] = tiles.slice().sort((a, b) => Math.hypot(a[0] - mx, a[1] - my) - Math.hypot(b[0] - mx, b[1] - my))[0];
          p.marks.forEach((id, i) => { const bd = relicBadge(id); bd.position.set(TX(bx) + .28 - i * .42, top, TZ(by) - .25); bd.userData.bob = i; bd.userData.y0 = top; marks.add(bd); }); }
        if (d2.sel === p.uid) { const gm = glow('#ffd77a'); for (const b of edgeBars(tiles, 0, .07)) sel.add(M(new THREE.BoxGeometry(b.w, .07, b.d), gm, TX(b.x), .64, TZ(b.z))); }
      });
      picks.push(...glows);
      const ok = new Set(d2.ok || []); glows.forEach(gl => { gl.userData.ok = ok.has(gl.userData.cell); }); frames.forEach(f => { f.userData.ok = ok.has(f.userData.cell); f.visible = f.userData.ok; });
      // Mixed Ranks Pennant lifts the whole army, so it gets one flag on the back corner of the board with its bonus
      if (d2.pennant) { const cx = -(gw / 2 + .3), cz = -(gh / 2 + .3), pole = grp(cx, .55, cz); pole.add(K.cyl(.035, .035, 1.1, P.woodD, 'wood', 0, .55, 0, 6)); marks.add(pole);
        const bd = relicBadge('r_pennant', .5); bd.position.set(cx, 1.4, cz); marks.add(bd);
        const pl = label('+' + d2.pennant.pct + '%', { h: .3 }); pl.position.set(cx, 1.85, cz); marks.add(pl); }
      if (ml) { g.remove(ml); ml.material.map.dispose(); ml.material.dispose(); }
      ml = label('Gold mine Lv ' + (d2.mine || 0), { h: .36 }); ml.position.set(mine.position.x, 1.75, mine.position.z); g.add(ml);
    },
    tick(t) { marks.children.forEach(m => { if (m.userData.bob != null) m.position.y = m.userData.y0 + .05 * Math.sin(t * 2.4 + m.userData.bob); });
      const a = .22 + .16 * Math.sin(t * 4); glows.forEach(gl => { gl.material.opacity = gl.userData.ok ? a : 0; }); frames.forEach(f => { if (f.visible) f.children[0].material.opacity = .55 + .4 * Math.sin(t * 4); }); sel.children.forEach(c => { c.scale.y = 1 + .5 * Math.sin(t * 5); }); },
    // what a tap picks, from everything under it, nearest first ('c' tiles, 'b' buildings): the building whose tile is under it, so one
    // behind another can be picked and a notch or hole belongs to whatever stands in it; off the tiles, the model that was tapped.
    // While a building is being placed only the tiles count.
    resolve(hits) { const c = hits.find(p => p[0] === 'c'); if (placing) return c || null; const uid = c && taken[c.slice(1)]; return uid ? 'b' + uid : hits[0] || null; },
    // a building that just sent out units gives a little hop (the battle lane calls this)
    hop(uid, t) { for (const m of holder.children) if (m.userData.uid === uid) m.userData.hop = t; },
    hops(t) { for (const m of holder.children) { const h = m.userData.hop; if (h == null) continue; const k = (t - h) / .35; if (k >= 1 || k < 0) { m.scale.set(1, 1, 1); m.userData.hop = null; } else { const s = Math.sin(k * Math.PI); m.scale.set(1 + s * .06, 1 + s * .14, 1 + s * .06); } } },
    // everything that moves, for a scene other than the build screen's (flags, flames, glowing tiles, hops)
    frame(t) { piece.tick(t); animate(g, t); piece.hops(t); },
    dispose() { if (piece.ghostDrop) piece.ghostDrop(); freeObj(g); },
    ghost: null,
  };
  // the placement ghost (Evan, 2026-12-19: "When placing a building have a ghost of the building like in an rts"): a see-through
  // copy of the building's own model at the chosen turn, snapped to the tiles, with its shape's tiles filled and outlined and its price over it.
  // Green-tinted where a tap would place it, red where it can't go (taken, locked, off the board or too dear). Purely local visuals.
  // o: null to hide, or { def, x, y, w, h, rot, lv, ok, cost, afford }
  const ghG = grp(); ghG.visible = false; g.add(ghG);
  const GOK = new THREE.Color('#6fe08a'), GNO = new THREE.Color('#ff5a4a');
  const ghFillM = new THREE.MeshBasicMaterial({ color: GOK, transparent: true, opacity: .32, depthWrite: false, toneMapped: false });
  const ghLineM = new THREE.MeshBasicMaterial({ color: GOK, transparent: true, opacity: .95, depthWrite: false, toneMapped: false });
  const ghFoot = [ghFillM, ghLineM].map(m => { const o = M(new THREE.BufferGeometry(), m); o.renderOrder = 7; o.userData.dyn = true; ghG.add(o); return o; }); // the tiles, and the line round them
  function ghTiles(def, rot, w, h) {
    const cells = shapeTiles(def, rot), ox = (w - 1) / 2, oz = (h - 1) / 2, at = (g, x, y, z) => g.translate(x - ox, y, z - oz);
    const geo = [tileRects(cells, .02).map(([x0, z0, x1, z1]) => at(new THREE.PlaneGeometry(x1 - x0, z1 - z0).rotateX(-Math.PI / 2), (x0 + x1) / 2, .655, (z0 + z1) / 2)),
      edgeBars(cells, 0, .07).map(b => at(new THREE.BoxGeometry(b.w, .06, b.d), b.x, .66, b.z))];
    ghFoot.forEach((o, i) => { o.geometry.dispose(); o.geometry = mergeGeometries(geo[i]); geo[i].forEach(g => g.dispose()); });
  }
  let ghKey = '', ghModel = null, ghMats = [], ghLabel = null, ghLabelKey = '', ghState = null;
  function ghDropModel() { if (!ghModel) return; ghG.remove(ghModel); ghMats.forEach(m => m.dispose()); ghMats = []; ghModel = null; ghKey = ''; ghState = null; }
  function ghDropLabel() { if (!ghLabel) return; ghG.remove(ghLabel); ghLabel.material.map.dispose(); ghLabel.material.dispose(); ghLabel = null; ghLabelKey = ''; }
  piece.ghost = o => {
    if (!o || !o.def) { if (ghG.visible) { ghG.visible = false; ghState = null; } return; }
    const w = o.w || o.def.w || 1, h = o.h || o.def.h || 1, lv = o.lv || 1, key = o.def.id + '|' + (o.rot || 0) + '|' + lv;
    if (key !== ghKey) {
      ghDropModel();
      ghTiles(o.def, o.rot, w, h);
      const m = mini(o.def, { team: 0, lv, rot: o.rot, noGuard: true }), seen = new Map();
      // its own see-through copies of the shared materials (the shared ones, and their textures, stay untouched)
      m.traverse(x => { if (!x.material) return; const one = mt => { let c = seen.get(mt); if (!c) { c = mt.clone(); delete c.userData.keep; if (mt.onBeforeCompile) { c.onBeforeCompile = mt.onBeforeCompile; c.customProgramCacheKey = mt.customProgramCacheKey; } c.transparent = true; c.opacity = Math.min(c.opacity, .55); c.userData.c0 = c.color ? c.color.clone() : null; seen.set(mt, c); ghMats.push(c); } return c; };
        x.material = Array.isArray(x.material) ? x.material.map(one) : one(x.material); x.renderOrder = 8; });
      ghModel = m; ghKey = key; ghG.add(m);
    }
    const ok = !!o.ok, cx = TX(o.x) + (w - 1) / 2, cz = TZ(o.y) + (h - 1) / 2;
    ghModel.position.set(cx, .6, cz);
    if (ghState !== ok) { ghState = ok; const tint = ok ? GOK : GNO; ghMats.forEach(c => { if (c.userData.c0) c.color.copy(c.userData.c0).lerp(tint, ok ? .4 : .6); }); ghFillM.color.copy(tint); ghLineM.color.copy(tint); }
    ghFoot.forEach(f => f.position.set(cx, 0, cz));
    if (o.cost != null) {
      const lk = o.cost + '|' + (o.afford !== false);
      if (lk !== ghLabelKey) { ghDropLabel(); ghLabel = label(o.cost + ' gold', { h: .34, color: o.afford !== false ? '#f8dc93' : '#ff8a7a' }); ghLabel.renderOrder = 9; ghLabelKey = lk; ghG.add(ghLabel); }
      let top = ghModel.userData.top; if (!(top > 0)) top = 1; ghLabel.position.set(cx, .6 + Math.min(2.6, top) + .45, cz);
    } else ghDropLabel();
    ghG.visible = true;
  };
  piece.ghostDrop = () => { ghDropModel(); ghDropLabel(); ghG.visible = false; ghState = null; };
  // a soft pulse on the ghost's footprint; still with Calm effects or reduced motion
  const tick0 = piece.tick;
  piece.tick = t => { tick0(t); if (ghG.visible) ghFillM.opacity = calm() ? .32 : .26 + .1 * Math.sin(t * 4); };
  piece.sync(d); return piece;
}
function sBoard(d) {
  const gw = d.gw || 5, gh = d.gh || 5, sc = baseScene('#c7b48c', [26, 60]), TX = x => x - (gw - 1) / 2, TZ = y => y - (gh - 1) / 2;
  sc.add(plane(90, 90, groundMat(P.grass, 'grass', 18, 18)));
  const backZ = TZ(0) - 3.4;
  sc.add(plane(3.6, 40, groundMat(P.dirt, 'dirt', 1, 10), .012, 0, backZ - 20), plane(1.4, 2.8, groundMat(P.dirt, 'dirt', 1, 2), .011, 0, TZ(0) - 1.6));
  const tw = tower(0, .55); tw.position.set(0, 0, backZ); sc.add(tw, blob(1.4, 0, backZ));
  let tl = null;
  const piece = basePiece(d); sc.add(piece.g);
  const r0 = seeded(11); for (const [x, z, s] of [[TX(gw - 1) + 2.6, TZ(1), 1], [TX(gw - 1) + 2.2, TZ(gh - 1) + .6, .8], [TX(0) - 2.8, TZ(0) - .6, .9]]) { const t = tree(s); t.position.set(x, 0, z); sc.add(t, blob(1, x, z)); }
  const deco = grp(); for (let i = 0; i < 6; i++) { const m = rock(.5 + r0() * .5, P.rock, r0); m.position.set((r0() - .5) * 14, .05, TZ(gh - 1) + 2 + r0() * 3); deco.add(m); } bake(deco); sc.add(deco);
  const obj = { sc, picks: piece.picks, v: view({ ty: .2, tz: .1, dist: 9.6 * Math.max(1, Math.max(gw, gh) / 5), el: 52, range: 26, sway: 2, fitW: 1.15 }),
    sync(d2) {
      piece.sync(d2);
      if (tl) { sc.remove(tl); tl.material.map.dispose(); tl.material.dispose(); }
      tl = label('Tower Lv ' + (d2.towerLvl || 0), { h: .36 }); tl.position.set(0, 4.7, backZ); sc.add(tl);
    },
    tick: t => piece.tick(t), ghost: o => piece.ghost(o), resolve: hits => piece.resolve(hits) };
  obj.sync(d); return obj;
}

// REPORT: the field after the fight. A fallen tower is a ruin; the enemy's base is revealed as the fog lifts.
function sReport(d) {
  const sc = baseScene('#b8a27e', [22, 50]), gw = d.gw || 5, gh = d.gh || 5;
  sc.add(plane(80, 80, groundMat(P.grass, 'grass', 16, 16)));
  const left = grp(-3.4, 0, 2), r = seeded(9);
  if (d.ruin != null) { const t = tower(d.ruin, .5); t.rotation.set(.25, 0, .18); t.position.y = -.6; left.add(t); const rub = grp(); for (let i = 0; i < 14; i++) { const m = rock(.6 + r() * .7, P.stone, r); m.position.set((r() - .5) * 3, .1, (r() - .5) * 2.4); rub.add(m); } bake(rub); left.add(rub); }
  else { const t = tower(0, .5); left.add(t, blob(1.2)); }
  sc.add(left);
  const smoke = []; if (d.ruin != null) for (let i = 0; i < 5; i++) { const s = M(new THREE.SphereGeometry(.4, 8, 6), new THREE.MeshLambertMaterial({ color: '#6a6068', transparent: true, opacity: .5, depthWrite: false })); s.userData.k = i / 5; s.userData.dyn = true; sc.add(s); smoke.push(s); }
  // the winner's banners planted by the fallen tower
  if (d.ruin != null) { const win = 1 - d.ruin, fac = win === 1 ? (d.foeFaction || 'Demons') : 'Humans'; for (const [x, z] of [[-1.6, 3.2], [-5.2, .6]]) { const b = banner(TEAM[win].main, fac, 1.5, .6); b.position.set(x, 0, z); sc.add(b); } }
  const board = grp(2.6, 0, -1.6); const bs = grp(); bs.add(K.rbox(gw + .6, .4, gh + .6, P.stoneD, 'stone', 0, .2, 0, .08));
  for (let y = 0; y < gh; y++) for (let x = 0; x < gw; x++) bs.add(K.rbox(.94, .06, .94, '#6f8a4a', 'leaf', x - (gw - 1) / 2, .43, y - (gh - 1) / 2, .02)); bake(bs); board.add(bs);
  (d.placed || []).forEach(p => { const m = mini(p.def, { team: 1, lv: p.level, rot: p.rot, path: p.path }); m.position.set(p.x - (gw - 1) / 2 + (p.w - 1) / 2, .45, p.y - (gh - 1) / 2 + (p.h - 1) / 2); board.add(m); });
  const fl = label('Enemy base', { h: .4 }); fl.position.set(0, 1.9, -gh / 2 - .2); board.add(fl); board.scale.setScalar(Math.min(1, 5 / Math.max(gw, gh))); sc.add(board);
  const fogs = []; for (let i = 0; i < 6; i++) { const f = M(new THREE.SphereGeometry(1.4, 10, 8), new THREE.MeshLambertMaterial({ color: '#e8e2d8', transparent: true, opacity: .8, depthWrite: false }), 2.6 + (i % 3 - 1) * 1.8, 1, -1.6 + (i < 3 ? -1 : 1) * 1.4); f.scale.y = .6; f.userData.dyn = true; sc.add(f); fogs.push(f); }
  scatter(sc, 40, 11, (x, z) => x * x + z * z > 60, [-22, 22, -22, 10]); const t0 = performance.now();
  return { sc, picks: [], v: view({ ty: .5, tx: 1, dist: 13, el: 36, az: 8, range: 25, sway: 4, fitW: 1.3 }),
    tick(t) { const k = still.matches ? 1 : Math.min(1, (performance.now() - t0) / 2600); fogs.forEach((f, i) => { f.material.opacity = .8 * (1 - k); f.position.y = 1 + k * 2 + i * .1; f.visible = k < 1; });
      smoke.forEach(s => { const c = (t * .25 + s.userData.k) % 1; s.position.set(-3.2 + c * .5, 1.2 + c * 2.4, 2); s.scale.setScalar(.5 + c * 1.2); s.material.opacity = .5 * (1 - c); }); } };
}

// REWARDS: each offered building turns on a pedestal, the rim in its rarity colour
function sSpoils(d) {
  const sc = baseScene('#2a2230', [16, 34], .85);
  sc.add(plane(40, 30, groundMat('#6b6370', 'stone', 10, 8), 0));
  const wall = grp(); for (let i = -3; i <= 3; i++) { wall.add(K.rbox(1, 5, 1, '#5a5260', 'stone', i * 3.2, 2.5, -6.5, .05)); if (i < 3) wall.add(K.box(2.2, 1, .6, '#4a4350', 'stone', i * 3.2 + 1.6, 4.6, -6.6)); } wall.add(K.box(24, 6, .4, '#3d3644', 'stone', 0, 3, -7.2)); bake(wall); sc.add(wall);
  for (const x of [-6.4, 6.4]) { const b = grp(x, 0, -4); b.add(K.cyl(.2, .3, 1.2, '#55545c', 'metal', 0, .6, 0, 8), K.cyl(.5, .3, .3, '#55545c', 'metal', 0, 1.3, 0, 10)); const f = fire(); f.position.y = 1.35; b.add(f); sc.add(b); }
  const pl = new THREE.PointLight('#ffcf8a', 45, 18); pl.position.set(0, 5, 2); sc.add(pl);
  const peds = grp(); sc.add(peds); const items = [], picks = [];
  const obj = { sc, picks, v: view({ ty: 1, tz: -.5, dist: 10, el: 22, range: 22, sway: 3, fitW: 1.35 }),
    sync(d2) {
      clearG(peds); items.length = 0; picks.length = 0; const defs = d2.defs || [], n = defs.length, arc = n > 3 ? .36 : .55; obj.v.dist = n > 3 ? 15 : 10.5;
      defs.forEach((def, i) => {
        const a = (i - (n - 1) / 2) * arc, x = Math.sin(a) * 6.5, z = -Math.cos(a) * 6.5 + 5.2, g = grp(x, 0, z), base = grp();
        base.add(K.cyl(.75, .9, 1.0, '#7a7280', 'stone', 0, .5, 0, 12), K.torus(.78, .06, mat(RCOL[def.rarity] || RCOL.Bronze, 'metal'), 0, 1.0, 0), K.cyl(.85, .85, .1, '#5a5260', 'stone', 0, 1.05, 0, 12)); bake(base); g.add(base);
        const m = mini(def, {}); m.position.y = 1.1; m.scale.setScalar(Math.min(1.15, 1.95 / Math.max(def.w, def.h))); m.userData.dyn = true; g.add(m);
        const shaft = M(new THREE.CylinderGeometry(.6, 1.0, 4, 14, 1, true), new THREE.MeshBasicMaterial({ color: '#ffe2a0', transparent: true, opacity: .09, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending }), 0, 3, 0); shaft.userData.dyn = true; g.add(shaft);
        g.userData.pick = i; g.lookAt(0, 0, 8); peds.add(g); items.push({ g, m, shaft, i }); picks.push(g);
      });
      obj.sel = d2.sel;
    },
    tick(t) { items.forEach(it => { const on = obj.sel === it.i; it.m.rotation.y = t * .5 + it.i; it.m.position.y = 1.1 + (on ? .25 + Math.sin(t * 3) * .05 : 0); it.shaft.material.opacity = on ? .22 : .08; }); } };
  obj.sync(d); return obj;
}

// MARKET: a merchant stall; every item for sale sits on the counter or the crates with its price on a tag
function sMarket(d) {
  const sc = baseScene('#cdbb92', [22, 50]);
  sc.add(plane(60, 60, groundMat('#a89a86', 'stone', 16, 16), 0));
  const st = stall(P.red, 1.55); st.position.set(0, 0, -.6); sc.add(st);
  const back = grp(); for (const [x, z, s, c] of [[-6, -5, 1, '#7a2f3a'], [6.5, -4.5, 1.1, '#2E8B57'], [-8, 1, .9, '#3F6FB5']]) { const t = tent(c, s * 1.6); t.position.set(x, 0, z); back.add(t); }
  const cr = crate(1.2); cr.position.set(3.9, 0, 1.2); back.add(cr, K.rbox(.7, .6, .6, P.wood, 'wood', -3.1, .3, 1.4, .04), K.rbox(.6, .5, .5, P.woodD, 'wood', -3.6, .25, .7, .04)); bake(back); sc.add(back);
  scatter(sc, 30, 9, (x, z) => z < -5 || Math.abs(x) > 9, [-20, 20, -20, 8]);
  for (const x of [-2.3, 2.3]) { const l = lantern(); l.position.set(x, 2.55, .55); sc.add(l); }
  const cy = .74 * 1.55, picks = [], items = [];
  const its = d.items || [], nb = its.filter(x => x.kind === 'building').length;
  let bi = 0, ri = 0, ti = 0;
  its.forEach((x, i) => {
    let g;
    if (x.kind === 'building') { const gap = nb > 3 ? 1.15 : 1.6; g = grp((bi++ - (nb - 1) / 2) * gap, cy, -.25); const m = mini(x.def, {}); m.scale.setScalar((nb > 3 ? .65 : .85) / Math.max(1, Math.max(x.def.w, x.def.h) * .7)); g.add(m); }
    else if (x.kind === 'relic') { g = grp(3.4 + ri++ * .95, .55, 1.2); g.add(K.rbox(.6, .5, .6, P.woodD, 'wood', 0, -.3, 0, .04), K.rbox(.5, .12, .5, P.cloth, 'cloth', 0, 0, 0, .05)); const gm = dyn(K.gem(.18, glow(tagCol(x.tag)), 0, .32, 0), 'bob'); gm.scale.y = 1.4; g.add(gm); }
    else if (x.id === 'hp') { g = grp(-2.5 + ti++ * 1.3, 0, 1.9); for (let k = 0; k < 5; k++) g.add(K.rbox(.42, .28, .3, P.stone, 'stone', (k % 3 - 1) * .44 + (k > 2 ? .22 : 0), .14 + (k > 2 ? .28 : 0), 0, .03)); }
    else { g = grp(-2.5 + ti++ * 1.3, 0, 1.9); g.add(K.cyl(.18, .15, .6, '#7c5233', 'cloth', 0, .3, 0, 10)); for (let k = 0; k < 5; k++) { g.add(K.cyl(.015, .015, .6, P.wood, 'wood', (k - 2) * .05, .75, (k % 2) * .05, 4), K.box(.06, .12, .01, P.cream, 'cloth', (k - 2) * .05, 1.0, (k % 2) * .05)); } }
    const pt = label(String(x.price), { h: .34 }); pt.position.set(0, x.kind === 'building' ? 1.55 : 1.15, .1); g.add(pt);
    g.userData.pick = i; bake(g); sc.add(g); picks.push(g); items[i] = g;
  });
  const pl = new THREE.PointLight('#ffcf8a', 20, 10); pl.position.set(0, 2.5, 1.5); sc.add(pl);
  const obj = { sc, picks, v: view({ ty: 1, tz: .2, dist: 11, el: 24, range: 25, sway: 4, fitW: 1.3 }),
    sync(d2) { (d2.items || []).forEach((x, i) => { if (items[i]) items[i].visible = !x.sold; }); } };
  obj.sync(d); return obj;
}

// EVENT: twelve banners, one per faction and element, ring the chosen building on a pedestal; it repaints as you choose
function sEvent(d) {
  const sc = baseScene('#c4b58f', [22, 48]);
  sc.add(plane(80, 80, groundMat(P.grass, 'grass', 16, 16)), plane(9, 9, groundMat('#b8a37a', 'dirt', 3, 3), .01));
  const tags = FACTIONS.concat(ELEMENTS), bans = [];
  tags.forEach((t, i) => { const a = i / tags.length * Math.PI * 2, x = Math.sin(a) * 4.6, z = Math.cos(a) * 4.6, isF = FACTIONS.includes(t), b = isF ? banner(FCOL[t], t, 2.1, .7) : banner('#2b2230', t, 2.1, .7, ECOL[t]);
    b.position.set(x, 0, z); b.rotation.y = a + Math.PI / 2; b.userData.tag = t; b.userData.pick = t; b.userData.isF = isF; sc.add(b, blob(.3, x, z)); bans.push(b); });
  const stones = grp(); for (let i = 0; i < 7; i++) { const a = i / 7 * Math.PI * 2 + .2; const s = K.rbox(.6, 1.4 + (i % 3) * .4, .4, P.rock, 'stone', Math.sin(a) * 7.2, .7, Math.cos(a) * 7.2, .08); s.rotation.y = a; stones.add(s); } bake(stones); sc.add(stones);
  scatter(sc, 40, 5, (x, z) => x * x + z * z > 70, [-22, 22, -22, 22]);
  const ped = grp(); ped.add(K.cyl(.9, 1.1, .5, P.stone, 'stone', 0, .25, 0, 14), K.cyl(.75, .75, .08, P.gold, 'metal', 0, .52, 0, 14)); bake(ped); sc.add(ped);
  const holder = grp(0, .55, 0); holder.userData.dyn = true; sc.add(holder);
  const obj = { sc, picks: bans, v: view({ ty: .6, dist: 12, el: 30, range: 180, sway: 0 }),
    sync(d2) { obj.d = d2; clearG(holder); if (d2.def) { const m = mini(d2.def, { f: d2.faction, e: d2.element }); m.scale.setScalar(1.3 / Math.max(1, Math.max(d2.def.w, d2.def.h) * .7)); holder.add(m); } },
    tick(t) { const s = obj.d || {}; holder.rotation.y = t * .4;
      bans.forEach((b, i) => { const on = s.tag === b.userData.tag, cur = (s.axis === 'faction' && b.userData.isF) || (s.axis === 'element' && !b.userData.isF); b.position.y = on ? .35 + Math.sin(t * 3) * .05 : 0; b.scale.setScalar(on ? 1.15 : cur || !s.axis ? 1 : .85); }); } };
  obj.sync(d); return obj;
}

// FORGE: the building you temper floats over the anvil as sparks fly
function sAnvil(d) {
  const sc = baseScene('#2a201c', [14, 30], .7);
  sc.add(plane(40, 40, groundMat('#5a5058', 'stone', 10, 10), 0));
  const forge = grp(-3.2, 0, -2.2); forge.add(K.rbox(2.2, 1.6, 1.6, '#6a6270', 'stone', 0, .8, 0, .08), K.cone(1.2, 2.2, '#4a4350', 'stone', 0, 2.6, 0, 4), K.cyl(.3, .35, 2, '#4a4350', 'stone', 0, 4.2, 0, 8));
  forge.add(M(new THREE.BoxGeometry(1.2, .6, .1), glow('#ff8a2a'), 0, .7, .81)); bake(forge); sc.add(forge);
  const av = anvil(1.3); av.position.set(.4, 0, 0); sc.add(av, blob(1.1, .4, 0));
  const hm = grp(1.4, .02, .9); hm.rotation.y = .6; const hd = K.cyl(.05, .05, 1, P.wood, 'wood', 0, .05, 0, 6); hd.rotation.x = Math.PI / 2; hm.add(hd, K.rbox(.4, .2, .2, '#55545c', 'metal', 0, .05, .5, .03)); bake(hm); sc.add(hm);
  const rack = grp(3.6, 0, -2.6); rack.add(K.box(2, .1, .6, P.woodD, 'wood', 0, 1.4, 0), K.box(2, .1, .6, P.woodD, 'wood', 0, .7, 0), K.box(.1, 1.6, .6, P.woodD, 'wood', -.95, .8, 0), K.box(.1, 1.6, .6, P.woodD, 'wood', .95, .8, 0)); for (let i = 0; i < 4; i++) rack.add(K.rbox(.3, .3, .3, P.stoneD, 'stone', -.6 + i * .4, .9, 0, .04)); bake(rack); sc.add(rack);
  const pl = new THREE.PointLight('#ff9a4a', 60, 14); pl.position.set(-2.5, 2, 0); sc.add(pl);
  const holder = grp(.4, 1.55, 0); holder.userData.dyn = true; sc.add(holder);
  const ring = K.torus(.9, .05, glow('#ffe2a0', false, .85), .4, 1.5, 0); ring.userData.dyn = true; sc.add(ring);
  const N = 60, pos = new Float32Array(N * 3), sp = new THREE.Points(new THREE.BufferGeometry(), new THREE.PointsMaterial({ color: '#ffc46a', size: .09, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending }));
  sp.geometry.setAttribute('position', new THREE.BufferAttribute(pos, 3)); sp.userData.dyn = true; sc.add(sp); const rs = seeded(4), seeds = [...Array(N)].map(() => [rs() * 6, rs() * 2 - 1, rs() * 2 - 1, .6 + rs()]);
  let shown = -1;
  const obj = { sc, picks: [], v: view({ ty: 1.1, dist: 7.5, el: 20, az: 10, range: 30, sway: 4, fitW: 1.2 }),
    sync(d2) { obj.defs = d2.defs || []; shown = -1; },
    tick(t) { const defs = obj.defs, i = defs.length ? Math.floor(t / 3) % defs.length : -1;
      if (i !== shown) { shown = i; clearG(holder); if (i >= 0) { const m = mini(defs[i], {}); m.scale.setScalar(1.2 / Math.max(1, Math.max(defs[i].w, defs[i].h) * .7)); holder.add(m); } }
      holder.rotation.y = t * .6; holder.position.y = 1.55 + Math.sin(t * 2) * .06; ring.scale.setScalar(1 + Math.sin(t * 3) * .05);
      for (let k = 0; k < N; k++) { const s = seeds[k], q = ((t * s[3] + s[0]) % 1.4) / 1.4; pos[k * 3] = .4 + s[1] * q * 1.6; pos[k * 3 + 1] = .95 + Math.sin(q * Math.PI) * 1.1; pos[k * 3 + 2] = s[2] * q * 1.6; } sp.geometry.attributes.position.needsUpdate = true; } };
  obj.sync(d); return obj;
}

// CAMP: the last camp before the boss, a fire among tents under the boss's peaks; one heart lit for each life you have
function sCamp(d) {
  const sc = baseScene('#3a2c2a', [16, 34], .75);
  sc.add(plane(60, 60, groundMat('#7a6656', 'dirt', 12, 12), 0));
  const camp = grp(); [[-2.2, -1.2, .6], [2.3, -1.4, -.6], [0, -2.8, 0]].forEach(([x, z, ry]) => { const t = tent(TEAM[0].main, 1.1); t.position.set(x, 0, z); t.rotation.y = ry; camp.add(t); });
  camp.add(crate(.9), K.rbox(.6, .4, .4, P.wood, 'wood', -1.4, .2, .6, .04)); camp.children[camp.children.length - 2].position.set(1.5, 0, .4);
  for (let i = 0; i < 8; i++) { const a = i / 8 * Math.PI * 2; camp.add(K.rbox(.3, .2, .24, P.stoneD, 'stone', Math.cos(a) * .7, .1, Math.sin(a) * .7, .04)); }
  bake(camp); sc.add(camp);
  const f = fire(); f.scale.setScalar(1.6); sc.add(f);
  const r = seeded(21); for (let i = 0; i < 9; i++) { const x = -9 + i * 2.25 + (r() - .5), z = -9 - r() * 3, h = 3 + r() * 3; const m = grp(x, 0, z); m.add(K.cone(1.4, h, i % 2 ? '#4a3e3c' : '#3d3333', 'stone', 0, h / 2, 0, 6)); if (r() < .4) m.add(M(new THREE.ConeGeometry(.25, .5, 6), glow('#ff7a2a'), 0, h - .2, 0)); bake(m); sc.add(m); }
  const pl = new THREE.PointLight('#ff9a4a', 50, 12); pl.position.set(0, 1.6, .4); sc.add(pl);
  const flag = banner(TEAM[0].main, 'Humans', 1.8, .7); flag.position.set(-.9, 0, -.4); sc.add(flag);
  return { sc, picks: [], v: view({ ty: .9, dist: 9, el: 24, az: 8, range: 30, sway: 5, fitW: 1.2 }) };
}

// RUN END: won, the boss's fortress is broken and your flag flies on it; lost, it stands under the enemy's flag
function sEnd(d) {
  const won = !!d.won, sc = baseScene(won ? '#d8b98a' : '#a89c8c', [24, 55]);
  sc.add(plane(90, 90, groundMat(P.grass, 'grass', 18, 18)));
  const hill = grp(1.5, 0, -2.5); hill.add(K.cyl(3.2, 4.2, 1.1, P.dirtD, 'dirt', 0, .55, 0, 16), K.rbox(2.6, 1.1, 2.2, '#5a5260', 'stone', -.3, 1.6, 0, .05), K.cyl(.45, .5, 2.4, '#5a5260', 'stone', 1.1, 2.2, -.8, 8), K.cone(.55, .7, P.red, 'roof', 1.1, 3.75, -.8, 8));
  const r = seeded(13);
  if (won) { hill.add(K.cyl(.45, .5, 1.2, '#5a5260', 'stone', -1.5, 1.7, .8, 8)); for (let i = 0; i < 10; i++) { const m = rock(.6, '#5a5260', r); m.position.set(-1.2 + r() * 2.4, 1.15, 1.1 + r() * 1.4); hill.add(m); } }
  else hill.add(K.cyl(.45, .5, 2.4, '#5a5260', 'stone', -1.5, 2.2, .8, 8), K.cone(.55, .7, P.red, 'roof', -1.5, 3.75, .8, 8));
  bake(hill); sc.add(hill);
  const flag = banner(TEAM[won ? 0 : 1].main, won ? 'Humans' : (d.foeFaction || 'Demons'), 2.6, 1); flag.position.set(1.3, 1.1, .3); sc.add(flag);
  const camp = grp(-3.6, 0, 2.4); [[0, 0], [1.6, .9], [-1.2, 1.4]].forEach(([x, z]) => { const t = tent(TEAM[0].main, 1); t.position.set(x, 0, z); camp.add(t); }); if (won) { const cf = fire(); cf.position.set(.4, 0, 2.2); camp.add(cf); } sc.add(camp);
  const tw = tower(0, .45); tw.position.set(-6.5, 0, -1.5); sc.add(tw);
  scatter(sc, 50, 13, (x, z) => x * x + z * z > 48, [-24, 24, -24, 12]);
  return { sc, picks: [], v: view({ ty: 1.4, dist: 13, el: 22, az: -10, range: 30, sway: 6, fitW: 1.25 }) };
}

// ---------- router: one renderer, moved between the screens' stages ----------
const BUILD = { title: sTitle, map: sMap, war: sWar, board: sBoard, report: sReport, spoils: sSpoils, market: sMarket, event: sEvent, anvil: sAnvil, camp: sCamp, end: sEnd };
const S = { r: null, host: null, cur: null, name: null, key: null, onPick: null, failed: false, t0: performance.now() };
const ray = new THREE.Raycaster();
function renderer() {
  if (S.r || S.failed) return S.r;
  try {
    const r = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'low-power' });
    r.setPixelRatio(Math.min(devicePixelRatio || 1, 1.6)); r.outputColorSpace = THREE.SRGBColorSpace;
    r.domElement.className = 's3canvas'; S.r = r; hook(r.domElement); r.setAnimationLoop(loop);
  } catch (err) { S.failed = true; console.warn('3D screens are off on this device:', err && err.message); }
  return S.r;
}
const sectionOf = h => h && h.closest('section');
function off(h) { h.classList.remove('on'); const s = sectionOf(h); if (s) s.classList.remove('s3on'); }
function fail(err) {
  console.error('3D screen failed, showing the flat screen instead:', err);
  S.failed = true; if (S.host) off(S.host); S.cur = null; S.name = S.key = null;
}
function dispose(cur) { freeObj(cur.sc); }
function animate(sc, t) { sc.traverse(o => { const a = o.userData.anim; if (a && ANIM[a]) ANIM[a](o, t); }); }
function loop() {
  const cur = S.cur, h = S.host; if (!cur || !h || !h.classList.contains('on')) return;
  const w = h.clientWidth, hh = h.clientHeight; if (!w || !hh) return;
  if (w !== W || hh !== H) { W = w; H = hh; S.r.setSize(w, hh, false); cam.aspect = w / hh; cam.updateProjectionMatrix(); }
  const t = calm() ? 0 : (performance.now() - S.t0) / 1000;
  try {
    const k = cur.place ? cur.place(t) : placeCam(cur.v, t);
    if (cur.fog0) { cur.sc.fog.near = cur.fog0[0] * k; cur.sc.fog.far = cur.fog0[1] * k; }
    if (cur.tick) cur.tick(t); animate(cur.sc, t); S.r.render(cur.sc, cam);
  } catch (err) { fail(err); }
}
function hook(cv) {
  // one finger drags (or taps), two fingers pinch to zoom on scenes that can zoom
  let down = null, moved = 0; const pts = new Map(); let pinch = 0;
  const gap = () => { const [a, b] = [...pts.values()]; return Math.hypot(a.x - b.x, a.y - b.y) || 1; };
  cv.addEventListener('pointerdown', e => {
    pts.set(e.pointerId, { x: e.clientX, y: e.clientY });
    if (pts.size === 2 && S.cur && S.cur.zoom) { pinch = gap(); down = null; return; }
    if (pts.size > 1) return;
    down = { x: e.clientX, y: e.clientY, id: e.pointerId }; moved = 0; if (S.cur && S.cur.grab) S.cur.grab();
  });
  cv.addEventListener('pointermove', e => {
    if (pts.has(e.pointerId)) pts.set(e.pointerId, { x: e.clientX, y: e.clientY });
    if (pinch && pts.size === 2) { const g = gap(); if (S.cur && S.cur.zoom) S.cur.zoom(g / pinch); pinch = g; return; }
    if (!down || e.pointerId !== down.id || !S.cur) return; const dx = e.clientX - down.x, dy = e.clientY - down.y; moved += Math.abs(dx) + Math.abs(dy); down.x = e.clientX; down.y = e.clientY;
    if (moved < 6) return;
    if (S.cur.drag) S.cur.drag(dx, dy); else if (S.cur.v) S.cur.v.user = Math.max(-S.cur.v.range, Math.min(S.cur.v.range, S.cur.v.user + dx * .25));
  });
  const up = (e, ok) => {
    pts.delete(e.pointerId); if (pts.size < 2) pinch = 0;
    if (down && e.pointerId === down.id) { if (ok && moved < 8) tap(e); if (S.cur && S.cur.release) S.cur.release(); down = null; }
  };
  cv.addEventListener('pointerup', e => up(e, true));
  cv.addEventListener('pointercancel', e => up(e, false));
  cv.addEventListener('wheel', e => {
    if (!S.cur || !S.cur.drag) return; e.preventDefault();
    if ((e.ctrlKey || e.metaKey) && S.cur.zoom) S.cur.zoom(Math.exp(-e.deltaY * .01)); else S.cur.drag(0, -e.deltaY * .5);
  }, { passive: false });
}
function tap(e) { const p = pickAt(e.clientX, e.clientY); if (p == null) return; if (navigator.vibrate) try { navigator.vibrate(8); } catch (_) { } S.onPick(p); }
// what a tap at these screen pixels would pick in the current scene, or null
function pickAt(cx, cy) {
  const cur = S.cur; if (!cur || cur.busy || !cur.picks || !cur.picks.length || !S.onPick) return null;
  const r = S.r.domElement.getBoundingClientRect(); if (!r.width) return null;
  ray.setFromCamera(new THREE.Vector2((cx - r.left) / r.width * 2 - 1, -(cy - r.top) / r.height * 2 + 1), cam);
  const all = cur.resolve ? [] : null;
  for (const hit of ray.intersectObjects(cur.picks, true)) {
    let pick = null, hidden = false;
    for (let o = hit.object; o; o = o.parent) { if (!o.visible) hidden = true; if (pick == null && o.userData.pick != null) pick = o.userData.pick; }
    if (hidden || pick == null) continue;
    if (!all) return pick;
    all.push(pick);
  }
  return all && all.length ? cur.resolve(all) : null;
}
const Screens3D = {
  get failed() { return S.failed; },
  // show a scene in a host element; same name and key only refreshes it. Returns false when 3D can't run, so the caller keeps the flat screen.
  show(host, name, data, onPick) {
    if (!host || !BUILD[name] || !renderer()) return false;
    data = data || {}; const key = data.key || name; S.onPick = onPick || null;
    try {
      if (S.cur && S.name === name && S.key === key) { if (S.cur.sync) S.cur.sync(data); }
      else {
        if (S.cur) dispose(S.cur);
        S.cur = BUILD[name](data); S.cur.fog0 = S.cur.sc.fog ? [S.cur.sc.fog.near, S.cur.sc.fog.far] : null; S.name = name; S.key = key;
      }
    } catch (err) { fail(err); return false; }
    if (S.host && S.host !== host) off(S.host);
    S.host = host; const cv = S.r.domElement; if (cv.parentNode !== host) host.appendChild(cv);
    cv.style.touchAction = S.cur.map ? 'none' : 'pan-y';
    host.classList.add('on'); const sec = sectionOf(host); if (sec) sec.classList.add('s3on');
    return true;
  },
  hide(host) { const h = host || S.host; if (h) off(h); },
  // for controllers (gamepad.js): the current scene's tappable things as screen rectangles, and a way to pick one or turn the camera
  targets(host, keep) {
    const cur = S.cur; if (!cur || !cur.picks || S.host !== host || !host.classList.contains('on') || !S.onPick) return [];
    const r = S.r.domElement.getBoundingClientRect(), out = [], box = new THREE.Box3(), v = new THREE.Vector3(), onPick = S.onPick;
    cam.updateMatrixWorld();
    for (const o of cur.picks) {
      const p = o.userData.pick; if (p == null || !o.visible || (keep && !keep(p))) continue;
      box.setFromObject(o); if (box.isEmpty()) continue;
      let x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity, behind = false;
      for (let i = 0; i < 8; i++) {
        v.set(i & 1 ? box.max.x : box.min.x, i & 2 ? box.max.y : box.min.y, i & 4 ? box.max.z : box.min.z).project(cam);
        if (v.z > 1) behind = true;
        const sx = r.left + (v.x + 1) / 2 * r.width, sy = r.top + (1 - v.y) / 2 * r.height;
        x0 = Math.min(x0, sx); y0 = Math.min(y0, sy); x1 = Math.max(x1, sx); y1 = Math.max(y1, sy);
      }
      if (behind) continue;
      const cx = (x0 + x1) / 2, cy = (y0 + y1) / 2; if (cx < r.left || cx > r.right || cy < r.top || cy > r.bottom) continue;
      out.push({ id: host.id + ':' + p, pick: p, rect: { left: x0, top: y0, right: x1, bottom: y1, width: x1 - x0, height: y1 - y0 }, press: () => { if (S.onPick === onPick) onPick(p); } });
    }
    return out;
  },
  look(host, dx, dy) {
    const cur = S.cur; if (!cur || S.host !== host || !host.classList.contains('on')) return false;
    if (cur.nudge) cur.nudge(dx, dy); else if (cur.drag) cur.drag(dx, dy); else if (cur.v) cur.v.user = Math.max(-cur.v.range, Math.min(cur.v.range, cur.v.user + dx * .25)); else return false;
    return true;
  },
  // on the run map, walk your warband along the road to a stop, then call done. False when there's nothing to animate
  // (no 3D, another screen, reduced motion), so the caller goes straight on.
  travel(id, done) { const c = S.cur; if (!c || !c.travel || S.name !== 'map' || !S.host || !S.host.classList.contains('on')) return false; try { return c.travel(id, done); } catch (err) { console.warn(err); return false; } },
  // the build board's placement ghost (ui.js): what lies under the pointer on the board scene shown in this host, and the ghost itself
  pickAt(host, cx, cy) { if (S.host !== host || S.name !== 'board' || !host.classList.contains('on')) return null; try { return pickAt(cx, cy); } catch (err) { return null; } },
  ghost(o) { const c = S.cur; if (!c || !c.ghost || S.name !== 'board') return; c.ghost(o); },
  BUILD, // for the self-test
  basePiece, // the build board for the battle lane
};
window.Screens3D = Screens3D;

// ---------- building pictures for the cards (cards.js): each model rendered once, three-quarter view, clear background ----------
// A second small renderer, so the screen's own 3D view is never disturbed. Returns a PNG data URL, or null without 3D, or while
// the building's model is still loading ('building-models' is sent once it's in, and cards.js asks again).
const SH = { r: null, sc: null, cam: new THREE.PerspectiveCamera(28, 1.2, .1, 100), failed: false };
// the camera as near as the model itself allows: long and bent shapes fill the picture, and the soft shadow doesn't count
function frameShot(m) {
  const pts = [], el = 34 * Math.PI / 180, az = 38 * Math.PI / 180, dir = new THREE.Vector3(Math.sin(az) * Math.cos(el), Math.sin(el), Math.cos(az) * Math.cos(el)), c = new THREE.Vector3(), v = new THREE.Vector3(), X = new THREE.Vector3(), Y = new THREE.Vector3();
  m.updateMatrixWorld(true);
  m.traverse(o => { if (!o.isMesh || o.name === 'shadow') return; const a = o.geometry.attributes.position, n = Math.max(1, Math.floor(a.count / 1500)); for (let i = 0; i < a.count; i += n) pts.push(new THREE.Vector3().fromBufferAttribute(a, i).applyMatrix4(o.matrixWorld)); });
  let d = 14; SH.cam.updateProjectionMatrix();
  for (let k = 0; k < 4 && pts.length; k++) {
    SH.cam.position.copy(c).addScaledVector(dir, d); SH.cam.lookAt(c); SH.cam.updateMatrixWorld(true);
    let x0 = 9, x1 = -9, y0 = 9, y1 = -9; for (const p of pts) { v.copy(p).project(SH.cam); x0 = Math.min(x0, v.x); x1 = Math.max(x1, v.x); y0 = Math.min(y0, v.y); y1 = Math.max(y1, v.y); }
    const hh = Math.tan(SH.cam.fov * Math.PI / 360) * d; X.setFromMatrixColumn(SH.cam.matrixWorld, 0); Y.setFromMatrixColumn(SH.cam.matrixWorld, 1);
    c.addScaledVector(X, (x0 + x1) / 2 * hh * SH.cam.aspect).addScaledVector(Y, (y0 + y1) / 2 * hh); d *= Math.max(x1 - x0, y1 - y0) / 2 * 1.06;
  }
  SH.cam.position.copy(c).addScaledVector(dir, d); SH.cam.lookAt(c);
}
const waits = new Set(); // buildings whose picture waits for their model
Screens3D.shot = function (def) {
  if (SH.failed || !def) return null;
  const wait = modelPending(def), id = def.base || def.id; if (wait) { if (!waits.has(id)) { waits.add(id); wait.then(() => { waits.delete(id); dispatchEvent(new Event('building-models')); }); } return null; }
  try {
    if (!SH.r) {
      SH.r = new THREE.WebGLRenderer({ antialias: true, alpha: true, preserveDrawingBuffer: true, powerPreference: 'low-power' });
      SH.r.setPixelRatio(1); SH.r.setSize(240, 200, false); SH.r.outputColorSpace = THREE.SRGBColorSpace; SH.r.setClearColor(0x000000, 0);
      SH.sc = new THREE.Scene(); SH.sc.add(new THREE.HemisphereLight('#fff1d8', '#5a4636', 2.1));
      const sun = new THREE.DirectionalLight('#fff0d0', 1.5); sun.position.set(-4, 10, 7); SH.sc.add(sun);
    }
    const m = mini(def, { noGuard: true }); SH.sc.add(m);
    frameShot(m);
    SH.r.render(SH.sc, SH.cam);
    const url = SH.r.domElement.toDataURL('image/png');
    SH.sc.remove(m); freeObj(m);
    return url;
  } catch (err) { SH.failed = true; console.warn('Building pictures are off on this device:', err && err.message); return null; }
};
window.dispatchEvent(new Event('screens3d-ready'));

// ---------- self-test (?s3test): builds every scene from real game data without drawing, for devices with no 3D ----------
function selfTest() {
  const out = [], R = window.Run, G = window.Game, put = (n, f) => { try { const o = f(); let meshes = 0, picks = (o.picks || []).length; o.sc.traverse(x => { if (x.isMesh || x.isSprite) meshes++; });
    W = 500; H = 360; cam.aspect = W / H; cam.updateProjectionMatrix(); const k = o.place ? o.place(1) : placeCam(o.v, 1); if (o.tick) o.tick(1); animate(o.sc, 1); out.push('ok   ' + n + ': ' + meshes + ' parts, ' + picks + ' tappable, zoom ' + k.toFixed(2)); }
    catch (err) { out.push('FAIL ' + n + ': ' + (err && err.stack || err)); } };
  const run = R.newRun(7), defs = DATA.BUILDINGS, some = defs.slice(0, 4);
  put('title', () => sTitle({}));
  put('map', () => sMap({ floors: run.map.floors, at: null, reach: R.reachable(run), visited: [], sel: R.reachable(run)[0] }));
  const n0 = run.map.floors.flat().find(n => n.enemy), en = n0.enemy;
  put('war', () => sWar({ enemy: { factions: en.factions, elements: en.elements, kinds: en.pool.length, towerHp: 3000, startLevel: 2 }, picks: some }));
  const ids = defs.filter(d => d.kind === 'spawner').slice(0, 6).map(d => d.id), b = G.newBattle(ids, G.rollEnemy ? G.rollEnemy(1) : null), side = b.sides ? b.sides[0] : b.players ? b.players[0] : null;
  put('board', () => { const s0 = side || { unlocked: { '0,0': 1, '1,0': 1 }, placed: [] }; return sBoard({ gw: CFG.gridW, gh: CFG.gridH, unlocked: s0.unlocked, placed: [{ uid: 1, def: defs[0], x: 0, y: 0, w: defs[0].h, h: defs[0].w, rot: 1, level: 2 }], sel: 1, ok: Object.keys(s0.unlocked), mine: 1, towerLvl: 1 }); });
  put('report', () => sReport({ ruin: 1, gw: CFG.gridW, gh: CFG.gridH, foeFaction: 'Orcs', placed: [{ def: defs[1], x: 1, y: 1, w: defs[1].w, h: defs[1].h, level: 1 }] }));
  put('spoils', () => sSpoils({ defs: some, sel: 0 }));
  put('market', () => sMarket({ items: [{ kind: 'building', def: defs[2], price: 40 }, { kind: 'building', def: defs[5], price: 60, sold: true }, { kind: 'relic', tag: 'Fire', price: 50 }, { kind: 'tower', id: 'hp', price: 30 }, { kind: 'tower', id: 'dmg', price: 30 }] }));
  put('event', () => sEvent({ def: defs[3], faction: 'Elves', element: 'Storm', axis: 'faction', tag: 'Elves' }));
  put('anvil', () => sAnvil({ defs: some }));
  put('camp', () => sCamp({ lives: 2 }));
  put('end', () => sEnd({ won: true }));
  put('end lost', () => sEnd({ won: false, foeFaction: 'Undead' }));
  // every kind of building model, every faction and element, every footprint
  let n = 0, bad = []; for (const d of defs) for (const lv of [1, 5]) { try { mini(d, { team: 0, lv }); n++; } catch (err) { bad.push(d.id + ': ' + err.message); } }
  out.push((bad.length ? 'FAIL' : 'ok  ') + ' models: ' + n + ' built' + (bad.length ? ', broken: ' + bad.join('; ') : ''));
  const pre = document.createElement('pre'); pre.id = 's3test'; pre.textContent = out.join('\n');
  pre.style.cssText = 'position:fixed;inset:auto 0 0 0;z-index:999;max-height:60vh;overflow:auto;margin:0;padding:10px;background:#111;color:#cfc;font:12px monospace;white-space:pre-wrap';
  document.body.appendChild(pre);
}
if (/[?&]s3test\b/.test(location.search)) (document.readyState === 'loading' ? addEventListener('DOMContentLoaded', selfTest) : selfTest());

// screens that asked for 3D before this module finished loading
if (window.S3 && window.S3.flush) window.S3.flush();
dispatchEvent(new Event('screens3d-ready'));
