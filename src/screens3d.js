// Tug of War: the 3D scenes for the menus and run screens (title, run map, war table, build board, battle report,
// rewards, market, event, forge, run end). Merged from the 3D screens concept, driven by the real game data.
// One three.js renderer moves between the screens' stage boxes (.s3host). The HTML screens stay underneath:
// when 3D can't start, or a scene fails, the stage box stays hidden and the screen works as before.
// The game calls window.S3.show(host, scene, data, onPick) (set up in index.html); this module does the drawing.
import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';

const DATA = window.DATA, CFG = DATA.CFG, FACTIONS = DATA.FACTIONS, ELEMENTS = DATA.ELEMENTS;
const DEF = Object.fromEntries(DATA.BUILDINGS.map(b => [b.id, b]));
const FCOL = { Humans: '#3F6FB5', Dwarves: '#A8742A', Elves: '#2E8B57', Orcs: '#8A4B2A', Undead: '#6B5B95', Demons: '#A12F3B' };
const ECOL = { Fire: '#F28A3C', Frost: '#9FD8F5', Storm: '#D9C8FF', Earth: '#C9A66B', Shadow: '#B9A4E6', Light: '#F2E3A0' };
const RCOL = { Bronze: '#c0804a', Silver: '#c9cdd6', Gold: '#e8b84f' };
const TEAM = [{ main: '#3d6fd6', trim: '#263f7d', glow: '#8fd0ff' }, { main: '#cc4538', trim: '#7c2a22', glow: '#ffb27a' }];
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
// A building on a footprint of w×h tiles. Walls, roof and shape by faction; trim, crystal and one small effect by element;
// spawners are halls, economy buildings are market stalls, auras are shrines. Gold studs on the front edge show the level.
const miniCache = new Map();
function mini(def, o = {}) {
  const f = o.f || def.faction, e = o.e || def.element, fw = o.w || def.w, fh = o.h || def.h, lv = Math.min(o.lv || 0, 5);
  const key = [def.kind, f, e, fw, fh, o.team, lv].join('|');
  let src = miniCache.get(key);
  if (!src) { src = buildMini(def.kind, f, e, fw, fh, o.team, lv); src.traverse(x => { if (x.geometry) x.geometry.userData.keep = 1; if (x.material) [].concat(x.material).forEach(m => { m.userData.keep = 1; }); }); miniCache.set(key, src); }
  const g = src.clone(); g.userData.id = def.id; return g;
}
function buildMini(kind, f, e, fw, fh, team, lv) {
  const W = fw * .9, D = fh * .9, g = grp(), ec = ECOL[e] || '#fff', roof = FCOL[f] || '#888', [wall, wk] = WALL[f] || ['#ccc', 'stone'];
  // plinth: bevelled stone with paving on top, edged in the team colour
  g.add(K.rbox(W, .14, D, P.stoneD, 'stone', 0, .07, 0, .04), K.rbox(W - .1, .03, D - .1, '#b3a48c', 'stone', 0, .15, 0, .012));
  if (team != null) g.add(K.box(W + .05, .05, D + .05, TEAM[team].main, 'cloth', 0, .025, 0));
  const y0 = .165, big = fw * fh >= 4;
  const s = kind === 'spawner' ? hall(g, f, W, D, y0, big, wall, wk, roof, ec) : kind === 'economy' ? market(g, f, W, D, y0, roof, ec) : shrine(g, f, W, D, y0, wall, wk, roof, ec);
  touch(g, e, kind, W, D, y0, s, ec);
  for (let i = 0; i < lv; i++) g.add(K.ball(.05, P.gold, 'metal', -W / 2 + .13 + i * .13, .15, D / 2 - .02, 8, 6));
  return bake(g);
}
// a gable roof whose ridge runs along the longer side
function gableRoof(bw, bd, rh, hex, y) { const along = bw >= bd, r = K.gable((along ? bd : bw) + .16, rh, (along ? bw : bd) + .14, hex, 'roof', 0, y, 0); if (along) r.rotation.y = Math.PI / 2; return r; }
function arch(g, w, h, hex, k, y, z) { g.add(K.box(w, h - w / 2, .04, hex, k, 0, y + (h - w / 2) / 2, z)); const c = K.cyl(w / 2, w / 2, .04, hex, k, 0, y + h - w / 2, z, 10); c.rotation.x = Math.PI / 2; g.add(c); }
function hall(g, f, W, D, y0, big, wall, wk, roof, ec) {
  const bw = W * .78, bd = D * .72, fz = bd / 2;
  if (f === 'Humans') { // whitewashed timber frame, blue gable roof, chimney, lit windows
    const bh = .5 + (big ? .14 : 0), rh = .32 + .07 * Math.max(bw, bd);
    g.add(K.box(bw + .04, .08, bd + .04, P.stone, 'stone', 0, y0 + .04, 0), K.rbox(bw, bh, bd, wall, 'cloth', 0, y0 + bh / 2, 0, .02));
    for (const sx of [-1, 1]) for (const sz of [-1, 1]) g.add(K.box(.05, bh, .05, P.woodD, 'wood', sx * bw / 2, y0 + bh / 2, sz * bd / 2));
    g.add(K.box(bw + .02, .045, bd + .02, P.woodD, 'wood', 0, y0 + bh * .55, 0), gableRoof(bw, bd, rh, roof, y0 + bh));
    g.add(K.rbox(.2, .3, .04, P.woodD, 'wood', 0, y0 + .19, fz + .01, .02));
    if (bw > .5) for (const sx of [-1, 1]) g.add(M(new THREE.BoxGeometry(.1, .11, .02), glow('#ffd27a'), sx * bw * .3, y0 + bh * .76, fz + .012));
    g.add(K.box(.12, .34, .12, P.stone, 'stone', bw * .26, y0 + bh + rh * .5, -bd * .12));
    if (big) { g.add(K.cyl(.17, .2, bh + .5, wall, 'cloth', bw / 2 - .02, y0 + (bh + .5) / 2, -bd / 2 + .06, 8), K.cone(.26, .42, roof, 'roof', bw / 2 - .02, y0 + bh + .7, -bd / 2 + .06, 8)); }
    return { top: y0 + bh + rh, eave: y0 + bh, front: fz };
  }
  if (f === 'Dwarves') { // squat stone hall, crenellated roof, rune band, forge chimney
    const bh = .42 + (big ? .12 : 0);
    g.add(K.rbox(bw, bh, bd, wall, 'stone', 0, y0 + bh / 2, 0, .03), K.box(bw + .06, .07, bd + .06, P.stoneD, 'stone', 0, y0 + bh + .035, 0));
    const n = Math.max(2, Math.round(bw / .2)), m = Math.max(2, Math.round(bd / .2));
    for (let i = 0; i < n; i++) for (const sz of [-1, 1]) g.add(K.box(.1, .1, .1, wall, 'stone', -bw / 2 + .05 + i * (bw - .1) / (n - 1), y0 + bh + .12, sz * (bd / 2 + .01)));
    for (let i = 1; i < m - 1; i++) for (const sx of [-1, 1]) g.add(K.box(.1, .1, .1, wall, 'stone', sx * (bw / 2 + .01), y0 + bh + .12, -bd / 2 + .05 + i * (bd - .1) / (m - 1)));
    g.add(K.box(bw + .02, .05, bd + .02, P.gold, 'metal', 0, y0 + bh * .68, 0)); arch(g, .24, .3, '#2a2024', 'stone', y0, fz + .01);
    g.add(K.box(.18, .12, .02, roof, 'cloth', 0, y0 + bh * .86, fz + .012));
    g.add(K.cyl(.08, .1, .36, P.stoneD, 'stone', -bw * .28, y0 + bh + .2, -bd * .18, 8), M(new THREE.CylinderGeometry(.065, .065, .03, 8), glow('#ff7a2a'), -bw * .28, y0 + bh + .39, -bd * .18));
    return { top: y0 + bh + .17, eave: y0 + bh, front: fz };
  }
  if (f === 'Elves') { // a low wooden hall with a slender tower and a leaf-shaped dome
    const bh = .34, r = Math.min(bw, bd) * .27, th = .78 + (big ? .25 : 0), tx = bw * .22, tz = -bd * .08;
    g.add(K.rbox(bw, bh, bd * .82, wall, 'wood', 0, y0 + bh / 2, .03, .05), gableRoof(bw, bd * .82, .22, roof, y0 + bh));
    arch(g, .18, .26, P.woodD, 'wood', y0, bd * .41 + .04);
    g.add(K.cyl(r * .88, r, th, wall, 'wood', tx, y0 + th / 2, tz, 10), K.lathe([[r * 1.25, 0], [r * 1.35, .08], [r * 1.05, .22], [r * .5, .42], [.02, .62]], roof, 'roof', tx, y0 + th, tz, 10));
    g.add(M(new THREE.BoxGeometry(.06, .12, .02), glow('#e9ffd8'), tx, y0 + th * .7, tz + r * .92));
    [[-bw * .38, .18, bd * .36], [-bw * .1, .3, bd * .44], [bw * .45, .22, -bd * .3]].forEach(([x, y, z]) => g.add(K.ball(.08, P.leaf, 'leaf', x, y0 + y, z, 7, 5)));
    return { top: y0 + th + .62, eave: y0 + bh, front: bd * .41 + .03 };
  }
  if (f === 'Orcs') { // a round hide hut with a spiked rim and a skull totem
    const hh = .42, h = grp(0, y0, 0);
    h.add(K.cyl(.47, .5, hh, wall, 'wood', 0, hh / 2, 0, 9), K.cone(.6, .5, roof, 'roof', 0, hh + .24, 0, 9), K.box(.2 / bw, .26, .04, P.ink, 'wood', 0, .13, .5));
    for (let i = 0; i < 7; i++) { const a = i / 7 * Math.PI * 2 + .3, sp = K.cone(.035, .2, P.bone, 'wood', Math.sin(a) * .55, hh + .02, Math.cos(a) * .55, 5); sp.rotation.set(Math.cos(a) * .9, 0, -Math.sin(a) * .9); h.add(sp); }
    h.scale.set(bw, 1, bd); g.add(h);
    const tx = -W / 2 + .14, tz = D / 2 - .14;
    g.add(K.cyl(.025, .03, .62, P.woodD, 'wood', tx, y0 + .31, tz, 5), K.ball(.08, P.bone, 'wood', tx, y0 + .66, tz, 8, 6));
    for (const sx of [-1, 1]) { const hn = K.cone(.025, .14, P.bone, 'wood', tx + sx * .08, y0 + .72, tz, 5); hn.rotation.z = -sx * .9; g.add(hn); }
    return { top: y0 + hh + .5, eave: y0 + hh, front: bd / 2 };
  }
  if (f === 'Undead') { // a dark crypt with a steep roof, a spire, lit slits and gravestones
    const bh = .46, rh = .6 + .1 * Math.max(bw, bd);
    g.add(K.rbox(bw, bh, bd, wall, 'stone', 0, y0 + bh / 2, 0, .03));
    const rg = grp(0, y0 + bh + rh / 2, 0), r = K.cone(.72, rh, roof, 'roof', 0, 0, 0, 4); r.rotation.y = Math.PI / 4; rg.add(r); rg.scale.set(bw * 1.06, 1, bd * 1.06); g.add(rg);
    g.add(K.cone(.035, .32, P.dark, 'metal', 0, y0 + bh + rh + .12, 0, 5));
    g.add(K.box(.18, .22, .04, '#1c1820', 'stone', 0, y0 + .11, fz + .01)); const pt = K.cone(.13, .13, '#1c1820', 'stone', 0, y0 + .28, fz + .01, 4); pt.rotation.y = Math.PI / 4; pt.scale.z = .3; g.add(pt);
    if (bw > .5) for (const sx of [-1, 1]) g.add(M(new THREE.BoxGeometry(.045, .14, .02), glow(ec), sx * bw * .3, y0 + bh * .6, fz + .012));
    for (const sx of [-1, 1]) g.add(K.rbox(.1, .16, .045, '#8a8590', 'stone', sx * (W / 2 - .1), y0 + .08, D / 2 - .08, .02));
    return { top: y0 + bh + rh + .28, eave: y0 + bh, front: fz };
  }
  // Demons: a stepped obsidian shrine with horned spires and lava cracks
  const h1 = .26, h2 = .3;
  g.add(K.rbox(bw, h1, bd, wall, 'stone', 0, y0 + h1 / 2, 0, .03), K.rbox(bw * .7, h2, bd * .7, '#2e161b', 'stone', 0, y0 + h1 + h2 / 2, 0, .03));
  for (const sx of [-1, 1]) g.add(M(new THREE.BoxGeometry(.03, .16, .01), glow('#ff5a2a'), sx * bw * .28, y0 + h1 * .5, fz + .006));
  arch(g, .18, .22, '#ff7a3a', 'cloth', y0, fz + .01);
  g.children[g.children.length - 1].material = glow('#ff7a3a'); g.children[g.children.length - 2].material = glow('#ff7a3a');
  for (const sx of [-1, 1]) for (const sz of [-1, 1]) { const c = K.cone(.06, .4, '#2a1418', 'stone', sx * bw * .4, y0 + h1 + .18, sz * bd * .4, 5); c.rotation.set(sz * .35, 0, -sx * .35); g.add(c); }
  g.add(K.cone(.2, .36, roof, 'roof', 0, y0 + h1 + h2 + .18, 0, 6));
  return { top: y0 + h1 + h2 + .36, eave: y0 + h1, front: fz };
}
function market(g, f, W, D, y0, roof, ec) {
  const cw = W * .85, cd = D * .55;
  g.add(K.rbox(cw, .3, cd, P.wood, 'wood', 0, y0 + .15, D * .08, .04), K.box(cw + .04, .04, cd + .04, P.woodD, 'wood', 0, y0 + .31, D * .08));
  for (const x of [-cw / 2 + .05, cw / 2 - .05]) for (const z of [-D * .35, D * .35]) g.add(K.cyl(.035, .04, .75, P.woodD, 'wood', x, y0 + .37, z, 5));
  const aw = grp(0, y0 + .78, 0); aw.rotation.x = .25; const n = Math.max(4, Math.round(cw * 5));
  for (let i = 0; i < n; i++) aw.add(K.box(cw / n + .005, .05, D * .85, i % 2 ? P.cream : roof, 'cloth', -cw / 2 + cw / n * (i + .5), 0, 0));
  for (let i = 0; i < n; i++) { const t = K.cone(cw / n / 2, .12, i % 2 ? P.cream : roof, 'cloth', -cw / 2 + cw / n * (i + .5), -.07, D * .425 + .03, 3); t.rotation.x = Math.PI; aw.add(t); }
  g.add(aw);
  for (let i = 0; i < 4; i++) g.add(K.cyl(.08, .08, .035, P.gold, 'metal', -cw / 4 + (i % 2) * .05, y0 + .34 + i * .035, D * .08, 10));
  g.add(K.ball(.12, P.hay, 'cloth', cw / 4, y0 + .4, D * .08, 8, 6), K.box(.16, .1, .16, ec, 'cloth', cw / 4 + .02, y0 + .56, D * .08));
  g.add(K.rbox(.2, .18, .18, P.wood, 'wood', -W / 2 + .14, y0 + .09, -D / 2 + .14, .02), K.rbox(.16, .14, .14, P.woodD, 'wood', -W / 2 + .14, y0 + .25, -D / 2 + .14, .02));
  // faction touch on the back corner
  const ox = W / 2 - .14, oz = -D / 2 + .14;
  if (f === 'Humans') g.add(K.cyl(.02, .02, .7, P.woodD, 'wood', ox, y0 + .35, oz, 5), K.box(.22, .14, .02, roof, 'cloth', ox - .12, y0 + .6, oz));
  if (f === 'Dwarves') g.add(K.rbox(.14, .5, .14, P.stoneD, 'stone', ox, y0 + .25, oz, .02), K.box(.15, .04, .15, P.gold, 'metal', ox, y0 + .4, oz));
  if (f === 'Elves') g.add(K.cyl(.03, .04, .4, P.bark, 'wood', ox, y0 + .2, oz, 5), K.cone(.17, .4, P.leaf, 'leaf', ox, y0 + .52, oz, 7));
  if (f === 'Orcs') for (let i = 0; i < 3; i++) { const sp = K.cone(.04, .22, P.bone, 'wood', -W / 2 + .15 + i * .13, y0 + .1, D / 2 - .04, 5); sp.rotation.x = .5; g.add(sp); }
  if (f === 'Undead') g.add(K.rbox(.14, .24, .06, '#6e6a74', 'stone', ox, y0 + .12, oz, .03));
  if (f === 'Demons') for (const sx of [-1, 1]) { const h = K.cone(.05, .25, '#3a1a20', 'stone', sx * cw * .42, y0 + .95, 0, 5); h.rotation.z = -sx * .5; g.add(h); }
  return { top: y0 + .95, eave: y0 + .78, front: D * .42, stall: true };
}
function shrine(g, f, W, D, y0, wall, wk, roof, ec) {
  const r0 = Math.min(W, D);
  g.add(K.cyl(r0 * .46, r0 * .5, .1, P.stone, 'stone', 0, y0 + .05, 0, 12), K.cyl(r0 * .34, r0 * .38, .1, P.stone, 'stone', 0, y0 + .15, 0, 12));
  for (let i = 0; i < 4; i++) { const a = i / 4 * Math.PI * 2 + Math.PI / 4, x = Math.sin(a) * r0 * .36, z = Math.cos(a) * r0 * .36; g.add(K.cyl(.035, .04, .42, wall, wk, x, y0 + .21, z, 6), K.box(.09, .04, .09, roof, 'roof', x, y0 + .44, z)); }
  g.add(K.cyl(.07, .1, .42, P.stone, 'stone', 0, y0 + .41, 0, 8), K.rbox(.22, .06, .22, P.stoneD, 'stone', 0, y0 + .65, 0, .02), K.torus(r0 * .42, .022, glow(ec), 0, y0 + .205, 0));
  if (W !== D) { const ax = W > D ? 1 : 0, az = 1 - ax; g.add(K.cyl(.07, .09, .5, P.stone, 'stone', ax * W * .32, y0 + .25, az * D * .32, 7), dyn(K.gem(.08, glow(ec), ax * W * .32, y0 + .62, az * D * .32), 'bob')); }
  const c = dyn(K.gem(.15, glow(ec), 0, y0 + .95, 0), 'bob'); c.scale.y = 1.4; g.add(c);
  g.add(K.cyl(.015, .015, .4, P.woodD, 'wood', -W * .38, y0 + .2, D * .36, 4), K.box(.15, .11, .015, roof, 'cloth', -W * .38 + .08, y0 + .33, D * .36));
  return { top: y0 + 1.1, eave: y0 + .44, front: r0 * .4, shrine: true };
}
// the element's own small effect: fire brazier, icicles, lightning rod, mossy rocks, a shadow orb, a halo
function touch(g, e, kind, W, D, y0, s, ec) {
  const cx = W / 2 - .13, cz = D / 2 - .13, onTop = kind === 'spawner';
  if (onTop && (e === 'Fire' || e === 'Frost' || e === 'Earth')) g.add(K.gem(.07, glow(ec), 0, s.top + .06, 0));
  if (e === 'Fire') { g.add(K.cyl(.075, .05, .12, '#55545c', 'metal', cx, y0 + .06, cz, 8)); const fl = flame(.4); fl.position.set(cx, y0 + .1, cz); g.add(fl); }
  else if (e === 'Frost') {
    if (!s.shrine) for (let i = 0; i < 4; i++) { const ic = K.cone(.025, .14 + (i % 2) * .06, '#dff4ff', 'metal', -.24 + i * .16, s.eave - .07, s.front + .03, 5); ic.rotation.x = Math.PI; g.add(ic); }
    [[0, .16, .06], [.07, .1, .045], [-.06, .1, .04]].forEach(([dx, h, r]) => { const sh = K.cone(r, h, '#bfe8ff', 'metal', cx + dx, y0 + h / 2, cz - Math.abs(dx), 5); sh.rotation.z = dx * 3; g.add(sh); });
  }
  else if (e === 'Storm') {
    const y = onTop ? s.top : y0; const x = onTop ? 0 : cx, z = onTop ? 0 : cz;
    g.add(K.cyl(.012, .012, .34, P.steel, 'metal', x, y + .15, z, 4)); g.add(dyn(M(new THREE.OctahedronGeometry(.07), glow(ec)), 'pulse')); g.children[g.children.length - 1].position.set(x, y + .34, z);
  }
  else if (e === 'Earth') { const r = seeded(fw2(W, D)); for (const [dx, dz, sc] of [[0, 0, .32], [-.12, .06, .22]]) { const m = rock(sc, P.moss, r); m.position.set(-W / 2 + .14 + dx, y0 + .04, -D / 2 + .14 + dz); g.add(m); } g.add(K.gem(.06, glow(ec), cx, y0 + .07, cz)); }
  else if (e === 'Shadow') {
    const o = dyn(grp(onTop ? 0 : cx, (onTop ? s.top + .22 : y0 + .3), onTop ? 0 : cz), 'bob');
    o.add(K.ball(.09, '#2b2033', 'metal', 0, 0, 0, 10, 8)); const ring = K.torus(.15, .012, glow(ec), 0, 0, 0); ring.rotation.set(1.2, .3, 0); o.add(ring); g.add(o);
  }
  else if (e === 'Light') {
    const h = dyn(grp(onTop ? 0 : 0, onTop ? s.top + .16 : s.top + .1, 0), 'pulse');
    h.add(K.torus(onTop ? .16 : .2, .02, glow(ec), 0, 0, 0)); g.add(h);
  }
}
const fw2 = (W, D) => Math.round(W * 100 + D * 7);

// ---------- moving parts, scenes and camera ----------
const ANIM = {
  flag: (o, t) => { o.rotation.y = Math.sin(t * 1.8 + o.id) * .25; },
  flame: (o, t) => { o.scale.y = 1 + Math.sin(t * 13 + o.id) * .15; },
  bob: (o, t) => { o.position.y = o.userData.y0 + Math.sin(t * 2 + o.id * .7) * .06; o.rotation.y = t * .8; },
  spinBob: (o, t) => { o.rotation.y = t; o.position.y = o.userData.y0 + Math.sin(t * 2 + o.id) * .15; },
  spin: (o, t) => { o.rotation.y = t * 1.2; },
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

// MAP: the campaign as a diorama. Camps, stalls and shrines on a board; roads you walked are gold, roads you can take glow.
const MAPS = 4.2, MAPW = 11.5;
function sMap(d) {
  const floors = d.floors, F = floors.length, VIS = d.visited || [], REACH = d.reach || [], at = d.at;
  const nodePos = n => { const len = floors[n.floor].length; let h = 0; String(n.id).split('').forEach(c => { h = (h * 31 + c.charCodeAt(0)) | 0; });
    return new THREE.Vector3(len > 1 ? MAPW * ((n.col + .5) / len - .5) + ((Math.abs(h >> 3) % 100) / 100 - .5) * 1.4 : 0, 0, -n.floor * MAPS + ((Math.abs(h >> 7) % 100) / 100 - .5) * .8); };
  const sc = baseScene('#bfb08a', [24, 52]); const L = (F - 1) * MAPS + 12, zc = -(F - 1) * MAPS / 2 + 1.5;
  const board = grp(); board.add(K.box(MAPW + 5, 1.4, L, P.dirtD, 'dirt', 0, -.7, zc)); bake(board); sc.add(board);
  sc.add(plane(MAPW + 5, L, groundMat(P.grass, 'grass', 7, L / 2.4), .001, 0, zc), plane(200, 200, groundMat('#7a6a50', 'dirt', 30, 30), -1.4));
  const Pz = {}, nodes = []; floors.forEach(f => f.forEach(n => { Pz[n.id] = nodePos(n); nodes.push(n); }));
  const camp = new THREE.Vector3(0, 0, 4.2);
  const walked = {}; for (let i = 1; i < VIS.length; i++) walked[VIS[i - 1] + '>' + VIS[i]] = 1;
  const roads = grp(), pebbles = [], segs = [];
  const road = (a, b, kind) => {
    const dv = b.clone().sub(a), Lr = dv.length(), m = a.clone().add(b).multiplyScalar(.5); segs.push([a, b]);
    const w = kind === 'walk' ? .62 : kind === 'reach' ? .55 : .36, hex = kind === 'walk' ? '#e2bb7c' : kind === 'reach' ? P.dirt : '#9a7a58';
    const p = plane(w, Lr, new THREE.MeshLambertMaterial({ map: ptex(hex, 'dirt', 1, Math.max(1, Math.round(Lr / 1.5))) }), kind === 'walk' ? .025 : .02, m.x, m.z); p.rotation.z = Math.atan2(dv.x, dv.z); roads.add(p);
    if (kind === 'reach') { const n = Math.floor(Lr / .55); for (let i = 1; i < n; i++) { const q = a.clone().lerp(b, i / n); const s = M(new THREE.SphereGeometry(.07, 6, 4), glow('#ffd77a', false, .99), q.x, .08, q.z); s.userData.k = i / n; s.userData.dyn = true; pebbles.push(s); sc.add(s); } }
    if (kind === 'walk') { const n = Math.floor(Lr / .9); for (let i = 1; i < n; i++) { const q = a.clone().lerp(b, i / n); roads.add(K.ball(.05, P.gold, 'metal', q.x + (i % 2 ? .18 : -.18), .04, q.z)); } }
  };
  nodes.forEach(n => (n.next || []).forEach(m => { if (!Pz[m]) return; road(Pz[n.id], Pz[m], walked[n.id + '>' + m] ? 'walk' : (n.id === at && REACH.includes(m)) ? 'reach' : 'far'); }));
  floors[0].forEach(n => road(camp, Pz[n.id], VIS[0] === n.id ? 'walk' : at == null ? 'reach' : 'far'));
  bake(roads); sc.add(roads);
  const picks = [], rings = [];
  nodes.forEach(n => {
    const g = nodeProp(n); g.position.copy(Pz[n.id]); const vis = VIS.includes(n.id), re = REACH.includes(n.id);
    if (vis && n.id !== at) { const pn = banner(TEAM[0].main, 'Humans', .7, .3); pn.position.set(-.7, .15, -.5); g.add(pn); g.add(K.torus(1.0, .04, glow('#c9932f'), 0, .21, 0)); }
    if (re) { const r = K.torus(1.15, .06, glow('#ffd77a', false, .9), 0, .24, 0); r.userData.dyn = true; g.add(r); rings.push(r); }
    if (n.type === 'boss') { const l = label((n.enemy && n.enemy.name) || 'Boss', { h: .5 }); l.position.set(0, 3.1, 0); g.add(l); }
    g.userData.pick = n.id; sc.add(g, blob(1.2, Pz[n.id].x, Pz[n.id].z)); picks.push(g);
  });
  for (let f = 0; f < F; f++) { const l = label(String(f + 1), { h: .42, fs: 40 }); l.position.set(-MAPW / 2 - .4, .5, -f * MAPS); sc.add(l); }
  const here = banner(TEAM[0].main, 'Humans', 1.9, .75); here.position.copy(at != null && Pz[at] ? Pz[at] : camp).add(new THREE.Vector3(.2, .2, at != null ? .3 : -1.6)); sc.add(here);
  const campG = grp(camp.x, 0, camp.z); [[-1.1, -.2], [1.1, -.1], [0, .9]].forEach(([x, z]) => { const t = tent(TEAM[0].main, .9); t.position.set(x, 0, z); t.rotation.y = Math.atan2(-x, -z); campG.add(t); }); campG.add(fire());
  const cl = label('Your camp', { h: .42 }); cl.position.set(0, 1.9, 0); campG.add(cl); sc.add(campG);
  const selR = K.torus(1.32, .07, glow('#fff1b0', false, .95), 0, .3, 0); selR.userData.dyn = true; selR.visible = false; sc.add(selR);
  scatter(sc, 90, 7, (x, z) => { for (const n of nodes) { const p = Pz[n.id]; if ((p.x - x) ** 2 + (p.z - z) ** 2 < 2.6) return false; } for (const [a, b] of segs) { const ab = b.clone().sub(a), t = Math.max(0, Math.min(1, ((x - a.x) * ab.x + (z - a.z) * ab.z) / ab.lengthSq())), px = a.x + ab.x * t, pz = a.z + ab.z * t; if ((px - x) ** 2 + (pz - z) ** 2 < .7) return false; } return (camp.x - x) ** 2 + (camp.z - z) ** 2 > 5; }, [-MAPW / 2 - 2, MAPW / 2 + 2, -(F - 1) * MAPS - 4, 6], [.45, .75]);
  const zs = REACH.map(id => Pz[id] && Pz[id].z).filter(z => z != null);
  const v = { cz: (zs.length ? zs.reduce((a, b) => a + b, 0) / zs.length : camp.z) + 3 };
  const clamp = [-(F - 1) * MAPS + 2, 7]; v.cz = Math.max(clamp[0], Math.min(clamp[1], v.cz));
  const obj = { sc, picks, map: true, v,
    place() { const asp = W / H, k = Math.max(1, 1.2 / asp); cam.position.set(0, 10.5 * k, v.cz + 7.5 * k); cam.lookAt(0, 0, v.cz - 2.2); return k; },
    drag(dx, dy) { v.cz = Math.max(clamp[0], Math.min(clamp[1], v.cz - dy * .03 * Math.max(1, 700 / H))); },
    tick(t) { rings.forEach(r => { const s = 1 + .06 * Math.sin(t * 3); r.scale.set(s, s, 1); r.material.opacity = .6 + .35 * Math.sin(t * 3); }); pebbles.forEach(p => { p.material.opacity = .3 + .7 * Math.max(0, Math.sin(t * 3 - p.userData.k * 8)); });
      if (selR.visible) { const s = 1 + .05 * Math.sin(t * 5); selR.scale.set(s, s, 1); } },
    sync(d2) { const p = d2.sel != null && Pz[d2.sel]; selR.visible = !!p; if (p) selR.position.set(p.x, .3, p.z);
      // bring the scouted node into view, so the sheet over the bottom of the map doesn't cover it
      if (p && d2.sel !== obj.lastSel) v.cz = Math.max(clamp[0], Math.min(clamp[1], p.z + 4.5)); obj.lastSel = d2.sel; },
  };
  obj.sync(d); return obj;
}
function nodeProp(n) {
  const g = grp(), e = n.enemy, ef = e && e.factions ? e.factions[0] : 'Humans';
  g.add(K.cyl(.95, 1.05, .2, P.stone, 'stone', 0, .1, 0, 14));
  if (n.type === 'battle') { g.add(tent(FCOL[ef] || P.red, .8)); for (const s of [-1, 1]) { const sw = grp(.55 * s, .2, .55); sw.rotation.set(0, 0, s * .55); sw.add(K.box(.07, .75, .02, P.steel, 'metal', 0, .4, 0), K.box(.22, .05, .05, P.gold, 'metal', 0, .05, 0)); g.add(sw); } }
  else if (n.type === 'elite') { g.add(tent('#3a2a30', .85), K.cyl(.05, .06, 1.6, P.woodD, 'wood', .55, .8, .35, 6), K.ball(.2, P.bone, 'skin', .55, 1.7, .35)); for (const s of [-1, 1]) { const h = K.cone(.06, .3, P.bone, 'wood', .55 + s * .2, 1.85, .35, 5); h.rotation.z = -s * .7; g.add(h); } g.add(K.box(.04, .5, .36, FCOL[ef] || P.red, 'cloth', .55, 1.2, .55)); }
  else if (n.type === 'boss') { const s = 1.15; g.add(K.rbox(1.6 * s, 1 * s, 1.4 * s, '#5a5260', 'stone', 0, .6 * s, 0, .05)); for (const x of [-1, 1]) for (const z of [-1, 1]) g.add(K.cyl(.28 * s, .32 * s, 1.6 * s, '#5a5260', 'stone', x * .8 * s, .85 * s, z * .7 * s, 8), K.cone(.38 * s, .55 * s, P.red, 'roof', x * .8 * s, 1.9 * s, z * .7 * s, 8)); g.add(K.rbox(.4, .6, .06, P.ink, 'wood', 0, .45, .72 * s), K.gem(.22, glow('#ff6a4a'), 0, 1.55 * s, 0)); }
  else if (n.type === 'shop') { const st = stall(P.red, .45); st.position.y = .2; g.add(st); }
  else if (n.type === 'event') { for (let i = 0; i < 3; i++) { const a = i / 3 * Math.PI * 2 + .4; const s = K.rbox(.26, .9 - .15 * i, .2, P.rock, 'stone', Math.sin(a) * .55, .55, Math.cos(a) * .55, .05); s.rotation.y = a; g.add(s); } g.add(K.gem(.14, glow('#b9a4e6'), 0, .6, 0)); }
  else if (n.type === 'upgrade') { const a = anvil(.7); a.position.y = .2; g.add(a, K.rbox(.4, .5, .4, P.stoneD, 'stone', .65, .45, -.35, .04), M(new THREE.BoxGeometry(.22, .16, .05), glow('#ff9a3c'), .65, .4, -.14)); }
  return bake(g);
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
    sync(d2) { clearG(minis); picks.length = 0; (d2.picks || []).slice(0, N).forEach((def, i) => { const m = mini(def, { team: 0 }); m.scale.setScalar(.95 * Math.min(1, 1.1 / Math.max(def.w, def.h) + .25)); m.position.set(x0 + i * gap, .05, 2.4); m.userData.pick = i; minis.add(m); picks.push(m); }); },
    tick(t) { candles.forEach((c, i) => { c.scale.y = 1 + Math.sin(t * 11 + i * 3) * .15; }); } };
  obj.sync(d); return obj;
}

// BUILD BOARD: your base as a carved stone board in front of your tower; grass where you can build, rubble where it's locked
function sBoard(d) {
  const gw = d.gw || 5, gh = d.gh || 5, sc = baseScene('#c7b48c', [26, 60]), TX = x => x - (gw - 1) / 2, TZ = y => y - (gh - 1) / 2;
  sc.add(plane(90, 90, groundMat(P.grass, 'grass', 18, 18)));
  const backZ = TZ(0) - 3.4;
  sc.add(plane(3.6, 40, groundMat(P.dirt, 'dirt', 1, 10), .012, 0, backZ - 20), plane(1.4, 2.8, groundMat(P.dirt, 'dirt', 1, 2), .011, 0, TZ(0) - 1.6));
  const tw = tower(0, .55); tw.position.set(0, 0, backZ); sc.add(tw, blob(1.4, 0, backZ));
  let tl = null;
  // the board: a bevelled slab with a darker carved rim and brass caps on the corners
  const slab = grp(); slab.add(K.rbox(gw + .9, .5, gh + .9, P.stoneD, 'stone', 0, .25, 0, .1), K.rbox(gw + .3, .06, gh + .3, '#6e6458', 'stone', 0, .5, 0, .03));
  for (const sx of [-1, 1]) for (const sz of [-1, 1]) slab.add(K.cyl(.16, .2, .14, P.gold, 'metal', sx * (gw / 2 + .3), .55, sz * (gh / 2 + .3), 10));
  bake(slab); sc.add(slab);
  const tiles = grp(); sc.add(tiles);
  const glows = [], frames = [];
  for (let y = 0; y < gh; y++) for (let x = 0; x < gw; x++) {
    const gl = plane(.9, .9, new THREE.MeshBasicMaterial({ color: '#ffd77a', transparent: true, opacity: 0, depthWrite: false }), .62, TX(x), TZ(y)); gl.userData.cell = x + ',' + y; gl.userData.pick = 'c' + x + ',' + y; gl.userData.dyn = true; sc.add(gl); glows.push(gl);
    const fr = grp(TX(x), .63, TZ(y)); fr.userData.dyn = true; const fm = new THREE.MeshBasicMaterial({ color: '#ffe9a8', transparent: true, opacity: 0, depthWrite: false, toneMapped: false });
    for (const [w, dd, ox, oz] of [[.9, .04, 0, -.43], [.9, .04, 0, .43], [.04, .9, -.43, 0], [.04, .9, .43, 0]]) fr.add(M(new THREE.BoxGeometry(w, .02, dd), fm, ox, 0, oz));
    fr.userData.cell = x + ',' + y; sc.add(fr); frames.push(fr);
  }
  const mine = grp(TX(0) - 2.3, 0, TZ(gh - 1) - 1);
  mine.add(K.rbox(1.6, 1.2, 1, '#8f8372', 'stone', 0, .6, -.3, .06), M(new THREE.BoxGeometry(.7, .75, .05), glow('#2a1d14'), 0, .38, .21), K.box(.12, .9, .12, P.woodD, 'wood', -.4, .45, .25), K.box(.12, .9, .12, P.woodD, 'wood', .4, .45, .25), K.box(1, .12, .14, P.woodD, 'wood', 0, .92, .25));
  mine.add(K.rbox(.6, .3, .4, '#55545c', 'metal', .1, .3, .8, .04)); for (let i = 0; i < 5; i++) mine.add(K.ball(.1, P.gold, 'metal', -.05 + i * .07, .5, .8)); bake(mine); sc.add(mine);
  let ml = null;
  const r0 = seeded(11); for (const [x, z, s] of [[TX(gw - 1) + 2.6, TZ(1), 1], [TX(gw - 1) + 2.2, TZ(gh - 1) + .6, .8], [TX(0) - 2.8, TZ(0) - .6, .9]]) { const t = tree(s); t.position.set(x, 0, z); sc.add(t, blob(1, x, z)); }
  const deco = grp(); for (let i = 0; i < 6; i++) { const m = rock(.5 + r0() * .5, P.rock, r0); m.position.set((r0() - .5) * 14, .05, TZ(gh - 1) + 2 + r0() * 3); deco.add(m); } bake(deco); sc.add(deco);
  const holder = grp(); sc.add(holder); const sel = grp(); sc.add(sel);
  const picks = [];
  const obj = { sc, picks, v: view({ ty: .2, tz: .1, dist: 9.6, el: 52, range: 26, sway: 2, fitW: 1.15 }),
    sync(d2) {
      // tiles are rebuilt each time: tiles unlock between rounds, and placed buildings pave their tiles
      [tiles, holder, sel].forEach(clearG); picks.length = 0;
      const unl = d2.unlocked || {}, occ = {}; (d2.placed || []).forEach(p => { for (let dy = 0; dy < p.h; dy++) for (let dx = 0; dx < p.w; dx++) occ[(p.x + dx) + ',' + (p.y + dy)] = 1; });
      const tg = grp(), rr = seeded(5);
      for (let y = 0; y < gh; y++) for (let x = 0; x < gw; x++) {
        const k = x + ',' + y, X = TX(x), Z = TZ(y);
        if (occ[k]) tg.add(K.rbox(.94, .07, .94, '#b8aa90', 'stone', X, .54, Z, .025));
        else if (unl[k]) { tg.add(K.rbox(.94, .08, .94, P.grass, 'leaf', X, .54, Z, .03)); for (let i = 0; i < 3; i++) tg.add(K.cone(.035, .1 + rr() * .06, i % 2 ? P.leaf2 : P.leaf, 'leaf', X + (rr() - .5) * .7, .62, Z + (rr() - .5) * .7, 4)); }
        else { tg.add(K.rbox(.94, .1, .94, '#5c5560', 'stone', X, .55, Z, .03)); for (let i = 0; i < 2; i++) { const m = rock(.28 + rr() * .2, '#6e6874', rr); m.position.set(X + (rr() - .5) * .55, .62, Z + (rr() - .5) * .55); tg.add(m); } }
      }
      bake(tg); tiles.add(tg);
      (d2.placed || []).forEach(p => {
        const m = mini(p.def, { team: 0, lv: p.level, w: p.w, h: p.h }); m.position.set(TX(p.x) + (p.w - 1) / 2, .58, TZ(p.y) + (p.h - 1) / 2); m.userData.pick = 'b' + p.uid; holder.add(m); picks.push(m);
        if (d2.sel === p.uid) { const fx = TX(p.x) + (p.w - 1) / 2, fz = TZ(p.y) + (p.h - 1) / 2, gm = glow('#ffd77a');
          for (const [w, dd, ox, oz] of [[p.w, .07, 0, -p.h / 2], [p.w, .07, 0, p.h / 2], [.07, p.h, -p.w / 2, 0], [.07, p.h, p.w / 2, 0]]) sel.add(M(new THREE.BoxGeometry(w + .07, .07, dd), gm, fx + ox, .64, fz + oz)); }
      });
      picks.push(...glows);
      const ok = new Set(d2.ok || []); glows.forEach(g => { g.userData.ok = ok.has(g.userData.cell); }); frames.forEach(f => { f.userData.ok = ok.has(f.userData.cell); f.visible = f.userData.ok; });
      [ml, tl].forEach(l => { if (l) { sc.remove(l); l.material.map.dispose(); l.material.dispose(); } });
      ml = label('Gold mine Lv ' + (d2.mine || 0), { h: .36 }); ml.position.set(mine.position.x, 1.75, mine.position.z); sc.add(ml);
      tl = label('Tower Lv ' + (d2.towerLvl || 0), { h: .36 }); tl.position.set(0, 4.7, backZ); sc.add(tl);
    },
    tick(t) { const a = .22 + .16 * Math.sin(t * 4); glows.forEach(g => { g.material.opacity = g.userData.ok ? a : 0; }); frames.forEach(f => { if (f.visible) f.children[0].material.opacity = .55 + .4 * Math.sin(t * 4); }); sel.children.forEach(c => { c.scale.y = 1 + .5 * Math.sin(t * 5); }); } };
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
  (d.placed || []).forEach(p => { const m = mini(p.def, { team: 1, lv: p.level, w: p.w, h: p.h }); m.position.set(p.x - (gw - 1) / 2 + (p.w - 1) / 2, .45, p.y - (gh - 1) / 2 + (p.h - 1) / 2); board.add(m); });
  const fl = label('Enemy base', { h: .4 }); fl.position.set(0, 1.9, -gh / 2 - .2); board.add(fl); sc.add(board);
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
        const m = mini(def, {}); m.position.y = 1.1; m.scale.setScalar(1.15 / Math.max(1, Math.max(def.w, def.h) * .75)); m.userData.dyn = true; g.add(m);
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
const BUILD = { title: sTitle, map: sMap, war: sWar, board: sBoard, report: sReport, spoils: sSpoils, market: sMarket, event: sEvent, anvil: sAnvil, end: sEnd };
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
  const t = still.matches ? 0 : (performance.now() - S.t0) / 1000;
  try {
    const k = cur.place ? cur.place(t) : placeCam(cur.v, t);
    if (cur.fog0) { cur.sc.fog.near = cur.fog0[0] * k; cur.sc.fog.far = cur.fog0[1] * k; }
    if (cur.tick) cur.tick(t); animate(cur.sc, t); S.r.render(cur.sc, cam);
  } catch (err) { fail(err); }
}
function hook(cv) {
  let down = null, moved = 0;
  cv.addEventListener('pointerdown', e => { down = { x: e.clientX, y: e.clientY, id: e.pointerId }; moved = 0; });
  cv.addEventListener('pointermove', e => {
    if (!down || e.pointerId !== down.id || !S.cur) return; const dx = e.clientX - down.x, dy = e.clientY - down.y; moved += Math.abs(dx) + Math.abs(dy); down.x = e.clientX; down.y = e.clientY;
    if (moved < 6) return;
    if (S.cur.drag) S.cur.drag(dx, dy); else if (S.cur.v) S.cur.v.user = Math.max(-S.cur.v.range, Math.min(S.cur.v.range, S.cur.v.user + dx * .25));
  });
  cv.addEventListener('pointerup', e => { if (down && moved < 8) tap(e); down = null; });
  cv.addEventListener('pointercancel', () => { down = null; });
  cv.addEventListener('wheel', e => { if (S.cur && S.cur.drag) { e.preventDefault(); S.cur.drag(0, -e.deltaY * .5); } }, { passive: false });
}
function tap(e) {
  const cur = S.cur; if (!cur || !cur.picks || !cur.picks.length || !S.onPick) return;
  const r = S.r.domElement.getBoundingClientRect();
  ray.setFromCamera(new THREE.Vector2((e.clientX - r.left) / r.width * 2 - 1, -(e.clientY - r.top) / r.height * 2 + 1), cam);
  for (const hit of ray.intersectObjects(cur.picks, true)) {
    let pick = null, hidden = false;
    for (let o = hit.object; o; o = o.parent) { if (!o.visible) hidden = true; if (pick == null && o.userData.pick != null) pick = o.userData.pick; }
    if (hidden || pick == null) continue;
    if (navigator.vibrate) try { navigator.vibrate(8); } catch (_) { }
    S.onPick(pick); return;
  }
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
    if (cur.drag) cur.drag(dx, dy); else if (cur.v) cur.v.user = Math.max(-cur.v.range, Math.min(cur.v.range, cur.v.user + dx * .25)); else return false;
    return true;
  },
  BUILD, // for the self-test
};
window.Screens3D = Screens3D;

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
  put('board', () => { const s0 = side || { unlocked: { '0,0': 1, '1,0': 1 }, placed: [] }; return sBoard({ gw: CFG.gridW, gh: CFG.gridH, unlocked: s0.unlocked, placed: [{ uid: 1, def: defs[0], x: 0, y: 0, w: defs[0].w, h: defs[0].h, level: 2 }], sel: 1, ok: Object.keys(s0.unlocked), mine: 1, towerLvl: 1 }); });
  put('report', () => sReport({ ruin: 1, gw: CFG.gridW, gh: CFG.gridH, foeFaction: 'Orcs', placed: [{ def: defs[1], x: 1, y: 1, w: defs[1].w, h: defs[1].h, level: 1 }] }));
  put('spoils', () => sSpoils({ defs: some, sel: 0 }));
  put('market', () => sMarket({ items: [{ kind: 'building', def: defs[2], price: 40 }, { kind: 'building', def: defs[5], price: 60, sold: true }, { kind: 'relic', tag: 'Fire', price: 50 }, { kind: 'tower', id: 'hp', price: 30 }, { kind: 'tower', id: 'dmg', price: 30 }] }));
  put('event', () => sEvent({ def: defs[3], faction: 'Elves', element: 'Storm', axis: 'faction', tag: 'Elves' }));
  put('anvil', () => sAnvil({ defs: some }));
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
