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
export const FCOL = { Humans: '#3F6FB5', Dwarves: '#A8742A', Elves: '#2E8B57', Orcs: '#8A4B2A', Undead: '#6B5B95', Demons: '#A12F3B' };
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
const CELL = 128, PAD = 8, AT_COLS = 8, AT = CELL * AT_COLS;
const cells = new Map();
function cellOf(hex, k) { const key = hex + '|' + k; if (!cells.has(key)) { if (cells.size >= AT_COLS * AT_COLS) throw new Error('unit atlas full'); cells.set(key, { i: cells.size, hex, k }); } return cells.get(key); }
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

// ---------- the six bodies (built facing +z, feet at y 0) ----------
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
function soldier() {
  const root = piv(), hips = piv(0, 0.95, 0); root.add(hips);
  hips.add(K.rbox(0.72, 0.36, 0.52, 'E', 'cloth', 0, -0.02, 0, 0.12), K.rbox(0.82, 0.15, 0.6, P.leather, 'leather', 0, 0.14, 0, 0.05), K.rbox(0.22, 0.19, 0.1, P.gold, 'metal', 0, 0.14, 0.32, 0.03),
    K.rbox(0.46, 0.52, 0.06, 'T', 'cloth', 0, -0.18, 0.3, 0.025), K.rbox(0.42, 0.44, 0.06, 'T', 'cloth', 0, -0.16, -0.29, 0.025));
  const L = legs(hips, P.leather, 'leather', (sh, y) => K.rbox(0.32, 0.24, 0.48, P.dark, 'leather', 0, y + 0.02, 0.07, 0.09), 0.21, -0.12, 0.4, 0.43, 0.15, P.steel);
  const torso = piv(0, 0.14, 0); hips.add(torso);
  torso.add(K.rbox(1.0, 0.78, 0.66, 'T', 'cloth', 0, 0.42, 0, 0.18), K.rbox(0.86, 0.58, 0.2, P.steel, 'metal', 0, 0.48, 0.28, 0.09), K.rbox(0.22, 0.4, 0.06, 'E', 'cloth', 0, 0.46, 0.39, 0.02),
    K.rbox(0.6, 0.14, 0.5, P.steelD, 'metal', 0, 0.83, 0, 0.05));
  const head = piv(0, 0.9, 0); torso.add(head);
  head.add(K.ball(0.34, P.skin, 'skin', 0, 0.05, 0), K.M(new THREE.SphereGeometry(0.39, DET ? 14 : 8, DET ? 6 : 4, 0, Math.PI * 2, 0, Math.PI / 2), P.steel, 'metal', 0, 0.09, 0),
    K.cyl(0.42, 0.42, 0.06, P.steelD, 'metal', 0, 0.09, 0, 14), K.rbox(0.08, 0.26, 0.07, P.steel, 'metal', 0, 0.02, 0.37, 0.02),
    K.rbox(0.12, 0.3, 0.62, 'E', 'cloth', 0, 0.5, -0.02, 0.05), K.cyl(0.09, 0.09, 0.32, 'E', 'cloth', 0, 0.62, -0.38, 6));
  head.children[head.children.length - 1].rotation.x = 1.1;
  eyes(head, 0.0, 0.31);
  const arm = {}, fore = {};
  for (const sx of [-1, 1]) {
    const a = piv(sx * 0.62, 0.66, 0), pad = K.ball(0.35, 'T', 'cloth', 0, 0.08, 0); pad.scale.set(1.12, 0.78, 1.12);
    a.add(pad, K.ring(0.34, 0.045, P.gold, 'metal', 0, 0.02, 0), K.cap(0.13, 0.18, 'E', 'cloth', 0, -0.24, 0));
    const f = piv(0, -0.42, 0); a.add(f);
    f.add(K.cyl(0.165, 0.15, 0.22, P.steel, 'metal', 0, -0.1, 0)); mitt(f, P.leather, 'leather', -0.28, sx, 0.21);
    torso.add(a); arm[sx] = a; fore[sx] = f;
  }
  const sword = piv(0, -0.28, 0.07); fore[1].add(sword);
  const grip = K.cyl(0.05, 0.05, 0.34, P.leather, 'leather', 0, 0, 0, 6); grip.rotation.x = Math.PI / 2;
  const tip = K.cone(0.12, 0.3, P.steel, 'metal', 0, 0, 1.68, 4); tip.rotation.x = Math.PI / 2; tip.scale.set(1, 1, 0.33);
  sword.add(grip, K.ball(0.08, P.gold, 'metal', 0, 0, -0.2, 6, 5), K.rbox(0.58, 0.11, 0.12, P.gold, 'metal', 0, 0, 0.2, 0.04), K.rbox(0.24, 0.06, 1.3, P.steel, 'metal', 0, 0, 0.9, 0.025), K.rbox(0.05, 0.065, 1.1, P.steelD, 'metal', 0, 0, 0.85, 0.02), tip);
  const sh = piv(-0.27, -0.2, 0.12); fore[-1].add(sh);
  const disc = K.cyl(0.6, 0.6, 0.11, 'T', 'wood', 0, 0, 0, 16); disc.rotation.z = Math.PI / 2;
  const rim = K.M(new THREE.TorusGeometry(0.6, 0.055, DET ? 6 : 4, DET ? 18 : 10), 'E', 'metal'); rim.rotation.y = Math.PI / 2;
  const stripe = K.rbox(0.06, 1.0, 0.2, 'E', 'cloth', -0.06, 0, 0, 0.02);
  sh.add(disc, rim, stripe, K.ball(0.15, P.gold, 'metal', -0.08, 0, 0, 8, 6));
  // back banner: the clearest team marker from far away; its own part so it sways
  const banner = piv(0, 0.62, -0.38); torso.add(banner);
  banner.add(K.cyl(0.04, 0.04, 1.9, P.wood, 'wood', 0, 0.75, 0, 6), K.ball(0.08, P.gold, 'metal', 0, 1.72, 0, 8, 6), K.rbox(0.04, 0.6, 0.52, 'T', 'cloth', 0, 1.28, -0.27, 0.02), K.rbox(0.05, 0.1, 0.54, 'E', 'cloth', 0, 1.58, -0.27, 0.02),
    K.cone(0.14, 0.24, 'T', 'cloth', 0, 0.9, -0.4, 4));
  banner.children[banner.children.length - 1].rotation.x = Math.PI;
  return { root, parts: { hips, torso, head, ...L, armL: arm[-1], foreL: fore[-1], armR: arm[1], foreR: fore[1], weapon: sword, banner } };
}
function brute() {
  const root = piv(), hips = piv(0, 0.9, 0); root.add(hips);
  hips.add(K.rbox(1.12, 0.42, 0.78, 'E', 'cloth', 0, -0.06, 0, 0.15), K.rbox(1.2, 0.16, 0.84, P.leather, 'leather', 0, 0.12, 0, 0.06), K.rbox(0.3, 0.26, 0.12, P.gold, 'metal', 0, 0.12, 0.44, 0.05),
    K.rbox(0.56, 0.56, 0.07, 'T', 'cloth', 0, -0.32, 0.38, 0.03));
  const L = legs(hips, P.ogre, 'ogre', (sh, y) => { sh.add(K.cyl(0.25, 0.25, 0.12, 'T', 'cloth', 0, y + 0.3, 0)); return K.rbox(0.56, 0.22, 0.66, P.ogreD, 'ogre', 0, y + 0.06, 0.08, 0.1); }, 0.36, -0.1, 0.4, 0.4, 0.24);
  const torso = piv(0, 0.15, 0); torso.rotation.x = 0.3; hips.add(torso);
  torso.add(K.rbox(1.55, 1.02, 1.02, P.ogre, 'ogre', 0, 0.5, 0, 0.34), K.ball(0.54, P.ogre, 'ogre', 0, 0.2, 0.3, 14, 10), K.rbox(0.3, 1.1, 1.06, P.leather, 'leather', 0.36, 0.52, 0, 0.07),
    K.rbox(0.64, 0.09, 0.06, 'T', 'cloth', -0.28, 0.66, 0.52, 0.02), K.rbox(0.64, 0.09, 0.06, 'T', 'cloth', -0.28, 0.48, 0.52, 0.02));
  const head = piv(0, 1.02, 0.48); torso.add(head);
  head.add(K.ball(0.3, P.ogre, 'ogre'), K.rbox(0.44, 0.22, 0.32, P.ogre, 'ogre', 0, -0.15, 0.09, 0.09), K.rbox(0.5, 0.11, 0.18, P.ogreD, 'ogre', 0, 0.12, 0.21, 0.05),
    K.cone(0.13, 0.42, P.hair, 'hair', 0, 0.36, -0.1, 7), K.ring(0.09, 0.035, P.gold, 'metal', 0, 0.2, -0.08)); eyes(head, 0.03, 0.27, 0.11);
  head.children[3].rotation.x = -0.5;
  for (const sx of [-1, 1]) { const tk = K.cone(0.065, 0.28, P.cream, 'skin', sx * 0.14, -0.08, 0.26, 6); tk.rotation.x = -0.5; const ear = K.cone(0.09, 0.24, P.ogre, 'ogre', sx * 0.32, 0.05, 0, 6); ear.rotation.z = -sx * 1.25; head.add(tk, ear); }
  const arm = {}, fore = {};
  for (const sx of [-1, 1]) {
    const a = piv(sx * 0.88, 0.78, 0.06); a.add(K.ball(0.33, P.ogre, 'ogre'), K.cap(0.25, 0.26, P.ogre, 'ogre', 0, -0.3, 0));
    const f = piv(0, -0.56, 0); a.add(f);
    f.add(K.cap(0.27, 0.22, P.ogre, 'ogre', 0, -0.2, 0), K.cyl(0.29, 0.29, 0.15, 'T', 'cloth', 0, -0.3, 0)); mitt(f, P.ogre, 'ogre', -0.5, sx, 0.36, 0.04);
    torso.add(a); arm[sx] = a; fore[sx] = f;
  }
  const pad = K.ball(0.45, 'T', 'metal', 0, 0.1, 0, 12, 8); pad.scale.set(1.05, 0.75, 1.05); arm[-1].add(pad, K.ring(0.43, 0.05, 'E', 'metal', 0, 0.02, 0));
  for (const [dx, dz] of [[-0.14, 0], [0.1, 0.13], [0.02, -0.16]]) arm[-1].add(K.cone(0.09, 0.34, P.steel, 'metal', dx, 0.5, dz, 6));
  const club = piv(0, -0.5, 0.1); fore[1].add(club);
  const cb = K.cyl(0.36, 0.11, 1.65, P.wood, 'wood', 0, 0, 0.8); cb.rotation.x = Math.PI / 2;
  const band = K.cyl(0.33, 0.33, 0.13, 'E', 'metal', 0, 0, 1.18); band.rotation.x = Math.PI / 2;
  const band2 = K.cyl(0.2, 0.2, 0.1, P.leatherD, 'leather', 0, 0, 0.2); band2.rotation.x = Math.PI / 2;
  club.add(cb, band, band2);
  for (let i = 0; i < 6; i++) { const a = i / 6 * Math.PI * 2, sp = K.cone(0.075, 0.27, P.steel, 'metal', Math.cos(a) * 0.36, Math.sin(a) * 0.36, 1.42, 6); sp.rotation.z = a - Math.PI / 2; club.add(sp); }
  return { root, parts: { hips, torso, head, ...L, armL: arm[-1], foreL: fore[-1], armR: arm[1], foreR: fore[1], weapon: club } };
}
function archer() {
  const root = piv(), hips = piv(0, 0.92, 0); root.add(hips);
  hips.add(K.rbox(0.6, 0.3, 0.46, P.leather, 'leather', 0, -0.02, 0, 0.1), K.rbox(0.7, 0.12, 0.52, P.leatherD, 'leather', 0, 0.1, 0, 0.04), K.rbox(0.15, 0.15, 0.08, P.gold, 'metal', 0, 0.1, 0.27, 0.03),
    K.rbox(0.4, 0.42, 0.05, 'T', 'cloth', 0, -0.16, 0.25, 0.02));
  const L = legs(hips, P.leather, 'cloth', (sh, y) => { sh.add(K.cyl(0.15, 0.14, 0.16, P.leatherD, 'leather', 0, y + 0.22, 0)); return K.rbox(0.28, 0.2, 0.44, P.dark, 'leather', 0, y + 0.07, 0.07, 0.08); }, 0.17, -0.1, 0.4, 0.42, 0.13);
  const torso = piv(0, 0.12, 0); hips.add(torso);
  torso.add(K.rbox(0.78, 0.68, 0.52, 'T', 'cloth', 0, 0.36, 0, 0.16), K.rbox(0.62, 0.52, 0.12, P.leather, 'leather', 0, 0.36, 0.24, 0.05), K.ring(0.32, 0.075, 'E', 'cloth', 0, 0.7, 0));
  const strap = K.rbox(0.1, 0.95, 0.06, P.leatherD, 'leather', 0, 0.4, 0.29, 0.02); strap.rotation.z = 0.7; torso.add(strap);
  const q = piv(0.22, 0.52, -0.36); q.rotation.set(-0.35, 0, -0.25); torso.add(q);
  q.add(K.cyl(0.16, 0.13, 0.72, P.leather, 'leather', 0, 0, 0), K.cyl(0.17, 0.17, 0.07, P.gold, 'metal', 0, 0.33, 0));
  for (const dx of [-0.08, 0, 0.08]) q.add(K.box(0.07, 0.22, 0.07, 'E', 'cloth', dx, 0.46, 0), K.cyl(0.015, 0.015, 0.2, P.wood, 'wood', dx, 0.3, 0, 4));
  const head = piv(0, 0.78, 0); torso.add(head);
  const hood = K.M(new THREE.SphereGeometry(0.38, DET ? 14 : 8, DET ? 9 : 5, Math.PI * 0.78, Math.PI * 1.44, 0, Math.PI * 0.74), 'E', 'cloth', 0, 0.05, -0.02);
  const pt = K.cone(0.15, 0.44, 'E', 'cloth', 0, 0.28, -0.32, 8); pt.rotation.x = -1.05;
  head.add(K.ball(0.3, P.skin, 'skin', 0, 0.02, 0), hood, pt, K.rbox(0.1, 0.09, 0.09, P.skin, 'skin', 0, -0.03, 0.3, 0.03), K.ring(0.33, 0.04, 'T', 'cloth', 0, -0.13, 0)); eyes(head, 0.03, 0.27, 0.1);
  const cape = piv(0, 0.66, -0.27); torso.add(cape);
  const cp = K.rbox(0.8, 1.05, 0.05, 'E', 'cloth', 0, -0.5, -0.03, 0.02); cp.rotation.x = 0.1; cape.add(cp, K.rbox(0.82, 0.08, 0.07, P.gold, 'metal', 0, -0.02, 0, 0.02));
  const arm = {}, fore = {};
  for (const sx of [-1, 1]) {
    const a = piv(sx * 0.47, 0.6, 0); a.add(K.ball(0.18, 'T', 'cloth'), K.cap(0.11, 0.2, 'T', 'cloth', 0, -0.2, 0));
    const f = piv(0, -0.38, 0); a.add(f);
    f.add(K.cyl(0.13, 0.11, 0.2, P.leather, 'leather', 0, -0.1, 0)); mitt(f, P.leatherD, 'leather', -0.27, sx, 0.17, 0);
    torso.add(a); arm[sx] = a; fore[sx] = f;
  }
  // the bow, held in the left hand. In the hand's frame, with the arm pointing at the target: +z is up, -y is toward
  // the target and +y back toward the archer. The limbs bow out toward the target, the string runs tip to tip behind them.
  const bow = piv(0, -0.27, 0.02); fore[-1].add(bow);
  bow.add(K.cyl(0.07, 0.07, 0.3, P.leatherD, 'leather', 0, 0, 0, 7));
  bow.children[0].rotation.x = Math.PI / 2;
  for (const s of [1, -1]) {
    const pts = [[0.15, -0.04], [0.45, 0.03], [0.75, 0.16], [0.98, 0.3]];
    let prev = [0, -0.05];
    pts.forEach(([z, y], i) => { const dz = z - prev[0], dy = y - prev[1], Lg = Math.hypot(dz, dy), c = K.cap(0.05 - i * 0.006, Lg, P.wood, 'wood', 0, (y + prev[1]) / 2, s * (z + prev[0]) / 2, 6); c.rotation.x = Math.PI / 2 - s * Math.atan2(dy, dz); bow.add(c); prev = [z, y]; });
    bow.add(K.ball(0.06, P.gold, 'metal', 0, 0.3, s * 0.98, 6, 5), K.cyl(0.075, 0.075, 0.07, 'E', 'cloth', 0, -0.05, s * 0.18, 7));
    bow.children[bow.children.length - 1].rotation.x = Math.PI / 2;
  }
  // the string (two halves) and the nocked arrow are placed in the world each frame; these are their shapes
  const strU = piv(0, 0, 0), strD = piv(0, 0, 0), arrow = piv(0, 0, 0);
  root.add(strU, strD, arrow);
  strU.add(K.M(new THREE.CylinderGeometry(0.018, 0.018, 1, 4).translate(0, 0.5, 0), P.cream, 'cloth', 0, 0, 0, { noLine: true }));
  strD.add(K.M(new THREE.CylinderGeometry(0.018, 0.018, 1, 4).translate(0, 0.5, 0), P.cream, 'cloth', 0, 0, 0, { noLine: true }));
  arrow.add(K.M(new THREE.CylinderGeometry(0.025, 0.025, 1.15, 5).translate(0, 0.575, 0), P.wood, 'wood', 0, 0, 0, { noLine: true }),
    K.M(new THREE.ConeGeometry(0.07, 0.2, 4).translate(0, 1.2, 0), P.steel, 'metal', 0, 0, 0, { noLine: true }),
    K.M(new THREE.BoxGeometry(0.16, 0.2, 0.02).translate(0, 0.12, 0), 'E', 'cloth', 0, 0, 0, { noLine: true }));
  return { root, parts: { hips, torso, head, ...L, armL: arm[-1], foreL: fore[-1], armR: arm[1], foreR: fore[1], weapon: bow, cape, strU, strD, arrow } };
}
function caster() {
  const root = piv(), hips = piv(0, 1.22, 0); root.add(hips);
  const skirt = K.cone(0.66, 1.3, 'T', 'cloth', 0, -0.6, 0, 12);
  hips.add(skirt, K.ring(0.6, 0.07, 'E', 'cloth', 0, -1.16, 0), K.ring(0.36, 0.075, 'E', 'cloth', 0, -0.02, 0), K.rbox(0.2, 0.18, 0.09, P.gold, 'metal', 0, -0.02, 0.38, 0.03),
    K.rbox(0.18, 0.95, 0.05, 'E', 'cloth', 0, -0.5, 0.45, 0.02));
  hips.children[5 - 1].rotation.x = -0.36;
  const torso = piv(0, 0.04, 0); hips.add(torso);
  torso.add(K.rbox(0.72, 0.58, 0.52, 'T', 'cloth', 0, 0.26, 0, 0.15), K.rbox(0.9, 0.22, 0.6, 'E', 'cloth', 0, 0.5, 0, 0.09), K.ball(0.09, P.gold, 'metal', 0, 0.5, 0.31, 7, 5));
  const head = piv(0, 0.74, 0); torso.add(head);
  const beard = K.cone(0.19, 0.44, P.cream, 'hair', 0, -0.3, 0.2, 8); beard.rotation.x = Math.PI + 0.25;
  head.add(K.ball(0.3, P.skin, 'skin'), beard, K.rbox(0.1, 0.1, 0.1, P.skin, 'skin', 0, -0.02, 0.3, 0.03), K.rbox(0.36, 0.06, 0.08, P.cream, 'hair', 0, 0.13, 0.25, 0.02)); eyes(head, 0.04, 0.27, 0.1);
  const hat = piv(0, 0.17, 0); head.add(hat);
  const cone = K.cone(0.33, 0.95, 'E', 'cloth', 0, 0.5, -0.06, 10); cone.rotation.x = -0.22;
  const tipC = K.cone(0.11, 0.34, 'E', 'cloth', 0, 0.98, -0.3, 6); tipC.rotation.x = -1.1;
  hat.add(K.cyl(0.56, 0.56, 0.06, 'E', 'cloth', 0, 0, 0, 14), cone, tipC, K.cyl(0.34, 0.33, 0.1, 'T', 'cloth', 0, 0.08, -0.01, 12), K.ball(0.07, P.gold, 'metal', 0, 1.12, -0.42, 6, 5));
  const arm = {}, fore = {};
  for (const sx of [-1, 1]) {
    const a = piv(sx * 0.46, 0.42, 0); a.add(K.ball(0.19, 'T', 'cloth'), K.cap(0.12, 0.18, 'T', 'cloth', 0, -0.2, 0));
    const f = piv(0, -0.36, 0); a.add(f);
    const sleeve = K.cone(0.22, 0.36, 'T', 'cloth', 0, -0.1, 0, 10); sleeve.rotation.x = Math.PI; f.add(sleeve, K.ring(0.2, 0.04, 'E', 'cloth', 0, -0.27, 0)); mitt(f, P.skin, 'skin', -0.36, sx, 0.15, 0);
    torso.add(a); arm[sx] = a; fore[sx] = f;
  }
  const staff = piv(0, -0.36, 0.05); fore[1].add(staff);
  staff.add(K.cyl(0.055, 0.06, 2.3, P.woodD, 'wood', 0, 0.4, 0, 7), K.ring(0.12, 0.04, P.gold, 'metal', 0, 1.36, 0), K.ball(0.25, 'G', 'glow', 0, 1.66, 0, 12, 9));
  for (const s of [-1, 1]) { const cr = K.cone(0.06, 0.4, P.gold, 'metal', s * 0.2, 1.6, 0, 5); cr.rotation.z = -s * 0.5; staff.add(cr); }
  staff.rotation.x = 0.08;
  return { root, parts: { hips, torso, head, hat, armL: arm[-1], foreL: fore[-1], armR: arm[1], foreR: fore[1], weapon: staff } };
}
function flyer() {
  const root = piv(), body = piv(0, 2.4, 0); root.add(body);
  const core = K.ball(0.42, P.bat, 'ogre', 0, 0, 0, 14, 10); core.scale.set(1, 0.9, 1.25);
  body.add(core, K.ball(0.31, 'T', 'cloth', 0, -0.14, 0.17, 12, 8), K.ring(0.34, 0.055, 'E', 'metal', 0, 0.03, 0));
  for (const sx of [-1, 1]) { const lg = K.cap(0.07, 0.24, P.batD, 'ogre', sx * 0.18, -0.42, -0.05, 6); lg.rotation.x = 0.4; body.add(lg, K.cone(0.06, 0.14, P.cream, 'skin', sx * 0.18, -0.6, 0.04, 5)); }
  const head = piv(0, 0.2, 0.46); body.add(head);
  const snout = K.cap(0.13, 0.16, P.bat, 'ogre', 0, -0.05, 0.22, 8); snout.rotation.x = Math.PI / 2;
  head.add(K.ball(0.28, P.bat, 'ogre'), snout, K.ball(0.075, 'G', 'glow', -0.11, 0.07, 0.21, 7, 5), K.ball(0.075, 'G', 'glow', 0.11, 0.07, 0.21, 7, 5));
  for (const sx of [-1, 1]) { const h = K.cone(0.08, 0.4, P.cream, 'skin', sx * 0.15, 0.26, -0.08, 6); h.rotation.set(-0.6, 0, -sx * 0.4); const ear = K.cone(0.09, 0.24, P.batD, 'membrane', sx * 0.25, 0.1, -0.05, 6); ear.rotation.z = -sx * 1.1; head.add(h, ear); }
  const tail = piv(0, -0.05, -0.42); body.add(tail);
  const tl = K.cone(0.14, 0.8, P.bat, 'ogre', 0, 0, -0.4, 8); tl.rotation.x = -Math.PI / 2;
  const sp = K.cone(0.18, 0.26, 'E', 'cloth', 0, 0, -0.86, 4); sp.rotation.x = -Math.PI / 2; sp.scale.set(1, 1, 0.3);
  tail.add(tl, sp);
  const wing = {}, tip = {};
  for (const sx of [-1, 1]) {
    const w = piv(sx * 0.34, 0.12, 0), t = piv(sx * 0.66, 0, 0.1);
    const bone = K.cap(0.055, 0.56, P.batD, 'ogre', sx * 0.33, 0, 0.1, 6); bone.rotation.z = Math.PI / 2;
    const shape = (pts) => { const s = new THREE.Shape(); s.moveTo(pts[0][0] * sx, pts[0][1]); for (const [px, pz] of pts.slice(1)) s.lineTo(px * sx, pz); const m = K.M(new THREE.ExtrudeGeometry(s, { depth: 0.035, bevelEnabled: false }), 'T', 'membrane'); m.rotation.x = Math.PI / 2; m.position.y = 0.018; return m; };
    w.add(bone, shape([[0, 0.15], [0.68, 0.16], [0.7, -0.3], [0.45, -0.42], [0.22, -0.32], [0, -0.22]]));
    const bone2 = K.cap(0.045, 0.55, P.batD, 'ogre', sx * 0.32, 0, 0.04, 6); bone2.rotation.z = Math.PI / 2 - sx * 0.08;
    t.add(bone2, shape([[0, 0.06], [0.62, 0.05], [0.66, -0.16], [0.45, -0.18], [0.33, -0.48], [0.15, -0.26], [0, -0.4]]), K.cone(0.055, 0.2, P.cream, 'skin', sx * 0.66, 0.05, 0.06, 5));
    w.add(t); body.add(w); wing[sx] = w; tip[sx] = t;
  }
  return { root, parts: { body, head, tail, wingL: wing[-1], tipL: tip[-1], wingR: wing[1], tipR: tip[1] } };
}
function siege() {
  // a small catapult: frame, two axles, a throwing arm with its stone, and a winch that winds it back
  const root = piv(), body = piv(); root.add(body);
  for (const sx of [-1, 1]) {
    body.add(K.rbox(0.2, 0.22, 2.0, P.wood, 'wood', sx * 0.5, 0.52, 0, 0.05), K.rbox(0.17, 1.15, 0.17, P.wood, 'wood', sx * 0.5, 1.02, 0.2, 0.04));
    const br = K.rbox(0.12, 0.9, 0.12, P.woodD, 'wood', sx * 0.5, 0.95, -0.15, 0.03); br.rotation.x = 0.55; body.add(br);
    body.add(K.rbox(0.05, 0.52, 0.72, 'T', 'cloth', sx * 0.62, 0.74, -0.42, 0.02), K.rbox(0.06, 0.1, 0.74, 'E', 'cloth', sx * 0.63, 0.98, -0.42, 0.02));
  }
  body.add(K.rbox(1.14, 0.15, 0.2, P.wood, 'wood', 0, 1.55, 0.2, 0.04), K.rbox(1.04, 0.17, 0.2, P.wood, 'wood', 0, 0.54, -0.86, 0.04), K.rbox(1.04, 0.17, 0.2, P.wood, 'wood', 0, 0.54, 0.9, 0.04),
    K.rbox(0.84, 0.5, 0.52, P.stoneD, 'stone', 0, 0.76, -0.62, 0.08), K.rbox(0.86, 0.08, 0.54, 'E', 'metal', 0, 1.03, -0.62, 0.02), K.ring(0.2, 0.05, P.gold, 'metal', 0, 1.55, 0.32),
    K.cyl(0.035, 0.035, 1.2, P.wood, 'wood', 0.32, 2.0, 0.8, 5), K.rbox(0.04, 0.44, 0.6, 'T', 'cloth', 0.32, 2.38, 0.52, 0.02), K.rbox(0.05, 0.08, 0.62, 'E', 'cloth', 0.32, 2.58, 0.52, 0.02));
  const axle = {};
  for (const z of [-0.62, 0.62]) {
    const a = piv(0, 0.4, z); body.add(a);
    a.add(K.cyl(0.05, 0.05, 1.4, P.woodD, 'wood', 0, 0, 0, 6)); a.children[0].rotation.z = Math.PI / 2;
    for (const sx of [-1, 1]) {
      const wh = K.cyl(0.4, 0.4, 0.15, P.woodD, 'wood', sx * 0.68, 0, 0, 12); wh.rotation.z = Math.PI / 2;
      const hub = K.cyl(0.13, 0.13, 0.2, 'E', 'metal', sx * 0.7, 0, 0, 8); hub.rotation.z = Math.PI / 2;
      a.add(wh, hub);
      for (let i = 0; i < 4; i++) { const sp = K.rbox(0.06, 0.7, 0.07, P.wood, 'wood', sx * 0.75, 0, 0, 0.02); sp.rotation.x = i * Math.PI / 4; a.add(sp); }
      a.add(K.M(new THREE.TorusGeometry(0.4, 0.04, DET ? 5 : 3, DET ? 14 : 8), P.steelD, 'metal', sx * 0.68, 0, 0)); a.children[a.children.length - 1].rotation.y = Math.PI / 2;
    }
    axle[z < 0 ? 'axleB' : 'axleF'] = a;
  }
  const arm = piv(0, 0.98, 0.1); body.add(arm);
  arm.add(K.rbox(0.15, 1.75, 0.15, P.woodD, 'wood', 0, 0.86, 0, 0.04), K.cyl(0.27, 0.2, 0.2, P.leather, 'leather', 0, 1.78, 0.1, 9), K.ring(0.1, 0.045, P.gold, 'metal', 0, 0.05, 0),
    K.ring(0.1, 0.04, P.rope, 'cloth', 0, 0.5, 0), K.ring(0.1, 0.04, P.rope, 'cloth', 0, 1.2, 0));
  const stone = piv(0, 1.9, 0.12); arm.add(stone);
  const st = K.M(new THREE.DodecahedronGeometry(0.22, DET ? 1 : 0), P.rock, 'stone'); stone.add(st);
  const winch = piv(0, 0.62, -1.0); body.add(winch);
  winch.add(K.cyl(0.13, 0.13, 0.9, P.rope, 'cloth', 0, 0, 0, 8)); winch.children[0].rotation.z = Math.PI / 2;
  for (const sx of [-1, 1]) { const h = K.rbox(0.05, 0.42, 0.06, P.woodD, 'wood', sx * 0.48, 0, 0, 0.02); winch.add(h); const k2 = K.rbox(0.05, 0.36, 0.06, P.woodD, 'wood', sx * 0.48, 0, 0, 0.02); k2.rotation.x = Math.PI / 2; winch.add(k2); }
  return { root, parts: { body, ...axle, arm, stone, winch } };
}

export const TYPES = ['soldier', 'brute', 'archer', 'caster', 'flyer', 'siege'];
const MAKE = { soldier, brute, archer, caster, flyer, siege };
export function bodyFor(u) {
  if (u.kind === 'flying') return 'flyer';
  if (u.kind === 'siege') return 'siege';
  if (u.kind === 'caster') return 'caster';
  if (u.kind === 'ranged') return 'archer';
  // the ogre-like brute body is for heavy Orc and Demon melee (Ironhide, Fallen Lancer, the Greater Demon); heavy Humans and
  // Dwarves (Pikeman, Winterguard Knight, Frostbreaker) are soldiers, so a pikeman no longer looks like an ogre
  return u.at === 'Heavy' && (u.sf === 'Orcs' || u.sf === 'Demons') ? 'brute' : 'soldier';
}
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
  if (!frozen) r.phase += (mv / (STRIDE[r.type] * size)) * Math.PI * 2;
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

const POSE = {
  soldier(A, I, r, u, t) {
    const w = r.walk, eng = r.eng * (1 - w);
    walkBiped(A, I, r.phase, w, { legAmp: 0.75, knee: 1.05, bob: 0.09, twist: 0.12, roll: 0.06, lean: 0.12, squash: 0.06, armAmp: 0.15 });
    idleBiped(A, I, t, (1 - w) * (1 - eng), r.seed);
    guardBiped(A, I, t, eng);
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
    if (active) {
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
    R(A, I.armL, s * 0.25 * w, 0, -0.15); R(A, I.foreL, -0.5); R(A, I.armR, -0.3 - s * 0.2 * w, 0, 0.12); R(A, I.foreR, -0.5); R(A, I.weapon, 0.3);
    const { p, q, active } = attackPhase(r, u);
    let glow = 0.15 + 0.1 * Math.sin(t * 3 + r.seed);
    if (active) {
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
    // flap: the inner wing leads, the tip follows a beat later; faster and deeper when moving
    const rate = 7.5 + 3 * r.walk, ph = t * rate, f = Math.sin(ph), ft = Math.sin(ph - 0.9);
    const depth = 0.75 + 0.25 * r.walk;
    const bob = -Math.cos(ph) * 0.13;
    let dive = 0, lift = 0, pitch = 0.1 + 0.18 * r.walk;
    if (active) {
      // rear up, wings high, then swoop down onto the target with the claws forward
      if (q < 0) { const g = ease(p / 0.75), sw = easeIn(kf(p, 0.75, 1)); lift = 0.4 * g - 1.2 * sw; pitch += -0.45 * g + 0.95 * sw; dive = sw; }
      else { const set = ease(q); lift = lerp(-1.2, 0, set); pitch += lerp(0.5, 0, set) + 0.1 * wob(q, 9, 5); dive = 1 - set; }
    }
    T(A, I.body, 0, bob + lift, 0.35 * dive);
    R(A, I.body, pitch, 0, Math.sin(t * 1.3 + r.seed) * 0.08);
    R(A, I.head, -pitch * 0.6 + Math.sin(ph - 0.5) * 0.06, Math.sin(t * 0.6 + r.seed) * 0.3 * (1 - r.walk));
    R(A, I.tail, Math.sin(ph - 1.6) * 0.18 - pitch * 0.4, Math.sin(t * 2 + r.seed) * 0.25);
    const wd = active && q < 0 ? -0.5 * ease(p / 0.75) : 0;
    R(A, I.wingL, 0, 0, f * depth + wd); R(A, I.wingR, 0, 0, -f * depth - wd);
    R(A, I.tipL, 0, 0, ft * 0.55 + 0.1); R(A, I.tipR, 0, 0, -ft * 0.55 - 0.1);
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
    R(A, I.arm, a); R(A, I.winch, wind);
    R(A, I.body, -0.09 * kick); T(A, I.body, 0, 0.06 * kick, -0.08 * kick);
    // the stone sits in the cup until the arm lets go, and is reloaded once the arm is back down
    const loaded = r.atkT >= F + 0.6 || r.atkT > 8;
    if (!loaded) S(A, I.stone, 0.001, 0.001, 0.001);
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
  siege(A, I, D, o) {
    // a wheel snaps off, the frame lurches onto that corner and the arm falls slack
    const crack = ease(D / 0.2), lurch = easeIn(kf(D, 0.15, 0.6)), settle = wob(D - 0.6, 12, 7) * kf(D, 0.6, 0.65), arm = ease(kf(D, 0.2, 0.9));
    R(A, I.arm, -1.15 + 1.7 * arm + 0.1 * settle, 0, 0.4 * arm); R(A, I.axleB, 0.2 * lurch, 0, 0);
    o.tip = -0.32 * lurch - 0.04 * settle; o.roll = 0.28 * lurch + 0.05 * crack; o.back = 0.15 * crack;
  },
};

// ---------- the drawing side: one instanced mesh per part, per body ----------
export function createUnits(scene) {
  const BODY = {};
  for (const t of TYPES) BODY[t] = { hi: bakeBody(MAKE[t], 1), lo: bakeBody(MAKE[t], 0) };
  const atlas = buildAtlas();
  const mat = unitMaterial(atlas);
  const pools = {}; let lod = 1;
  const colT = TEAMS.map(Tm => new THREE.Color(Tm.main)), colE = {}, colF = {}, grey = new THREE.Color('#b8b2a8');
  window.addEventListener('access-change', e => { if (e.detail && e.detail.colors) { syncTeams(); TEAMS.forEach((Tm, i) => colT[i].set(Tm.main)); } });
  for (const k in ECOL) colE[k] = new THREE.Color(ECOL[k]);
  for (const k in FCOL) colF[k] = new THREE.Color(FCOL[k]);
  function makePool(type, cap) {
    const B = BODY[type].hi, L = BODY[type].lo, old = pools[type];
    if (old) old.meshes.forEach(m => { scene.remove(m); m.dispose(); });
    const team = new THREE.InstancedBufferAttribute(new Float32Array(cap * 3), 3), elem = new THREE.InstancedBufferAttribute(new Float32Array(cap * 3), 3), fx = new THREE.InstancedBufferAttribute(new Float32Array(cap * 4), 4);
    for (const a of [team, elem, fx]) a.setUsage(THREE.DynamicDrawUsage);
    const inst = g0 => { const g = new THREE.InstancedBufferGeometry(); for (const k of Object.keys(g0.attributes)) g.setAttribute(k, g0.attributes[k]); g.setAttribute('iTeam', team); g.setAttribute('iElem', elem); g.setAttribute('iFx', fx); return g; };
    const geo = [B.geos.map(inst), L.geos.map(inst)];
    const meshes = geo[lod].map(g => { const m = new THREE.InstancedMesh(g, mat, cap); m.instanceMatrix.setUsage(THREE.DynamicDrawUsage); m.frustumCulled = false; m.count = 0; scene.add(m); return m; });
    pools[type] = { cap, meshes, geo, lod, team, elem, fx, n: 0, B, A: B.names.map(() => [0, 0, 0, 0, 0, 0, 1, 1, 1]), W: B.names.map(() => new THREE.Matrix4()) };
  }
  for (const t of TYPES) makePool(t, 64);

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
    const pool = pools[r.type], i = pool.n++, B = pool.B, A = pool.A, W = pool.W, I = B.idx;
    const dying = r.dying >= 0;
    clear(A);
    let dO = null;
    if (!dying) POSE[r.type](A, I, r, u, r.t);
    else {
      // blend from the last living pose into the death over a few frames
      if (!r.dead0) { r.dead0 = A.map(a => a.slice()); if (r.lastA) r.dead0 = r.lastA.map(a => a.slice()); }
      Object.assign(deathOut, { tip: 0, roll: 0, spin: 0, back: 0, drop: 0, slam: false });
      DIE[r.type](A, I, r.dying, deathOut); dO = deathOut;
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
      for (let pi = 0; pi < B.names.length; pi++) { if (LOOSE[r.type][B.names[pi]] || ['strU', 'strD', 'arrow'].includes(B.names[pi])) continue; for (const pt of B.pts[pi]) { _a.copy(pt).applyMatrix4(W[pi]); if (_a.y < minY) minY = _a.y; } }
      let dy = -minY;
      if (r.type === 'flyer') dy = Math.max(-dO.drop * size, -minY);
      const D = DEATH[r.type], sink = easeIn(kf(r.dying, D - 0.7, D)) * 1.4 * size;
      _tmp.makeTranslation(0, dy - sink, 0);
      for (let pi = 0; pi < B.names.length; pi++) W[pi].premultiply(_tmp);
      if (dO.slam && !r.slammed) { r.slammed = true; r.slamT = 0; }
      if (r.slammed) { r.slamT += sdt; if (r.slamT < 0.35) ring.push([r.x + Math.sin(r.yaw) * size * 1.6, r.z + Math.cos(r.yaw) * size * 1.6, size * (0.8 + r.slamT * 5), '#' + _dust.copy(DUST0).lerp(DUST1, r.slamT / 0.35).getHexString()]); }
      // loose parts fly off
      if (!r.loose) { r.loose = {}; for (const nm in LOOSE[r.type]) { const pi = I[nm]; r.loose[pi] = startLoose(r, B, pi, size, LOOSE[r.type][nm]); } }
      for (const pi in r.loose) { const L = r.loose[pi]; if (!L) continue; stepLoose(L, sdt); looseMatrix(L, W[pi]); _tmp.makeTranslation(0, -sink, 0); W[pi].premultiply(_tmp); }
    } else {
      // remember the parts that fly loose, and the pose, for the moment of death
      if (!r.lastW) { r.lastW = {}; for (const nm in LOOSE[r.type]) r.lastW[I[nm]] = new THREE.Matrix4(); }
      for (const pi in r.lastW) r.lastW[pi].copy(W[pi]);
      if (!r.lastA) r.lastA = A.map(a => a.slice()); else for (let pi = 0; pi < A.length; pi++) for (let j = 0; j < 9; j++) r.lastA[pi][j] = A[pi][j];
    }
    if (r.type === 'archer') placeBowString(r, u, B, W, size, dying);
    if (r.type === 'siege' && !dying) placeStone(r, u, B, W, size);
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
  function placeStone(r, u, B, W, size) {
    if (!(r.shot && r.shot.to && r.shot.t < 0.6)) return;
    const sw = W[B.idx.stone];
    if (!r.shot.from) { _a.set(0, 0, 0).applyMatrix4(W[B.idx.arm]); r.shot.from = new THREE.Vector3(0, 1.9, 0.12).applyMatrix4(W[B.idx.arm]); }
    const k = clamp01(r.shot.t / 0.5); if (k >= 1) return;
    const a = r.shot.from, b = r.shot.to, h = Math.max(2, a.distanceTo(b) * 0.3);
    _a.lerpVectors(a, b, k); _a.y += 4 * h * k * (1 - k);
    _q.setFromAxisAngle(_up, r.shot.t * 10); _s.set(size, size, size); sw.compose(_a, _q, _s);
  }

  return {
    BODY, pools,
    begin() { for (const tp of TYPES) pools[tp].n = 0; },
    // grows a body's pool to fit; call before add
    need(type, n) { if (n > pools[type].cap) makePool(type, Math.ceil(n * 1.5 / 32) * 32); },
    setLod(l) { if (l === lod) return; lod = l; for (const tp of TYPES) { const p = pools[tp]; p.lod = l; p.meshes.forEach((m, j) => { m.geometry = p.geo[l][j]; }); } },
    add,
    end() { for (const tp of TYPES) { const p = pools[tp]; for (const m of p.meshes) { m.count = p.n; m.instanceMatrix.needsUpdate = true; } p.team.needsUpdate = p.elem.needsUpdate = p.fx.needsUpdate = true; } },
    // outline width in screen pixels (0 for none) and the drawing buffer size
    setOutline(px, w, h) { mat.userData.uLinePx.value = px; mat.userData.uRes.value.set(w, h); },
    tris() { const o = {}; for (const t of TYPES) o[t] = [Math.round(BODY[t].hi.tris), Math.round(BODY[t].lo.tris)]; return o; },
  };
}
export const _internal = { bakeBody, MAKE, cells, POSE, DIE };
