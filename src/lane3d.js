// Tug of War battle demo: the 3D battle lane in the hand-painted style.
// It only draws: it reads the battle state (st.units, st.fx, st.phase) and never changes it. ui.js keeps the 2D lane
// as the fallback, and uses this view when the module loads and WebGL starts.
// Units share six bodies by role (soldier, brute, archer, caster, flyer, siege). Each body is cut into a few rigid
// parts, and each part is one instanced mesh for every unit of that body, so 150 units cost about 25 draw calls.
// The main cloth is the team colour, the trim is the element colour.
import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';

// ---------- palette (from the art style page) ----------
const P = {
  steel: '#b9c1c9', steelD: '#7f8994', gold: '#e3b24f', leather: '#7c5233', leatherD: '#5a3b25', wood: '#a5713f', woodD: '#6a4428', skin: '#e9b48f',
  ogre: '#8ea566', ogreD: '#667a48', stone: '#bdb09a', stoneD: '#8f8372', dark: '#3a3340', ink: '#231c26', grass: '#7db24b', dirt: '#c99a63',
  leaf: '#4f9a45', leaf2: '#72b14c', bark: '#6e4a2e', rock: '#9b968d', cream: '#f1e6cf', bat: '#4b3f5e', batD: '#352b44', hay: '#d8b85a',
};
const TEAMS = [{ main: '#3d6fd6', trim: '#263f7d', glow: '#8fd0ff' }, { main: '#cc4538', trim: '#7c2a22', glow: '#ffb27a' }];
const ECOL = { Fire: '#F28A3C', Frost: '#9FD8F5', Storm: '#D9C8FF', Earth: '#C9A66B', Shadow: '#B9A4E6', Light: '#F2E3A0' };
const FCOL = { Humans: '#3F6FB5', Dwarves: '#A8742A', Elves: '#2E8B57', Orcs: '#8A4B2A', Undead: '#6B5B95', Demons: '#A12F3B' };
const NEUTRAL = '#e6e3df'; // painted under the team and element tints

// ---------- lane to world ----------
const SX = 0.5, SZ = 0.85, LANE_HALF = 7; // SZ: how wide the lane is drawn (visual only: the rules keep their lane)
const wx = pos => (pos - 50) * SX, wz = lat => (lat || 0) * SZ;
const TOWER_X = [wx(-3.5), wx(103.5)];

// ---------- helpers ----------
function rng(seed) { return () => { seed |= 0; seed = seed + 0x6D2B79F5 | 0; let t = Math.imul(seed ^ seed >>> 15, 1 | seed); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
function hsl(hex) {
  const n = parseInt(hex.slice(1), 16), r = (n >> 16 & 255) / 255, g = (n >> 8 & 255) / 255, b = (n & 255) / 255, mx = Math.max(r, g, b), mn = Math.min(r, g, b), l = (mx + mn) / 2; let h = 0, s = 0;
  if (mx !== mn) { const d = mx - mn; s = l > 0.5 ? d / (2 - mx - mn) : d / (mx + mn); h = mx === r ? (g - b) / d + (g < b ? 6 : 0) : mx === g ? (b - r) / d + 2 : (r - g) / d + 4; h *= 60; }
  return [h, s * 100, l * 100];
}
const cl = v => Math.max(0, Math.min(100, v));
const ease = x => { x = Math.max(0, Math.min(1, x)); return x * x * (3 - 2 * x); };
const kf = (x, a, b) => Math.max(0, Math.min(1, (x - a) / (b - a)));
const lerp = (a, b, k) => a + (b - a) * k;
const piv = (x = 0, y = 0, z = 0) => { const g = new THREE.Group(); g.position.set(x, y, z); return g; };

// hand-painted surface (the art page's painter): base colour, brush strokes, detail per kind, top light and bottom shade, dark edges
function paint(x, N, hex, k) {
  const r = rng(parseInt(hex.slice(1), 16) ^ (k.charCodeAt(0) * 7919 + k.length));
  const [h, s, l] = hsl(hex);
  const col = (dh, ds, dl, a) => `hsla(${(h + dh).toFixed(1)},${cl(s + ds).toFixed(1)}%,${cl(l + dl).toFixed(1)}%,${a.toFixed(2)})`;
  x.fillStyle = col(0, 0, 0, 1); x.fillRect(0, 0, N, N); x.lineCap = 'round';
  const f = N / 128;
  const strokes = (n, len, w, jit, ang, spread = 0.9) => {
    for (let i = 0; i < n; i++) {
      const px = r() * N, py = r() * N, a = ang + (r() - 0.5) * spread, L = len * f * (0.5 + r()), ex = px + Math.cos(a) * L, ey = py + Math.sin(a) * L;
      x.strokeStyle = col((r() - 0.5) * jit, (r() - 0.5) * 12, (r() - 0.5) * 2 * jit, 0.16 + r() * 0.3); x.lineWidth = w * f * (0.5 + r()); x.beginPath(); x.moveTo(px, py);
      x.quadraticCurveTo((px + ex) / 2 + (r() - 0.5) * 10 * f, (py + ey) / 2 + (r() - 0.5) * 10 * f, ex, ey); x.stroke();
    }
  };
  const line = (x1, y1, x2, y2, c2, w) => { x.strokeStyle = c2; x.lineWidth = w * f; x.beginPath(); x.moveTo(x1 * f, y1 * f); x.lineTo(x2 * f, y2 * f); x.stroke(); };
  const dot = (px, py, rad, c2) => { x.fillStyle = c2; x.beginPath(); x.arc(px, py, rad * f, 0, 7); x.fill(); };
  const ink = 'rgba(45,28,30,.5)', shine = 'rgba(255,246,222,.3)';
  if (k === 'grass') { strokes(300, 9, 2.6, 16, -Math.PI / 2, 0.7); for (let i = 0; i < 10; i++) dot(r() * N, r() * N, 1.6, r() < 0.5 ? '#f3dd6f' : '#f6f1e4'); return; }
  if (k === 'water') { strokes(160, 22, 4, 8, 0, 0.25); for (let i = 0; i < 18; i++) { x.strokeStyle = 'rgba(255,255,255,.35)'; x.lineWidth = 1.6 * f; const px = r() * N, py = r() * N; x.beginPath(); x.ellipse(px, py, (6 + r() * 8) * f, (2 + r() * 2) * f, 0, 0, Math.PI); x.stroke(); } return; }
  if (k === 'dirt') { strokes(170, 18, 6, 10, 0, 0.5); for (let i = 0; i < 26; i++) dot(r() * N, r() * N, 1 + r() * 2.4, col(0, -12, r() < 0.5 ? 16 : -16, 0.75)); return; }
  strokes(80, 26, 7, 13, (k === 'wood' || k === 'cloth') ? Math.PI / 2 : -0.5);
  if (k === 'stone') { for (let y = 0, row = 0; y < 128; y += 21, row++) { line(0, y, 128, y, ink, 2.5); line(0, y + 3, 128, y + 3, shine, 2); for (let bx = row % 2 * 16; bx < 128; bx += 32) line(bx, y, bx, y + 21, ink, 2.5); } }
  else if (k === 'wood') { for (let px = 0; px < 128; px += 32) line(px, 0, px, 128, ink, 2.5); for (let i = 0; i < 10; i++) { const px = r() * N; x.strokeStyle = col(0, 0, -14, 0.45); x.lineWidth = 1.2 * f; x.beginPath(); x.moveTo(px, 0); for (let y = 0; y <= N; y += 16 * f) x.lineTo(px + Math.sin(y / f * 0.08 + i) * 3 * f, y); x.stroke(); } }
  else if (k === 'roof') { for (let y = 8, row = 0; y < 128; y += 16, row++) { line(0, y, 128, y, ink, 2); for (let px = row % 2 * 8; px < 136; px += 16) { x.strokeStyle = shine; x.lineWidth = 2 * f; x.beginPath(); x.arc(px * f, (y - 8) * f, 7 * f, 0.2, Math.PI - 0.2); x.stroke(); } } }
  else if (k === 'metal') { line(-10, 110, 120, -10, 'rgba(255,255,255,.55)', 10); line(30, 135, 140, 30, 'rgba(255,255,255,.3)', 5); dot(40 * f, 40 * f, 7, 'rgba(255,255,255,.5)'); }
  else if (k === 'cloth') { for (let i = 0; i < 5; i++) { const px = r() * 128; line(px, 0, px + (r() - 0.5) * 20, 128, col(0, 0, -16, 0.35), 5 + r() * 5); } }
  else if (k === 'leaf') { for (let i = 0; i < 26; i++) dot(r() * N, r() * N, 5 + r() * 9, col((r() - 0.5) * 16, 0, (r() - 0.4) * 24, 0.5)); }
  else if (k === 'skin') { dot(64 * f, 70 * f, 30, col(-8, 8, -6, 0.25)); }
  const g = x.createLinearGradient(0, 0, 0, N);
  g.addColorStop(0, 'rgba(255,236,196,.45)'); g.addColorStop(0.4, 'rgba(255,236,196,0)'); g.addColorStop(0.6, 'rgba(48,22,44,0)'); g.addColorStop(1, 'rgba(48,22,44,.5)');
  x.fillStyle = g; x.fillRect(0, 0, N, N);
  if (k !== 'leaf' && k !== 'skin') { x.strokeStyle = 'rgba(40,22,28,.32)'; x.lineWidth = 8 * f; x.strokeRect(0, 0, N, N); }
}
function tileTex(hex, k, rx, ry) {
  const c = document.createElement('canvas'); c.width = c.height = 128; paint(c.getContext('2d'), 128, hex, k);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(rx, ry); t.anisotropy = 4; return t;
}

// ---------- one atlas for every unit surface, so a body part is one mesh with one material ----------
const CELL = 128, PAD = 8, AT_COLS = 8, AT = CELL * AT_COLS;
const cells = new Map();
function cellOf(hex, k) { const key = hex + '|' + k; if (!cells.has(key)) { if (cells.size >= AT_COLS * AT_COLS) throw new Error('atlas full'); cells.set(key, { i: cells.size, hex, k }); } return cells.get(key); }
function buildAtlas() {
  const c = document.createElement('canvas'); c.width = c.height = AT; const x = c.getContext('2d');
  const tmp = document.createElement('canvas'); tmp.width = tmp.height = CELL; const tx = tmp.getContext('2d');
  for (const cell of cells.values()) {
    const cx = (cell.i % AT_COLS) * CELL, cy = Math.floor(cell.i / AT_COLS) * CELL;
    tx.clearRect(0, 0, CELL, CELL); paint(tx, CELL, cell.hex, cell.k);
    x.drawImage(tmp, cx, cy, CELL, CELL); // the border gets the same colours, so smaller mip levels don't bleed in a neighbour
    x.drawImage(tmp, cx + PAD, cy + PAD, CELL - 2 * PAD, CELL - 2 * PAD);
  }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t;
}

// ---------- shader extras: darker near the ground, warm rim light, team and element tints, hit flash, frost, cloak ----------
function enhance(m, o) {
  m.onBeforeCompile = sh => {
    let vs = sh.vertexShader.replace('#include <common>', '#include <common>\nvarying float vAOy;' + (o.unit ? '\nattribute float aMask;\nattribute vec3 iTeam;\nattribute vec3 iElem;\nattribute vec4 iFx;\nvarying float vMask;\nvarying vec3 vTeam;\nvarying vec3 vElem;\nvarying vec4 vFx;' : ''));
    vs = vs.replace('#include <project_vertex>', '#include <project_vertex>\n#ifdef USE_INSTANCING\n vAOy=(modelMatrix*instanceMatrix*vec4(transformed,1.0)).y;\n#else\n vAOy=(modelMatrix*vec4(transformed,1.0)).y;\n#endif' + (o.unit ? '\n vMask=aMask; vTeam=iTeam; vElem=iElem; vFx=iFx;' : ''));
    sh.vertexShader = vs;
    let fs = sh.fragmentShader.replace('#include <common>', '#include <common>\nvarying float vAOy;' + (o.unit ? '\nvarying float vMask;\nvarying vec3 vTeam;\nvarying vec3 vElem;\nvarying vec4 vFx;' : ''));
    if (o.unit) fs = fs.replace('#include <map_fragment>', '#include <map_fragment>\nif(vFx.z>0.5&&mod(floor(gl_FragCoord.x)+floor(gl_FragCoord.y),2.0)<1.0)discard;\nif(vMask>0.5)diffuseColor.rgb*=(vMask<1.5?vTeam:vElem);');
    const rim = o.rim ? `{float fr=1.0-saturate(dot(normal,normalize(vViewPosition)));outgoingLight+=vec3(1.0,0.84,0.6)*pow(fr,2.4)*${o.rim.toFixed(2)};}` : '';
    const fx = o.unit ? 'outgoingLight=mix(outgoingLight,vec3(0.62,0.86,1.0),vFx.y*0.55);outgoingLight=mix(outgoingLight,vec3(1.0),vFx.x*0.8);' : '';
    fs = fs.replace('#include <opaque_fragment>', `outgoingLight*=mix(${o.aoMin.toFixed(2)},1.0,smoothstep(0.0,${o.aoH.toFixed(2)},vAOy));\n${rim}\n${fx}\n#include <opaque_fragment>`);
    sh.fragmentShader = fs;
  };
  m.customProgramCacheKey = () => JSON.stringify(o);
  return m;
}

// ---------- a modelling kit: every part remembers its paint (colour, surface kind) and its tint ----------
// colour 'T' is the team colour, 'E' the element colour, anything else a fixed colour
const dummy = new THREE.MeshBasicMaterial();
// DET 1 builds the full model; DET 0 a light one (plain boxes, fewer sides) for phones and crowded lanes
let DET = 1;
const K = {
  M(g, hex, k, x = 0, y = 0, z = 0) { const m = new THREE.Mesh(g, dummy); m.position.set(x, y, z); m.userData.paint = [hex, k]; return m; },
  box: (w, h, d, hex, k, x, y, z) => K.M(new THREE.BoxGeometry(w, h, d), hex, k, x, y, z),
  rbox: (w, h, d, hex, k, x, y, z, r = 0.07) => { const rr = Math.min(r, Math.min(w, h, d) / 2 - 0.004); return K.M(DET && rr > 0.03 ? new RoundedBoxGeometry(w, h, d, 1, rr) : new THREE.BoxGeometry(w, h, d), hex, k, x, y, z); },
  ball: (r, hex, k, x, y, z, ws = 10, hs = 7) => K.M(new THREE.SphereGeometry(r, DET ? ws : 6, DET ? hs : 4), hex, k, x, y, z),
  cap: (r, len, hex, k, x, y, z, seg = 7) => K.M(new THREE.CapsuleGeometry(r, len, DET ? 2 : 1, DET ? seg : 4), hex, k, x, y, z),
  cyl: (rt, rb, h, hex, k, x, y, z, seg = 10) => K.M(new THREE.CylinderGeometry(rt, rb, h, DET ? seg : Math.max(4, Math.ceil(seg * 0.5))), hex, k, x, y, z),
  cone: (r, h, hex, k, x, y, z, seg = 8) => K.M(new THREE.ConeGeometry(r, h, DET ? seg : Math.max(4, Math.ceil(seg * 0.6))), hex, k, x, y, z),
  ring: (r, t, hex, k, x, y, z) => { const m = K.M(new THREE.TorusGeometry(r, t, DET ? 5 : 3, DET ? 12 : 6), hex, k, x, y, z); m.rotation.x = Math.PI / 2; return m; },
};
const eyes = (par, y, z, sp = 0.1) => par.add(K.rbox(0.07, 0.1, 0.05, P.ink, 'wood', -sp, y, z, 0.02), K.rbox(0.07, 0.1, 0.05, P.ink, 'wood', sp, y, z, 0.02));
function mitt(par, hex, y, sx, r = 0.2, z = 0.03) { const palm = K.ball(r, hex, 'cloth', 0, y, z); palm.scale.set(0.95, 0.85, 1.12); const th = K.cap(r * 0.32, r * 0.5, hex, 'cloth', -sx * r * 0.75, y + r * 0.15, z + r * 0.45, 6); th.rotation.set(0.6, 0, sx * 0.5); par.add(palm, th); }

// ---------- the six bodies (built facing +z, feet at y 0) ----------
function soldier() {
  const root = piv(), body = piv(); root.add(body);
  const legL = piv(-0.22, 0.64, 0), legR = piv(0.22, 0.64, 0);
  for (const lg of [legL, legR]) { lg.add(K.cap(0.15, 0.2, P.leather, 'cloth', 0, -0.2, 0), K.ball(0.13, P.steel, 'metal', 0, -0.33, 0.11), K.rbox(0.32, 0.22, 0.46, P.dark, 'wood', 0, -0.53, 0.06, 0.08)); body.add(lg); }
  body.add(K.rbox(0.7, 0.32, 0.56, 'E', 'cloth', 0, 0.74, 0, 0.1), K.rbox(0.98, 0.78, 0.66, 'T', 'cloth', 0, 1.22, 0, 0.16), K.rbox(0.84, 0.56, 0.2, P.steel, 'metal', 0, 1.3, 0.27, 0.08),
    K.rbox(1.05, 0.14, 0.72, P.leather, 'wood', 0, 0.88, 0, 0.05), K.rbox(0.2, 0.17, 0.09, P.gold, 'metal', 0, 0.88, 0.38, 0.03), K.rbox(0.46, 0.5, 0.06, 'T', 'cloth', 0, 0.57, 0.37, 0.025));
  // back banner: the clearest team marker from far away
  body.add(K.cyl(0.035, 0.035, 1.75, P.wood, 'wood', 0, 1.85, -0.37, 6), K.ball(0.07, P.gold, 'metal', 0, 2.75, -0.37, 8, 6), K.rbox(0.04, 0.52, 0.46, 'T', 'cloth', 0, 2.36, -0.6, 0.02), K.rbox(0.05, 0.08, 0.48, 'E', 'cloth', 0, 2.62, -0.6, 0.02));
  const head = piv(0, 1.82, 0); body.add(head);
  head.add(K.ball(0.3, P.skin, 'skin'), K.M(new THREE.SphereGeometry(0.35, 12, 5, 0, Math.PI * 2, 0, Math.PI / 2), P.steel, 'metal', 0, 0.03, 0), K.cyl(0.38, 0.38, 0.05, P.steelD, 'metal', 0, 0.03, 0, 12),
    K.rbox(0.07, 0.22, 0.06, P.steel, 'metal', 0, -0.02, 0.33, 0.02), K.rbox(0.1, 0.26, 0.58, 'E', 'cloth', 0, 0.42, -0.02, 0.04));
  eyes(head, -0.02, 0.28);
  const arms = [];
  for (const sx of [-1, 1]) {
    const a = piv(sx * 0.62, 1.44, 0); const pad = K.ball(0.33, 'T', 'cloth', 0, 0.06, 0); pad.scale.set(1.1, 0.8, 1.1);
    a.add(pad, K.ring(0.33, 0.04, P.gold, 'metal', 0, 0, 0), K.cap(0.13, 0.24, 'E', 'cloth', 0, -0.28, 0), K.cyl(0.16, 0.15, 0.2, P.steel, 'metal', 0, -0.5, 0)); mitt(a, P.leather, -0.68, sx, 0.21); body.add(a); arms.push(a);
  }
  const [armL, armR] = arms;
  const sw = piv(0, -0.68, 0.07); armR.add(sw);
  const grip = K.cyl(0.05, 0.05, 0.32, P.leather, 'wood', 0, 0, 0, 6); grip.rotation.x = Math.PI / 2;
  const tip = K.cone(0.1, 0.26, P.steel, 'metal', 0, 0, 1.62, 4); tip.rotation.x = Math.PI / 2; tip.scale.set(1, 1, 0.35);
  sw.add(grip, K.rbox(0.52, 0.1, 0.11, P.gold, 'metal', 0, 0, 0.18, 0.04), K.rbox(0.19, 0.05, 1.25, P.steel, 'metal', 0, 0, 0.86, 0.02), tip);
  const sh = piv(-0.27, -0.44, 0.1); armL.add(sh);
  const disc = K.cyl(0.54, 0.54, 0.1, 'T', 'wood', 0, 0, 0, 14); disc.rotation.z = Math.PI / 2;
  const rim = K.M(new THREE.TorusGeometry(0.54, 0.05, 5, 14), 'E', 'metal'); rim.rotation.y = Math.PI / 2;
  sh.add(disc, rim, K.ball(0.13, P.gold, 'metal', -0.07, 0, 0, 8, 6));
  return { root, parts: { body, legL, legR, armL, armR } };
}
function brute() {
  const root = piv(), body = piv(); root.add(body);
  const legL = piv(-0.34, 0.58, 0), legR = piv(0.34, 0.58, 0);
  for (const lg of [legL, legR]) { lg.add(K.cap(0.23, 0.14, P.ogre, 'skin', 0, -0.18, 0), K.cyl(0.25, 0.25, 0.1, 'T', 'cloth', 0, -0.38, 0), K.rbox(0.52, 0.2, 0.62, P.ogreD, 'wood', 0, -0.49, 0.06, 0.09)); body.add(lg); }
  body.add(K.rbox(0.5, 0.48, 0.06, 'T', 'cloth', 0, 0.36, 0.36, 0.025), K.rbox(1.06, 0.42, 0.74, 'E', 'cloth', 0, 0.68, 0, 0.14), K.rbox(1.14, 0.14, 0.8, P.leather, 'wood', 0, 0.86, 0, 0.05), K.rbox(0.24, 0.2, 0.1, P.gold, 'metal', 0, 0.86, 0.41, 0.04));
  const chest = piv(0, 0.92, 0); chest.rotation.x = 0.28; body.add(chest);
  chest.add(K.rbox(1.45, 0.98, 0.95, P.ogre, 'skin', 0, 0.46, 0, 0.3), K.ball(0.5, P.ogre, 'skin', 0, 0.18, 0.28, 12, 8), K.rbox(0.3, 1.05, 1.0, P.leather, 'wood', 0.34, 0.5, 0, 0.06),
    K.rbox(0.6, 0.08, 0.05, 'T', 'cloth', -0.25, 0.62, 0.49, 0.02), K.rbox(0.6, 0.08, 0.05, 'T', 'cloth', -0.25, 0.46, 0.49, 0.02));
  const head = piv(0, 0.98, 0.5); chest.add(head);
  head.add(K.ball(0.28, P.ogre, 'skin'), K.rbox(0.4, 0.2, 0.3, P.ogre, 'skin', 0, -0.14, 0.08, 0.08), K.rbox(0.46, 0.1, 0.16, P.ogreD, 'skin', 0, 0.11, 0.2, 0.04)); eyes(head, 0.03, 0.26, 0.1);
  for (const sx of [-1, 1]) { const tk = K.cone(0.06, 0.24, P.cream, 'cloth', sx * 0.13, -0.08, 0.24, 6); tk.rotation.x = -0.5; const ear = K.cone(0.08, 0.2, P.ogre, 'skin', sx * 0.3, 0.05, 0, 6); ear.rotation.z = -sx * 1.2; head.add(tk, ear); }
  const arms = [];
  for (const sx of [-1, 1]) { const a = piv(sx * 0.84, 1.58, 0.1); a.add(K.ball(0.3, P.ogre, 'skin'), K.cap(0.24, 0.42, P.ogre, 'skin', 0, -0.42, 0), K.cyl(0.27, 0.27, 0.14, 'T', 'cloth', 0, -0.66, 0)); mitt(a, P.ogre, -0.86, sx, 0.34, 0.04); body.add(a); arms.push(a); }
  const [armL, armR] = arms;
  const pad = K.ball(0.42, 'T', 'metal', 0, 0.1, 0, 12, 8); pad.scale.set(1.05, 0.75, 1.05); armL.add(pad, K.ring(0.4, 0.05, 'E', 'metal', 0, 0.02, 0));
  for (const [dx, dz] of [[-0.14, 0], [0.1, 0.12], [0.02, -0.15]]) armL.add(K.cone(0.08, 0.3, P.steel, 'metal', dx, 0.48, dz, 6));
  const club = piv(0, -0.86, 0.1); armR.add(club);
  const cb = K.cyl(0.32, 0.1, 1.5, P.wood, 'wood', 0, 0, 0.72); cb.rotation.x = Math.PI / 2;
  const band = K.cyl(0.3, 0.3, 0.12, 'E', 'metal', 0, 0, 1.1); band.rotation.x = Math.PI / 2;
  club.add(cb, band);
  for (let i = 0; i < 5; i++) { const a = i / 5 * Math.PI * 2, sp = K.cone(0.07, 0.24, P.steel, 'metal', Math.cos(a) * 0.33, Math.sin(a) * 0.33, 1.28, 6); sp.rotation.z = a - Math.PI / 2; club.add(sp); }
  return { root, parts: { body, legL, legR, armL, armR } };
}
function archer() {
  const root = piv(), body = piv(); root.add(body);
  const legL = piv(-0.18, 0.62, 0), legR = piv(0.18, 0.62, 0);
  for (const lg of [legL, legR]) { lg.add(K.cap(0.13, 0.2, P.leather, 'cloth', 0, -0.2, 0), K.cyl(0.15, 0.15, 0.12, P.leatherD, 'wood', 0, -0.4, 0), K.rbox(0.28, 0.18, 0.42, P.dark, 'wood', 0, -0.52, 0.06, 0.07)); body.add(lg); }
  body.add(K.rbox(0.56, 0.3, 0.46, P.leather, 'cloth', 0, 0.74, 0, 0.09), K.rbox(0.78, 0.68, 0.52, 'T', 'cloth', 0, 1.16, 0, 0.15), K.rbox(0.6, 0.5, 0.12, P.leather, 'wood', 0, 1.14, 0.24, 0.05),
    K.rbox(0.86, 0.11, 0.56, P.leatherD, 'wood', 0, 0.86, 0, 0.04), K.rbox(0.14, 0.14, 0.08, P.gold, 'metal', 0, 0.86, 0.29, 0.03), K.ring(0.3, 0.07, 'E', 'cloth', 0, 1.5, 0));
  const q = piv(0.22, 1.32, -0.36); q.rotation.x = -0.35; body.add(q);
  q.add(K.cyl(0.15, 0.12, 0.66, P.leather, 'wood', 0, 0, 0), K.cyl(0.16, 0.16, 0.06, P.gold, 'metal', 0, 0.3, 0));
  for (const dx of [-0.07, 0, 0.07]) q.add(K.box(0.06, 0.18, 0.06, 'E', 'cloth', dx, 0.42, 0));
  const cape = K.rbox(0.82, 1.0, 0.05, 'E', 'cloth', 0, 1.0, -0.3, 0.02); cape.rotation.x = 0.14; body.add(cape);
  const head = piv(0, 1.72, 0); body.add(head);
  const hood = K.M(new THREE.SphereGeometry(0.35, 12, 8, Math.PI * 0.8, Math.PI * 1.4, 0, Math.PI * 0.72), 'E', 'cloth', 0, 0.03, -0.02);
  const pt = K.cone(0.13, 0.36, 'E', 'cloth', 0, 0.22, -0.3, 8); pt.rotation.x = -1.0;
  head.add(K.ball(0.28, P.skin, 'skin'), hood, pt, K.rbox(0.09, 0.08, 0.08, P.skin, 'skin', 0, -0.04, 0.28, 0.03)); eyes(head, 0.02, 0.25, 0.09);
  const arms = [];
  for (const sx of [-1, 1]) { const a = piv(sx * 0.48, 1.4, 0); a.add(K.ball(0.17, 'T', 'cloth'), K.cap(0.11, 0.34, 'T', 'cloth', 0, -0.26, 0), K.cyl(0.125, 0.11, 0.17, P.leather, 'wood', 0, -0.46, 0)); mitt(a, P.leatherD, -0.62, sx, 0.17, 0); body.add(a); arms.push(a); }
  const [armL, armR] = arms;
  // bow in the left hand: limbs up and down the arm's line, string toward the archer
  const bow = piv(0, -0.62, 0.05); armL.add(bow);
  const lim = (s) => { const g = piv(); const a = K.cap(0.055, 0.5, P.wood, 'wood', 0, s * 0.3, 0.06); a.rotation.x = s * 0.25; const b = K.cap(0.045, 0.34, P.wood, 'wood', 0, s * 0.62, -0.02); b.rotation.x = -s * 0.35; g.add(a, b, K.ball(0.06, P.gold, 'metal', 0, s * 0.8, -0.1, 6, 5)); return g; };
  bow.add(K.cyl(0.075, 0.075, 0.26, P.leatherD, 'wood', 0, 0, 0, 6), lim(1), lim(-1), K.cyl(0.014, 0.014, 1.6, P.cream, 'cloth', 0, 0, -0.12, 4));
  bow.rotation.set(Math.PI / 2, 0, 0); // when the arm points forward the bow stands upright
  return { root, parts: { body, legL, legR, armL, armR } };
}
function caster() {
  const root = piv(), body = piv(); root.add(body);
  const skirt = K.cone(0.62, 1.3, 'T', 'cloth', 0, 0.65, 0, 10);
  body.add(skirt, K.rbox(0.7, 0.56, 0.5, 'T', 'cloth', 0, 1.42, 0, 0.14), K.ring(0.36, 0.07, 'E', 'cloth', 0, 1.18, 0), K.rbox(0.18, 0.16, 0.08, P.gold, 'metal', 0, 1.18, 0.37, 0.03),
    K.rbox(0.16, 0.8, 0.05, 'E', 'cloth', 0, 0.8, 0.5, 0.02));
  const head = piv(0, 1.9, 0); body.add(head);
  const brim = K.cyl(0.52, 0.52, 0.06, 'E', 'cloth', 0, 0.16, 0, 12), hat = K.cone(0.3, 0.8, 'E', 'cloth', 0, 0.55, -0.04, 8); hat.rotation.x = -0.18;
  head.add(K.ball(0.28, P.skin, 'skin'), brim, hat, K.cone(0.16, 0.34, P.cream, 'cloth', 0, -0.28, 0.2, 7)); eyes(head, 0.02, 0.25, 0.09);
  head.children[head.children.length - 3].rotation.x = Math.PI; // the beard points down
  const arms = [];
  for (const sx of [-1, 1]) { const a = piv(sx * 0.46, 1.58, 0); a.add(K.ball(0.18, 'T', 'cloth'), K.cap(0.13, 0.34, 'T', 'cloth', 0, -0.28, 0), K.cyl(0.17, 0.12, 0.18, 'E', 'cloth', 0, -0.52, 0)); mitt(a, P.skin, -0.66, sx, 0.15, 0); body.add(a); arms.push(a); }
  const [armL, armR] = arms;
  const staff = piv(0, -0.66, 0.05); armR.add(staff);
  staff.add(K.cyl(0.05, 0.05, 2.0, P.woodD, 'wood', 0, 0.35, 0, 6), K.ring(0.11, 0.035, P.gold, 'metal', 0, 1.3, 0), K.ball(0.2, 'E', 'metal', 0, 1.5, 0, 10, 8));
  staff.rotation.x = 0.1;
  return { root, parts: { body, armL, armR } };
}
function flyer() {
  const root = piv(), body = piv(0, 2.4, 0); root.add(body);
  const core = K.ball(0.4, P.bat, 'skin', 0, 0, 0, 12, 9); core.scale.set(1, 0.9, 1.2);
  body.add(core, K.ball(0.29, 'T', 'cloth', 0, -0.13, 0.16, 10, 8), K.ring(0.32, 0.05, 'E', 'metal', 0, 0.02, 0));
  const head = piv(0, 0.18, 0.44); body.add(head);
  const snout = K.cap(0.12, 0.14, P.bat, 'skin', 0, -0.04, 0.2, 8); snout.rotation.x = Math.PI / 2;
  head.add(K.ball(0.26, P.bat, 'skin'), snout, K.ball(0.065, 'E', 'cloth', -0.1, 0.06, 0.2, 6, 5), K.ball(0.065, 'E', 'cloth', 0.1, 0.06, 0.2, 6, 5));
  for (const sx of [-1, 1]) { const h = K.cone(0.07, 0.34, P.cream, 'cloth', sx * 0.14, 0.24, -0.06, 6); h.rotation.set(-0.5, 0, -sx * 0.35); const ear = K.cone(0.08, 0.2, P.batD, 'skin', sx * 0.24, 0.1, -0.05, 6); ear.rotation.z = -sx * 1.1; head.add(h, ear); }
  const wings = [];
  for (const sx of [-1, 1]) {
    const w = piv(sx * 0.32, 0.1, 0);
    const armB = K.cap(0.05, 0.85, P.batD, 'wood', sx * 0.48, 0, 0.12, 6); armB.rotation.z = Math.PI / 2;
    const sh = new THREE.Shape(); const pts = [[0, 0.15], [1.05, 0.15], [1.15, -0.35], [0.85, -0.2], [0.75, -0.6], [0.5, -0.3], [0.3, -0.55], [0, -0.2]];
    sh.moveTo(pts[0][0] * sx, pts[0][1]); for (const [px, pz] of pts.slice(1)) sh.lineTo(px * sx, pz);
    const mem = K.M(new THREE.ExtrudeGeometry(sh, { depth: 0.03, bevelEnabled: false }), 'T', 'cloth'); mem.rotation.x = Math.PI / 2; mem.position.y = 0.015;
    w.add(armB, mem, K.cone(0.05, 0.18, P.cream, 'cloth', sx * 0.98, 0.08, 0.14, 6));
    body.add(w); wings.push(w);
  }
  const tl = K.cone(0.13, 0.7, P.bat, 'skin', 0, -0.05, -0.8, 7); tl.rotation.x = -Math.PI / 2;
  const sp = K.cone(0.16, 0.22, 'E', 'cloth', 0, -0.05, -1.22, 4); sp.rotation.x = -Math.PI / 2; sp.scale.set(1, 1, 0.3);
  body.add(tl, sp);
  return { root, parts: { body, wingL: wings[0], wingR: wings[1] } };
}
function siege() {
  // a small catapult: frame and wheels, and a throwing arm
  const root = piv(), body = piv(); root.add(body);
  for (const sx of [-1, 1]) {
    body.add(K.rbox(0.18, 0.2, 1.9, P.wood, 'wood', sx * 0.48, 0.5, 0, 0.04), K.rbox(0.16, 1.1, 0.16, P.wood, 'wood', sx * 0.48, 1.0, 0.18, 0.03));
    for (const z of [-0.6, 0.6]) { const wh = K.cyl(0.38, 0.38, 0.14, P.woodD, 'wood', sx * 0.66, 0.38, z, 10); wh.rotation.z = Math.PI / 2; const hub = K.cyl(0.12, 0.12, 0.18, 'E', 'metal', sx * 0.68, 0.38, z, 8); hub.rotation.z = Math.PI / 2; body.add(wh, hub); }
    body.add(K.rbox(0.05, 0.5, 0.7, 'T', 'cloth', sx * 0.58, 0.72, -0.45, 0.02));
  }
  body.add(K.rbox(1.1, 0.14, 0.18, P.wood, 'wood', 0, 1.5, 0.18, 0.03), K.rbox(1.0, 0.16, 0.18, P.wood, 'wood', 0, 0.52, -0.8, 0.03), K.rbox(1.0, 0.16, 0.18, P.wood, 'wood', 0, 0.52, 0.85, 0.03),
    K.rbox(0.8, 0.5, 0.5, P.stoneD, 'stone', 0, 0.75, -0.6, 0.08), K.rbox(0.82, 0.08, 0.52, 'E', 'metal', 0, 1.02, -0.6, 0.02),
    K.cyl(0.03, 0.03, 1.1, P.wood, 'wood', 0.3, 1.95, 0.75, 5), K.rbox(0.04, 0.4, 0.55, 'T', 'cloth', 0.3, 2.3, 0.5, 0.02));
  const arm = piv(0, 0.95, 0.1); body.add(arm);
  arm.add(K.rbox(0.14, 1.7, 0.14, P.woodD, 'wood', 0, 0.85, 0, 0.03), K.cyl(0.24, 0.18, 0.18, P.leather, 'wood', 0, 1.75, 0.08, 8), K.ball(0.18, P.rock, 'stone', 0, 1.85, 0.08, 8, 6),
    K.ring(0.1, 0.04, P.gold, 'metal', 0, 0.05, 0));
  return { root, parts: { body, arm } };
}

// cuts a body into its parts: for each part one geometry in that part's own space, with atlas uvs and tint mask,
// plus the part's resting matrix relative to its parent part
const _inv = new THREE.Matrix4(), _mm = new THREE.Matrix4();
function bakeBody(make, det = 1) {
  DET = det; let built; try { built = make(); } finally { DET = 1; }
  const { root, parts } = built;
  const names = Object.keys(parts), list = names.map(n => parts[n]);
  root.updateMatrixWorld(true);
  const partOf = o => { for (let p = o.parent; p; p = p.parent) { const i = list.indexOf(p); if (i >= 0) return i; } return -1; };
  const geos = list.map(() => []);
  root.traverse(o => {
    if (!o.isMesh) return;
    const i = partOf(o); if (i < 0) return;
    _inv.copy(list[i].matrixWorld).invert(); _mm.multiplyMatrices(_inv, o.matrixWorld);
    let g = o.geometry.index ? o.geometry.toNonIndexed() : o.geometry.clone();
    g.applyMatrix4(_mm);
    const [hex, k] = o.userData.paint, mask = hex === 'T' ? 1 : hex === 'E' ? 2 : 0, cell = cellOf(mask ? NEUTRAL : hex, k);
    const uv = g.attributes.uv, n = g.attributes.position.count, cx = (cell.i % AT_COLS) * CELL + PAD, cy = Math.floor(cell.i / AT_COLS) * CELL + PAD, inner = CELL - 2 * PAD;
    const nuv = new Float32Array(n * 2);
    for (let v = 0; v < n; v++) {
      const u0 = Math.min(1, Math.max(0, uv ? uv.getX(v) : 0.5)), v0 = Math.min(1, Math.max(0, uv ? uv.getY(v) : 0.5));
      nuv[v * 2] = (cx + u0 * inner) / AT; nuv[v * 2 + 1] = 1 - (cy + (1 - v0) * inner) / AT;
    }
    const out = new THREE.BufferGeometry();
    out.setAttribute('position', g.attributes.position); out.setAttribute('normal', g.attributes.normal);
    out.setAttribute('uv', new THREE.BufferAttribute(nuv, 2)); out.setAttribute('aMask', new THREE.BufferAttribute(new Float32Array(n).fill(mask), 1));
    geos[i].push(out);
  });
  const parent = list.map((p, i) => { for (let q = p.parent; q; q = q.parent) { const j = list.indexOf(q); if (j >= 0) return j; } return -1; });
  const rest = list.map((p, i) => { const m = new THREE.Matrix4(); if (parent[i] < 0) { _inv.copy(root.matrixWorld).invert(); m.multiplyMatrices(_inv, p.matrixWorld); } else { _inv.copy(list[parent[i]].matrixWorld).invert(); m.multiplyMatrices(_inv, p.matrixWorld); } return m; });
  return { names, parent, rest, geos: geos.map(mergeGeos) };
}
function mergeGeos(gs) {
  let n = 0; for (const g of gs) n += g.attributes.position.count;
  const pos = new Float32Array(n * 3), nor = new Float32Array(n * 3), uv = new Float32Array(n * 2), mk = new Float32Array(n); let o = 0;
  for (const g of gs) { const c = g.attributes.position.count; pos.set(g.attributes.position.array, o * 3); nor.set(g.attributes.normal.array, o * 3); uv.set(g.attributes.uv.array, o * 2); mk.set(g.attributes.aMask.array, o); o += c; }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setAttribute('normal', new THREE.BufferAttribute(nor, 3)); g.setAttribute('uv', new THREE.BufferAttribute(uv, 2)); g.setAttribute('aMask', new THREE.BufferAttribute(mk, 1));
  g.computeBoundingSphere(); return g;
}

// ---------- static models: towers and scenery (few, so one mesh per material is fine) ----------
function tower(T) {
  const g = piv();
  g.add(K.cyl(1.75, 1.95, 1.0, P.stone, 'stone', 0, 0.5, 0, 16), K.cyl(1.25, 1.45, 3.4, P.stone, 'stone', 0, 2.7, 0, 16), K.cyl(1.5, 1.5, 0.28, T.trim, 'wood', 0, 1.2, 0, 16), K.cyl(1.62, 1.38, 0.6, P.stone, 'stone', 0, 4.6, 0, 16));
  for (let i = 0; i < 8; i++) { const a = i / 8 * Math.PI * 2 + 0.2, c = K.rbox(0.46, 0.5, 0.42, P.stone, 'stone', Math.sin(a) * 1.42, 5.15, Math.cos(a) * 1.42, 0.05); c.rotation.y = a; g.add(c); }
  g.add(K.cone(1.15, 1.9, T.main, 'roof', 0, 5.95, 0, 12), K.ball(0.14, P.gold, 'metal', 0, 6.95, 0));
  g.add(K.rbox(1.0, 1.4, 0.12, P.stoneD, 'stone', 0, 0.7, 1.84, 0.04), K.rbox(0.78, 1.2, 0.14, P.woodD, 'wood', 0, 0.62, 1.9, 0.04));
  g.add(K.box(0.22, 0.5, 0.1, P.ink, 'wood', 0, 3.55, 1.3));
  for (const a of [1.4, -1.4]) { const w = K.box(0.22, 0.5, 0.1, P.ink, 'wood', Math.sin(a) * 1.32, 3.2, Math.cos(a) * 1.32); w.rotation.y = a; g.add(w); }
  const em = K.cyl(0.2, 0.2, 0.05, P.gold, 'metal', 0, 2.45, 1.45, 12); em.rotation.x = Math.PI / 2;
  g.add(K.rbox(0.7, 1.3, 0.06, T.main, 'cloth', 0, 2.45, 1.41, 0.02), K.rbox(0.82, 0.12, 0.1, P.gold, 'metal', 0, 3.12, 1.41, 0.03), em);
  return g;
}
const tree = s => { const g = piv(); g.add(K.cyl(0.15, 0.22, 1, P.bark, 'wood', 0, 0.5, 0, 7), K.cone(1.0, 1.6, P.leaf, 'leaf', 0, 1.5, 0, 8), K.cone(0.75, 1.3, P.leaf2, 'leaf', 0, 2.3, 0, 8)); g.scale.setScalar(s); return g; };
// ---------- scenery: hand-painted props around the lane (looks only: units walk through nothing) ----------
const PROP = { flag: ['#e0c35a', '#c95f9b', '#4fa3a0'], flower: ['#f3dd6f', '#f6f1e4', '#e58fb1', '#9fb7ef'], cap: '#c8473b', water: '#5aa6c9', moss: '#6f9a45', bone: '#efe6d2', hay: '#d8b85a' };
const SCN = {
  rocks(r) { const g = piv(), n = 2 + Math.floor(r() * 4); for (let i = 0; i < n; i++) { const s = 0.35 + r() * 0.6, m = K.M(new THREE.DodecahedronGeometry(s), r() < 0.3 ? P.stoneD : P.rock, 'stone', (r() - 0.5) * 1.6, s * 0.35, (r() - 0.5) * 1.6); m.scale.set(1, 0.55 + r() * 0.4, 0.8 + r() * 0.5); m.rotation.set(r(), r() * 6, r()); g.add(m); } return g; },
  boulder(r) { const g = piv(), s = 0.9 + r() * 0.6, b = K.M(new THREE.DodecahedronGeometry(s, 0), P.rock, 'stone', 0, s * 0.45, 0); b.scale.set(1.2, 0.8, 1); b.rotation.y = r() * 6; const moss = K.ball(s * 0.7, PROP.moss, 'leaf', 0.1, s * 0.85, 0, 8, 5); moss.scale.set(1.2, 0.3, 1); g.add(b, moss); return g; },
  pillar(r) {
    const g = piv(), h = 1.6 + r() * 2.2;
    g.add(K.rbox(1.2, 0.35, 1.2, P.stoneD, 'stone', 0, 0.17, 0, 0.05), K.cyl(0.42, 0.46, h, P.stone, 'stone', 0, 0.35 + h / 2, 0, 10), K.cyl(0.5, 0.42, 0.22, P.stone, 'stone', 0.05, 0.4 + h, 0.02, 10));
    const d = K.cyl(0.42, 0.42, 1.3, P.stone, 'stone', 1.4, 0.42, 0.5, 10); d.rotation.set(0, r() * 2, Math.PI / 2); g.add(d);
    for (let i = 0; i < 4; i++) g.add(K.M(new THREE.DodecahedronGeometry(0.15 + r() * 0.15), P.stone, 'stone', (r() - 0.3) * 2, 0.1, (r() - 0.5) * 2));
    if (r() < 0.6) { const ivy = K.cap(0.12, h * 0.6, PROP.moss, 'leaf', 0.38, 0.4 + h * 0.35, 0.1, 5); g.add(ivy); }
    return g;
  },
  wall(r) {
    const g = piv(), n = 4 + Math.floor(r() * 3);
    for (let i = 0; i < n; i++) { const rows = 1 + Math.floor(r() * 3 * Math.sin((i + 0.5) / n * Math.PI) + 0.4); for (let j = 0; j < rows; j++) { const b = K.rbox(0.78, 0.48, 0.6, j % 2 ? P.stoneD : P.stone, 'stone', i * 0.8 - n * 0.4 + (j % 2) * 0.2, 0.24 + j * 0.5, (r() - 0.5) * 0.08, 0.05); b.rotation.y = (r() - 0.5) * 0.12; g.add(b); } }
    for (let i = 0; i < 4; i++) { const b = K.rbox(0.6, 0.4, 0.5, P.stone, 'stone', (r() - 0.5) * n * 0.8, 0.2, 0.7 + r() * 0.6, 0.05); b.rotation.set(r() * 0.4, r() * 3, r() * 0.4); g.add(b); }
    return g;
  },
  stones(r) {
    const g = piv(), n = 5;
    for (let i = 0; i < n; i++) { const a = i / n * Math.PI * 2 + r() * 0.3, h = 1.4 + r() * 1.0, st = K.rbox(0.55, h, 0.32, P.stoneD, 'stone', Math.sin(a) * 1.8, h / 2, Math.cos(a) * 1.8, 0.08); st.rotation.set((r() - 0.5) * 0.15, a, (r() - 0.5) * 0.15); g.add(st); }
    const lin = K.rbox(2.2, 0.35, 0.4, P.stoneD, 'stone', 0, 2.55, 0, 0.06); g.add(lin, K.rbox(0.5, 2.4, 0.34, P.stoneD, 'stone', -0.9, 1.2, 0, 0.08), K.rbox(0.5, 2.4, 0.34, P.stoneD, 'stone', 0.9, 1.2, 0, 0.08));
    g.add(K.cyl(0.6, 0.7, 0.25, P.stone, 'stone', 0, 0.12, 0, 8), K.ball(0.16, '#b8a6ff', 'metal', 0, 0.38, 0, 8, 6));
    return g;
  },
  tent(r, hex) { const g = piv(); const c = K.cone(1.3, 1.9, hex, 'cloth', 0, 0.95, 0, 4); c.rotation.y = Math.PI / 4; const door = K.box(0.5, 0.9, 0.05, P.ink, 'wood', 0, 0.45, 0.82); door.rotation.x = -0.6; door.position.z = 0.62; g.add(c, door, K.cyl(0.04, 0.04, 0.6, P.wood, 'wood', 0, 2.1, 0, 5), K.box(0.04, 0.22, 0.3, P.gold, 'cloth', 0, 2.25, 0.16)); return g; },
  fire(r) {
    const g = piv();
    for (let i = 0; i < 7; i++) { const a = i / 7 * Math.PI * 2; g.add(K.M(new THREE.DodecahedronGeometry(0.15), P.stoneD, 'stone', Math.sin(a) * 0.5, 0.08, Math.cos(a) * 0.5)); }
    for (let i = 0; i < 3; i++) { const l = K.cyl(0.08, 0.08, 0.9, P.woodD, 'wood', 0, 0.12, 0, 6); l.rotation.set(Math.PI / 2 - 0.25, i / 3 * Math.PI, 0); g.add(l); }
    g.userData.flame = [0, 0.15, 0];
    return g;
  },
  banner(r, hex) { const g = piv(); g.add(K.cyl(0.05, 0.06, 3.2, P.woodD, 'wood', 0, 1.6, 0, 6), K.cone(0.1, 0.25, P.gold, 'metal', 0, 3.3, 0, 6), K.rbox(0.9, 0.08, 0.08, P.woodD, 'wood', 0.35, 2.95, 0, 0.02), K.rbox(0.7, 1.4, 0.04, hex, 'cloth', 0.4, 2.2, 0, 0.02), K.cone(0.35, 0.4, hex, 'cloth', 0.4, 1.32, 0, 3)); g.children[4].rotation.set(Math.PI, 0, 0); g.children[4].scale.z = 0.12; return g; },
  fence(r, len) { const g = piv(), n = Math.max(2, Math.round(len / 1.1)); for (let i = 0; i <= n; i++) { const p = K.rbox(0.14, 0.9 + r() * 0.15, 0.14, P.wood, 'wood', i * 1.1 - n * 0.55, 0.45, 0, 0.03); p.rotation.z = (r() - 0.5) * 0.15; g.add(p); } for (const y of [0.35, 0.7]) { const rl = K.rbox(n * 1.1, 0.09, 0.07, P.woodD, 'wood', 0, y, 0.08, 0.02); rl.rotation.z = (r() - 0.5) * 0.06; g.add(rl); } return g; },
  hay(r) { const g = piv(); g.add(K.cyl(0.75, 0.85, 0.7, PROP.hay, 'roof', 0, 0.35, 0, 10), K.cone(0.8, 0.8, PROP.hay, 'roof', 0, 1.1, 0, 10), K.ring(0.78, 0.04, P.woodD, 'wood', 0, 0.55, 0)); return g; },
  barrel(r) { const g = piv(); g.add(K.cyl(0.32, 0.32, 0.8, P.wood, 'wood', 0, 0.4, 0, 10), K.ring(0.33, 0.035, P.steelD, 'metal', 0, 0.18, 0), K.ring(0.33, 0.035, P.steelD, 'metal', 0, 0.62, 0)); return g; },
  crate(r) { const g = piv(), s = 0.6 + r() * 0.25; g.add(K.rbox(s, s, s, P.wood, 'wood', 0, s / 2, 0, 0.04)); const x = K.rbox(s * 1.3, 0.08, 0.04, P.woodD, 'wood', 0, s / 2, s / 2 + 0.01, 0.01); x.rotation.z = 0.78; g.add(x); return g; },
  cart(r) {
    const g = piv(); g.add(K.rbox(1.2, 0.3, 2.0, P.wood, 'wood', 0, 0.75, 0, 0.04), K.rbox(1.2, 0.4, 0.08, P.woodD, 'wood', 0, 1.05, -0.96, 0.02), K.rbox(0.08, 0.4, 2.0, P.woodD, 'wood', -0.58, 1.05, 0, 0.02), K.rbox(0.08, 0.4, 2.0, P.woodD, 'wood', 0.58, 1.05, 0, 0.02));
    for (const sx of [-1, 1]) { const w = K.cyl(0.45, 0.45, 0.12, P.woodD, 'wood', sx * 0.68, 0.45, -0.2, 10); w.rotation.z = Math.PI / 2; g.add(w); const sh = K.cyl(0.04, 0.04, 1.6, P.wood, 'wood', sx * 0.35, 0.45, 1.6, 5); sh.rotation.x = 1.3; g.add(sh); }
    g.add(K.cone(0.55, 0.5, PROP.hay, 'roof', 0, 1.15, -0.2, 8));
    return g;
  },
  well(r) { const g = piv(); g.add(K.cyl(0.8, 0.85, 0.75, P.stone, 'stone', 0, 0.37, 0, 12), K.cyl(0.62, 0.62, 0.05, PROP.water, 'water', 0, 0.62, 0, 12), K.rbox(0.12, 1.7, 0.12, P.wood, 'wood', -0.7, 1.2, 0, 0.03), K.rbox(0.12, 1.7, 0.12, P.wood, 'wood', 0.7, 1.2, 0, 0.03), K.cone(1.15, 0.7, P.wood, 'roof', 0, 2.3, 0, 4), K.cyl(0.08, 0.08, 1.4, P.woodD, 'wood', 0, 1.7, 0, 6)); g.children[4].rotation.y = Math.PI / 4; g.children[5].rotation.z = Math.PI / 2; return g; },
  bush(r) { const g = piv(), n = 2 + Math.floor(r() * 3); for (let i = 0; i < n; i++) { const s = 0.35 + r() * 0.35, b = K.ball(s, r() < 0.5 ? P.leaf : P.leaf2, 'leaf', (r() - 0.5) * 0.9, s * 0.7, (r() - 0.5) * 0.9, 8, 6); b.scale.y = 0.8; g.add(b); } if (r() < 0.4) for (let i = 0; i < 4; i++) g.add(K.ball(0.06, PROP.flower[i % 4], 'cloth', (r() - 0.5) * 0.9, 0.55 + r() * 0.3, (r() - 0.5) * 0.9, 5, 4)); return g; },
  flowers(r) { const g = piv(), c = PROP.flower[Math.floor(r() * 4)]; for (let i = 0; i < 9; i++) { const x = (r() - 0.5) * 1.6, z = (r() - 0.5) * 1.6; g.add(K.cyl(0.015, 0.015, 0.3, P.leaf, 'leaf', x, 0.15, z, 3), K.ball(0.07, r() < 0.8 ? c : PROP.flower[Math.floor(r() * 4)], 'cloth', x, 0.32, z, 5, 4)); } return g; },
  mushrooms(r) { const g = piv(); for (let i = 0; i < 3 + Math.floor(r() * 3); i++) { const s = 0.5 + r() * 0.7, x = (r() - 0.5) * 0.9, z = (r() - 0.5) * 0.9; g.add(K.cyl(0.06 * s, 0.08 * s, 0.35 * s, P.cream, 'cloth', x, 0.17 * s, z, 6)); const cp = K.M(new THREE.SphereGeometry(0.2 * s, 8, 4, 0, Math.PI * 2, 0, Math.PI / 2), PROP.cap, 'cloth', x, 0.33 * s, z); g.add(cp, K.ball(0.03 * s, P.cream, 'cloth', x + 0.08 * s, 0.45 * s, z + 0.05 * s, 4, 3)); } return g; },
  pond(r) {
    const g = piv(), s = 2.2 + r() * 1.4, w = K.cyl(s, s, 0.04, PROP.water, 'water', 0, 0.03, 0, 18); w.scale.z = 0.7; g.add(w);
    for (let i = 0; i < 16; i++) { const a = i / 16 * Math.PI * 2 + r() * 0.2; g.add(K.M(new THREE.DodecahedronGeometry(0.18 + r() * 0.16), r() < 0.5 ? P.rock : P.stoneD, 'stone', Math.cos(a) * s, 0.08, Math.sin(a) * s * 0.7)); }
    for (let i = 0; i < 10; i++) { const a = r() * Math.PI * 2, x = Math.cos(a) * s * 0.85, z = Math.sin(a) * s * 0.6; g.add(K.cone(0.05, 0.9 + r() * 0.5, P.leaf, 'leaf', x, 0.5, z, 4)); }
    g.add(K.cyl(0.35, 0.35, 0.03, P.leaf2, 'leaf', s * 0.3, 0.06, -s * 0.2, 8));
    return g;
  },
  battlefield(r) { // what is left of an older fight: a sword in the ground, a dropped shield, bones
    const g = piv(); const sw = piv(0, 0.7, 0); sw.rotation.set((r() - 0.5) * 0.4, r() * 3, (r() - 0.5) * 0.4); sw.add(K.rbox(0.12, 1.1, 0.04, P.steel, 'metal', 0, -0.1, 0, 0.02), K.rbox(0.4, 0.08, 0.08, P.gold, 'metal', 0, 0.48, 0, 0.02), K.cyl(0.04, 0.04, 0.25, P.leather, 'wood', 0, 0.62, 0, 5)); g.add(sw);
    const sh = K.cyl(0.42, 0.42, 0.06, PROP.flag[Math.floor(r() * 3)], 'wood', 0.7, 0.05, 0.3, 12); sh.rotation.set(0.15, 0, 0.1); g.add(sh);
    for (let i = 0; i < 4; i++) { const b = K.cap(0.04, 0.3, PROP.bone, 'cloth', (r() - 0.5) * 1.4, 0.05, (r() - 0.5) * 1.2, 4); b.rotation.set(Math.PI / 2, r() * 3, 0); g.add(b); }
    g.add(K.ball(0.13, PROP.bone, 'cloth', -0.5, 0.1, 0.4, 7, 5));
    return g;
  },
  stump(r) { const g = piv(); g.add(K.cyl(0.35, 0.45, 0.5, P.bark, 'wood', 0, 0.25, 0, 8), K.cyl(0.34, 0.34, 0.03, P.wood, 'wood', 0, 0.51, 0, 8)); for (let i = 0; i < 3; i++) { const rt = K.cone(0.12, 0.6, P.bark, 'wood', 0, 0.08, 0, 5); const a = i / 3 * Math.PI * 2 + r(); rt.position.set(Math.sin(a) * 0.4, 0.08, Math.cos(a) * 0.4); rt.rotation.set(Math.cos(a) * 1.3, 0, -Math.sin(a) * 1.3); g.add(rt); } return g; },
  pine(r) { const g = piv(), s = 0.9 + r() * 0.6; g.add(K.cyl(0.12, 0.18, 0.9, P.bark, 'wood', 0, 0.45, 0, 6)); for (let i = 0; i < 3; i++) g.add(K.cone(1.0 - i * 0.25, 1.1, i % 2 ? P.leaf2 : P.leaf, 'leaf', 0, 1.1 + i * 0.65, 0, 7)); g.scale.setScalar(s); return g; },
  round(r) { const g = piv(), s = 0.8 + r() * 0.5; g.add(K.cyl(0.16, 0.22, 1.4, P.bark, 'wood', 0, 0.7, 0, 6)); for (let i = 0; i < 4; i++) g.add(K.ball(0.6 + r() * 0.3, r() < 0.5 ? P.leaf : P.leaf2, 'leaf', (r() - 0.5) * 0.9, 1.8 + r() * 0.7, (r() - 0.5) * 0.9, 8, 6)); g.scale.setScalar(s); return g; },
};
// merges a group's meshes into one mesh per paint, each with its own painted texture
function bakeStatic(group, matFor) {
  group.updateMatrixWorld(true);
  const by = new Map();
  group.traverse(o => { if (!o.isMesh) return; const key = o.userData.paint.join('|'); if (!by.has(key)) by.set(key, []); let g = o.geometry.index ? o.geometry.toNonIndexed() : o.geometry.clone(); g.applyMatrix4(o.matrixWorld); for (const a of Object.keys(g.attributes)) if (!['position', 'normal', 'uv'].includes(a)) g.deleteAttribute(a); by.get(key).push(g); });
  const out = new THREE.Group();
  for (const [key, gs] of by) {
    let n = 0; for (const g of gs) n += g.attributes.position.count;
    const pos = new Float32Array(n * 3), nor = new Float32Array(n * 3), uv = new Float32Array(n * 2); let o = 0;
    for (const g of gs) { const c = g.attributes.position.count; pos.set(g.attributes.position.array, o * 3); nor.set(g.attributes.normal.array, o * 3); if (g.attributes.uv) uv.set(g.attributes.uv.array, o * 2); o += c; }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setAttribute('normal', new THREE.BufferAttribute(nor, 3)); g.setAttribute('uv', new THREE.BufferAttribute(uv, 2));
    const [hex, k] = key.split('|'); out.add(new THREE.Mesh(g, matFor(hex, k)));
  }
  return out;
}

// ---------- poses: each returns local rotations for its parts; body also takes a lift and a squash ----------
// a pose writes into A: per part [rx, ry, rz, px, py, pz, sy]
const UNIT_SCALE = 1.0; // how big units are drawn
const BODY_SIZE = { soldier: 1, brute: 0.82, archer: 1, caster: 0.95, flyer: 0.95, siege: 0.9 };
function poseUnit(type, A, r) {
  const walk = r.walk, lt = r.phase, atk = r.atk; // atk: 0..1 through an attack, or -1
  const set = (i, rx = 0, ry = 0, rz = 0, px = 0, py = 0, pz = 0, sy = 1) => { const a = A[i]; a[0] = rx; a[1] = ry; a[2] = rz; a[3] = px; a[4] = py; a[5] = pz; a[6] = sy; };
  if (type === 'flyer') {
    const ph = lt * 10, f = Math.sin(ph) + 0.3 * Math.sin(2 * ph), bob = -Math.cos(ph) * 0.12;
    const dv = atk >= 0 ? Math.sin(atk * Math.PI) : 0;
    set(0, 0.12 + dv * 0.55, 0, 0, 0, bob - dv * 1.0, 0, 1); set(1, 0, 0, f * 0.7); set(2, 0, 0, -f * 0.7); return;
  }
  if (type === 'siege') {
    const rock = Math.sin(lt * 9) * 0.03 * walk;
    let a = -1.15; if (atk >= 0) a = atk < 0.18 ? lerp(-1.15, 0.45, ease(atk / 0.18)) : lerp(0.45, -1.15, ease((atk - 0.18) / 0.82));
    const kick = atk >= 0 && atk < 0.35 ? Math.sin(atk / 0.35 * Math.PI) * 0.06 : 0;
    set(0, rock - kick, 0, 0, 0, Math.abs(Math.sin(lt * 9)) * 0.04 * walk, 0, 1); set(1, a); return;
  }
  if (type === 'caster') {
    const bob = Math.sin(lt * 3.2) * 0.06 + 0.05, sw = Math.sin(lt * 7.5) * walk;
    let a = -0.25 + sw * 0.3, lean = 0.06 * walk;
    if (atk >= 0) { if (atk < 0.4) { const k = ease(atk / 0.4); a = lerp(-0.25, -2.7, k); lean = -0.12 * k; } else if (atk < 0.55) { const k = (atk - 0.4) / 0.15; a = lerp(-2.7, -1.3, k); lean = lerp(-0.12, 0.2, k); } else { const k = ease((atk - 0.55) / 0.45); a = lerp(-1.3, -0.25, k); lean = 0.2 * (1 - k); } }
    set(0, lean, 0, 0, 0, bob, 0, 1); set(1, -sw * 0.3, 0, -0.12); set(2, a, 0, 0.08); return;
  }
  // two-legged bodies: body, legL, legR, armL, armR
  const w = type === 'brute' ? 5.2 : 7.5, s = Math.sin(lt * w), c2 = Math.cos(2 * lt * w);
  const bob = Math.abs(Math.cos(lt * w)) * 0.1 * walk, sq = 1 - 0.05 * c2 * walk;
  if (atk < 0) {
    if (type === 'archer') { set(0, 0.08 * walk, s * 0.06 * walk, 0, 0, bob, 0, sq); set(1, s * 0.65 * walk); set(2, -s * 0.65 * walk); set(3, -0.35 + (-s * 0.2) * walk, 0, -0.1); set(4, s * 0.5 * walk); return; }
    if (walk > 0.05) {
      set(0, 0.08 * walk, s * 0.08 * walk, type === 'brute' ? s * 0.07 * walk : 0, 0, bob, 0, sq);
      set(1, s * 0.65 * walk); set(2, -s * 0.65 * walk); set(3, -s * 0.5 * walk - (type === 'soldier' ? 0.5 * walk : 0)); set(4, s * 0.5 * walk); return;
    }
    set(0, 0, 0, 0, 0, 0, 0, 1 - 0.015 * Math.sin(lt * 3)); set(1, 0.3); set(2, -0.25); set(3, type === 'soldier' ? -1.1 : -0.3); set(4, -0.3); return;
  }
  if (type === 'soldier') {
    const c = atk; let a, lean, q;
    if (c < 0.45) { const k = ease(c / 0.45); a = -0.3 - 2.5 * k; lean = -0.14 * k; q = 1 - 0.07 * k; }
    else if (c < 0.58) { const k = (c - 0.45) / 0.13; a = -2.8 + 2.7 * k; lean = -0.14 + 0.36 * k; q = 0.93 + 0.15 * k; }
    else { const k = ease((c - 0.58) / 0.42); a = -0.1 - 0.2 * k; lean = 0.22 * (1 - k); q = 1.08 - 0.08 * k; }
    set(0, lean, -lean * 0.6, 0, 0, 0, 0, q); set(1, 0.3); set(2, -0.25); set(3, -1.1); set(4, a); return;
  }
  if (type === 'brute') {
    const c = atk; let a, lean, q;
    if (c < 0.15) { const k = ease(c / 0.15); a = -0.3; lean = 0.08 * k; q = 1 - 0.1 * k; }
    else if (c < 0.55) { const k = ease((c - 0.15) / 0.4); a = -0.3 - 2.65 * k; lean = 0.08 - 0.28 * k; q = 0.9 + 0.18 * k; }
    else if (c < 0.66) { const k = (c - 0.55) / 0.11; a = -2.95 + 2.85 * k; lean = -0.2 + 0.5 * k; q = 1.08 - 0.26 * k; }
    else { const k = ease((c - 0.66) / 0.34); a = -0.1 - 0.2 * k; lean = 0.3 * (1 - k); q = 0.82 + 0.18 * k; }
    set(0, lean, 0, 0, 0, 0, 0, q); set(1, 0.3); set(2, -0.25); set(3, a); set(4, a); return;
  }
  // archer: raise the bow, draw, loose, settle
  const c = atk; let aim, draw, rec = 0;
  if (c < 0.3) { aim = ease(c / 0.3); draw = 0; }
  else if (c < 0.62) { aim = 1; draw = ease((c - 0.3) / 0.32); }
  else { aim = 1 - ease((c - 0.62) / 0.38) * 0.6; draw = 0; rec = Math.exp(-(c - 0.62) * 18); }
  set(0, -0.04 * draw + 0.05 * rec, 0.35 * aim, 0, 0, 0, 0, 1 + 0.02 * draw);
  set(1, -0.2 * aim, 0, 0.08 * aim); set(2, 0.2 * aim, 0, -0.08 * aim);
  set(3, lerp(-0.35, -1.55, aim) - 0.08 * rec, 0, lerp(-0.1, 0.25, aim));
  set(4, lerp(0, -1.45, aim) + 0.35 * draw, 0, lerp(0, -0.55, aim) - 0.25 * draw);
}
function bodyFor(u) {
  if (u.kind === 'flying') return 'flyer';
  if (u.kind === 'siege') return 'siege';
  if (u.kind === 'caster') return 'caster';
  if (u.kind === 'ranged') return 'archer';
  return u.at === 'Heavy' ? 'brute' : 'soldier';
}
const TYPES = ['soldier', 'brute', 'archer', 'caster', 'flyer', 'siege'];
const MAKE = { soldier, brute, archer, caster, flyer, siege };

// ---------- the view ----------
function create(host) {
  const canvas = document.createElement('canvas');
  canvas.id = 'lane3d'; canvas.setAttribute('aria-hidden', 'true');
  let renderer;
  try { renderer = new THREE.WebGLRenderer({ canvas, antialias: true, powerPreference: 'high-performance' }); }
  catch (e) { return null; }
  host.insertBefore(canvas, host.firstChild);
  let dprCap = Math.min(window.devicePixelRatio || 1, 1.75);

  const scene = new THREE.Scene();
  scene.background = new THREE.Color('#cdbf98'); scene.fog = new THREE.Fog('#cdbf98', 70, 140);
  scene.add(new THREE.HemisphereLight('#fff1d8', '#5a4636', 1.9));
  const sun = new THREE.DirectionalLight('#fff0d0', 1.3); sun.position.set(-6, 14, 9); scene.add(sun);

  // units
  for (const t of TYPES) BODY[t] = BODY[t] || { hi: bakeBody(MAKE[t], 1), lo: bakeBody(MAKE[t], 0) };
  const atlas = buildAtlas();
  const unitMat = enhance(new THREE.MeshLambertMaterial({ map: atlas }), { unit: true, aoMin: 0.55, aoH: 0.85, rim: 0.5 });
  const pools = {}; let lod = 1; // 0 full models, 1 light models
  function makePool(type, cap) {
    const B = BODY[type].hi, L = BODY[type].lo, old = pools[type];
    if (old) old.meshes.forEach(m => { scene.remove(m); m.dispose(); });
    const team = new THREE.InstancedBufferAttribute(new Float32Array(cap * 3), 3), elem = new THREE.InstancedBufferAttribute(new Float32Array(cap * 3), 3), fx = new THREE.InstancedBufferAttribute(new Float32Array(cap * 4), 4);
    for (const a of [team, elem, fx]) a.setUsage(THREE.DynamicDrawUsage);
    const inst = g0 => { const g = new THREE.InstancedBufferGeometry(); for (const k of Object.keys(g0.attributes)) g.setAttribute(k, g0.attributes[k]); g.setAttribute('iTeam', team); g.setAttribute('iElem', elem); g.setAttribute('iFx', fx); return g; };
    const geo = [B.geos.map(inst), L.geos.map(inst)];
    const meshes = geo[lod].map(g => { const m = new THREE.InstancedMesh(g, unitMat, cap); m.instanceMatrix.setUsage(THREE.DynamicDrawUsage); m.frustumCulled = false; m.count = 0; scene.add(m); return m; });
    pools[type] = { cap, meshes, geo, lod, team, elem, fx, n: 0, A: B.names.map(() => [0, 0, 0, 0, 0, 0, 1]), W: B.names.map(() => new THREE.Matrix4()) };
  }
  for (const t of TYPES) makePool(t, 96);

  // blob shadows and rings (shield, invulnerable, selection, bursts): one instanced mesh each
  const blobC = document.createElement('canvas'); blobC.width = blobC.height = 64;
  { const x = blobC.getContext('2d'), g = x.createRadialGradient(32, 32, 0, 32, 32, 32); g.addColorStop(0, 'rgba(30,20,25,.62)'); g.addColorStop(0.5, 'rgba(30,20,25,.32)'); g.addColorStop(1, 'rgba(30,20,25,0)'); x.fillStyle = g; x.fillRect(0, 0, 64, 64); }
  const blobTex = new THREE.CanvasTexture(blobC);
  const shadowGeo = new THREE.PlaneGeometry(1, 1); shadowGeo.rotateX(-Math.PI / 2);
  let shadows, rings, SH_CAP = 0, RG_CAP = 0;
  const shadowMat = new THREE.MeshBasicMaterial({ map: blobTex, transparent: true, depthWrite: false });
  const ringGeo = new THREE.RingGeometry(0.86, 1, 28); ringGeo.rotateX(-Math.PI / 2);
  const ringMat = new THREE.MeshBasicMaterial({ transparent: true, depthWrite: false, opacity: 0.95 });
  function makeShadows(cap) { if (shadows) { scene.remove(shadows); shadows.dispose(); } shadows = new THREE.InstancedMesh(shadowGeo, shadowMat, cap); shadows.frustumCulled = false; shadows.renderOrder = 1; shadows.count = 0; scene.add(shadows); SH_CAP = cap; }
  function makeRings(cap) { if (rings) { scene.remove(rings); rings.dispose(); } rings = new THREE.InstancedMesh(ringGeo, ringMat, cap); rings.instanceColor = new THREE.InstancedBufferAttribute(new Float32Array(cap * 3), 3); rings.frustumCulled = false; rings.renderOrder = 2; rings.count = 0; scene.add(rings); RG_CAP = cap; }
  makeShadows(256); makeRings(64);

  // the field: grass, the dirt lane, towers, trees, rocks
  const lambert = (hex, k, rep) => { const m = enhance(new THREE.MeshLambertMaterial(rep ? { map: tileTex(hex, k, rep[0], rep[1]) } : { map: staticTex(hex, k) }), { aoMin: 0.6, aoH: 1.3, rim: 0 }); m.userData.hex = hex; return m; };
  const texCache = new Map();
  function staticTex(hex, k) { const key = hex + k; if (!texCache.has(key)) { const c = document.createElement('canvas'); c.width = c.height = 128; paint(c.getContext('2d'), 128, hex, k); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; texCache.set(key, t); } return texCache.get(key); }
  const smats = new Map(); const smat = (hex, k) => { const key = hex + k; if (!smats.has(key)) smats.set(key, lambert(hex, k)); return smats.get(key); };
  const plane = (w, d, m, y) => { const p = new THREE.Mesh(new THREE.PlaneGeometry(w, d), m); p.rotation.x = -Math.PI / 2; p.position.y = y; return p; };
  const laneLen = TOWER_X[1] - TOWER_X[0] + 6, laneW = 2 * (LANE_HALF * SZ) + 1.2;
  scene.add(plane(260, 200, lambert(P.grass, 'grass', [48, 36]), 0), plane(laneLen, laneW, lambert(P.dirt, 'dirt', [Math.round(laneLen / 3.4), 1.5]), 0.01));
  const towers = [];
  TEAMS.forEach((T, i) => {
    const g = tower(T); g.scale.setScalar(0.8); g.rotation.y = i === 0 ? Math.PI / 2 : -Math.PI / 2; g.position.set(TOWER_X[i], 0, 0);
    const b = bakeStatic(g, smat); scene.add(b);
    const sh = new THREE.Mesh(shadowGeo, shadowMat); sh.scale.setScalar(4.4); sh.position.set(TOWER_X[i], 0.03, 0); sh.renderOrder = 1; scene.add(sh);
    const crystal = new THREE.Mesh(new THREE.OctahedronGeometry(0.28), new THREE.MeshBasicMaterial({ color: T.glow })); crystal.scale.y = 1.5; crystal.position.set(TOWER_X[i], 6.1, 0); scene.add(crystal);
    towers.push({ crystal, top: new THREE.Vector3(TOWER_X[i], 4.4, 0) });
  });
  // scenery, laid out again for every battle from the enemy's seed, so each fight has its own field
  let scenery = null, scenerySeed = null; const flames = [];
  const flameMats = [new THREE.MeshBasicMaterial({ color: '#ff9a3c' }), new THREE.MeshBasicMaterial({ color: '#ffe07a' })];
  const flameGeo = new THREE.ConeGeometry(0.28, 0.9, 6);
  const propShadows = new THREE.InstancedMesh(shadowGeo, shadowMat, 160); propShadows.frustumCulled = false; propShadows.renderOrder = 1; propShadows.count = 0; scene.add(propShadows);
  function buildScenery(seed) {
    if (scenery) { scene.remove(scenery); scenery.traverse(o => { if (o.isMesh && o.geometry !== flameGeo) o.geometry.dispose(); }); }
    flames.length = 0;
    const r = rng(seed * 2654435761 >>> 0 || 7), sc = piv(), lights = piv(), used = [], half = laneW / 2;
    let ns = 0;
    const free = (x, z, rad) => used.every(([ux, uz, ur]) => (ux - x) ** 2 + (uz - z) ** 2 > (ur + rad) ** 2);
    const put = (o, x, z, rad, ry = r() * 6, shadow = 0) => {
      o.position.set(x, 0, z); o.rotation.y = ry; sc.add(o); used.push([x, z, rad]);
      if (shadow && ns < 160) { const m = new THREE.Matrix4().makeScale(shadow, 1, shadow); m.setPosition(x, 0.025, z); propShadows.setMatrixAt(ns++, m); }
      if (o.userData.flame) { const f = piv(x, 0.12, z); for (let i = 0; i < 3; i++) { const c = new THREE.Mesh(flameGeo, flameMats[i % 2]); c.position.set((i - 1) * 0.15, 0.35, (i % 2) * 0.1); c.scale.setScalar(i === 1 ? 1 : 0.7); f.add(c); } lights.add(f); flames.push(f); }
    };
    // tries random spots in a band beside the lane: side -1 is the far side, 1 the near side (toward the camera)
    const place = (o, rad, x0, x1, d0, d1, side, shadow) => { for (let t = 0; t < 40; t++) { const x = lerp(x0, x1, r()), sd = side || (r() < 0.5 ? -1 : 1), z = sd * (half + lerp(d0, d1, r())); if (free(x, z, rad)) { put(o, x, z, rad, undefined, shadow); return true; } } return false; };
    const span = laneLen / 2 + 6;
    // each side's camp behind its tower: tents in the team colour, a campfire, crates, barrels and banners
    TEAMS.forEach((T, i) => {
      const sx = i === 0 ? -1 : 1, bx = TOWER_X[i];
      for (const sz of [-1, 1]) { const b = SCN.banner(r, T.main); put(b, bx - sx * 2.5, sz * (half + 0.7), 0.5, sz < 0 ? 0 : Math.PI); }
      const cx = bx + sx * 7;
      put(SCN.fire(r), cx, -2.5, 1.1, 0, 1.2);
      for (let k = 0; k < 3; k++) { const a = -0.6 + k * 1.1; put(SCN.tent(r, T.main), cx + Math.cos(a) * 3.2 * sx, -2.5 + Math.sin(a) * 3.2 - 1, 1.4, Math.atan2(-Math.cos(a) * sx, -Math.sin(a)), 2.6); }
      for (let k = 0; k < 5; k++) place(r() < 0.5 ? SCN.crate(r) : SCN.barrel(r), 0.5, cx - 3, cx + 3, 0.3, 4, 1, 0.9);
      place(SCN.fence(r, 4.4), 2.4, bx - 3, bx + 3, 2.2, 3.2, -1);
    });
    // landmarks along the lane: a few of these each battle, in different places
    const marks = ['pillar', 'pillar', 'wall', 'stones', 'pond', 'well', 'cart', 'hay', 'battlefield', 'boulder'].sort(() => r() - 0.5).slice(0, 6);
    marks.forEach((m, j) => {
      const rad = { pond: 3.6, stones: 2.4, wall: 2.6, well: 1.3, cart: 1.6, hay: 1.0, pillar: 1.6, battlefield: 1.2, boulder: 1.4 }[m];
      // tall things go on the far side, so they never hide the units
      const tall = m === 'pillar' || m === 'stones' || m === 'well' || m === 'wall';
      const o = SCN[m](r); place(o, rad, -span + 6 + j * (2 * span - 12) / 6, -span + 6 + (j + 1) * (2 * span - 12) / 6, rad + 0.6, rad + 6, tall ? -1 : 0, rad * 1.4);
      if (m === 'hay') for (let k = 0; k < 2; k++) place(SCN.hay(r), 1.0, o.position.x - 4, o.position.x + 4, 1, 6, Math.sign(o.position.z), 1.4);
      if (m === 'well' || m === 'cart') place(SCN.fence(r, 5.5), 3, o.position.x - 5, o.position.x + 5, 4, 9, Math.sign(o.position.z));
    });
    // a ragged edge on the dirt road: grass tufts and pebbles right on its border
    for (let i = 0; i < 90; i++) {
      const x = lerp(-span + 3, span - 3, r()), z = (r() < 0.5 ? -1 : 1) * (half + (r() - 0.6) * 0.9), g = piv();
      if (r() < 0.6) for (let j = 0; j < 4; j++) { const bl = K.cone(0.07, 0.35 + r() * 0.25, r() < 0.5 ? P.leaf : P.leaf2, 'leaf', (r() - 0.5) * 0.35, 0.15, (r() - 0.5) * 0.35, 3); bl.rotation.set((r() - 0.5) * 0.6, 0, (r() - 0.5) * 0.6); g.add(bl); }
      else for (let j = 0; j < 3; j++) g.add(K.M(new THREE.DodecahedronGeometry(0.08 + r() * 0.1), r() < 0.5 ? P.rock : P.stone, 'stone', (r() - 0.5) * 0.6, 0.05, (r() - 0.5) * 0.5));
      g.position.set(x, 0, z); sc.add(g);
    }
    // the lane's edges: rocks, bushes, flowers, mushrooms, stumps
    const small = ['rocks', 'rocks', 'bush', 'bush', 'flowers', 'flowers', 'mushrooms', 'stump'];
    for (let i = 0; i < 40; i++) { const m = small[Math.floor(r() * small.length)]; place(SCN[m](r), 0.9, -span, span, 0.5, 5, 0, m === 'flowers' ? 0 : 1.2); }
    // woods further out; on the near side they stay low and far, so the lane stays clear
    for (let i = 0; i < 60; i++) { const tr = r() < 0.5 ? SCN.pine(r) : r() < 0.6 ? SCN.round(r) : tree(0.8 + r() * 0.5); const near = r() < 0.35; place(tr, 1.3, -span - 6, span + 6, near ? 9 : 4, near ? 20 : 18, near ? 1 : -1, 1.8); }
    for (let i = 0; i < 8; i++) place(SCN.boulder(r), 1.3, -span, span, 5, 15, 0, 1.6);
    propShadows.count = ns; propShadows.instanceMatrix.needsUpdate = true;
    scenery = bakeStatic(sc, smat); scenery.add(lights); scene.add(scenery);
  }
  buildScenery(1);

  // ---------- camera: fits both towers and the lane, the lane running from the bottom left up to the top right ----------
  const cam = new THREE.PerspectiveCamera(32, 1, 0.5, 400);
  const fitPts = [];
  for (const x of [TOWER_X[0] - 1.4, TOWER_X[1] + 1.4]) for (const z of [-laneW / 2, laneW / 2]) fitPts.push(new THREE.Vector3(x, 0, z));
  for (const x of TOWER_X) fitPts.push(new THREE.Vector3(x, 6.2, 0));
  const _v = new THREE.Vector3(), _r = new THREE.Vector3(), _u = new THREE.Vector3();
  const EL = 50 * Math.PI / 180;
  function place(az, d, tgt) {
    cam.position.set(tgt.x - Math.cos(EL) * Math.cos(az) * d, tgt.y + Math.sin(EL) * d, tgt.z + Math.cos(EL) * Math.sin(az) * d);
    cam.lookAt(tgt); cam.updateMatrixWorld(true); cam.updateProjectionMatrix();
  }
  function fitAz(az, margin) {
    const tgt = new THREE.Vector3(0, 0.6, 0); let d = 60;
    for (let it = 0; it < 12; it++) {
      place(az, d, tgt);
      let x0 = 9, x1 = -9, y0 = 9, y1 = -9;
      for (const p of fitPts) { _v.copy(p).project(cam); x0 = Math.min(x0, _v.x); x1 = Math.max(x1, _v.x); y0 = Math.min(y0, _v.y); y1 = Math.max(y1, _v.y); }
      const cx = (x0 + x1) / 2, cy = (y0 + y1) / 2, s = Math.max((x1 - x0) / 2 / margin[0], (y1 - y0) / 2 / margin[1]);
      const hh = d * Math.tan(cam.fov * Math.PI / 360), hw = hh * cam.aspect;
      _r.setFromMatrixColumn(cam.matrixWorld, 0); _u.setFromMatrixColumn(cam.matrixWorld, 1);
      tgt.addScaledVector(_r, cx * hw).addScaledVector(_u, cy * hh);
      d *= s;
    }
    return { az, d, tgt };
  }
  let W = 0, H = 0, fitted = null;
  function fit() {
    // the banner sits at the top: keep the far tower clear of it
    const margin = [0.9, 0.84];
    let best = null;
    for (let a = 12; a <= 78; a += 6) { const f = fitAz(a * Math.PI / 180, margin); if (!best || f.d < best.d) best = f; }
    fitted = best; place(best.az, best.d, best.tgt);
  }

  // ---------- per-unit render records ----------
  const recs = new Map(); let lastSt = null, lastClock = 0, lastTs = 0, frameMs = 16, slowFor = 0, fastFor = 0, fpsShown = 0, fpsAcc = 0, fpsN = 0;
  const colT = TEAMS.map(T => new THREE.Color(T.main)), colE = {}, colF = {};
  for (const k in ECOL) colE[k] = new THREE.Color(ECOL[k]);
  for (const k in FCOL) colF[k] = new THREE.Color(FCOL[k]);
  const grey = new THREE.Color('#b8b2a8');
  const _q = new THREE.Quaternion(), _e = new THREE.Euler(), _p = new THREE.Vector3(), _s = new THREE.Vector3(), _root = new THREE.Matrix4(), _loc = new THREE.Matrix4(), _tmp = new THREE.Matrix4(), _c = new THREE.Color();
  const DEATH = 0.75, ring = [];
  const simClock = st => st ? st.round * 1000 + st.t : 0;

  let lost = false;
  canvas.addEventListener('webglcontextlost', e => { e.preventDefault(); lost = true; });
  function render(st, o) {
    if (lost) throw new Error('WebGL context lost');
    const w = o.w, h = o.h, ts = performance.now();
    if (!(w > 10 && h > 10)) return { drawn: [], k: 1 };
    const realDt = lastTs ? Math.min(0.1, (ts - lastTs) / 1000) : 0; lastTs = ts;
    // frame time and adaptive sharpness: drop the pixel ratio on slow phones, raise it again when there is room
    if (realDt > 0) { frameMs = frameMs * 0.92 + realDt * 1000 * 0.08; fpsAcc += realDt; fpsN++; if (fpsAcc > 0.5) { fpsShown = Math.round(fpsN / fpsAcc); fpsAcc = 0; fpsN = 0; } }
    if (frameMs > 24) { slowFor += realDt; fastFor = 0; } else if (frameMs < 14) { fastFor += realDt; slowFor = 0; } else { slowFor = 0; fastFor = 0; }
    if (slowFor > 1.5 && dprCap > 0.75) { dprCap = Math.max(0.75, dprCap - 0.25); slowFor = 0; W = 0; }
    if (fastFor > 4 && dprCap < Math.min(window.devicePixelRatio || 1, 1.75)) { dprCap = Math.min(window.devicePixelRatio || 1, 1.75, dprCap + 0.25); fastFor = 0; W = 0; }
    if (w !== W || h !== H) {
      W = w; H = h; renderer.setPixelRatio(dprCap); renderer.setSize(w, h, false);
      canvas.style.width = w + 'px'; canvas.style.height = h + 'px';
      cam.aspect = w / h; fit();
    }
    if (st !== lastSt) { recs.clear(); lastSt = st; lastClock = simClock(st); const sd = st && st.enemy ? (st.enemy.seed | 0) || 1 : 1; if (sd !== scenerySeed) { scenerySeed = sd; buildScenery(sd); } }
    const clock = simClock(st), sdt = Math.max(0, Math.min(0.5, clock - lastClock)); lastClock = clock;
    const t = ts / 1000;
    flames.forEach((f, i) => f.children.forEach((c, j) => { const k = 0.8 + 0.25 * Math.sin(t * (9 + j * 3) + i * 2 + j) + 0.1 * Math.sin(t * 23 + j); c.scale.set(k * (j === 1 ? 1 : 0.7), k * (j === 1 ? 1.1 : 0.8), k * (j === 1 ? 1 : 0.7)); c.rotation.y = t * 2 + j; }));
    towers.forEach((tw, i) => { tw.crystal.rotation.y = t * 1.3; tw.crystal.position.y = 6.1 + Math.sin(t * 2 + i) * 0.1; });

    for (const tp of TYPES) pools[tp].n = 0;
    let ns = 0; ring.length = 0;
    const drawn = [], units = st ? st.units : [];
    // count per body to size the pools
    if (st) {
      const need = {}; for (const tp of TYPES) need[tp] = 0;
      for (const u of units) need[bodyFor(u)]++;
      for (const r of recs.values()) if (r.dying >= 0) need[r.type]++;
      for (const tp of TYPES) if (need[tp] > pools[tp].cap) makePool(tp, Math.ceil(need[tp] * 1.5 / 32) * 32);
      if (units.length + recs.size > SH_CAP) makeShadows(Math.ceil((units.length + recs.size) * 1.5 / 64) * 64);
      for (const r of recs.values()) r.seen = false;
      for (const u of units) {
        if (u.dead) continue;
        let r = recs.get(u.id);
        if (!r) { r = { id: u.id, type: bodyFor(u), x: wx(u.pos), z: wz(u.lat), yaw: u.side === 0 ? Math.PI / 2 : -Math.PI / 2, phase: Math.random() * 6, walk: 0, atkT: -1, cd: u.cd, age: 0, dying: -1, side: u.side, u }; recs.set(u.id, r); }
        r.seen = true; r.u = u;
        const nx = wx(u.pos), nz = wz(u.lat), mv = Math.hypot(nx - r.x, nz - r.z);
        r.x = nx; r.z = nz; r.age += sdt;
        if (sdt > 0) { r.walk = lerp(r.walk, mv / sdt > 0.6 ? 1 : 0, Math.min(1, sdt * 10)); r.phase += sdt * (0.4 + 0.6 * r.walk); }
        if (u.cd > r.cd + 0.05) r.atkT = 0; r.cd = u.cd;
        if (r.atkT >= 0) { r.atkT += sdt; if (r.atkT > Math.min(0.9, Math.max(0.35, u.ivl * 0.85))) r.atkT = -1; }
        // face the target when there is one, else down the lane
        let want = u.side === 0 ? Math.PI / 2 : -Math.PI / 2;
        const tg = u.tg; if (tg && !tg.dead && tg.pos != null) { const dx = wx(tg.pos) - nx, dz = wz(tg.lat) - nz; if (dx * dx + dz * dz > 0.01) want = Math.atan2(dx, dz); }
        let dy = want - r.yaw; while (dy > Math.PI) dy -= 2 * Math.PI; while (dy < -Math.PI) dy += 2 * Math.PI; r.yaw += dy * Math.min(1, sdt * 8 + (r.age < 0.05 ? 1 : 0));
      }
      for (const r of recs.values()) { if (!r.seen) { if (r.dying < 0) r.dying = 0; r.dying += sdt; if (r.dying > DEATH) recs.delete(r.id); } }
    } else recs.clear();

    // full models only on wide screens with a modest crowd; light ones on phones and in big fights
    const live = recs.size, wantLod = (w >= 700 && dprCap >= 1 && live <= (lod ? 70 : 90)) ? 0 : 1;
    if (wantLod !== lod) lod = wantLod;
    for (const tp of TYPES) { const p = pools[tp]; if (p.lod !== lod) { p.lod = lod; p.meshes.forEach((m, j) => { m.geometry = p.geo[lod][j]; }); } }
    for (const r of recs.values()) {
      const u = r.u, pool = pools[r.type], i = pool.n++, B = BODY[r.type].hi;
      const dur = Math.min(0.9, Math.max(0.35, u.ivl * 0.85));
      poseUnit(r.type, pool.A, { walk: r.dying >= 0 ? 0 : r.walk, phase: r.phase, atk: r.dying >= 0 || r.atkT < 0 ? -1 : r.atkT / dur });
      const size = BODY_SIZE[r.type] * UNIT_SCALE * Math.pow(Math.max(0.8, u.rad || 0.8) / 0.8, 0.8) * (r.age < 0.25 ? Math.max(0.05, ease(r.age / 0.25)) : 1);
      // dying: tip over backwards and sink; a flyer drops to the ground first
      let tip = 0, sink = 0, drop = 0;
      if (r.dying >= 0) { const d = r.dying; tip = ease(kf(d, 0, 0.35)) * 1.45; sink = ease(kf(d, 0.4, DEATH)) * 1.2; if (r.type === 'flyer') { drop = ease(kf(d, 0, 0.4)) * 2.3; tip = ease(kf(d, 0.25, 0.5)) * 1.4; } }
      _e.set(-tip, r.yaw, 0, 'YXZ'); _q.setFromEuler(_e); _p.set(r.x, -sink * size, r.z); _s.set(size, size, size);
      _root.compose(_p, _q, _s);
      if (drop) { _tmp.makeTranslation(0, -drop, 0); _root.multiply(_tmp); }
      for (let pi = 0; pi < B.names.length; pi++) {
        const a = pool.A[pi];
        _e.set(a[0], a[1], a[2], 'XYZ'); _q.setFromEuler(_e); _p.set(a[3], a[4], a[5]); _s.set(1 / Math.sqrt(a[6]), a[6], 1 / Math.sqrt(a[6]));
        _loc.compose(_p, _q, _s);
        const par = B.parent[pi] < 0 ? _root : pool.W[B.parent[pi]];
        pool.W[pi].multiplyMatrices(par, B.rest[pi]).multiply(_loc);
        pool.meshes[pi].setMatrixAt(i, pool.W[pi]);
      }
      colT[r.side].toArray(pool.team.array, i * 3);
      (colE[u.se] || colF[u.sf] || grey).toArray(pool.elem.array, i * 3);
      const fa = pool.fx.array; fa[i * 4] = r.dying >= 0 ? 0 : Math.max(0, Math.min(1, u.hit / 0.15)); fa[i * 4 + 1] = u.frozenT > 0 ? 1 : 0; fa[i * 4 + 2] = u.cloaked && r.dying < 0 ? 1 : 0; fa[i * 4 + 3] = 0;
      // blob shadow under every unit (smaller under flyers)
      if (ns < SH_CAP) { const ss = (r.type === 'brute' ? 1.9 : r.type === 'siege' ? 2.1 : r.type === 'flyer' ? 1.1 : 1.5) * size * (r.dying >= 0 ? 1 - kf(r.dying, 0.3, DEATH) : 1); _tmp.makeScale(ss, 1, ss); _tmp.setPosition(r.x, 0.035, r.z); shadows.setMatrixAt(ns++, _tmp); }
      if (r.dying >= 0) continue;
      const rr = (r.type === 'brute' ? 0.95 : r.type === 'siege' ? 1.05 : 0.75) * size / UNIT_SCALE;
      if (u.shield > 0) ring.push([r.x, r.z, rr * 0.9, '#C9C2B0']);
      if (u.invT > 0) ring.push([r.x, r.z, rr * 1.05, '#F2E3A0']);
      if (u.id === o.sel) ring.push([r.x, r.z, rr * 1.25, '#D9A441']);
    }
    for (const tp of TYPES) { const p = pools[tp]; for (const m of p.meshes) { m.count = p.n; m.instanceMatrix.needsUpdate = true; } p.team.needsUpdate = p.elem.needsUpdate = p.fx.needsUpdate = true; }
    shadows.count = ns; shadows.instanceMatrix.needsUpdate = true;
    if (st) for (const f of st.fx) if (f.k === 'burst') ring.push([wx(f.pos), wz(f.lat), 0.5 + (0.4 - f.t) * 6, f.c, Math.min(1, f.t * 6)]);
    if (ring.length > RG_CAP) makeRings(Math.ceil(ring.length * 1.5 / 32) * 32);
    ring.forEach((g, i) => { _tmp.makeScale(g[2], 1, g[2]); _tmp.setPosition(g[0], 0.05 + i * 0.0005, g[1]); rings.setMatrixAt(i, _tmp); _c.set(g[3]); if (g[4] != null) _c.multiplyScalar(g[4]); rings.setColorAt(i, _c); });
    rings.count = ring.length; rings.instanceMatrix.needsUpdate = true; if (rings.instanceColor) rings.instanceColor.needsUpdate = true;

    renderer.render(scene, cam);

    // ---------- the overlay canvas: health bars, shots, banner ----------
    const g = o.ctx; g.clearRect(0, 0, w, h);
    const scr = (x, y, z) => { _v.set(x, y, z).project(cam); return [(_v.x + 1) / 2 * w, (1 - _v.y) / 2 * h]; };
    // how many screen pixels one world unit is near the middle of the lane: sets tap and bar sizes
    const pxu = Math.hypot(...scr(1, 0, 0).map((v, i) => v - scr(0, 0, 0)[i]));
    const k = Math.max(1, Math.min(1.8, pxu / 9));
    const bars = units.length <= 140;
    for (const r of recs.values()) {
      if (r.dying >= 0) continue;
      const u = r.u, size = BODY_SIZE[r.type] * UNIT_SCALE * Math.pow(Math.max(0.8, u.rad || 0.8) / 0.8, 0.8);
      const top = (r.type === 'flyer' ? 3.0 : r.type === 'brute' ? 2.5 : r.type === 'siege' ? 2.2 : 2.25) * size, mid = top * 0.55;
      const c = scr(r.x, mid, r.z); drawn.push({ id: u.id, x: c[0], y: c[1] });
      if (bars && u.hp < u.maxHp) {
        const p = scr(r.x, top + 0.25, r.z), bw = 14 * k, bh = 3 * Math.min(1.4, k);
        g.fillStyle = '#000'; g.fillRect(p[0] - bw / 2, p[1] - bh, bw, bh);
        g.fillStyle = u.side === 0 ? '#6FD08C' : '#E8B84A'; g.fillRect(p[0] - bw / 2, p[1] - bh, bw * Math.max(0, u.hp / u.maxHp), bh);
      }
    }
    if (st) {
      const at = (q, fly) => scr(wx(q.pos), fly ? 2.4 * 0.7 : 0.9, wz(q.lat));
      for (const f of st.fx) {
        g.globalAlpha = Math.min(1, f.t * 6);
        if (f.k === 'shot') { const a = at(f.a, f.fly), b = at(f.b, false), q = 1 - Math.max(0, f.t) / 0.12, m = [lerp(a[0], b[0], q), lerp(a[1], b[1], q)], n = [lerp(a[0], b[0], Math.max(0, q - 0.35)), lerp(a[1], b[1], Math.max(0, q - 0.35))]; g.strokeStyle = f.s === 0 ? '#DDE7FF' : '#FFD9C8'; g.lineWidth = 2; g.beginPath(); g.moveTo(n[0], n[1]); g.lineTo(m[0], m[1]); g.stroke(); }
        else if (f.k === 'tshot') { const tt = towers[f.s].top, a = scr(tt.x, tt.y, tt.z), b = at(f.b, f.fly); g.strokeStyle = '#F2C76B'; g.lineWidth = 2; g.beginPath(); g.moveTo(a[0], a[1]); g.lineTo(b[0], b[1]); g.stroke(); }
        else if (f.k === 'zap') { const a = at(f.a), b = at(f.b); g.strokeStyle = '#BFE3FF'; g.lineWidth = 2; g.beginPath(); g.moveTo(a[0], a[1]); g.lineTo((a[0] + b[0]) / 2 + 5, (a[1] + b[1]) / 2 - 7); g.lineTo(b[0], b[1]); g.stroke(); }
        else if (f.k === 'bolt') { const p = at(f), top = scr(wx(f.pos), 14, wz(f.lat)); g.strokeStyle = '#BFE3FF'; g.lineWidth = 3; g.beginPath(); g.moveTo(top[0] - 8, top[1]); g.lineTo((top[0] + p[0]) / 2 + 4, (top[1] + p[1]) / 2); g.lineTo(p[0], p[1]); g.stroke(); }
        g.globalAlpha = 1;
      }
      const banner = st.phase === 'over' ? (st.winner === 0 ? 'Victory' : 'Defeat') : (st.phase === 'build' && st.units.length ? 'Paused' : '');
      if (banner) { g.font = '12px system-ui,sans-serif'; const bw = g.measureText(banner).width + 24; g.fillStyle = 'rgba(20,18,26,.85)'; g.fillRect(w / 2 - bw / 2, 6, bw, 22); g.fillStyle = st.phase === 'over' ? '#D9A441' : '#A9A294'; g.textAlign = 'center'; g.fillText(banner, w / 2, 21); g.textAlign = 'start'; }
    }
    if (o.fps) { g.font = '11px system-ui,sans-serif'; g.fillStyle = 'rgba(20,18,26,.7)'; g.fillRect(w - 112, h - 20, 108, 16); g.fillStyle = '#EDE6D6'; g.textAlign = 'right'; g.fillText(fpsShown + ' fps · ' + Math.round(frameMs) + ' ms · ×' + dprCap.toFixed(2), w - 8, h - 8); g.textAlign = 'start'; }
    return { drawn, k };
  }
  function stats() { let calls = 0; scene.traverse(o => { if (o.isMesh && o.visible && (!o.isInstancedMesh || o.count > 0)) calls++; }); return { calls, recs: recs.size, frameMs, dpr: dprCap, az: fitted && fitted.az, dist: fitted && fitted.d }; }
  return { canvas, render, stats, camera: cam, scene, project: (x, y, z) => { _v.set(x, y, z).project(cam); return [_v.x, _v.y]; } };
}
const BODY = {};

function webglOk() { try { const c = document.createElement('canvas'); return !!(c.getContext('webgl2') || c.getContext('webgl')); } catch (e) { return false; } }
window.Lane3D = { create: host => webglOk() ? create(host) : null, _internal: { bakeBody, MAKE, TYPES, cells, poseUnit, bodyFor, wx, wz } };
window.dispatchEvent(new Event('lane3d-ready'));
