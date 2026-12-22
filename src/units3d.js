// Tug of War battle demo: the 3D unit bodies and their animation, used by lane3d.js.
// Six shared bodies by role: soldier, brute, archer, caster, flyer and siege (the catapult). Each body is cut into rigid
// parts (hips, thighs, shins, upper arms, forearms, weapon...) and each part is one instanced mesh for every unit of
// that body, so the whole army costs about 60 draw calls however many units there are.
// The main cloth takes the team colour and the trim the element colour. Surfaces are painted on a canvas atlas, with
// light and contact shading painted into the vertices, a thin dark outline, a rim light and a darker base near the ground.
// Animation reads the battle state and never changes it: walk strides follow how far a unit really moved, attacks wind
// up while the cooldown runs out so the blow lands when the battle deals the damage, hits make a unit flinch, and each
// body has its own death, with weapons and hats flying loose.
import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';

// ---------- palette ----------
export const P = {
  steel: '#bcc4cc', steelD: '#7d8792', gold: '#e8b24a', leather: '#83573a', leatherD: '#5b3b26', wood: '#a8733f', woodD: '#6a4428', skin: '#eab48c',
  ogre: '#8fae62', ogreD: '#62793f', stoneD: '#8f8372', dark: '#3a3340', ink: '#231c26', cream: '#f2e7cf', bat: '#4e416a', batD: '#342a47', rock: '#9b968d',
  hair: '#4a3226', rope: '#cdb27a',
};
export const TEAMS = [{ main: '#3d6fd6', trim: '#263f7d', glow: '#8fd0ff' }, { main: '#cc4538', trim: '#7c2a22', glow: '#ffb27a' }];
// the Team colours setting (access.js) can swap the cloth colours; TEAMS is changed in place so scenery built later follows
const access = () => window.GameAccess || null;
function syncTeams() { const a = access(); if (a) a.palette.cloth.forEach((c, i) => Object.assign(TEAMS[i], c)); }
syncTeams();
export const ECOL = { Fire: '#F28A3C', Frost: '#9FD8F5', Storm: '#D9C8FF', Earth: '#C9A66B', Shadow: '#B9A4E6', Light: '#F2E3A0' };
export const FCOL = { Humans: '#3F6FB5', Dwarves: '#A8742A', Elves: '#2E8B57', Orcs: '#8A4B2A', Undead: '#6B5B95', Demons: '#A12F3B', Beastkin: '#8A9430', Automata: '#2F8A8F' };
const NEUTRAL = '#e6e3df'; // painted under the team and element tints

// ---------- helpers ----------
function rng(seed) { return () => { seed |= 0; seed = seed + 0x6D2B79F5 | 0; let t = Math.imul(seed ^ seed >>> 15, 1 | seed); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
function hsl(hex) {
  const n = parseInt(hex.slice(1), 16), r = (n >> 16 & 255) / 255, g = (n >> 8 & 255) / 255, b = (n & 255) / 255, mx = Math.max(r, g, b), mn = Math.min(r, g, b), l = (mx + mn) / 2; let h = 0, s = 0;
  if (mx !== mn) { const d = mx - mn; s = l > 0.5 ? d / (2 - mx - mn) : d / (mx + mn); h = mx === r ? (g - b) / d + (g < b ? 6 : 0) : mx === g ? (b - r) / d + 2 : (r - g) / d + 4; h *= 60; }
  return [h, s * 100, l * 100];
}
const cl = v => Math.max(0, Math.min(100, v));
const clamp01 = x => Math.max(0, Math.min(1, x));
const ease = x => { x = clamp01(x); return x * x * (3 - 2 * x); };
const easeOut = x => { x = clamp01(x); return 1 - (1 - x) * (1 - x); };
const easeIn = x => { x = clamp01(x); return x * x; };
const backOut = x => { x = clamp01(x); const c = 2.2; return 1 + (c + 1) * Math.pow(x - 1, 3) + c * Math.pow(x - 1, 2); };
const kf = (x, a, b) => clamp01((x - a) / (b - a));
const lerp = (a, b, k) => a + (b - a) * k;
// a damped wobble that starts at 1 and settles to 0: follow-through and flinches
const wob = (t, f, d) => t < 0 ? 0 : Math.exp(-d * t) * Math.cos(f * t);
const piv = (x = 0, y = 0, z = 0) => { const g = new THREE.Group(); g.position.set(x, y, z); return g; };

// ---------- the unit painter: base colour, brush strokes and detail per surface kind ----------
// light and shade come mostly from the vertices (aShade), so the cells carry colour, strokes and small painted details
function paint(x, N, hex, k) {
  const r = rng(parseInt(hex.slice(1), 16) ^ (k.charCodeAt(0) * 7919 + k.length * 131));
  const [h, s, l] = hsl(hex);
  const col = (dh, ds, dl, a) => `hsla(${(h + dh).toFixed(1)},${cl(s + ds).toFixed(1)}%,${cl(l + dl).toFixed(1)}%,${a.toFixed(2)})`;
  const f = N / 128;
  x.fillStyle = col(0, 0, 0, 1); x.fillRect(0, 0, N, N); x.lineCap = 'round'; x.lineJoin = 'round';
  const strokes = (n, len, w, jit, ang, spread = 0.9, light = 1) => {
    for (let i = 0; i < n; i++) {
      const px = r() * N, py = r() * N, a = ang + (r() - 0.5) * spread, L = len * f * (0.5 + r()), ex = px + Math.cos(a) * L, ey = py + Math.sin(a) * L;
      x.strokeStyle = col((r() - 0.5) * jit, (r() - 0.5) * 14, (r() - 0.5) * 2 * jit * light, 0.18 + r() * 0.32); x.lineWidth = w * f * (0.5 + r()); x.beginPath(); x.moveTo(px, py);
      x.quadraticCurveTo((px + ex) / 2 + (r() - 0.5) * 10 * f, (py + ey) / 2 + (r() - 0.5) * 10 * f, ex, ey); x.stroke();
    }
  };
  const line = (x1, y1, x2, y2, c2, w) => { x.strokeStyle = c2; x.lineWidth = w * f; x.beginPath(); x.moveTo(x1 * f, y1 * f); x.lineTo(x2 * f, y2 * f); x.stroke(); };
  const dash = (y, c2, w, step = 9) => { x.strokeStyle = c2; x.lineWidth = w * f; for (let px = 3; px < 128; px += step) { x.beginPath(); x.moveTo(px * f, y * f); x.lineTo((px + step * 0.5) * f, (y + 1) * f); x.stroke(); } };
  const dot = (px, py, rad, c2) => { x.fillStyle = c2; x.beginPath(); x.arc(px * f, py * f, rad * f, 0, 7); x.fill(); };
  const ink = 'rgba(42,24,30,.55)', shine = 'rgba(255,248,226,.55)';
  if (k === 'cloth') {
    strokes(70, 30, 8, 12, Math.PI / 2, 0.5);
    for (let i = 0; i < 7; i++) { const px = r() * 128, w = 4 + r() * 6; line(px, 0, px + (r() - 0.5) * 16, 128, col(0, 4, -18, 0.4), w); line(px + w * 0.7, 0, px + w * 0.7 + (r() - 0.5) * 16, 128, col(0, -6, 14, 0.25), 2); }
    for (let y = 0; y < 128; y += 4) line(0, y, 128, y, col(0, 0, r() < 0.5 ? 5 : -5, 0.08), 1);
    line(0, 6, 128, 6, col(0, 0, -22, 0.5), 5); dash(12, col(0, -20, 26, 0.75), 1.6); line(0, 122, 128, 122, col(0, 0, -22, 0.5), 5); dash(116, col(0, -20, 26, 0.75), 1.6);
  } else if (k === 'leather') {
    strokes(80, 22, 6, 10, 0.3, 1.2);
    for (let i = 0; i < 9; i++) { const px = r() * 128, py = r() * 128; line(px, py, px + 10 + r() * 14, py + (r() - 0.5) * 6, col(0, 0, -18, 0.4), 1.6); }
    for (let i = 0; i < 6; i++) dot(r() * 128, r() * 128, 3 + r() * 4, col(0, -10, 12, 0.18));
    dash(9, col(30, -30, 34, 0.7), 1.8, 8); dash(119, col(30, -30, 34, 0.7), 1.8, 8);
  } else if (k === 'metal') {
    for (let y = 0; y < 128; y += 3) line(0, y, 128, y + (r() - 0.5) * 2, col(0, 0, (r() - 0.5) * 14, 0.25), 1.2);
    line(-10, 118, 118, -10, 'rgba(255,255,255,.6)', 12); line(28, 138, 138, 28, 'rgba(255,255,255,.32)', 5); line(-20, 70, 70, -20, 'rgba(255,255,255,.2)', 3);
    for (const [px, py] of [[12, 12], [116, 12], [12, 116], [116, 116]]) { dot(px, py, 5, 'rgba(40,30,40,.45)'); dot(px - 1, py - 1, 3.4, col(0, 0, 12, 1)); dot(px - 2, py - 2, 1.4, 'rgba(255,255,255,.8)'); }
    x.strokeStyle = 'rgba(30,20,30,.45)'; x.lineWidth = 9 * f; x.strokeRect(0, 0, N, N);
  } else if (k === 'wood') {
    strokes(60, 30, 6, 10, Math.PI / 2, 0.3);
    for (let i = 0; i < 12; i++) { const px = r() * N; x.strokeStyle = col(0, 0, -16, 0.5); x.lineWidth = 1.3 * f; x.beginPath(); x.moveTo(px, 0); for (let y = 0; y <= N; y += 8 * f) x.lineTo(px + Math.sin(y / f * 0.09 + i) * 3 * f, y); x.stroke(); }
    for (let i = 0; i < 2; i++) { const px = 20 + r() * 88, py = 20 + r() * 88; x.strokeStyle = col(0, 0, -22, 0.55); x.lineWidth = 2 * f; x.beginPath(); x.ellipse(px * f, py * f, 4 * f, 8 * f, 0, 0, 7); x.stroke(); dot(px, py, 2, col(0, 0, -26, 0.7)); }
    line(0, 0, 0, 128, ink, 4); line(128, 0, 128, 128, ink, 4);
  } else if (k === 'skin') {
    strokes(40, 26, 10, 6, 0.2, 2, 0.5);
    dot(64, 76, 34, col(-8, 10, -8, 0.22)); dot(40, 60, 10, col(-10, 16, 4, 0.18)); dot(88, 60, 10, col(-10, 16, 4, 0.18));
  } else if (k === 'ogre') {
    strokes(60, 22, 9, 10, 0.3, 2, 0.6);
    for (let i = 0; i < 18; i++) dot(r() * 128, r() * 128, 2 + r() * 5, col((r() - 0.5) * 20, 0, (r() - 0.6) * 22, 0.35));
    for (let i = 0; i < 6; i++) { const px = r() * 128, py = r() * 128; dot(px, py, 2.2, col(0, -10, -16, 0.55)); dot(px - 0.7, py - 0.7, 1, shine); }
  } else if (k === 'membrane') {
    strokes(50, 20, 8, 8, 0, 2);
    for (let i = 0; i < 6; i++) { x.strokeStyle = col(0, 0, -20, 0.55); x.lineWidth = 2 * f; x.beginPath(); x.moveTo(0, 0); x.quadraticCurveTo((20 + i * 18) * f, 30 * f, (i * 24) * f, 128 * f); x.stroke(); }
  } else if (k === 'stone') {
    strokes(70, 18, 7, 12, -0.4);
    for (let i = 0; i < 10; i++) dot(r() * 128, r() * 128, 2 + r() * 4, col(0, -10, (r() - 0.5) * 30, 0.5));
    line(10, 40, 60, 70, ink, 2); line(70, 20, 110, 60, ink, 1.6);
  } else if (k === 'hair') {
    for (let i = 0; i < 120; i++) { const px = r() * 128, py = r() * 128; line(px, py, px + (r() - 0.5) * 6, py + 14 + r() * 10, col(0, 0, (r() - 0.5) * 30, 0.5), 1.6); }
  } else if (k === 'glow') {
    const g = x.createRadialGradient(N * 0.4, N * 0.38, 0, N / 2, N / 2, N * 0.6); g.addColorStop(0, '#ffffff'); g.addColorStop(0.5, col(0, 0, 10, 1)); g.addColorStop(1, col(0, 10, -12, 1)); x.fillStyle = g; x.fillRect(0, 0, N, N);
  }
}

// ---------- one atlas for every unit surface, so a body part is one mesh with one material ----------
const CELL = 128, PAD = 8, AT_COLS = 12, AT = CELL * AT_COLS;
const cells = new Map();
function cellOf(hex, k) {
  const key = hex + '|' + k;
  if (!cells.has(key)) {
    // full: borrow a cell of the same surface kind rather than fail in the middle of a battle
    if (cells.size >= AT_COLS * AT_COLS) { for (const c of cells.values()) if (c.k === k) return c; return cells.values().next().value; }
    cells.set(key, { i: cells.size, hex, k });
  }
  return cells.get(key);
}
// the atlas is painted as bodies are baked: each new look adds its few new cells
function makeAtlas() {
  const c = document.createElement('canvas'); c.width = c.height = AT; const x = c.getContext('2d');
  const tmp = document.createElement('canvas'); tmp.width = tmp.height = CELL; const tx = tmp.getContext('2d');
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4;
  const done = new Set();
  function paintNew() {
    let n = 0;
    for (const cell of cells.values()) {
      if (done.has(cell.i)) continue; done.add(cell.i); n++;
      const cx = (cell.i % AT_COLS) * CELL, cy = Math.floor(cell.i / AT_COLS) * CELL;
      tx.clearRect(0, 0, CELL, CELL); paint(tx, CELL, cell.hex, cell.k);
      x.drawImage(tmp, cx, cy, CELL, CELL); // the border gets the same colours, so smaller mip levels don't bleed in a neighbour
      x.drawImage(tmp, cx + PAD, cy + PAD, CELL - 2 * PAD, CELL - 2 * PAD);
    }
    if (n) t.needsUpdate = true;
  }
  return { tex: t, paintNew, canvas: c };
}

// ---------- the unit material ----------
// aMask: 0 painted as is, 1 team colour, 2 element colour, 3 outline, 4 glowing element colour
// aShade: light and contact shade painted into each vertex
// per unit: iTeam, iElem, iFx (hit flash, frost, cloak, glow pulse)
function unitMaterial(map) {
  const m = new THREE.MeshLambertMaterial({ map });
  m.userData.uLinePx = { value: 0 }; m.userData.uRes = { value: new THREE.Vector2(1, 1) };
  m.onBeforeCompile = sh => {
    sh.uniforms.uLinePx = m.userData.uLinePx; sh.uniforms.uRes = m.userData.uRes;
    sh.vertexShader = sh.vertexShader
      .replace('#include <common>', '#include <common>\nuniform float uLinePx;\nuniform vec2 uRes;\nattribute float aMask;\nattribute float aShade;\nattribute vec3 iTeam;\nattribute vec3 iElem;\nattribute vec4 iFx;\nvarying float vMask;\nvarying float vShade;\nvarying vec3 vTeam;\nvarying vec3 vElem;\nvarying vec4 vFx;\nvarying float vAOy;')
      .replace('#include <project_vertex>', [
        '#include <project_vertex>',
        'vAOy=(modelMatrix*instanceMatrix*vec4(transformed,1.0)).y;',
        'vMask=aMask; vShade=aShade; vTeam=iTeam; vElem=iElem; vFx=iFx;',
        // outline shells: pushed out a fixed number of pixels on screen, or dropped when units are too small for it
        'if(aMask>2.5&&aMask<3.5){ if(uLinePx<0.05||iFx.z>0.5){gl_Position=vec4(0.0,0.0,-2.0,1.0);} else { vec2 d=(projectionMatrix*vec4(transformedNormal,0.0)).xy; d=d/max(1e-5,length(d)); gl_Position.xy+=d*uLinePx*2.0/uRes*gl_Position.w; gl_Position.z+=0.0004*gl_Position.w; } }',
      ].join('\n'));
    sh.fragmentShader = sh.fragmentShader
      .replace('#include <common>', '#include <common>\nvarying float vMask;\nvarying float vShade;\nvarying vec3 vTeam;\nvarying vec3 vElem;\nvarying vec4 vFx;\nvarying float vAOy;')
      .replace('#include <map_fragment>', '#include <map_fragment>\nif(vFx.z>0.5&&mod(floor(gl_FragCoord.x)+floor(gl_FragCoord.y),2.0)<1.0)discard;\nif(vMask>0.5&&vMask<2.5)diffuseColor.rgb*=(vMask<1.5?vTeam:vElem);\nvec3 painted=diffuseColor.rgb*vShade;\ndiffuseColor.rgb=painted;')
      .replace('#include <opaque_fragment>', [
        // half lit, half painted: the painted light keeps its look in the shade
        'outgoingLight=mix(outgoingLight,painted*1.08,0.38);',
        'outgoingLight*=mix(0.6,1.0,smoothstep(0.0,0.75,vAOy));',
        '{float fr=1.0-saturate(dot(normal,normalize(vViewPosition)));outgoingLight+=vec3(1.0,0.86,0.62)*pow(fr,2.6)*0.42;}',
        'if(vMask>3.5)outgoingLight=vElem*(1.15+0.9*vFx.w)+vec3(0.18+0.5*vFx.w);',
        'outgoingLight=mix(outgoingLight,vec3(0.62,0.86,1.0),vFx.y*0.55);outgoingLight=mix(outgoingLight,vec3(1.0),vFx.x*0.8);',
        'if(vMask>2.5&&vMask<3.5)outgoingLight=mix(vec3(0.11,0.07,0.09),vTeam*0.25,0.35)+vec3(vFx.x*0.6);',
        '#include <opaque_fragment>'].join('\n'));
  };
  m.customProgramCacheKey = () => 'tow-unit-3';
  return m;
}

// ---------- a modelling kit: every primitive remembers its paint (colour, surface kind) ----------
// colour 'T' is the team colour, 'E' the element colour, 'G' a glowing element colour, anything else a fixed colour
const dummy = new THREE.MeshBasicMaterial();
// DET 1 builds the full model; DET 0 a light one (fewer sides) for phones and crowded lanes
let DET = 1;
const K = {
  M(g, hex, k, x = 0, y = 0, z = 0, o = {}) { const m = new THREE.Mesh(g, dummy); m.position.set(x, y, z); m.userData.paint = [hex, k]; m.userData.noLine = !!o.noLine; return m; },
  box: (w, h, d, hex, k, x, y, z) => K.M(new THREE.BoxGeometry(w, h, d), hex, k, x, y, z),
  rbox: (w, h, d, hex, k, x, y, z, r = 0.07) => { const rr = Math.min(r, Math.min(w, h, d) / 2 - 0.004); return K.M(DET && rr > 0.03 ? new RoundedBoxGeometry(w, h, d, 1, rr) : new THREE.BoxGeometry(w, h, d), hex, k, x, y, z); },
  ball: (r, hex, k, x, y, z, ws = 10, hs = 7) => K.M(new THREE.SphereGeometry(r, DET ? ws : 7, DET ? hs : 5), hex, k, x, y, z),
  cap: (r, len, hex, k, x, y, z, seg = 8) => K.M(new THREE.CapsuleGeometry(r, len, DET ? 2 : 1, DET ? seg : 5), hex, k, x, y, z),
  cyl: (rt, rb, h, hex, k, x, y, z, seg = 10) => K.M(new THREE.CylinderGeometry(rt, rb, h, DET ? seg : Math.max(5, Math.ceil(seg * 0.5))), hex, k, x, y, z),
  cone: (r, h, hex, k, x, y, z, seg = 8) => K.M(new THREE.ConeGeometry(r, h, DET ? seg : Math.max(4, Math.ceil(seg * 0.6))), hex, k, x, y, z),
  ring: (r, t, hex, k, x, y, z) => { const m = K.M(new THREE.TorusGeometry(r, t, DET ? 6 : 4, DET ? 14 : 8), hex, k, x, y, z); m.rotation.x = Math.PI / 2; return m; },
};
const eyes = (par, y, z, sp = 0.11, s = 1) => { par.add(K.rbox(0.08 * s, 0.12 * s, 0.05, P.ink, 'wood', -sp, y, z, 0.02), K.rbox(0.08 * s, 0.12 * s, 0.05, P.ink, 'wood', sp, y, z, 0.02)); if (DET) par.add(K.ball(0.022 * s, '#ffffff', 'skin', -sp + 0.015, y + 0.03, z + 0.03, 5, 4), K.ball(0.022 * s, '#ffffff', 'skin', sp + 0.015, y + 0.03, z + 0.03, 5, 4)); };
function mitt(par, hex, k, y, sx, r = 0.2, z = 0.03) { const palm = K.ball(r, hex, k, 0, y, z); palm.scale.set(0.95, 0.85, 1.12); const th = K.cap(r * 0.32, r * 0.5, hex, k, -sx * r * 0.75, y + r * 0.15, z + r * 0.45, 6); th.rotation.set(0.6, 0, sx * 0.5); par.add(palm, th); }
const named = (o, n) => { o.name = n; return o; };

// ---------- extra colours for each unit's own look ----------
const C = {
  bone: '#e4dcc4', boneD: '#b3a88c', iron: '#767a80', ironD: '#4c5056', dsteel: '#4d5168', dsteelD: '#30334a', feather: '#2a2530',
  fur: '#a08a68', furD: '#6f5d45', dwarf: '#e2a27a', elf: '#f3d2b2', orc: '#7fa35a', orcD: '#5c7d3e', goblin: '#a3c25a',
  ghoul: '#8f9a83', ghoulD: '#66705c', demon: '#b8463b', demonD: '#7a2823', rime: '#86a6d4', rimeD: '#5a76a3', stone: '#8d8a84', stoneL: '#aaa69c',
  rust: '#9a5c34', ice: '#c4ecfa', wyv: '#5f8a4a', wyvD: '#3f5f34', ghost: '#3a3450', ghostD: '#26213a', bird: '#eef4f7', birdD: '#a9c0cf',
  beak: '#e2a43a', red: '#c63b2f', hairG: '#d8c07a', hairW: '#e8e2d6', hairR: '#a3462c', horn: '#ece1c7', hornD: '#3a2f2c',
};
const glowEyes = (par, y, z, sp = 0.11, s = 1) => par.add(K.ball(0.06 * s, 'G', 'glow', -sp, y, z, 6, 5), K.ball(0.06 * s, 'G', 'glow', sp, y, z, 6, 5));

// ---------- heads: a face, centred on the group's origin and looking along +z; R is its radius ----------
function face(g, F, R) {
  const f = F.face || 'human', sk = F.skin || P.skin, kk = F.skinK || 'skin';
  if (f === 'skull') {
    const cr = K.ball(R, C.bone, 'skin', 0, 0.03, -0.02); cr.scale.set(0.95, 1.02, 1.08);
    g.add(cr, K.rbox(R * 1.05, R * 0.42, R * 0.95, C.bone, 'skin', 0, -R * 0.62, R * 0.16, 0.06), K.rbox(R * 0.72, R * 0.09, 0.05, P.ink, 'wood', 0, -R * 0.5, R * 1.02, 0.01),
      K.rbox(R * 0.16, R * 0.2, 0.06, P.ink, 'wood', 0, -R * 0.18, R * 1.0, 0.02));
    for (const sx of [-1, 1]) g.add(K.ball(R * 0.27, P.ink, 'wood', sx * R * 0.36, R * 0.08, R * 0.78, 8, 6));
    glowEyes(g, R * 0.08, R * 0.95, R * 0.36, R * 1.4);
    return;
  }
  const head = K.ball(R, sk, kk); g.add(head);
  if (f === 'orc' || f === 'goblin') {
    g.add(K.rbox(R * 1.1, R * 0.55, R * 0.8, sk, kk, 0, -R * 0.42, R * 0.32, 0.08), K.rbox(R * 1.1, R * 0.16, R * 0.3, F.skinD || C.orcD, kk, 0, R * 0.3, R * 0.72, 0.05));
    eyes(g, R * 0.05, R * 0.9, R * 0.3, 0.85);
    if (f === 'orc') for (const sx of [-1, 1]) { const tk = K.cone(R * 0.16, R * 0.62, P.cream, 'skin', sx * R * 0.36, -R * 0.2, R * 0.86, 6); tk.rotation.x = -0.35; g.add(tk); }
    for (const sx of [-1, 1]) { const ear = K.cone(R * (f === 'goblin' ? 0.32 : 0.22), R * (f === 'goblin' ? 1.5 : 0.7), sk, kk, sx * R * 1.05, R * 0.15, -R * 0.05, 6); ear.rotation.z = -sx * (f === 'goblin' ? 1.35 : 1.2); g.add(ear); }
    if (f === 'goblin') { const nose = K.cone(R * 0.2, R * 0.75, sk, kk, 0, -R * 0.05, R * 1.15, 6); nose.rotation.x = Math.PI / 2 + 0.3; g.add(nose); }
    return;
  }
  if (f === 'ghoul') {
    head.scale.set(0.9, 1.05, 1);
    g.add(K.rbox(R * 0.8, R * 0.3, R * 0.5, P.ink, 'wood', 0, -R * 0.55, R * 0.55, 0.05), K.rbox(R * 0.85, R * 0.2, R * 0.65, sk, kk, 0, -R * 0.95, R * 0.45, 0.05));
    for (let i = -2; i <= 2; i++) g.add(K.cone(R * 0.05, R * 0.18, P.cream, 'skin', i * R * 0.14, -R * 0.42, R * 0.86, 4));
    for (const sx of [-1, 1]) g.add(K.ball(R * 0.22, P.ink, 'wood', sx * R * 0.34, R * 0.12, R * 0.8, 8, 6));
    glowEyes(g, R * 0.12, R * 0.94, R * 0.34, R * 1.1);
    for (const sx of [-1, 0.3, 1]) { const st = K.cap(R * 0.05, R * 0.9, C.hairW, 'hair', sx * R * 0.6, -R * 0.2, -R * 0.55, 4); st.rotation.x = 0.3; g.add(st); }
    return;
  }
  // human, elf, dwarf, demon, rime: a rounded face with a nose and eyes
  g.add(K.rbox(R * 0.3, R * 0.28, R * 0.28, sk, kk, 0, -R * 0.1, R * 0.92, 0.03));
  if (f === 'demon' || f === 'rime') {
    glowEyes(g, R * 0.12, R * 0.86, R * 0.32, R * 1.25);
    g.add(K.rbox(R * 1.2, R * 0.18, R * 0.35, F.skinD || C.demonD, kk, 0, R * 0.32, R * 0.7, 0.05));
    const hc = F.horn || C.hornD;
    for (const sx of [-1, 1]) {
      const h1 = K.cone(R * 0.24, R * 0.9, hc, 'stone', sx * R * 0.66, R * 0.78, -R * 0.05, 7); h1.rotation.set(-0.35, 0, -sx * 0.55);
      const h2 = K.cone(R * 0.12, R * 0.6, hc, 'stone', sx * R * 1.0, R * 1.35, -R * 0.35, 6); h2.rotation.set(-1.0, 0, -sx * 0.2);
      g.add(h1, h2);
    }
    return;
  }
  eyes(g, 0, R * 0.9, R * 0.32);
  if (f === 'elf') for (const sx of [-1, 1]) { const ear = K.cone(R * 0.2, R * 1.0, sk, kk, sx * R * 1.0, R * 0.18, -R * 0.08, 6); ear.rotation.set(-0.35, 0, -sx * 1.15); g.add(ear); }
  if (f === 'dwarf' || F.beard) {
    const hc = F.hair || P.hair, big = f === 'dwarf' ? 1 : 0.6;
    const bd = K.cone(R * 0.78 * big, R * 1.7 * big, hc, 'hair', 0, -R * (0.55 + 0.45 * big), R * 0.55, 9); bd.rotation.x = Math.PI + 0.32; bd.scale.set(1, 1, 0.7);
    g.add(bd, K.rbox(R * 0.95, R * 0.18, R * 0.22, hc, 'hair', 0, -R * 0.28, R * 0.92, 0.06), K.rbox(R * 0.9, R * 0.13, R * 0.2, hc, 'hair', 0, R * 0.36, R * 0.8, 0.05));
  }
}

// what's worn on the head; same frame as face()
function gear(g, kind, R, F = {}) {
  const hairC = F.hair || P.hair;
  const dome = (hex, k, s = 1.15) => K.M(new THREE.SphereGeometry(R * s, DET ? 14 : 8, DET ? 6 : 4, 0, Math.PI * 2, 0, Math.PI / 2), hex, k, 0, R * 0.12, 0);
  switch (kind) {
    case 'dome': {
      g.add(dome(P.steel, 'metal'), K.cyl(R * 1.24, R * 1.24, 0.06, P.steelD, 'metal', 0, R * 0.12, 0, 14), K.rbox(0.08, 0.26, 0.07, P.steel, 'metal', 0, -R * 0.08, R * 1.1, 0.02),
        K.rbox(0.12, 0.3, R * 1.8, 'E', 'cloth', 0, R * 1.32, -0.02, 0.05));
      const pl = K.cyl(0.09, 0.09, 0.32, 'E', 'cloth', 0, R * 1.68, -R * 1.1, 6); pl.rotation.x = 1.1; g.add(pl);
      break;
    }
    case 'greathelm': {
      g.add(K.cyl(R * 1.06, R * 1.12, R * 2.1, P.steel, 'metal', 0, R * 0.02, 0, 14), dome(P.steel, 'metal', 1.06), K.rbox(R * 1.6, 0.07, 0.08, P.ink, 'wood', 0, R * 0.12, R * 1.08, 0.02),
        K.rbox(0.1, R * 1.4, 0.07, 'E', 'metal', 0, -R * 0.3, R * 1.1, 0.02), K.ring(R * 1.1, 0.045, P.gold, 'metal', 0, -R * 0.75, 0),
        K.rbox(0.1, R * 0.9, R * 1.9, 'T', 'cloth', 0, R * 1.45, -0.1, 0.05));
      for (const sx of [-1, 1]) for (let i = 0; i < 3; i++) g.add(K.ball(0.03, P.ink, 'wood', sx * R * 0.32, -R * 0.25 - i * 0.07, R * 1.1, 4, 3));
      break;
    }
    case 'kettle': g.add(dome(P.steel, 'metal', 1.08), K.cyl(R * 1.75, R * 1.6, 0.07, P.steelD, 'metal', 0, R * 0.12, 0, 16), K.ring(R * 1.1, 0.04, 'E', 'cloth', 0, R * 0.22, 0)); break;
    case 'horned': {
      g.add(dome(C.iron, 'metal', 1.12), K.cyl(R * 1.2, R * 1.2, 0.08, P.gold, 'metal', 0, R * 0.14, 0, 14), K.rbox(0.09, 0.3, 0.07, C.iron, 'metal', 0, -R * 0.05, R * 1.08, 0.02));
      for (const sx of [-1, 1]) { const h1 = K.cone(R * 0.22, R * 0.85, C.horn, 'skin', sx * R * 1.2, R * 0.65, 0, 7); h1.rotation.z = -sx * 1.0; const h2 = K.cone(R * 0.11, R * 0.55, C.horn, 'skin', sx * R * 1.62, R * 1.12, 0, 6); h2.rotation.z = -sx * 0.25; g.add(h1, h2); }
      break;
    }
    case 'cowl': {
      const hood = K.M(new THREE.SphereGeometry(R * 1.2, DET ? 14 : 8, DET ? 9 : 5, Math.PI * 0.8, Math.PI * 1.4, 0, Math.PI * 0.78), P.dark, 'cloth', 0, R * 0.12, -R * 0.06);
      const pt = K.cone(R * 0.45, R * 1.2, P.dark, 'cloth', 0, R * 0.85, -R * 0.95, 8); pt.rotation.x = -1.15;
      g.add(hood, pt, K.rbox(R * 1.5, R * 0.6, R * 0.5, P.dark, 'cloth', 0, -R * 0.45, R * 0.65, 0.06), K.ring(R * 1.0, 0.04, 'T', 'cloth', 0, -R * 0.2, 0));
      break;
    }
    case 'mohawk': {
      for (let i = 0; i < 5; i++) { const c = K.cone(R * 0.2, R * 0.75, 'E', 'hair', 0, R * (0.95 - Math.abs(i - 1.5) * 0.06), R * (0.55 - i * 0.32), 6); c.rotation.x = -0.35 - i * 0.18; g.add(c); }
      for (const sx of [-1, 1]) g.add(K.ring(R * 0.13, 0.025, P.gold, 'metal', sx * R * 1.08, -R * 0.2, 0));
      break;
    }
    case 'ironcrown': {
      g.add(K.cyl(R * 0.98, R * 1.02, R * 0.32, C.ironD, 'metal', 0, R * 0.5, 0, 12));
      for (let i = 0; i < 6; i++) { const a = i / 6 * Math.PI * 2; g.add(K.cone(R * 0.15, R * 0.6, C.iron, 'metal', Math.sin(a) * R * 0.95, R * 0.92, Math.cos(a) * R * 0.95, 4)); }
      g.add(K.ball(R * 0.12, 'G', 'glow', 0, R * 0.52, R * 1.0, 6, 5));
      break;
    }
    case 'halo': {
      g.add(dome(C.dsteel, 'metal', 1.13), K.cyl(R * 1.18, R * 1.18, 0.07, P.gold, 'metal', 0, R * 0.12, 0, 14), K.rbox(R * 1.5, 0.07, 0.08, P.ink, 'wood', 0, R * 0.02, R * 1.1, 0.02),
        K.rbox(0.09, R * 0.7, 0.07, C.dsteel, 'metal', 0, -R * 0.4, R * 1.08, 0.02));
      // the broken halo, tilted and cracked open
      const halo = K.M(new THREE.TorusGeometry(R * 0.9, 0.05, DET ? 5 : 3, DET ? 18 : 10, Math.PI * 1.55), 'G', 'glow', 0, R * 1.7, -R * 0.35); halo.rotation.set(Math.PI / 2 - 0.35, 0.2, 0.6);
      g.add(halo);
      break;
    }
    case 'cap': {
      const cp = K.cyl(R * 1.02, R * 1.1, R * 0.5, 'T', 'cloth', 0, R * 0.55, -R * 0.08, 12); cp.rotation.x = -0.2;
      const brim = K.rbox(R * 1.6, 0.06, R * 0.7, 'T', 'cloth', 0, R * 0.38, R * 0.75, 0.03); brim.rotation.x = 0.15;
      const fe = K.cone(R * 0.2, R * 1.9, 'E', 'cloth', R * 0.75, R * 1.0, -R * 0.55, 6); fe.rotation.set(-1.0, 0, -0.5); fe.scale.set(1, 1, 0.35);
      g.add(cp, brim, fe, K.ring(R * 1.02, 0.04, P.gold, 'metal', 0, R * 0.38, -R * 0.08));
      break;
    }
    case 'hair': {
      g.add(K.M(new THREE.SphereGeometry(R * 1.08, DET ? 12 : 8, DET ? 6 : 4, 0, Math.PI * 2, 0, Math.PI * 0.52), hairC, 'hair', 0, R * 0.05, -R * 0.04),
        K.rbox(R * 1.7, R * 2.3, R * 0.5, hairC, 'hair', 0, -R * 0.75, -R * 0.62, 0.15), K.ring(R * 1.05, 0.045, 'E', 'cloth', 0, R * 0.45, 0), K.ball(0.07, P.gold, 'metal', 0, R * 0.5, R * 1.06, 6, 5));
      break;
    }
    case 'headdress': {
      g.add(K.ring(R * 1.02, 0.07, P.leather, 'leather', 0, R * 0.45, 0));
      for (let i = 0; i < 7; i++) { const a = (i / 6 - 0.5) * 2.4; const sp = K.cone(R * 0.12, R * (i % 2 ? 0.7 : 1.0), C.bone, 'skin', Math.sin(a) * R, R * 0.95, Math.cos(a) * R * 0.3 - R * 0.35, 5); sp.rotation.set(-0.5, 0, -a * 0.35); g.add(sp); }
      for (const sx of [-1, 1]) { const fe = K.cone(R * 0.2, R * 1.4, 'E', 'cloth', sx * R * 0.5, R * 0.6, -R * 1.0, 6); fe.rotation.set(-1.9, 0, sx * 0.5); fe.scale.set(1, 1, 0.35); g.add(fe); }
      break;
    }
    case 'hood': {
      const hood = K.M(new THREE.SphereGeometry(R * 1.25, DET ? 14 : 8, DET ? 9 : 5, Math.PI * 0.78, Math.PI * 1.44, 0, Math.PI * 0.74), 'T', 'cloth', 0, R * 0.15, -R * 0.06);
      const pt = K.cone(R * 0.5, R * 1.0, 'T', 'cloth', 0, R * 0.95, -R * 0.85, 8); pt.rotation.x = -1.2;
      g.add(hood, pt, K.ring(R * 1.12, 0.05, 'E', 'cloth', 0, -R * 0.25, 0));
      break;
    }
    case 'circlet': g.add(K.ring(R * 1.03, 0.04, P.gold, 'metal', 0, R * 0.42, 0), K.ball(R * 0.14, 'G', 'glow', 0, R * 0.48, R * 1.02, 6, 5),
      K.M(new THREE.SphereGeometry(R * 1.06, DET ? 12 : 8, DET ? 6 : 4, 0, Math.PI * 2, 0, Math.PI * 0.45), hairC, 'hair', 0, R * 0.08, -R * 0.06),
      K.rbox(R * 1.5, R * 1.8, R * 0.4, hairC, 'hair', 0, -R * 0.6, -R * 0.66, 0.12)); break;
    case 'mitre': {
      const m = K.cone(R * 0.95, R * 2.0, C.bone, 'cloth', 0, R * 1.35, -R * 0.05, 4); m.rotation.y = Math.PI / 4; m.scale.set(1, 1, 0.6);
      g.add(m, K.cyl(R * 0.98, R * 0.98, R * 0.25, P.gold, 'metal', 0, R * 0.45, 0, 12), K.rbox(0.09, R * 1.3, 0.05, 'T', 'cloth', 0, R * 1.15, R * 0.5, 0.02),
        K.rbox(R * 0.65, 0.09, 0.05, 'T', 'cloth', 0, R * 1.25, R * 0.46, 0.02), K.rbox(0.12, R * 1.6, 0.04, 'T', 'cloth', 0, -R * 0.5, -R * 0.98, 0.02));
      break;
    }
    case 'crown': {
      g.add(K.cyl(R * 0.98, R * 0.95, R * 0.3, P.gold, 'metal', 0, R * 0.62, 0, 12));
      for (let i = 0; i < 5; i++) { const a = i / 5 * Math.PI * 2; g.add(K.cone(R * 0.14, R * 0.5, P.gold, 'metal', Math.sin(a) * R * 0.9, R * 0.98, Math.cos(a) * R * 0.9, 4), K.ball(R * 0.08, 'G', 'glow', Math.sin(a) * R * 0.98, R * 0.62, Math.cos(a) * R * 0.98, 5, 4)); }
      break;
    }
  }
}

// ---------- weapons, built along +z from the hand ----------
function weapon(w, kind) {
  const grip = (len = 0.34, hex = P.leather) => { const g = K.cyl(0.05, 0.05, len, hex, 'leather', 0, 0, 0, 6); g.rotation.x = Math.PI / 2; w.add(g); };
  const tipAt = (z, r, len, hex = P.steel) => { const tp = K.cone(r, len, hex, 'metal', 0, 0, z, 4); tp.rotation.x = Math.PI / 2; tp.scale.set(1, 1, 0.33); w.add(tp); };
  const shaft = (z0, z1, r, hex = P.wood, k = 'wood') => { const s = K.cyl(r, r, z1 - z0, hex, k, 0, 0, (z0 + z1) / 2, 6); s.rotation.x = Math.PI / 2; w.add(s); return s; };
  switch (kind) {
    case 'sword': case 'rusty': {
      const bl = kind === 'rusty' ? C.rust : P.steel, gd = kind === 'rusty' ? C.iron : P.gold;
      grip(); w.add(K.ball(0.08, gd, 'metal', 0, 0, -0.2, 6, 5), K.rbox(0.58, 0.11, 0.12, gd, 'metal', 0, 0, 0.2, 0.04), K.rbox(0.24, 0.06, 1.3, bl, 'metal', 0, 0, 0.9, 0.025), K.rbox(0.05, 0.065, 1.1, kind === 'rusty' ? C.ironD : P.steelD, 'metal', 0, 0, 0.85, 0.02));
      if (kind === 'rusty') w.add(K.rbox(0.1, 0.08, 0.12, P.ink, 'wood', 0.12, 0, 1.15, 0.02)); // a notch
      tipAt(1.68, 0.12, 0.3, bl); break;
    }
    case 'longsword':
      grip(0.5); w.add(K.ball(0.09, P.gold, 'metal', 0, 0, -0.28, 6, 5), K.rbox(0.8, 0.12, 0.13, P.gold, 'metal', 0, 0, 0.27, 0.04), K.rbox(0.26, 0.065, 1.75, P.steel, 'metal', 0, 0, 1.2, 0.025),
        K.rbox(0.06, 0.075, 1.5, 'E', 'metal', 0, 0, 1.1, 0.02));
      tipAt(2.2, 0.13, 0.34); break;
    case 'pike':
      shaft(-0.8, 2.3, 0.045); w.add(K.cyl(0.07, 0.06, 0.18, P.steelD, 'metal', 0, 0, 2.32, 6)); w.children[w.children.length - 1].rotation.x = Math.PI / 2;
      { const hd = K.cone(0.16, 0.6, P.steel, 'metal', 0, 0, 2.7, 4); hd.rotation.x = Math.PI / 2; hd.scale.set(1, 1, 0.3); w.add(hd); }
      w.add(K.rbox(0.05, 0.3, 0.24, 'E', 'cloth', 0, -0.17, 2.2, 0.02)); break;
    case 'lance': {
      grip(0.4, P.dark);
      const vp = K.cone(0.3, 0.38, C.dsteel, 'metal', 0, 0, 0.3, 10); vp.rotation.x = -Math.PI / 2; w.add(vp);
      const sh = K.cyl(0.03, 0.15, 2.4, 'T', 'wood', 0, 0, 1.68, 8); sh.rotation.x = Math.PI / 2; w.add(sh);
      for (const z of [0.85, 1.45, 2.05]) { const rg = K.cyl(0.14 - (z - 0.5) * 0.045, 0.15 - (z - 0.5) * 0.045, 0.08, 'E', 'metal', 0, 0, z, 8); rg.rotation.x = Math.PI / 2; w.add(rg); }
      const tp = K.cone(0.07, 0.42, C.dsteel, 'metal', 0, 0, 3.05, 5); tp.rotation.x = Math.PI / 2; w.add(tp);
      w.add(K.rbox(0.04, 0.32, 0.46, 'E', 'cloth', 0, 0.2, 2.55, 0.02)); break;
    }
    case 'hammer':
      shaft(-0.25, 1.4, 0.055); w.add(K.rbox(0.36, 0.7, 0.38, P.steel, 'metal', 0, 0, 1.35, 0.06), K.rbox(0.38, 0.12, 0.4, 'E', 'metal', 0, 0, 1.35, 0.03), K.rbox(0.42, 0.2, 0.44, P.steelD, 'metal', 0, -0.38, 1.35, 0.05));
      { const sp = K.cone(0.1, 0.32, P.steel, 'metal', 0, 0, 1.68, 5); sp.rotation.x = Math.PI / 2; w.add(sp); } break;
    case 'cleaver':
      grip(0.4, P.leatherD); w.add(K.rbox(0.07, 0.55, 0.95, C.iron, 'metal', 0, -0.13, 0.75, 0.03), K.rbox(0.09, 0.09, 0.95, C.ironD, 'metal', 0, 0.13, 0.75, 0.03), K.ball(0.05, P.ink, 'wood', 0, 0.02, 1.05, 4, 3)); break;
    case 'dagger':
      grip(0.24, P.dark); w.add(K.rbox(0.3, 0.07, 0.08, P.gold, 'metal', 0, 0, 0.13, 0.02), K.rbox(0.13, 0.04, 0.55, P.steel, 'metal', 0, 0, 0.45, 0.015)); tipAt(0.8, 0.07, 0.18); break;
    case 'claws':
      for (const dx of [-0.1, 0, 0.1]) { const c = K.cone(0.05, 0.5, P.cream, 'skin', dx, 0, 0.3, 5); c.rotation.x = Math.PI / 2 + 0.2; w.add(c); } break;
    case 'club': {
      const cb = K.cyl(0.36, 0.11, 1.65, P.wood, 'wood', 0, 0, 0.8); cb.rotation.x = Math.PI / 2;
      const band = K.cyl(0.33, 0.33, 0.13, 'E', 'metal', 0, 0, 1.18); band.rotation.x = Math.PI / 2;
      const band2 = K.cyl(0.2, 0.2, 0.1, P.leatherD, 'leather', 0, 0, 0.2); band2.rotation.x = Math.PI / 2;
      w.add(cb, band, band2);
      for (let i = 0; i < 6; i++) { const a = i / 6 * Math.PI * 2, sp = K.cone(0.075, 0.27, P.steel, 'metal', Math.cos(a) * 0.36, Math.sin(a) * 0.36, 1.42, 6); sp.rotation.z = a - Math.PI / 2; w.add(sp); }
      break;
    }
    case 'axe':
      shaft(-0.2, 1.75, 0.075, P.woodD); w.add(K.rbox(0.1, 0.95, 0.62, C.iron, 'metal', 0, -0.32, 1.45, 0.05), K.rbox(0.12, 0.14, 0.66, 'E', 'metal', 0, -0.76, 1.45, 0.03),
        K.rbox(0.13, 0.3, 0.3, C.ironD, 'metal', 0, 0.22, 1.45, 0.04), K.ring(0.1, 0.035, 'E', 'metal', 0, 0, 0.3));
      w.children[w.children.length - 1].rotation.x = 0; break;
    case 'femur': {
      shaft(-0.1, 1.5, 0.14, C.bone, 'skin');
      for (const z of [-0.12, 1.55]) for (const sx of [-1, 1]) w.add(K.ball(0.24, C.bone, 'skin', sx * 0.14, 0, z, 9, 7));
      w.add(K.ring(0.16, 0.05, 'E', 'cloth', 0, 0, 0.35)); w.children[w.children.length - 1].rotation.x = 0; break;
    }
    case 'blade':
      grip(0.5, P.dark); w.add(K.rbox(0.9, 0.16, 0.18, C.dsteelD, 'metal', 0, 0, 0.3, 0.05), K.rbox(0.42, 0.12, 2.0, C.dsteel, 'metal', 0, 0, 1.4, 0.04), K.rbox(0.06, 0.14, 1.9, 'G', 'glow', 0.2, 0, 1.4, 0.02));
      tipAt(2.55, 0.21, 0.4, C.dsteel); break;
  }
}
// a shield or a second weapon in the left hand
function offhand(fore, kind) {
  if (!kind || kind === 'none') return;
  const sh = piv(-0.27, -0.2, 0.12); fore.add(sh);
  if (kind === 'shield' || kind === 'buckler') {
    const big = kind === 'shield', r0 = big ? 0.6 : 0.36;
    const disc = K.cyl(r0, r0, 0.11, big ? 'T' : C.iron, big ? 'wood' : 'metal', 0, 0, 0, 16); disc.rotation.z = Math.PI / 2;
    const rim = K.M(new THREE.TorusGeometry(r0, 0.055, DET ? 6 : 4, DET ? 18 : 10), big ? 'E' : 'T', 'metal'); rim.rotation.y = Math.PI / 2;
    sh.add(disc, rim, K.ball(big ? 0.15 : 0.12, P.gold, 'metal', -0.08, 0, 0, 8, 6));
    if (big) sh.add(K.rbox(0.06, 1.0, 0.2, 'E', 'cloth', -0.06, 0, 0, 0.02));
  } else if (kind === 'kite') {
    const pt = K.cone(0.39, 0.6, 'T', 'wood', 0, -0.74, 0, 4); pt.rotation.set(Math.PI, Math.PI / 4, 0); pt.scale.set(0.2, 1, 1);
    sh.add(K.rbox(0.1, 1.0, 0.78, 'T', 'wood', 0, 0.06, 0, 0.06), pt, K.rbox(0.05, 1.3, 0.14, 'E', 'cloth', -0.05, -0.1, 0, 0.02), K.rbox(0.05, 0.14, 0.7, 'E', 'cloth', -0.05, 0.25, 0, 0.02),
      K.rbox(0.12, 0.08, 0.8, P.gold, 'metal', 0, 0.56, 0, 0.03));
  } else { const w = piv(0.27, -0.08, -0.05); if (kind === 'dagger') w.rotation.x = 1.0; sh.add(w); weapon(w, kind); } // a dagger angled down, to jab with
}
// what hangs from the back pivot (it sways)
function back(b, kind) {
  switch (kind) {
    case 'banner':
      b.add(K.cyl(0.04, 0.04, 1.9, P.wood, 'wood', 0, 0.75, 0, 6), K.ball(0.08, P.gold, 'metal', 0, 1.72, 0, 8, 6), K.rbox(0.04, 0.6, 0.52, 'T', 'cloth', 0, 1.28, -0.27, 0.02), K.rbox(0.05, 0.1, 0.54, 'E', 'cloth', 0, 1.58, -0.27, 0.02));
      { const c = K.cone(0.14, 0.24, 'T', 'cloth', 0, 0.9, -0.4, 4); c.rotation.x = Math.PI; b.add(c); } break;
    case 'fur':
      b.add(K.rbox(1.2, 0.32, 0.85, C.fur, 'hair', 0, 0.22, 0.32, 0.14), K.rbox(1.0, 1.05, 0.1, C.fur, 'hair', 0, -0.4, 0.02, 0.04), K.rbox(1.02, 0.12, 0.12, 'T', 'cloth', 0, -0.88, 0.02, 0.03)); break;
    case 'cape': { const cp = K.rbox(0.95, 1.25, 0.05, 'T', 'cloth', 0, -0.5, 0, 0.02); cp.rotation.x = 0.08; b.add(cp, K.rbox(0.98, 0.1, 0.08, P.gold, 'metal', 0, 0.1, 0.02, 0.02), K.rbox(0.96, 0.1, 0.06, 'E', 'cloth', 0, -1.08, -0.05, 0.02)); break; }
    case 'tatters':
      [[-0.36, 1.1], [-0.12, 1.4], [0.12, 1.0], [0.36, 1.3]].forEach(([x, l], i) => { const s = K.rbox(0.22, l, 0.04, i % 2 ? 'T' : P.dark, 'cloth', x, -l / 2 + 0.1, 0, 0.02); s.rotation.z = (i - 1.5) * 0.06; b.add(s); }); break;
    case 'wings':
      for (const sx of [-1, 1]) {
        const root = piv(sx * 0.25, 0.3, -0.05); root.rotation.set(-0.25, sx * 0.35, 0); b.add(root);
        for (let i = 0; i < 6; i++) {
          const f = piv(0, 0, 0); f.rotation.z = -sx * (0.25 + i * 0.32); root.add(f);
          const len = 1.45 - i * 0.16; f.add(K.rbox(0.07, len, 0.26, C.feather, 'cloth', 0, len / 2, 0, 0.03));
          if (i < 3) f.add(K.rbox(0.075, 0.18, 0.27, 'E', 'cloth', 0, len - 0.1, 0, 0.02));
        }
      }
      break;
  }
}

// ---------- the six bodies (built facing +z, feet at y 0), each dressed by a look L ----------
// each returns { root, parts: {name: pivot} }; a part's pivot is its joint, children of a part move with it
function legs(hips, hex, k, boot, sx0, hipY, thighL, shinL, r, kneeHex) {
  const out = {};
  for (const sx of [-1, 1]) {
    const th = named(piv(sx * sx0, hipY, 0), 'thigh'), sh = named(piv(0, -thighL, 0), 'shin');
    th.add(K.cap(r, thighL * 0.55, hex, k, 0, -thighL * 0.5, 0));
    if (kneeHex) th.add(K.ball(r * 0.85, kneeHex, 'metal', 0, -thighL, r * 0.55, 8, 6));
    sh.add(K.cap(r * 0.9, shinL * 0.5, hex, k, 0, -shinL * 0.45, 0), boot(sh, -shinL));
    th.add(sh); hips.add(th);
    out[sx < 0 ? 'thighL' : 'thighR'] = th; out[sx < 0 ? 'shinL' : 'shinR'] = sh;
  }
  return out;
}
// a foot soldier. L: face, skin, skinK, hair, helm, armor (plate, dark, leather, bare, ribs, rags), weapon, off, back, lg (leg length)
function soldier(L = {}) {
  const armor = L.armor || 'plate', lg = L.lg || 1, sk = L.skin || P.skin, skK = L.skinK || 'skin';
  const flesh = armor === 'bare' || armor === 'rags', bones = armor === 'ribs';
  const root = piv(), hips = piv(0, 0.95 * lg, 0); root.add(hips);
  if (bones) hips.add(K.rbox(0.56, 0.22, 0.34, C.bone, 'skin', 0, 0, 0, 0.08), K.rbox(0.62, 0.1, 0.4, P.leatherD, 'leather', 0, 0.14, 0, 0.03), K.rbox(0.4, 0.46, 0.05, 'T', 'cloth', 0, -0.2, 0.22, 0.02));
  else hips.add(K.rbox(0.72, 0.36, 0.52, 'E', 'cloth', 0, -0.02, 0, 0.12), K.rbox(0.82, 0.15, 0.6, armor === 'dark' ? C.dsteelD : P.leather, armor === 'dark' ? 'metal' : 'leather', 0, 0.14, 0, 0.05), K.rbox(0.22, 0.19, 0.1, P.gold, 'metal', 0, 0.14, 0.32, 0.03),
    K.rbox(0.46, 0.52, 0.06, 'T', 'cloth', 0, -0.18, 0.3, 0.025), K.rbox(0.42, 0.44, 0.06, 'T', 'cloth', 0, -0.16, -0.29, 0.025));
  const legHex = bones ? C.bone : armor === 'dark' ? C.dsteel : armor === 'rags' ? sk : P.leather, legK = bones || armor === 'rags' ? 'skin' : armor === 'dark' ? 'metal' : 'leather';
  const boot = bones ? (sh, y) => K.rbox(0.18, 0.1, 0.36, C.bone, 'skin', 0, y + 0.04, 0.07, 0.04)
    : armor === 'rags' ? (sh, y) => K.rbox(0.24, 0.12, 0.42, sk, skK, 0, y + 0.05, 0.08, 0.05)
    : armor === 'bare' ? (sh, y) => { sh.add(K.cyl(0.17, 0.17, 0.22, C.fur, 'hair', 0, y + 0.22, 0, 8)); return K.rbox(0.32, 0.22, 0.48, P.leatherD, 'leather', 0, y + 0.02, 0.07, 0.09); }
    : (sh, y) => K.rbox(0.32, 0.24, 0.48, armor === 'dark' ? C.dsteelD : P.dark, armor === 'dark' ? 'metal' : 'leather', 0, y + 0.02, 0.07, 0.09);
  const Lg = legs(hips, legHex, legK, boot, bones ? 0.17 : 0.21, -0.12, 0.4 * lg, 0.43 * lg, bones ? 0.075 : armor === 'rags' ? 0.11 : 0.15, armor === 'plate' ? P.steel : armor === 'dark' ? P.gold : bones ? C.bone : null);
  const torso = piv(0, 0.14, 0); hips.add(torso);
  if (armor === 'rags') torso.rotation.x = 0.35;
  if (bones) {
    torso.add(K.cyl(0.06, 0.06, 0.85, C.bone, 'skin', 0, 0.42, -0.12, 6));
    for (let i = 0; i < 4; i++) { const rb = K.M(new THREE.TorusGeometry(0.3 - i * 0.03, 0.04, DET ? 5 : 3, DET ? 12 : 8), C.bone, 'skin', 0, 0.3 + i * 0.15, 0); rb.rotation.x = Math.PI / 2; rb.scale.set(1.15, 0.85, 1); torso.add(rb); }
    const sash = K.rbox(0.16, 1.0, 0.06, 'T', 'cloth', 0, 0.42, 0.3, 0.02); sash.rotation.z = 0.65; torso.add(sash, K.rbox(0.6, 0.1, 0.36, C.bone, 'skin', 0, 0.84, -0.04, 0.04));
  } else if (flesh) {
    torso.add(K.rbox(armor === 'rags' ? 0.82 : 1.05, 0.8, armor === 'rags' ? 0.55 : 0.68, sk, skK, 0, 0.42, 0, 0.2));
    const strap = K.rbox(0.14, 1.05, 0.06, armor === 'rags' ? 'T' : P.leatherD, armor === 'rags' ? 'cloth' : 'leather', 0, 0.42, 0.33, 0.02); strap.rotation.z = 0.7; torso.add(strap);
    if (armor === 'bare') torso.add(K.rbox(0.5, 0.08, 0.05, 'E', 'cloth', -0.18, 0.62, 0.34, 0.02), K.rbox(0.5, 0.08, 0.05, 'E', 'cloth', -0.18, 0.46, 0.34, 0.02), K.rbox(0.55, 0.28, 0.5, 'T', 'cloth', 0.32, 0.78, -0.02, 0.08));
    else torso.add(K.rbox(0.9, 0.3, 0.6, 'T', 'cloth', 0, 0.7, -0.05, 0.08), K.rbox(0.28, 0.5, 0.05, 'T', 'cloth', -0.3, 0.32, -0.28, 0.02));
  } else {
    const plate = armor === 'plate' ? P.steel : armor === 'dark' ? C.dsteel : P.leather, pk = armor === 'leather' ? 'leather' : 'metal';
    torso.add(K.rbox(1.0, 0.78, 0.66, 'T', 'cloth', 0, 0.42, 0, 0.18), K.rbox(0.86, 0.58, 0.2, plate, pk, 0, 0.48, 0.28, 0.09), K.rbox(0.22, 0.4, 0.06, armor === 'dark' ? P.gold : 'E', armor === 'dark' ? 'metal' : 'cloth', 0, 0.46, 0.39, 0.02),
      K.rbox(0.6, 0.14, 0.5, armor === 'plate' ? P.steelD : armor === 'dark' ? C.dsteelD : P.leatherD, pk, 0, 0.83, 0, 0.05));
    if (armor === 'dark') torso.add(K.ball(0.09, 'G', 'glow', 0, 0.55, 0.43, 7, 5));
    if (armor === 'leather') { const st = K.rbox(0.1, 0.9, 0.06, P.leatherD, 'leather', 0, 0.45, 0.4, 0.02); st.rotation.z = -0.7; torso.add(st); }
  }
  const head = piv(0, 0.9, 0); torso.add(head);
  const HR = bones ? 0.3 : 0.34, hg = piv(0, 0.05, 0); head.add(hg);
  if (L.helm !== 'greathelm') face(hg, { face: L.face || (bones ? 'skull' : 'human'), skin: sk, skinK: skK, skinD: L.skinD, hair: L.hair, beard: L.beard }, HR);
  gear(hg, L.helm || 'dome', HR, { hair: L.hair });
  const arm = {}, fore = {};
  const sleeve = flesh ? sk : bones ? C.bone : 'E', sleeveK = flesh || bones ? 'skin' : 'cloth';
  for (const sx of [-1, 1]) {
    const a = piv(sx * (bones ? 0.4 : 0.62), 0.66, 0);
    if (bones) a.add(K.ball(0.11, C.bone, 'skin', 0, 0.02, 0, 7, 5), K.cap(0.06, 0.3, C.bone, 'skin', 0, -0.22, 0, 5));
    else {
      const pad = K.ball(flesh ? 0.25 : 0.35, flesh ? sk : armor === 'dark' ? C.dsteel : 'T', flesh ? skK : armor === 'dark' ? 'metal' : 'cloth', 0, flesh ? 0.02 : 0.08, 0); pad.scale.set(1.12, 0.78, 1.12);
      a.add(pad, K.cap(flesh ? 0.14 : 0.13, 0.18, sleeve, sleeveK, 0, -0.24, 0));
      if (!flesh) a.add(K.ring(0.34, 0.045, armor === 'dark' ? 'T' : P.gold, 'metal', 0, 0.02, 0));
      if (armor === 'dark' && DET) a.add(K.cone(0.07, 0.3, C.dsteelD, 'metal', 0, 0.42, 0, 5));
      if (armor === 'bare' && sx < 0) { const sp = K.ball(0.33, 'T', 'metal', 0, 0.1, 0, 10, 7); sp.scale.set(1.05, 0.7, 1.05); a.add(sp); for (const dx of [-0.1, 0.1]) a.add(K.cone(0.07, 0.28, C.iron, 'metal', dx, 0.38, 0, 5)); }
    }
    const f = piv(0, -0.42, 0); a.add(f);
    if (bones) { f.add(K.cap(0.055, 0.25, C.bone, 'skin', 0, -0.12, 0, 5)); mitt(f, C.bone, 'skin', -0.3, sx, 0.11); }
    else if (flesh) { f.add(K.cap(0.13, 0.18, sk, skK, 0, -0.1, 0), K.cyl(0.15, 0.15, 0.1, armor === 'rags' ? 'T' : P.leatherD, armor === 'rags' ? 'cloth' : 'leather', 0, -0.2, 0)); mitt(f, sk, skK, -0.3, sx, 0.2); }
    else { f.add(K.cyl(0.165, 0.15, 0.22, armor === 'leather' ? P.leatherD : armor === 'dark' ? C.dsteel : P.steel, armor === 'leather' ? 'leather' : 'metal', 0, -0.1, 0)); mitt(f, armor === 'dark' ? C.dsteelD : P.leather, armor === 'dark' ? 'metal' : 'leather', -0.28, sx, 0.21); }
    torso.add(a); arm[sx] = a; fore[sx] = f;
  }
  const wp = piv(0, -0.28, 0.07); fore[1].add(wp); weapon(wp, L.weapon || 'sword');
  offhand(fore[-1], L.off || 'shield');
  // back: the banner by default, the clearest team marker from far away; its own part so it sways
  const banner = piv(0, 0.62, -0.38); torso.add(banner); back(banner, L.back || 'banner');
  return { root, parts: { hips, torso, head, ...Lg, armL: arm[-1], foreL: fore[-1], armR: arm[1], foreR: fore[1], weapon: wp, banner } };
}
// a hulking brute. L: skin, skinD, skinK, head (ogre, demon, skull), iron (armour plates), weapon (club, axe, femur, blade), wings
function brute(L = {}) {
  const sk = L.skin || P.ogre, skD = L.skinD || P.ogreD, kk = L.skinK || 'ogre', hd = L.head || 'ogre';
  const root = piv(), hips = piv(0, 0.9, 0); root.add(hips);
  hips.add(K.rbox(1.12, 0.42, 0.78, 'E', 'cloth', 0, -0.06, 0, 0.15), K.rbox(1.2, 0.16, 0.84, L.iron ? C.ironD : P.leather, L.iron ? 'metal' : 'leather', 0, 0.12, 0, 0.06), K.rbox(0.3, 0.26, 0.12, P.gold, 'metal', 0, 0.12, 0.44, 0.05),
    K.rbox(0.56, 0.56, 0.07, 'T', 'cloth', 0, -0.32, 0.38, 0.03));
  if (L.iron) hips.add(K.rbox(0.6, 0.5, 0.08, C.iron, 'metal', -0.25, -0.3, 0.37, 0.03), K.rbox(0.6, 0.5, 0.08, C.iron, 'metal', 0.25, -0.3, 0.37, 0.03));
  const Lg = legs(hips, sk, kk, (sh, y) => { sh.add(K.cyl(0.25, 0.25, 0.12, 'T', 'cloth', 0, y + 0.3, 0)); return K.rbox(0.56, 0.22, 0.66, L.iron ? C.ironD : skD, L.iron ? 'metal' : kk, 0, y + 0.06, 0.08, 0.1); }, 0.36, -0.1, 0.4, 0.4, 0.24, L.iron ? C.iron : null);
  const torso = piv(0, 0.15, 0); torso.rotation.x = 0.3; hips.add(torso);
  torso.add(K.rbox(1.55, 1.02, 1.02, sk, kk, 0, 0.5, 0, 0.34), K.ball(0.54, sk, kk, 0, 0.2, 0.3, 14, 10));
  if (hd === 'skull') for (let i = 0; i < 4; i++) torso.add(K.rbox(1.2 - i * 0.1, 0.07, 0.08, P.ink, 'wood', 0, 0.85 - i * 0.18, 0.5, 0.02));
  else if (L.iron) torso.add(K.rbox(1.3, 0.75, 0.2, C.iron, 'metal', 0, 0.55, 0.46, 0.08), K.rbox(0.3, 0.6, 0.06, 'T', 'cloth', 0, 0.55, 0.58, 0.02), K.rbox(1.35, 0.12, 0.24, C.ironD, 'metal', 0, 0.95, 0.44, 0.04));
  else torso.add(K.rbox(0.3, 1.1, 1.06, P.leather, 'leather', 0.36, 0.52, 0, 0.07), K.rbox(0.64, 0.09, 0.06, 'T', 'cloth', -0.28, 0.66, 0.52, 0.02), K.rbox(0.64, 0.09, 0.06, 'T', 'cloth', -0.28, 0.48, 0.52, 0.02));
  if (hd === 'skull') torso.add(K.rbox(0.3, 1.1, 1.06, 'T', 'cloth', 0.36, 0.52, 0, 0.07));
  if (L.wings) for (const sx of [-1, 1]) {
    const w = piv(sx * 0.55, 0.85, -0.45); w.rotation.set(-0.3, sx * 0.4, -sx * 0.5); torso.add(w);
    const bone = K.cap(0.07, 1.3, skD, kk, 0, 0.75, 0, 6);
    const s = new THREE.Shape(); s.moveTo(0, 0); s.lineTo(sx * 0.15, 1.5); s.lineTo(sx * 1.25, 1.0); s.lineTo(sx * 0.95, 0.55); s.lineTo(sx * 1.05, 0.15); s.lineTo(sx * 0.6, 0.05);
    const m = K.M(new THREE.ExtrudeGeometry(s, { depth: 0.04, bevelEnabled: false }), 'T', 'membrane'); w.add(bone, m);
  }
  const head = piv(0, 1.02, 0.48); torso.add(head);
  if (hd === 'ogre') {
    head.add(K.ball(0.3, sk, kk), K.rbox(0.44, 0.22, 0.32, sk, kk, 0, -0.15, 0.09, 0.09), K.rbox(0.5, 0.11, 0.18, skD, kk, 0, 0.12, 0.21, 0.05)); eyes(head, 0.03, 0.27, 0.11);
    if (L.iron) head.add(K.M(new THREE.SphereGeometry(0.34, DET ? 12 : 8, DET ? 6 : 4, 0, Math.PI * 2, 0, Math.PI / 2), C.iron, 'metal', 0, 0.06, -0.02), K.rbox(0.07, 0.24, 0.06, C.iron, 'metal', 0, 0.02, 0.32, 0.02));
    else { const mo = K.cone(0.13, 0.42, P.hair, 'hair', 0, 0.36, -0.1, 7); mo.rotation.x = -0.5; head.add(mo, K.ring(0.09, 0.035, P.gold, 'metal', 0, 0.2, -0.08)); }
    for (const sx of [-1, 1]) { const tk = K.cone(0.065, 0.28, P.cream, 'skin', sx * 0.14, -0.08, 0.26, 6); tk.rotation.x = -0.5; const ear = K.cone(0.09, 0.24, sk, kk, sx * 0.32, 0.05, 0, 6); ear.rotation.z = -sx * 1.25; head.add(tk, ear); }
  } else { const g = piv(0, 0, 0.02); head.add(g); face(g, { face: hd, skin: sk, skinK: kk, skinD: skD, horn: L.horn }, 0.32); }
  const arm = {}, fore = {};
  for (const sx of [-1, 1]) {
    const a = piv(sx * 0.88, 0.78, 0.06); a.add(K.ball(0.33, sk, kk), K.cap(0.25, 0.26, sk, kk, 0, -0.3, 0));
    const f = piv(0, -0.56, 0); a.add(f);
    f.add(K.cap(0.27, 0.22, sk, kk, 0, -0.2, 0), K.cyl(0.29, 0.29, 0.15, L.iron ? C.iron : 'T', L.iron ? 'metal' : 'cloth', 0, -0.3, 0)); mitt(f, sk, kk, -0.5, sx, 0.36, 0.04);
    torso.add(a); arm[sx] = a; fore[sx] = f;
  }
  const pad = K.ball(0.45, L.iron ? C.iron : 'T', 'metal', 0, 0.1, 0, 12, 8); pad.scale.set(1.05, 0.75, 1.05); arm[-1].add(pad, K.ring(0.43, 0.05, 'E', 'metal', 0, 0.02, 0));
  for (const [dx, dz] of [[-0.14, 0], [0.1, 0.13], [0.02, -0.16]]) arm[-1].add(K.cone(0.09, 0.34, hd === 'skull' ? C.bone : P.steel, hd === 'skull' ? 'skin' : 'metal', dx, 0.5, dz, 6));
  if (L.iron) { const p2 = K.ball(0.42, 'T', 'metal', 0, 0.1, 0, 12, 8); p2.scale.set(1.05, 0.7, 1.05); arm[1].add(p2); }
  const wp = piv(0, -0.5, 0.1); fore[1].add(wp); weapon(wp, L.weapon || 'club');
  return { root, parts: { hips, torso, head, ...Lg, armL: arm[-1], foreL: fore[-1], armR: arm[1], foreR: fore[1], weapon: wp } };
}
// an archer. L: face, skin, skinK, skinD, hair, horn, hood (hood, cap, hair, headdress, none), cape, bow colour, bowTip, tail, trophies
function archer(L = {}) {
  const sk = L.skin || P.skin, kk = L.skinK || 'skin';
  const root = piv(), hips = piv(0, 0.92, 0); root.add(hips);
  hips.add(K.rbox(0.6, 0.3, 0.46, P.leather, 'leather', 0, -0.02, 0, 0.1), K.rbox(0.7, 0.12, 0.52, P.leatherD, 'leather', 0, 0.1, 0, 0.04), K.rbox(0.15, 0.15, 0.08, P.gold, 'metal', 0, 0.1, 0.27, 0.03),
    K.rbox(0.4, 0.42, 0.05, 'T', 'cloth', 0, -0.16, 0.25, 0.02));
  if (L.trophies) for (const sx of [-1, 1]) hips.add(K.ball(0.1, C.bone, 'skin', sx * 0.34, -0.12, 0.12, 7, 5), K.cyl(0.015, 0.015, 0.18, P.rope, 'cloth', sx * 0.34, 0.0, 0.12, 4));
  const Lg = legs(hips, L.legs || P.leather, 'cloth', (sh, y) => { sh.add(K.cyl(0.15, 0.14, 0.16, P.leatherD, 'leather', 0, y + 0.22, 0)); return K.rbox(0.28, 0.2, 0.44, P.dark, 'leather', 0, y + 0.07, 0.07, 0.08); }, 0.17, -0.1, 0.4, 0.42, 0.13);
  const torso = piv(0, 0.12, 0); hips.add(torso);
  torso.add(K.rbox(0.78, 0.68, 0.52, 'T', 'cloth', 0, 0.36, 0, 0.16), K.rbox(0.62, 0.52, 0.12, L.chest || P.leather, L.chestK || 'leather', 0, 0.36, 0.24, 0.05), K.ring(0.32, 0.075, 'E', 'cloth', 0, 0.7, 0));
  const strap = K.rbox(0.1, 0.95, 0.06, P.leatherD, 'leather', 0, 0.4, 0.29, 0.02); strap.rotation.z = 0.7; torso.add(strap);
  const q = piv(0.22, 0.52, -0.36); q.rotation.set(-0.35, 0, -0.25); torso.add(q);
  q.add(K.cyl(0.16, 0.13, 0.72, P.leather, 'leather', 0, 0, 0), K.cyl(0.17, 0.17, 0.07, P.gold, 'metal', 0, 0.33, 0));
  for (const dx of [-0.08, 0, 0.08]) q.add(K.box(0.07, 0.22, 0.07, 'E', 'cloth', dx, 0.46, 0), K.cyl(0.015, 0.015, 0.2, P.wood, 'wood', dx, 0.3, 0, 4));
  const head = piv(0, 0.78, 0); torso.add(head);
  const hood = L.hood || 'hood';
  const hg = piv(0, 0.02, 0); head.add(hg);
  if (hood === 'hood') {
    const hd = K.M(new THREE.SphereGeometry(0.38, DET ? 14 : 8, DET ? 9 : 5, Math.PI * 0.78, Math.PI * 1.44, 0, Math.PI * 0.74), 'E', 'cloth', 0, 0.03, -0.02);
    const pt = K.cone(0.15, 0.44, 'E', 'cloth', 0, 0.26, -0.32, 8); pt.rotation.x = -1.05;
    head.add(K.ball(0.3, sk, kk, 0, 0.02, 0), hd, pt, K.rbox(0.1, 0.09, 0.09, sk, kk, 0, -0.03, 0.3, 0.03), K.ring(0.33, 0.04, 'T', 'cloth', 0, -0.13, 0)); eyes(head, 0.03, 0.27, 0.1);
  } else { face(hg, { face: L.face || 'human', skin: sk, skinK: kk, skinD: L.skinD, horn: L.horn, hair: L.hair }, 0.3); gear(hg, hood, 0.3, { hair: L.hair }); head.add(K.ring(0.3, 0.04, 'T', 'cloth', 0, -0.2, 0)); }
  const cape = piv(0, 0.66, -0.27); torso.add(cape);
  if (L.cape !== false) { const cp = K.rbox(0.8, 1.05, 0.05, L.capeHex || 'E', 'cloth', 0, -0.5, -0.03, 0.02); cp.rotation.x = 0.1; cape.add(cp, K.rbox(0.82, 0.08, 0.07, P.gold, 'metal', 0, -0.02, 0, 0.02)); }
  if (L.tail) { const tl = K.cone(0.12, 1.0, sk, kk, 0, -0.9, -0.2, 7); tl.rotation.x = Math.PI - 0.6; const tt = K.cone(0.11, 0.24, L.horn || C.hornD, 'stone', 0, -1.25, -0.62, 4); tt.rotation.x = Math.PI - 1.0; tt.scale.set(1, 1, 0.4); cape.add(tl, tt); }
  const arm = {}, fore = {};
  const slv = L.sleeve ? sk : 'T', slvK = L.sleeve ? kk : 'cloth';
  for (const sx of [-1, 1]) {
    const a = piv(sx * 0.47, 0.6, 0); a.add(K.ball(0.18, 'T', 'cloth'), K.cap(0.11, 0.2, slv, slvK, 0, -0.2, 0));
    const f = piv(0, -0.38, 0); a.add(f);
    f.add(K.cyl(0.13, 0.11, 0.2, P.leather, 'leather', 0, -0.1, 0)); mitt(f, L.sleeve ? sk : P.leatherD, L.sleeve ? kk : 'leather', -0.27, sx, 0.17, 0);
    torso.add(a); arm[sx] = a; fore[sx] = f;
  }
  // the bow, held in the left hand. In the hand's frame, with the arm pointing at the target: +z is up, -y is toward
  // the target and +y back toward the archer. The limbs bow out toward the target, the string runs tip to tip behind them.
  // A recurve's limbs flick back at the tips; the tips always end at (0, 0.3, ±0.98), where the string is tied.
  const bow = piv(0, -0.27, 0.02); fore[-1].add(bow);
  const bh = L.bow || P.wood, bk = L.bowK || 'wood';
  bow.add(K.cyl(0.07, 0.07, 0.3, P.leatherD, 'leather', 0, 0, 0, 7));
  bow.children[0].rotation.x = Math.PI / 2;
  const shape = L.recurve ? [[0.15, -0.04], [0.45, -0.06], [0.72, 0.0], [0.86, 0.14], [0.98, 0.3]] : [[0.15, -0.04], [0.45, 0.03], [0.75, 0.16], [0.98, 0.3]];
  for (const s of [1, -1]) {
    let prev = [0, -0.05];
    shape.forEach(([z, y], i) => { const dz = z - prev[0], dy = y - prev[1], Lg2 = Math.hypot(dz, dy), c = K.cap(0.05 - i * 0.006, Lg2, bh, bk, 0, (y + prev[1]) / 2, s * (z + prev[0]) / 2, 6); c.rotation.x = Math.PI / 2 - s * Math.atan2(dy, dz); bow.add(c); prev = [z, y]; });
    bow.add(K.ball(0.06, L.bowTip || P.gold, L.bowTip === 'G' ? 'glow' : 'metal', 0, 0.3, s * 0.98, 6, 5), K.cyl(0.075, 0.075, 0.07, 'E', 'cloth', 0, -0.05, s * 0.18, 7));
    bow.children[bow.children.length - 1].rotation.x = Math.PI / 2;
    if (L.bowSpikes) { const sp = K.cone(0.05, 0.22, C.bone, 'skin', 0, -0.08, s * 0.6, 5); sp.rotation.x = Math.PI; bow.add(sp); }
  }
  // the string (two halves) and the nocked arrow are placed in the world each frame; these are their shapes
  const strU = piv(0, 0, 0), strD = piv(0, 0, 0), arrow = piv(0, 0, 0);
  root.add(strU, strD, arrow);
  strU.add(K.M(new THREE.CylinderGeometry(0.018, 0.018, 1, 4).translate(0, 0.5, 0), P.cream, 'cloth', 0, 0, 0, { noLine: true }));
  strD.add(K.M(new THREE.CylinderGeometry(0.018, 0.018, 1, 4).translate(0, 0.5, 0), P.cream, 'cloth', 0, 0, 0, { noLine: true }));
  arrow.add(K.M(new THREE.CylinderGeometry(0.025, 0.025, 1.15, 5).translate(0, 0.575, 0), P.wood, 'wood', 0, 0, 0, { noLine: true }),
    K.M(new THREE.ConeGeometry(0.07, 0.2, 4).translate(0, 1.2, 0), L.arrowTip || P.steel, 'metal', 0, 0, 0, { noLine: true }),
    K.M(new THREE.BoxGeometry(0.16, 0.2, 0.02).translate(0, 0.12, 0), 'E', 'cloth', 0, 0, 0, { noLine: true }));
  return { root, parts: { hips, torso, head, ...Lg, armL: arm[-1], foreL: fore[-1], armR: arm[1], foreR: fore[1], weapon: bow, cape, strU, strD, arrow } };
}
// a robed caster. L: face, skin, skinK, skinD, horn, hair, beard, hat (wizard, hood, circlet, mitre, crown), staff (orb, rune, flame, censer, storm), wings
function caster(L = {}) {
  const sk = L.skin || P.skin, kk = L.skinK || 'skin';
  const root = piv(), hips = piv(0, 1.22, 0); root.add(hips);
  const skirt = K.cone(0.66, 1.3, 'T', 'cloth', 0, -0.6, 0, 12);
  const stole = K.rbox(0.18, 0.95, 0.05, 'E', 'cloth', 0, -0.5, 0.45, 0.02); stole.rotation.x = -0.36;
  hips.add(skirt, K.ring(0.6, 0.07, 'E', 'cloth', 0, -1.16, 0), K.ring(0.36, 0.075, 'E', 'cloth', 0, -0.02, 0), K.rbox(0.2, 0.18, 0.09, P.gold, 'metal', 0, -0.02, 0.38, 0.03), stole);
  if (L.tatter) for (let i = 0; i < 6; i++) { const a = i / 6 * Math.PI * 2; const tt = K.cone(0.1, 0.3, 'T', 'cloth', Math.sin(a) * 0.6, -1.3, Math.cos(a) * 0.6, 4); tt.rotation.x = Math.PI; hips.add(tt); }
  const torso = piv(0, 0.04, 0); hips.add(torso);
  torso.add(K.rbox(0.72, 0.58, 0.52, 'T', 'cloth', 0, 0.26, 0, 0.15), K.rbox(0.9, 0.22, 0.6, 'E', 'cloth', 0, 0.5, 0, 0.09), K.ball(0.09, P.gold, 'metal', 0, 0.5, 0.31, 7, 5));
  if (L.wings) for (const sx of [-1, 1]) {
    const w = piv(sx * 0.3, 0.5, -0.3); w.rotation.set(-0.35, sx * 0.4, -sx * 0.45); torso.add(w);
    const s = new THREE.Shape(); s.moveTo(0, 0); s.lineTo(sx * 0.1, 1.1); s.lineTo(sx * 0.95, 0.75); s.lineTo(sx * 0.7, 0.4); s.lineTo(sx * 0.8, 0.1); s.lineTo(sx * 0.4, 0.02);
    w.add(K.cap(0.05, 0.95, L.skinD || C.demonD, kk, 0, 0.55, 0, 6), K.M(new THREE.ExtrudeGeometry(s, { depth: 0.035, bevelEnabled: false }), 'T', 'membrane'));
  }
  const head = piv(0, 0.74, 0); torso.add(head);
  const fg = piv(0, 0, 0); head.add(fg);
  const hatK = L.hat || 'wizard';
  if (!L.face) {
    const beard = K.cone(0.19, 0.44, P.cream, 'hair', 0, -0.3, 0.2, 8); beard.rotation.x = Math.PI + 0.25;
    head.add(K.ball(0.3, sk, kk), beard, K.rbox(0.1, 0.1, 0.1, sk, kk, 0, -0.02, 0.3, 0.03), K.rbox(0.36, 0.06, 0.08, P.cream, 'hair', 0, 0.13, 0.25, 0.02)); eyes(head, 0.04, 0.27, 0.1);
  } else face(fg, { face: L.face, skin: sk, skinK: kk, skinD: L.skinD, horn: L.horn, hair: L.hair, beard: L.beard }, 0.3);
  // the hat is its own part (it flies off when the caster falls)
  const hat = piv(0, hatK === 'wizard' ? 0.17 : 0, 0); head.add(hat);
  if (hatK === 'wizard') {
    const cone = K.cone(0.33, 0.95, 'E', 'cloth', 0, 0.5, -0.06, 10); cone.rotation.x = -0.22;
    const tipC = K.cone(0.11, 0.34, 'E', 'cloth', 0, 0.98, -0.3, 6); tipC.rotation.x = -1.1;
    hat.add(K.cyl(0.56, 0.56, 0.06, 'E', 'cloth', 0, 0, 0, 14), cone, tipC, K.cyl(0.34, 0.33, 0.1, 'T', 'cloth', 0, 0.08, -0.01, 12), K.ball(0.07, P.gold, 'metal', 0, 1.12, -0.42, 6, 5));
  } else gear(hat, hatK, 0.3, { hair: L.hair });
  const arm = {}, fore = {};
  for (const sx of [-1, 1]) {
    const a = piv(sx * 0.46, 0.42, 0); a.add(K.ball(0.19, 'T', 'cloth'), K.cap(0.12, 0.18, 'T', 'cloth', 0, -0.2, 0));
    const f = piv(0, -0.36, 0); a.add(f);
    const sleeve = K.cone(0.22, 0.36, 'T', 'cloth', 0, -0.1, 0, 10); sleeve.rotation.x = Math.PI; f.add(sleeve, K.ring(0.2, 0.04, 'E', 'cloth', 0, -0.27, 0)); mitt(f, sk, kk, -0.36, sx, 0.15, 0);
    torso.add(a); arm[sx] = a; fore[sx] = f;
  }
  const staff = piv(0, -0.36, 0.05); fore[1].add(staff);
  const sw = L.staff || 'orb';
  staff.add(K.cyl(0.055, 0.06, 2.3, sw === 'censer' ? P.gold : sw === 'storm' ? C.dsteel : P.woodD, sw === 'censer' || sw === 'storm' ? 'metal' : 'wood', 0, 0.4, 0, 7));
  if (sw === 'orb') {
    staff.add(K.ring(0.12, 0.04, P.gold, 'metal', 0, 1.36, 0), K.ball(0.25, 'G', 'glow', 0, 1.66, 0, 12, 9));
    for (const s of [-1, 1]) { const cr = K.cone(0.06, 0.4, P.gold, 'metal', s * 0.2, 1.6, 0, 5); cr.rotation.z = -s * 0.5; staff.add(cr); }
  } else if (sw === 'rune') {
    staff.add(K.rbox(0.62, 0.36, 0.36, P.stoneD, 'stone', 0, 1.62, 0, 0.06), K.rbox(0.66, 0.08, 0.4, P.gold, 'metal', 0, 1.62, 0, 0.02), K.rbox(0.2, 0.22, 0.05, 'G', 'glow', 0, 1.62, 0.19, 0.02), K.rbox(0.2, 0.22, 0.05, 'G', 'glow', 0, 1.62, -0.19, 0.02));
  } else if (sw === 'flame') {
    staff.add(K.cyl(0.2, 0.08, 0.2, P.gold, 'metal', 0, 1.4, 0, 8), K.cone(0.22, 0.6, 'G', 'glow', 0, 1.78, 0, 7));
    for (const [dx, dz, h] of [[0.12, 0.05, 0.4], [-0.1, -0.06, 0.45], [0.02, -0.12, 0.35]]) staff.add(K.cone(0.09, h, 'G', 'glow', dx, 1.65 + h / 2, dz, 5));
  } else if (sw === 'censer') {
    const hook = K.M(new THREE.TorusGeometry(0.18, 0.035, 5, 10, Math.PI), P.gold, 'metal', 0.18, 1.55, 0); staff.add(hook);
    staff.add(K.cyl(0.015, 0.015, 0.4, P.gold, 'metal', 0.36, 1.35, 0, 4), K.ball(0.17, P.gold, 'metal', 0.36, 1.08, 0, 9, 7), K.ball(0.1, 'G', 'glow', 0.36, 1.12, 0.1, 6, 5), K.cone(0.08, 0.16, P.gold, 'metal', 0.36, 1.25, 0, 6));
    staff.add(K.rbox(0.07, 0.42, 0.06, P.gold, 'metal', 0, 1.6, 0, 0.02), K.rbox(0.3, 0.07, 0.06, P.gold, 'metal', 0, 1.62, 0, 0.02));
  } else if (sw === 'storm') {
    for (const s of [-1, 0, 1]) { const t = K.cone(0.05, 0.6, C.dsteel, 'metal', s * 0.18, 1.85 - Math.abs(s) * 0.1, 0, 4); t.rotation.z = -s * 0.25; staff.add(t); }
    staff.add(K.rbox(0.48, 0.1, 0.1, C.dsteelD, 'metal', 0, 1.55, 0, 0.03), K.ball(0.16, 'G', 'glow', 0, 1.72, 0, 9, 7));
  }
  staff.rotation.x = 0.08;
  return { root, parts: { hips, torso, head, hat, armL: arm[-1], foreL: fore[-1], armR: arm[1], foreR: fore[1], weapon: staff } };
}
// a flying beast. L.kind: bat, gargoyle, bird, wyvern (with an orc rider), wraith
function flyer(L = {}) {
  const kind = L.kind || 'bat';
  const sk = kind === 'gargoyle' ? C.stone : kind === 'bird' ? C.bird : kind === 'wyvern' ? C.wyv : kind === 'wraith' ? C.ghost : P.bat;
  const skD = kind === 'gargoyle' ? P.stoneD : kind === 'bird' ? C.birdD : kind === 'wyvern' ? C.wyvD : kind === 'wraith' ? C.ghostD : P.batD;
  const kk = kind === 'gargoyle' ? 'stone' : kind === 'bird' ? 'cloth' : kind === 'wraith' ? 'cloth' : 'ogre';
  const root = piv(), body = piv(0, 2.4, 0); root.add(body);
  if (kind === 'wraith') {
    // a hooded robe with no legs, trailing rags
    const robe = K.cone(0.5, 1.3, sk, kk, 0, -0.35, -0.05, 10); robe.rotation.x = Math.PI - 0.35;
    body.add(robe, K.ball(0.38, sk, kk, 0, 0.18, 0.05, 12, 9), K.ring(0.36, 0.06, 'T', 'cloth', 0, 0.1, 0.05), K.rbox(0.3, 0.7, 0.05, 'T', 'cloth', 0, -0.1, 0.38, 0.02));
    for (let i = 0; i < 5; i++) { const a = (i / 4 - 0.5) * 2.2; const tt = K.cone(0.1, 0.55, i % 2 ? 'T' : skD, 'cloth', Math.sin(a) * 0.38, -0.9, -0.3 + Math.cos(a) * 0.1, 4); tt.rotation.x = Math.PI - 0.5; body.add(tt); }
  } else if (kind === 'bird') {
    const core = K.ball(0.4, sk, kk, 0, 0, 0, 14, 10); core.scale.set(0.9, 0.85, 1.35);
    body.add(core, K.ball(0.3, 'T', 'cloth', 0, -0.1, 0.22, 12, 8), K.ring(0.33, 0.05, 'E', 'metal', 0, 0.04, 0));
    for (const sx of [-1, 1]) { const lg = K.cap(0.05, 0.22, C.beak, 'skin', sx * 0.15, -0.4, -0.05, 5); lg.rotation.x = 0.6; body.add(lg); }
  } else {
    const core = K.ball(kind === 'wyvern' ? 0.46 : 0.42, sk, kk, 0, 0, 0, 14, 10); core.scale.set(1, 0.9, kind === 'wyvern' ? 1.55 : 1.25);
    body.add(core, K.ball(0.31, 'T', 'cloth', 0, -0.14, 0.17, 12, 8), K.ring(0.34, 0.055, 'E', 'metal', 0, 0.03, 0));
    for (const sx of [-1, 1]) { const lg = K.cap(0.07, 0.24, skD, kk, sx * 0.18, -0.42, -0.05, 6); lg.rotation.x = 0.4; body.add(lg, K.cone(0.06, 0.14, P.cream, 'skin', sx * 0.18, -0.6, 0.04, 5)); }
    if (kind === 'wyvern') {
      // a saddle, and the orc riding it, team cloth on its back
      body.add(K.rbox(0.5, 0.12, 0.6, P.leather, 'leather', 0, 0.38, -0.05, 0.05), K.rbox(0.58, 0.05, 0.4, 'T', 'cloth', 0, 0.33, -0.05, 0.02));
      const rider = piv(0, 0.42, -0.05); body.add(rider);
      rider.add(K.rbox(0.5, 0.5, 0.36, 'T', 'cloth', 0, 0.3, 0, 0.12), K.rbox(0.52, 0.1, 0.38, P.leatherD, 'leather', 0, 0.1, 0, 0.03));
      for (const sx of [-1, 1]) rider.add(K.cap(0.08, 0.2, C.orc, 'ogre', sx * 0.3, 0.05, 0.12, 6), K.cap(0.08, 0.3, C.orc, 'ogre', sx * 0.28, 0.35, 0.2, 6));
      const rh = piv(0, 0.72, 0.03); rider.add(rh); face(rh, { face: 'orc', skin: C.orc, skinK: 'ogre' }, 0.2); gear(rh, 'mohawk', 0.2);
      const sp = K.cyl(0.025, 0.025, 1.6, P.wood, 'wood', 0.32, 0.6, 0.2, 5); sp.rotation.x = 0.9; rider.add(sp, K.cone(0.06, 0.2, P.steel, 'metal', 0.32, 1.1, 0.9, 4));
      rider.children[rider.children.length - 1].rotation.x = 0.9;
    }
    if (kind === 'gargoyle') for (const sx of [-1, 1]) body.add(K.cone(0.08, 0.3, P.stoneD, 'stone', sx * 0.12, 0.38, -0.15 + sx * 0, 5));
  }
  const head = piv(0, kind === 'wraith' ? 0.38 : 0.2, kind === 'wyvern' ? 0.68 : kind === 'wraith' ? 0.08 : 0.46); body.add(head);
  if (kind === 'wraith') {
    const hood = K.M(new THREE.SphereGeometry(0.36, DET ? 12 : 8, DET ? 9 : 5, Math.PI * 0.75, Math.PI * 1.5, 0, Math.PI * 0.8), sk, kk, 0, 0, 0);
    const pt = K.cone(0.14, 0.4, sk, kk, 0, 0.25, -0.3, 6); pt.rotation.x = -1.1;
    head.add(hood, pt, K.ball(0.27, P.ink, 'wood', 0, -0.02, 0.06, 9, 7)); glowEyes(head, 0.0, 0.3, 0.1, 1.1);
  } else if (kind === 'bird') {
    const bk = K.cone(0.1, 0.32, C.beak, 'skin', 0, -0.04, 0.34, 6); bk.rotation.x = Math.PI / 2 + 0.25;
    head.add(K.ball(0.24, sk, kk), bk, K.ring(0.2, 0.04, 'E', 'cloth', 0, -0.12, 0)); eyes(head, 0.06, 0.18, 0.13, 0.8);
    const cr = K.cone(0.08, 0.35, 'E', 'cloth', 0, 0.22, -0.1, 5); cr.rotation.x = -0.8; cr.scale.set(1, 1, 0.4); head.add(cr);
  } else {
    const snout = K.cap(0.13, kind === 'wyvern' ? 0.36 : 0.16, sk, kk, 0, -0.05, kind === 'wyvern' ? 0.32 : 0.22, 8); snout.rotation.x = Math.PI / 2;
    head.add(K.ball(kind === 'wyvern' ? 0.25 : 0.28, sk, kk), snout, K.ball(0.075, 'G', 'glow', -0.11, 0.07, 0.21, 7, 5), K.ball(0.075, 'G', 'glow', 0.11, 0.07, 0.21, 7, 5));
    for (const sx of [-1, 1]) {
      const h = K.cone(0.08, kind === 'gargoyle' ? 0.5 : 0.4, kind === 'gargoyle' ? P.stoneD : P.cream, kind === 'gargoyle' ? 'stone' : 'skin', sx * 0.15, 0.26, -0.08, 6); h.rotation.set(-0.6, 0, -sx * 0.4);
      if (kind === 'wyvern') { head.add(h); continue; }
      const ear = K.cone(0.09, 0.24, skD, kind === 'gargoyle' ? 'stone' : 'membrane', sx * 0.25, 0.1, -0.05, 6); ear.rotation.z = -sx * 1.1; head.add(h, ear);
    }
    if (kind === 'wyvern') head.add(K.rbox(0.05, 0.16, 0.4, 'E', 'cloth', 0, 0.2, -0.1, 0.02));
  }
  const tail = piv(0, -0.05, kind === 'wyvern' ? -0.6 : -0.42); body.add(tail);
  if (kind === 'bird') {
    for (const a of [-0.35, 0, 0.35]) { const fe = K.rbox(0.14, 0.04, 0.65, a ? sk : 'E', 'cloth', Math.sin(a) * 0.15, 0, -0.32, 0.02); fe.rotation.y = a; tail.add(fe); }
  } else if (kind !== 'wraith') {
    const tl = K.cone(0.14, kind === 'wyvern' ? 1.3 : 0.8, sk, kk, 0, 0, kind === 'wyvern' ? -0.65 : -0.4, 8); tl.rotation.x = -Math.PI / 2;
    const sp = K.cone(0.18, 0.26, 'E', 'cloth', 0, 0, kind === 'wyvern' ? -1.36 : -0.86, 4); sp.rotation.x = -Math.PI / 2; sp.scale.set(1, 1, 0.3);
    tail.add(tl, sp);
  }
  const wing = {}, tip = {};
  for (const sx of [-1, 1]) {
    const w = piv(sx * 0.34, 0.12, 0), t = piv(sx * 0.66, 0, 0.1);
    const mem = kind === 'wraith' ? 'T' : kind === 'bird' ? sk : 'T', memK = kind === 'bird' || kind === 'wraith' ? 'cloth' : 'membrane';
    const shape = (pts) => { const s = new THREE.Shape(); s.moveTo(pts[0][0] * sx, pts[0][1]); for (const [px, pz] of pts.slice(1)) s.lineTo(px * sx, pz); const m = K.M(new THREE.ExtrudeGeometry(s, { depth: 0.035, bevelEnabled: false }), mem, memK); m.rotation.x = Math.PI / 2; m.position.y = 0.018; return m; };
    if (kind === 'bird') {
      // feathered: a row of long flight feathers instead of a membrane, the inner ones team coloured
      w.add(shape([[0, 0.18], [0.68, 0.16], [0.7, -0.2], [0, -0.3]]));
      for (let i = 0; i < 4; i++) w.add(K.rbox(0.13, 0.035, 0.5, i < 2 ? 'T' : sk, 'cloth', sx * (0.1 + i * 0.17), 0.0, -0.42, 0.02));
      t.add(shape([[0, 0.1], [0.6, 0.02], [0.75, -0.08], [0, -0.25]]));
      for (let i = 0; i < 4; i++) { const fe = K.rbox(0.13, 0.035, 0.62 - i * 0.05, i === 3 ? 'E' : skD, 'cloth', sx * (0.12 + i * 0.17), 0.0, -0.42 + i * 0.05, 0.02); fe.rotation.y = sx * i * 0.18; t.add(fe); }
    } else if (kind === 'wraith') {
      // ragged sleeves for wings
      w.add(shape([[0, 0.15], [0.68, 0.1], [0.66, -0.25], [0.5, -0.5], [0.35, -0.3], [0.2, -0.55], [0, -0.3]]));
      t.add(shape([[0, 0.06], [0.55, 0.0], [0.6, -0.15], [0.48, -0.55], [0.34, -0.3], [0.2, -0.6], [0, -0.4]]), K.cone(0.05, 0.25, sk, kk, sx * 0.55, 0.0, 0.04, 4));
    } else {
      const bone = K.cap(0.055, 0.56, skD, kk, sx * 0.33, 0, 0.1, 6); bone.rotation.z = Math.PI / 2;
      w.add(bone, shape([[0, 0.15], [0.68, 0.16], [0.7, -0.3], [0.45, -0.42], [0.22, -0.32], [0, -0.22]]));
      const bone2 = K.cap(0.045, 0.55, skD, kk, sx * 0.32, 0, 0.04, 6); bone2.rotation.z = Math.PI / 2 - sx * 0.08;
      t.add(bone2, shape([[0, 0.06], [0.62, 0.05], [0.66, -0.16], [0.45, -0.18], [0.33, -0.48], [0.15, -0.26], [0, -0.4]]), K.cone(0.055, 0.2, P.cream, 'skin', sx * 0.66, 0.05, 0.06, 5));
    }
    w.add(t); body.add(w); wing[sx] = w; tip[sx] = t;
  }
  return { root, parts: { body, head, tail, wingL: wing[-1], tipL: tip[-1], wingR: wing[1], tipR: tip[1] } };
}
// a siege engine. L.kind: catapult, orc (spiked, flings a goblin), bone (a skull for a stone), cannon (fires a ball from the muzzle)
function siege(L = {}) {
  const kind = L.kind || 'catapult';
  const wd = kind === 'bone' ? C.bone : kind === 'orc' ? P.woodD : kind === 'cannon' ? P.woodD : P.wood, wdD = kind === 'bone' ? C.boneD : kind === 'orc' ? '#4a2f1d' : P.woodD, wk = kind === 'bone' ? 'skin' : 'wood';
  const root = piv(), body = piv(); root.add(body);
  for (const sx of [-1, 1]) {
    body.add(K.rbox(0.2, 0.22, 2.0, wd, wk, sx * 0.5, 0.52, 0, 0.05));
    if (kind !== 'cannon') { body.add(K.rbox(0.17, 1.15, 0.17, wd, wk, sx * 0.5, 1.02, 0.2, 0.04)); const br = K.rbox(0.12, 0.9, 0.12, wdD, wk, sx * 0.5, 0.95, -0.15, 0.03); br.rotation.x = 0.55; body.add(br); }
    body.add(K.rbox(0.05, 0.52, 0.72, 'T', 'cloth', sx * 0.62, 0.74, -0.42, 0.02), K.rbox(0.06, 0.1, 0.74, 'E', 'cloth', sx * 0.63, 0.98, -0.42, 0.02));
    if (kind === 'orc') for (const z of [-0.8, 0, 0.8]) { const sp = K.cone(0.07, 0.4, C.iron, 'metal', sx * 0.66, 0.55, z, 5); sp.rotation.z = -sx * Math.PI / 2; body.add(sp); }
    if (kind === 'bone') for (const z of [-0.6, 0.2]) body.add(K.ball(0.14, C.bone, 'skin', sx * 0.5, 0.7, z, 8, 6));
  }
  body.add(K.rbox(1.04, 0.17, 0.2, wd, wk, 0, 0.54, -0.86, 0.04), K.rbox(1.04, 0.17, 0.2, wd, wk, 0, 0.54, 0.9, 0.04));
  if (kind !== 'cannon') body.add(K.rbox(1.14, 0.15, 0.2, wd, wk, 0, 1.55, 0.2, 0.04), K.rbox(0.84, 0.5, 0.52, kind === 'bone' ? P.dark : P.stoneD, 'stone', 0, 0.76, -0.62, 0.08), K.rbox(0.86, 0.08, 0.54, 'E', 'metal', 0, 1.03, -0.62, 0.02), K.ring(0.2, 0.05, P.gold, 'metal', 0, 1.55, 0.32));
  // the flag
  body.add(K.cyl(0.035, 0.035, 1.2, P.wood, 'wood', 0.32, 2.0, 0.8, 5), K.rbox(0.04, 0.44, 0.6, 'T', 'cloth', 0.32, 2.38, 0.52, 0.02), K.rbox(0.05, 0.08, 0.62, 'E', 'cloth', 0.32, 2.58, 0.52, 0.02));
  if (kind === 'orc') body.add(K.ball(0.16, C.bone, 'skin', 0.32, 2.66, 0.8, 8, 6), K.cyl(0.04, 0.04, 1.0, P.woodD, 'wood', -0.4, 1.95, -0.85, 5), K.ball(0.14, C.bone, 'skin', -0.4, 2.5, -0.85, 8, 6));
  if (kind === 'bone') { const sk2 = piv(0.32, 2.7, 0.8); body.add(sk2); face(sk2, { face: 'skull' }, 0.14); }
  const axle = {};
  for (const z of [-0.62, 0.62]) {
    const a = piv(0, 0.4, z); body.add(a);
    a.add(K.cyl(0.05, 0.05, 1.4, wdD, wk, 0, 0, 0, 6)); a.children[0].rotation.z = Math.PI / 2;
    for (const sx of [-1, 1]) {
      const wh = K.cyl(0.4, 0.4, 0.15, wdD, wk, sx * 0.68, 0, 0, 12); wh.rotation.z = Math.PI / 2;
      const hub = K.cyl(0.13, 0.13, 0.2, 'E', 'metal', sx * 0.7, 0, 0, 8); hub.rotation.z = Math.PI / 2;
      a.add(wh, hub);
      for (let i = 0; i < 4; i++) { const sp = K.rbox(0.06, 0.7, 0.07, wd, wk, sx * 0.75, 0, 0, 0.02); sp.rotation.x = i * Math.PI / 4; a.add(sp); }
      a.add(K.M(new THREE.TorusGeometry(0.4, 0.04, DET ? 5 : 3, DET ? 14 : 8), kind === 'bone' ? C.boneD : P.steelD, kind === 'bone' ? 'skin' : 'metal', sx * 0.68, 0, 0)); a.children[a.children.length - 1].rotation.y = Math.PI / 2;
      if (kind === 'orc') for (let i = 0; i < 4; i++) { const aa = i / 4 * Math.PI * 2, sp2 = K.cone(0.05, 0.18, C.iron, 'metal', sx * 0.68, Math.cos(aa) * 0.46, Math.sin(aa) * 0.46, 4); sp2.rotation.x = aa; a.add(sp2); }
    }
    axle[z < 0 ? 'axleB' : 'axleF'] = a;
  }
  if (kind === 'cannon') {
    // the barrel rests on a carriage and kicks back when it fires; the ball is drawn only in flight
    body.add(K.rbox(0.9, 0.5, 1.1, wdD, wk, 0, 0.82, -0.1, 0.06), K.rbox(0.94, 0.08, 1.14, P.gold, 'metal', 0, 1.08, -0.1, 0.02));
    const arm = piv(0, 1.2, -0.05); body.add(arm);
    const br = K.cyl(0.26, 0.34, 1.9, P.gold, 'metal', 0, 0, 0.45, 12); br.rotation.x = Math.PI / 2 - 0.3;
    arm.add(br, K.cyl(0.34, 0.34, 0.12, 'E', 'metal', 0, -0.25, -0.36, 12), K.cyl(0.31, 0.31, 0.12, 'E', 'metal', 0, 0.24, 1.21, 12), K.ball(0.26, P.gold, 'metal', 0, -0.31, -0.55, 10, 8),
      K.cyl(0.08, 0.08, 1.0, C.ironD, 'metal', 0, 0, 0, 6), K.cyl(0.2, 0.2, 0.06, P.ink, 'wood', 0, 0.29, 1.37, 10));
    arm.children[1].rotation.x = arm.children[2].rotation.x = arm.children[5].rotation.x = Math.PI / 2 - 0.3; arm.children[4].rotation.z = Math.PI / 2;
    // a sun on the barrel: the Dawn in Dawn Cannon
    arm.add(K.ball(0.12, 'G', 'glow', 0, 0.28, 0.35, 7, 5));
    const stone = piv(0, 0.3, 1.42); arm.add(stone); stone.add(K.ball(0.2, P.ink, 'metal', 0, 0, 0, DET ? 10 : 7, DET ? 7 : 5));
    // a powder keg instead of a winch, so the part list stays the same
    const winch = piv(0, 0.75, -1.0); body.add(winch);
    winch.add(K.cyl(0.24, 0.24, 0.5, P.wood, 'wood', 0, 0, 0, 10), K.ring(0.25, 0.035, P.steelD, 'metal', 0, 0.15, 0), K.ring(0.25, 0.035, P.steelD, 'metal', 0, -0.15, 0)); winch.children[0].rotation.z = 0;
    return { root, parts: { body, ...axle, arm, stone, winch } };
  }
  const arm = piv(0, 0.98, 0.1); body.add(arm);
  arm.add(K.rbox(0.15, 1.75, 0.15, wdD, wk, 0, 0.86, 0, 0.04), K.cyl(0.27, 0.2, 0.2, kind === 'bone' ? C.bone : P.leather, kind === 'bone' ? 'skin' : 'leather', 0, 1.78, 0.1, 9), K.ring(0.1, 0.045, P.gold, 'metal', 0, 0.05, 0),
    K.ring(0.1, 0.04, P.rope, 'cloth', 0, 0.5, 0), K.ring(0.1, 0.04, P.rope, 'cloth', 0, 1.2, 0));
  const stone = piv(0, 1.9, 0.12); arm.add(stone);
  if (kind === 'orc') {
    // a goblin, curled up and ready to be flung
    stone.add(K.ball(0.2, C.goblin, 'skin', 0, 0, 0, 9, 7), K.rbox(0.22, 0.12, 0.2, 'T', 'cloth', 0, -0.06, 0, 0.04));
    for (const sx of [-1, 1]) { const e = K.cone(0.06, 0.24, C.goblin, 'skin', sx * 0.2, 0.08, 0, 5); e.rotation.z = -sx * 1.3; stone.add(e); }
    eyes(stone, 0.04, 0.17, 0.07, 0.6);
  } else if (kind === 'bone') { const g = piv(0, 0, 0); stone.add(g); face(g, { face: 'skull' }, 0.2); }
  else stone.add(K.M(new THREE.DodecahedronGeometry(0.22, DET ? 1 : 0), P.rock, 'stone'));
  const winch = piv(0, 0.62, -1.0); body.add(winch);
  winch.add(K.cyl(0.13, 0.13, 0.9, P.rope, 'cloth', 0, 0, 0, 8)); winch.children[0].rotation.z = Math.PI / 2;
  for (const sx of [-1, 1]) { const h = K.rbox(0.05, 0.42, 0.06, wdD, wk, sx * 0.48, 0, 0, 0.02); winch.add(h); const k2 = K.rbox(0.05, 0.36, 0.06, wdD, wk, sx * 0.48, 0, 0, 0.02); k2.rotation.x = Math.PI / 2; winch.add(k2); }
  return { root, parts: { body, ...axle, arm, stone, winch } };
}

export const TYPES = ['soldier', 'brute', 'archer', 'caster', 'flyer', 'siege'];
const MAKE = { soldier, brute, archer, caster, flyer, siege };
// every unit has its own look on one of the six bodies (the body sets how it moves); size scales the body
export const LOOKS = {
  soldier: { arch: 'soldier' }, brute: { arch: 'brute' }, archer: { arch: 'archer' }, caster: { arch: 'caster' }, flyer: { arch: 'flyer' }, siege: { arch: 'siege' },
  // melee
  'Winterguard Knight': { arch: 'soldier', gait: 'march', L: { helm: 'greathelm', weapon: 'longsword', off: 'kite', back: 'fur' } },
  'Pikeman': { arch: 'soldier', atk: 'pike', L: { helm: 'kettle', armor: 'leather', weapon: 'pike', off: 'buckler', back: 'banner', beard: true, hair: P.hair } },
  'Frostbreaker': { arch: 'soldier', size: 0.95, atk: 'slam', gait: 'stomp', L: { face: 'dwarf', skin: C.dwarf, hair: C.hairW, helm: 'horned', weapon: 'hammer', off: 'none', back: 'fur', lg: 0.72 } },
  'Nightblade': { arch: 'soldier', atk: 'stab', gait: 'sneak', L: { face: 'elf', skin: C.elf, helm: 'cowl', armor: 'leather', weapon: 'dagger', off: 'dagger', back: 'cape' } },
  'Grunt': { arch: 'soldier', atk: 'hack', gait: 'swagger', L: { face: 'orc', skin: C.orc, skinK: 'ogre', skinD: C.orcD, helm: 'mohawk', armor: 'bare', weapon: 'cleaver', off: 'none', back: 'none' } },
  'Cinder Ghoul': { arch: 'soldier', atk: 'claw', gait: 'lope', L: { face: 'ghoul', skin: C.ghoul, skinK: 'skin', helm: 'none', armor: 'rags', weapon: 'claws', off: 'claws', back: 'none' } },
  'Wight': { arch: 'soldier', L: { face: 'skull', helm: 'ironcrown', armor: 'dark', weapon: 'rusty', off: 'shield', back: 'tatters' } },
  'Fallen Lancer': { arch: 'soldier', size: 1.05, atk: 'lance', gait: 'stride', L: { helm: 'halo', armor: 'dark', weapon: 'lance', off: 'kite', back: 'wings' } },
  'Skeleton': { arch: 'soldier', size: 0.85, gait: 'rattle', die: 'crumble', loose: { weapon: 'y', head: 'y' }, L: { armor: 'ribs', helm: 'none', weapon: 'rusty', off: 'buckler', back: 'none' } },
  'Flung Goblin': { arch: 'soldier', size: 0.62, atk: 'chop', gait: 'scurry', L: { face: 'goblin', skin: C.goblin, skinD: C.orcD, helm: 'none', armor: 'bare', weapon: 'dagger', off: 'none', back: 'none', lg: 0.8 } },
  'Ironhide': { arch: 'brute', L: { iron: true, weapon: 'axe' } },
  // the six spawners that replaced the economy buildings (2026-12-19): drawn-in-code looks, used until (or if) their Blender models load
  'Thunder Rider': { arch: 'soldier', size: 1.1, atk: 'lance', gait: 'stride', L: { helm: 'kettle', armor: 'plate', weapon: 'lance', off: 'kite', back: 'cape', hair: P.hair } },
  'Paladin': { arch: 'soldier', size: 1.05, gait: 'march', L: { helm: 'greathelm', armor: 'plate', weapon: 'longsword', off: 'shield', back: 'cape' } },
  'Frost Wolf': { arch: 'soldier', size: 0.8, atk: 'claw', gait: 'lope', L: { face: 'ghoul', skin: C.birdD, skinD: C.ice, skinK: 'skin', helm: 'none', armor: 'rags', weapon: 'claws', off: 'claws', back: 'none', lg: 0.8 } },
  'Shade Imp': { arch: 'soldier', size: 0.6, atk: 'chop', gait: 'scurry', L: { face: 'demon', skin: C.demon, skinD: C.demonD, skinK: 'skin', helm: 'none', armor: 'bare', weapon: 'dagger', off: 'none', back: 'wings', lg: 0.8 } },
  'Earthshaker': { arch: 'brute', size: 1.15, atk: 'sweep', L: { skin: C.stone, skinD: C.stoneL, skinK: 'stone', iron: true, weapon: 'club' } },
  'Greater Demon': { arch: 'brute', atk: 'sweep', L: { head: 'demon', skin: C.demon, skinD: C.demonD, skinK: 'ogre', wings: true, weapon: 'blade' } },
  'Bone Colossus': { arch: 'brute', L: { head: 'skull', skin: C.bone, skinD: C.boneD, skinK: 'skin', weapon: 'femur' } },
  // ranged
  'Ember Archer': { arch: 'archer', L: { hood: 'cap', hair: P.hair, arrowTip: C.red } },
  'Stormbow': { arch: 'archer', L: { face: 'elf', skin: C.elf, hood: 'hair', hair: C.hairG, recurve: true, bow: '#e7dcc4', bowTip: 'G', capeHex: 'T' } },
  'Headhunter': { arch: 'archer', L: { face: 'orc', skin: C.orc, skinK: 'ogre', skinD: C.orcD, hood: 'headdress', cape: false, bow: C.bone, bowK: 'skin', bowSpikes: true, trophies: true, sleeve: true, chest: C.orc, chestK: 'ogre' } },
  'Rimefiend': { arch: 'archer', L: { face: 'rime', skin: C.rime, skinD: C.rimeD, skinK: 'ogre', horn: C.ice, hood: 'none', cape: false, tail: true, recurve: true, bow: C.ice, bowK: 'metal', bowTip: 'G', arrowTip: C.ice, sleeve: true, legs: C.rimeD } },
  // casters
  'Runecaster': { arch: 'caster', size: 0.9, atk: 'quake', L: { face: 'dwarf', skin: C.dwarf, hair: C.hairR, hat: 'hood', staff: 'rune' } },
  'Flame Adept': { arch: 'caster', atk: 'push', L: { face: 'elf', skin: C.elf, hair: C.hairR, hat: 'circlet', staff: 'flame' } },
  'Pale Priest': { arch: 'caster', atk: 'censer', L: { face: 'skull', hat: 'mitre', staff: 'censer', tatter: true } },
  'Firebrand': { arch: 'caster', size: 0.9, atk: 'push', L: { face: 'dwarf', skin: C.dwarf, hair: C.hairR, hat: 'hood', staff: 'flame' } },
  'Storm Tyrant': { arch: 'caster', size: 1.15, atk: 'call', L: { face: 'demon', skin: C.demon, skinD: C.demonD, skinK: 'ogre', hat: 'crown', staff: 'storm', wings: true } },
  // flyers
  'Frostwing': { arch: 'flyer', L: { kind: 'bird' } },
  'Wyvern Rider': { arch: 'flyer', size: 1.15, L: { kind: 'wyvern' } },
  'Wraith': { arch: 'flyer', die: 'fade', L: { kind: 'wraith' } },
  'Gargoyle': { arch: 'flyer', L: { kind: 'gargoyle' } },
  // Beastkin and Automata (2026-12-22): stand-ins on the six bodies, until their own models are made
  'Cinderfox': { arch: 'soldier', size: 0.7, atk: 'claw', gait: 'lope', L: { face: 'ghoul', skin: '#d9763a', skinD: '#8a3f1c', skinK: 'skin', helm: 'none', armor: 'bare', weapon: 'claws', off: 'claws', back: 'none', lg: 0.8 } },
  'Duskpanther': { arch: 'soldier', size: 0.95, atk: 'claw', gait: 'lope', L: { face: 'ghoul', skin: '#4b4160', skinD: '#2c2540', skinK: 'skin', helm: 'none', armor: 'bare', weapon: 'claws', off: 'claws', back: 'none' } },
  'Burrowback': { arch: 'soldier', atk: 'claw', gait: 'stomp', L: { face: 'dwarf', skin: '#8a745a', skinD: '#5b4a38', hair: '#e6dcc4', helm: 'none', armor: 'bare', weapon: 'claws', off: 'claws', back: 'fur', lg: 0.72 } },
  'Rimehorn': { arch: 'brute', size: 1.05, atk: 'sweep', L: { skin: '#a9bccb', skinD: '#6f8597', skinK: 'ogre', weapon: 'club' } },
  'Stormcrow': { arch: 'flyer', size: 0.8, L: { kind: 'bird' } },
  'Coldsteel Sentry': { arch: 'archer', L: { hood: 'none', cape: false, skin: P.steel, skinD: P.steelD, skinK: 'metal', bow: P.steelD, bowK: 'metal', sleeve: true, chest: P.steel, chestK: 'metal', arrowTip: C.ice } },
  'Cobblekin': { arch: 'soldier', size: 0.75, atk: 'slam', gait: 'stomp', L: { face: 'dwarf', skin: C.stone, skinD: C.stoneL, skinK: 'stone', helm: 'none', armor: 'bare', weapon: 'hammer', off: 'none', back: 'none', lg: 0.72 } },
  'Decoy': { arch: 'soldier', gait: 'march', L: { helm: 'greathelm', armor: 'plate', weapon: 'longsword', off: 'kite', back: 'none' } },
  'Furnace Golem': { arch: 'brute', size: 1.1, atk: 'sweep', L: { skin: '#5d6468', skinD: '#3a3f43', skinK: 'metal', iron: true, weapon: 'club' } },
  'Spark Drone': { arch: 'flyer', size: 0.75, L: { kind: 'gargoyle' } },
  // siege
  'Dawn Cannon': { arch: 'siege', die: 'cannon', L: { kind: 'cannon' }, cannon: true, launch: [0, 0.3, 1.42] },
  'Doomflinger': { arch: 'siege', L: { kind: 'orc' } },
  'Bonehurler': { arch: 'siege', L: { kind: 'bone' } },
};
// the old fallback by unit kind, for a unit with no look of its own
function kindBody(u) {
  if (u.kind === 'flying') return 'flyer';
  if (u.kind === 'siege') return 'siege';
  if (u.kind === 'caster') return 'caster';
  if (u.kind === 'ranged') return 'archer';
  return u.at === 'Heavy' && (u.sf === 'Orcs' || u.sf === 'Demons') ? 'brute' : 'soldier';
}
export const lookFor = u => (LOOKS[u.name] ? u.name : kindBody(u));
export const bodyFor = u => LOOKS[lookFor(u)].arch;
export const lookSize = key => (LOOKS[key] && LOOKS[key].size) || 1;
// how big each body is drawn (lane3d multiplies by the unit's own radius) and how long its death lasts
export const BODY_SIZE = { soldier: 1, brute: 0.84, archer: 1, caster: 0.95, flyer: 0.95, siege: 0.9 };
export const SCALE = 1.0;
export const DEATH = { soldier: 2.1, brute: 2.3, archer: 2.1, caster: 2.1, flyer: 2.3, siege: 2.3 };
// parts that fly loose when the unit dies, with the axis of the part that ends up pointing up when it lies on the ground
const LOOSE = { soldier: { weapon: 'y' }, brute: { weapon: 'y' }, archer: { weapon: 'x' }, caster: { weapon: 'x', hat: 'y' }, flyer: {}, siege: { axleF: 'x', stone: 'y' } };

// ---------- baking: each part becomes one geometry in the part's own space ----------
const _inv = new THREE.Matrix4(), _mm = new THREE.Matrix4(), _box = new THREE.Box3(), _v = new THREE.Vector3(), _n = new THREE.Vector3(), _nm = new THREE.Matrix3();
function bakeBody(make, det = 1) {
  DET = det; let built; try { built = make(); } finally { DET = 1; }
  const { root, parts } = built;
  const names = Object.keys(parts), list = names.map(n => parts[n]);
  root.updateMatrixWorld(true);
  const partOf = o => { for (let p = o.parent; p; p = p.parent) { const i = list.indexOf(p); if (i >= 0) return i; } return -1; };
  // every primitive's box in the body's rest space: for the contact shade where one piece meets another
  const prims = [];
  root.traverse(o => { if (o.isMesh) { o.geometry.computeBoundingBox(); const b = o.geometry.boundingBox.clone().applyMatrix4(o.matrixWorld); prims.push({ o, b }); } });
  const geos = list.map(() => []);
  for (const { o, b } of prims) {
    const i = partOf(o); if (i < 0) continue;
    _inv.copy(list[i].matrixWorld).invert(); _mm.multiplyMatrices(_inv, o.matrixWorld);
    const g0 = o.geometry.index ? o.geometry.toNonIndexed() : o.geometry.clone();
    const [hex, k] = o.userData.paint, mask = hex === 'T' ? 1 : hex === 'E' ? 2 : hex === 'G' ? 4 : 0, cell = cellOf(mask ? NEUTRAL : hex, k);
    const n = g0.attributes.position.count, pos = g0.attributes.position, nor = g0.attributes.normal, uv = g0.attributes.uv;
    // painted light: lighter toward the top of each piece and on faces turned up, darker under it and where pieces meet
    const shade = new Float32Array(n);
    _nm.getNormalMatrix(o.matrixWorld);
    const h = Math.max(0.05, b.max.y - b.min.y);
    for (let v = 0; v < n; v++) {
      _v.fromBufferAttribute(pos, v).applyMatrix4(o.matrixWorld); _n.fromBufferAttribute(nor, v).applyMatrix3(_nm).normalize();
      const ty = (_v.y - b.min.y) / h;
      let sh = 0.8 + 0.26 * Math.pow(ty, 0.8) + 0.12 * _n.y;
      if (mask !== 4) {
        _v.addScaledVector(_n, 0.07); let occ = 0;
        for (const p of prims) if (p.o !== o && p.b.containsPoint(_v)) occ++;
        sh *= Math.max(0.62, Math.pow(0.82, occ));
      }
      shade[v] = sh;
    }
    const cx = (cell.i % AT_COLS) * CELL + PAD, cy = Math.floor(cell.i / AT_COLS) * CELL + PAD, inner = CELL - 2 * PAD;
    const nuv = new Float32Array(n * 2);
    for (let v = 0; v < n; v++) {
      const u0 = clamp01(uv ? uv.getX(v) : 0.5), v0 = clamp01(uv ? uv.getY(v) : 0.5);
      nuv[v * 2] = (cx + u0 * inner) / AT; nuv[v * 2 + 1] = 1 - (cy + (1 - v0) * inner) / AT;
    }
    const mk = (g, m, sh) => { const out = new THREE.BufferGeometry(); g.applyMatrix4(_mm); out.setAttribute('position', g.attributes.position); out.setAttribute('normal', g.attributes.normal); out.setAttribute('uv', new THREE.BufferAttribute(nuv.slice(), 2)); out.setAttribute('aMask', new THREE.BufferAttribute(new Float32Array(n).fill(m), 1)); out.setAttribute('aShade', new THREE.BufferAttribute(sh, 1)); return out; };
    geos[i].push(mk(g0.clone(), mask, shade));
    // outline shell: the same piece with its triangles turned inside out; the shader pushes it out on screen,
    // so only a thin dark rim shows around each piece. Full models only.
    if (det && mask !== 4 && !o.userData.noLine) {
      const hull = g0.clone();
      for (let v = 0; v < n; v += 3) for (const a of [hull.attributes.position, hull.attributes.normal, hull.attributes.uv].filter(Boolean)) { const s2 = a.itemSize; for (let j = 0; j < s2; j++) { const t1 = a.array[(v + 1) * s2 + j]; a.array[(v + 1) * s2 + j] = a.array[(v + 2) * s2 + j]; a.array[(v + 2) * s2 + j] = t1; } }
      geos[i].push(mk(hull, 3, new Float32Array(n).fill(1)));
    }
  }
  const parent = list.map(p => { for (let q = p.parent; q; q = q.parent) { const j = list.indexOf(q); if (j >= 0) return j; } return -1; });
  const rest = list.map((p, i) => { const m = new THREE.Matrix4(); _inv.copy(parent[i] < 0 ? root.matrixWorld : list[parent[i]].matrixWorld).invert(); m.multiplyMatrices(_inv, p.matrixWorld); return m; });
  const merged = geos.map(mergeGeos);
  // eight corners of each part's box, to keep a falling body on the ground; and each part's centre, to spin loose parts around
  const pts = merged.map(g => { if (!g.attributes.position.count) return []; g.computeBoundingBox(); const b = g.boundingBox, out = []; for (const x of [b.min.x, b.max.x]) for (const y of [b.min.y, b.max.y]) for (const z of [b.min.z, b.max.z]) out.push(new THREE.Vector3(x, y, z)); return out; });
  const centre = merged.map(g => g.boundingBox ? g.boundingBox.getCenter(new THREE.Vector3()) : new THREE.Vector3());
  const lowest = merged.map(g => g.boundingBox ? g.boundingBox.getSize(new THREE.Vector3()) : new THREE.Vector3(0.2, 0.2, 0.2));
  const idx = {}; names.forEach((nm, i) => idx[nm] = i);
  let tris = 0; for (const g of merged) tris += g.attributes.position.count / 3;
  return { names, idx, parent, rest, geos: merged, pts, centre, size: lowest, tris };
}
function mergeGeos(gs) {
  let n = 0; for (const g of gs) n += g.attributes.position.count;
  const pos = new Float32Array(n * 3), nor = new Float32Array(n * 3), uv = new Float32Array(n * 2), mk = new Float32Array(n), sh = new Float32Array(n); let o = 0;
  for (const g of gs) { const c = g.attributes.position.count; pos.set(g.attributes.position.array, o * 3); nor.set(g.attributes.normal.array, o * 3); uv.set(g.attributes.uv.array, o * 2); mk.set(g.attributes.aMask.array, o); sh.set(g.attributes.aShade.array, o); o += c; }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setAttribute('normal', new THREE.BufferAttribute(nor, 3)); g.setAttribute('uv', new THREE.BufferAttribute(uv, 2));
  g.setAttribute('aMask', new THREE.BufferAttribute(mk, 1)); g.setAttribute('aShade', new THREE.BufferAttribute(sh, 1));
  g.computeBoundingSphere(); if (n) g.computeBoundingBox(); return g;
}

// ---------- animation state, one per unit on screen ----------
// timings in seconds: wind-up before the blow, follow-through after it, both squeezed to fit fast attackers
const WIND = { soldier: 0.42, brute: 0.62, archer: 0.75, caster: 0.6, flyer: 0.4, siege: 0.7 };
const FOLLOW = { soldier: 0.45, brute: 0.6, archer: 0.45, caster: 0.5, flyer: 0.45, siege: 0.9 };
const STRIDE = { soldier: 2.3, brute: 2.6, archer: 2.3, caster: 2.0, flyer: 3.0, siege: 2.6 }; // body units travelled per full walk cycle
const tWind = (type, ivl) => Math.min(WIND[type], ivl * 0.55), tFollow = (type, ivl) => Math.min(FOLLOW[type], ivl * 0.42);

export function newState(r, u) {
  const seed = (u.id * 2654435761) >>> 0;
  Object.assign(r, { t: (seed % 1000) / 97, phase: (seed % 628) / 100, spd: 0, walk: 0, eng: 0, atkT: 9, cd: u.cd, hitPrev: u.hit || 0, hitT: 9, dodgeT: 9, wind: 0, seed, shot: null, lastW: null, loose: null, dead0: null });
}
const _w = new THREE.Vector3();
// moves one unit's animation clock on; mv is how far it moved this frame, in world units; size is its drawn scale
export function step(r, u, sdt, mv, size, inRange) {
  const frozen = u.frozenT > 0 || u.stunT > 0;
  const dt = frozen ? 0 : sdt;
  r.t += dt;
  if (sdt > 0) { const sp = mv / sdt; r.spd = lerp(r.spd, sp, Math.min(1, sdt * 10)); }
  r.walk = lerp(r.walk, frozen ? r.walk : r.spd > 0.35 * size ? 1 : 0, Math.min(1, sdt * 9));
  if (!frozen) r.phase += (mv / (STRIDE[r.type] * strideOf(r) * size)) * Math.PI * 2;
  r.eng = lerp(r.eng, inRange && r.walk < 0.6 ? 1 : 0, Math.min(1, sdt * 6));
  if (u.cd > r.cd + 0.05) { r.atkT = 0; r.shot = r.tgPos ? { from: null, to: r.tgPos.clone(), t: 0 } : null; } else r.atkT += dt;
  r.cd = u.cd;
  const W = tWind(r.type, u.ivl);
  r.wind = !frozen && inRange && u.cd > 0 && u.cd < W ? ease(1 - u.cd / W) : (frozen ? r.wind : 0);
  if ((u.hit || 0) > r.hitPrev + 0.02 && !(access() && access().calm)) r.hitT = 0; else r.hitT += sdt; // Calm effects: no flinch
  if ((u.hit || 0) < 0 && r.hitPrev >= 0) r.dodgeT = 0; else r.dodgeT += sdt;
  r.hitPrev = u.hit || 0;
  if (r.shot) r.shot.t += sdt;
}

// ---------- poses: each part gets a local rotation, offset and scale on top of its rest place ----------
// A[i] = [rx, ry, rz, px, py, pz, sx, sy, sz]
function clear(A) { for (const a of A) { a[0] = a[1] = a[2] = a[3] = a[4] = a[5] = 0; a[6] = a[7] = a[8] = 1; } }
const R = (A, i, x = 0, y = 0, z = 0) => { if (i == null) return; const a = A[i]; a[0] += x; a[1] += y; a[2] += z; };
const T = (A, i, x = 0, y = 0, z = 0) => { if (i == null) return; const a = A[i]; a[3] += x; a[4] += y; a[5] += z; };
const S = (A, i, x = 1, y = 1, z = 1) => { if (i == null) return; const a = A[i]; a[6] *= x; a[7] *= y; a[8] *= z; };

// two legs, hips and torso walking; lt is the walk phase in radians, w how much the unit walks (0..1)
function walkBiped(A, I, lt, w, o) {
  const s = Math.sin(lt), c = Math.cos(lt), s2 = Math.cos(2 * lt);
  const amp = o.legAmp * w;
  // each leg: forward and back from the hip, the knee bends most while the leg swings through
  for (const [th, sh, ph] of [[I.thighL, I.shinL, 0], [I.thighR, I.shinR, Math.PI]]) {
    const ls = Math.sin(lt + ph), lc = Math.cos(lt + ph);
    R(A, th, -ls * amp - 0.05 * w);
    R(A, sh, (Math.pow(Math.max(0, lc), 1.4) * o.knee + 0.12) * w);
  }
  // down on each footfall, up as the legs pass; a little squash when the weight lands
  T(A, I.hips, 0, (s2 * o.bob - o.bob * 0.6) * w, 0);
  R(A, I.hips, 0, -s * o.twist * w, c * o.roll * w);
  R(A, I.torso, o.lean * w, s * o.twist * 1.6 * w, -c * o.roll * 0.7 * w);
  S(A, I.torso, 1, 1 - Math.max(0, -s2) * o.squash * w, 1);
  R(A, I.head, -o.lean * 0.6 * w, -s * o.twist * w, c * o.roll * 0.5 * w);
  // arms swing against the legs, forearms trail behind
  R(A, I.armL, s * o.armAmp * w, 0, -0.08 * w); R(A, I.armR, -s * o.armAmp * w, 0, 0.08 * w);
  R(A, I.foreL, (-0.25 - 0.25 * Math.max(0, Math.sin(lt - 0.6))) * w); R(A, I.foreR, (-0.25 - 0.25 * Math.max(0, Math.sin(lt + Math.PI - 0.6))) * w);
}
// standing still: breathing, a slow weight shift and an idle look around
function idleBiped(A, I, t, k, seed) {
  if (k <= 0) return;
  const br = Math.sin(t * 2.1), sway = Math.sin(t * 0.7 + seed);
  S(A, I.torso, 1 + 0.012 * br * k, 1 + 0.025 * br * k, 1 + 0.012 * br * k);
  R(A, I.hips, 0, 0, 0.04 * sway * k); R(A, I.torso, 0, 0, -0.035 * sway * k);
  R(A, I.thighL, 0.0, 0, (0.03 + 0.03 * sway) * k); R(A, I.thighR, 0, 0, (-0.03 + 0.03 * sway) * k);
  R(A, I.shinL, 0.06 * k); R(A, I.shinR, 0.06 * k);
  const look = Math.sin(t * 0.43 + seed * 3) * Math.sin(t * 0.17 + seed);
  R(A, I.head, 0.04 * br * k, 0.45 * look * k);
  R(A, I.armL, 0.03 * br * k, 0, -0.06 * k); R(A, I.armR, 0.03 * br * k, 0, 0.06 * k);
  R(A, I.foreL, -0.2 * k); R(A, I.foreR, -0.2 * k);
}
// ready to fight: knees bent, weight forward, weapon up
function guardBiped(A, I, t, k) {
  if (k <= 0) return;
  const b = Math.sin(t * 4) * 0.5 + 0.5;
  T(A, I.hips, 0, (-0.08 - 0.02 * b) * k, 0);
  R(A, I.thighL, -0.35 * k, 0, 0.06 * k); R(A, I.shinL, 0.5 * k); R(A, I.thighR, 0.3 * k, 0, -0.04 * k); R(A, I.shinR, 0.25 * k);
  R(A, I.hips, 0, 0.25 * k); R(A, I.torso, 0.12 * k, -0.2 * k); R(A, I.head, -0.1 * k, -0.05 * k);
}
// a flinch when struck, and a quick lean aside when an attack misses
function flinch(A, I, r, k = 1) {
  const h = r.hitT < 0.5 ? (r.hitT < 0.05 ? r.hitT / 0.05 : wob(r.hitT - 0.05, 18, 9)) * k : 0;
  if (h) { R(A, I.torso ?? I.body, -0.32 * h, 0, 0.08 * h); R(A, I.head, -0.35 * h); R(A, I.hips ?? I.body, -0.1 * h); T(A, I.hips ?? I.body, 0, 0, -0.12 * h); R(A, I.armL, 0.3 * h, 0, -0.25 * h); }
  const d = r.dodgeT < 0.45 ? Math.sin(Math.min(1, r.dodgeT / 0.45) * Math.PI) : 0;
  if (d) { R(A, I.hips ?? I.body, 0, 0, 0.3 * d); R(A, I.torso, 0, 0, 0.2 * d); T(A, I.hips ?? I.body, -0.25 * d, -0.06 * d, 0); }
}
// the moment of a blow: p 0..1 through the wind-up (the blow lands at 1), q 0..1 through the follow-through
function attackPhase(r, u) {
  const F = tFollow(r.type, u.ivl);
  const q = r.atkT < F ? r.atkT / F : -1;
  return { p: r.wind, q, active: r.wind > 0 || q >= 0 };
}

// ---------- each unit's own way of moving and fighting (set per look in LOOKS: gait, atk, die) ----------
// walking styles for two-legged units: the walkBiped options, plus stride (how far one step cycle carries it, x the
// body's usual), crouch (bent knees, low hips), jerk (a skeleton's rattling head) and dangle (arms hanging forward)
const GAIT = {
  march: { legAmp: 0.75, knee: 1.05, bob: 0.09, twist: 0.12, roll: 0.06, lean: 0.12, squash: 0.06, armAmp: 0.15 },
  stride: { legAmp: 0.85, knee: 0.95, bob: 0.06, twist: 0.08, roll: 0.04, lean: 0.04, squash: 0.03, armAmp: 0.08, stride: 1.25 },
  stomp: { legAmp: 0.6, knee: 1.15, bob: 0.13, twist: 0.16, roll: 0.15, lean: 0.1, squash: 0.1, armAmp: 0.22, stride: 0.72 },
  sneak: { legAmp: 0.7, knee: 1.35, bob: 0.035, twist: 0.08, roll: 0.03, lean: 0.36, squash: 0.02, armAmp: 0.06, stride: 0.95, crouch: 0.16 },
  lope: { legAmp: 0.85, knee: 1.25, bob: 0.15, twist: 0.2, roll: 0.1, lean: 0.42, squash: 0.08, armAmp: 0.55, stride: 1.15, crouch: 0.1, dangle: 1 },
  rattle: { legAmp: 0.72, knee: 0.85, bob: 0.1, twist: 0.22, roll: 0.13, lean: 0.05, squash: 0, armAmp: 0.32, stride: 0.9, jerk: 1 },
  scurry: { legAmp: 0.95, knee: 1.35, bob: 0.12, twist: 0.22, roll: 0.12, lean: 0.32, squash: 0.08, armAmp: 0.5, stride: 0.62, crouch: 0.06 },
  swagger: { legAmp: 0.7, knee: 1.0, bob: 0.12, twist: 0.24, roll: 0.17, lean: 0.02, squash: 0.08, armAmp: 0.38, stride: 1.05 },
};
const gaitOf = r => GAIT[(LOOKS[r.look] && LOOKS[r.look].gait) || 'march'];
const strideOf = r => { const lk = LOOKS[r.look], g = lk && lk.gait && GAIT[lk.gait]; return (g && g.stride) || 1; };
// the extras a gait adds on top of the plain walk
function gaitExtra(A, I, r, w, G) {
  const c = (G.crouch || 0) * Math.max(w, 0.6 * r.eng);
  if (c) { T(A, I.hips, 0, -c, 0); R(A, I.thighL, -c * 2.4); R(A, I.thighR, -c * 2.4); R(A, I.shinL, c * 4.2); R(A, I.shinR, c * 4.2); }
  if (G.jerk && w > 0) { const s = Math.sin(r.phase * 2); R(A, I.head, 0.1 * w * Math.abs(s), 0, 0.2 * w * Math.sign(s) * Math.pow(Math.abs(s), 0.25)); R(A, I.torso, 0, 0, 0.06 * w * Math.sign(s)); }
  if (G.dangle) { R(A, I.armL, -0.55 * w, 0, 0.1 * w); R(A, I.armR, -0.55 * w, 0, -0.1 * w); R(A, I.foreL, -0.2 * w); R(A, I.foreR, -0.2 * w); }
}
// a blow as three key poses: K0 ready, K1 wound up, K2 the moment it lands (and K3, an optional second blow on the way back).
// Each key: aR/aL, yR/yL, zR/zL (shoulder x, y, z), fR/fL (elbow), wR (weapon) or tot (weapon angle against the torso, so it
// stays level or upright whatever the arm does), lean, twist, dy (hips up), dz (hips forward), legs (front leg bends), head, glow.
const KEYS = ['aR', 'yR', 'zR', 'fR', 'wR', 'tot', 'aL', 'yL', 'zL', 'fL', 'lean', 'twist', 'dy', 'dz', 'legs', 'head', 'glow'];
const _kp = {}, _kc = {};
function keyBlend(o, a, b, k) { for (const n of KEYS) { const x = a[n], y = b[n]; o[n] = x == null && y == null ? null : lerp(x ?? 0, y ?? 0, k); } return o; }
function strikePose(S, p, q) {
  const pk = S.pk || 0.78;
  if (q < 0) return p < pk ? keyBlend(_kp, S.K0, S.K1, ease(p / pk)) : keyBlend(_kp, S.K1, S.K2, easeIn(kf(p, pk, 1)));
  const o = wob(q, 9, 6) * 0.15;
  if (S.K3) { if (q < 0.45) keyBlend(_kp, S.K2, S.K3, backOut(q / 0.45)); else keyBlend(_kp, S.K3, S.K0, ease(kf(q, 0.45, 1))); }
  else keyBlend(_kp, S.K2, S.K0, ease(kf(q, S.hold || 0.2, 1)));
  if (_kp.lean != null) _kp.lean += o;
  return _kp;
}
// sets the arms and weapon to a key pose (the arms are set outright; the body is added on top of the walk or guard)
function applyKey(A, I, k, set = true) {
  const put = (i, j, v) => { if (i == null || v == null) return; if (set) A[i][j] = v; else A[i][j] += v; };
  put(I.armR, 0, k.aR); put(I.armR, 1, k.yR); put(I.armR, 2, k.zR); put(I.foreR, 0, k.fR);
  put(I.armL, 0, k.aL); put(I.armL, 1, k.yL); put(I.armL, 2, k.zL); put(I.foreL, 0, k.fL);
  if (I.weapon != null) { if (k.tot != null) A[I.weapon][0] = k.tot - A[I.armR][0] - A[I.foreR][0]; else if (k.wR != null) A[I.weapon][0] = set ? k.wR : A[I.weapon][0] + k.wR; }
  if (k.lean || k.twist) R(A, I.torso, k.lean || 0, k.twist || 0);
  if (k.twist) R(A, I.hips, 0, -0.35 * k.twist);
  if (k.dy || k.dz) T(A, I.hips, 0, k.dy || 0, k.dz || 0);
  if (k.head) R(A, I.head, k.head);
  if (k.legs) { R(A, I.thighL, -0.7 * k.legs); R(A, I.shinL, 0.8 * k.legs); R(A, I.thighR, 0.4 * k.legs); R(A, I.shinR, 0.15 * k.legs); }
}
// the blows, by name; K0 doubles as how the weapon is carried when standing ready
const STRIKE = {
  // a pike levelled at chest height in both hands, jabbed forward with a lunge
  pike: { pk: 0.72, walk: { aR: -0.3, zR: 0.1, fR: -0.95, tot: -1.25, aL: -0.25, zL: 0.1, fL: -0.5 }, K0: { aR: -0.55, zR: 0.1, fR: -1.15, tot: -0.12, aL: -0.95, zL: 0.32, fL: -0.75 },
    K1: { aR: -0.1, zR: 0.12, fR: -1.75, tot: 0.1, aL: -0.7, zL: 0.3, fL: -1.0, lean: -0.12, twist: 0.3, dz: -0.15 },
    K2: { aR: -1.3, zR: 0.05, fR: -0.25, tot: -0.5, aL: -1.35, zL: 0.38, fL: -0.25, lean: 0.4, twist: -0.25, dz: 0.38, legs: 1 } },
  // a lance couched under the arm; the whole body drives it in
  lance: { pk: 0.7, walk: { aR: -0.1, zR: 0.2, fR: -1.3, tot: -0.4, aL: -0.6, zL: 0.3, fL: -1.1 }, K0: { aR: -0.1, zR: 0.2, fR: -1.3, tot: -0.04, aL: -0.6, zL: 0.3, fL: -1.1 },
    K1: { aR: 0.12, zR: 0.2, fR: -1.45, tot: 0.2, aL: -0.5, zL: 0.3, fL: -1.2, lean: -0.22, dz: -0.25, dy: 0.04 },
    K2: { aR: -0.35, zR: 0.15, fR: -1.15, tot: -0.55, aL: -0.75, zL: 0.3, fL: -1.0, lean: 0.48, dz: 0.55, legs: 1.1 } },
  // a hammer swung up over the head in both hands and brought straight down
  slam: { pk: 0.8, walk: { aR: -1.05, zR: 0.15, fR: -1.95, tot: -2.45 }, K0: { aR: -0.75, zR: 0.12, fR: -1.15, wR: 0.25, aL: -0.7, zL: 0.3, fL: -1.0 },
    K1: { aR: -3.0, zR: 0.1, fR: -0.45, wR: -0.25, aL: -2.9, zL: -0.05, fL: -0.45, lean: -0.38, dy: 0.08, head: -0.25 },
    K2: { aR: -0.6, zR: 0.12, fR: -0.1, wR: 0.45, aL: -0.55, zL: 0.12, fL: -0.1, lean: 0.5, dy: -0.14, head: 0.1, legs: 0.8 } },
  // two daggers: coil, jab with the right, then the left
  stab: { pk: 0.68, walk: { aR: -0.4, zR: 0.12, fR: -0.9, tot: -0.7, aL: -0.45, fL: -0.9 }, K0: { aR: -0.75, zR: 0.15, fR: -1.25, tot: -0.25, aL: -0.85, zL: -0.05, fL: -1.15 },
    K1: { aR: -0.2, zR: 0.2, fR: -1.95, tot: -0.15, aL: -0.55, zL: -0.05, fL: -1.6, lean: 0.12, twist: 0.45, dy: -0.06 },
    K2: { aR: -1.45, zR: 0.05, fR: -0.12, tot: -0.05, aL: -0.55, zL: -0.05, fL: -1.6, lean: 0.4, twist: -0.4, dz: 0.3, legs: 0.9 },
    K3: { aR: -0.5, zR: 0.15, fR: -1.5, tot: -0.3, aL: -1.25, zL: 0.1, fL: -0.2, lean: 0.4, twist: 0.35, dz: 0.3, legs: 0.9 } },
  // a cleaver raised high and chopped straight down
  hack: { pk: 0.75, walk: { aR: -0.15, zR: 0.25, fR: -0.55, tot: -0.3 }, K0: { aR: -0.5, zR: 0.2, fR: -0.85, wR: 0.45 },
    K1: { aR: -2.75, zR: 0.25, fR: -1.25, wR: -0.15, aL: -0.4, zL: -0.6, lean: -0.18, twist: 0.25 },
    K2: { aR: -0.45, zR: 0.1, fR: -0.12, wR: 0.5, aL: 0.25, zL: -0.35, lean: 0.5, twist: -0.2, dz: 0.18, legs: 0.8 } },
  // the same chop, quicker, with a little hop
  chop: { pk: 0.6, walk: { aR: -0.7, zR: 0.3, fR: -1.3, tot: -1.75 }, K0: { aR: -0.6, zR: 0.25, fR: -0.9, wR: 0.4 },
    K1: { aR: -2.8, zR: 0.3, fR: -1.1, wR: -0.2, aL: -1.2, zL: -0.7, lean: -0.25, dy: 0.22 },
    K2: { aR: -0.4, zR: 0.1, fR: -0.15, wR: 0.5, aL: 0.1, zL: -0.4, lean: 0.55, dy: -0.05, dz: 0.2, legs: 0.7 } },
  // claws up and wide, then raked down and across
  claw: { pk: 0.75, walk: { aR: -0.2, zR: 0.15, fR: -0.35, tot: 0.1, aL: -0.2, zL: -0.15, fL: -0.35 }, K0: { aR: -0.95, zR: 0.35, fR: -0.7, wR: 0.5, aL: -0.95, zL: -0.35, fL: -0.7 },
    K1: { aR: -2.45, zR: 0.75, fR: -0.55, wR: 0.3, aL: -2.45, zL: -0.75, fL: -0.55, lean: -0.22, head: -0.3 },
    K2: { aR: -0.7, zR: -0.4, fR: -0.15, wR: 0.6, aL: -0.7, zL: 0.4, fL: -0.15, lean: 0.55, dz: 0.28, head: 0.15, legs: 1 } },
  // a great blade swung flat, from the right side round to the left
  sweep: { pk: 0.75, hold: 0.3, K0: { aR: -0.35, zR: 0.3, fR: -0.85, wR: 0.5 },
    K1: { aR: -0.25, yR: 0.45, zR: 1.45, fR: -0.35, wR: 1.35, aL: -0.7, zL: -0.5, twist: 0.6, lean: -0.1 },
    K2: { aR: -0.6, yR: -1.9, zR: 1.45, fR: -0.2, wR: 1.45, aL: -0.2, zL: -0.8, twist: -0.65, lean: 0.25, dz: 0.15, legs: 0.6 } },
  // casters. Staffs stand on +y, so tot 0 holds the staff upright and about 1.6 points it at the target
  // raise the staff in both hands and slam its foot into the ground
  quake: { pk: 0.8, K0: { aR: -0.3, fR: -0.5, wR: 0.3, aL: 0, zL: -0.15, fL: -0.5, glow: 0.2 },
    K1: { aR: -2.6, fR: -0.3, tot: 0.25, aL: -2.5, zL: 0.2, fL: -0.4, lean: -0.25, dy: 0.18, head: -0.3, glow: 1 },
    K2: { aR: -0.95, fR: -0.3, tot: -0.45, aL: -0.9, zL: 0.2, fL: -0.4, lean: 0.5, dy: -0.25, head: 0.2, glow: 1 } },
  // draw the free hand back to the chest, then push the palm out at the target
  push: { pk: 0.75, K0: { aR: -0.3, fR: -0.5, wR: 0.3, aL: 0, zL: -0.15, fL: -0.5, glow: 0.2 },
    K1: { aR: -0.15, fR: -0.45, tot: -0.25, aL: -0.45, zL: 0.3, fL: -1.95, lean: -0.15, twist: 0.3, glow: 0.8 },
    K2: { aR: -0.25, fR: -0.45, tot: -0.2, aL: -1.55, zL: 0.12, fL: -0.05, lean: 0.35, twist: -0.25, dz: 0.18, glow: 1 } },
  // the censer lifted high and swung down at the foe; the other hand at the chest
  censer: { pk: 0.8, K0: { aR: -0.55, fR: -0.5, tot: 0.35, aL: -0.4, zL: 0.25, fL: -1.3, glow: 0.25 },
    K1: { aR: -2.5, fR: -0.25, tot: 0.6, aL: -0.55, zL: 0.3, fL: -1.5, lean: -0.2, dy: 0.06, glow: 0.8 },
    K2: { aR: -1.3, fR: -0.15, tot: 1.65, aL: -0.55, zL: 0.3, fL: -1.5, lean: 0.3, glow: 1 } },
  // rise up with the staff high overhead, then point it down at the foe
  call: { pk: 0.82, K0: { aR: -0.3, fR: -0.5, wR: 0.3, aL: 0, zL: -0.15, fL: -0.5, glow: 0.2 },
    K1: { aR: -3.0, fR: -0.1, tot: 0, aL: -2.5, zL: -0.6, fL: -0.25, lean: -0.3, dy: 0.32, head: -0.45, glow: 1 },
    K2: { aR: -1.5, fR: -0.05, tot: 1.75, aL: -0.4, zL: -0.55, fL: -0.3, lean: 0.25, dy: 0.12, glow: 1 } },
};
// a weapon angle given against the forearm (wR) is turned into one against the torso (tot), so keys blend smoothly
for (const S of Object.values(STRIKE)) for (const K of [S.K0, S.K1, S.K2, S.K3, S.walk]) if (K && K.tot == null && K.wR != null) { K.tot = K.aR + K.fR + K.wR; delete K.wR; }
// how each flyer flies: beats per second (and more when moving), wing depth, bob; heavy wings, gliding birds, a ghost
const FLY = {
  bat: { rate: 7.5, rateW: 3, depth: 0.75, bob: 0.13 },
  gargoyle: { rate: 5.2, rateW: 1.6, depth: 0.85, bob: 0.2, heavy: 1 },
  bird: { rate: 6.2, rateW: 2, depth: 0.85, bob: 0.1, glide: 1 },
  wyvern: { rate: 3.6, rateW: 1.2, depth: 0.95, bob: 0.26, heavy: 1, snake: 1 },
  wraith: { rate: 0, rateW: 0, depth: 0, bob: 0, ghost: 1 },
};
const atkOf = r => LOOKS[r.look] && LOOKS[r.look].atk;
// parts that fly loose when a unit dies
const looseFor = r => (LOOKS[r.look] && LOOKS[r.look].loose) || LOOSE[r.type];

const POSE = {
  soldier(A, I, r, u, t) {
    const w = r.walk, eng = r.eng * (1 - w), G = gaitOf(r), SK = STRIKE[atkOf(r)];
    walkBiped(A, I, r.phase, w, G);
    gaitExtra(A, I, r, w, G);
    idleBiped(A, I, t, (1 - w) * (1 - eng), r.seed);
    guardBiped(A, I, t, eng);
    if (SK) {
      // its own weapon: carried in its ready pose, and its own blow
      R(A, I.banner, -0.12 * w + Math.sin(r.phase * 2 - 1.2) * 0.07 * w + Math.sin(t * 1.7 + r.seed) * 0.04, 0, Math.cos(r.phase - 1) * 0.08 * w);
      applyKey(A, I, SK.walk ? keyBlend(_kc, SK.K0, SK.walk, w) : SK.K0, false);
      const { p, q, active } = attackPhase(r, u);
      if (active) applyKey(A, I, strikePose(SK, p, q));
      flinch(A, I, r);
      return;
    }
    // shield held up in front, sword arm cocked: walking or standing
    R(A, I.armL, -0.55 - 0.25 * eng, 0.35, -0.12); R(A, I.foreL, -1.0 - 0.2 * eng, 0.2);
    R(A, I.armR, -0.25 - 0.3 * eng, 0, 0.18); R(A, I.foreR, -0.7 - 0.25 * eng); R(A, I.weapon, 0.55 - 0.3 * eng);
    R(A, I.banner, -0.12 * w + Math.sin(r.phase * 2 - 1.2) * 0.07 * w + Math.sin(t * 1.7 + r.seed) * 0.04, 0, Math.cos(r.phase - 1) * 0.08 * w);
    const { p, q, active } = attackPhase(r, u);
    if (active) {
      // wind up: the sword goes back over the shoulder, the body coils; strike: a fast downward diagonal cut
      let a, fa, bodyY, lean, crouch, wp;
      if (q < 0) {
        const up = ease(p / 0.78), cut = easeIn(kf(p, 0.78, 1));
        a = lerp(-0.55, -2.6, up) + cut * 2.25; fa = lerp(-0.95, -0.5, up) + cut * 0.25; bodyY = lerp(0, 0.55, up) - cut * 1.05; lean = -0.12 * up + 0.32 * cut; crouch = 0.06 * up; wp = lerp(0.25, -0.6, up) + cut * 0.9;
      } else {
        const o = wob(q * 0.9, 8, 5), set = ease(q);
        a = lerp(-0.35 + 0.25 * o, -0.55, set); fa = lerp(-0.25, -0.95, set); bodyY = lerp(-0.5 - 0.15 * o, 0, set); lean = lerp(0.2 + 0.08 * o, 0, set); crouch = 0.12 * (1 - set); wp = lerp(0.3, 0.25, set);
      }
      A[I.armR][0] = a; A[I.armR][2] = 0.25; A[I.foreR][0] = fa; A[I.weapon][0] = wp;
      R(A, I.torso, lean, bodyY); R(A, I.hips, 0, bodyY * 0.35); T(A, I.hips, 0, -crouch, lean * 0.3);
      R(A, I.thighL, -0.25 * (1 - eng)); R(A, I.shinL, 0.25 * (1 - eng));
    }
    flinch(A, I, r);
  },
  brute(A, I, r, u, t) {
    const w = r.walk, eng = r.eng * (1 - w);
    walkBiped(A, I, r.phase, w, { legAmp: 0.55, knee: 0.9, bob: 0.16, twist: 0.1, roll: 0.14, lean: 0.06, squash: 0.1, armAmp: 0.35 });
    idleBiped(A, I, t * 0.8, (1 - w) * (1 - eng), r.seed);
    guardBiped(A, I, t * 0.7, eng * 0.8);
    // knuckles out wide, club over the shoulder while walking
    R(A, I.armL, 0, 0, -0.32); R(A, I.foreL, -0.35); R(A, I.armR, -0.35 - 0.2 * eng, 0, 0.3); R(A, I.foreR, -0.85); R(A, I.weapon, 0.5 - 0.35 * w);
    // heavy footfalls: a short shudder through the upper body on each step
    const stomp = Math.pow(Math.max(0, -Math.cos(2 * r.phase)), 6) * w;
    R(A, I.head, 0.12 * stomp); S(A, I.torso, 1 + 0.03 * stomp, 1 - 0.05 * stomp, 1 + 0.03 * stomp);
    const { p, q, active } = attackPhase(r, u);
    const SK = STRIKE[atkOf(r)];
    if (SK && active) applyKey(A, I, strikePose(SK, p, q));
    else if (active) {
      // rear back and lift the club in both hands, then slam it down
      let a, fa, lean, rise, wp, sq;
      if (q < 0) {
        const up = ease(p / 0.8), slam = easeIn(kf(p, 0.8, 1));
        a = lerp(-0.4, -3.0, up) + 2.75 * slam; fa = lerp(-0.85, -0.4, up) + 0.15 * slam; lean = -0.35 * up + 0.85 * slam; rise = 0.1 * up - 0.2 * slam; wp = lerp(0.5, -0.2, up) + 0.5 * slam; sq = 1 + 0.06 * up - 0.1 * slam;
      } else {
        const o = wob(q * 0.9, 10, 7), set = ease(kf(q, 0.25, 1));
        a = lerp(-0.25 + 0.2 * o, -0.4, set); fa = lerp(-0.25, -0.85, set); lean = lerp(0.5 + 0.1 * o, 0, set); rise = lerp(-0.22, 0, set); wp = lerp(0.3, 0.5, set); sq = lerp(0.9 + 0.05 * o, 1, set);
      }
      A[I.armR][0] = a; A[I.armR][2] = 0.12; A[I.armL][0] = a + 0.15; A[I.armL][2] = -0.12; A[I.foreR][0] = fa; A[I.foreL][0] = fa; A[I.weapon][0] = wp;
      R(A, I.torso, lean); S(A, I.torso, 1, sq, 1); T(A, I.hips, 0, rise, 0); R(A, I.head, -lean * 0.5);
    }
    flinch(A, I, r, 0.6);
  },
  archer(A, I, r, u, t) {
    const w = r.walk, eng = r.eng * (1 - w);
    walkBiped(A, I, r.phase, w, { legAmp: 0.75, knee: 1.1, bob: 0.08, twist: 0.12, roll: 0.06, lean: 0.12, squash: 0.05, armAmp: 0.3 });
    idleBiped(A, I, t, (1 - w) * (1 - eng), r.seed);
    // bow carried low in the left hand
    R(A, I.armL, -0.15 * (1 - eng), 0, -0.1); R(A, I.foreL, -0.5 * (1 - eng)); R(A, I.weapon, 1.0 * (1 - eng), 0, 0);
    R(A, I.cape, 0.12 * w + Math.sin(r.phase * 2 - 1.2) * 0.06 * w + Math.sin(t * 1.5 + r.seed) * 0.03 + 0.15 * r.spd / Math.max(1, r.spd + 2));
    // shooting stance: side-on to the target, bow arm out, the right hand draws to the cheek
    if (eng > 0) {
      const { p, q } = attackPhase(r, u);
      // draw: nock and raise (first 35%), pull back to anchor (to 85%), hold; loose at 1 with the hand snapping back
      const raise = q >= 0 ? 1 : ease(p / 0.35), draw = q >= 0 ? 0 : ease(kf(p, 0.35, 0.85)), rec = q >= 0 ? wob(q * 0.5, 16, 7) : 0;
      const aim = Math.max(0.55, raise) * eng;
      T(A, I.hips, 0, -0.05 * eng, 0); R(A, I.hips, 0, 0.9 * eng); R(A, I.torso, -0.04 * aim, 0.25 * eng); R(A, I.head, 0.04 * aim, -1.05 * eng);
      R(A, I.thighL, -0.3 * eng, 0, 0.1 * eng); R(A, I.thighR, 0.2 * eng, 0, -0.15 * eng); R(A, I.shinL, 0.3 * eng); R(A, I.shinR, 0.15 * eng);
      R(A, I.armL, -1.45 * aim + 0.06 * rec, -0.9 * aim, 0); R(A, I.foreL, -0.05 * aim, 0, 0); R(A, I.weapon, 0, 0, 0);
      const pull = draw * aim;
      R(A, I.armR, lerp(-0.3, -1.55, aim) + 0.15 * pull, lerp(0, -0.25, aim) - 0.15 * pull + (q >= 0 ? -0.35 * rec : 0), lerp(0.1, 0.25, aim));
      R(A, I.foreR, lerp(-0.6, -0.2, aim) - 2.0 * pull - (q >= 0 ? 0.4 * (1 - ease(q)) : 0));
      r.draw = pull; r.nock = q >= 0 ? 0 : raise * eng;
      // the bow flexes as it is drawn
      S(A, I.weapon, 1, 1 + 0.55 * pull, 1 - 0.07 * pull);
    } else { r.draw = 0; r.nock = 0; }
    flinch(A, I, r);
  },
  caster(A, I, r, u, t) {
    const w = r.walk, eng = r.eng * (1 - w), s = Math.sin(r.phase), c2 = Math.cos(2 * r.phase);
    // the robe glides: a soft bob and sway, no legs to show
    T(A, I.hips, 0, 0.04 * Math.sin(t * 2.2) + (c2 * 0.05 - 0.02) * w, 0);
    R(A, I.hips, 0.05 * w + 0.03 * s * w, s * 0.08 * w, Math.cos(r.phase) * 0.05 * w);
    S(A, I.hips, 1 + 0.025 * c2 * w, 1 - 0.03 * c2 * w, 1 + 0.025 * c2 * w);
    R(A, I.torso, 0.06 * w, -s * 0.1 * w); R(A, I.head, -0.04 * w + 0.03 * Math.sin(t * 2.2), Math.sin(t * 0.5 + r.seed) * 0.35 * (1 - w));
    R(A, I.hat, -0.08 * w + Math.sin(r.phase * 2 - 1.4) * 0.07 * w + Math.sin(t * 2.2 - 0.9) * 0.04, 0, Math.cos(r.phase - 1) * 0.06 * w);
    const SK = STRIKE[atkOf(r)];
    R(A, I.armL, s * 0.25 * w); R(A, I.armR, -s * 0.2 * w, 0, 0.12);
    if (SK) applyKey(A, I, SK.K0, false); else { R(A, I.armL, 0, 0, -0.15); R(A, I.foreL, -0.5); R(A, I.armR, -0.3); R(A, I.foreR, -0.5); R(A, I.weapon, 0.3); }
    const { p, q, active } = attackPhase(r, u);
    let glow = 0.15 + 0.1 * Math.sin(t * 3 + r.seed);
    if (SK && active) { const k = strikePose(SK, p, q); applyKey(A, I, k); R(A, I.hat, -(k.lean || 0) * 0.9); glow = Math.max(glow, k.glow || 0); }
    if (atkOf(r) === 'censer') R(A, I.weapon, Math.sin(t * 2.6 + r.seed) * 0.2, 0, Math.sin(t * 1.3 + r.seed) * 0.12); // the censer never stops swinging
    if (!SK && active) {
      // gather: both hands rise, the staff lifts high and the orb brightens; release: thrust the staff forward
      let a, fa, al, lean, rise;
      if (q < 0) {
        const g = ease(p / 0.85), th = easeIn(kf(p, 0.85, 1));
        a = lerp(-0.3, -2.7, g) + 1.4 * th; fa = lerp(-0.5, -0.15, g); al = lerp(0, -1.9, g) + 1.0 * th; lean = -0.18 * g + 0.4 * th; rise = 0.12 * g; glow = 0.2 + 0.8 * g;
      } else {
        const o = wob(q, 9, 6), set = ease(q);
        a = lerp(-1.3 + 0.2 * o, -0.3, set); fa = lerp(-0.2, -0.5, set); al = lerp(-0.9, 0, set); lean = lerp(0.25 + 0.08 * o, 0, set); rise = lerp(0.05, 0, set); glow = lerp(1, 0.2, set);
      }
      A[I.armR][0] = a; A[I.foreR][0] = fa; A[I.armL][0] = al; A[I.armL][2] = -0.3; A[I.foreL][0] = -0.6;
      R(A, I.torso, lean); T(A, I.hips, 0, rise, 0); R(A, I.hat, -lean * 0.9);
    }
    r.glow = glow;
    flinch(A, I, r);
  },
  flyer(A, I, r, u, t) {
    const { p, q, active } = attackPhase(r, u);
    const lk = LOOKS[r.look], kind = (lk && lk.L && lk.L.kind) || 'bat', F = FLY[kind];
    // flap: the inner wing leads, the tip follows a beat later; faster and deeper when moving. Heavy wings beat down
    // hard and recover slowly; a bird beats then glides; a wraith has no wings, only sleeves that drift
    const rate = F.rate + F.rateW * r.walk, ph = t * rate + r.seed;
    const shape = F.heavy ? ph - 0.45 * Math.cos(ph) : ph;
    const env = F.glide ? 0.12 + 0.88 * ease(0.5 + 1.3 * Math.sin(t * 0.8 + r.seed * 0.3)) : 1;
    const f = Math.sin(shape) * env, ft = Math.sin(shape - 0.9) * env;
    const depth = F.depth + 0.25 * r.walk;
    const bob = F.ghost ? Math.sin(t * 1.7 + r.seed) * 0.14 : -Math.cos(shape) * F.bob * (0.3 + 0.7 * env);
    let dive = 0, lift = 0, pitch = (F.ghost ? 0.05 : 0.1) + 0.18 * r.walk;
    if (active) {
      // rear up, wings high, then swoop down onto the target with the claws forward
      if (q < 0) { const g = ease(p / 0.75), sw = easeIn(kf(p, 0.75, 1)); lift = 0.4 * g - 1.2 * sw; pitch += -0.45 * g + 0.95 * sw; dive = sw; }
      else { const set = ease(q); lift = lerp(-1.2, 0, set); pitch += lerp(0.5, 0, set) + 0.1 * wob(q, 9, 5); dive = 1 - set; }
    }
    T(A, I.body, 0, bob + lift, 0.35 * dive);
    R(A, I.body, pitch, 0, Math.sin(t * (F.ghost ? 1.1 : 1.3) + r.seed) * (F.ghost ? 0.12 : 0.08));
    const look = Math.sin(t * 0.6 + r.seed) * 0.3 * (1 - r.walk) + (F.snake ? Math.sin(t * 1.6 + r.seed) * 0.3 : 0);
    R(A, I.head, -pitch * 0.6 + Math.sin(ph - 0.5) * 0.06 * env + (F.snake ? 0.45 * dive : 0), look);
    R(A, I.tail, Math.sin(ph - 1.6) * 0.18 - pitch * 0.4, Math.sin(t * (F.snake ? 1.6 : 2) + r.seed - 1.2) * (F.snake ? 0.5 : 0.25));
    const wd = active && q < 0 ? -0.5 * ease(p / 0.75) * (F.ghost ? 2 : 1) : 0;
    if (F.ghost) {
      // sleeves hang and ripple; they fling out wide as it strikes
      const dr = 0.55 + 0.12 * Math.sin(t * 2.2 + r.seed), rip = Math.sin(t * 3.1 + r.seed - 1);
      R(A, I.wingL, 0.15 * rip, 0, dr + wd - 0.6 * dive); R(A, I.wingR, 0.15 * rip, 0, -dr - wd + 0.6 * dive);
      R(A, I.tipL, 0, 0, 0.25 * rip + 0.2); R(A, I.tipR, 0, 0, -0.25 * rip - 0.2);
    } else {
      const glideUp = F.glide ? -0.18 * (1 - env) : 0;
      R(A, I.wingL, 0, 0, f * depth + wd + glideUp); R(A, I.wingR, 0, 0, -f * depth - wd - glideUp);
      R(A, I.tipL, 0, 0, ft * 0.55 * env + 0.1); R(A, I.tipR, 0, 0, -ft * 0.55 * env - 0.1);
    }
    const h = r.hitT < 0.45 ? wob(r.hitT, 16, 8) : 0;
    if (h) { R(A, I.body, -0.35 * h, 0, 0.2 * h); T(A, I.body, 0, 0.12 * h, -0.2 * h); }
  },
  siege(A, I, r, u, t) {
    const w = r.walk;
    // wheels turn with the ground covered; the frame rocks on rough ground
    R(A, I.axleF, r.phase * 0.9); R(A, I.axleB, r.phase * 0.9);
    R(A, I.body, Math.sin(r.phase * 3.1) * 0.025 * w, 0, Math.sin(r.phase * 2.3 + 1) * 0.02 * w); T(A, I.body, 0, Math.abs(Math.sin(r.phase * 3.1)) * 0.04 * w, 0);
    R(A, I.weapon ?? I.arm, 0);
    const F = tFollow(r.type, u.ivl);
    let a = -1.15, kick = 0, wind = 0;
    if (r.atkT < F) {
      // loosed: the arm whips up and slams the crossbar, then the crew winds it back down
      const q = r.atkT / F;
      a = q < 0.12 ? lerp(-1.15, 0.5, backOut(q / 0.12)) : lerp(0.5, 0.35, ease(kf(q, 0.12, 0.3))) + 0.12 * wob(q - 0.12, 30, 12);
      kick = q < 0.35 ? Math.sin(q / 0.35 * Math.PI) : 0;
    } else {
      // winding back down until the next shot, with a ratchet tick
      const back = clamp01((r.atkT - F) / 0.9);
      a = lerp(0.35, -1.15, ease(back)) + (back < 1 ? Math.max(0, Math.sin(r.atkT * 22)) * 0.02 : 0);
      wind = back < 1 ? r.atkT * 9 : 0;
    }
    if (r.wind > 0) a -= 0.08 * r.wind; // straining against the catch just before it lets go
    const can = LOOKS[r.look] && LOOKS[r.look].cannon;
    if (can) { R(A, I.arm, -0.18 * kick); T(A, I.arm, 0, 0, -0.32 * kick); } // a cannon kicks back instead of swinging
    else { R(A, I.arm, a); R(A, I.winch, wind); }
    R(A, I.body, -0.09 * kick); T(A, I.body, 0, 0.06 * kick, -0.08 * kick);
    // the stone sits in the cup until the arm lets go, and is reloaded once the arm is back down
    const loaded = r.atkT >= F + 0.6 || r.atkT > 8;
    if (!loaded || can) S(A, I.stone, 0.001, 0.001, 0.001);
    const h = r.hitT < 0.4 ? wob(r.hitT, 20, 10) : 0;
    if (h) R(A, I.body, -0.05 * h, 0, 0.04 * h);
  },
};

// ---------- deaths: each body falls its own way; returns how the whole body moves ----------
// D: seconds since death. out: { tip (fall back + / forward -), roll, spin, back (slide away), drop (flyer fall) }
const DIE = {
  soldier(A, I, D, o) {
    // staggers back, knees buckle, falls onto its back; the sword flies, the banner topples
    const st = ease(D / 0.25), buck = ease(kf(D, 0.2, 0.55)), fall = easeIn(kf(D, 0.45, 0.95)), land = wob(D - 0.95, 14, 9) * kf(D, 0.95, 1);
    R(A, I.torso, -0.4 * st + 0.15 * buck - 0.1 * fall); R(A, I.head, -0.5 * st + 0.3 * fall + 0.2 * land);
    R(A, I.thighL, -0.9 * buck + 0.6 * fall); R(A, I.shinL, 1.4 * buck - 0.9 * fall); R(A, I.thighR, -0.5 * buck + 0.2 * fall); R(A, I.shinR, 1.0 * buck - 0.6 * fall);
    T(A, I.hips, 0, -0.35 * buck, -0.15 * st);
    R(A, I.armL, -0.6 + 0.4 * st - 1.6 * fall, 0, -0.6 * fall); R(A, I.foreL, -0.6 * (1 - fall)); R(A, I.armR, -1.2 * st + 0.2 * fall, 0, 0.8 * fall); R(A, I.foreR, -0.3);
    R(A, I.banner, 0.4 * fall);
    o.tip = 1.45 * fall + 0.05 * land; o.back = 0.5 * easeOut(D / 0.9);
  },
  brute(A, I, D, o) {
    // rears up with a roar, then crashes face down; the club drops
    const rear = ease(D / 0.45), sway = Math.sin(kf(D, 0.3, 0.7) * Math.PI), fall = easeIn(kf(D, 0.55, 1.05)), land = wob(D - 1.05, 12, 8) * kf(D, 1.05, 1.1);
    R(A, I.torso, -0.6 * rear + 0.7 * fall, 0, 0.15 * sway); R(A, I.head, -0.6 * rear + 0.4 * fall + 0.15 * land);
    R(A, I.armL, -2.6 * rear * (1 - fall) - 2.4 * fall, 0, -0.5 * rear); R(A, I.armR, -2.4 * rear * (1 - fall) - 2.6 * fall, 0, 0.5 * rear);
    R(A, I.foreL, -0.4); R(A, I.foreR, -0.4);
    R(A, I.thighL, -0.3 * fall); R(A, I.thighR, 0.2 * rear - 0.4 * fall); R(A, I.shinL, 0.5 * fall); R(A, I.shinR, 0.4 * fall);
    T(A, I.hips, 0, 0.1 * rear * (1 - fall), 0);
    o.tip = 0.12 * rear - 1.5 * fall - 0.04 * land; o.back = -0.35 * fall; o.slam = D > 1.05;
  },
  archer(A, I, D, o) {
    // drops the bow, sinks to its knees, topples sideways
    const st = ease(D / 0.25), kneel = ease(kf(D, 0.2, 0.6)), fall = easeIn(kf(D, 0.65, 1.15)), land = wob(D - 1.15, 14, 9) * kf(D, 1.15, 1.2);
    R(A, I.torso, -0.35 * st + 0.45 * kneel, 0, 0.2 * fall); R(A, I.head, -0.4 * st + 0.5 * kneel, 0, 0.3 * fall + 0.15 * land);
    R(A, I.thighL, -1.5 * kneel); R(A, I.shinL, 1.6 * kneel); R(A, I.thighR, -0.2 * kneel); R(A, I.shinR, 2.0 * kneel);
    T(A, I.hips, 0, -0.45 * kneel, 0);
    R(A, I.armL, 0.3 * st, 0, -0.3 - 0.9 * fall); R(A, I.armR, -0.3 * kneel, 0, 0.3 + 0.3 * fall); R(A, I.foreL, -0.4); R(A, I.foreR, -0.6 * kneel);
    R(A, I.cape, 0.15 * kneel - 0.1 * fall);
    o.roll = 1.45 * fall + 0.05 * land; o.back = 0.25 * easeOut(D / 0.5);
  },
  caster(A, I, D, o) {
    // the hat flies off, it reels and spins, the robe folds to the ground
    const st = ease(D / 0.3), spin = easeOut(kf(D, 0.1, 0.8)), fold = ease(kf(D, 0.5, 1.05)), fall = easeIn(kf(D, 0.75, 1.2));
    R(A, I.torso, -0.4 * st + 0.6 * fold); R(A, I.head, -0.5 * st + 0.6 * fold);
    R(A, I.armL, -2.2 * st * (1 - fold), 0, -0.9 * st); R(A, I.armR, -1.6 * st * (1 - fold), 0, 0.9 * st);
    S(A, I.hips, 1 + 0.25 * fold, 1 - 0.55 * fold, 1 + 0.25 * fold); T(A, I.hips, 0, -0.55 * fold, 0);
    o.spin = 2.6 * spin; o.tip = -1.2 * fall; o.back = 0.2 * st;
  },
  flyer(A, I, D, o) {
    // wings jerk up, it spirals down, hits the ground and lies splayed with its wings out flat
    const fold = ease(D / 0.25), drop = easeIn(kf(D, 0, 0.65)), impact = wob(D - 0.65, 13, 8) * kf(D, 0.65, 0.7), splay = ease(kf(D, 0.66, 0.95));
    const flutter = Math.sin(D * 30) * (1 - drop) * 0.35;
    const up = -0.9 * fold * (1 - splay) + flutter + 0.15 * splay;
    R(A, I.wingL, 0, 0, up); R(A, I.wingR, 0, 0, -up);
    R(A, I.tipL, 0, 0, -0.6 * fold * (1 - splay) + 0.25 * impact); R(A, I.tipR, 0, 0, 0.6 * fold * (1 - splay) - 0.25 * impact);
    R(A, I.head, 0.6 * drop - 0.3 * impact + 0.3 * splay, 0.4 * splay); R(A, I.tail, -0.4 * drop + 0.4 * impact, 0.5 * splay);
    o.drop = 2.25 * drop; o.spin = 4.5 * easeOut(kf(D, 0, 0.7)); o.tip = -0.35 * drop * (1 - splay) - 0.15 * splay; o.roll = 0.35 * splay;
  },
  // a cannon: a wheel gives way and the barrel sags nose-down
  cannon(A, I, D, o) {
    const crack = ease(D / 0.2), lurch = easeIn(kf(D, 0.15, 0.6)), settle = wob(D - 0.6, 12, 7) * kf(D, 0.6, 0.65), sag = ease(kf(D, 0.2, 0.9));
    R(A, I.arm, 0.3 * sag + 0.05 * settle, 0, 0.15 * sag); R(A, I.axleB, 0.2 * lurch, 0, 0);
    o.tip = -0.32 * lurch - 0.04 * settle; o.roll = 0.28 * lurch + 0.05 * crack; o.back = 0.15 * crack;
  },
  // a skeleton: the bones give way where it stands, it folds into a heap; its skull rolls off
  crumble(A, I, D, o) {
    const give = easeIn(kf(D, 0.05, 0.45)), slump = ease(kf(D, 0.3, 0.8)), lie = ease(kf(D, 0.7, 1.2)), rattle = Math.sin(D * 40) * (1 - kf(D, 0, 0.5)) * 0.08;
    R(A, I.thighL, -1.3 * give, 0, 0.3 * give); R(A, I.shinL, 2.4 * give); R(A, I.thighR, -1.1 * give, 0, -0.35 * give); R(A, I.shinR, 2.3 * give);
    T(A, I.hips, 0, -0.75 * give - 0.1 * slump, 0); R(A, I.hips, 0, 0, rattle);
    R(A, I.torso, 0.9 * slump + 0.4 * lie, 0, 0.2 * slump + rattle);
    R(A, I.armL, 0.3 * slump, 0, -0.5 * slump); R(A, I.armR, 0.2 * slump, 0, 0.6 * slump); R(A, I.foreL, -0.3); R(A, I.foreR, -0.3);
    o.tip = -0.35 * lie;
  },
  // a wraith: it shrieks upward, sleeves flailing, and dwindles away in the air
  fade(A, I, D, o) {
    const rise = easeOut(D / 0.4), flail = Math.sin(D * 14) * (1 - kf(D, 0, 1.1)), fade = ease(kf(D, 0.3, 1.3)), k = 1 - 0.97 * fade;
    R(A, I.wingL, 0, 0, -0.9 * rise + 0.4 * flail); R(A, I.wingR, 0, 0, 0.9 * rise - 0.4 * flail);
    R(A, I.tipL, 0, 0, -0.4 * rise + 0.3 * flail); R(A, I.tipR, 0, 0, 0.4 * rise - 0.3 * flail);
    R(A, I.head, -0.5 * rise); T(A, I.body, 0, 0.45 * rise - 0.2 * fade, 0); S(A, I.body, k, k, k);
    o.spin = 3 * fade;
  },
  siege(A, I, D, o) {
    // a wheel snaps off, the frame lurches onto that corner and the arm falls slack
    const crack = ease(D / 0.2), lurch = easeIn(kf(D, 0.15, 0.6)), settle = wob(D - 0.6, 12, 7) * kf(D, 0.6, 0.65), arm = ease(kf(D, 0.2, 0.9));
    R(A, I.arm, -1.15 + 1.7 * arm + 0.1 * settle, 0, 0.4 * arm); R(A, I.axleB, 0.2 * lurch, 0, 0);
    o.tip = -0.32 * lurch - 0.04 * settle; o.roll = 0.28 * lurch + 0.05 * crack; o.back = 0.15 * crack;
  },
};

// ---------- the drawing side: one instanced mesh per part, per body ----------
export function createUnits(scene) {
  // bodies and their pools are made per look, the first time a look is needed (or in idle time before that)
  const BODY = {};
  const atlas = makeAtlas();
  const mat = unitMaterial(atlas.tex);
  const pools = {}; let lod = 1;
  const colT = TEAMS.map(Tm => new THREE.Color(Tm.main)), colE = {}, colF = {}, grey = new THREE.Color('#b8b2a8');
  window.addEventListener('access-change', e => { if (e.detail && e.detail.colors) { syncTeams(); TEAMS.forEach((Tm, i) => colT[i].set(Tm.main)); } });
  for (const k in ECOL) colE[k] = new THREE.Color(ECOL[k]);
  for (const k in FCOL) colF[k] = new THREE.Color(FCOL[k]);
  function ensure(key) {
    if (BODY[key]) return;
    const lk = LOOKS[key] || LOOKS.soldier, make = () => MAKE[lk.arch](lk.L || {});
    try { BODY[key] = { hi: bakeBody(make, 1), lo: bakeBody(make, 0) }; }
    catch (e) { console.error('unit look failed, using the plain body', key, e); const plain = () => MAKE[lk.arch]({}); BODY[key] = { hi: bakeBody(plain, 1), lo: bakeBody(plain, 0) }; }
    atlas.paintNew(); makePool(key, 16);
  }
  function makePool(type, cap) {
    const B = BODY[type].hi, L = BODY[type].lo, old = pools[type];
    if (old) old.meshes.forEach(m => { scene.remove(m); m.dispose(); });
    const team = new THREE.InstancedBufferAttribute(new Float32Array(cap * 3), 3), elem = new THREE.InstancedBufferAttribute(new Float32Array(cap * 3), 3), fx = new THREE.InstancedBufferAttribute(new Float32Array(cap * 4), 4);
    for (const a of [team, elem, fx]) a.setUsage(THREE.DynamicDrawUsage);
    const inst = g0 => { const g = new THREE.InstancedBufferGeometry(); for (const k of Object.keys(g0.attributes)) g.setAttribute(k, g0.attributes[k]); g.setAttribute('iTeam', team); g.setAttribute('iElem', elem); g.setAttribute('iFx', fx); return g; };
    const geo = [B.geos.map(inst), L.geos.map(inst)];
    const meshes = geo[lod].map(g => { const m = new THREE.InstancedMesh(g, mat, cap); m.instanceMatrix.setUsage(THREE.DynamicDrawUsage); m.frustumCulled = false; m.count = 0; scene.add(m); return m; });
    pools[type] = { cap, meshes, geo, lod, team, elem, fx, n: 0, look: LOOKS[type] || LOOKS.soldier, B, A: B.names.map(() => [0, 0, 0, 0, 0, 0, 1, 1, 1]), W: B.names.map(() => new THREE.Matrix4()) };
  }
  // bake the rest a few at a time while the game is idle, so a unit's first appearance doesn't stall a frame
  const queue = Object.keys(LOOKS);
  const idle = cb => (window.requestIdleCallback ? window.requestIdleCallback(cb, { timeout: 400 }) : setTimeout(cb, 50));
  const pump = () => { let k; while ((k = queue.shift()) !== undefined && BODY[k]); if (k === undefined) return; ensure(k); idle(pump); };
  idle(pump);

  const _q = new THREE.Quaternion(), _e = new THREE.Euler(), _p = new THREE.Vector3(), _s = new THREE.Vector3(), _root = new THREE.Matrix4(), _loc = new THREE.Matrix4(), _tmp = new THREE.Matrix4();
  const _a = new THREE.Vector3(), _b = new THREE.Vector3(), _c2 = new THREE.Vector3(), _d = new THREE.Vector3(), _up = new THREE.Vector3(0, 1, 0), _q2 = new THREE.Quaternion();
  const HIDE = new THREE.Matrix4().makeScale(0, 0, 0);
  // a brute's landing kicks up a pale ring of dust that fades into the dirt
  const DUST0 = new THREE.Color('#f3e6c8'), DUST1 = new THREE.Color('#c99a63'), _dust = new THREE.Color();
  const deathOut = { tip: 0, roll: 0, spin: 0, back: 0, drop: 0, slam: false };

  // a part flying loose: starts where it was on the last living frame, tumbles, bounces and lies flat
  function startLoose(r, B, pi, size, kind) {
    const W0 = r.lastW && r.lastW[pi]; if (!W0) return null;
    const pos = new THREE.Vector3(), q = new THREE.Quaternion(), sc = new THREE.Vector3(); W0.decompose(pos, q, sc);
    const c = B.centre[pi].clone().applyQuaternion(q).multiply(sc); pos.add(c);
    const rr = rng(r.seed + pi * 77), back = new THREE.Vector3(-Math.sin(r.yaw), 0, -Math.cos(r.yaw));
    const side = new THREE.Vector3(Math.cos(r.yaw), 0, -Math.sin(r.yaw)).multiplyScalar((rr() - 0.5) * 2);
    const vel = back.multiplyScalar(1.2 + rr() * 1.2).add(side).multiplyScalar(size).setY((2.6 + rr() * 1.6) * size);
    const axis = new THREE.Vector3(rr() - 0.5, rr() - 0.5, rr() - 0.5).normalize();
    const sz = B.size[pi], up = kind === 'x' ? sz.x : kind === 'y' ? sz.y : sz.z;
    return { pos, q, sc, vel, axis, spin: 9 + rr() * 8, floor: Math.max(0.03, up * 0.5 * sc.y), upAxis: kind, rest: false, c: B.centre[pi] };
  }
  function stepLoose(L, dt) {
    if (L.rest) { // lie flat
      const fw = new THREE.Vector3(0, 0, 1).applyQuaternion(L.q); fw.y = 0; if (fw.lengthSq() < 1e-4) fw.set(1, 0, 0);
      const yaw = Math.atan2(fw.x, fw.z); _e.set(L.upAxis === 'x' ? 0 : 0, yaw, L.upAxis === 'x' ? Math.PI / 2 : 0, 'YXZ'); _q2.setFromEuler(_e);
      L.q.slerp(_q2, Math.min(1, dt * 8)); L.pos.y = lerp(L.pos.y, L.floor, Math.min(1, dt * 8)); return;
    }
    L.vel.y -= 16 * L.sc.y * dt; L.pos.addScaledVector(L.vel, dt);
    _q2.setFromAxisAngle(L.axis, L.spin * dt); L.q.premultiply(_q2);
    if (L.pos.y < L.floor) { L.pos.y = L.floor; L.vel.y = -L.vel.y * 0.32; L.vel.x *= 0.55; L.vel.z *= 0.55; L.spin *= 0.45; if (Math.abs(L.vel.y) < 0.8 * L.sc.y) L.rest = true; }
  }
  function looseMatrix(L, out) {
    _s.copy(L.sc); out.compose(L.pos, L.q, _s); _tmp.makeTranslation(-L.c.x, -L.c.y, -L.c.z); out.multiply(_tmp); return out;
  }

  let lowY = 0;
  // writes one unit into its body's instanced meshes; returns rings to draw (a brute's landing dust)
  function add(r, u, size, sdt, ring) {
    const key = r.look || r.type; if (!pools[key]) ensure(key);
    const pool = pools[key], i = pool.n++, B = pool.B, A = pool.A, W = pool.W, I = B.idx;
    const dying = r.dying >= 0;
    clear(A);
    let dO = null;
    if (!dying) POSE[r.type](A, I, r, u, r.t);
    else {
      // blend from the last living pose into the death over a few frames
      if (!r.dead0) { r.dead0 = A.map(a => a.slice()); if (r.lastA) r.dead0 = r.lastA.map(a => a.slice()); }
      Object.assign(deathOut, { tip: 0, roll: 0, spin: 0, back: 0, drop: 0, slam: false });
      (DIE[LOOKS[r.look] && LOOKS[r.look].die] || DIE[r.type])(A, I, r.dying, deathOut); dO = deathOut;
      const k = ease(r.dying / 0.12);
      if (k < 1) for (let pi = 0; pi < A.length; pi++) for (let j = 0; j < 9; j++) A[pi][j] = lerp(r.dead0[pi][j], A[pi][j], k);
    }
    // the root: place, facing, size; when dying, the fall, roll, spin and slide
    const yaw = r.yaw + (dO ? dO.spin : 0);
    _e.set(dO ? -dO.tip : 0, yaw, dO ? dO.roll : 0, 'YXZ'); _q.setFromEuler(_e);
    const back = dO ? dO.back * size : 0;
    _p.set(r.x - Math.sin(r.yaw) * back, 0, r.z - Math.cos(r.yaw) * back); _s.set(size, size, size);
    _root.compose(_p, _q, _s);
    for (let pi = 0; pi < B.names.length; pi++) {
      const a = A[pi];
      _e.set(a[0], a[1], a[2], 'XYZ'); _q.setFromEuler(_e); _p.set(a[3], a[4], a[5]); _s.set(a[6], a[7], a[8]);
      _loc.compose(_p, _q, _s);
      W[pi].multiplyMatrices(B.parent[pi] < 0 ? _root : W[B.parent[pi]], B.rest[pi]).multiply(_loc);
    }
    if (dying) {
      // keep the body on the ground as it falls: lift or lower it so its lowest point touches down (a flyer falls first)
      let minY = 1e9;
      for (let pi = 0; pi < B.names.length; pi++) { if (looseFor(r)[B.names[pi]] || ['strU', 'strD', 'arrow'].includes(B.names[pi])) continue; for (const pt of B.pts[pi]) { _a.copy(pt).applyMatrix4(W[pi]); if (_a.y < minY) minY = _a.y; } }
      let dy = -minY;
      if (r.type === 'flyer') dy = Math.max(-dO.drop * size, -minY);
      const D = DEATH[r.type], sink = easeIn(kf(r.dying, D - 0.7, D)) * 1.4 * size;
      _tmp.makeTranslation(0, dy - sink, 0);
      for (let pi = 0; pi < B.names.length; pi++) W[pi].premultiply(_tmp);
      if (dO.slam && !r.slammed) { r.slammed = true; r.slamT = 0; }
      if (r.slammed) { r.slamT += sdt; if (r.slamT < 0.35) ring.push([r.x + Math.sin(r.yaw) * size * 1.6, r.z + Math.cos(r.yaw) * size * 1.6, size * (0.8 + r.slamT * 5), '#' + _dust.copy(DUST0).lerp(DUST1, r.slamT / 0.35).getHexString()]); }
      // loose parts fly off
      if (!r.loose) { r.loose = {}; const lz = looseFor(r); for (const nm in lz) { const pi = I[nm]; if (pi != null) r.loose[pi] = startLoose(r, B, pi, size, lz[nm]); } }
      for (const pi in r.loose) { const L = r.loose[pi]; if (!L) continue; stepLoose(L, sdt); looseMatrix(L, W[pi]); _tmp.makeTranslation(0, -sink, 0); W[pi].premultiply(_tmp); }
    } else {
      // remember the parts that fly loose, and the pose, for the moment of death
      if (!r.lastW) { r.lastW = {}; for (const nm in looseFor(r)) if (I[nm] != null) r.lastW[I[nm]] = new THREE.Matrix4(); }
      for (const pi in r.lastW) r.lastW[pi].copy(W[pi]);
      if (!r.lastA) r.lastA = A.map(a => a.slice()); else for (let pi = 0; pi < A.length; pi++) for (let j = 0; j < 9; j++) r.lastA[pi][j] = A[pi][j];
    }
    if (r.type === 'archer') placeBowString(r, u, B, W, size, dying);
    if (r.type === 'siege' && !dying) placeStone(r, u, B, W, size, pool.look.launch);
    for (let pi = 0; pi < B.names.length; pi++) pool.meshes[pi].setMatrixAt(i, W[pi]);
    colT[r.side].toArray(pool.team.array, i * 3);
    (colE[u.se] || colF[u.sf] || grey).toArray(pool.elem.array, i * 3);
    const fa = pool.fx.array; fa[i * 4] = dying || (access() && access().calm) ? 0 : clamp01((u.hit || 0) / 0.15); fa[i * 4 + 1] = u.frozenT > 0 ? 1 : 0; fa[i * 4 + 2] = u.cloaked && !dying ? 1 : 0; fa[i * 4 + 3] = dying ? 0 : (r.glow || 0);
  }
  // the bowstring runs from each bow tip to the drawing hand (or straight, tip to tip); the arrow sits on the string,
  // then flies in an arc to the target when loosed
  const TIP_U = new THREE.Vector3(0, 0.3, 0.98), TIP_D = new THREE.Vector3(0, 0.3, -0.98), HAND = new THREE.Vector3(0, -0.27, 0.02), GRIP = new THREE.Vector3(0, -0.02, 0);
  function segment(out, a, b, thick) {
    _d.copy(b).sub(a); const L = _d.length();
    if (L < 1e-5) { out.copy(HIDE); return; }
    _q.setFromUnitVectors(_up, _d.multiplyScalar(1 / L)); _s.set(thick, L, thick); out.compose(a, _q, _s);
  }
  function placeBowString(r, u, B, W, size, dying) {
    const bw = W[B.idx.weapon];
    _a.copy(TIP_U).applyMatrix4(bw); _b.copy(TIP_D).applyMatrix4(bw);
    _c2.copy(_a).add(_b).multiplyScalar(0.5);
    const draw = dying ? 0 : (r.draw || 0);
    if (draw > 0.01) { _d.copy(HAND).applyMatrix4(W[B.idx.foreR]); _c2.lerp(_d, Math.min(1, draw * 1.15)); }
    const mid = _c2.clone();
    segment(W[B.idx.strU], mid, _a, size); segment(W[B.idx.strD], mid, _b, size);
    const aw = W[B.idx.arrow];
    if (!dying && r.nock > 0.3 && !(r.shot && r.shot.t < 0.35)) {
      // nocked: from the string through the grip
      _d.copy(GRIP).applyMatrix4(bw); const dir = _d.clone().sub(mid).normalize();
      _q.setFromUnitVectors(_up, dir); _s.set(size, size, size); aw.compose(mid, _q, _s);
    } else if (!dying && r.shot && r.shot.t < 0.35 && r.shot.to) {
      // in flight: from the bow to the target's chest, in a low arc
      if (!r.shot.from) r.shot.from = _c2.clone();
      const k = clamp01(r.shot.t / 0.22), a = r.shot.from, b = r.shot.to, dist = a.distanceTo(b);
      if (k >= 1) { aw.copy(HIDE); return; }
      const h = dist * 0.12;
      _a.lerpVectors(a, b, k); _a.y += 4 * h * k * (1 - k);
      _b.lerpVectors(a, b, k + 0.02); _b.y += 4 * h * (k + 0.02) * (1 - k - 0.02);
      _d.copy(_b).sub(_a).normalize(); _q.setFromUnitVectors(_up, _d); _s.set(size, size, size); aw.compose(_a.addScaledVector(_d, -0.6 * size), _q, _s);
    } else aw.copy(HIDE);
  }
  // the catapult's stone flies to the target in a high arc after the arm lets go
  function placeStone(r, u, B, W, size, launch) {
    if (!(r.shot && r.shot.to && r.shot.t < 0.6)) return;
    const sw = W[B.idx.stone];
    if (!r.shot.from) { _a.set(0, 0, 0).applyMatrix4(W[B.idx.arm]); r.shot.from = (launch ? new THREE.Vector3(...launch) : new THREE.Vector3(0, 1.9, 0.12)).applyMatrix4(W[B.idx.arm]); }
    const k = clamp01(r.shot.t / 0.5); if (k >= 1) return;
    const a = r.shot.from, b = r.shot.to, h = Math.max(2, a.distanceTo(b) * 0.3);
    _a.lerpVectors(a, b, k); _a.y += 4 * h * k * (1 - k);
    _q.setFromAxisAngle(_up, r.shot.t * 10); _s.set(size, size, size); sw.compose(_a, _q, _s);
  }

  return {
    BODY, pools,
    begin() { for (const tp in pools) pools[tp].n = 0; },
    // grows a look's pool to fit (baking the look the first time); call before add
    need(key, n) { if (!n) return; ensure(key); if (n > pools[key].cap) makePool(key, Math.ceil(n * 1.5 / 16) * 16); },
    setLod(l) { if (l === lod) return; lod = l; for (const tp in pools) { const p = pools[tp]; p.lod = l; p.meshes.forEach((m, j) => { m.geometry = p.geo[l][j]; }); } },
    add,
    end() { for (const tp in pools) { const p = pools[tp]; for (const m of p.meshes) { m.count = p.n; m.instanceMatrix.needsUpdate = true; } p.team.needsUpdate = p.elem.needsUpdate = p.fx.needsUpdate = true; } },
    // outline width in screen pixels (0 for none) and the drawing buffer size
    setOutline(px, w, h) { mat.userData.uLinePx.value = px; mat.userData.uRes.value.set(w, h); },
    tris() { const o = {}; for (const t in BODY) o[t] = [Math.round(BODY[t].hi.tris), Math.round(BODY[t].lo.tris)]; return o; },
  };
}
export const _internal = { bakeBody, MAKE, cells, POSE, DIE, LOOKS, looseFor, strideOf, STRIDE, WIND, STRIKE, GAIT, FLY, CELL, PAD, AT_COLS, AT, makeAtlas };
