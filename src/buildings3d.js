// Tug of War: the 3D models of the buildings (build board, starting shop, rewards, market, events, forge, report).
// Every building has its own shape, so it reads by silhouette alone. The faction sets the colours and materials,
// the element adds its own effect and glow, and level-ups show on the model (pennants, gold trim, a crown, a glowing edge)
// as well as the gold studs on the front edge. The plinth follows the building's shape (data.js), one tile = one unit, and turns with it. Team colour is the plinth's edge and the pennants, taken from the
// Accessibility palette, so the colourblind-safe colours apply here too.
// Draw cost: every painted part of every building shares one texture atlas and one material, so a building is one
// mesh for its painted parts, one for its glowing parts and a few small moving parts (flames, orbs).
// The shapes and colours are described for the Godot port in docs/building-models.md; tools/export-buildings.html
// writes each model out as a .glb file with the painted texture.
import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';

const HAS_DOM = typeof document !== 'undefined' && !!document.createElement;
const DATA = (typeof window !== 'undefined' && window.DATA) || globalThis.DATA;
const DEF = Object.fromEntries(DATA.BUILDINGS.map(b => [b.id, b]));

// ---------- colours ----------
export const ECOL = { Fire: '#F28A3C', Frost: '#9FD8F5', Storm: '#D9C8FF', Earth: '#C9A66B', Shadow: '#B9A4E6', Light: '#F2E3A0' };
// the glow of each element's magic (brighter than the tag colour, so it reads as light)
export const EGLOW = { Fire: '#ffa040', Frost: '#bdf0ff', Storm: '#e4d6ff', Earth: '#c8f07a', Shadow: '#c79cff', Light: '#fff3b0' };
// each faction's materials: walls, trim, roof, base stone, accent metal, dark openings, window light
export const FPAL = {
  Humans: { wall: '#ece0c4', wk: 'cloth', trim: '#6a4428', tk: 'wood', roof: '#3F6FB5', stone: '#bdb09a', accent: '#e3b24f', dark: '#3b2a1f', light: '#ffd27a' },
  Dwarves: { wall: '#a79c8c', wk: 'stone', trim: '#7d7264', tk: 'stone', roof: '#A8742A', stone: '#8f8372', accent: '#e3b24f', dark: '#2a2024', light: '#ff9a3a' },
  Elves: { wall: '#d6c497', wk: 'wood', trim: '#8a6a3a', tk: 'wood', roof: '#2E8B57', stone: '#c9c0a8', accent: '#e8dca0', dark: '#30402a', light: '#e9ffd8' },
  Orcs: { wall: '#9a6b45', wk: 'wood', trim: '#5a3a22', tk: 'wood', roof: '#8A4B2A', stone: '#8f7a62', accent: '#e6dcc4', dark: '#2a1d14', light: '#ffb347' },
  Undead: { wall: '#77727e', wk: 'stone', trim: '#55505c', tk: 'stone', roof: '#6B5B95', stone: '#6e6874', accent: '#e6dcc4', dark: '#1c1820', light: '#b9f0c8' },
  Demons: { wall: '#4a2a30', wk: 'stone', trim: '#2e161b', tk: 'stone', roof: '#A12F3B', stone: '#3a2a2e', accent: '#e3b24f', dark: '#1a0c10', light: '#ff6a2a' },
  Beastkin: { wall: '#a98a5c', wk: 'wood', trim: '#6a4f30', tk: 'wood', roof: '#8A9430', stone: '#a39678', accent: '#e6dcc4', dark: '#2a2014', light: '#ffc56a' },
  Automata: { wall: '#8b979c', wk: 'metal', trim: '#4a5458', tk: 'metal', roof: '#2F8A8F', stone: '#7d868a', accent: '#c99a48', dark: '#1c2224', light: '#8fe0e4' },
};
const C = { gold: '#e3b24f', steel: '#b9c1c9', iron: '#55545c', wood: '#a5713f', woodD: '#6a4428', bark: '#6e4a2e', leaf: '#4f9a45', leaf2: '#72b14c', moss: '#5f8a3c',
  rock: '#9b968d', bone: '#e6dcc4', hay: '#d8b85a', cream: '#f1e6cf', red: '#b23a2e', snow: '#f4fbff', ice: '#bfe8ff', grass: '#7db24b', dirt: '#a57b4c', paving: '#b3a48c', plinth: '#8f8372' };
// team colours, from the Accessibility palette when it's there (standard: blue against red; safe: blue against orange)
const TEAM_DEF = [{ main: '#3d6fd6', trim: '#263f7d' }, { main: '#cc4538', trim: '#7c2a22' }];
export function teamColors() {
  const p = typeof window !== 'undefined' && window.GameAccess && window.GameAccess.palette;
  return p && p.cloth ? p.cloth : TEAM_DEF;
}

// ---------- the painted texture atlas ----------
// One 2048 canvas of 128-pixel cells; each (colour, material kind) pair is painted once into its own cell by the game's
// own painter (window.paintCanvas), and every part's UVs are squeezed into its cell.
const CELL = 128, PAD = 5, SIDE = 2048, PER = SIDE / CELL;
const atlas = { canvas: null, ctx: null, tex: null, cells: new Map(), dirty: false };
function cellOf(hex, k) {
  const key = hex + '|' + k; let c = atlas.cells.get(key); if (c) return c;
  const i = atlas.cells.size; if (i >= PER * PER) return atlas.cells.values().next().value; // full: reuse the first cell
  c = { i, u: (i % PER) * CELL, v: Math.floor(i / PER) * CELL }; atlas.cells.set(key, c);
  if (HAS_DOM) {
    if (!atlas.canvas) { atlas.canvas = document.createElement('canvas'); atlas.canvas.width = atlas.canvas.height = SIDE; atlas.ctx = atlas.canvas.getContext('2d'); }
    let src = null;
    try { src = window.paintCanvas ? window.paintCanvas(hex, k, CELL, true) : null; } catch (e) { src = null; }
    if (src) atlas.ctx.drawImage(src, c.u, c.v, CELL, CELL); else { atlas.ctx.fillStyle = hex; atlas.ctx.fillRect(c.u, c.v, CELL, CELL); }
    atlas.dirty = true;
  }
  return c;
}
function atlasTex() {
  if (!HAS_DOM) return null;
  if (!atlas.canvas) cellOf(C.plinth, 'stone');
  if (!atlas.tex) {
    const t = new THREE.CanvasTexture(atlas.canvas); t.colorSpace = THREE.SRGBColorSpace; t.flipY = false;
    // no mipmaps: they would bleed neighbouring cells into each other at a distance
    t.generateMipmaps = false; t.minFilter = THREE.LinearFilter; t.magFilter = THREE.LinearFilter; t.userData.keep = 1; atlas.tex = t;
  }
  if (atlas.dirty) { atlas.tex.needsUpdate = true; atlas.dirty = false; }
  return atlas.tex;
}
// a baked darkening toward the ground, so small models read as solid (the same as the 3D screens use)
function ao(m, min = .62, h = 1.0) {
  m.onBeforeCompile = sh => {
    sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nvarying float vAOy;').replace('#include <project_vertex>', '#include <project_vertex>\n\tvAOy=transformed.y;');
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nvarying float vAOy;').replace('#include <opaque_fragment>', `outgoingLight*=mix(${min.toFixed(2)},1.0,smoothstep(0.0,${h.toFixed(2)},vAOy));\n#include <opaque_fragment>`);
  };
  m.customProgramCacheKey = () => 'bao' + min + h; return m;
}
let MAT = null;
function mats() {
  if (MAT) { atlasTex(); return MAT; }
  const paint = ao(HAS_DOM ? new THREE.MeshLambertMaterial({ map: atlasTex() }) : new THREE.MeshLambertMaterial({ vertexColors: true }));
  const glow = new THREE.MeshBasicMaterial({ vertexColors: true, toneMapped: false });
  const haze = new THREE.MeshBasicMaterial({ vertexColors: true, toneMapped: false, transparent: true, opacity: .45, depthWrite: false, blending: THREE.AdditiveBlending });
  const banner = new THREE.MeshLambertMaterial({ map: HAS_DOM ? atlasTex() : null, vertexColors: !HAS_DOM, side: THREE.DoubleSide });
  MAT = { paint, glow, haze, banner }; Object.values(MAT).forEach(m => { m.userData.keep = 1; });
  return MAT;
}

// ---------- parts ----------
// A part is a mesh with what it's painted with in userData: { p: [hex, kind] } painted, { gl: hex } glowing,
// { hz: hex } a soft additive glow. bake() turns a group of parts into one mesh per kind.
const STUB = new THREE.MeshBasicMaterial();
const part = (geo, u, x = 0, y = 0, z = 0) => { const m = new THREE.Mesh(geo, STUB); m.position.set(x, y, z); m.userData = u; return m; };
const pt = (hex, k) => ({ p: [hex, k || 'stone'] });
function gableGeo(w, h, d) { const s = new THREE.Shape(); s.moveTo(-w / 2, 0); s.lineTo(w / 2, 0); s.lineTo(0, h); s.closePath(); const g = new THREE.ExtrudeGeometry(s, { depth: d, bevelEnabled: false }); g.translate(0, 0, -d / 2); return g; }
const K = {
  box: (w, h, d, hex, k, x, y, z) => part(new THREE.BoxGeometry(w, h, d), pt(hex, k), x, y, z),
  rbox: (w, h, d, hex, k, x, y, z, r = .04) => { const rr = Math.min(r, Math.min(w, h, d) / 2 - .004); return part(rr > .015 ? new RoundedBoxGeometry(w, h, d, 1, rr) : new THREE.BoxGeometry(w, h, d), pt(hex, k), x, y, z); },
  cyl: (rt, rb, h, hex, k, x, y, z, seg = 10) => part(new THREE.CylinderGeometry(rt, rb, h, seg), pt(hex, k), x, y, z),
  cone: (r, h, hex, k, x, y, z, seg = 8) => part(new THREE.ConeGeometry(r, h, seg), pt(hex, k), x, y, z),
  ball: (r, hex, k, x, y, z, ws = 9, hs = 6) => part(new THREE.SphereGeometry(r, ws, hs), pt(hex, k), x, y, z),
  dome: (r, hex, k, x, y, z, ws = 10) => part(new THREE.SphereGeometry(r, ws, 5, 0, Math.PI * 2, 0, Math.PI / 2), pt(hex, k), x, y, z),
  gable: (w, h, d, hex, k, x, y, z) => part(gableGeo(w, h, d), pt(hex, k), x, y, z),
  lathe: (pts, hex, k, x, y, z, seg = 10) => part(new THREE.LatheGeometry(pts.map(([r, yy]) => new THREE.Vector2(r, yy)), seg), pt(hex, k), x, y, z),
  // a ring lying flat (arc < 2π for part of one), standing up with stand=true
  ring: (r, t, hex, k, x, y, z, arc = Math.PI * 2, stand = false, seg = 18) => { const m = part(new THREE.TorusGeometry(r, t, 5, seg, arc), pt(hex, k), x, y, z); if (!stand) m.rotation.x = Math.PI / 2; return m; },
  rock: (s, hex, x, y, z, r) => { const m = part(new THREE.DodecahedronGeometry(.4), pt(hex, 'stone'), x, y, z); m.scale.set(s * (.75 + r() * .5), s * (.55 + r() * .35), s * (.75 + r() * .5)); m.rotation.y = r() * 6; return m; },
  // glowing parts: windows, runes, lava, crystals
  lit: (w, h, d, hex, x, y, z) => part(new THREE.BoxGeometry(w, h, d), { gl: hex }, x, y, z),
  litCyl: (rt, rb, h, hex, x, y, z, seg = 10) => part(new THREE.CylinderGeometry(rt, rb, h, seg), { gl: hex }, x, y, z),
  litRing: (r, t, hex, x, y, z, arc = Math.PI * 2, stand = false) => { const m = part(new THREE.TorusGeometry(r, t, 5, 20, arc), { gl: hex }, x, y, z); if (!stand) m.rotation.x = Math.PI / 2; return m; },
  gem: (r, hex, x, y, z) => part(new THREE.OctahedronGeometry(r), { gl: hex }, x, y, z),
  orb: (r, hex, x, y, z) => part(new THREE.SphereGeometry(r, 10, 7), { gl: hex }, x, y, z),
  haze: (r, hex, x, y, z) => part(new THREE.SphereGeometry(r, 10, 7), { hz: hex }, x, y, z),
  disc: (r, hex, x, y, z, seg = 16) => { const m = part(new THREE.CircleGeometry(r, seg), { gl: hex }, x, y, z); m.rotation.x = -Math.PI / 2; return m; },
};
const rot = (m, rx = 0, ry = 0, rz = 0) => { m.rotation.set(rx, ry, rz); return m; };
const scl = (m, sx, sy, sz) => { m.scale.set(sx, sy, sz); return m; };
const grp = (x = 0, y = 0, z = 0) => { const g = new THREE.Group(); g.position.set(x, y, z); return g; };
// a moving part keeps its own mesh; anim names an entry of the 3D screens' ANIM table
const dyn = (o, anim) => { o.userData.dyn = true; o.name = anim || 'moving'; if (anim) { o.userData.anim = anim; o.userData.y0 = o.position.y; } return o; };
const seeded = seed => { let a = seed >>> 0 || 1; return () => { a = (a * 1664525 + 1013904223) >>> 0; return a / 4294967296; }; };
const hashStr = s => { let h = 2166136261; for (let i = 0; i < s.length; i++) h = Math.imul(h ^ s.charCodeAt(i), 16777619); return h >>> 0; };

// UVs of a part squeezed into its atlas cell (UVs outside 0..1, as on extruded shapes, are first fitted into 0..1)
function fitUV(geo, cell) {
  const uv = geo.attributes.uv; if (!uv) return;
  let u0 = Infinity, v0 = Infinity, u1 = -Infinity, v1 = -Infinity;
  for (let i = 0; i < uv.count; i++) { const u = uv.getX(i), v = uv.getY(i); u0 = Math.min(u0, u); u1 = Math.max(u1, u); v0 = Math.min(v0, v); v1 = Math.max(v1, v); }
  const fit = u0 < -1e-4 || v0 < -1e-4 || u1 > 1.0001 || v1 > 1.0001, du = Math.max(1e-6, u1 - u0), dv = Math.max(1e-6, v1 - v0);
  const s = (CELL - 2 * PAD) / SIDE, ou = (cell.u + PAD) / SIDE, ov = (cell.v + PAD) / SIDE;
  for (let i = 0; i < uv.count; i++) {
    let u = uv.getX(i), v = uv.getY(i); if (fit) { u = (u - u0) / du; v = (v - v0) / dv; }
    // the painter puts light at the top of a cell; three's v runs bottom to top, and the atlas is not flipped
    uv.setXY(i, ou + u * s, ov + (1 - v) * s);
  }
  uv.needsUpdate = true;
}
const rgb = hex => new THREE.Color(hex);
// turn one part into a world-space geometry ready to merge (position, normal, uv, and a colour for exports)
function prep(o, inv) {
  let geo = o.geometry.clone().applyMatrix4(new THREE.Matrix4().multiplyMatrices(inv, o.matrixWorld)); if (geo.index) geo = geo.toNonIndexed();
  for (const a of Object.keys(geo.attributes)) if (!['position', 'normal', 'uv'].includes(a)) geo.deleteAttribute(a);
  if (!geo.attributes.uv) geo.setAttribute('uv', new THREE.BufferAttribute(new Float32Array(geo.attributes.position.count * 2), 2));
  const u = o.userData, hex = u.p ? u.p[0] : u.gl || u.hz || u.bn, col = rgb(hex), n = geo.attributes.position.count, ca = new Float32Array(n * 3);
  for (let i = 0; i < n; i++) { ca[i * 3] = col.r; ca[i * 3 + 1] = col.g; ca[i * 3 + 2] = col.b; } geo.setAttribute('color', new THREE.BufferAttribute(ca, 3));
  if (u.p || u.bn) fitUV(geo, cellOf(u.p ? u.p[0] : u.bn, u.p ? u.p[1] : 'cloth'));
  return geo;
}
// merge every static part of a group into one mesh per kind (painted, glowing, haze, banner cloth)
function bake(g) {
  const M = mats(); g.updateMatrixWorld(true);
  const inv = g.matrixWorld.clone().invert(), by = { paint: [], glow: [], haze: [], banner: [] }, rm = [];
  g.traverse(o => {
    if (!o.isMesh || o.material !== STUB) return;
    let moving = false; for (let p = o; p && p !== g; p = p.parent) if (p.userData.dyn) moving = true;
    const u = o.userData, kind = u.p ? 'paint' : u.gl ? 'glow' : u.hz ? 'haze' : 'banner';
    if (moving) { // a moving part: its own mesh with the shared material
      const geo = prep(o, o.matrixWorld.clone().invert()); // keeps its own local space
      o.geometry.dispose(); o.geometry = geo; o.material = M[kind]; if (kind === 'haze') o.renderOrder = 2; return;
    }
    by[kind].push(prep(o, inv)); rm.push(o);
  });
  for (const o of rm) { o.parent.remove(o); o.geometry.dispose(); }
  for (const kind of ['paint', 'banner', 'glow', 'haze']) {
    const gs = by[kind]; if (!gs.length) continue;
    const me = new THREE.Mesh(mergeGeometries(gs), M[kind]); gs.forEach(x => x.dispose());
    me.name = kind; if (kind === 'haze') me.renderOrder = 2; g.add(me);
  }
  atlasTex(); // upload any cells this model painted
  return g;
}
// soft shadows under a model, one per tile so the notches of its shape stay clear; never in the way of a tap
let blobMat = null;
const NO_RAY = () => {};
function shadow(spots) {
  if (!HAS_DOM) return null;
  if (!blobMat) {
    const c = document.createElement('canvas'); c.width = c.height = 64; const x = c.getContext('2d'), gr = x.createRadialGradient(32, 32, 0, 32, 32, 32);
    gr.addColorStop(0, 'rgba(30,20,25,.55)'); gr.addColorStop(.6, 'rgba(30,20,25,.25)'); gr.addColorStop(1, 'rgba(30,20,25,0)'); x.fillStyle = gr; x.fillRect(0, 0, 64, 64);
    const t = new THREE.CanvasTexture(c); t.userData.keep = 1; blobMat = new THREE.MeshBasicMaterial({ map: t, transparent: true, depthWrite: false }); blobMat.userData.keep = 1;
  }
  const geo = mergeGeometries(spots.map(([x, z]) => { const p = new THREE.PlaneGeometry(1.25, 1.25); p.rotateX(-Math.PI / 2); p.translate(x, 0, z); return p; }));
  const m = new THREE.Mesh(geo, blobMat); m.position.y = .005; m.renderOrder = 1; m.name = 'shadow'; m.userData.dyn = true; return m;
}

// ---------- the shape of a building (Evan, 2026-12-21: "more interesting shapes ... fitting them on the board should be part of the challenge") ----------
// The tiles a building covers after rot quarter turns clockwise, as [column, row] from the corner of the box around them (the
// same rule as sim.js's tiles(); kept here too because the tools load this file without the rules).
export function shapeTiles(def, rot = 0) {
  let c = def.cells, w = def.w || 1, h = def.h || 1;
  if (!c && Array.isArray(def.shape)) { c = []; def.shape.forEach((row, y) => [...row].forEach((ch, x) => { if (ch === '#') c.push([x, y]); })); }
  if (!c) { c = []; for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) c.push([x, y]); }
  for (let i = (+rot || 0) & 3; i > 0; i--) { const h0 = h; c = c.map(([x, y]) => [h0 - 1 - y, x]); h = w; w = h0; }
  return c;
}
const hasTile = cells => { const s = new Set(cells.map(c => c[0] + ',' + c[1])); return (x, y) => s.has(x + ',' + y); };
// thin bars along the outline of some tiles, `inset` inside it and t thick: { x, z, w, d } around each bar's middle, in tile units
// with tile [0, 0] at the origin. Neighbouring tiles share one bar, and the bars meet at the corners.
export function edgeBars(cells, inset, t) {
  const has = hasTile(cells), out = [];
  for (const [x, y] of cells) for (const s of [-1, 1]) {
    // along x: the back (s -1) or front (s 1) side, starting where the row of open sides starts
    if (!has(x, y + s) && !(has(x - 1, y) && !has(x - 1, y + s))) {
      let n = 1; while (has(x + n, y) && !has(x + n, y + s)) n++;
      const a = x - .5 + (has(x - 1, y) ? -inset : inset) - t / 2, b = x + n - .5 + (has(x + n, y) ? inset : -inset) + t / 2;
      out.push({ x: (a + b) / 2, z: y + s * (.5 - inset), w: b - a, d: t });
    }
    // along z: the left (s -1) or right (s 1) side
    if (!has(x + s, y) && !(has(x, y - 1) && !has(x + s, y - 1))) {
      let n = 1; while (has(x, y + n) && !has(x + s, y + n)) n++;
      const a = y - .5 + (has(x, y - 1) ? -inset : inset) + t / 2, b = y + n - .5 + (has(x, y + n) ? inset : -inset) - t / 2;
      out.push({ x: x + s * (.5 - inset), z: (a + b) / 2, w: t, d: b - a });
    }
  }
  return out;
}
// the tiles as flat rectangles [x0, z0, x1, z1]: `inset` in from the outline, and right up to the neighbour inside it
export function tileRects(cells, inset) {
  const has = hasTile(cells), out = [], i = inset;
  for (const [x, y] of cells) {
    const L = has(x - 1, y), R = has(x + 1, y), B = has(x, y - 1), F = has(x, y + 1);
    const x0 = x - .5 + (L ? 0 : i), x1 = x + .5 - (R ? 0 : i), z0 = y - .5 + (B ? 0 : i), z1 = y + .5 - (F ? 0 : i);
    // an inner corner of the outline takes a small square off the tile behind it
    const bl = L && B && !has(x - 1, y - 1) ? i : 0, br = R && B && !has(x + 1, y - 1) ? i : 0, fl = L && F && !has(x - 1, y + 1) ? i : 0, fr = R && F && !has(x + 1, y + 1) ? i : 0;
    const b = bl || br ? i : 0, f = fl || fr ? i : 0;
    out.push([x0, z0 + b, x1, z1 - f]); if (b) out.push([x0 + bl, z0, x1 - br, z0 + b]); if (f) out.push([x0 + fl, z1 - f, x1 - fr, z1]);
  }
  return out;
}

// ---------- shared pieces ----------
// a flame that flickers (Calm: still)
function flame(s, hex = '#ffb347') { const f = dyn(grp(), 'flame'); f.add(part(new THREE.ConeGeometry(.2 * s, .55 * s, 7), { gl: hex }, 0, .3 * s, 0), part(new THREE.ConeGeometry(.11 * s, .34 * s, 6), { gl: '#fff1a8' }, 0, .24 * s, .03 * s)); return f; }
// a pennant on a pole in the team colour; static, so it merges into the model
function pennant(g, x, y, z, team, h = .55, flip = 1) {
  const T = (teamColors()[team || 0] || teamColors()[0]);
  g.add(K.cyl(.012, .015, h, C.woodD, 'wood', x, y + h / 2, z, 5), K.ball(.025, C.gold, 'metal', x, y + h + .02, z, 6, 4));
  const s = new THREE.Shape(); s.moveTo(0, 0); s.lineTo(.26, -.05); s.lineTo(.18, -.09); s.lineTo(.26, -.14); s.lineTo(0, -.17);
  const f = part(new THREE.ShapeGeometry(s), { bn: T.main }, x + .012 * flip, y + h - .02, z); f.scale.x = flip; g.add(f);
}
// the front edge of the plinth's gate tile (P.gate): one gold stud per level (up to six), so the exact level stays countable
function studs(g, P, lv) { const [x, z] = P.gate; for (let i = 0; i < Math.min(lv, 6); i++) g.add(K.ball(.045, C.gold, 'metal', x - .33 + i * .13, .15, z + .43, 7, 5)); }

// ---------- the element's effect ----------
// s: what the building's own model reports (top: highest point, eave: roof edge height, front: z of its front face,
// spot: [x, z] of a free corner at the front, mark: [x, y, z] where its glowing element mark goes)
function element(g, e, W, D, y0, s, big) {
  const eg = EGLOW[e] || '#fff', [cx, cz] = s.spot || [W / 2 - .13, D / 2 - .13];
  if (s.mark) { const [mx, my, mz] = s.mark; g.add(K.gem(.05 + (big ? .02 : 0), eg, mx, my, mz)); }
  if (e === 'Fire') { g.add(K.cyl(.07, .045, .1, C.iron, 'metal', cx, y0 + .05, cz, 8), K.ring(.07, .012, C.iron, 'metal', cx, y0 + .1, cz)); const fl = flame(.36); fl.position.set(cx, y0 + .1, cz); g.add(fl); }
  else if (e === 'Frost') {
    if (s.eave && s.icicles !== false) { const n = Math.max(3, Math.round((s.iw || W * .7) / .12)); for (let i = 0; i < n; i++) g.add(rot(K.cone(.02, .1 + (i % 2) * .06, C.ice, 'metal', -(s.iw || W * .7) / 2 + (i + .5) * (s.iw || W * .7) / n, s.eave - .06, s.front + .02, 5), Math.PI)); }
    [[0, .17, .055], [.07, .11, .04], [-.06, .1, .035]].forEach(([dx, h, r]) => g.add(rot(K.cone(r, h, C.ice, 'metal', cx + dx, y0 + h / 2, cz - Math.abs(dx), 5), 0, 0, dx * 3)));
    g.add(K.gem(.035, eg, cx, y0 + .2, cz));
  }
  else if (e === 'Storm') {
    const [x, y, z] = s.rod || [cx, y0, cz]; g.add(K.cyl(.01, .014, .36, C.steel, 'metal', x, y + .18, z, 4), K.ring(.035, .008, '#b87333', 'metal', x, y + .26, z), K.ring(.035, .008, '#b87333', 'metal', x, y + .18, z));
    const sp = dyn(grp(x, y + .4, z), 'pulse'); sp.add(K.gem(.055, eg, 0, 0, 0)); g.add(sp);
  }
  else if (e === 'Earth') { const r = seeded(hashStr(W + 'x' + D + s.top)); g.add(K.rock(.28, C.moss, cx, y0 + .05, cz, r), K.rock(.18, C.rock, cx - .1, y0 + .03, cz + .04, r), K.gem(.05, eg, cx + .03, y0 + .16, cz - .02)); for (let i = 0; i < 3; i++) g.add(K.cone(.025, .08, C.leaf2, 'leaf', cx + (r() - .5) * .2, y0 + .04, cz + (r() - .5) * .16, 4)); }
  else if (e === 'Shadow') { const o = dyn(grp(cx, y0 + .32, cz), 'bob'); o.add(K.ball(.07, '#2b2033', 'metal', 0, 0, 0, 9, 7), rot(K.litRing(.12, .01, eg, 0, 0, 0), 1.2, .3, 0)); g.add(o, K.haze(.09, eg, cx, y0 + .32, cz)); }
  else if (e === 'Light') { const [x, y, z] = s.halo || [0, s.top + .14, 0]; const h = dyn(grp(x, y, z), 'pulse'); h.add(K.litRing(big ? .19 : .14, .016, eg, 0, 0, 0)); g.add(h); }
}

// ---------- level-ups ----------
// Lv 2: a pennant. Lv 3 (the first milestone): gold trim along the plinth's edges and a gold finial on the top.
// Lv 4-5: a second pennant. Lv 6: a gold crown on top. Lv 9 and up: a strip of the element's light along the plinth's edges.
// P: where things go on this shape's plinth (plan())
function levels(g, P, lv, team, e, s) {
  studs(g, P, lv);
  const ph = Math.max(.55, Math.min(1.35, s.top * .85));
  if (lv >= 2) pennant(g, P.backL[0] - .37, .14, P.backL[1] - .37, team, ph, 1);
  if (lv >= 4) pennant(g, P.backR[0] + .37, .14, P.backR[1] - .37, team, ph, -1);
  if (lv >= 3) {
    P.bars(.045, .03).forEach(b => g.add(K.box(b.w, .03, b.d, C.gold, 'metal', b.x, .135, b.z)));
    const [x, y, z] = s.crest || [0, s.top, 0];
    if (lv < 6) g.add(K.cyl(.012, .02, .1, C.gold, 'metal', x, y + .04, z, 5), K.ball(.035, C.gold, 'metal', x, y + .1, z, 7, 5));
    else { const cr = grp(x, y + .02, z); cr.add(K.cyl(.09, .08, .06, C.gold, 'metal', 0, .03, 0, 10)); for (let i = 0; i < 5; i++) { const a = i / 5 * Math.PI * 2; cr.add(K.cone(.022, .08, C.gold, 'metal', Math.sin(a) * .08, .1, Math.cos(a) * .08, 4)); } cr.add(K.gem(.03, EGLOW[e] || '#fff', 0, .09, 0)); g.add(cr); }
  }
  if (lv >= 9) { const rim = dyn(grp(0, .03, 0), 'rim'); P.bars(.01, .035).forEach(b => rim.add(K.lit(b.w, .035, b.d, EGLOW[e] || '#fff', b.x, 0, b.z))); g.add(rim); }
}

// ---------- the buildings ----------
// Each builder gets b: { g, W, D, y0, f (faction palette), F (faction name), e, ec, eg, r (seeded random), big }
// and returns what element() and levels() need. Shapes are fixed by building; colours follow the faction, so an event
// that changes a building's faction or element repaints it but keeps its shape.
function gableRoof(g, bw, bd, rh, hex, y, k = 'roof') { const along = bw >= bd; const r = K.gable((along ? bd : bw) + .14, rh, (along ? bw : bd) + .12, hex, k, 0, y, 0); if (along) r.rotation.y = Math.PI / 2; g.add(r); return r; }
function door(g, w, h, hex, y, z, x = 0) { g.add(K.box(w, h - w / 2, .03, hex, 'wood', x, y + (h - w / 2) / 2, z)); g.add(rot(K.cyl(w / 2, w / 2, .03, hex, 'wood', x, y + h - w / 2, z, 10), Math.PI / 2)); }
function crenels(g, w, d, y, hex, k, size = .09) {
  const n = Math.max(2, Math.round(w / (size * 2))), m = Math.max(2, Math.round(d / (size * 2)));
  for (let i = 0; i < n; i++) for (const sz of [-1, 1]) g.add(K.box(size, size, size, hex, k, -w / 2 + size / 2 + i * (w - size) / (n - 1), y + size / 2, sz * (d / 2 - size / 2)));
  for (let i = 1; i < m - 1; i++) for (const sx of [-1, 1]) g.add(K.box(size, size, size, hex, k, sx * (w / 2 - size / 2), y + size / 2, -d / 2 + size / 2 + i * (d - size) / (m - 1)));
}
function spikes(g, n, r, y, hex, cx = 0, cz = 0, len = .16, sx = 1, sz = 1) { for (let i = 0; i < n; i++) { const a = i / n * Math.PI * 2; g.add(rot(K.cone(.025, len, hex, 'wood', cx + Math.sin(a) * r * sx, y, cz + Math.cos(a) * r * sz, 5), Math.cos(a) * 1.0, 0, -Math.sin(a) * 1.0)); } }
function skull(g, x, y, z, s = 1, hex = C.bone) { g.add(K.ball(.05 * s, hex, 'stone', x, y, z, 7, 5), K.box(.05 * s, .03 * s, .04 * s, hex, 'stone', x, y - .04 * s, z + .01 * s), K.lit(.016 * s, .016 * s, .01, '#1a1014', x - .018 * s, y + .005 * s, z + .047 * s), K.lit(.016 * s, .016 * s, .01, '#1a1014', x + .018 * s, y + .005 * s, z + .047 * s)); }

const B = {
  // ===== HUMANS: whitewashed timber, blue roofs, warm windows =====
  h_fire({ g, W, D, y0, f }) { // Ember Range: an archery range, an open shed at the back and two round targets in front
    const sz = -D / 2 + .38;
    for (const sx of [-1, 1]) for (const zz of [-1, 1]) g.add(K.cyl(.025, .03, .42, f.trim, 'wood', sx * (W / 2 - .12), y0 + .21, sz + zz * .24, 6));
    g.add(K.rbox(W - .2, .26, .08, f.wall, f.wk, 0, y0 + .13, sz - .24, .02)); gableRoof(g, W - .1, .62, .26, f.roof, y0 + .42);
    g.add(K.box(W - .3, .03, .2, f.trim, 'wood', 0, y0 + .2, sz)); for (let i = 0; i < 5; i++) g.add(rot(K.cyl(.006, .006, .3, C.woodD, 'wood', -.15 + i * .07, y0 + .32, sz - .05, 3), .25, 0, 0));
    const tz = D / 2 - .42;
    [[-.2, .27], [.2, .22]].forEach(([x, r], i) => {
      const t = grp(x, y0, tz - i * .18);
      t.add(rot(K.cyl(.018, .018, .44, f.trim, 'wood', -.08, .2, -.04, 4), -.25, 0, .15), rot(K.cyl(.018, .018, .44, f.trim, 'wood', .08, .2, -.04, 4), -.25, 0, -.15));
      t.add(rot(K.cyl(r * .55, r * .55, .06, C.hay, 'cloth', 0, .26 + r * .5, 0, 14), Math.PI / 2 - .15), rot(K.cyl(r * .4, r * .4, .065, C.cream, 'cloth', 0, .26 + r * .5, .002, 14), Math.PI / 2 - .15), rot(K.cyl(r * .25, r * .25, .07, C.red, 'cloth', 0, .26 + r * .5, .004, 12), Math.PI / 2 - .15), rot(K.cyl(r * .1, r * .1, .075, C.gold, 'metal', 0, .26 + r * .5, .006, 8), Math.PI / 2 - .15));
      t.add(rot(K.cyl(.006, .006, .16, C.woodD, 'wood', .03, .3 + r * .5, .06, 3), Math.PI / 2 - .4, .3, 0)); g.add(t);
    });
    return { top: y0 + .68, eave: y0 + .42, front: sz + .32, iw: W - .2, spot: [W / 2 - .14, D / 2 - .14], mark: [0, y0 + .56, sz + .33], crest: [0, y0 + .68, sz], halo: [0, y0 + .9, sz] };
  },
  h_frost({ g, W, D, y0, f, big }) { // Winterguard Keep: a stone keep with four round corner towers and a tall donjon
    const kw = W * .66, kd = D * .62, kh = .62;
    g.add(K.rbox(kw, kh, kd, f.stone, 'stone', 0, y0 + kh / 2, .05, .03)); crenels(g, kw, kd, y0 + kh, f.stone, 'stone', .09);
    for (const sx of [-1, 1]) for (const sz of [-1, 1]) { const x = sx * kw / 2, z = sz * kd / 2 + .05; g.add(K.cyl(.16, .18, kh + .3, f.stone, 'stone', x, y0 + (kh + .3) / 2, z, 10), K.cone(.21, .36, f.roof, 'roof', x, y0 + kh + .48, z, 10), K.lit(.04, .08, .02, f.light, x, y0 + kh * .7, z + sz * .17)); }
    const dh = 1.18; g.add(K.rbox(.42, dh, .42, f.wall, 'stone', 0, y0 + dh / 2, -.05, .03), rot(K.cone(.36, .5, f.roof, 'roof', 0, y0 + dh + .25, -.05, 4), 0, Math.PI / 4, 0));
    g.add(K.lit(.07, .12, .02, f.light, 0, y0 + dh * .78, .17)); door(g, .24, .34, f.dark, y0, kd / 2 + .06);
    for (let i = 0; i < 4; i++) g.add(K.box(.012, .2, .012, C.iron, 'metal', -.08 + i * .053, y0 + .14, kd / 2 + .08));
    g.add(K.box(.32, .2, .02, f.roof, 'cloth', 0, y0 + kh * .82, kd / 2 + .065), K.box(.06, .06, .022, C.gold, 'metal', 0, y0 + kh * .82, kd / 2 + .07));
    for (const sx of [-1, 1]) for (const sz of [-1, 1]) g.add(K.cone(.2, .07, C.snow, 'cloth', sx * kw / 2, y0 + kh + .32, sz * kd / 2 + .05, 10));
    return { top: y0 + dh + .5, eave: y0 + kh, front: kd / 2 + .06, iw: kw, spot: [W / 2 - .12, D / 2 - .1], mark: [0, y0 + dh * .9, .17], crest: [0, y0 + dh + .5, -.05], halo: [0, y0 + dh + .7, -.05], rod: [0, y0 + dh + .5, -.05] };
  },
  h_storm({ g, W, D, y0, f }) { // Thunderhoof Stables: a timber stable with two half-doors, a horse looking out, hay and a horseshoe over the door
    const bw = W - .16, bd = D * .62, bz = -.08, bh = .34, fz = bz + bd / 2 + .012;
    g.add(K.rbox(bw, bh, bd, f.wall, f.wk, 0, y0 + bh / 2, bz, .02)); gableRoof(g, bw, bd, .26, f.roof, y0 + bh);
    for (const sx of [-1, 1]) g.add(K.box(.04, bh, .04, f.trim, 'wood', sx * bw / 2, y0 + bh / 2, bz + bd / 2));
    for (const sx of [-1, 1]) g.add(K.box(.2, .16, .02, f.trim, 'wood', sx * .16, y0 + .08, fz), K.box(.2, .12, .015, f.dark, 'wood', sx * .16, y0 + .23, fz - .004));
    const hh = grp(-.16, y0 + .24, fz + .02); // a horse's head looking out of the left stall
    hh.add(scl(K.ball(.06, '#6a4a32', 'cloth', 0, 0, .02), 1, 1.1, 1.6), K.box(.05, .05, .08, '#5a3e2a', 'cloth', 0, -.03, .1), rot(K.cone(.015, .05, '#5a3e2a', 'cloth', -.03, .07, 0, 4), 0, 0, .2), rot(K.cone(.015, .05, '#5a3e2a', 'cloth', .03, .07, 0, 4), 0, 0, -.2), K.box(.02, .1, .05, '#2a1d14', 'cloth', 0, .05, -.02)); g.add(hh);
    g.add(rot(K.ring(.045, .012, C.steel, 'metal', 0, y0 + bh - .05, fz + .01, Math.PI * 1.4, true), 0, 0, -Math.PI * .2));
    g.add(K.rbox(.16, .1, .1, C.hay, 'cloth', .28, y0 + .05, D / 2 - .1, .02), K.box(.5, .025, .025, f.trim, 'wood', -.05, y0 + .16, D / 2 - .06));
    for (const sx of [-1, 1]) g.add(K.box(.025, .16, .025, f.trim, 'wood', -.05 + sx * .23, y0 + .08, D / 2 - .06));
    return { top: y0 + bh + .3, eave: y0 + bh, front: fz, iw: bw, spot: [W / 2 - .12, -D / 2 + .12], mark: [0, y0 + bh + .1, fz - .05], crest: [0, y0 + bh + .26, bz], rod: [bw / 2 - .05, y0 + bh + .1, bz], halo: [0, y0 + bh + .45, bz] };
  },
  h_earth({ g, W, D, y0, f }) { // Pikeyard: a palisade yard with a barracks and racks of tall crossed pikes
    const bz = -D / 2 + .3; g.add(K.rbox(W - .2, .34, .42, f.wall, f.wk, 0, y0 + .17, bz, .02)); gableRoof(g, W - .2, .42, .24, f.roof, y0 + .34);
    for (const sx of [-1, 1]) g.add(K.box(.04, .34, .04, f.trim, 'wood', sx * (W / 2 - .1), y0 + .17, bz + .21)); door(g, .14, .22, f.dark, y0, bz + .22);
    const r = seeded(7); for (const sx of [-1, 1]) for (let i = 0; i < 6; i++) { const z = bz + .32 + i * .16; if (z > D / 2 - .06) break; g.add(K.cyl(.028, .03, .24 + r() * .06, C.bark, 'wood', sx * (W / 2 - .06), y0 + .12, z, 5)); }
    for (let i = 0; i < 3; i++) { const z = .05 + i * .22; for (const s2 of [-1, 1]) { const p = grp(0, y0, z); p.rotation.z = s2 * .32; p.add(K.cyl(.01, .012, 1.1, C.woodD, 'wood', 0, .55, 0, 4), K.cone(.025, .09, C.steel, 'metal', 0, 1.14, 0, 4)); g.add(p); } }
    g.add(K.box(.04, .3, .04, f.trim, 'wood', -.18, y0 + .15, .27), K.box(.04, .3, .04, f.trim, 'wood', .18, y0 + .15, .27), K.box(.4, .04, .04, f.trim, 'wood', 0, y0 + .27, .27));
    return { top: y0 + 1.15, eave: y0 + .34, front: bz + .22, iw: W - .3, spot: [W / 2 - .14, D / 2 - .12], mark: [0, y0 + .5, bz + .22], crest: [0, y0 + .58, bz], halo: [0, y0 + 1.3, .27] };
  },
  h_shadow({ g, W, D, y0, f }) { // Spymaster's Lodge: a tall, narrow house with a jutting upper floor and a raven on the ridge
    g.add(K.rbox(.46, .4, .46, f.stone, 'stone', 0, y0 + .2, -.02, .02), K.rbox(.58, .38, .56, f.wall, f.wk, 0, y0 + .59, 0, .02));
    for (const sx of [-1, 1]) for (const sz of [-1, 1]) g.add(K.box(.04, .38, .04, f.trim, 'wood', sx * .29, y0 + .59, sz * .28));
    g.add(K.box(.6, .03, .58, f.trim, 'wood', 0, y0 + .41, 0), rot(K.box(.04, .5, .02, f.trim, 'wood', -.14, y0 + .6, .285), 0, 0, .6), rot(K.box(.04, .5, .02, f.trim, 'wood', .14, y0 + .6, .285), 0, 0, -.6));
    gableRoof(g, .5, .64, .5, '#2f3d66', y0 + .78);
    g.add(K.lit(.08, .1, .02, '#6a5a9a', -.13, y0 + .62, .286), K.lit(.08, .1, .02, '#6a5a9a', .13, y0 + .62, .286), K.box(.14, .24, .02, f.dark, 'wood', 0, y0 + .12, .215));
    const rv = grp(.08, y0 + 1.27, -.05); rv.add(scl(K.ball(.05, '#1e1a24', 'cloth', 0, 0, 0), 1, .9, 1.5), K.ball(.032, '#1e1a24', 'cloth', 0, .04, .06), rot(K.cone(.012, .05, C.gold, 'metal', 0, .04, .1, 4), Math.PI / 2), rot(K.box(.05, .01, .07, '#1e1a24', 'cloth', 0, .01, -.07), .3)); g.add(rv);
    g.add(K.cyl(.006, .006, .12, C.iron, 'metal', .3, y0 + .38, .28, 3), K.lit(.04, .06, .04, '#ffcf6a', .3, y0 + .3, .28));
    return { top: y0 + 1.3, eave: y0 + .78, front: .29, iw: .5, spot: [-W / 2 + .14, D / 2 - .12], mark: [0, y0 + .9, .3], crest: [-.18, y0 + 1.25, 0], rod: [-.18, y0 + 1.2, 0], halo: [0, y0 + 1.48, 0] };
  },
  h_light({ g, W, D, y0, f }) { // Chapter of Dawn: the Paladins' chapter house, a long nave and a tall bell tower with a spire
    const nz = -.25, nd = D - .75; g.add(K.rbox(.6, .46, nd, f.wall, f.wk, 0, y0 + .23, nz, .02)); gableRoof(g, .6, nd, .36, f.roof, y0 + .46);
    for (let i = 0; i < 3; i++) for (const sx of [-1, 1]) g.add(K.lit(.02, .12, .06, f.light, sx * .305, y0 + .28, nz - nd / 2 + .2 + i * (nd - .4) / 2));
    const tz = D / 2 - .32, th = .95; g.add(K.rbox(.38, th, .38, f.wall, f.wk, 0, y0 + th / 2, tz, .02));
    for (const sx of [-1, 1]) for (const sz of [-1, 1]) g.add(K.box(.04, th, .04, f.trim, 'wood', sx * .19, y0 + th / 2, tz + sz * .19));
    g.add(K.box(.42, .04, .42, f.trim, 'wood', 0, y0 + th, tz)); for (const sx of [-1, 1]) for (const sz of [-1, 1]) g.add(K.box(.05, .2, .05, f.wall, f.wk, sx * .17, y0 + th + .12, tz + sz * .17));
    g.add(K.lathe([[.0, 0], [.07, .01], [.08, .1], [.05, .14], [0, .15]], C.gold, 'metal', 0, y0 + th + .04, tz, 10), K.box(.44, .04, .44, f.trim, 'wood', 0, y0 + th + .24, tz));
    g.add(rot(K.cone(.3, .7, f.roof, 'roof', 0, y0 + th + .6, tz, 4), 0, Math.PI / 4, 0), K.cyl(.01, .01, .16, C.gold, 'metal', 0, y0 + th + 1.0, tz, 4), K.box(.09, .015, .015, C.gold, 'metal', 0, y0 + th + 1.03, tz));
    g.add(rot(K.litRing(.07, .02, f.light, 0, y0 + th * .7, tz + .192, Math.PI * 2, true), 0, 0, 0), K.lit(.06, .06, .02, f.light, 0, y0 + th * .7, tz + .193)); door(g, .14, .26, f.dark, y0, tz + .195);
    return { top: y0 + th + 1.08, eave: y0 + .46, front: tz + .2, iw: .4, spot: [W / 2 - .12, D / 2 - .1], mark: [0, y0 + th * .45, tz + .2], crest: [0, y0 + th + 1.08, tz], halo: [0, y0 + th + 1.25, tz] };
  },

  // ===== DWARVES: squat grey stone, bronze roofs, gold runes, forge glow =====
  d_fire({ g, W, D, y0, f }) { // Flamecaster Foundry: a long foundry with two great chimneys, a glowing furnace mouth and an anvil out front
    const bw = W - .3, bd = D - .3, bh = .44; g.add(K.rbox(bw, bh, bd, f.wall, 'stone', 0, y0 + bh / 2, -.04, .03), K.box(bw + .06, .07, bd + .06, f.trim, 'stone', 0, y0 + bh + .035, -.04));
    g.add(K.box(bw + .02, .04, bd + .02, f.accent, 'metal', 0, y0 + bh * .7, -.04), rot(K.cone(Math.hypot(bw, bd) * .36, .22, f.roof, 'roof', 0, y0 + bh + .18, -.04, 4), 0, Math.PI / 4, 0));
    for (const sx of [-1, 1]) { const x = sx * bw * .3; g.add(K.cyl(.11, .14, .72, f.stone, 'stone', x, y0 + bh + .36, -.12, 8), K.cyl(.14, .14, .06, f.trim, 'stone', x, y0 + bh + .72, -.12, 8), K.litCyl(.09, .09, .02, f.light, x, y0 + bh + .76, -.12, 8)); }
    const mz = bd / 2 - .04 + .001; g.add(K.box(.36, .26, .03, f.dark, 'stone', -.12, y0 + .13, mz), K.lit(.3, .16, .02, f.light, -.12, y0 + .1, mz + .012), rot(K.cyl(.18, .18, .03, f.dark, 'stone', -.12, y0 + .26, mz, 10), Math.PI / 2));
    const a = grp(.36, y0, D / 2 - .16); a.add(K.rbox(.16, .1, .12, f.stone, 'stone', 0, .05, 0, .02), K.box(.08, .1, .07, C.iron, 'metal', 0, .15, 0), K.rbox(.26, .07, .1, '#6a6a74', 'metal', .02, .23, 0, .02), rot(K.cone(.05, .1, '#6a6a74', 'metal', -.15, .23, 0, 5), 0, 0, Math.PI / 2));
    a.add(rot(K.cyl(.01, .01, .2, C.woodD, 'wood', .05, .32, 0, 4), 0, 0, -.9), K.box(.06, .04, .04, C.iron, 'metal', .12, .38, 0)); g.add(a);
    return { top: y0 + bh + .78, eave: y0 + bh, front: mz, iw: bw, spot: [-W / 2 + .14, D / 2 - .12], mark: [.2, y0 + bh * .7, mz + .01], crest: [0, y0 + bh + .07, -.04], rod: [0, y0 + bh + .07, -.04], halo: [0, y0 + bh + .3, -.04] };
  },
  d_frost({ g, W, D, y0, f, r }) { // Frostbreaker Hall: a squat hall dug into a rock, with a giant warhammer standing on its roof
    const bw = W * .62, bd = D - .3, bh = .42; for (let i = 0; i < 4; i++) g.add(K.rock(.55 + r() * .25, C.rock, -W / 2 + .2 + r() * .15, y0 + .12, -D / 2 + .2 + i * .14, r));
    g.add(K.rbox(bw, bh, bd, f.wall, 'stone', .18, y0 + bh / 2, 0, .03), K.box(bw - .14, .06, bd - .14, f.roof, 'roof', .18, y0 + bh + .03, 0)); crenels(g, bw, bd, y0 + bh, f.wall, 'stone', .08);
    g.add(K.box(bw + .02, .04, bd + .02, f.accent, 'metal', .18, y0 + bh * .68, 0)); door(g, .2, .28, f.dark, y0, bd / 2 + .005, .18);
    g.add(K.box(.18, .12, .02, f.roof, 'cloth', .18, y0 + bh * .86, bd / 2 + .01));
    const hm = grp(.18, y0 + bh, -.02); hm.add(K.cyl(.035, .04, .72, C.woodD, 'wood', 0, .36, 0, 6), K.ring(.045, .012, f.accent, 'metal', 0, .2, 0), K.ring(.045, .012, f.accent, 'metal', 0, .5, 0));
    hm.add(K.rbox(.5, .22, .24, '#8d929c', 'metal', 0, .82, 0, .03), K.box(.52, .05, .26, f.accent, 'metal', 0, .82, 0), K.box(.06, .26, .28, '#6a6a74', 'metal', -.27, .82, 0), K.box(.06, .26, .28, '#6a6a74', 'metal', .27, .82, 0)); g.add(hm);
    return { top: y0 + bh + .94, eave: y0 + bh, front: bd / 2, iw: bw, spot: [W / 2 - .13, D / 2 - .12], mark: [.18, y0 + bh + .82, -.02 + .135], crest: [.18, y0 + bh + .94, -.02], rod: [-.45, y0 + .45, -.1], halo: [.18, y0 + bh + 1.12, -.02] };
  },
  d_storm({ g, W, D, y0, f }) { // Lightning Rod: an iron mast with copper coils on an eight-sided stone base
    g.add(K.cyl(.32, .36, .14, f.stone, 'stone', 0, y0 + .07, 0, 8), K.cyl(.22, .26, .12, f.roof, 'roof', 0, y0 + .2, 0, 8), K.cyl(.24, .24, .03, f.accent, 'metal', 0, y0 + .27, 0, 8));
    for (let i = 0; i < 4; i++) { const a = i / 4 * Math.PI * 2 + Math.PI / 4; g.add(rot(K.cyl(.012, .012, .62, C.iron, 'metal', Math.sin(a) * .1, y0 + .55, Math.cos(a) * .1, 4), Math.cos(a) * .3, 0, -Math.sin(a) * .3)); }
    g.add(K.cyl(.022, .032, 1.4, '#6a6a74', 'metal', 0, y0 + .96, 0, 6));
    [.62, .82, 1.02, 1.2].forEach((y, i) => g.add(K.ring(.09 - i * .012, .018, '#b87333', 'metal', 0, y0 + y, 0)));
    g.add(K.ball(.05, '#b87333', 'metal', 0, y0 + 1.66, 0, 8, 6), K.cone(.012, .14, C.steel, 'metal', 0, y0 + 1.76, 0, 4));
    for (let i = 0; i < 3; i++) { const a = i / 3 * Math.PI * 2; g.add(rot(K.box(.012, .16, .012, f.accent, 'metal', Math.sin(a) * .2, y0 + .37, Math.cos(a) * .2), 0, a, 0)); }
    return { top: y0 + 1.84, eave: y0 + .27, front: .3, icicles: false, spot: [W / 2 - .13, D / 2 - .12], mark: [0, y0 + .2, .245], crest: [0, y0 + .27, .2], rod: [0, y0 + 1.68, 0], halo: [0, y0 + 1.95, 0] };
  },
  d_earth({ g, W, D, y0, f, eg }) { // Stonebreaker Gate: a rune-cut gate between two squat towers, with a stone golem standing guard
    const gz = -.15, tw = .42, th = .95, gw = W - 2 * tw - .1, tx = W / 2 - tw / 2 - .05;
    for (const sx of [-1, 1]) {
      const x = sx * tx; g.add(K.rbox(tw, th, .62, f.wall, 'stone', x, y0 + th / 2, gz, .03), K.box(tw + .06, .07, .68, f.trim, 'stone', x, y0 + th + .035, gz));
      g.add(rot(K.cone(.36, .3, f.roof, 'roof', x, y0 + th + .22, gz, 4), 0, Math.PI / 4, 0), K.box(tw + .02, .04, .64, f.accent, 'metal', x, y0 + th * .62, gz), K.lit(.05, .1, .02, f.light, x, y0 + th * .78, gz + .315));
    }
    g.add(K.box(gw + .24, .2, .56, f.trim, 'stone', 0, y0 + .8, gz), K.rbox(gw + .1, .72, .46, f.stone, 'stone', 0, y0 + .36, gz - .03, .02));
    g.add(K.box(gw - .06, .62, .03, f.dark, 'wood', 0, y0 + .31, gz + .215)); for (const y of [.14, .44]) g.add(K.box(gw - .04, .035, .04, C.iron, 'metal', 0, y0 + y, gz + .225));
    for (let i = 0; i < 5; i++) g.add(K.lit(.035, .06, .01, eg, -gw / 2 + .08 + i * (gw - .16) / 4, y0 + .8, gz + .285));
    const gm = grp(0, y0, D / 2 - .33); // the golem, kneeling on guard in front of the gate
    gm.add(K.rbox(.3, .34, .22, C.rock, 'stone', 0, .42, 0, .05), K.rbox(.16, .13, .14, C.rock, 'stone', 0, .66, .02, .03), K.lit(.03, .015, .01, eg, -.035, .67, .095), K.lit(.03, .015, .01, eg, .035, .67, .095), K.lit(.06, .07, .01, eg, 0, .45, .115));
    for (const sx of [-1, 1]) gm.add(K.rbox(.1, .32, .11, C.rock, 'stone', sx * .22, .36, .02, .03), K.rbox(.12, .26, .13, '#8a857c', 'stone', sx * .08, .13, 0, .03));
    g.add(gm);
    return { top: y0 + th + .37, eave: y0 + th, front: gz + .3, iw: W - .2, icicles: false, spot: [W / 2 - .15, D / 2 - .15], mark: [0, y0 + .9, gz + .29], crest: [-tx, y0 + th + .37, gz], rod: [tx, y0 + th + .37, gz], halo: [0, y0 + th + .6, gz] };
  },
  d_shadow({ g, W, D, y0, f, eg }) { // Runecaster's Vault: a heavy vault with a round door, behind a row of glowing runestones
    const vz = -.35, vw = W - .2, vd = .8, vh = .5; g.add(K.rbox(vw, vh, vd, f.wall, 'stone', 0, y0 + vh / 2, vz, .03), K.box(vw + .08, .08, vd + .08, f.trim, 'stone', 0, y0 + vh + .04, vz));
    g.add(K.rbox(vw * .6, .16, vd * .6, f.roof, 'roof', 0, y0 + vh + .16, vz, .03), K.box(vw * .6 + .04, .03, vd * .6 + .04, f.accent, 'metal', 0, y0 + vh + .25, vz));
    const dz = vz + vd / 2 + .01; g.add(rot(K.cyl(.19, .19, .04, f.trim, 'stone', 0, y0 + .24, dz, 14), Math.PI / 2), rot(K.ring(.19, .02, f.accent, 'metal', 0, y0 + .24, dz + .02, Math.PI * 2, true), 0, 0, 0), rot(K.cyl(.05, .05, .05, f.accent, 'metal', 0, y0 + .24, dz + .03, 8), Math.PI / 2));
    for (let i = 0; i < 6; i++) { const a = i / 6 * Math.PI * 2; g.add(K.lit(.02, .02, .01, eg, Math.cos(a) * .13, y0 + .24 + Math.sin(a) * .13, dz + .025)); }
    [[-.24, .5], [0, .66], [.24, .55]].forEach(([x, h], i) => { const z = .45 + (i === 1 ? .1 : 0); g.add(rot(K.rbox(.14, h, .08, f.stone, 'stone', x, y0 + h / 2, z, .025), 0, (i - 1) * .2, 0)); for (let j = 0; j < 3; j++) g.add(rot(K.lit(.05, .025, .012, eg, x, y0 + h * (.35 + j * .2), z + .046), 0, (i - 1) * .2, 0)); });
    return { top: y0 + vh + .27, eave: y0 + vh, front: dz, iw: vw, spot: [W / 2 - .12, D / 2 - .12], mark: [0, y0 + .64 + .06, .55 + .046], crest: [0, y0 + .74, .55], rod: [-.25, y0 + vh + .27, vz], halo: [0, y0 + vh + .45, vz] };
  },
  d_light({ g, W, D, y0, f }) { // Dawnfire Battery: a round stone bastion with a great bronze cannon on a carriage
    g.add(K.cyl(.72, .78, .4, f.stone, 'stone', 0, y0 + .2, -.05, 14), K.cyl(.75, .75, .05, f.roof, 'roof', 0, y0 + .42, -.05, 14));
    for (let i = 0; i < 12; i++) { const a = i / 12 * Math.PI * 2; if (Math.abs(Math.sin(a / 2)) < .25) continue; g.add(rot(K.box(.14, .12, .1, f.stone, 'stone', Math.sin(a) * .7, y0 + .5, -.05 + Math.cos(a) * .7), 0, a, 0)); }
    const c = grp(0, y0 + .44, .05); c.add(K.rbox(.36, .14, .5, C.woodD, 'wood', 0, .07, -.05, .02)); for (const sx of [-1, 1]) for (const sz of [-1, 1]) c.add(rot(K.cyl(.09, .09, .04, C.woodD, 'wood', sx * .2, .09, sz * .16 - .05, 10), 0, 0, Math.PI / 2), rot(K.cyl(.03, .03, .05, C.iron, 'metal', sx * .2, .09, sz * .16 - .05, 6), 0, 0, Math.PI / 2));
    const br = grp(0, .26, 0); br.rotation.x = -.22; br.add(rot(K.cyl(.1, .14, .9, '#c08a3e', 'metal', 0, 0, .2, 12), Math.PI / 2), rot(K.cyl(.13, .13, .06, '#c08a3e', 'metal', 0, 0, .63, 12), Math.PI / 2), rot(K.ring(.12, .02, f.accent, 'metal', 0, 0, .3, Math.PI * 2, true), 0, 0, 0), rot(K.ring(.135, .02, f.accent, 'metal', 0, 0, -.12, Math.PI * 2, true), 0, 0, 0), K.ball(.12, '#c08a3e', 'metal', 0, 0, -.25, 10, 7), rot(K.disc(.075, '#1a1210', 0, 0, .661), 0, 0, 0));
    br.children[br.children.length - 1].rotation.set(0, 0, 0); c.add(br); g.add(c);
    for (const [x, z] of [[-.5, .4], [.5, .38]]) { g.add(K.cyl(.08, .08, .16, C.wood, 'wood', x, y0 + .52, z - .05, 8), K.ring(.08, .01, C.iron, 'metal', x, y0 + .48, z - .05), K.ring(.08, .01, C.iron, 'metal', x, y0 + .56, z - .05)); }
    [[-.3, -.4], [-.2, -.4], [-.25, -.32], [-.25, -.37]].forEach(([x, z], i) => g.add(K.ball(.05, '#2a2a30', 'metal', x, y0 + .49 + (i === 3 ? .07 : 0), z, 7, 5)));
    return { top: y0 + .9, eave: y0 + .44, front: .73, iw: .8, spot: [W / 2 - .14, D / 2 - .12], mark: [0, y0 + .2, .74], crest: [-.5, y0 + .6, -.35], rod: [.45, y0 + .45, -.4], halo: [0, y0 + 1.1, -.05] };
  },

  // ===== ELVES: pale wood, green leaf domes, slender and curved =====
  e_fire({ g, W, D, y0, f, eg }) { // Sunfire Circle: a ring of slender leaf-tipped pillars round a fire bowl, a small pavilion behind
    const cz = .3; g.add(K.cyl(.38, .42, .08, f.stone, 'stone', 0, y0 + .04, cz, 16), K.cyl(.34, .34, .02, f.accent, 'metal', 0, y0 + .09, cz, 16));
    for (let i = 0; i < 6; i++) { const a = i / 6 * Math.PI * 2, x = Math.sin(a) * .3, z = cz + Math.cos(a) * .3; const p = grp(x, y0 + .08, z); p.rotation.set(Math.cos(a) * -.1, 0, Math.sin(a) * .1); p.add(K.cyl(.018, .026, .8, f.wall, 'wood', 0, .4, 0, 6), rot(K.cone(.05, .14, f.roof, 'leaf', 0, .86, 0, 5), 0, a, 0)); g.add(p); }
    g.add(K.litRing(.31, .012, eg, 0, y0 + .82, cz)); g.add(K.lathe([[0, 0], [.05, .0], [.1, .08], [.12, .14], [.1, .15]], f.accent, 'metal', 0, y0 + .1, cz, 10), K.cyl(.025, .035, .12, f.trim, 'wood', 0, y0 + .08, cz, 6));
    const fl = flame(.55, eg); fl.position.set(0, y0 + .24, cz); g.add(fl);
    const pz = -D / 2 + .3; g.add(K.rbox(.52, .3, .36, f.wall, 'wood', 0, y0 + .15, pz, .05), K.lathe([[.34, 0], [.36, .05], [.26, .17], [.1, .3], [.01, .42]], f.roof, 'roof', 0, y0 + .3, pz, 10)); door(g, .12, .2, f.trim, y0, pz + .18);
    return { top: y0 + .98, eave: y0 + .3, front: pz + .18, iw: .4, spot: [W / 2 - .12, -D / 2 + .12], mark: [0, y0 + .5, pz + .19], crest: [0, y0 + .72, pz], rod: [0, y0 + .72, pz], halo: [0, y0 + 1.05, cz] };
  },
  e_frost({ g, W, D, y0, f, r }) { // Frostwing Aerie: a tall tree with a nest high up and a white bird on it, a lodge at its foot
    const tx = -W / 2 + .42; g.add(K.cyl(.09, .15, 1.2, C.bark, 'wood', tx, y0 + .6, 0, 8)); for (let i = 0; i < 4; i++) { const a = i / 4 * Math.PI * 2 + .4; g.add(rot(K.cone(.06, .3, C.bark, 'wood', tx + Math.sin(a) * .14, y0 + .06, Math.cos(a) * .14, 5), Math.cos(a) * 1.2, 0, -Math.sin(a) * 1.2)); }
    g.add(rot(K.cyl(.025, .035, .42, C.bark, 'wood', tx + .18, y0 + .85, 0, 5), 0, 0, -1.0)); for (const [dx, dy, s] of [[.08, 1.25, .28], [-.12, 1.15, .22], [.34, 1.02, .16]]) g.add(scl(K.ball(s, f.roof, 'leaf', tx + dx, y0 + dy, (r() - .5) * .1), 1, .75, 1));
    const n = grp(tx, y0 + 1.42, 0); n.add(K.lathe([[.06, 0], [.2, .04], [.24, .12], [.2, .14]], '#8a6a3a', 'wood', 0, 0, 0, 12), K.cyl(.18, .18, .02, '#5a4026', 'wood', 0, .11, 0, 12));
    const bird = grp(0, .2, 0); bird.add(scl(K.ball(.07, C.snow, 'cloth', 0, 0, 0), 1, .9, 1.4), K.ball(.045, C.snow, 'cloth', 0, .06, .08), rot(K.cone(.015, .05, C.gold, 'metal', 0, .06, .13, 4), Math.PI / 2), rot(scl(K.cone(.08, .26, C.ice, 'cloth', -.12, .03, -.02, 3), 1, 1, .25), 0, 0, 1.1), rot(scl(K.cone(.08, .26, C.ice, 'cloth', .12, .03, -.02, 3), 1, 1, .25), 0, 0, -1.1)); n.add(bird); g.add(n);
    const lx = .4; g.add(K.rbox(.6, .32, .5, f.wall, 'wood', lx, y0 + .16, 0, .05), K.lathe([[.38, 0], [.4, .05], [.3, .17], [.12, .3], [.01, .42]], f.roof, 'roof', lx, y0 + .32, 0, 10)); door(g, .12, .2, f.trim, y0, .255, lx);
    g.add(K.lit(.06, .09, .02, f.light, lx - .18, y0 + .2, .255), K.lit(.06, .09, .02, f.light, lx + .18, y0 + .2, .255));
    return { top: y0 + 1.75, eave: y0 + .32, front: .26, iw: .5, spot: [W / 2 - .12, D / 2 - .12], mark: [lx, y0 + .45, .2], crest: [lx, y0 + .74, 0], rod: [lx, y0 + .74, 0], halo: [tx, y0 + 1.95, 0] };
  },
  e_storm({ g, W, D, y0, f }) { // Stormbow Lodge: a long lodge with a giant bow standing over its door and a target
    const lz = -.2, ld = D - .6; g.add(K.rbox(.64, .34, ld, f.wall, 'wood', 0, y0 + .17, lz, .05)); gableRoof(g, .64, ld, .3, f.roof, y0 + .34);
    for (const sz of [-1, 1]) g.add(rot(K.cone(.03, .22, f.trim, 'wood', 0, y0 + .66, lz + sz * (ld / 2 + .03), 4), sz * .5, 0, 0));
    for (let i = 0; i < 3; i++) for (const sx of [-1, 1]) g.add(K.lit(.02, .1, .06, f.light, sx * .325, y0 + .2, lz - ld / 2 + .25 + i * (ld - .5) / 2));
    // the giant bow stands on end in front of the lodge, drawn as seen from the side: ")" with its string and an arrow
    const bz = lz + ld / 2 + .12, bow = grp(-.12, y0, bz), R = .55, a = Math.PI * .3;
    bow.add(rot(K.ring(R, .045, C.woodD, 'wood', -R * Math.cos(a) + .02, .66, 0, 2 * a, true), 0, 0, -a), K.ring(.055, .025, f.accent, 'metal', .02 + R * (1 - Math.cos(a)), .66, 0, Math.PI * 2, true));
    bow.add(K.cyl(.007, .007, 2 * R * Math.sin(a), C.cream, 'cloth', 0, .66, 0, 3), rot(K.cyl(.012, .012, .6, C.wood, 'wood', .2, .66, .02, 4), 0, 0, Math.PI / 2), rot(K.cone(.035, .09, C.steel, 'metal', .52, .66, .02, 4), 0, 0, -Math.PI / 2), rot(K.box(.08, .05, .005, f.roof, 'cloth', -.05, .66, .02), 0, 0, 0));
    bow.add(K.cyl(.025, .03, .36, f.trim, 'wood', .0, .18, -.05, 5)); g.add(bow);
    const t = grp(.24, y0, D / 2 - .22); t.add(rot(K.cyl(.12, .12, .04, C.hay, 'cloth', 0, .2, 0, 12), Math.PI / 2), rot(K.cyl(.07, .07, .045, f.roof, 'cloth', 0, .2, .003, 10), Math.PI / 2), K.box(.02, .2, .02, f.trim, 'wood', 0, .08, -.03)); g.add(t);
    return { top: y0 + 1.1, eave: y0 + .34, front: lz + ld / 2, iw: .5, spot: [-W / 2 + .14, D / 2 - .12], mark: [.08, y0 + .66, bz + .04], crest: [0, y0 + .64, lz], rod: [0, y0 + .64, lz - .3], halo: [0, y0 + 1.25, lz] };
  },
  e_earth({ g, W, D, y0, f, r }) { // Heartwood Grove: one huge old tree with wide roots and a broad canopy, ringed by mossy stones
    g.add(K.cyl(.16, .24, .62, C.bark, 'wood', 0, y0 + .31, 0, 9)); for (let i = 0; i < 6; i++) { const a = i / 6 * Math.PI * 2 + .3; g.add(rot(K.cone(.07, .5, C.bark, 'wood', Math.sin(a) * .24, y0 + .08, Math.cos(a) * .2, 5), Math.cos(a) * 1.3, 0, -Math.sin(a) * 1.3)); }
    for (const sx of [-1, 1]) g.add(rot(K.cyl(.05, .08, .4, C.bark, 'wood', sx * .2, y0 + .66, 0, 6), 0, 0, -sx * .7));
    [[0, .98, 0, .42], [-.42, .84, .05, .32], [.44, .86, -.04, .33], [-.15, .9, -.22, .3], [.18, 1.05, .16, .28]].forEach(([x, y, z, s], i) => g.add(scl(K.ball(s, i % 2 ? f.roof : C.leaf2, 'leaf', x, y0 + y, z, 9, 6), 1.15, .72, 1)));
    for (let i = 0; i < 6; i++) { const a = i / 6 * Math.PI * 2; g.add(rot(K.rbox(.08, .16 + r() * .08, .06, f.stone, 'stone', Math.sin(a) * W * .4, y0 + .08, Math.cos(a) * D * .38, .02), 0, a, 0)); }
    g.add(K.lit(.05, .1, .02, '#c8f07a', 0, y0 + .3, .2)); for (let i = 0; i < 3; i++) g.add(K.cone(.04, .08, C.leaf2, 'leaf', -.3 + i * .3, y0 + .04, .32, 4));
    return { top: y0 + 1.25, eave: 0, front: .3, icicles: false, spot: [W / 2 - .12, D / 2 - .1], mark: [0, y0 + .42, .2], crest: [0, y0 + 1.25, 0], rod: [.45, y0 + 1.1, -.04], halo: [0, y0 + 1.4, 0] };
  },
  e_shadow({ g, W, D, y0, f, eg }) { // Nightblade Den: a low hollow log under a leafy bush, crossed blades and a crescent moon
    const lg = grp(-.04, y0 + .16, -.06); lg.rotation.y = .25; lg.add(rot(K.cyl(.16, .17, .62, C.bark, 'wood', 0, 0, 0, 10), 0, 0, Math.PI / 2), rot(K.cyl(.11, .11, .64, f.dark, 'wood', 0, 0, 0, 10), 0, 0, Math.PI / 2), rot(K.ring(.135, .03, C.wood, 'wood', .31, 0, 0, Math.PI * 2, true), 0, Math.PI / 2, 0), rot(K.ring(.135, .03, C.wood, 'wood', -.31, 0, 0, Math.PI * 2, true), 0, Math.PI / 2, 0)); g.add(lg);
    for (const [x, z, s] of [[-.2, -.18, .2], [.12, -.22, .22], [-.02, -.06, .18]]) g.add(scl(K.ball(s, f.roof, 'leaf', x, y0 + .34, z, 8, 5), 1, .7, 1));
    for (const s2 of [-1, 1]) { const b = grp(.2 + s2 * .02, y0, .22); b.rotation.z = s2 * .45; b.add(K.box(.025, .26, .006, C.steel, 'metal', 0, .2, 0), K.box(.08, .015, .02, f.accent, 'metal', 0, .07, 0), K.cyl(.01, .01, .07, f.trim, 'wood', 0, .03, 0, 4)); g.add(b); }
    g.add(K.cyl(.01, .012, .55, f.trim, 'wood', -.28, y0 + .28, .22, 4), rot(K.litRing(.07, .016, eg, -.24, y0 + .55, .22, Math.PI * 1.25, true), 0, 0, -.6));
    return { top: y0 + .62, eave: 0, front: .2, icicles: false, spot: [W / 2 - .12, D / 2 - .12], mark: [-.24, y0 + .55, .24], crest: [-.28, y0 + .56, .22], rod: [.25, y0 + .3, -.2], halo: [-.04, y0 + .7, -.06] };
  },
  e_light({ g, W, D, y0, f, eg }) { // Moonwell: a round glowing pool under four slender arches and a floating crescent moon
    g.add(K.cyl(.62, .66, .1, f.stone, 'stone', 0, y0 + .05, 0, 18), K.ring(.5, .06, f.stone, 'stone', 0, y0 + .14, 0, Math.PI * 2, false, 22), K.disc(.47, '#4f8fb8', 0, y0 + .12, 0, 20), K.disc(.22, '#8fd4ea', 0, y0 + .125, 0, 14));
    for (let i = 0; i < 4; i++) { const a = i / 4 * Math.PI * 2 + Math.PI / 4; const ar = grp(0, y0 + .1, 0); ar.rotation.y = a; ar.add(K.cyl(.025, .035, .7, f.wall, 'wood', .66, .35, 0, 6), rot(K.ring(.33, .022, f.wall, 'wood', .33, .7, 0, Math.PI, true), 0, 0, 0), rot(K.cone(.04, .1, f.roof, 'leaf', .66, .72, 0, 5), 0, 0, 0)); g.add(ar); }
    const mo = dyn(grp(0, y0 + 1.25, 0), 'bob'); mo.add(rot(K.litRing(.2, .045, eg, 0, 0, 0, Math.PI * 1.2, true), 0, 0, -.9 + Math.PI / 2)); g.add(mo);
    for (let i = 0; i < 5; i++) { const a = i / 5 * Math.PI * 2 + .5; g.add(K.cone(.035, .08, C.leaf2, 'leaf', Math.sin(a) * .7, y0 + .04, Math.cos(a) * .7, 4)); }
    return { top: y0 + 1.04, eave: 0, front: .66, icicles: false, spot: [W / 2 - .14, D / 2 - .14], mark: [0, y0 + .82, 0], crest: [0, y0 + 1.04, 0], rod: [-.6, y0 + .1, -.6], halo: [0, y0 + 1.55, 0] };
  },

  // ===== ORCS: hide and rough timber, bone, spikes, iron =====
  o_fire({ g, W, D, y0, f }) { // Doomflinger Pit: a war catapult in a spiked pit, with a goblin in its sling
    g.add(K.ring(.72, .07, C.dirt, 'dirt', 0, y0 + .03, 0, Math.PI * 2, false, 22), K.cyl(.7, .7, .02, '#5a4026', 'dirt', 0, y0 + .005, 0, 18)); for (let i = 0; i < 14; i++) { const a = i / 14 * Math.PI * 2; if (Math.cos(a) > .9) continue; g.add(rot(K.cone(.035, .26, C.bark, 'wood', Math.sin(a) * .76, y0 + .1, Math.cos(a) * .76, 5), Math.cos(a) * .5, 0, -Math.sin(a) * .5)); }
    for (const sx of [-1, 1]) { const x = sx * .26; g.add(K.box(.08, .08, .9, f.trim, 'wood', x, y0 + .04, 0), rot(K.box(.07, .66, .07, f.wall, 'wood', x, y0 + .32, -.16), .45, 0, 0), rot(K.box(.07, .66, .07, f.wall, 'wood', x, y0 + .32, .16), -.45, 0, 0)); }
    g.add(rot(K.cyl(.04, .04, .62, C.iron, 'metal', 0, y0 + .6, 0, 6), 0, 0, Math.PI / 2));
    const arm = grp(0, y0 + .6, 0); arm.rotation.x = -.85; arm.add(K.box(.08, .08, 1.3, f.trim, 'wood', 0, 0, -.2), K.rbox(.24, .22, .22, f.roof, 'roof', 0, -.12, .45, .03), K.box(.26, .03, .24, f.accent, 'metal', 0, -.01, .45));
    const sl = grp(0, .06, -.85); sl.add(K.lathe([[0, 0], [.08, .01], [.12, .07]], '#5a3a22', 'cloth', 0, 0, 0, 8), K.ball(.06, '#6f9a3c', 'cloth', 0, .1, 0, 8, 6), rot(K.cone(.015, .07, '#6f9a3c', 'cloth', -.05, .14, 0, 4), 0, 0, .9), rot(K.cone(.015, .07, '#6f9a3c', 'cloth', .05, .14, 0, 4), 0, 0, -.9), K.lit(.02, .015, .01, '#ffd35a', -.02, .11, .055), K.lit(.02, .015, .01, '#ffd35a', .02, .11, .055)); arm.add(sl); g.add(arm);
    skull(g, .55, y0 + .45, .35); g.add(K.cyl(.015, .015, .4, f.trim, 'wood', .55, y0 + .2, .35, 4));
    return { top: y0 + 1.42, eave: y0 + .6, front: .5, icicles: false, spot: [-W / 2 + .2, D / 2 - .2], mark: [0, y0 + .6, .34], crest: [.55, y0 + .52, .35], rod: [-.55, y0 + .1, -.4], halo: [0, y0 + 1.15, 0] };
  },
  o_frost({ g, W, D, y0, f }) { // Frostfang Kennels: a low log kennel under a hide roof, two den holes, tusk posts and a frost wolf on watch
    const kz = -.12, kw = W - .2, kd = .46, kh = .24;
    g.add(K.rbox(kw, kh, kd, f.wall, 'wood', 0, y0 + kh / 2, kz, .03));
    for (let i = 0; i < 3; i++) g.add(rot(K.cyl(.025, .025, kw + .04, C.bark, 'wood', 0, y0 + .05 + i * .08, kz + kd / 2 + .005, 6), 0, 0, Math.PI / 2));
    g.add(rot(K.box(kw + .1, .03, kd * .62, '#c9b89a', 'cloth', 0, y0 + kh + .08, kz - kd * .2), .38, 0, 0), rot(K.box(kw + .1, .03, kd * .62, '#c9b89a', 'cloth', 0, y0 + kh + .08, kz + kd * .2), -.38, 0, 0));
    for (const sx of [-1, 1]) g.add(rot(K.cyl(.07, .07, .02, f.dark, 'wood', sx * .14, y0 + .09, kz + kd / 2 + .03, 10), Math.PI / 2));
    for (const sx of [-1, 1]) g.add(rot(K.cone(.03, .34, C.bone, 'stone', sx * (kw / 2 + .02), y0 + .2, kz + kd / 2, 6), -.2, 0, sx * .25));
    const wf = grp(.06, y0, D / 2 - .17);
    wf.add(scl(K.ball(.08, '#dfe9ef', 'cloth', 0, .07, 0), 1.6, .8, 1), K.ball(.05, '#dfe9ef', 'cloth', .13, .1, .02), rot(K.cone(.025, .07, '#cfdbe2', 'cloth', .17, .11, .02, 4), 0, 0, -Math.PI / 2),
      rot(K.cone(.015, .04, '#cfdbe2', 'cloth', .12, .15, 0, 4), 0, 0, .2), rot(K.cone(.015, .04, '#cfdbe2', 'cloth', .14, .15, .04, 4), 0, 0, -.2), rot(K.cyl(.015, .025, .12, '#cfdbe2', 'cloth', -.15, .06, 0, 5), 0, 0, 1.2)); g.add(wf);
    g.add(K.ball(.025, C.bone, 'stone', -.28, y0 + .02, D / 2 - .12, 6, 4), rot(K.cyl(.01, .01, .1, C.bone, 'stone', -.24, y0 + .02, D / 2 - .1, 4), 0, .5, Math.PI / 2));
    return { top: y0 + kh + .2, eave: y0 + kh + .02, front: kz + kd / 2, iw: kw, spot: [-W / 2 + .13, D / 2 - .12], mark: [0, y0 + kh - .04, kz + kd / 2 + .04], crest: [0, y0 + kh + .17, kz], rod: [kw / 2 - .05, y0 + kh + .1, kz], halo: [0, y0 + kh + .35, kz] };
  },
  o_storm({ g, W, D, y0, f, r }) { // Wyvern Roost: a tall crag of stacked rock with a perch beam, a nest and a wyvern skull
    const cx = -.38; [[.36, .26, .42, 0], [.28, .2, .4, .42], [.21, .13, .38, .82]].forEach(([rb, rt, h, y], i) => g.add(rot(K.cyl(rt, rb, h, i % 2 ? '#7d776d' : '#8a8378', 'stone', cx + (r() - .5) * .05, y0 + y + h / 2, (r() - .5) * .05, 6), 0, r() * 3, (r() - .5) * .12)));
    for (let i = 0; i < 4; i++) g.add(K.rock(.45, C.rock, cx + Math.sin(i * 1.6) * .32, y0 + .06, Math.cos(i * 1.6) * .3, r));
    g.add(rot(K.box(.62, .05, .06, f.trim, 'wood', cx + .3, y0 + 1.06, 0), 0, 0, .12), K.box(.05, .12, .05, f.trim, 'wood', cx + .58, y0 + 1.12, 0), K.lathe([[.04, 0], [.16, .03], [.19, .09]], '#8a6a3a', 'wood', cx, y0 + 1.2, 0, 10));
    const sk = grp(cx + .58, y0 + 1.2, 0); sk.add(scl(K.ball(.07, C.bone, 'stone', 0, 0, 0), 1, .8, 1.4), rot(K.cone(.04, .14, C.bone, 'stone', 0, -.01, .12, 5), Math.PI / 2), rot(K.cone(.015, .12, C.bone, 'stone', -.04, .06, -.06, 4), -.8, 0, .3), rot(K.cone(.015, .12, C.bone, 'stone', .04, .06, -.06, 4), -.8, 0, -.3)); g.add(sk);
    const hx = .35; g.add(K.cyl(.26, .28, .3, f.wall, 'cloth', hx, y0 + .15, 0, 8), K.cone(.36, .34, f.roof, 'roof', hx, y0 + .47, 0, 8), K.box(.12, .18, .03, f.dark, 'wood', hx, y0 + .09, .27));
    spikes(g, 6, .3, y0 + .33, C.bone, hx, 0, .14);
        return { top: y0 + 1.3, eave: y0 + .3, front: .28, iw: .4, spot: [W / 2 - .12, D / 2 - .12], mark: [hx, y0 + .3, .29], crest: [hx, y0 + .64, 0], rod: [cx + .14, y0 + .82, .1], halo: [cx, y0 + 1.5, 0] };
  },
  o_earth({ g, W, D, y0, f, r }) { // Grunt Warrens: earthen mounds with a tusk-framed tunnel, a war drum and stakes
    g.add(scl(K.dome(.42, '#8b6a46', 'dirt', 0, y0, .15, 10), 1, .95, 1.05), scl(K.dome(.32, '#7a5c3c', 'dirt', .05, y0, -.45, 9), 1.05, .85, 1)); for (let i = 0; i < 4; i++) g.add(K.rock(.2, C.rock, (r() - .5) * .5, y0 + .1 + r() * .2, .15 + (r() - .5) * .5, r));
    g.add(scl(K.dome(.15, f.dark, 'stone', 0, y0, .53, 8), 1, 1.2, .4));
    for (const sx of [-1, 1]) g.add(rot(K.cone(.04, .36, C.bone, 'stone', sx * .17, y0 + .2, .55, 5), .2, 0, -sx * .4));
    g.add(rot(K.cone(.22, .2, f.roof, 'cloth', 0, y0 + .47, .15, 6), 0, .2, 0), K.cyl(.012, .012, .32, f.trim, 'wood', 0, y0 + .62, .15, 4)); spikes(g, 5, .38, y0 + .2, f.trim, 0, .15, .18);
    const dr = grp(-.28, y0, .62); dr.add(K.cyl(.09, .09, .14, f.wall, 'cloth', 0, .07, 0, 10), K.cyl(.092, .092, .015, '#e0c9a0', 'cloth', 0, .145, 0, 10), rot(K.cyl(.008, .008, .14, C.woodD, 'wood', .04, .19, 0, 3), 0, 0, .6)); g.add(dr);
    return { top: y0 + .82, eave: y0 + .3, front: .55, iw: .3, spot: [W / 2 - .14, D / 2 - .14], mark: [0, y0 + .34, .58], crest: [0, y0 + .78, .15], rod: [.05, y0 + .25, -.45], halo: [0, y0 + .95, .15] };
  },
  o_shadow({ g, W, D, y0, f }) { // Headhunter Camp: a lookout hut on four tall stilts, skull poles and a small tent
    const pz = -.2, ph = .9; for (const sx of [-1, 1]) for (const sz of [-1, 1]) g.add(rot(K.cyl(.025, .03, ph + .05, f.trim, 'wood', sx * .2, y0 + ph / 2, pz + sz * .2, 5), sz * .06, 0, -sx * .06));
    for (const sx of [-1, 1]) g.add(rot(K.box(.02, .02, .5, C.woodD, 'wood', sx * .2, y0 + .45, pz), .6, 0, 0));
    g.add(K.box(.5, .05, .5, f.wall, 'wood', 0, y0 + ph, pz), K.box(.46, .18, .03, f.wall, 'wood', 0, y0 + ph + .11, pz + .23), K.cone(.4, .34, f.roof, 'roof', 0, y0 + ph + .38, pz, 4)); g.children[g.children.length - 1].rotation.y = Math.PI / 4;
    for (let i = 0; i < 5; i++) g.add(K.box(.02, .7, .02, C.woodD, 'wood', .26, y0 + .45 - i * .14, pz + .2 + .02));
    for (const [x, z] of [[-.28, .6], [.28, .55]]) { g.add(K.cyl(.012, .014, .5, f.trim, 'wood', x, y0 + .25, z, 4)); skull(g, x, y0 + .54, z, .9); }
    g.add(rot(K.cone(.2, .3, '#7a5c3c', 'cloth', 0, y0 + .15, .5, 4), 0, Math.PI / 4, 0), K.box(.08, .14, .02, f.dark, 'wood', 0, y0 + .07, .65));
    return { top: y0 + ph + .55, eave: y0 + ph + .2, front: pz + .25, iw: .4, spot: [-W / 2 + .14, .2], mark: [0, y0 + ph + .12, pz + .25], crest: [0, y0 + ph + .55, pz], rod: [0, y0 + ph + .55, pz], halo: [0, y0 + ph + .72, pz] };
  },
  o_light({ g, W, D, y0, f }) { // Ironhide Stockade: a square fort of iron-plated walls with spikes all along the top
    const fw = W - .2, fd = D - .2, wh = .42, t = .08;
    for (const sz of [-1, 1]) g.add(K.rbox(fw, wh, t, C.iron, 'metal', 0, y0 + wh / 2, sz * (fd / 2 - t / 2), .015)); for (const sx of [-1, 1]) g.add(K.rbox(t, wh, fd, C.iron, 'metal', sx * (fw / 2 - t / 2), y0 + wh / 2, 0, .015));
    for (let i = 0; i < 6; i++) for (const sz of [-1, 1]) g.add(K.box(.02, wh, .085, f.trim, 'wood', -fw / 2 + .1 + i * (fw - .2) / 5, y0 + wh / 2, sz * (fd / 2 - .04)));
    const n = Math.round(fw / .11); for (let i = 0; i < n; i++) for (const sz of [-1, 1]) g.add(K.cone(.028, .14, C.steel, 'metal', -fw / 2 + .05 + i * (fw - .1) / (n - 1), y0 + wh + .07, sz * (fd / 2 - .04), 4));
    for (let i = 0; i < 4; i++) for (const sx of [-1, 1]) g.add(K.cone(.028, .14, C.steel, 'metal', sx * (fw / 2 - .04), y0 + wh + .07, -fd / 2 + .15 + i * (fd - .3) / 3, 4));
    for (const sx of [-1, 1]) for (const sz of [-1, 1]) { g.add(K.cyl(.09, .1, wh + .14, f.wall, 'wood', sx * fw / 2, y0 + (wh + .14) / 2, sz * fd / 2, 8)); spikes(g, 5, .09, y0 + wh + .14, C.steel, sx * fw / 2, sz * fd / 2, .12); }
    g.add(K.box(.26, .3, .03, f.trim, 'wood', 0, y0 + .15, fd / 2 + .005), K.box(.3, .04, .035, C.iron, 'metal', 0, y0 + .2, fd / 2 + .01), K.box(.3, .04, .035, C.iron, 'metal', 0, y0 + .08, fd / 2 + .01));
    g.add(K.rbox(.4, .3, .3, f.wall, 'wood', -.15, y0 + .15, -.02, .03), K.cone(.3, .22, f.roof, 'roof', -.15, y0 + .41, -.02, 4)); g.children[g.children.length - 1].rotation.y = Math.PI / 4;
    return { top: y0 + wh + .22, eave: y0 + wh, front: fd / 2, iw: fw, spot: [.45, .05], mark: [0, y0 + .32, fd / 2 + .02], crest: [-.15, y0 + .52, -.02], rod: [.45, y0 + .42, -.1], halo: [-.15, y0 + .75, -.02] };
  },

  // ===== UNDEAD: dark stone, purple roofs, bone, pale and sickly light =====
  u_fire({ g, W, D, y0, f, eg }) { // Cinder Crypt: a columned mausoleum with burning urns on pillars either side
    const mz = -.2, md = D - .7, mh = .44; g.add(K.rbox(.6, mh, md, f.wall, 'stone', 0, y0 + mh / 2, mz, .02), K.box(.68, .05, md + .1, f.trim, 'stone', 0, y0 + mh + .025, mz));
    gableRoof(g, .66, md + .08, .22, f.roof, y0 + mh + .05);
    const pz = mz + md / 2 + .1; for (let i = 0; i < 4; i++) g.add(K.cyl(.03, .035, mh, f.stone, 'stone', -.24 + i * .16, y0 + mh / 2, pz, 8)); g.add(K.box(.62, .05, .22, f.trim, 'stone', 0, y0 + mh + .025, pz - .05));
    g.add(K.gable(.66, .18, .08, f.wall, 'stone', 0, y0 + mh + .05, pz)); g.add(K.box(.18, .28, .02, f.dark, 'stone', 0, y0 + .14, mz + md / 2 + .005));
    for (let i = 0; i < 3; i++) g.add(rot(K.lit(.012, .14, .01, '#ff7a3a', -.24 + i * .2, y0 + .2, mz + md / 2 + .008), 0, 0, (i - 1) * .4));
    for (const sx of [-1, 1]) { const x = sx * .32, z = D / 2 - .18; g.add(K.rbox(.12, .3, .12, f.stone, 'stone', x, y0 + .15, z, .02), K.lathe([[.0, 0], [.04, 0], [.07, .05], [.06, .1], [.07, .12]], f.trim, 'stone', x, y0 + .3, z, 8)); const fl = flame(.32, eg); fl.position.set(x, y0 + .41, z); g.add(fl); }
    return { top: y0 + mh + .29, eave: y0 + mh, front: pz, iw: .6, spot: [-W / 2 + .14, D / 2 - .3], mark: [0, y0 + mh + .12, pz + .045], crest: [0, y0 + mh + .27, mz], rod: [0, y0 + mh + .27, mz - .2], halo: [0, y0 + mh + .5, mz] };
  },
  u_frost({ g, W, D, y0, f, eg, r }) { // Bone Chill Obelisk: a tall obelisk on stepped stone, ringed with bones and frost
    g.add(K.rbox(.6, .1, .6, f.stone, 'stone', 0, y0 + .05, 0, .02), K.rbox(.44, .1, .44, f.stone, 'stone', 0, y0 + .15, 0, .02));
    g.add(rot(K.cyl(.09, .15, 1.15, f.wall, 'stone', 0, y0 + .77, 0, 4), 0, Math.PI / 4, 0), rot(K.cone(.09, .2, f.roof, 'roof', 0, y0 + 1.44, 0, 4), 0, Math.PI / 4, 0));
    for (let i = 0; i < 5; i++) g.add(K.lit(.05, .03, .01, eg, 0, y0 + .4 + i * .19, .11 - i * .011)); g.add(K.gem(.05, eg, 0, y0 + 1.62, 0));
    for (let i = 0; i < 6; i++) { const a = i / 6 * Math.PI * 2 + r(); g.add(rot(K.cyl(.012, .012, .2, C.bone, 'stone', Math.sin(a) * .24, y0 + .22, Math.cos(a) * .24, 4), Math.PI / 2, a, 0)); } skull(g, .18, y0 + .25, .18, .8); skull(g, -.2, y0 + .25, .16, .7);
    return { top: y0 + 1.62, eave: y0 + .2, front: .22, icicles: false, spot: [W / 2 - .12, -D / 2 + .12], mark: [0, y0 + .3, .23], crest: [0, y0 + 1.54, 0], rod: [-.25, y0 + .2, -.25], halo: [0, y0 + 1.75, 0] };
  },
  u_storm({ g, W, D, y0, f, eg, r }) { // Barrow of Wights: a long grassy burial mound with a stone doorway and standing stones on top
    g.add(scl(K.dome(.5, '#6f8a4a', 'leaf', 0, y0, -.05, 12), 1.55, .78, .62));
    g.add(K.box(.07, .32, .08, f.stone, 'stone', -.13, y0 + .16, .3), K.box(.07, .32, .08, f.stone, 'stone', .13, y0 + .16, .3), K.box(.38, .08, .1, f.stone, 'stone', 0, y0 + .36, .3), K.box(.18, .28, .02, f.dark, 'stone', 0, y0 + .14, .28), K.haze(.08, eg, 0, y0 + .16, .3));
    [[-.55, .18], [-.2, .3], [.2, .28], [.55, .16]].forEach(([x, h], i) => g.add(rot(K.rbox(.08, h, .06, f.stone, 'stone', x, y0 + .25 + h / 2, -.05 + (r() - .5) * .1, .02), 0, r(), (i % 2 ? 1 : -1) * .1)));
    for (let i = 0; i < 3; i++) { const o = dyn(grp(-.4 + i * .4, y0 + .7, -.1), 'bob'); o.add(K.orb(.03, eg, 0, 0, 0)); g.add(o); }
    return { top: y0 + .7, eave: y0 + .4, front: .34, iw: .3, spot: [W / 2 - .14, D / 2 - .12], mark: [0, y0 + .36, .36], crest: [-.2, y0 + .6, -.05], rod: [.55, y0 + .45, -.05], halo: [0, y0 + .9, -.1] };
  },
  u_earth({ g, W, D, y0, f, r }) { // Boneyard: a catapult built from bones, a ribcage frame and a long bone arm, by a pile of skulls
    for (const sx of [-1, 1]) g.add(K.box(.07, .06, 1.2, C.bone, 'stone', sx * .3, y0 + .03, 0));
    for (let i = 0; i < 5; i++) { const z = -.4 + i * .2, rr = .34 - Math.abs(i - 2) * .04; g.add(scl(K.ring(rr, .045, C.bone, 'stone', 0, y0 + .04, z, Math.PI, true), 1, 1.15, 1)); } g.add(K.box(.07, .07, 1.0, C.bone, 'stone', 0, y0 + .42, 0)); skull(g, 0, y0 + .46, .58, 1.8, C.bone);
    g.add(rot(K.cyl(.03, .03, .64, C.iron, 'metal', 0, y0 + .36, .1, 6), 0, 0, Math.PI / 2)); for (const sx of [-1, 1]) g.add(K.box(.3, .2, .02, f.roof, 'cloth', sx * .38, y0 + .2, -.3));
    const arm = grp(0, y0 + .38, .1); arm.rotation.set(-.35, 0, .8); arm.add(K.cyl(.035, .045, 1.1, C.bone, 'stone', 0, .45, 0, 6), K.ball(.06, C.bone, 'stone', 0, -.08, 0, 7, 5), K.ball(.06, C.bone, 'stone', 0, 1.0, 0, 7, 5));
    const cup = grp(0, 1.05, 0); for (let i = 0; i < 5; i++) { const a = i / 5 * Math.PI * 2; cup.add(rot(K.cone(.02, .16, C.bone, 'stone', Math.sin(a) * .08, .06, Math.cos(a) * .08, 4), Math.cos(a) * .5, 0, -Math.sin(a) * .5)); } skull(cup, 0, .07, 0, 1.1); arm.add(cup); g.add(arm);
    for (let i = 0; i < 6; i++) skull(g, .5 + (r() - .5) * .3, y0 + .05 + (i > 3 ? .08 : 0), .55 + (r() - .5) * .25, .9);
    g.add(K.rbox(.3, .14, .24, f.wall, 'stone', -.5, y0 + .07, .55, .02), K.lit(.05, .05, .01, '#b9f0c8', -.5, y0 + .1, .675));
    return { top: y0 + 1.3, eave: y0 + .38, front: .6, icicles: false, spot: [-W / 2 + .2, -D / 2 + .2], mark: [0, y0 + .36, .5], crest: [-.5, y0 + .14, .55], rod: [.5, y0 + .2, -.5], halo: [0, y0 + 1.4, -.5] };
  },
  u_shadow({ g, W, D, y0, f, eg }) { // Wraithspire: the tallest building, a twisted spire of dark stone with floating rings
    g.add(K.cyl(.55, .62, .14, f.stone, 'stone', 0, y0 + .07, 0, 8), K.cyl(.42, .48, .12, f.wall, 'stone', 0, y0 + .2, 0, 8));
    let y = y0 + .26; for (let i = 0; i < 9; i++) { const s = .5 - i * .045, h = .22; g.add(rot(K.rbox(s, h, s, i % 2 ? f.wall : f.trim, 'stone', 0, y + h / 2, 0, .02), 0, i * .22, 0)); if (i % 3 === 1) for (let j = 0; j < 4; j++) { const a = i * .22 + j * Math.PI / 2; g.add(K.lit(.03, .08, .03, eg, Math.sin(a) * s * .51, y + h / 2, Math.cos(a) * s * .51)); } y += h; }
    g.add(rot(K.cone(.1, .4, f.roof, 'roof', 0, y + .2, 0, 4), 0, 9 * .22, 0)); const top = y + .42;
    for (let i = 0; i < 2; i++) { const rg = dyn(grp(0, y0 + .9 + i * .7, 0), 'spin'); rg.add(rot(K.litRing(.42 - i * .1, .012, eg, 0, 0, 0), .2 * (i ? 1 : -1), 0, .1)); g.add(rg); }
    for (let i = 0; i < 4; i++) { const a = i / 4 * Math.PI * 2 + Math.PI / 4; g.add(rot(K.cone(.05, .36, f.trim, 'stone', Math.sin(a) * .5, y0 + .3, Math.cos(a) * .5, 4), Math.cos(a) * .3, 0, -Math.sin(a) * .3)); }
    return { top, eave: y0 + .26, front: .5, icicles: false, spot: [.62, .62], mark: [0, y0 + .2, .45], crest: [0, top, 0], rod: [-.55, y0 + .26, .55], halo: [0, top + .2, 0] };
  },
  u_light({ g, W, D, y0, f, eg, r }) { // Pale Sanctum: a ruined chapel of broken pointed arches round a glowing altar
    for (const sx of [-1, 1]) for (let i = 0; i < 4; i++) { const z = -D / 2 + .25 + i * (D - .5) / 3, h = .45 + ((i + (sx > 0 ? 1 : 0)) % 3) * .22 + r() * .08; g.add(K.rbox(.08, h, .08, f.wall, 'stone', sx * .3, y0 + h / 2, z, .02)); if (h > .7 && i < 3) g.add(rot(K.ring(.15, .03, f.wall, 'stone', sx * .3, y0 + h - .02, z + .15, Math.PI * .5, true), 0, Math.PI / 2, sx > 0 ? 0 : 0)); }
    g.add(K.rbox(.68, .38, .08, f.wall, 'stone', 0, y0 + .19, -D / 2 + .12, .02), K.gable(.68, .3, .08, f.wall, 'stone', 0, y0 + .38, -D / 2 + .12), K.lit(.1, .14, .02, eg, 0, y0 + .4, -D / 2 + .165));
    for (let i = 0; i < 5; i++) g.add(K.rock(.18, f.stone, (r() - .5) * .6, y0 + .03, (r() - .5) * (D - .4), r));
    g.add(K.rbox(.26, .14, .16, f.stone, 'stone', 0, y0 + .07, .1, .02), K.box(.3, .02, .2, '#d8d2e0', 'cloth', 0, y0 + .15, .1));
    const o = dyn(grp(0, y0 + .4, .1), 'bob'); o.add(K.orb(.06, eg, 0, 0, 0)); g.add(o, K.haze(.14, eg, 0, y0 + .4, .1));
    return { top: y0 + 1.0, eave: y0 + .38, front: D / 2 - .2, icicles: false, spot: [-W / 2 + .14, D / 2 - .12], mark: [0, y0 + .1, .185], crest: [0, y0 + .68, -D / 2 + .12], rod: [.3, y0 + 1.0, D / 2 - .25], halo: [0, y0 + .7, .1] };
  },

  // ===== DEMONS: black obsidian, blood-red, horns, lava light =====
  de_fire({ g, W, D, y0, f }) { // Brimstone Altar: a stepped altar with two great horns and a basin of lava
    g.add(K.rbox(.6, .12, .5, f.stone, 'stone', 0, y0 + .06, 0, .02), K.rbox(.46, .22, .36, f.wall, 'stone', 0, y0 + .23, 0, .02), K.box(.5, .03, .4, f.roof, 'stone', 0, y0 + .35, 0));
    g.add(K.cyl(.13, .1, .06, f.trim, 'stone', 0, y0 + .39, .02, 10), K.disc(.11, '#ff6a2a', 0, y0 + .425, .02, 12), K.haze(.1, '#ff8a3a', 0, y0 + .45, .02));
    for (const sx of [-1, 1]) { const h = grp(sx * .2, y0 + .3, -.12); [[.07, .18, 0], [.055, .18, .3], [.04, .18, .65], [.025, .16, 1.0]].forEach(([rr, len, bend], i) => { h.add(rot(K.cyl(rr * .8, rr, len, i < 2 ? '#3a2226' : C.bone, 'stone', sx * i * .05, .09 + i * .15, -i * i * .015, 6), -bend * .3, 0, -sx * bend * .5)); }); g.add(h); }
    for (const sx of [-1, 1]) g.add(K.lit(.02, .12, .01, '#ff5a2a', sx * .14, y0 + .22, .185));
    for (let i = 0; i < 4; i++) g.add(K.ring(.02, .006, C.iron, 'metal', .3, y0 + .3 - i * .035, .2, Math.PI * 2, true));
    return { top: y0 + .95, eave: y0 + .35, front: .2, icicles: false, spot: [W / 2 - .12, D / 2 - .1], mark: [0, y0 + .3, .19], crest: [0, y0 + .5, -.12], rod: [-.3, y0 + .12, .22], halo: [0, y0 + .72, .02] };
  },
  de_frost({ g, W, D, y0, f, eg, r }) { // Rimefiend Gallery: a colonnade of jagged black-ice pillars with lintel slabs
    g.add(K.rbox(.6, .08, D - .15, f.stone, 'stone', 0, y0 + .04, 0, .02));
    for (const sx of [-1, 1]) for (let i = 0; i < 4; i++) { const z = -D / 2 + .25 + i * (D - .5) / 3, h = .6 + (i % 2) * .14; g.add(rot(K.cyl(.025, .07, h, f.wall, 'stone', sx * .22, y0 + .08 + h / 2, z, 5), 0, r(), sx * -.05), rot(K.cone(.04, .2, C.ice, 'metal', sx * .22, y0 + .08 + h + .08, z, 4), 0, 0, sx * .15)); }
    for (let i = 0; i < 3; i++) { const z = -D / 2 + .25 + (i + .5) * (D - .5) / 3; g.add(rot(K.box(.56, .05, .1, f.trim, 'stone', 0, y0 + .66, z), 0, 0, (i - 1) * .06)); }
    for (let i = 0; i < 5; i++) g.add(rot(K.cone(.03, .2 + r() * .1, '#8fd4ea', 'metal', (r() - .5) * .2, y0 + .16, -D / 2 + .3 + i * (D - .6) / 4, 4), 0, 0, (r() - .5) * .6));
    g.add(K.lit(.04, .3, .04, eg, 0, y0 + .3, -D / 2 + .18), K.haze(.1, eg, 0, y0 + .4, 0));
    return { top: y0 + .98, eave: y0 + .66, front: D / 2 - .1, iw: .5, spot: [W / 2 - .12, D / 2 - .12], mark: [0, y0 + .7, D / 2 - .19], crest: [0, y0 + .7, 0], rod: [0, y0 + .7, -D / 2 + .3], halo: [0, y0 + 1.1, 0] };
  },
  de_storm({ g, W, D, y0, f, eg }) { // Tempest Throne: a great horned throne on a three-step dais under a storm orb
    [[1.5, .12], [1.2, .12], [.9, .12]].forEach(([s, h], i) => g.add(K.rbox(s, h, s * .9, i % 2 ? f.wall : f.stone, 'stone', 0, y0 + h / 2 + i * h, -.05 + i * -.04, .02)));
    for (let i = 0; i < 3; i++) g.add(K.box(.5 - i * .1, .02, .04, f.roof, 'cloth', 0, y0 + .12 * (i + 1) - .01, .62 - i * .18));
    const t = grp(0, y0 + .36, -.18); t.add(K.rbox(.5, .18, .4, f.trim, 'stone', 0, .09, 0, .02), K.box(.42, .04, .34, f.roof, 'cloth', 0, .2, .02));
    t.add(K.rbox(.56, 1.0, .12, f.wall, 'stone', 0, .6, -.18, .03), K.gable(.56, .25, .12, f.wall, 'stone', 0, 1.1, -.18), K.lit(.04, .6, .01, eg, 0, .6, -.115));
    for (const sx of [-1, 1]) { t.add(K.rbox(.1, .2, .4, f.trim, 'stone', sx * .3, .28, .0, .02), K.ball(.06, f.accent, 'metal', sx * .3, .4, .18, 7, 5)); t.add(rot(K.cone(.05, .5, C.bone, 'stone', sx * .3, 1.2, -.18, 5), 0, 0, -sx * .45)); }
    g.add(t);
    const o = dyn(grp(0, y0 + 2.0, -.25), 'spinBob'); o.add(K.orb(.12, eg, 0, 0, 0), rot(K.litRing(.2, .01, eg, 0, 0, 0), .5, 0, 0), rot(K.litRing(.24, .01, eg, 0, 0, 0), -.4, .8, 0)); g.add(o, K.haze(.13, eg, 0, y0 + 2.0, -.25));
    return { top: y0 + 1.75, eave: y0 + .36, front: .7, icicles: false, spot: [.62, .62], mark: [0, y0 + .3, .5], crest: [0, y0 + 1.7, -.36], rod: [-.62, y0 + .12, .6], halo: [0, y0 + 2.0, -.25] };
  },
  de_earth({ g, W, D, y0, f }) { // Gargoyle Perch: a tall square pillar with a winged gargoyle crouched on top
    g.add(K.rbox(.4, .14, .4, f.stone, 'stone', 0, y0 + .07, 0, .02), K.rbox(.26, .8, .26, f.wall, 'stone', 0, y0 + .54, 0, .02), K.rbox(.36, .08, .36, f.trim, 'stone', 0, y0 + .98, 0, .02));
    for (let i = 0; i < 3; i++) g.add(K.lit(.04, .03, .01, '#ff5a2a', 0, y0 + .35 + i * .18, .132));
    const gg = grp(0, y0 + 1.02, 0); gg.add(scl(K.ball(.11, '#6e6874', 'stone', 0, .1, 0), 1, 1.1, .9), K.ball(.07, '#6e6874', 'stone', 0, .2, .09), rot(K.cone(.015, .08, C.bone, 'stone', -.04, .27, .08, 4), -.3, 0, .3), rot(K.cone(.015, .08, C.bone, 'stone', .04, .27, .08, 4), -.3, 0, -.3), K.lit(.02, .012, .01, '#ff5a2a', -.025, .21, .155), K.lit(.02, .012, .01, '#ff5a2a', .025, .21, .155));
    for (const sx of [-1, 1]) { const w = new THREE.Shape(); w.moveTo(0, 0); w.lineTo(.32, .3); w.lineTo(.26, .14); w.lineTo(.3, .08); w.lineTo(.2, .02); w.lineTo(.18, -.06); w.closePath(); const wm = part(new THREE.ExtrudeGeometry(w, { depth: .015, bevelEnabled: false }), pt('#57515e', 'stone'), sx * .07, .1, -.06); wm.rotation.y = sx > 0 ? -.4 : Math.PI + .4; gg.add(wm); }
    for (const sx of [-1, 1]) gg.add(K.ball(.04, '#6e6874', 'stone', sx * .07, .02, .08, 6, 4)); g.add(gg);
    return { top: y0 + 1.4, eave: y0 + .98, front: .14, icicles: false, spot: [W / 2 - .13, D / 2 - .13], mark: [0, y0 + .2, .205], crest: [-.15, y0 + 1.02, -.15], rod: [.15, y0 + 1.02, -.15], halo: [0, y0 + 1.55, 0] };
  },
  de_shadow({ g, W, D, y0, f, eg }) { // Imp Warren: a scorched mound riddled with glowing burrows, ringed by horns, with an imp perched on top
    g.add(scl(K.dome(.38, f.wall, 'stone', 0, y0, -.04, 10), 1, .8, 1), scl(K.dome(.2, f.trim, 'stone', .12, y0 + .22, -.04, 8), 1, .7, 1));
    [[-.18, .1, .2], [.2, .08, .18], [0, .16, .3], [-.05, .26, .08]].forEach(([x, y, z]) => g.add(K.ball(.055, f.dark, 'stone', x, y0 + y, z - .04, 7, 5), K.orb(.03, eg, x, y0 + y, z - .01)));
    for (let i = 0; i < 7; i++) { const a = i / 7 * Math.PI * 2; g.add(rot(K.cone(.025, .16, C.bone, 'stone', Math.sin(a) * .4, y0 + .06, Math.cos(a) * .36 - .04, 5), Math.cos(a) * .5, 0, -Math.sin(a) * .5)); }
    const imp = grp(.02, y0 + .32, -.06);
    imp.add(K.ball(.045, '#a12f3b', 'cloth', 0, .04, 0), K.ball(.032, '#a12f3b', 'cloth', 0, .1, .01), rot(K.cone(.01, .04, C.bone, 'stone', -.02, .14, 0, 4), 0, 0, .3), rot(K.cone(.01, .04, C.bone, 'stone', .02, .14, 0, 4), 0, 0, -.3),
      K.lit(.012, .008, .005, '#ffd35a', -.012, .105, .04), K.lit(.012, .008, .005, '#ffd35a', .012, .105, .04));
    for (const sx of [-1, 1]) imp.add(rot(scl(K.cone(.05, .1, '#5a1a22', 'cloth', sx * .06, .06, -.02, 3), 1, 1, .25), 0, 0, sx * 1.2));
    g.add(imp, K.haze(.12, eg, 0, y0 + .2, .12));
    return { top: y0 + .5, eave: y0 + .25, front: .3, icicles: false, spot: [W / 2 - .12, D / 2 - .1], mark: [0, y0 + .12, .33], crest: [-.2, y0 + .3, -.2], rod: [.25, y0 + .2, -.25], halo: [0, y0 + .68, -.04] };
  },
  de_light({ g, W, D, y0, f }) { // Fallen Bastion: a black wall with gold trim and a gate, two great stone wings and a broken halo behind
    const fw = W - .3, wh = .5; g.add(K.rbox(fw, wh, .3, f.wall, 'stone', 0, y0 + wh / 2, .1, .02), K.box(fw + .04, .04, .34, f.accent, 'metal', 0, y0 + wh, .1)); crenels(g, fw, .3, y0 + wh + .02, f.wall, 'stone', .08);
    for (const sx of [-1, 1]) g.add(K.rbox(.22, wh + .2, .36, f.trim, 'stone', sx * fw / 2, y0 + (wh + .2) / 2, .1, .02), K.cone(.18, .3, f.roof, 'roof', sx * fw / 2, y0 + wh + .35, .1, 4));
    door(g, .2, .32, f.dark, y0, .255); g.add(K.lit(.14, .02, .01, f.accent, 0, y0 + .36, .26));
    for (const sx of [-1, 1]) { const wg = grp(sx * .12, y0 + .45, -.15); wg.rotation.set(-.2, sx * .25, 0); for (let i = 0; i < 5; i++) { const fe = K.rbox(.12, .5 - i * .05, .04, '#3a3036', 'stone', sx * (.06 + i * .11), .25 + i * .1 - i * i * .012, 0, .02); fe.rotation.z = -sx * (.3 + i * .22); wg.add(fe); } g.add(wg); }
    g.add(rot(K.ring(.2, .022, f.accent, 'metal', 0, y0 + 1.15, -.2, Math.PI * 1.65, true), .1, 0, .6));
    return { top: y0 + 1.37, eave: y0 + wh, front: .255, iw: fw, spot: [W / 2 - .13, D / 2 - .12], mark: [0, y0 + .42, .26], crest: [-fw / 2, y0 + wh + .5, .1], rod: [fw / 2, y0 + wh + .5, .1], halo: [0, y0 + 1.15, -.2] };
  },
  // ===== BEASTKIN: hide, rough timber, horn and dry grass =====
  b_fire({ g, W, D, y0, f, eg, r }) { // Cinderfox Burrow: a grassy bank with three glowing dens
    g.add(scl(K.dome(.42, '#8f8a44', 'leaf', -.28, y0, -.04, 10), 1.3, .75, .9), scl(K.dome(.34, f.roof, 'leaf', .42, y0, -.02, 10), 1.2, .8, 1));
    [[-.5, .11, .26, .11], [-.08, .1, .3, .1], [.44, .12, .28, .12]].forEach(([x, y, z, s]) => g.add(rot(K.ring(s, .03, f.trim, 'wood', x, y0 + y, z, Math.PI * 2, true), 0, 0, 0), rot(K.cyl(s, s, .03, f.dark, 'wood', x, y0 + y, z - .01, 10), Math.PI / 2), K.haze(.09, eg, x, y0 + y, z + .02), K.lit(.03, .02, .01, eg, x - .03, y0 + y + .02, z + .02), K.lit(.03, .02, .01, eg, x + .03, y0 + y + .02, z + .02)));
    for (let i = 0; i < 7; i++) g.add(rot(K.cone(.02, .16, C.hay, 'cloth', -.7 + i * .23, y0 + .36 + Math.sin(i * 2) * .06, -.12, 4), (r() - .5) * .5, 0, (r() - .5) * .6));
    return { top: y0 + .55, eave: y0 + .3, front: .3, icicles: false, spot: [W / 2 - .12, D / 2 - .1], mark: [.2, y0 + .06, .36], crest: [-.28, y0 + .34, -.04], rod: [.42, y0 + .28, -.05], halo: [0, y0 + .7, 0] };
  },
  b_frost({ g, W, D, y0, f, eg }) { // Rimehorn Pasture: a stockade round a long hide barn under a pair of great horns
    g.add(K.rbox(1.1, .5, .75, f.wall, 'wood', 0, y0 + .25, -.3, .03)); gableRoof(g, 1.2, .85, .4, f.trim, y0 + .5, 'thatch'); g.children[g.children.length - 1].position.z = -.3; door(g, .4, .44, f.dark, y0, .085);
    for (const sx of [-1, 1]) { g.add(rot(K.cone(.09, .7, C.bone, 'stone', sx * .5, y0 + .95, .05, 7), .1, 0, sx * -.9), rot(K.cone(.06, .4, C.bone, 'stone', sx * .84, y0 + 1.26, .05, 6), .1, 0, sx * -.1)); for (let i = 0; i < 4; i++) g.add(rot(K.cyl(.03, .035, .42, f.trim, 'wood', sx * .8, y0 + .21, -.7 + i * .45, 6), 0, 0, sx * .05)); for (const y of [.14, .3]) g.add(K.box(.035, .05, 1.42, C.wood, 'wood', sx * .8, y0 + y, 0)); }
    for (const x of [-.55, .55]) { g.add(K.box(.5, .05, .035, C.wood, 'wood', x, y0 + .3, .68), K.box(.5, .05, .035, C.wood, 'wood', x, y0 + .14, .68)); }
    g.add(K.rbox(.5, .16, .22, C.woodD, 'wood', .3, y0 + .08, .38, .02), K.box(.42, .02, .15, C.ice, 'metal', .3, y0 + .165, .38), K.haze(.12, eg, .3, y0 + .22, .38), scl(K.dome(.2, C.hay, 'cloth', -.45, y0, .4, 8), 1.1, .9, 1));
    return { top: y0 + 1.3, eave: y0 + .5, front: .1, iw: 1.1, spot: [W / 2 - .12, D / 2 - .1], mark: [0, y0 + .52, .1], crest: [0, y0 + .92, -.3], rod: [-.5, y0 + .7, -.3], halo: [0, y0 + 1.45, -.2] };
  },
  b_storm({ g, W, D, y0, f, eg }) { // Stormcrow Rookery: a crooked dead tree hung with nests
    g.add(rot(K.cyl(.06, .13, .9, C.bark, 'wood', -.1, y0 + .45, 0, 7), 0, 0, .08), rot(K.cyl(.035, .06, .6, C.bark, 'wood', .18, y0 + .85, 0, 6), 0, 0, -.9), rot(K.cyl(.035, .06, .55, C.bark, 'wood', -.36, y0 + .95, .02, 6), 0, 0, .85), rot(K.cone(.05, .5, C.bark, 'wood', -.14, y0 + 1.1, 0, 6), 0, 0, .1));
    [[.44, 1.05, 0], [-.6, 1.12, .02], [-.12, .72, .14]].forEach(([x, y, z]) => { g.add(K.lathe([[0, 0], [.1, .02], [.15, .1], [.12, .1], [0, .05]], C.hay, 'cloth', x, y0 + y, z)); g.add(K.ball(.055, '#2c2838', 'cloth', x, y0 + y + .15, z, 7, 5), rot(K.cone(.018, .07, f.accent, 'stone', x, y0 + y + .15, z + .07, 4), Math.PI / 2), K.lit(.014, .014, .01, eg, x - .02, y0 + y + .17, z + .05), K.lit(.014, .014, .01, eg, x + .02, y0 + y + .17, z + .05)); });
    g.add(K.rock(.3, f.stone, .35, y0 + .06, .1, () => .5), K.rock(.22, f.stone, -.45, y0 + .05, .12, () => .4), K.haze(.12, eg, -.12, y0 + 1.2, 0));
    return { top: y0 + 1.4, eave: y0 + .8, front: .2, icicles: false, spot: [W / 2 - .12, D / 2 - .1], mark: [0, y0 + .2, .14], crest: [.1, y0 + .9, -.1], rod: [-.16, y0 + 1.3, 0], halo: [0, y0 + 1.6, 0] };
  },
  b_earth({ g, W, D, y0, f, r }) { // Burrowback Sett: a big earth mound with a timbered tunnel mouth and claw-dug spoil
    g.add(scl(K.dome(.78, '#8a6b45', 'dirt', 0, y0, -.12, 12), 1, .68, .92), scl(K.dome(.5, f.roof, 'leaf', -.12, y0 + .32, -.22, 10), 1, .5, .9));
    const m = grp(.08, y0, .5); m.add(K.box(.52, .44, .04, f.dark, 'wood', 0, .22, 0)); for (const sx of [-1, 1]) m.add(K.cyl(.05, .06, .5, C.bark, 'wood', sx * .28, .25, .03, 7)); m.add(rot(K.cyl(.055, .055, .72, C.bark, 'wood', 0, .5, .03, 7), 0, 0, Math.PI / 2), K.ball(.07, C.bone, 'stone', 0, .58, .05, 7, 5)); g.add(m);
    for (let i = 0; i < 5; i++) g.add(K.rock(.16 + r() * .12, C.rock, -.6 + r() * .4, y0 + .05, .45 + r() * .2, r)); for (let i = 0; i < 4; i++) g.add(rot(K.box(.03, .01, .24, '#5b4326', 'dirt', .5 + i * .06, y0 + .01, .58), 0, .15));
    return { top: y0 + .72, eave: y0 + .4, front: .55, icicles: false, spot: [W / 2 - .15, D / 2 - .12], mark: [.08, y0 + .5, .56], crest: [0, y0 + .55, -.15], rod: [-.4, y0 + .4, -.3], halo: [0, y0 + .9, -.1] };
  },
  b_shadow({ g, W, D, y0, f, eg }) { // Duskpanther Thicket: thorny scrub round a hollow with eyes in the dark
    [[-.55, .3, -.1], [-.1, .36, -.16], [.4, .32, -.12], [.66, .22, .05]].forEach(([x, s, z], i) => g.add(scl(K.ball(s, i % 2 ? '#3f4a2c' : '#4f5a34', 'leaf', x, y0 + s * .7, z, 9, 7), 1, .95, .8)));
    for (let i = 0; i < 9; i++) g.add(rot(K.cone(.02, .28, '#2c2430', 'wood', -.7 + i * .17, y0 + .5 + (i % 3) * .05, -.05, 4), .4, 0, (i % 2 ? -1 : 1) * .5));
    g.add(scl(K.ball(.2, '#17131c', 'cloth', .12, y0 + .18, .14, 9, 7), 1.2, 1, .6)); for (const [x, y] of [[.05, .22], [.19, .17]]) g.add(K.orb(.022, eg, x, y0 + y, .27), K.orb(.022, eg, x + .06, y0 + y, .27)); g.add(K.haze(.12, eg, .13, y0 + .2, .28));
    return { top: y0 + .75, eave: y0 + .4, front: .3, icicles: false, spot: [W / 2 - .12, D / 2 - .1], mark: [-.4, y0 + .2, .22], crest: [-.1, y0 + .6, -.16], rod: [.4, y0 + .5, -.12], halo: [0, y0 + .9, 0] };
  },
  b_light({ g, W, D, y0, f, eg, r }) { // Sunmane Rock: a lion-headed crag with a mane of sun rays
    g.add(K.rock(.8, '#b99a62', 0, y0 + .2, -.35, r), K.rock(.62, '#a68850', .02, y0 + .14, .3, r));
    const h = grp(0, y0 + .82, -.2); for (let i = 0; i < 12; i++) { const a = i / 12 * Math.PI * 2; h.add(rot(K.cone(.06, .26, i % 2 ? '#e0a83c' : C.gold, i % 2 ? 'cloth' : 'metal', Math.sin(a) * .27, Math.cos(a) * .27, 0, 4), 0, 0, -a)); }
    h.add(K.ball(.21, '#c9a868', 'stone', 0, 0, .04, 10, 8), scl(K.ball(.1, '#d8bb80', 'stone', 0, -.07, .2, 8, 6), 1.1, .8, .8), K.ball(.03, '#4a3420', 'stone', 0, -.03, .28, 6, 4)); for (const sx of [-1, 1]) h.add(K.lit(.045, .025, .01, eg, sx * .08, .05, .235), K.ball(.05, '#c9a868', 'stone', sx * .16, .17, .03, 6, 5)); g.add(h, K.haze(.16, eg, 0, y0 + .82, .1));
    return { top: y0 + 1.2, eave: y0 + .5, front: .4, icicles: false, spot: [W / 2 - .12, D / 2 - .12], mark: [0, y0 + .2, .62], crest: [0, y0 + 1.1, -.3], rod: [.2, y0 + .5, -.6], halo: [0, y0 + 1.4, -.2] };
  },
  // ===== AUTOMATA: riveted steel, brass gears and teal lamps =====
  a_fire({ g, W, D, y0, f, eg }) { // Furnace Works: a foundry with a glowing maw between two smokestacks
    g.add(K.rbox(1.5, .7, 1.1, f.wall, 'metal', 0, y0 + .35, -.18, .03), K.rbox(1.3, .16, .95, f.trim, 'metal', 0, y0 + .78, -.18, .02)); for (const sx of [-1, 1]) { g.add(K.cyl(.14, .18, 1.0, f.trim, 'metal', sx * .55, y0 + 1.1, -.45, 10), K.ring(.15, .025, f.accent, 'metal', sx * .55, y0 + 1.5, -.45, Math.PI * 2), K.litCyl(.11, .11, .02, eg, sx * .55, y0 + 1.61, -.45, 10)); for (let i = 0; i < 4; i++) g.add(K.ball(.022, f.accent, 'metal', sx * .7, y0 + .12 + i * .16, .38, 5, 4)); }
    g.add(rot(K.cyl(.32, .32, .08, f.trim, 'metal', 0, y0 + .36, .4, 14), Math.PI / 2), rot(K.litCyl(.24, .24, .03, '#ff7a2a', 0, y0 + .36, .45, 14), Math.PI / 2), K.haze(.3, eg, 0, y0 + .36, .5)); for (let i = -2; i <= 2; i++) g.add(K.box(.025, .5, .03, f.dark, 'metal', i * .1, y0 + .36, .48)); g.add(K.box(.7, .06, .3, C.iron, 'metal', 0, y0 + .03, .6));
    return { top: y0 + 1.62, eave: y0 + .7, front: .42, iw: 1.4, spot: [W / 2 - .14, D / 2 - .12], mark: [.55, y0 + .5, .38], crest: [0, y0 + .86, -.2], rod: [.4, y0 + .86, 0], halo: [0, y0 + 1.8, -.3] };
  },
  a_frost({ g, W, D, y0, f, eg }) { // Coldsteel Press: a stamping press over a frosted plate
    g.add(K.rbox(1.0, .16, .6, f.trim, 'metal', 0, y0 + .08, 0, .02)); for (const sx of [-1, 1]) g.add(K.rbox(.12, .8, .3, f.wall, 'metal', sx * .4, y0 + .56, 0, .02), K.ball(.03, f.accent, 'metal', sx * .4, y0 + .86, .16, 6, 4)); g.add(K.rbox(.96, .2, .4, f.wall, 'metal', 0, y0 + 1.0, 0, .03), K.cyl(.07, .07, .3, f.accent, 'metal', 0, y0 + .8, 0, 9), K.rbox(.5, .16, .34, f.trim, 'metal', 0, y0 + .6, 0, .02), K.box(.5, .05, .34, C.ice, 'metal', 0, y0 + .19, 0), K.haze(.16, eg, 0, y0 + .3, .05), K.lit(.3, .02, .01, eg, 0, y0 + .53, .175));
    const w = grp(.55, y0 + 1.0, 0); w.add(rot(K.ring(.12, .02, f.accent, 'metal', 0, 0, 0, Math.PI * 2, true), 0, Math.PI / 2, 0)); g.add(w);
    return { top: y0 + 1.12, eave: y0 + .9, front: .2, iw: .9, spot: [W / 2 - .12, D / 2 - .1], mark: [0, y0 + 1.0, .21], crest: [0, y0 + 1.1, 0], rod: [-.4, y0 + 1.1, 0], halo: [0, y0 + 1.3, 0] };
  },
  a_storm({ g, W, D, y0, f, eg }) { // Sparkwright Shop: a riveted workshop with a ringed coil and drones on the roof
    g.add(K.rbox(1.2, .5, .56, f.wall, 'metal', 0, y0 + .25, -.02, .03)); gableRoof(g, 1.26, .62, .24, f.roof, y0 + .5, 'metal'); door(g, .22, .34, f.dark, y0, .27, -.3); g.add(K.lit(.26, .16, .01, f.light, .2, y0 + .28, .265), K.cyl(.05, .07, .5, f.accent, 'metal', .3, y0 + .92, 0, 8)); for (let i = 0; i < 3; i++) g.add(K.ring(.12 - i * .02, .02, f.accent, 'metal', .3, y0 + .84 + i * .11, 0, Math.PI * 2)); g.add(K.orb(.07, eg, .3, y0 + 1.22, 0), K.haze(.15, eg, .3, y0 + 1.22, 0));
    const d = dyn(grp(-.3, y0 + 1.05, .05), 'bob'); d.add(K.ball(.07, f.wall, 'metal', 0, 0, 0, 8, 6), K.lit(.03, .03, .01, eg, 0, 0, .07)); for (const sx of [-1, 1]) d.add(K.box(.13, .012, .05, f.accent, 'metal', sx * .1, .05, 0)); g.add(d);
    return { top: y0 + 1.3, eave: y0 + .5, front: .27, iw: 1.1, spot: [W / 2 - .12, D / 2 - .1], mark: [-.02, y0 + .4, .27], crest: [-.3, y0 + .76, -.05], rod: [.5, y0 + .7, 0], halo: [0, y0 + 1.45, 0] };
  },
  a_earth({ g, W, D, y0, f, r }) { // Cobble Mill: a crusher drum turning over a chute of rubble
    for (const sx of [-1, 1]) g.add(K.rbox(.1, .6, .5, f.trim, 'metal', sx * .42, y0 + .3, -.06, .02)); g.add(rot(K.cyl(.26, .26, .72, f.wall, 'metal', 0, y0 + .56, -.06, 14), 0, 0, Math.PI / 2)); for (const x of [-.25, 0, .25]) g.add(rot(K.ring(.27, .022, f.accent, 'metal', x, y0 + .56, -.06, Math.PI * 2, true), 0, Math.PI / 2, 0));
    const gear = grp(.52, y0 + .56, -.06); gear.add(rot(K.cyl(.2, .2, .05, f.accent, 'metal', 0, 0, 0, 12), 0, 0, Math.PI / 2)); for (let i = 0; i < 8; i++) { const a = i / 8 * Math.PI * 2; gear.add(rot(K.box(.05, .07, .06, f.accent, 'metal', 0, Math.cos(a) * .22, Math.sin(a) * .22), a, 0, 0)); } g.add(gear);
    g.add(rot(K.box(.6, .03, .34, f.trim, 'metal', 0, y0 + .2, .2), .5)); for (let i = 0; i < 7; i++) g.add(K.rock(.12 + r() * .1, C.rock, -.25 + r() * .5, y0 + .07 + r() * .05, .24 + r() * .12, r));
    return { top: y0 + .86, eave: y0 + .6, front: .3, icicles: false, spot: [W / 2 - .12, D / 2 - .1], mark: [0, y0 + .56, .21], crest: [0, y0 + .82, -.06], rod: [-.42, y0 + .6, -.06], halo: [0, y0 + 1.05, 0] };
  },
  a_shadow({ g, W, D, y0, f, eg }) { // Mirrorworks: a dark hall behind a row of tall standing mirrors
    g.add(K.rbox(1.4, .46, .36, f.trim, 'metal', 0, y0 + .23, -.18, .03), K.rbox(1.48, .07, .44, f.roof, 'metal', 0, y0 + .49, -.18, .02)); [[-.5, .62, .25], [0, .8, 0], [.5, .62, -.25]].forEach(([x, h, a]) => { const m = grp(x, y0, .16); m.rotation.y = a; m.add(K.rbox(.36, h, .05, f.accent, 'metal', 0, h / 2, 0, .02), K.box(.28, h - .1, .02, '#cfe4ee', 'metal', 0, h / 2, .025), rot(K.lit(.03, h * .6, .005, '#ffffff', -.05, h / 2, .038), 0, 0, -.35), K.ball(.035, f.accent, 'metal', 0, h + .02, 0, 6, 4)); g.add(m); }); g.add(K.haze(.2, eg, 0, y0 + .45, .2));
    return { top: y0 + .86, eave: y0 + .49, front: .2, iw: 1.3, spot: [W / 2 - .12, D / 2 - .08], mark: [-.25, y0 + .1, .2], crest: [0, y0 + .55, -.2], rod: [.55, y0 + .52, -.2], halo: [0, y0 + 1.05, 0] };
  },
  a_light({ g, W, D, y0, f, eg }) { // Beacon Relay: a lattice mast with a shining lamp and a dish
    g.add(K.cyl(.26, .3, .1, f.trim, 'metal', 0, y0 + .05, 0, 10)); for (const [x, z] of [[-1, -1], [1, -1], [-1, 1], [1, 1]]) g.add(rot(K.cyl(.02, .025, .9, f.wall, 'metal', x * .11, y0 + .52, z * .11, 5), z * -.1, 0, x * .1)); for (let i = 0; i < 3; i++) g.add(K.box(.3 - i * .06, .025, .3 - i * .06, f.accent, 'metal', 0, y0 + .28 + i * .24, 0)); g.add(K.cyl(.12, .1, .05, f.accent, 'metal', 0, y0 + .98, 0, 10), K.orb(.09, eg, 0, y0 + 1.1, 0), K.haze(.2, eg, 0, y0 + 1.1, 0), rot(K.cone(.12, .08, f.wall, 'metal', .15, y0 + .7, .12, 10), -1.9, .8, 0));
    return { top: y0 + 1.22, eave: y0 + .9, front: .2, icicles: false, spot: [W / 2 - .12, D / 2 - .1], mark: [0, y0 + .05, .3], crest: [0, y0 + 1.0, 0], rod: [-.15, y0 + .6, -.15], halo: [0, y0 + 1.4, 0] };
  },
};

// a building whose id has no model of its own (a new building, say) still gets a fitting one: the closest model of its kind
const FALLBACK = { spawner: 'h_earth', aura: 'd_storm' };

// The boxes the 36 models were made for, before buildings had shapes (across x deep; the 3x3 ones were made at 2x2 and drawn at 1.5).
// A Classic model, and a Warband one that hasn't been rebuilt yet, is fitted onto its building's shape from these.
const OLD_BOX = { h_fire: [1, 2], h_frost: [3, 3], h_storm: [1, 1], h_earth: [1, 2], h_shadow: [1, 1], h_light: [1, 2], d_fire: [2, 1], d_frost: [2, 1], d_storm: [1, 1], d_earth: [3, 3],
  d_shadow: [1, 2], d_light: [2, 2], e_fire: [1, 2], e_frost: [2, 1], e_storm: [1, 2], e_earth: [2, 1], e_shadow: [1, 1], e_light: [3, 3], o_fire: [3, 3], o_frost: [1, 1], o_storm: [2, 1], o_earth: [1, 2],
  o_shadow: [1, 2], o_light: [2, 1], u_fire: [1, 2], u_frost: [1, 1], u_storm: [2, 1], u_earth: [2, 2], u_shadow: [3, 3], u_light: [1, 2], de_fire: [1, 1], de_frost: [1, 2], de_storm: [3, 3], de_earth: [1, 1],
  de_shadow: [1, 1], de_light: [2, 1],
  // Beastkin and Automata (2026-12-22): made after the shapes, drawn on one part of them, with a yard on the rest
  b_fire: [2, 1], b_frost: [2, 2], b_storm: [2, 1], b_earth: [2, 2], b_shadow: [2, 1], b_light: [1, 2], a_fire: [2, 2], a_frost: [2, 1], a_storm: [2, 1], a_earth: [2, 1], a_shadow: [2, 1], a_light: [1, 1] };
const modelId = def => { const id = def.base || def.id; return OLD_BOX[id] ? id : FALLBACK[def.kind] || 'h_earth'; };
const oldBox = id => OLD_BOX[id].map(n => Math.min(n, 2)); // the size it was made at

// ---------- building a model ----------
const cache = new Map();
// def: the building; o: { team (0 yours, 1 the enemy, or none), lv (level), rot (quarter turns clockwise as placed, 0-3),
// f, e (faction and element, when an event has changed them), path ('A' or 'B', the upgrade path picked in battle) }.
// Returns a new Group each call (a clone of a cached model); its origin is the middle of the box around the turned shape.
export function buildingModel(def, o = {}) {
  const id = def.base || def.id, f = o.f || def.faction, e = o.e || def.element, lv = Math.max(0, Math.min(o.lv || 0, 12));
  const path = o.path === 'A' || o.path === 'B' ? o.path : '';
  // Warband art: the building's Blender model (assets/buildings/v2/, made by tools/blender/v2/buildings) in place of
  // the drawn-in-code one; until it has loaded, the plinth shows and the model drops in when it arrives
  let wb = artSet() === 'warband' && !o.classic; const WM = wb ? loadNow(bUrl(id)) : null, wmeta = wb ? metaNow(id) : null;
  if (WM === null) wb = false; // its file failed: the drawn-in-code building
  const here = !!WM && wmeta !== undefined; // both the model and its meta (which says what shape it was made for) are in
  const colors = teamColors(), key = [id, f, e, shapeKey(def), o.team == null ? '-' : o.team, lv, path, colors[0].main, colors[1].main, wb ? 'wb' + (here ? 1 : 0) : ''].join('|');
  let src = cache.get(key);
  if (!src) { src = make(def, id, f, e, o.team, lv, path, wb ? { M: here ? WM : null, meta: wmeta } : null); src.traverse(x => { if (x.geometry) x.geometry.userData.keep = 1; if (x.material) [].concat(x.material).forEach(m => { m.userData.keep = 1; }); }); cache.set(key, src); }
  const root = src.clone(), g = root.children[0]; root.userData.id = def.id;
  g.rotation.y = -((+o.rot || 0) & 3) * Math.PI / 2; // everything on the plinth turns with it
  const sh = root.getObjectByName('shadow'); if (sh) sh.raycast = NO_RAY;
  if (wb && !here) { const hold = root.getObjectByName('wbBody'); if (hold) Promise.all([loadStatic(bUrl(id)), loadMeta(id)]).then(([M, m]) => { if (M) { place(hold, seat(def, id, m), true); hold.add(staticGroup(M, o.team, e)); } }); }
  if (!o.noGuard && def.unit && artSet() === 'warband') guard(g, def, plan(def).gate, o.team);
  return root;
}
const shapeKey = def => def.shape ? def.shape.join('/') : (def.w || 1) + 'x' + (def.h || 1);
// where things go on a shape's plinth, in the model's own unturned space: gate is the leftmost tile of the front row (the unit at
// the door, the level studs, the path's standard), backL and backR the ends of the back row (the pennants)
function plan(def) {
  const cells = shapeTiles(def), w = Math.max(...cells.map(c => c[0])) + 1, h = Math.max(...cells.map(c => c[1])) + 1, ox = (w - 1) / 2, oz = (h - 1) / 2;
  const row = y => cells.filter(c => c[1] === y).map(c => c[0]), at = (x, y) => [x - ox, y - oz];
  return { cells, w, h, ox, oz, at, gate: at(Math.min(...row(h - 1)), h - 1), backL: at(Math.min(...row(0)), 0), backR: at(Math.max(...row(0)), 0),
    bars: (inset, t) => edgeBars(cells, inset, t).map(b => ({ x: b.x - ox, z: b.z - oz, w: b.w, d: b.d })) };
}
// How a model made for the old box bw x bh sits on the shape: { x, z, sx, sy, sz }. Where a block of tiles as big as its box is part
// of the shape it stands there whole; else it goes on the run of tiles that needs the least shrinking, in both cases the one nearest
// the middle, and a run along the front rather than one going back. The side that has room shrinks up to a third less than the other, and so does the height, so it stays a building.
function fit(P, bw, bh) {
  const has = hasTile(P.cells); let best = null;
  for (let b = bh; b > 0; b--) for (let a = bw; a > 0; a--) for (let y = 0; y <= P.h - b; y += .5) for (let x = 0; x <= P.w - a; x += .5) {
    let ok = true; for (let cy = Math.floor(y); cy < y + b && ok; cy++) for (let cx = Math.floor(x); cx < x + a && ok; cx++) ok = has(cx, cy);
    if (!ok) continue;
    const s = Math.min(a / bw, b / bh), px = x + (a - 1) / 2 - P.ox, pz = y + (b - 1) / 2 - P.oz, d = Math.hypot(px, pz);
    if (!best || s > best.s + 1e-6 || (s > best.s - 1e-6 && (a * b > best.n || (a * b === best.n && (d < best.d - 1e-6 || (d < best.d + 1e-6 && a > best.a)))))) best = { s, n: a * b, d, x: px, z: pz, a, b };
  }
  const s = best.s, k = 1.45;
  return { x: best.x, z: best.z, sx: Math.min(best.a / bw, s * k), sz: Math.min(best.b / bh, s * k), sy: Math.min(1, s * k) };
}
// a Warband model made for this very shape stands as it is; any other is fitted
function seat(def, id, meta) {
  if (meta && meta.shape && meta.shape === shapeKey(def)) return { x: 0, z: 0, sx: 1, sy: 1, sz: 1 };
  return fit(plan(def), ...oldBox(modelId(def)));
}
// put a model's group on its seat; onTop: its origin is the plinth's top, not the ground
function place(o, q, onTop) { o.position.set(q.x, onTop ? .165 : .165 * (1 - q.sy), q.z); o.scale.set(q.sx, q.sy, q.sz); return o; }

// ---------- the guard: the building's own unit standing at its door (Warband art only) ----------
// Evan (2026-12-18): "Buildings should look more distinct from each other and should look like the unit they
// produce". With the Warband art set (docs/art-sets.md) a spawner shows one of its units, the same Warband model the
// battles draw, standing at the front left corner of the plinth facing out. The model is loaded once per unit (its
// light copy) and drawn in its standing pose as a plain mesh: every vertex follows one bone, and the model is made in
// that pose, so no skeleton is needed. It arrives a moment after the building; with Classic art, or if it fails, the
// building is as it was. tools/export-buildings.html leaves it out (noGuard): the Godot port places its own.
function artSet() {
  try { if (typeof window === 'undefined') return 'classic'; if (window.GameArt) return window.GameArt.set; return localStorage.getItem('tow.art') === 'classic' ? 'classic' : 'warband'; } catch (e) { return 'warband'; }
}
// a Warband model drawn still: every vertex follows one bone and the model is made in its standing pose, so its
// geometry is used as it is, without a skeleton. Returns a Promise of { parts: [{ geometry, kind, map }], h, nodes }
// (nodes: the world position of each named node at rest, e.g. a tower's torch_L), or null if it fails.
const statics = new Map();
function loadStatic(url) {
  if (statics.has(url)) return statics.get(url);
  const p = new Promise(ok => new GLTFLoader().load(url, gl => {
    const parts = [], box = new THREE.Box3(), nodes = {};
    gl.scene.updateMatrixWorld(true);
    gl.scene.traverse(x => {
      if (x.name && !x.isMesh) nodes[x.name] = x.getWorldPosition(new THREE.Vector3());
      if (!x.isMesh) return;
      const geo = x.geometry.clone(); geo.applyMatrix4(x.matrixWorld);
      for (const k of ['skinIndex', 'skinWeight']) if (geo.getAttribute(k)) geo.deleteAttribute(k);
      geo.userData.keep = 1; geo.computeBoundingBox(); box.union(geo.boundingBox);
      const nm = (x.material && x.material.name) || '', map = x.material && x.material.map;
      parts.push({ geometry: geo, kind: /Team/.test(nm) ? 'team' : /Glow/.test(nm) ? 'glow' : 'body', map });
    });
    ok(parts.length ? { parts, h: Math.max(.5, box.max.y - Math.min(0, box.min.y)), nodes } : null);
  }, undefined, () => ok(null)));
  statics.set(url, p); return p;
}
const done = new Map(); // url -> the loaded model, once it is there (for building synchronously)
function loadNow(url) { if (!done.has(url)) { done.set(url, undefined); loadStatic(url).then(M => done.set(url, M || null)); } return done.get(url); }
const unitUrl = slug => new URL('../assets/units/v2/lod/' + slug + '.glb', import.meta.url).href;
const bUrl = id => new URL('../assets/buildings/v2/lod/' + id + '.glb', import.meta.url).href;
const metas = new Map(), metaP = new Map(); // id -> its meta json (null when it has none), and the promise of it
function loadMeta(id) {
  if (!metaP.has(id)) metaP.set(id, fetch(new URL('../assets/buildings/v2/meta/' + id + '.json', import.meta.url)).then(r => r.ok ? r.json() : null).catch(() => null).then(m => { metas.set(id, m); return m; }));
  return metaP.get(id);
}
function metaNow(id) { loadMeta(id); return metas.get(id); }
// for a still picture of a building: null when its model is here, else a promise that settles when it is
export function modelPending(def) {
  if (artSet() !== 'warband') return null;
  const id = def.base || def.id, want = [[loadNow(bUrl(id)), () => loadStatic(bUrl(id))], [metaNow(id), () => loadMeta(id)]];
  const left = want.filter(w => w[0] === undefined); return left.length ? Promise.all(left.map(w => w[1]())) : null;
}
const GUARD_H = .85; // world units, most of a tile
function guardModel(slug) { return loadStatic(unitUrl(slug)); }
const guardMats = new Map();
function guardMat(kind, map, team, elem) {
  const key = kind + '|' + (map && map.uuid) + '|' + team + '|' + elem;
  let m = guardMats.get(key);
  if (!m) {
    if (map) map.colorSpace = THREE.SRGBColorSpace;
    if (kind === 'glow') m = new THREE.MeshBasicMaterial({ map, color: new THREE.Color(EGLOW[elem] || '#ffffff') });
    else {
      const T = teamColors()[team || 0] || teamColors()[0];
      // the painted texture carries its own light (as on the lane): a little lighting, mostly the paint
      m = new THREE.MeshLambertMaterial({ map, color: kind === 'team' ? new THREE.Color(T.main).multiplyScalar(.45) : new THREE.Color(.45, .45, .45), emissive: kind === 'team' ? new THREE.Color(T.main).multiplyScalar(.6) : new THREE.Color(.62, .62, .62), emissiveMap: map });
    }
    m.userData.keep = 1; guardMats.set(key, m);
  }
  return m;
}
function staticGroup(M, team, elem, s = 1) {
  const g = grp();
  for (const P of M.parts) { const mesh = new THREE.Mesh(P.geometry, guardMat(P.kind, P.map, team, elem)); mesh.scale.setScalar(s); g.add(mesh); }
  return g;
}
function guard(g, def, gate, team) {
  const slug = String(def.unit.name).toLowerCase().trim().replace(/\s+/g, '_');
  const holder = grp(gate[0] - .25, .165, gate[1] + .28); holder.name = 'guard'; holder.rotation.y = .35; g.add(holder);
  guardModel(slug).then(M => {
    if (!M) return;
    const s = GUARD_H / M.h;
    for (const P of M.parts) { const mesh = new THREE.Mesh(P.geometry, guardMat(P.kind, P.map, team, def.element)); mesh.scale.setScalar(s); mesh.castShadow = true; holder.add(mesh); }
  });
}
// the upgrade path picked in battle (Evan, 2026-12-19): a small standard at the middle of the gate tile's left edge,
// a gold spearhead for path A and a round gold shield for path B (placeholders until the building art pass)
function pathMark(g, P, path) {
  if (path !== 'A' && path !== 'B') return;
  const x = P.gate[0] - .39, z = P.gate[1];
  g.add(K.cyl(.014, .018, .42, C.woodD, 'wood', x, .14 + .21, z, 5));
  if (path === 'A') g.add(K.cone(.06, .16, C.gold, 'metal', x, .14 + .5, z, 4), K.box(.14, .02, .02, C.gold, 'metal', x, .14 + .42, z));
  else g.add(rot(K.cyl(.09, .09, .025, C.gold, 'metal', x, .14 + .44, z + .02, 12), Math.PI / 2), rot(K.cyl(.05, .05, .03, '#8a5a1a', 'metal', x, .14 + .44, z + .03, 10), Math.PI / 2));
}
// the Classic model by itself, at the size it was made (one of its old boxes, on the plinth's top): { g, s }, where s is what the
// building's drawing reports for the element, level and label pieces
function classicBody(id, F, e, g = grp()) {
  const [bw, bh] = oldBox(id), W = bw * .9, D = bh * .9, y0 = .165, big = bw * bh >= 4;
  const s = B[id]({ g, W, D, y0, f: FPAL[F] || FPAL.Humans, F, e, ec: ECOL[e] || '#fff', eg: EGLOW[e] || '#fff', r: seeded(hashStr(id)), big });
  element(g, e, W, D, y0, s, big);
  return { g, s, W, D };
}
// for godot/battle_ui/tools/record_buildings.mjs: the Classic building on the plain plinth it was made with (the first two parts),
// unmerged and at the size it was made. S: how much bigger than that its old box was (1.5 for the 3x3 ones).
export function classicModel(def) {
  const id = modelId(def), g = grp(), [bw, bh] = oldBox(id), W = bw * .9, D = bh * .9;
  g.add(K.rbox(W, .14, D, C.plinth, 'stone', 0, .07, 0, .04), K.rbox(W - .1, .03, D - .1, C.paving, 'stone', 0, .15, 0, .012));
  const { s } = classicBody(id, def.faction, def.element, g); return { g, s, S: OLD_BOX[id][0] === 3 ? 1.5 : 1 };
}
function make(def, id, F, e, team, lv, path, wb) {
  const P = plan(def), root = grp(), g = grp(), y0 = .165; root.add(g);
  // plinth: a stone slab with paving on top, edged in the team colour, following the shape's outline
  const slab = (inset, h, y, hex, k) => tileRects(P.cells, inset).forEach(([x0, z0, x1, z1]) => g.add(K.box(x1 - x0, h, z1 - z0, hex, k, (x0 + x1) / 2 - P.ox, y, (z0 + z1) / 2 - P.oz)));
  slab(.05, .14, .07, C.plinth, 'stone'); slab(.1, .03, .15, C.paving, 'stone');
  if (team != null) slab(.025, .05, .025, (teamColors()[team] || teamColors()[0]).main, 'cloth');
  const q = wb ? seat(def, id, wb.meta) : fit(P, ...oldBox(modelId(def))), up = y => y0 + (y - y0) * q.sy;
  let s, body = null;
  if (wb) {
    // the Warband model carries its own element glow; its meta gives the top and the highest point for the level crown
    const m = wb.meta, top = m && m.top ? m.top : 1.2, c = m && m.crest ? m.crest : [0, top, 0];
    s = { top: up(y0 + top), crest: [q.x + c[0] * q.sx, up(y0 + c[1]), q.z + c[2] * q.sz] };
    body = place(grp(), q, true); body.name = 'wbBody';
    if (wb.M) body.add(staticGroup(wb.M, team, e));
  } else {
    const b = classicBody(modelId(def), F, e), c = b.s.crest || [0, b.s.top, 0]; g.add(place(b.g, q));
    s = { top: up(b.s.top), crest: [q.x + c[0] * q.sx, up(c[1]), q.z + c[2] * q.sz] };
    yards(g, P, q, b.W, b.D, F, y0, seeded(hashStr(id + 'yard')));
  }
  levels(g, P, lv, team, e, s);
  pathMark(g, P, path);
  bake(g);
  if (body) g.add(body);
  const sh = shadow(P.cells.map(c => P.at(c[0], c[1]))); if (sh) g.add(sh);
  root.name = id; root.userData.top = s.top; return root;
}
// ---------- the yards: what stands on the tiles a Classic model leaves empty ----------
// q: the model's seat, W and D its size before it. Each piece is drawn for a clear square of .8 and shrinks to the room there is.
function yards(g, P, q, W, D, F, y0, r) {
  const x0 = q.x - W * q.sx / 2, x1 = q.x + W * q.sx / 2, z0 = q.z - D * q.sz / 2, z1 = q.z + D * q.sz / 2, piece = YARD[F] || YARD.Humans; let n = 0;
  for (const c of P.cells) {
    const [x, z] = P.at(c[0], c[1]), a0 = x - .4, a1 = x + .4, b0 = z - .4, b1 = z + .4;
    let free = [a0, b0, a1, b1];
    if (x0 < a1 && x1 > a0 && z0 < b1 && z1 > b0) // the model stands on part of this tile: the biggest strip beside it
      free = [[a0, b0, x0, b1], [x1, b0, a1, b1], [a0, b0, a1, z0], [a0, z1, a1, b1]].sort((a, b) => Math.min(b[2] - b[0], b[3] - b[1]) - Math.min(a[2] - a[0], a[3] - a[1]))[0];
    const s = Math.min(1, Math.min(free[2] - free[0], free[3] - free[1]) / .8); if (s < .42) continue;
    const p = grp((free[0] + free[2]) / 2, y0, (free[1] + free[3]) / 2); p.scale.setScalar(s); piece(p, n++, FPAL[F] || FPAL.Humans, r); g.add(p);
  }
}
// p: the piece's group, n: the how manieth on this building (the two kinds of piece take turns), f: the faction's colours
const YARD = {
  Humans(p, n, f) { // a fence, then crates
    if (n % 2 === 0) { for (const x of [-.34, 0, .34]) p.add(K.box(.06, .34, .06, f.trim, 'wood', x, .17, -.3)); for (const y of [.13, .26]) p.add(K.box(.78, .045, .03, C.wood, 'wood', 0, y, -.27)); p.add(K.lathe([[0, 0], [.12, .02], [.13, .12], [.06, .2], [0, .21]], C.hay, 'cloth', .16, 0, .08, 8)); }
    else p.add(rot(K.box(.3, .28, .3, C.wood, 'wood', -.12, .14, -.08), 0, .2, 0), rot(K.box(.22, .2, .22, C.woodD, 'wood', .2, .1, .12), 0, -.35, 0), rot(K.box(.2, .18, .2, C.wood, 'wood', -.1, .37, -.08), 0, .6, 0));
  },
  Dwarves(p, n, f, r) { // a rock and an anvil, then barrels
    if (n % 2 === 0) p.add(K.rock(.55, C.rock, -.14, .1, -.14, r), K.box(.14, .12, .12, C.woodD, 'wood', .16, .06, .14), K.box(.08, .08, .07, C.iron, 'metal', .16, .16, .14), K.box(.3, .08, .12, '#6a6a74', 'metal', .16, .24, .14));
    else for (const [x, z, h] of [[-.16, -.1, .34], [.17, -.04, .34], [0, .2, .26]]) p.add(K.cyl(.12, .12, h, C.wood, 'wood', x, h / 2, z, 9), K.cyl(.128, .128, .04, f.accent, 'metal', x, h * .72, z, 9));
  },
  Elves(p, n, f, r) { // a small tree and stones
    const s = n % 2 ? -1 : 1; p.add(K.cyl(.035, .06, .32, C.bark, 'wood', .08 * s, .16, -.08, 6), K.ball(.22, f.roof, 'leaf', .08 * s, .46, -.08, 8, 6), K.ball(.15, C.leaf2, 'leaf', -.06 * s, .38, .02, 7, 5), K.rock(.24, f.stone, -.24 * s, .05, .18, r), K.rock(.17, C.moss, .24 * s, .03, .22, r));
  },
  Orcs(p, n, f) { // spiked stakes, then a hide tent
    if (n % 2 === 0) { for (let i = 0; i < 4; i++) p.add(rot(K.cone(.05, .5, f.trim, 'wood', -.3 + i * .2, .24, -.2 + (i % 2) * .08, 5), .3, 0, (i % 2 ? -1 : 1) * .12)); p.add(K.box(.76, .05, .05, C.woodD, 'wood', 0, .14, -.17), K.ball(.08, C.bone, 'stone', .16, .07, .18, 8, 6)); }
    else p.add(rot(K.cone(.36, .5, f.roof, 'cloth', 0, .25, -.02, 4), 0, Math.PI / 4, 0), K.box(.13, .22, .03, f.dark, 'wood', 0, .11, .2), rot(K.cone(.02, .24, C.bone, 'stone', .04, .54, -.02, 4), 0, 0, -.5));
  },
  Undead(p, n, f) { // gravestones and bones
    const s = n % 2 ? -1 : 1; for (const [x, z, h, a] of [[-.18 * s, -.16, .36, .06], [.18 * s, -.04, .28, -.1]]) p.add(rot(K.box(.2, h, .07, f.wall, 'stone', x, h / 2, z), 0, 0, a), K.box(.24, .04, .3, C.dirt, 'dirt', x, .015, z + .18));
    p.add(rot(K.cyl(.015, .015, .22, C.bone, 'stone', -.04 * s, .03, .26, 4), 0, .5, Math.PI / 2), K.ball(.06, C.bone, 'stone', .16 * s, .06, .28, 7, 5));
  },
  Beastkin(p, n, f, r) { // long grass round a stone, then a drying rack with a hide
    if (n % 2 === 0) { p.add(K.rock(.34, f.stone, -.06, .06, 0, r)); for (let i = 0; i < 9; i++) p.add(rot(K.cone(.02, .2 + r() * .14, i % 2 ? C.hay : f.roof, 'cloth', -.3 + r() * .6, .12, -.28 + r() * .5, 4), (r() - .5) * .5, 0, (r() - .5) * .5)); }
    else { for (const x of [-.28, .28]) p.add(rot(K.cyl(.02, .025, .5, f.trim, 'wood', x, .25, -.08, 5), 0, 0, x * .3)); p.add(rot(K.cyl(.02, .02, .66, f.trim, 'wood', 0, .48, -.08, 5), 0, 0, Math.PI / 2), K.box(.36, .32, .02, f.wall, 'cloth', 0, .31, -.08), K.box(.1, .16, .022, f.roof, 'cloth', .02, .31, -.075)); }
  },
  Automata(p, n, f) { // a gear on its axle, then crates of scrap and a lamp
    if (n % 2 === 0) { p.add(rot(K.cyl(.2, .2, .06, f.accent, 'metal', 0, .22, -.04, 12), Math.PI / 2 - .2)); for (let i = 0; i < 8; i++) { const a = i / 8 * Math.PI * 2; p.add(rot(K.box(.07, .07, .055, f.accent, 'metal', Math.sin(a) * .22, .22 + Math.cos(a) * .22, -.04 - Math.cos(a) * .04), -.2, 0, -a)); } p.add(rot(K.cyl(.05, .05, .1, f.dark, 'metal', 0, .22, -.03, 8), Math.PI / 2 - .2)); }
    else p.add(rot(K.rbox(.28, .24, .28, f.wall, 'metal', -.12, .12, -.08, .02), 0, .2, 0), rot(K.rbox(.2, .16, .2, f.trim, 'metal', .18, .08, .12, .02), 0, -.4, 0), K.cyl(.02, .02, .46, f.trim, 'metal', .2, .23, -.2, 5), K.lit(.07, .09, .07, f.light, .2, .48, -.2));
  },
  Demons(p, n, f, r) { // a pair of great horns, then an ember pit between small ones
    const pit = n % 2, h = pit ? .3 : .5;
    if (pit) p.add(K.cyl(.17, .21, .1, f.wall, 'stone', 0, .05, .04, 8), K.litCyl(.12, .12, .02, '#ff7a2a', 0, .1, .04, 8));
    else p.add(K.rock(.4, f.stone, 0, .06, -.02, r), K.lit(.2, .015, .03, '#ff7a2a', .06, .01, .24));
    for (const x of [-1, 1]) p.add(rot(K.cone(.07, h, C.bone, 'stone', x * .28, h * .46, -.16, 6), 0, 0, x * .3), rot(K.cone(.04, h * .5, C.bone, 'stone', x * .2, h * .95, -.16, 5), 0, 0, x * .95));
  },
};
// the Warband tower (tools/blender/v2/buildings/tower.py) for side `team`, or null while it loads (or with Classic art):
// { g (its group, origin at its foot, front +z, 10.1 tall), torches: [Vector3 in its own frame], crystal (y of the
// crystal's cradle) }. Start loading early with warbandTower() so it is there when a lane or screen is built.
export function warbandTower(team) {
  if (artSet() !== 'warband') return null;
  const M = loadNow(bUrl('tower'));
  if (!M) return null;
  return { g: staticGroup(M, team, 'Light'), torches: ['torch_L', 'torch_R'].map(n => M.nodes[n]).filter(Boolean), crystal: 9.75 };
}
// all the model ids that have a shape of their own
export const MODEL_IDS = Object.keys(B);
export const atlasCells = () => atlas.cells.size;
export const atlasTexture = () => atlasTex();
export { DEF as BUILDING_DEFS };

if (typeof window !== 'undefined' && artSet() === 'warband') {
  loadNow(bUrl('tower'));
  const ids = Object.keys(B); let k = 0;
  const next = () => { if (k >= ids.length || artSet() !== 'warband') return; const id = ids[k++]; metaNow(id); loadStatic(bUrl(id)).then(M => { done.set(bUrl(id), M || null); setTimeout(next, 60); }); };
  setTimeout(next, 2500);
}
if (typeof window !== 'undefined') window.Buildings3D = { model: buildingModel, tiles: shapeTiles, teamColors, ids: MODEL_IDS, FPAL, ECOL, EGLOW };
