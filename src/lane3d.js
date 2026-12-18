// Tug of War battle demo: the 3D battle lane in the hand-painted style.
// It only draws: it reads the battle state (st.units, st.fx, st.phase) and never changes it. ui.js keeps the 2D lane
// as the fallback, and uses this view when the module loads and WebGL starts.
// The units themselves (their bodies, paint and animation) live in units3d.js; this file draws the field, the towers,
// shadows, rings and the overlay, and feeds each unit's movement and fighting to units3d.
import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { TEAMS, ECOL, FCOL, TYPES, bodyFor, lookFor, lookSize, BODY_SIZE, SCALE, DEATH, createUnits, newState, step, _internal as U } from './units3d.js';

// ---------- palette (from the art style page) ----------
const P = {
  steel: '#b9c1c9', steelD: '#7f8994', gold: '#e3b24f', leather: '#7c5233', leatherD: '#5a3b25', wood: '#a5713f', woodD: '#6a4428', skin: '#e9b48f',
  ogre: '#8ea566', ogreD: '#667a48', stone: '#bdb09a', stoneD: '#8f8372', dark: '#3a3340', ink: '#231c26', grass: '#7db24b', dirt: '#c99a63',
  leaf: '#4f9a45', leaf2: '#72b14c', bark: '#6e4a2e', rock: '#9b968d', cream: '#f1e6cf', bat: '#4b3f5e', batD: '#352b44', hay: '#d8b85a',
};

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
  if (k === 'rings') { for (let i = 0; i < 9; i++) { x.strokeStyle = col(0, 0, i % 2 ? -14 : 6, 0.55); x.lineWidth = 2.2 * f; x.beginPath(); x.arc(N / 2 + (r() - 0.5) * 3 * f, N / 2, (6 + i * 7) * f, 0, 7); x.stroke(); } x.strokeStyle = 'rgba(70,40,25,.8)'; x.lineWidth = 10 * f; x.beginPath(); x.arc(N / 2, N / 2, 62 * f, 0, 7); x.stroke(); return; }
  strokes(80, 26, 7, 13, (k === 'wood' || k === 'cloth' || k === 'bark' || k === 'thatch') ? Math.PI / 2 : -0.5);
  if (k === 'stone') { for (let y = 0, row = 0; y < 128; y += 21, row++) { line(0, y, 128, y, ink, 2.5); line(0, y + 3, 128, y + 3, shine, 2); for (let bx = row % 2 * 16; bx < 128; bx += 32) line(bx, y, bx, y + 21, ink, 2.5); } }
  else if (k === 'wood') { for (let px = 0; px < 128; px += 32) line(px, 0, px, 128, ink, 2.5); for (let i = 0; i < 10; i++) { const px = r() * N; x.strokeStyle = col(0, 0, -14, 0.45); x.lineWidth = 1.2 * f; x.beginPath(); x.moveTo(px, 0); for (let y = 0; y <= N; y += 16 * f) x.lineTo(px + Math.sin(y / f * 0.08 + i) * 3 * f, y); x.stroke(); } }
  else if (k === 'roof') { for (let y = 8, row = 0; y < 128; y += 16, row++) { line(0, y, 128, y, ink, 2); for (let px = row % 2 * 8; px < 136; px += 16) { x.strokeStyle = shine; x.lineWidth = 2 * f; x.beginPath(); x.arc(px * f, (y - 8) * f, 7 * f, 0.2, Math.PI - 0.2); x.stroke(); } } }
  else if (k === 'metal') { line(-10, 110, 120, -10, 'rgba(255,255,255,.55)', 10); line(30, 135, 140, 30, 'rgba(255,255,255,.3)', 5); dot(40 * f, 40 * f, 7, 'rgba(255,255,255,.5)'); }
  else if (k === 'cloth') { for (let i = 0; i < 5; i++) { const px = r() * 128; line(px, 0, px + (r() - 0.5) * 20, 128, col(0, 0, -16, 0.35), 5 + r() * 5); } }
  else if (k === 'leaf') { for (let i = 0; i < 26; i++) dot(r() * N, r() * N, 5 + r() * 9, col((r() - 0.5) * 16, 0, (r() - 0.4) * 24, 0.5)); }
  else if (k === 'thatch') { strokes(160, 16, 2.2, 22, Math.PI / 2, 0.35); for (let y = 30; y < 128; y += 42) line(0, y, 128, y + (r() - 0.5) * 6, ink, 3); }
  else if (k === 'bark') { for (let i = 0; i < 14; i++) { const px = r() * N; x.strokeStyle = col(0, -10, -26, 0.55); x.lineWidth = (1.5 + r() * 2.5) * f; x.beginPath(); x.moveTo(px, 0); for (let y = 0; y <= N; y += 12 * f) x.lineTo(px + Math.sin(y / f * 0.1 + i * 2) * 4 * f, y); x.stroke(); } for (let i = 0; i < 12; i++) { const px = r() * 128, py = r() * 128; line(px, py, px + 6 + r() * 10, py + (r() - 0.5) * 3, 'rgba(40,26,24,.55)', 2.2); } }
  else if (k === 'cobble') { for (let i = 0; i < 26; i++) { const px = (i % 5) * 26 + (Math.floor(i / 5) % 2) * 13 + (r() - 0.5) * 6, py = Math.floor(i / 5) * 26 + 6 + (r() - 0.5) * 6, rw = 10 + r() * 3, rh = 8 + r() * 3; x.fillStyle = col((r() - 0.5) * 10, (r() - 0.5) * 10, (r() - 0.5) * 18, 1); x.strokeStyle = ink; x.lineWidth = 2.4 * f; x.beginPath(); x.ellipse(px * f, py * f, rw * f, rh * f, r() * 0.5, 0, 7); x.fill(); x.stroke(); x.strokeStyle = shine; x.lineWidth = 2 * f; x.beginPath(); x.ellipse(px * f, py * f, rw * 0.7 * f, rh * 0.6 * f, 0, Math.PI * 1.1, Math.PI * 1.7); x.stroke(); } }
  else if (k === 'skin') { dot(64 * f, 70 * f, 30, col(-8, 8, -6, 0.25)); }
  const g = x.createLinearGradient(0, 0, 0, N);
  g.addColorStop(0, 'rgba(255,236,196,.45)'); g.addColorStop(0.4, 'rgba(255,236,196,0)'); g.addColorStop(0.6, 'rgba(48,22,44,0)'); g.addColorStop(1, 'rgba(48,22,44,.5)');
  x.fillStyle = g; x.fillRect(0, 0, N, N);
  if (k !== 'leaf' && k !== 'skin' && k !== 'bark' && k !== 'thatch' && k !== 'cobble') { x.strokeStyle = 'rgba(40,22,28,.32)'; x.lineWidth = 8 * f; x.strokeRect(0, 0, N, N); }
}
function tileTex(hex, k, rx, ry) {
  const c = document.createElement('canvas'); c.width = c.height = 128; paint(c.getContext('2d'), 128, hex, k);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(rx, ry); t.anisotropy = 4; return t;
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
// ---------- static models: towers and scenery (few, so one mesh per material is fine) ----------
const PI2 = Math.PI * 2, UP = new THREE.Vector3(0, 1, 0);
// tiles a part's paint: su times around, sv times up (so bricks and planks keep their size on big parts)
const rep = (m, su, sv = su) => { const uv = m.geometry.attributes.uv; if (uv) for (let i = 0; i < uv.count; i++) uv.setXY(i, uv.getX(i) * su, uv.getY(i) * sv); return m; };
// pushes each corner of a shape in or out by a random amount (the same for every face that shares it)
function lumpy(geo, r, amt, smooth) {
  const p = geo.attributes.position, seen = new Map();
  for (let i = 0; i < p.count; i++) {
    const key = Math.round(p.getX(i) * 1e3) + ',' + Math.round(p.getY(i) * 1e3) + ',' + Math.round(p.getZ(i) * 1e3);
    if (!seen.has(key)) seen.set(key, 1 + (r() - 0.5) * 2 * amt);
    const k = seen.get(key); p.setXYZ(i, p.getX(i) * k, p.getY(i) * k, p.getZ(i) * k);
  }
  if (smooth) { const n = geo.attributes.normal, v = new THREE.Vector3(); for (let i = 0; i < p.count; i++) { v.set(p.getX(i), p.getY(i), p.getZ(i)).normalize(); n.setXYZ(i, v.x, v.y, v.z); } }
  else geo.computeVertexNormals();
  return geo;
}
// a faceted rock, and a soft round clump of leaves
const rockGeo = (s, r, amt = 0.22, det = 1) => lumpy(new THREE.IcosahedronGeometry(s, det), r, amt);
const blobGeo = (s, r, amt = 0.14) => lumpy(new THREE.IcosahedronGeometry(s, 1), r, amt, true);
// a rod from one point to another
function seg(ax, ay, az, bx, by, bz, rad, hex, k, sides = 4) {
  const d = new THREE.Vector3(bx - ax, by - ay, bz - az), L = d.length();
  const m = K.cyl(rad, rad, L, hex, k, (ax + bx) / 2, (ay + by) / 2, (az + bz) / 2, sides); m.quaternion.setFromUnitVectors(UP, d.normalize()); return m;
}
// half a disc standing up, for arched doors and windows
const archTop = (rad, t, hex, k, x, y, z) => { const m = K.M(new THREE.CylinderGeometry(rad, rad, t, DET ? 10 : 6, 1, false, -Math.PI / 2, Math.PI), hex, k, x, y, z); m.rotation.x = -Math.PI / 2; return m; };
const wheel = (rad, hex) => { const g = piv(); g.add(K.M(new THREE.TorusGeometry(rad, 0.06, 5, 12), hex, 'wood'), K.cyl(0.09, 0.09, 0.16, P.steelD, 'metal', 0, 0, 0, 8)); g.children[1].rotation.x = Math.PI / 2; for (let i = 0; i < 6; i++) { const s = K.box(0.05, rad * 2 - 0.1, 0.04, hex, 'wood'); s.rotation.z = i / 6 * Math.PI; g.add(s); } return g; };

// the tower: a tapering stone keep on a plinth, buttresses, a gatehouse with torches, glowing arrow slits,
// a corbelled parapet with merlons, a shingled roof in the team colour, team banners, and a cradle for the crystal
function tower(T, r) {
  const g = piv();
  const around = (n, rad, y, make, a0 = 0) => { for (let i = 0; i < n; i++) { const a = a0 + i / n * PI2, m = make(a, i); m.position.set(Math.sin(a) * rad, y, Math.cos(a) * rad); m.rotation.y = a; g.add(m); } };
  g.add(rep(K.cyl(2.2, 2.38, 0.45, P.stoneD, 'cobble', 0, 0.22, 0, 14), 5, 1), rep(K.cyl(1.92, 2.04, 0.62, P.stone, 'stone', 0, 0.76, 0, 16), 6, 0.6));
  g.add(rep(K.cyl(1.4, 1.62, 3.5, P.stone, 'stone', 0, 2.8, 0, 16), 6, 2.4));
  g.add(rep(K.cyl(1.64, 1.66, 0.24, T.trim, 'wood', 0, 1.2, 0, 16), 6, 0.3), K.ring(1.47, 0.06, P.gold, 'metal', 0, 3.55, 0));
  // buttresses lean in toward the wall
  for (const a of [0.8, 2.35, 3.93, 5.48]) { const b = piv(Math.sin(a) * 1.5, 0, Math.cos(a) * 1.5); b.rotation.y = a; const m = rep(K.rbox(0.5, 2.8, 0.8, P.stoneD, 'stone', 0, 1.3, 0.22, 0.06), 1, 2); m.rotation.x = -0.15; const cap = K.rbox(0.46, 0.34, 0.5, P.stone, 'stone', 0, 2.72, 0.02, 0.05); cap.rotation.x = -0.6; b.add(m, cap); g.add(b); }
  // gatehouse at the front (+z): stone block with a round arch, keystone, plank door with iron bands, steps and two torches
  const gt = piv(0, 0, 1.55);
  gt.add(rep(K.rbox(1.6, 2.3, 0.9, P.stone, 'stone', 0, 1.15, 0, 0.06), 1.5, 2));
  const arch = rep(K.cyl(0.8, 0.8, 0.9, P.stone, 'stone', 0, 2.3, 0, 12), 2, 1); arch.rotation.x = Math.PI / 2; gt.add(arch);
  gt.add(K.rbox(0.3, 0.38, 0.2, P.stoneD, 'stone', 0, 2.98, 0.42, 0.04));
  gt.add(K.rbox(0.9, 1.15, 0.1, P.woodD, 'wood', 0, 1.02, 0.45, 0.03), archTop(0.45, 0.1, P.woodD, 'wood', 0, 1.6, 0.45));
  gt.add(K.M(new THREE.TorusGeometry(0.55, 0.09, 5, 10, Math.PI), P.stoneD, 'stone', 0, 1.6, 0.47));
  for (const y of [0.75, 1.3]) gt.add(K.box(0.92, 0.07, 0.04, P.ink, 'metal', 0, y, 0.51));
  gt.add(K.ring(0.07, 0.02, P.gold, 'metal', 0.22, 1.05, 0.53)); gt.children[gt.children.length - 1].rotation.x = 0;
  gt.add(K.rbox(1.2, 0.22, 0.32, P.stoneD, 'stone', 0, 0.34, 0.6, 0.04), K.rbox(1.3, 0.2, 0.32, P.stoneD, 'stone', 0, 0.12, 0.88, 0.04));
  for (const sx of [-1, 1]) {
    gt.add(K.box(0.07, 0.07, 0.28, P.ink, 'metal', sx * 0.98, 1.55, 0.55), seg(sx * 0.98, 1.45, 0.66, sx * 1.02, 1.85, 0.72, 0.05, P.wood, 'wood', 5));
    const fl = piv(sx * 1.02, 1.92, 0.72); fl.userData.torch = true; gt.add(fl);
  }
  g.add(gt);
  // arrow slits with warm light inside
  around(3, 1.47, 3.0, a => { const w = piv(); w.add(K.rbox(0.34, 0.8, 0.16, P.stoneD, 'stone', 0, 0, 0, 0.04), K.box(0.13, 0.56, 0.06, '#ffcf6b', 'glow', 0, 0, 0.07)); return w; }, 1.9);
  around(2, 1.53, 2.0, a => { const w = piv(); w.add(K.rbox(0.3, 0.6, 0.16, P.stoneD, 'stone', 0, 0, 0, 0.04), K.box(0.12, 0.42, 0.06, '#ffcf6b', 'glow', 0, 0, 0.07)); return w; }, Math.PI * 0.62);
  // corbels, the parapet ring and merlons
  around(14, 1.5, 4.5, () => K.rbox(0.22, 0.42, 0.36, P.stoneD, 'stone', 0, 0, 0, 0.04));
  g.add(rep(K.cyl(1.76, 1.48, 0.42, P.stone, 'stone', 0, 4.86, 0, 16), 6, 0.4), rep(K.cyl(1.78, 1.78, 0.42, P.stone, 'stone', 0, 5.28, 0, 16), 6, 0.4));
  around(10, 1.62, 5.74, () => K.rbox(0.5, 0.52, 0.34, P.stone, 'stone', 0, 0, 0, 0.05), 0.31);
  g.add(K.cyl(1.62, 1.62, 0.05, P.woodD, 'wood', 0, 5.5, 0, 14));
  // roof: a flared skirt and a tall cone of shingles, with a gold ring and a cradle on top for the crystal
  g.add(rep(K.cyl(1.06, 1.52, 0.42, T.main, 'roof', 0, 5.76, 0, 16), 8, 0.5), rep(K.cone(1.12, 2.75, T.main, 'roof', 0, 7.34, 0, 16), 8, 2.2), K.ring(1.09, 0.05, P.gold, 'metal', 0, 5.98, 0));
  g.add(K.ball(0.13, P.gold, 'metal', 0, 8.72, 0, 8, 6));
  for (let i = 0; i < 3; i++) { const a = i / 3 * PI2; g.add(seg(0, 8.72, 0, Math.sin(a) * 0.32, 9.2, Math.cos(a) * 0.32, 0.035, P.gold, 'metal', 4)); }
  g.add(K.ring(0.32, 0.03, P.gold, 'metal', 0, 9.2, 0));
  // team banners hanging on the front of the keep
  for (const a of [0.62, -0.62]) {
    const b = piv(Math.sin(a) * 1.5, 0, Math.cos(a) * 1.5); b.rotation.y = a;
    b.add(K.rbox(0.82, 0.08, 0.08, P.gold, 'metal', 0, 4.0, 0.06, 0.02), K.ball(0.06, P.gold, 'metal', -0.43, 4.0, 0.06, 6, 4), K.ball(0.06, P.gold, 'metal', 0.43, 4.0, 0.06, 6, 4));
    b.add(K.rbox(0.64, 1.55, 0.04, T.main, 'cloth', 0, 3.18, 0.07, 0.02), K.box(0.64, 0.06, 0.05, P.gold, 'cloth', 0, 2.62, 0.08), K.box(0.64, 0.06, 0.05, P.gold, 'cloth', 0, 3.78, 0.08));
    for (const sx of [-1, 1]) { const t = K.cone(0.16, 0.36, T.main, 'cloth', sx * 0.16, 2.24, 0.07, 3); t.rotation.x = Math.PI; t.scale.z = 0.25; b.add(t); }
    const em = K.cyl(0.17, 0.17, 0.04, P.gold, 'metal', 0, 3.3, 0.1, 10); em.rotation.x = Math.PI / 2; b.add(em, K.cone(0.09, 0.2, T.glow, 'metal', 0, 3.3, 0.13, 4));
    b.children[b.children.length - 1].rotation.x = Math.PI / 2;
    g.add(b);
  }
  // moss at the foot of the wall, and supplies stacked by the back
  for (let i = 0; i < 6; i++) { const a = r() * PI2, m = K.M(blobGeo(0.35 + r() * 0.2, r), r() < 0.5 ? PROP.moss : P.leaf, 'leaf', Math.sin(a) * 1.95, 1.05, Math.cos(a) * 1.95); m.scale.set(1.2, 0.4, 1.2); g.add(m); }
  const sup = (o, x, z, ry) => { o.position.set(x, 0, z); o.rotation.y = ry; g.add(o); };
  sup(SCN.barrel(r), -2.45, -1.0, r()); sup(SCN.barrel(r), -2.6, -0.3, r()); sup(SCN.crate(r), 2.5, -0.9, 0.4); sup(SCN.crate(r), 2.4, -1.75, 0.1);
  return g;
}
// what falls off a tower that is badly hurt: stone blocks and broken merlons around its foot
function rubble(r) { const g = piv(); for (let i = 0; i < 14; i++) { const a = r() * PI2, d = 2.3 + r() * 1.4, s = 0.18 + r() * 0.22; const m = r() < 0.4 ? K.rbox(s * 2.2, s * 2, s * 1.6, P.stone, 'stone', Math.sin(a) * d, s, Math.cos(a) * d, 0.04) : K.M(rockGeo(s, r, 0.3, 0), r() < 0.5 ? P.stone : P.stoneD, 'stone', Math.sin(a) * d, s * 0.6, Math.cos(a) * d); m.rotation.set(r() * 0.5, r() * 6, r() * 0.5); g.add(m); } return g; }

// ---------- scenery: hand-painted props around the lane (looks only: units walk through nothing) ----------
const PROP = { flag: ['#e0c35a', '#c95f9b', '#4fa3a0'], flower: ['#f3dd6f', '#f6f1e4', '#e58fb1', '#9fb7ef'], cap: '#c8473b', water: '#5aa6c9', moss: '#6f9a45', bone: '#efe6d2', hay: '#d8b85a', sand: '#d9c08a', leafD: '#3f7f3a', birch: '#ece6d6', berry: '#c8473b', ember: '#ff7a2a' };
const SCN = {
  rocks(r) { const g = piv(), n = 2 + Math.floor(r() * 4); for (let i = 0; i < n; i++) { const s = 0.3 + r() * 0.5, m = K.M(rockGeo(s, r, 0.24), r() < 0.3 ? P.stoneD : P.rock, 'stone', (r() - 0.5) * 1.6, s * 0.35, (r() - 0.5) * 1.6); m.scale.set(1, 0.55 + r() * 0.4, 0.8 + r() * 0.5); m.rotation.set(r(), r() * 6, r()); g.add(m); if (r() < 0.4) { const mo = K.M(blobGeo(s * 0.7, r), PROP.moss, 'leaf', m.position.x, m.position.y + s * 0.4, m.position.z); mo.scale.set(1.1, 0.3, 1.1); g.add(mo); } } return g; },
  boulder(r) {
    const g = piv(), s = 0.9 + r() * 0.6, b = K.M(rockGeo(s, r, 0.16), P.rock, 'stone', 0, s * 0.45, 0); b.scale.set(1.2, 0.8, 1); b.rotation.y = r() * 6;
    const moss = K.M(blobGeo(s * 0.75, r), PROP.moss, 'leaf', 0.1, s * 0.92, 0); moss.scale.set(1.25, 0.28, 1.05); g.add(b, moss);
    for (let i = 0; i < 4; i++) { const a = r() * PI2; g.add(K.M(rockGeo(0.12 + r() * 0.12, r, 0.3, 0), P.stoneD, 'stone', Math.sin(a) * s * 1.3, 0.06, Math.cos(a) * s * 1.1)); }
    for (let i = 0; i < 2; i++) { const a = r() * PI2; for (let j = 0; j < 3; j++) { const bl = K.cone(0.06, 0.4, P.leaf2, 'leaf', Math.sin(a) * s * 1.25 + (r() - 0.5) * 0.3, 0.18, Math.cos(a) * s * 1.05, 3); bl.rotation.z = (r() - 0.5) * 0.6; g.add(bl); } }
    return g;
  },
  pillar(r) {
    const g = piv(), h = 1.6 + r() * 2.2, whole = r() < 0.4;
    g.add(K.rbox(1.25, 0.32, 1.25, P.stoneD, 'stone', 0, 0.16, 0, 0.05), K.rbox(1.0, 0.18, 1.0, P.stone, 'stone', 0, 0.41, 0, 0.04), rep(K.cyl(0.42, 0.47, h, P.stone, 'stone', 0, 0.5 + h / 2, 0, 12), 2, Math.max(1, h / 1.1)));
    if (whole) g.add(K.cyl(0.5, 0.42, 0.22, P.stone, 'stone', 0, 0.61 + h, 0, 12), K.rbox(1.05, 0.26, 1.05, P.stoneD, 'stone', 0, 0.84 + h, 0, 0.04));
    else { const c = K.M(rockGeo(0.42, r, 0.25, 0), P.stone, 'stone', 0.08, 0.45 + h, 0); c.scale.set(1, 0.5, 1); c.rotation.z = 0.4; g.add(c); }
    const d = rep(K.cyl(0.42, 0.42, 1.3, P.stone, 'stone', 1.5, 0.42, 0.5, 12), 2, 1); d.rotation.set(0, r() * 2, Math.PI / 2); g.add(d);
    for (let i = 0; i < 5; i++) g.add(K.M(rockGeo(0.12 + r() * 0.16, r, 0.3, 0), P.stone, 'stone', (r() - 0.3) * 2.2, 0.1, (r() - 0.5) * 2.2));
    if (r() < 0.7) { for (let i = 0; i < 5; i++) { const y = 0.6 + r() * h * 0.8, a = r() * PI2, m = K.M(blobGeo(0.2 + r() * 0.12, r), r() < 0.5 ? PROP.moss : P.leaf, 'leaf', Math.sin(a) * 0.45, y, Math.cos(a) * 0.45); m.scale.set(1, 1.4, 0.6); g.add(m); } }
    return g;
  },
  wall(r) {
    const g = piv(), n = 4 + Math.floor(r() * 3);
    for (let i = 0; i < n; i++) {
      const rows = 1 + Math.floor(r() * 3 * Math.sin((i + 0.5) / n * Math.PI) + 0.4);
      for (let j = 0; j < rows; j++) { const b = K.rbox(0.78, 0.48, 0.6, j % 2 ? P.stoneD : P.stone, 'stone', i * 0.8 - n * 0.4 + (j % 2) * 0.2, 0.24 + j * 0.5, (r() - 0.5) * 0.08, 0.06); b.rotation.y = (r() - 0.5) * 0.12; g.add(b); }
      if (r() < 0.5) { const m = K.M(blobGeo(0.32, r), PROP.moss, 'leaf', i * 0.8 - n * 0.4, 0.5 + (rows - 1) * 0.5, 0); m.scale.set(1.2, 0.35, 1); g.add(m); }
    }
    for (let i = 0; i < 4; i++) { const b = K.rbox(0.6, 0.4, 0.5, P.stone, 'stone', (r() - 0.5) * n * 0.8, 0.2, 0.7 + r() * 0.6, 0.05); b.rotation.set(r() * 0.4, r() * 3, r() * 0.4); g.add(b); }
    for (let i = 0; i < 3; i++) { const m = K.M(blobGeo(0.3 + r() * 0.2, r), r() < 0.5 ? P.leaf : PROP.leafD, 'leaf', (r() - 0.5) * n * 0.8, 0.3 + r() * 0.6, 0.34); m.scale.set(1, 1.3, 0.5); g.add(m); }
    return g;
  },
  stones(r) {
    const g = piv(), n = 5;
    for (let i = 0; i < n; i++) { const a = i / n * PI2 + r() * 0.3, h = 1.4 + r() * 1.0, st = K.M(rockGeo(0.5, r, 0.12), P.stoneD, 'stone', Math.sin(a) * 1.8, h / 2, Math.cos(a) * 1.8); st.scale.set(1.1, h, 0.7); st.rotation.set((r() - 0.5) * 0.15, a, (r() - 0.5) * 0.15); g.add(st); g.add(K.box(0.12, 0.35, 0.04, '#b8a6ff', 'glow', Math.sin(a) * 1.55, h * 0.55, Math.cos(a) * 1.55)); g.children[g.children.length - 1].rotation.y = a; }
    const lin = K.M(rockGeo(0.5, r, 0.1), P.stoneD, 'stone', 0, 2.55, 0); lin.scale.set(2.4, 0.45, 0.8); g.add(lin);
    for (const sx of [-1, 1]) { const p = K.M(rockGeo(0.5, r, 0.1), P.stoneD, 'stone', sx * 0.9, 1.2, 0); p.scale.set(1.0, 2.4, 0.7); g.add(p); }
    g.add(rep(K.cyl(0.6, 0.72, 0.28, P.stone, 'stone', 0, 0.14, 0, 8), 3, 0.3), K.ball(0.18, '#b8a6ff', 'glow', 0, 0.42, 0, 8, 6));
    return g;
  },
  // a round canvas tent with a roof in the team colour, a scalloped trim, a pennant, an open door and guy ropes
  tent(r, hex) {
    const g = piv();
    g.add(rep(K.cyl(1.12, 1.18, 0.9, P.cream, 'cloth', 0, 0.45, 0, 12), 5, 1), rep(K.cone(1.45, 1.4, hex, 'cloth', 0, 1.6, 0, 12), 6, 1));
    for (let i = 0; i < 12; i++) { const a = (i + 0.5) / 12 * PI2, v = K.cone(0.21, 0.26, i % 2 ? P.cream : hex, 'cloth', Math.sin(a) * 1.36, 0.8, Math.cos(a) * 1.36, 3); v.rotation.set(Math.PI, -a, 0); v.scale.z = 0.4; g.add(v); }
    g.add(K.cyl(0.035, 0.045, 0.75, P.woodD, 'wood', 0, 2.55, 0, 5), K.ball(0.07, P.gold, 'metal', 0, 2.94, 0, 6, 4));
    const pn = K.cone(0.12, 0.55, hex, 'cloth', 0.28, 2.72, 0, 3); pn.rotation.z = -Math.PI / 2; pn.scale.z = 0.3; g.add(pn);
    g.add(K.rbox(0.55, 0.78, 0.04, P.ink, 'wood', 0, 0.39, 1.15, 0.02));
    for (const sx of [-1, 1]) { const f = K.cone(0.3, 0.82, P.cream, 'cloth', sx * 0.36, 0.42, 1.2, 3); f.rotation.y = sx * 0.4; f.scale.z = 0.25; g.add(f); }
    for (let i = 0; i < 4; i++) { const a = (i + 0.5) / 4 * PI2, ex = Math.sin(a), ez = Math.cos(a); g.add(seg(ex * 1.42, 0.9, ez * 1.42, ex * 2.25, 0.05, ez * 2.25, 0.015, P.cream, 'cloth', 3), K.box(0.06, 0.18, 0.06, P.woodD, 'wood', ex * 2.27, 0.06, ez * 2.27)); }
    return g;
  },
  // a campfire: a ring of stones, crossed logs on glowing embers, a pot on a spit and two logs to sit on
  fire(r) {
    const g = piv();
    for (let i = 0; i < 8; i++) { const a = i / 8 * PI2; g.add(K.M(rockGeo(0.15 + r() * 0.05, r, 0.25, 0), P.stoneD, 'stone', Math.sin(a) * 0.55, 0.09, Math.cos(a) * 0.55)); }
    g.add(K.ball(0.3, PROP.ember, 'glow', 0, 0.04, 0, 8, 5)); g.children[g.children.length - 1].scale.y = 0.35;
    for (let i = 0; i < 4; i++) { const a = i / 4 * Math.PI + 0.3; g.add(seg(Math.sin(a) * 0.42, 0.05, Math.cos(a) * 0.42, -Math.sin(a) * 0.1, 0.42, -Math.cos(a) * 0.1, 0.07, P.bark, 'bark', 6)); }
    for (const sx of [-1, 1]) g.add(seg(sx * 0.72, 0, 0, sx * 0.72, 0.9, 0, 0.03, P.woodD, 'wood', 4), seg(sx * 0.72, 0.75, 0, sx * 0.82, 0.95, 0, 0.025, P.woodD, 'wood', 4));
    g.add(seg(-0.85, 0.88, 0, 0.85, 0.88, 0, 0.025, P.woodD, 'wood', 4), seg(0, 0.88, 0, 0, 0.66, 0, 0.01, P.ink, 'metal', 3));
    const pot = K.M(new THREE.SphereGeometry(0.2, 8, 5, 0, PI2, Math.PI * 0.35, Math.PI * 0.65), P.dark, 'metal', 0, 0.58, 0); g.add(pot);
    for (const sz of [-1, 1]) { const l = K.cyl(0.13, 0.13, 1.2, P.bark, 'bark', 0, 0.13, sz * 1.35, 8); l.rotation.set(0, (r() - 0.5) * 0.4, Math.PI / 2); g.add(l, K.cyl(0.12, 0.12, 0.02, P.wood, 'rings', 0.61, 0.13, sz * 1.35, 8)); g.children[g.children.length - 1].rotation.z = Math.PI / 2; }
    g.userData.flame = [0, 0.15, 0]; g.userData.smoke = 1;
    return g;
  },
  banner(r, hex) {
    const g = piv();
    g.add(K.cyl(0.05, 0.065, 3.2, P.woodD, 'wood', 0, 1.6, 0, 6), K.cone(0.1, 0.28, P.gold, 'metal', 0, 3.32, 0, 6), K.rbox(0.95, 0.08, 0.08, P.woodD, 'wood', 0.36, 2.98, 0, 0.02), K.ball(0.06, P.gold, 'metal', 0.84, 2.98, 0, 6, 4));
    g.add(K.rbox(0.72, 1.4, 0.04, hex, 'cloth', 0.4, 2.22, 0, 0.02), K.box(0.72, 0.07, 0.05, P.gold, 'cloth', 0.4, 2.82, 0.01), K.box(0.72, 0.07, 0.05, P.gold, 'cloth', 0.4, 1.62, 0.01));
    for (const sx of [-1, 1]) { const t = K.cone(0.18, 0.4, hex, 'cloth', 0.4 + sx * 0.18, 1.32, 0, 3); t.rotation.x = Math.PI; t.scale.z = 0.12; g.add(t); }
    const em = K.cyl(0.17, 0.17, 0.03, P.gold, 'metal', 0.4, 2.3, 0.03, 10); em.rotation.x = Math.PI / 2; g.add(em);
    return g;
  },
  fence(r, len) {
    const g = piv(), n = Math.max(2, Math.round(len / 1.1));
    for (let i = 0; i <= n; i++) { const h = 0.9 + r() * 0.18, x = i * 1.1 - n * 0.55, p = K.rbox(0.14, h, 0.14, P.wood, 'wood', x, h / 2, 0, 0.03); p.rotation.z = (r() - 0.5) * 0.15; g.add(p, K.cone(0.1, 0.16, P.wood, 'wood', x, h + 0.08, 0, 4)); }
    for (const y of [0.35, 0.7]) for (let i = 0; i < n; i++) { if (r() < 0.12) continue; const rl = K.rbox(1.16, 0.09, 0.07, P.woodD, 'wood', i * 1.1 - n * 0.55 + 0.55, y + (r() - 0.5) * 0.06, 0.08, 0.02); rl.rotation.z = (r() - 0.5) * 0.08; g.add(rl); }
    return g;
  },
  // a domed haystack tied with twine, two square bales and a pitchfork
  hay(r) {
    const g = piv(), st = K.M(lumpy(new THREE.SphereGeometry(0.95, 12, 8, 0, PI2, 0, Math.PI / 2), r, 0.05), PROP.hay, 'thatch', 0, 0, 0); st.scale.y = 1.3; rep(st, 4, 1); g.add(st, K.ring(0.83, 0.035, P.woodD, 'wood', 0, 0.55, 0));
    for (let i = 0; i < 2; i++) { const b = piv(1.15 + i * 0.1, 0.25 + i * 0.5, 0.35 - i * 0.1); b.rotation.y = r() * 0.6; b.add(rep(K.rbox(0.9, 0.48, 0.56, PROP.hay, 'thatch', 0, 0, 0, 0.06), 1.5, 1), K.box(0.04, 0.5, 0.58, P.woodD, 'wood', -0.22, 0, 0), K.box(0.04, 0.5, 0.58, P.woodD, 'wood', 0.22, 0, 0)); g.add(b); if (r() < 0.5) break; }
    g.add(seg(-0.75, 0, 0.6, -0.95, 1.75, 0.2, 0.03, P.wood, 'wood', 4));
    for (const dx of [-0.07, 0, 0.07]) g.add(seg(-0.95 + dx, 1.75, 0.2, -1.0 + dx, 2.1, 0.13, 0.012, P.steelD, 'metal', 3));
    return g;
  },
  barrel(r) {
    const pts = [[0, 0], [0.27, 0], [0.32, 0.2], [0.34, 0.4], [0.32, 0.6], [0.27, 0.8], [0, 0.8]].map(([x, y]) => new THREE.Vector2(x, y));
    const g = piv(); g.add(rep(K.M(new THREE.LatheGeometry(pts, DET ? 10 : 6), P.wood, 'wood'), 3, 1), K.ring(0.325, 0.03, P.steelD, 'metal', 0, 0.15, 0), K.ring(0.325, 0.03, P.steelD, 'metal', 0, 0.65, 0), K.cyl(0.26, 0.26, 0.02, P.woodD, 'rings', 0, 0.8, 0, 10));
    return g;
  },
  crate(r) {
    const g = piv(), s = 0.6 + r() * 0.25, h = s / 2, t = 0.07;
    g.add(K.rbox(s, s, s, P.wood, 'wood', 0, h, 0, 0.03));
    for (const sx of [-1, 1]) for (const sz of [-1, 1]) g.add(K.box(t, s + 0.01, t, P.woodD, 'wood', sx * (h - t / 2 + 0.01), h, sz * (h - t / 2 + 0.01)));
    for (const sz of [-1, 1]) { const x = K.box(s * 1.25, t, 0.03, P.woodD, 'wood', 0, h, sz * (h + 0.01)); x.rotation.z = 0.78; g.add(x); }
    return g;
  },
  cart(r) {
    const g = piv(); g.add(rep(K.rbox(1.2, 0.18, 2.0, P.wood, 'wood', 0, 0.75, 0, 0.03), 1, 1.5), K.rbox(1.2, 0.4, 0.08, P.woodD, 'wood', 0, 1.02, -0.96, 0.02), K.rbox(0.08, 0.4, 2.0, P.woodD, 'wood', -0.58, 1.02, 0, 0.02), K.rbox(0.08, 0.4, 2.0, P.woodD, 'wood', 0.58, 1.02, 0, 0.02));
    for (const sx of [-1, 1]) { const w = wheel(0.45, P.woodD); w.position.set(sx * 0.68, 0.45, -0.2); w.rotation.y = Math.PI / 2; g.add(w); g.add(seg(sx * 0.35, 0.7, 0.95, sx * 0.3, 0.25, 2.3, 0.04, P.wood, 'wood', 5)); }
    g.add(K.cyl(0.05, 0.05, 1.4, P.ink, 'metal', 0, 0.45, -0.2, 5)); g.children[g.children.length - 1].rotation.z = Math.PI / 2;
    const hay = K.M(lumpy(new THREE.SphereGeometry(0.55, 10, 6, 0, PI2, 0, Math.PI / 2), r, 0.06), PROP.hay, 'thatch', 0, 0.84, -0.35); hay.scale.set(1, 0.9, 1.3); g.add(hay);
    const sack = K.M(blobGeo(0.25, r, 0.1), P.cream, 'cloth', 0.25, 1.05, 0.5); sack.scale.set(1, 1.2, 0.8); g.add(sack, K.cyl(0.05, 0.08, 0.1, P.cream, 'cloth', 0.25, 1.38, 0.5, 6));
    return g;
  },
  // a stone well with a shingled roof, a crank, a rope and a bucket
  well(r) {
    const g = piv(); g.add(rep(K.cyl(0.8, 0.85, 0.75, P.stone, 'cobble', 0, 0.37, 0, 12), 4, 1), K.ring(0.78, 0.09, P.stoneD, 'stone', 0, 0.76, 0), K.cyl(0.66, 0.66, 0.05, PROP.water, 'water', 0, 0.6, 0, 12));
    for (const sx of [-1, 1]) g.add(K.rbox(0.13, 1.8, 0.13, P.wood, 'wood', sx * 0.72, 1.25, 0, 0.03));
    for (const sz of [-1, 1]) { const rf = rep(K.rbox(1.9, 0.07, 0.95, P.wood, 'roof', 0, 2.38, sz * 0.36, 0.02), 2, 1); rf.rotation.x = sz * 0.62; g.add(rf); }
    g.add(K.rbox(1.95, 0.1, 0.1, P.woodD, 'wood', 0, 2.67, 0, 0.02));
    const ax = K.cyl(0.07, 0.07, 1.6, P.woodD, 'wood', 0, 1.75, 0, 6); ax.rotation.z = Math.PI / 2; g.add(ax, seg(0.85, 1.75, 0, 0.85, 1.45, 0.25, 0.03, P.woodD, 'wood', 4), seg(0.85, 1.45, 0.25, 1.05, 1.45, 0.25, 0.03, P.woodD, 'wood', 4));
    g.add(seg(0, 1.72, 0.05, 0, 1.0, 0.05, 0.012, P.cream, 'cloth', 3), rep(K.cyl(0.13, 0.1, 0.22, P.wood, 'wood', 0, 0.9, 0.05, 8), 2, 1), K.ring(0.12, 0.012, P.steelD, 'metal', 0, 0.98, 0.05));
    return g;
  },
  bush(r) { const g = piv(), n = 2 + Math.floor(r() * 3); for (let i = 0; i < n; i++) { const s = 0.35 + r() * 0.35, b = K.M(blobGeo(s, r), r() < 0.5 ? P.leaf : P.leaf2, 'leaf', (r() - 0.5) * 0.9, s * 0.72, (r() - 0.5) * 0.9); b.scale.y = 0.85; g.add(b); } if (r() < 0.45) { const c = r() < 0.5 ? PROP.berry : PROP.flower[Math.floor(r() * 4)]; for (let i = 0; i < 6; i++) { const a = r() * PI2; g.add(K.ball(0.06, c, 'cloth', Math.sin(a) * 0.45, 0.4 + r() * 0.4, Math.cos(a) * 0.45, 5, 4)); } } return g; },
  flowers(r) {
    const g = piv(), c = PROP.flower[Math.floor(r() * 4)];
    for (let i = 0; i < 9; i++) {
      const x = (r() - 0.5) * 1.6, z = (r() - 0.5) * 1.6, h = 0.25 + r() * 0.12, cc = r() < 0.8 ? c : PROP.flower[Math.floor(r() * 4)];
      g.add(K.cyl(0.014, 0.014, h, P.leaf, 'leaf', x, h / 2, z, 3), K.ball(0.035, '#f3dd6f', 'cloth', x, h + 0.02, z, 4, 3));
      for (let p = 0; p < 5; p++) { const a = p / 5 * PI2, pe = K.ball(0.05, cc, 'cloth', x + Math.sin(a) * 0.055, h + 0.01, z + Math.cos(a) * 0.055, 4, 3); pe.scale.y = 0.4; g.add(pe); }
      if (r() < 0.5) { const lf = K.ball(0.07, P.leaf2, 'leaf', x + 0.05, 0.08, z, 4, 3); lf.scale.set(1, 0.3, 0.5); g.add(lf); }
    }
    return g;
  },
  mushrooms(r) { const g = piv(); for (let i = 0; i < 3 + Math.floor(r() * 3); i++) { const s = 0.5 + r() * 0.7, x = (r() - 0.5) * 0.9, z = (r() - 0.5) * 0.9; g.add(K.cyl(0.06 * s, 0.09 * s, 0.35 * s, P.cream, 'cloth', x, 0.17 * s, z, 6)); const cp = K.M(new THREE.SphereGeometry(0.2 * s, 8, 4, 0, PI2, 0, Math.PI / 2), PROP.cap, 'cloth', x, 0.33 * s, z); g.add(cp); for (let j = 0; j < 4; j++) { const a = r() * PI2, e = 0.35 + r() * 0.8; g.add(K.ball(0.028 * s, P.cream, 'cloth', x + Math.sin(a) * Math.sin(e) * 0.19 * s, 0.33 * s + Math.cos(e) * 0.19 * s, z + Math.cos(a) * Math.sin(e) * 0.19 * s, 4, 3)); } } return g; },
  // a pond with a sandy shore, rocks, reeds with cattails, and lily pads with flowers
  pond(r) {
    const g = piv(), s = 2.2 + r() * 1.4, w = K.cyl(s, s, 0.04, PROP.water, 'water', 0, 0.035, 0, 20); w.scale.z = 0.7; const sh = K.cyl(s + 0.45, s + 0.55, 0.03, PROP.sand, 'dirt', 0, 0.02, 0, 20); sh.scale.z = 0.72; g.add(sh, w);
    for (let i = 0; i < 16; i++) { const a = i / 16 * PI2 + r() * 0.2; g.add(K.M(rockGeo(0.16 + r() * 0.16, r, 0.28, 0), r() < 0.5 ? P.rock : P.stoneD, 'stone', Math.cos(a) * (s + 0.2), 0.08, Math.sin(a) * (s + 0.2) * 0.72)); }
    for (let c = 0; c < 3; c++) { const a = r() * PI2, cx = Math.cos(a) * s * 0.85, cz = Math.sin(a) * s * 0.6; for (let i = 0; i < 6; i++) { const x = cx + (r() - 0.5) * 0.6, z = cz + (r() - 0.5) * 0.5, h = 0.9 + r() * 0.6; g.add(K.cone(0.04, h, i % 2 ? P.leaf : P.leaf2, 'leaf', x, h / 2, z, 4)); if (i % 2 === 0) g.add(K.cyl(0.05, 0.05, 0.2, P.leatherD, 'wood', x, h * 0.8, z, 5)); } }
    for (let i = 0; i < 4; i++) { const x = (r() - 0.5) * s, z = (r() - 0.5) * s * 0.8; g.add(K.M(new THREE.CylinderGeometry(0.28, 0.28, 0.02, 10, 1, false, 0.3, PI2 - 0.6), P.leaf2, 'leaf', x, 0.065, z)); if (r() < 0.5) g.add(K.ball(0.07, PROP.flower[2], 'cloth', x + 0.05, 0.1, z, 5, 4)); }
    return g;
  },
  battlefield(r) { // what is left of an older fight: a sword in the ground, a dropped shield, a broken spear, a helmet, bones
    const g = piv(); const sw = piv(0, 0.7, 0); sw.rotation.set((r() - 0.5) * 0.4, r() * 3, (r() - 0.5) * 0.4); sw.add(K.rbox(0.12, 1.1, 0.04, P.steel, 'metal', 0, -0.1, 0, 0.02), K.rbox(0.42, 0.08, 0.08, P.gold, 'metal', 0, 0.48, 0, 0.02), K.cyl(0.04, 0.04, 0.25, P.leather, 'wood', 0, 0.62, 0, 5), K.ball(0.05, P.gold, 'metal', 0, 0.76, 0, 5, 4)); g.add(sw);
    const sc = PROP.flag[Math.floor(r() * 3)], sh = piv(0.75, 0.06, 0.3); sh.rotation.set(0.15, 0, 0.1); sh.add(K.cyl(0.42, 0.42, 0.06, sc, 'wood', 0, 0, 0, 12), K.ring(0.42, 0.035, P.steelD, 'metal', 0, 0, 0), K.ball(0.1, P.steel, 'metal', 0, 0.03, 0, 6, 4)); g.add(sh);
    g.add(seg(-0.9, 0.05, -0.4, -0.2, 0.05, -0.65, 0.03, P.wood, 'wood', 4), seg(-0.1, 0.05, -0.68, 0.4, 0.05, -0.85, 0.03, P.wood, 'wood', 4), K.cone(0.06, 0.25, P.steel, 'metal', 0.55, 0.05, -0.9, 4));
    g.children[g.children.length - 1].rotation.z = -Math.PI / 2;
    const hm = K.M(new THREE.SphereGeometry(0.2, 8, 5, 0, PI2, 0, Math.PI / 2), P.steelD, 'metal', -0.55, 0.02, 0.55); hm.rotation.set(0.5, 0, 0.6); g.add(hm);
    for (let i = 0; i < 4; i++) { const b = K.cap(0.035, 0.3, PROP.bone, 'cloth', (r() - 0.5) * 1.4, 0.05, (r() - 0.5) * 1.2, 4); b.rotation.set(Math.PI / 2, r() * 3, 0); g.add(b); }
    g.add(K.ball(0.13, PROP.bone, 'cloth', -0.5, 0.1, 0.4, 7, 5), K.ball(0.03, P.ink, 'wood', -0.46, 0.13, 0.52, 4, 3), K.ball(0.03, P.ink, 'wood', -0.54, 0.13, 0.52, 4, 3));
    return g;
  },
  stump(r) {
    const g = piv(); g.add(rep(K.cyl(0.35, 0.45, 0.5, P.bark, 'bark', 0, 0.25, 0, 9), 2, 1), K.cyl(0.34, 0.34, 0.03, P.wood, 'rings', 0, 0.51, 0, 9));
    for (let i = 0; i < 3; i++) { const rt = K.cone(0.12, 0.6, P.bark, 'bark', 0, 0.08, 0, 5); const a = i / 3 * PI2 + r(); rt.position.set(Math.sin(a) * 0.4, 0.08, Math.cos(a) * 0.4); rt.rotation.set(Math.cos(a) * 1.3, 0, -Math.sin(a) * 1.3); g.add(rt); }
    if (r() < 0.5) { const ax = piv(0.05, 0.53, 0); ax.rotation.z = 0.5; ax.add(K.cyl(0.03, 0.03, 0.8, P.wood, 'wood', 0, 0.4, 0, 5), K.rbox(0.28, 0.16, 0.04, P.steel, 'metal', 0.1, 0.05, 0, 0.01)); g.add(ax); }
    else g.add(K.cyl(0.03, 0.04, 0.12, P.cream, 'cloth', 0.36, 0.06, 0.2, 5), K.M(new THREE.SphereGeometry(0.08, 6, 3, 0, PI2, 0, Math.PI / 2), PROP.cap, 'cloth', 0.36, 0.12, 0.2));
    return g;
  },
  // a pine: drooping tiers of needles, each turned a little
  pine(r) {
    const g = piv(), s = 0.9 + r() * 0.6; g.add(rep(K.cyl(0.11, 0.18, 1.0, P.bark, 'bark', 0, 0.5, 0, 6), 1, 1));
    for (let i = 0; i < 4; i++) { const c = K.cone(1.05 - i * 0.22, 1.0, i % 2 ? P.leaf2 : P.leaf, 'leaf', (r() - 0.5) * 0.08, 1.0 + i * 0.55, (r() - 0.5) * 0.08, 9); c.rotation.set((r() - 0.5) * 0.12, r() * 6, (r() - 0.5) * 0.12); g.add(c); }
    g.add(K.cone(0.22, 0.5, P.leaf2, 'leaf', 0, 3.05, 0, 6)); g.scale.setScalar(s); return g;
  },
  // a broad tree: a trunk with two branches under a crown of soft leaf clumps, lighter on top
  round(r) {
    const g = piv(), s = 0.8 + r() * 0.5; g.add(rep(K.cyl(0.14, 0.22, 1.6, P.bark, 'bark', 0, 0.8, 0, 7), 1, 1.5));
    for (const sx of [-1, 1]) g.add(seg(0, 1.2, 0, sx * 0.5, 1.75, (r() - 0.5) * 0.4, 0.06, P.bark, 'bark', 4));
    const n = 5 + Math.floor(r() * 3);
    for (let i = 0; i < n; i++) { const a = i / n * PI2 + r(), d = i ? 0.45 + r() * 0.2 : 0, y = i ? 1.85 + r() * 0.4 : 2.4, sz = i ? 0.5 + r() * 0.25 : 0.75; g.add(K.M(blobGeo(sz, r), y > 2.1 ? P.leaf2 : r() < 0.5 ? P.leaf : PROP.leafD, 'leaf', Math.sin(a) * d, y, Math.cos(a) * d)); }
    g.scale.setScalar(s); return g;
  },
  // a birch: a slim pale trunk with dark marks and a tall, light crown
  birch(r) {
    const g = piv(), s = 0.85 + r() * 0.45; g.add(rep(K.cyl(0.1, 0.15, 2.0, PROP.birch, 'bark', 0, 1.0, 0, 6), 1, 2));
    for (let i = 0; i < 3; i++) { const b = K.M(blobGeo(0.5 - i * 0.08, r), i === 2 ? '#a7cc5c' : '#8fbf4f', 'leaf', (r() - 0.5) * 0.2, 2.0 + i * 0.55, (r() - 0.5) * 0.2); b.scale.y = 1.35; g.add(b); }
    g.scale.setScalar(s); return g;
  },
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

  // units: one instanced mesh per body part, see units3d.js
  const units3d = createUnits(scene); let lod = 1; // 0 full models, 1 light models
  // the Blender unit models (unit-models.js), loaded on their own after the lane is up: until a unit's model has
  // arrived, and for any unit whose model fails or on a device that can't draw them, units3d draws it as before
  let models = null;
  import('./unit-models.js').then(M => { models = M.createUnitModels(scene, renderer); }).catch(e => console.warn('unit models did not load; using the drawn-in-code units', e));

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
  const flameMats = [new THREE.MeshBasicMaterial({ color: '#ff9a3c' }), new THREE.MeshBasicMaterial({ color: '#ffe07a' })];
  const flameGeo = new THREE.ConeGeometry(0.28, 0.9, 6);
  const lambert = (hex, k, rep) => { if (k === 'glow') return new THREE.MeshBasicMaterial({ color: hex }); const m = enhance(new THREE.MeshLambertMaterial(rep ? { map: tileTex(hex, k, rep[0], rep[1]) } : { map: staticTex(hex, k) }), { aoMin: 0.6, aoH: 1.3, rim: 0 }); m.userData.hex = hex; return m; };
  const texCache = new Map();
  function staticTex(hex, k) { const key = hex + k; if (!texCache.has(key)) { const c = document.createElement('canvas'); c.width = c.height = 128; paint(c.getContext('2d'), 128, hex, k); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 4; texCache.set(key, t); } return texCache.get(key); }
  const smats = new Map(); const smat = (hex, k) => { const key = hex + k; if (!smats.has(key)) smats.set(key, lambert(hex, k)); return smats.get(key); };
  const plane = (w, d, m, y) => { const p = new THREE.Mesh(new THREE.PlaneGeometry(w, d), m); p.rotation.x = -Math.PI / 2; p.position.y = y; return p; };
  // co-op battles have a wider lane (st.laneHalf): render() stretches the road, refits the camera and lays the scenery out again
  const laneLen = TOWER_X[1] - TOWER_X[0] + 6, laneW0 = 2 * (LANE_HALF * SZ) + 1.2; let laneW = laneW0, laneHalf = LANE_HALF, dirt = null;
  scene.add(plane(260, 200, lambert(P.grass, 'grass', [48, 36]), 0));
  // the dirt road, with a ragged edge where the grass grows over it, and a cobbled yard around each tower
  {
    const sh = new THREE.Shape(), rr = rng(99), hl = laneLen / 2, hw = laneW / 2, n = Math.ceil(laneLen / 0.9), pts = [];
    for (let i = 0; i <= n; i++) pts.push([-hl + i * laneLen / n, hw + (rr() - 0.6) * 0.6]);
    for (let i = n; i >= 0; i--) pts.push([-hl + i * laneLen / n, -hw - (rr() - 0.6) * 0.6]);
    sh.moveTo(pts[0][0], pts[0][1]); for (const q of pts.slice(1)) sh.lineTo(q[0], q[1]);
    const lg = new THREE.ShapeGeometry(sh), uv = lg.attributes.uv; for (let i = 0; i < uv.count; i++) uv.setXY(i, uv.getX(i) / 3.4, uv.getY(i) / 8.7);
    lg.rotateX(-Math.PI / 2); const lm = new THREE.Mesh(lg, lambert(P.dirt, 'dirt', [1, 1])); lm.position.y = 0.01; scene.add(lm); dirt = lm;
    const yard = lambert('#b9aa8f', 'cobble', [1, 1]);
    for (const x of TOWER_X) { const yg = new THREE.CircleGeometry(3.3, 24), yu = yg.attributes.uv; for (let i = 0; i < yu.count; i++) yu.setXY(i, yu.getX(i) * 4.5, yu.getY(i) * 4.5); const y = new THREE.Mesh(yg, yard); y.rotation.x = -Math.PI / 2; y.position.set(x, 0.018, 0); scene.add(y); }
  }
  // the towers; each keeps its life from the last frame, to shake when hit and show damage when low
  const towers = [], towerFlames = [];
  TEAMS.forEach((T, i) => {
    const g = tower(T, rng(17 + i * 31)); g.scale.setScalar(0.8); g.rotation.y = i === 0 ? Math.PI / 2 : -Math.PI / 2; g.position.set(TOWER_X[i], 0, 0);
    g.updateMatrixWorld(true);
    g.traverse(o => { if (o.userData.torch) { const f = piv(); o.getWorldPosition(f.position); for (let j = 0; j < 2; j++) { const c = new THREE.Mesh(flameGeo, flameMats[j]); c.scale.setScalar(j ? 0.32 : 0.45); c.position.y = 0.1; f.add(c); } scene.add(f); towerFlames.push(f); } });
    const b = bakeStatic(g, smat); scene.add(b);
    const sh = new THREE.Mesh(shadowGeo, shadowMat); sh.scale.setScalar(5); sh.position.set(TOWER_X[i], 0.03, 0); sh.renderOrder = 1; scene.add(sh);
    const rb = rubble(rng(5 + i)); rb.position.set(TOWER_X[i], 0, 0); const rbb = bakeStatic(rb, smat); rbb.visible = false; scene.add(rbb);
    const CY = 9.75 * 0.8;
    const crystal = new THREE.Mesh(new THREE.OctahedronGeometry(0.34), new THREE.MeshBasicMaterial({ color: T.glow })); crystal.scale.y = 1.55; crystal.position.set(TOWER_X[i], CY, 0); scene.add(crystal);
    const halo = new THREE.Mesh(new THREE.IcosahedronGeometry(0.7, 1), new THREE.MeshBasicMaterial({ color: T.glow, transparent: true, opacity: 0.28, blending: THREE.AdditiveBlending, depthWrite: false })); crystal.add(halo); halo.scale.set(1, 1 / 1.55, 1);
    towers.push({ body: b, rubble: rbb, crystal, halo, top: new THREE.Vector3(TOWER_X[i], CY, 0), hp: -1, show: 1, chip: 1, shake: 0, smokeT: 0, T });
  });
  // your base: the build board (screens3d.js basePiece), set behind your tower on the same field (Evan: "One battlefield",
  // 2026-12-18). The enemy's base stays hidden, so its camp stays.
  const BASE_S = 1.1; let base = null, baseBox = null; const baseHold = piv(); baseHold.scale.setScalar(BASE_S); scene.add(baseHold);
  function setBase(piece) {
    if (base === piece) return;
    if (base) baseHold.remove(base.g);
    base = piece || null; baseBox = null;
    if (base) {
      const hw = (base.gw + 0.9) / 2 * BASE_S, hd = (base.gh + 0.9) / 2 * BASE_S;
      baseHold.position.set(TOWER_X[0] - 3.3 - 0.6 - hw, 0, 0); baseHold.add(base.g);
      const cx = baseHold.position.x, mx = cx + base.mine.x * BASE_S - 0.9, mz = base.mine.z * BASE_S;
      baseBox = { cx, x0: Math.min(cx - hw, mx), x1: cx + hw, z0: -hd, z1: Math.max(hd, mz + 1.2) };
    }
    scenerySeed = null; setFitPts(); if (W) fit();
  }
  // scenery, laid out again for every battle from the enemy's seed, so each fight has its own field
  let scenery = null, scenerySeed = null; const flames = [], smokers = [];
  const propShadows = new THREE.InstancedMesh(shadowGeo, shadowMat, 160); propShadows.frustumCulled = false; propShadows.renderOrder = 1; propShadows.count = 0; scene.add(propShadows);
  function buildScenery(seed) {
    if (scenery) { scene.remove(scenery); scenery.traverse(o => { if (o.isMesh && o.geometry !== flameGeo) o.geometry.dispose(); }); }
    flames.length = 0; smokers.length = 0;
    const r = rng(seed * 2654435761 >>> 0 || 7), sc = piv(), lights = piv(), used = [], half = laneW / 2;
    let ns = 0;
    const free = (x, z, rad) => used.every(([ux, uz, ur]) => (ux - x) ** 2 + (uz - z) ** 2 > (ur + rad) ** 2);
    const put = (o, x, z, rad, ry = r() * 6, shadow = 0) => {
      o.position.set(x, 0, z); o.rotation.y = ry; sc.add(o); used.push([x, z, rad]);
      if (shadow && ns < 160) { const m = new THREE.Matrix4().makeScale(shadow, 1, shadow); m.setPosition(x, 0.025, z); propShadows.setMatrixAt(ns++, m); }
      if (o.userData.flame) { const f = piv(x, 0.12, z); for (let i = 0; i < 3; i++) { const c = new THREE.Mesh(flameGeo, flameMats[i % 2]); c.position.set((i - 1) * 0.15, 0.35, (i % 2) * 0.1); c.scale.setScalar(i === 1 ? 1 : 0.7); f.add(c); } lights.add(f); flames.push(f); }
      if (o.userData.smoke) smokers.push({ x, y: 0.9, z, t: r() });
    };
    // tries random spots in a band beside the lane: side -1 is the far side, 1 the near side (toward the camera)
    const place = (o, rad, x0, x1, d0, d1, side, shadow) => { for (let t = 0; t < 40; t++) { const x = lerp(x0, x1, r()), sd = side || (r() < 0.5 ? -1 : 1), z = sd * (half + lerp(d0, d1, r())); if (free(x, z, rad)) { put(o, x, z, rad, undefined, shadow); return true; } } return false; };
    const span = laneLen / 2 + 6;
    // each side's camp behind its tower: tents in the team colour, a campfire, crates, barrels and banners
    if (baseBox) { const bw = baseBox.x1 - baseBox.x0, bd = baseBox.z1 - baseBox.z0; for (let x = baseBox.x0; x <= baseBox.x1 + 0.1; x += bw / 3) for (let z = baseBox.z0; z <= baseBox.z1 + 0.1; z += bd / 3) used.push([x, z, Math.max(bw, bd) / 3 + 0.8]); }
    TEAMS.forEach((T, i) => {
      const sx = i === 0 ? -1 : 1, bx = TOWER_X[i];
      for (const sz of [-1, 1]) { const b = SCN.banner(r, T.main); put(b, bx - sx * 2.5, sz * (half + 0.7), 0.5, sz < 0 ? 0 : Math.PI); }
      if (i === 0 && baseBox) return; // your base stands where your camp was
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
    for (let i = 0; i < 60; i++) { const tr = r() < 0.5 ? SCN.pine(r) : r() < 0.6 ? SCN.round(r) : SCN.birch(r); const near = r() < 0.35; place(tr, 1.3, -span - 6, span + 6, near ? 9 : 4, near ? 20 : 18, near ? 1 : -1, 1.8); }
    for (let i = 0; i < 8; i++) place(SCN.boulder(r), 1.3, -span, span, 5, 15, 0, 1.6);
    propShadows.count = ns; propShadows.instanceMatrix.needsUpdate = true;
    scenery = bakeStatic(sc, smat); scenery.add(lights); scene.add(scenery);
  }
  buildScenery(1);

  // ---------- effects: sparks and glows, smoke and dust, lightning, the towers' shots and the casters' spells ----------
  // particles move on the battle's clock (they pause and speed up with it); campfire and tower smoke on the real clock
  function partMesh(geo, cap, additive) {
    const mat = new THREE.MeshBasicMaterial({ transparent: true, depthWrite: false, blending: additive ? THREE.AdditiveBlending : THREE.NormalBlending });
    mat.onBeforeCompile = sh => {
      sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nattribute float aA;\nvarying float vA;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvA=aA;');
      sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nvarying float vA;').replace('#include <opaque_fragment>', 'diffuseColor.a*=vA;\n#include <opaque_fragment>');
    };
    mat.customProgramCacheKey = () => 'part' + (additive ? 1 : 0);
    const m = new THREE.InstancedMesh(geo, mat, cap); m.instanceColor = new THREE.InstancedBufferAttribute(new Float32Array(cap * 3), 3);
    const aA = new THREE.InstancedBufferAttribute(new Float32Array(cap), 1); geo.setAttribute('aA', aA);
    m.frustumCulled = false; m.renderOrder = 3; m.count = 0; scene.add(m);
    return { m, aA, cap, list: [], now: [] };
  }
  const GLOW = partMesh(new THREE.IcosahedronGeometry(1, 1), 700, true);
  const PUFF = partMesh(new THREE.IcosahedronGeometry(1, 1), 360, false);
  const BEAM = partMesh(new THREE.BoxGeometry(1, 1, 1), 160, true);
  const _col = new THREE.Color(), _q = new THREE.Quaternion(), _s3 = new THREE.Vector3(), _p3 = new THREE.Vector3(), _d3 = new THREE.Vector3();
  // p: x y z, velocity, life, size from s0 to s1, colour, alpha, gravity, drag
  function emit(sys, p) { if (sys.list.length >= sys.cap) sys.list.shift(); p.age = 0; sys.list.push(p); }
  function sparks(x, y, z, col, n, spd, life, size, grav = -6, up = 0.5) { for (let i = 0; i < n; i++) { const a = Math.random() * PI2, e = Math.random() * Math.PI - Math.PI / 2, v = spd * (0.4 + Math.random() * 0.8); emit(GLOW, { x, y, z, vx: Math.cos(a) * Math.cos(e) * v, vy: Math.abs(Math.sin(e)) * v * up + v * 0.3, vz: Math.sin(a) * Math.cos(e) * v, life: life * (0.6 + Math.random() * 0.6), s0: size, s1: size * 0.2, c: col, a0: 1, g: grav, drag: 2 }); } }
  function flash(x, y, z, col, size, life) { const dim = window.GameAccess && window.GameAccess.calm; // Calm effects: softer flashes
    emit(GLOW, { x, y, z, vx: 0, vy: 0, vz: 0, life, s0: size * 0.4, s1: dim ? size * 0.6 : size, c: col, a0: dim ? 0.35 : 0.9, g: 0, drag: 0 }); }
  function puffs(x, y, z, col, n, size, life, spread = 0.4, rise = 0.8, a0 = 0.55) { for (let i = 0; i < n; i++) { const a = Math.random() * PI2; emit(PUFF, { x: x + Math.cos(a) * spread * Math.random(), y, z: z + Math.sin(a) * spread * Math.random(), vx: Math.cos(a) * spread * 1.5, vy: rise * (0.6 + Math.random() * 0.8), vz: Math.sin(a) * spread * 1.5, life: life * (0.7 + Math.random() * 0.6), s0: size * 0.5, s1: size * (1.2 + Math.random() * 0.5), c: col, a0, g: 0, drag: 1.5 }); } }
  function stepParts(sys, sdt, rdt) {
    let n = 0; const L = sys.list;
    for (let i = 0; i < L.length; i++) {
      const p = L[i], dt = p.real ? rdt : sdt; p.age += dt; if (p.age >= p.life) continue;
      const k = p.age / p.life, dr = Math.max(0, 1 - p.drag * dt);
      p.vx *= dr; p.vz *= dr; p.vy = p.vy * dr + p.g * dt; p.x += p.vx * dt; p.y = Math.max(0.05, p.y + p.vy * dt); p.z += p.vz * dt;
      L[n++] = p;
    }
    L.length = n;
  }
  // glows drawn for this frame only (the flying shots themselves)
  function now(sys, x, y, z, s, c, a) { sys.now.push({ x, y, z, s0: s, s1: s, c, a0: a, age: 0, life: 1, now: true }); }
  function drawParts(sys) {
    const L = sys.list.concat(sys.now), m = sys.m; let n = 0; sys.now.length = 0;
    for (const p of L) {
      if (n >= sys.cap) break; const k = p.age / p.life, s = lerp(p.s0, p.s1, k);
      _tmp.makeScale(s, s, s); _tmp.setPosition(p.x, p.y, p.z); m.setMatrixAt(n, _tmp);
      _col.set(p.c); m.setColorAt(n, _col); sys.aA.array[n] = p.now ? p.a0 : p.a0 * (1 - k) * (1 - k * 0.3) * Math.min(1, p.age * 30 + 0.3); n++;
    }
    m.count = n; m.instanceMatrix.needsUpdate = true; m.instanceColor.needsUpdate = true; sys.aA.needsUpdate = true;
  }
  // lightning and beams: rebuilt every frame from the shots that are still alive
  let nBeam = 0;
  function beam(ax, ay, az, bx, by, bz, thick, col, a) {
    if (nBeam >= BEAM.cap) return;
    _d3.set(bx - ax, by - ay, bz - az); const L = _d3.length(); if (L < 1e-4) return;
    _q.setFromUnitVectors(UP, _d3.multiplyScalar(1 / L)); _s3.set(thick, L, thick); _p3.set((ax + bx) / 2, (ay + by) / 2, (az + bz) / 2);
    _tmp.compose(_p3, _q, _s3); BEAM.m.setMatrixAt(nBeam, _tmp); _col.set(col); BEAM.m.setColorAt(nBeam, _col); BEAM.aA.array[nBeam] = a; nBeam++;
  }
  // a jagged bolt from a to b; the kinks change a few times a second so it crackles
  function lightning(a, b, col, thick, alpha, seed) {
    const n = 6, pts = []; let s = seed;
    const rnd = () => { s = (s * 16807 + 11) % 2147483647; return s / 2147483647 - 0.5; };
    const L = a.distanceTo(b), j = Math.min(0.9, L * 0.09);
    for (let i = 0; i <= n; i++) { const k = i / n; const p = new THREE.Vector3().lerpVectors(a, b, k); if (i && i < n) p.add(new THREE.Vector3(rnd() * j * 2, rnd() * j * 2, rnd() * j * 2)); pts.push(p); }
    for (let i = 0; i < n; i++) { const p = pts[i], q = pts[i + 1]; beam(p.x, p.y, p.z, q.x, q.y, q.z, thick * 3, col, alpha * 0.25); beam(p.x, p.y, p.z, q.x, q.y, q.z, thick, '#ffffff', alpha); }
  }
  // flying shots that this file draws: the casters' spells (orbs) and the towers' crystal bolts; arrows and catapult
  // stones are drawn by units3d, so for those only the landing (dust and chips) comes from here
  const shots = [], seenFx = new WeakSet();
  const hexOf = c => '#' + c.getHexString();
  function shooterOf(f) { let best = null, bd = 9; const x = wx(f.a.pos), z = wz(f.a.lat); for (const r of recs.values()) { if (r.dying >= 0 || r.side !== f.s) continue; const d = (r.x - x) ** 2 + (r.z - z) ** 2; if (d < bd) { bd = d; best = r; } } return best; }
  function onFx(f) {
    if (f.k === 'shot') {
      const r = shooterOf(f), b = new THREE.Vector3(wx(f.b.pos), 1.0 * SCALE, wz(f.b.lat));
      if (r && (r.type === 'archer' || r.type === 'siege')) { shots.push({ to: b, t: 0, dur: r.type === 'siege' ? 0.5 : 0.22, kind: r.type, hidden: true }); return; }
      const u = r && r.u, col = (u && (ECOL[u.se] || FCOL[u.sf])) || TEAMS[f.s].glow;
      shots.push({ from: new THREE.Vector3(wx(f.a.pos), (f.fly ? 2.6 : 1.6) * SCALE, wz(f.a.lat)), to: b, t: 0, dur: 0.2, kind: 'orb', col, size: 0.28 });
    } else if (f.k === 'tshot') {
      const tw = towers[f.s]; shots.push({ from: tw.top.clone(), to: new THREE.Vector3(wx(f.b.pos), (f.fly ? 2.4 : 1.0) * SCALE, wz(f.b.lat)), t: 0, dur: 0.2, kind: 'orb', col: tw.T.glow, size: 0.4, tower: true });
      flash(tw.top.x, tw.top.y, tw.top.z, tw.T.glow, 1.6, 0.18);
    } else if (f.k === 'zap') {
      const x = wx(f.b.pos), z = wz(f.b.lat); sparks(x, 1, z, '#cfe8ff', 6, 4, 0.3, 0.09); flash(x, 1, z, '#9fd0ff', 0.9, 0.15);
    } else if (f.k === 'bolt') {
      const x = wx(f.pos), z = wz(f.lat); flash(x, 0.6, z, '#cfe8ff', 3.2, 0.3); sparks(x, 0.3, z, '#e6f3ff', 18, 7, 0.45, 0.11, -9, 1); puffs(x, 0.2, z, '#b9ad98', 6, 0.7, 0.8, 1.2, 0.6, 0.5);
    } else if (f.k === 'burst') {
      const x = wx(f.pos), z = wz(f.lat), fire = f.c === '#F28A3C';
      flash(x, 0.9, z, f.c, 1.8, 0.25); sparks(x, 0.6, z, f.c, fire ? 16 : 12, fire ? 5 : 3, fire ? 0.5 : 0.8, 0.1, fire ? -3 : 1.5, 1.4);
      if (fire) puffs(x, 0.5, z, '#5b4e4a', 4, 0.6, 0.9, 0.5, 1.2, 0.45);
    }
  }
  function landShot(s) {
    const b = s.to;
    if (s.kind === 'archer') { puffs(b.x, 0.3, b.z, '#c9b08a', 2, 0.25, 0.4, 0.2, 0.4, 0.5); sparks(b.x, b.y, b.z, '#fff1c8', 3, 2, 0.18, 0.05); }
    else if (s.kind === 'siege') { puffs(b.x, 0.3, b.z, '#b49d7c', 7, 0.6, 0.8, 0.9, 0.7, 0.6); sparks(b.x, 0.4, b.z, '#d8c7a6', 8, 4, 0.5, 0.08, -12, 1.2); }
    else { sparks(b.x, b.y, b.z, s.col, s.tower ? 10 : 7, s.tower ? 4 : 3, 0.35, s.tower ? 0.1 : 0.08); flash(b.x, b.y, b.z, s.col, s.tower ? 1.3 : 0.9, 0.16); }
  }
  function stepShots(dt) {
    let n = 0;
    for (const s of shots) {
      s.t += dt; const k = Math.min(1, s.t / s.dur);
      if (k >= 1) { landShot(s); continue; }
      if (!s.hidden) {
        _p3.lerpVectors(s.from, s.to, k); _p3.y += Math.sin(k * Math.PI) * (s.tower ? 0.6 : 0.4);
        now(GLOW, _p3.x, _p3.y, _p3.z, s.size, s.col, 1); now(GLOW, _p3.x, _p3.y, _p3.z, s.size * 0.4, '#fff6e0', 0.6);
        if (dt > 0) emit(GLOW, { x: _p3.x, y: _p3.y, z: _p3.z, vx: (Math.random() - 0.5), vy: (Math.random() - 0.2), vz: (Math.random() - 0.5), life: 0.25, s0: s.size * 0.5, s1: 0.02, c: s.col, a0: 0.8, g: 0, drag: 1 });
      }
      shots[n++] = s;
    }
    shots.length = n;
  }

  // ---------- camera: fits both towers and the lane, the lane running from the bottom left up to the top right ----------
  const cam = new THREE.PerspectiveCamera(32, 1, 0.5, 400);
  const _snd = new THREE.Vector3(), _snd2 = new THREE.Vector3();
  const fitPts = [], basePts = [];
  function setFitPts() {
    fitPts.length = 0;
    for (const x of [TOWER_X[0] - 1.4, TOWER_X[1] + 1.4]) for (const z of [-laneW / 2, laneW / 2]) fitPts.push(new THREE.Vector3(x, 0, z));
    for (const x of TOWER_X) fitPts.push(new THREE.Vector3(x, 6.2, 0));
    // the build view: your whole base and its gold mine, as big as they fit (tiles big enough to tap on a phone), your tower's foot behind
    basePts.length = 0;
    if (baseBox) {
      for (const x of [baseBox.x0, baseBox.x1]) for (const z of [baseBox.z0, baseBox.z1]) basePts.push(new THREE.Vector3(x, 0.6, z));
      basePts.push(new THREE.Vector3(baseBox.x0 + 0.6, 2.0, baseBox.z1 - 0.6), new THREE.Vector3(TOWER_X[0] + 1, 0, 0));
    }
  }
  setFitPts();
  const _v = new THREE.Vector3(), _r = new THREE.Vector3(), _u = new THREE.Vector3();
  const EL = 50 * Math.PI / 180;
  function place(az, d, tgt) {
    cam.position.set(tgt.x - Math.cos(EL) * Math.cos(az) * d, tgt.y + Math.sin(EL) * d, tgt.z + Math.cos(EL) * Math.sin(az) * d);
    cam.lookAt(tgt); cam.updateMatrixWorld(true); cam.updateProjectionMatrix();
  }
  function fitAz(az, margin, pts = fitPts) {
    const tgt = new THREE.Vector3(0, 0.6, 0); let d = 60;
    if (pts !== fitPts) { for (const p of pts) tgt.add(p); tgt.divideScalar(pts.length); }
    for (let it = 0; it < 12; it++) {
      place(az, d, tgt);
      let x0 = 9, x1 = -9, y0 = 9, y1 = -9;
      for (const p of pts) { _v.copy(p).project(cam); x0 = Math.min(x0, _v.x); x1 = Math.max(x1, _v.x); y0 = Math.min(y0, _v.y); y1 = Math.max(y1, _v.y); }
      const cx = (x0 + x1) / 2, cy = (y0 + y1) / 2, s = Math.max((x1 - x0) / 2 / margin[0], (y1 - y0) / 2 / margin[1]);
      const hh = d * Math.tan(cam.fov * Math.PI / 360), hw = hh * cam.aspect;
      _r.setFromMatrixColumn(cam.matrixWorld, 0); _u.setFromMatrixColumn(cam.matrixWorld, 1);
      tgt.addScaledVector(_r, cx * hw).addScaledVector(_u, cy * hh);
      d *= s;
    }
    return { az, d, tgt };
  }
  let W = 0, H = 0, fitted = null, fittedB = null, camK = 0, camGoal = 0;
  function fit() {
    // the banner sits at the top: keep the far tower clear of it
    const margin = [0.9, 0.84];
    let best = null;
    for (let a = 12; a <= 78; a += 6) { const f = fitAz(a * Math.PI / 180, margin); if (!best || f.d < best.d) best = f; }
    fitted = best; fittedB = null;
    if (basePts.length) for (let a = 12; a <= 84; a += 6) { const f = fitAz(a * Math.PI / 180, [0.96, 0.9], basePts); if (!fittedB || f.d < fittedB.d) fittedB = f; }
    placeCam();
  }
  // between the build view (camK 1) and the battle view (camK 0)
  const _tg = new THREE.Vector3();
  function placeCam() {
    if (!fitted) return;
    if (!fittedB) { place(fitted.az, fitted.d, fitted.tgt); return; }
    const k = ease(camK); _tg.lerpVectors(fitted.tgt, fittedB.tgt, k);
    place(lerp(fitted.az, fittedB.az, k), Math.exp(lerp(Math.log(fitted.d), Math.log(fittedB.d), k)), _tg);
  }

  // ---------- per-unit render records ----------
  const recs = new Map(); let lastSt = null, lastClock = 0, lastTs = 0, frameMs = 16, slowFor = 0, fastFor = 0, fpsShown = 0, fpsAcc = 0, fpsN = 0;
  const _tmp = new THREE.Matrix4(), _c = new THREE.Color(), ring = [];
  const sizeOf = (r, u) => BODY_SIZE[r.type] * lookSize(r.look) * SCALE * Math.pow(Math.max(0.8, u.rad || 0.8) / 0.8, 0.8);
  const simClock = st => st ? st.round * 1000 + st.t : 0;

  // a painted health bar: dark ink rim, a dark track, a cream strip for the damage just taken, and the fill
  // in the side's colour with a highlight; the towers' bars are bigger, with quarter marks and a gold rim
  const pill = (g, x, y, w, h) => { const rr = Math.min(h / 2, w / 2); g.beginPath(); g.moveTo(x + rr, y); g.arcTo(x + w, y, x + w, y + h, rr); g.arcTo(x + w, y + h, x, y + h, rr); g.arcTo(x, y + h, x, y, rr); g.arcTo(x, y, x + w, y, rr); g.closePath(); };
  const BARC = [['#b4efbf', '#6FD08C', '#2f7a46'], ['#ffe39a', '#E8B84A', '#a8601d']];
  function hpBar(g, cx, by, w, h, f, chip, side, big) {
    const x0 = Math.round(cx - w / 2), y0 = Math.round(by - h), o = big ? 2 : 1;
    g.fillStyle = 'rgba(35,28,38,.9)'; pill(g, x0 - o, y0 - o, w + 2 * o, h + 2 * o); g.fill();
    g.save(); pill(g, x0, y0, w, h); g.clip();
    g.fillStyle = '#4a3f4e'; g.fillRect(x0, y0, w, h);
    if (chip > f) { g.fillStyle = '#f1e6cf'; g.fillRect(x0, y0, w * chip, h); }
    if (f > 0) { const c = (window.GameAccess && window.GameAccess.palette.hpGrad || BARC)[side], gr = g.createLinearGradient(0, y0, 0, y0 + h); gr.addColorStop(0, c[0]); gr.addColorStop(0.45, c[1]); gr.addColorStop(1, c[2]); g.fillStyle = gr; g.fillRect(x0, y0, w * f, h); g.fillStyle = 'rgba(255,252,236,.5)'; g.fillRect(x0, y0 + Math.max(1, h * 0.15), w * f, Math.max(1, h * 0.2)); }
    if (big) { g.fillStyle = 'rgba(35,28,38,.5)'; for (let q = 1; q < 4; q++) g.fillRect(Math.round(x0 + w * q / 4), y0, 1, h); }
    g.restore();
    if (big) { g.strokeStyle = '#d9a441'; g.lineWidth = 1.25; pill(g, x0 - o - 0.5, y0 - o - 0.5, w + 2 * o + 1, h + 2 * o + 1); g.stroke(); }
  }
  let lost = false;
  canvas.addEventListener('webglcontextlost', e => { e.preventDefault(); lost = true; });
  function render(st, o) {
    const calm = !!(window.GameAccess && window.GameAccess.calm); // Calm effects: no pop-in overshoot or tower shake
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
    // the build view frames your base; the battle view the whole lane. The camera glides between them.
    camGoal = o.build && base ? 1 : 0;
    if (camK !== camGoal) { camK = calm || !realDt ? camGoal : camK + Math.sign(camGoal - camK) * Math.min(Math.abs(camGoal - camK), realDt / 0.9); placeCam(); }
    const lh = (st && st.laneHalf) || LANE_HALF;
    if (lh !== laneHalf) { laneHalf = lh; laneW = 2 * (lh * SZ) + 1.2; dirt.scale.z = laneW / laneW0; setFitPts(); if (W) fit(); scenerySeed = null; }
    if (st !== lastSt || scenerySeed == null) { recs.clear(); lastSt = st; GLOW.list.length = PUFF.list.length = shots.length = 0; towers.forEach(tw => { tw.hp = -1; }); lastClock = simClock(st); const sd = st && st.enemy ? (st.enemy.seed | 0) || 1 : 1; if (sd !== scenerySeed || !scenery) { scenerySeed = sd; buildScenery(sd); } }
    const clock = simClock(st), sdt = Math.max(0, Math.min(0.5, clock - lastClock)); lastClock = clock;
    const sfx = window.GameAudio; if (sfx && st) sfx.frame(clock); // battle sounds, see audio.js
    const t = ts / 1000;
    flames.forEach((f, i) => f.children.forEach((c, j) => { const k = 0.8 + 0.25 * Math.sin(t * (9 + j * 3) + i * 2 + j) + 0.1 * Math.sin(t * 23 + j); c.scale.set(k * (j === 1 ? 1 : 0.7), k * (j === 1 ? 1.1 : 0.8), k * (j === 1 ? 1 : 0.7)); c.rotation.y = t * 2 + j; }));
    towers.forEach((tw, i) => { tw.crystal.rotation.y = t * 1.3; tw.crystal.position.y = tw.top.y + Math.sin(t * 2 + i) * 0.1; tw.halo.material.opacity = 0.22 + 0.08 * Math.sin(t * 3 + i); });
    towerFlames.forEach((f, i) => f.children.forEach((c, j) => { const k = 0.85 + 0.2 * Math.sin(t * (11 + j * 4) + i * 3); c.scale.set((j ? 0.32 : 0.45) * k, (j ? 0.36 : 0.5) * k * 1.1, (j ? 0.32 : 0.45) * k); }));
    for (const sm of smokers) { sm.t -= realDt; if (sm.t <= 0) { sm.t = 0.3 + Math.random() * 0.2; emit(PUFF, { x: sm.x + (Math.random() - 0.5) * 0.2, y: sm.y, z: sm.z + (Math.random() - 0.5) * 0.2, vx: 0.25, vy: 0.9, vz: -0.1, life: 2.4, s0: 0.18, s1: 0.75, c: '#8d8580', a0: 0.32, g: 0.05, drag: 0.4, real: true }); } }

    if (base) base.frame(t);
    units3d.begin(); if (models) models.begin();
    let ns = 0; ring.length = 0;
    const drawn = [], units = st ? st.units : [];
    if (st) {
      // count per body to size the pools
      // one pool per unit look (each unit has its own model)
      const need = {};
      for (const u of units) { const k = lookFor(u); need[k] = (need[k] || 0) + 1; }
      for (const r of recs.values()) if (r.dying >= 0) need[r.look] = (need[r.look] || 0) + 1;
      for (const k in need) units3d.need(k, need[k]);
      if (models) models.prefetch(st);
      if (units.length + recs.size > SH_CAP) makeShadows(Math.ceil((units.length + recs.size) * 1.5 / 64) * 64);
      for (const r of recs.values()) r.seen = false;
      for (const u of units) {
        if (u.dead) continue;
        let r = recs.get(u.id);
        if (!r) { r = { id: u.id, type: bodyFor(u), look: lookFor(u), x: wx(u.pos), z: wz(u.lat), yaw: u.side === 0 ? Math.PI / 2 : -Math.PI / 2, age: 0, dying: -1, side: u.side, u, tgPos: new THREE.Vector3() }; newState(r, u); recs.set(u.id, r);
          if (base && u.side === 0 && u.src && (u.owner || 0) === (o.me || 0) && u.pos < 4) base.hop(u.src, t); } // the building that sent it out gives a hop
        r.seen = true; r.u = u;
        const nx = wx(u.pos), nz = wz(u.lat), mv = Math.hypot(nx - r.x, nz - r.z);
        r.x = nx; r.z = nz; r.age += sdt;
        // face the target when there is one, else down the lane; in reach means the next blow lands when the cooldown ends
        let want = u.side === 0 ? Math.PI / 2 : -Math.PI / 2, inRange = false;
        const tg = u.tg;
        if (tg && !tg.dead && tg.pos != null) {
          const dx = wx(tg.pos) - nx, dz = wz(tg.lat) - nz; if (dx * dx + dz * dz > 0.01) want = Math.atan2(dx, dz);
          inRange = Math.hypot(tg.pos - u.pos, tg.lat - u.lat) <= u.rng + 0.05;
          r.tgPos.set(wx(tg.pos), (tg.flying ? 2.4 : 1.1) * SCALE, wz(tg.lat));
        } else {
          const tp = u.side === 0 ? 100 : 0; inRange = Math.abs(tp - u.pos) <= u.rng + 0.05;
          const tw = TOWER_X[1 - u.side]; r.tgPos.set(tw - (u.side === 0 ? 1 : -1) * 1.2, 2.8, wz(u.lat) * 0.3);
        }
        let dy = want - r.yaw; while (dy > Math.PI) dy -= 2 * Math.PI; while (dy < -Math.PI) dy += 2 * Math.PI; r.yaw += dy * Math.min(1, sdt * 8 + (r.age < 0.05 ? 1 : 0));
        r.inR = inRange;
        step(r, u, sdt, mv, sizeOf(r, u), inRange);
        r.gl = !!(models && models.ready(r.look)); // drawn as its Blender model (a dying unit keeps how it was drawn)
        // the blow lands (or the arrow or stone leaves) on the frame its attack restarts: play its sound from where it stands
        if (sfx && r.atkT === 0 && sdt > 0) sfx.attack(r.type, u, _snd.set(r.x, 1.2 * SCALE, r.z).project(cam), _snd2.copy(r.tgPos).project(cam));
      }
      for (const r of recs.values()) { if (!r.seen) { if (r.dying < 0) r.dying = 0; r.dying += sdt; if (r.dying > DEATH[r.type]) recs.delete(r.id); } }
    } else recs.clear();

    // full models only on wide screens with a modest crowd; light ones on phones and in big fights
    const live = recs.size, wantLod = (w >= 700 && dprCap >= 1 && live <= (lod ? 70 : 90)) ? 0 : 1;
    if (wantLod !== lod) { lod = wantLod; units3d.setLod(lod); }
    if (models) models.setLod(lod);
    for (const r of recs.values()) {
      const u = r.u, dying = r.dying >= 0;
      // a new unit pops in with a small overshoot
      const pop = r.age < 0.3 && !calm ? Math.max(0.05, 1 + 2.2 * Math.pow(r.age / 0.3 - 1, 3) + 1.2 * Math.pow(r.age / 0.3 - 1, 2)) : 1, size = sizeOf(r, u) * pop;
      if (!(r.gl && models && models.add(r, u, pop, sdt))) units3d.add(r, u, size, dying ? sdt : 0, ring);
      // blob shadow under every unit (smaller under flyers), fading as the body sinks
      if (ns < SH_CAP) { const D = DEATH[r.type], ss = (r.type === 'brute' ? 1.9 : r.type === 'siege' ? 2.1 : r.type === 'flyer' ? 1.1 : 1.5) * size * (dying ? 1 - kf(r.dying, D - 0.8, D) : 1); _tmp.makeScale(ss, 1, ss); _tmp.setPosition(r.x, 0.035, r.z); shadows.setMatrixAt(ns++, _tmp); }
      if (dying) continue;
      const rr = (r.type === 'brute' ? 0.95 : r.type === 'siege' ? 1.05 : 0.75) * size / SCALE;
      if (o.cols && u.side === 0 && o.cols[u.owner >> 1]) ring.push([r.x, r.z, rr * 1.12, o.cols[u.owner >> 1]]); // co-op: the player colour ring
      if (u.shield > 0) ring.push([r.x, r.z, rr * 0.9, '#C9C2B0']);
      if (u.invT > 0) ring.push([r.x, r.z, rr * 1.05, '#F2E3A0']);
      if (u.id === o.sel) ring.push([r.x, r.z, rr * 1.25, '#D9A441']);
    }
    units3d.end(); if (models) models.end();
    // towers: a shake and dust when hit, rubble around the foot below half life, smoke (and embers) when low
    towers.forEach((tw, i) => {
      const sd = st && st.sides && st.sides[i], f = sd ? Math.max(0, sd.towerHp / sd.towerMaxHp) : 1;
      if (tw.hp >= 0 && f < tw.hp - 1e-6) { if (tw.shake < 0.12) { const a = Math.random() * PI2; puffs(TOWER_X[i] + Math.cos(a) * 1.4, 0.8 + Math.random() * 3, Math.sin(a) * 1.4, '#cbbca0', 2, 0.5, 0.6, 0.4, 0.5, 0.5); } tw.shake = 0.22; tw.chipT = 0.35; }
      if (tw.hp < 0 || f > tw.hp + 1e-6) tw.chip = f;
      tw.hp = f; tw.shake = Math.max(0, tw.shake - realDt);
      if (tw.chipT > 0) tw.chipT -= realDt; else tw.chip = Math.max(f, tw.chip - realDt * 0.5);
      const j = calm ? 0 : tw.shake * 0.3; // Calm effects: no tower shake tw.body.position.set((Math.random() - 0.5) * j, 0, (Math.random() - 0.5) * j);
      tw.rubble.visible = f < 0.5;
      if (f < 0.35 && f > 0) { tw.smokeT -= realDt; if (tw.smokeT <= 0) { tw.smokeT = f < 0.15 ? 0.1 : 0.2; emit(PUFF, { x: TOWER_X[i] + (Math.random() - 0.5) * 1.4, y: 4.4, z: (Math.random() - 0.5) * 1.4, vx: 0.3, vy: 1.3, vz: -0.1, life: 2.6, s0: 0.35, s1: 1.2, c: f < 0.15 ? '#3d3438' : '#6a5f5c', a0: 0.5, g: 0.05, drag: 0.4, real: true }); if (f < 0.15) emit(GLOW, { x: TOWER_X[i] + (Math.random() - 0.5) * 1.2, y: 4.6, z: (Math.random() - 0.5) * 1.2, vx: 0.2, vy: 1.6, vz: 0, life: 1.0, s0: 0.07, s1: 0.02, c: '#ffb04a', a0: 1, g: 0, drag: 0.3, real: true }); } }
    });
    // effects: start the new ones, move everything on, draw the lightning
    if (st) for (const f of st.fx) if (!seenFx.has(f)) { seenFx.add(f); onFx(f); }
    stepShots(sdt); stepParts(GLOW, sdt, realDt); stepParts(PUFF, sdt, realDt);
    nBeam = 0;
    if (st) for (const f of st.fx) {
      const al = Math.min(1, f.t * 8), sd = Math.floor(t * 14) * 7 + Math.round((f.pos || (f.b && f.b.pos) || 0) * 13);
      if (f.k === 'zap') lightning(_p3.set(wx(f.a.pos), 1.1, wz(f.a.lat)).clone(), new THREE.Vector3(wx(f.b.pos), 1.0, wz(f.b.lat)), '#9fd0ff', 0.05, al, sd + 1);
      else if (f.k === 'bolt') lightning(new THREE.Vector3(wx(f.pos) + 1.2, 16, wz(f.lat) - 0.8), new THREE.Vector3(wx(f.pos), 0.1, wz(f.lat)), '#a9d6ff', 0.12, al, sd + 3);
    }
    BEAM.m.count = nBeam; BEAM.m.instanceMatrix.needsUpdate = true; BEAM.m.instanceColor.needsUpdate = true; BEAM.aA.needsUpdate = true;
    drawParts(GLOW); drawParts(PUFF);
    shadows.count = ns; shadows.instanceMatrix.needsUpdate = true;
    if (st) for (const f of st.fx) if (f.k === 'burst') ring.push([wx(f.pos), wz(f.lat), 0.5 + (0.4 - f.t) * 6, f.c, Math.min(1, f.t * 6)]);
    if (ring.length > RG_CAP) makeRings(Math.ceil(ring.length * 1.5 / 32) * 32);
    ring.forEach((g, i) => { _tmp.makeScale(g[2], 1, g[2]); _tmp.setPosition(g[0], 0.05 + i * 0.0005, g[1]); rings.setMatrixAt(i, _tmp); _c.set(g[3]); if (g[4] != null) _c.multiplyScalar(g[4]); rings.setColorAt(i, _c); });
    rings.count = ring.length; rings.instanceMatrix.needsUpdate = true; if (rings.instanceColor) rings.instanceColor.needsUpdate = true;

    // dark outlines around each body part, only once units are big enough on screen for a rim to help
    { _v.set(0, 0, 0).project(cam); const ax = _v.x, ay = _v.y; _v.set(1, 0, 0).project(cam); const pu = Math.hypot((_v.x - ax) * w / 2, (_v.y - ay) * h / 2);
      units3d.setOutline(pu < 14 ? 0 : Math.min(1.6, 0.6 + (pu - 14) / 14) * dprCap, w * dprCap, h * dprCap); }
    renderer.render(scene, cam);

    // ---------- the overlay canvas: health bars, shots, banner ----------
    const g = o.ctx; g.clearRect(0, 0, w, h);
    const scr = (x, y, z) => { _v.set(x, y, z).project(cam); return [(_v.x + 1) / 2 * w, (1 - _v.y) / 2 * h]; };
    // how many screen pixels one world unit is near the middle of the lane: sets tap and bar sizes
    const pxu = Math.hypot(...scr(1, 0, 0).map((v, i) => v - scr(0, 0, 0)[i]));
    const k = Math.max(1, Math.min(1.8, pxu / 9));
    const bars = units.length <= 140;
    const AX = window.GameAccess, barK = AX ? AX.barScale : 1;
    for (const r of recs.values()) {
      if (r.dying >= 0) continue;
      const u = r.u, size = sizeOf(r, u), fr = Math.max(0, u.hp / u.maxHp);
      if (r.hpF == null || fr > r.hpF) { r.chip = fr; r.chipT = 0; } else if (fr < r.hpF) r.chipT = 0.3;
      r.hpF = fr; if (r.chipT > 0) r.chipT -= realDt; else r.chip = Math.max(fr, r.chip - realDt * 0.9);
      const mt = r.gl && models ? models.top(r.look) : 0;
      const top = mt ? mt + 0.15 : (r.type === 'flyer' ? 3.0 : r.type === 'brute' ? 2.5 : r.type === 'siege' ? 2.2 : 2.25) * size, mid = top * 0.55;
      const c = scr(r.x, mid, r.z); drawn.push({ id: u.id, x: c[0], y: c[1] });
      if (bars && (fr < 1 || r.chip > fr)) { const p = scr(r.x, top + 0.25, r.z); hpBar(g, p[0], p[1], 15 * k * barK, Math.max(3, Math.round(3.2 * Math.min(1.5, k) * barK)), fr, r.chip, u.side, false); }
    }
    if (st) {
      // each tower's life, over its crystal
      towers.forEach((tw, i) => { const p = scr(tw.top.x, tw.top.y + 1.25, tw.top.z), bw = 54 * k; if (p[0] < -40 || p[0] > w + 40 || p[1] > h + 40) return; hpBar(g, Math.min(w - bw / 2 - 6, Math.max(bw / 2 + 6, p[0])), Math.max(14, p[1]), bw, Math.round(6 * Math.min(1.4, k)), tw.hp < 0 ? 1 : tw.hp, tw.chip == null ? 1 : tw.chip, i, true); });
      const banner = st.phase === 'over' ? (st.winner === 0 ? 'Victory' : 'Defeat') : (st.phase === 'build' && st.units.length ? 'Paused' : '');
      if (banner) { const ts = AX ? AX.textScale : 1; g.font = Math.round(12 * ts) + 'px system-ui,sans-serif'; const bw = g.measureText(banner).width + 24, bh = Math.round(22 * ts); g.fillStyle = 'rgba(20,18,26,.85)'; g.fillRect(w / 2 - bw / 2, 6, bw, bh); g.fillStyle = st.phase === 'over' ? '#D9A441' : '#A9A294'; g.textAlign = 'center'; g.fillText(banner, w / 2, 6 + bh * 0.68); g.textAlign = 'start'; }
    }
    if (o.fps) { g.font = '11px system-ui,sans-serif'; g.fillStyle = 'rgba(20,18,26,.7)'; g.fillRect(w - 112, h - 20, 108, 16); g.fillStyle = '#EDE6D6'; g.textAlign = 'right'; g.fillText(fpsShown + ' fps · ' + Math.round(frameMs) + ' ms · ×' + dprCap.toFixed(2), w - 8, h - 8); g.textAlign = 'start'; }
    return { drawn, k };
  }
  function stats() { let calls = 0; scene.traverse(o => { if (o.isMesh && o.visible && (!o.isInstancedMesh || o.count > 0)) calls++; }); return { calls, recs: recs.size, frameMs, dpr: dprCap, az: fitted && fitted.az, dist: fitted && fitted.d, models: models && models.stats() }; }
  // your base's tiles and buildings: what is under a tap (screen pixels), and where each tile is on screen (for controllers)
  const ray = new THREE.Raycaster(), _ndc = new THREE.Vector2();
  function pick(cx, cy) {
    if (!base || camK < 0.5) return null;
    const r = canvas.getBoundingClientRect(); if (!r.width) return null;
    _ndc.set((cx - r.left) / r.width * 2 - 1, -(cy - r.top) / r.height * 2 + 1); ray.setFromCamera(_ndc, cam);
    for (const hit of ray.intersectObjects(base.picks, true)) {
      let p = null, hidden = false;
      for (let q = hit.object; q; q = q.parent) { if (!q.visible) hidden = true; if (p == null && q.userData.pick != null) p = q.userData.pick; }
      if (!hidden && p != null) return p;
    }
    return null;
  }
  function targets() {
    if (!base || camK < 0.5) return [];
    const r = canvas.getBoundingClientRect(), out = [], v = new THREE.Vector3();
    for (const gl of base.picks) {
      const p = gl.userData.pick; if (typeof p !== 'string' || p[0] !== 'c') continue;
      gl.getWorldPosition(v); v.project(cam); const sx = r.left + (v.x + 1) / 2 * r.width, sy = r.top + (1 - v.y) / 2 * r.height, s = 14;
      if (sx < r.left || sx > r.right || sy < r.top || sy > r.bottom) continue;
      out.push({ pick: p, rect: { left: sx - s, top: sy - s, right: sx + s, bottom: sy + s, width: 2 * s, height: 2 * s } });
    }
    return out;
  }
  return { canvas, render, stats, camera: cam, scene, setBase, pick, targets, project: (x, y, z) => { _v.set(x, y, z).project(cam); return [_v.x, _v.y]; } };
}

function webglOk() { try { const c = document.createElement('canvas'); return !!(c.getContext('webgl2') || c.getContext('webgl')); } catch (e) { return false; } }
window.Lane3D = { create: host => webglOk() ? create(host) : null, _internal: { ...U, TYPES, bodyFor, lookFor, wx, wz } };
window.dispatchEvent(new Event('lane3d-ready'));
