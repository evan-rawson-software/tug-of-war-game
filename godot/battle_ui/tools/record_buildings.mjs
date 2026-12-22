// Records the browser demo's 36 procedural building models (src/buildings3d.js) as plain shape lists, so the Godot
// battle screen draws the same models without a hand port that drifts. It runs buildings3d.js under a stand-in for
// three.js that only remembers each shape's parameters and where it sits, then writes
// godot/battle_ui/data/building_parts.json. Godot (building_models.gd) builds the meshes from that list.
//
// Run from the repo root:  node godot/battle_ui/tools/record_buildings.mjs
// Run it again whenever src/buildings3d.js or src/data.js changes.
//
// Recorded per building (level 0, no team, no path: the battle screen adds the level pieces, team edge and path mark):
//   parts: [[shape, params, paint, 12-number transform (basis columns x,y,z then origin), group]]
//     paint: ["p", hex, kind] painted, ["g", hex] glowing, ["h", hex] soft additive glow
//     group: -1 for the still model, else the index of a moving group in `moving`
//   moving: [[anim, 12-number transform of the group]]  (anim: flame, pulse, bob, spin, spinBob)
//   S: how much bigger than recorded its old box was (1.5 for the 3x3 ones, made at 2x2)
//   s: what the model reports for its element and level pieces (top, crest, halo, ...)
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { createRequire } from 'node:module';

const here = path.dirname(fileURLToPath(import.meta.url));
const root = path.resolve(here, '../../..');
const require = createRequire(import.meta.url);
globalThis.DATA = require(path.join(root, 'src/data.js'));

// ---------- a stand-in for the parts of three.js the models use ----------
class V3 { constructor(x = 0, y = 0, z = 0) { this.x = x; this.y = y; this.z = z; } set(x, y, z) { this.x = x; this.y = y; this.z = z; return this; } setScalar(s) { return this.set(s, s, s); } clone() { return new V3(this.x, this.y, this.z); } copy(v) { return this.set(v.x, v.y, v.z); } }
class Geo { constructor(type, params) { this.type = type; this.params = params; this.tr = [0, 0, 0]; this.userData = {}; this.attributes = {}; } translate(x, y, z) { this.tr = [this.tr[0] + x, this.tr[1] + y, this.tr[2] + z]; return this; } dispose() {} clone() { const g = new Geo(this.type, this.params); g.tr = this.tr.slice(); return g; } scale() { return this; } }
class Obj {
  constructor() { this.position = new V3(); this.rotation = new V3(); this.scale = new V3(1, 1, 1); this.children = []; this.parent = null; this.userData = {}; this.name = ''; this.isObj = true; }
  add(...os) { for (const o of os) { if (!o) continue; if (o.parent) o.parent.remove(o); o.parent = this; this.children.push(o); } return this; }
  remove(o) { const i = this.children.indexOf(o); if (i >= 0) { this.children.splice(i, 1); o.parent = null; } return this; }
  traverse(f) { f(this); for (const c of this.children.slice()) c.traverse(f); }
  updateMatrixWorld() {}
  clone() { return this; }
}
class Group extends Obj { constructor() { super(); this.isGroup = true; } }
class Mesh extends Obj { constructor(geo, mat) { super(); this.geometry = geo; this.material = mat; this.isMesh = true; } }
class Shape { constructor() { this.pts = []; } moveTo(x, y) { this.pts.push([x, y]); return this; } lineTo(x, y) { this.pts.push([x, y]); return this; } closePath() { return this; } }
const G = type => class { constructor(...a) { return new Geo(type, a); } };
const Mat = class { constructor(o) { this.o = o; this.userData = {}; } dispose() {} };
const THREE = {
  Group, Mesh, Shape, Vector2: class { constructor(x, y) { this.x = x; this.y = y; } },
  BoxGeometry: G('box'), CylinderGeometry: G('cyl'), ConeGeometry: G('cone'), SphereGeometry: G('sphere'), TorusGeometry: G('torus'),
  DodecahedronGeometry: G('dodeca'), OctahedronGeometry: G('octa'), CircleGeometry: G('circle'), PlaneGeometry: G('plane'),
  LatheGeometry: class { constructor(pts, seg) { return new Geo('lathe', [pts.map(p => [p.x, p.y]), seg]); } },
  ExtrudeGeometry: class { constructor(s, o) { return new Geo('extrude', [s.pts, o.depth]); } },
  ShapeGeometry: class { constructor(s) { return new Geo('shape', [s.pts]); } },
  MeshBasicMaterial: Mat, MeshLambertMaterial: Mat, CanvasTexture: Mat, Color: class { constructor(h) { this.h = h; } },
  Matrix4: class {}, BufferAttribute: class {}, AdditiveBlending: 2, DoubleSide: 2, LinearFilter: 0, SRGBColorSpace: '',
};
globalThis.__THREE = THREE;
globalThis.__RBOX = class { constructor(w, h, d, seg, r) { return new Geo('rbox', [w, h, d, r]); } };

// ---------- load buildings3d.js against the stand-in ----------
let src = fs.readFileSync(path.join(root, 'src/buildings3d.js'), 'utf8');
src = src.replace(/^import \* as THREE from 'three';/m, 'const THREE = globalThis.__THREE;')
  .replace(/^import \{ RoundedBoxGeometry \}.*$/m, 'const RoundedBoxGeometry = globalThis.__RBOX;')
  .replace(/^import \{ mergeGeometries \}.*$/m, 'const mergeGeometries = () => null;')
  .replace(/^import \{ GLTFLoader \}.*$/m, 'const GLTFLoader = null;'); // the Warband models are not recorded
const tmp = path.join(here, '.b3.tmp.mjs');
fs.writeFileSync(tmp, src);
const B3 = await import(pathToFileURL(tmp).href);
fs.unlinkSync(tmp);

// ---------- transforms (three's Euler XYZ, then scale) ----------
const mul = (a, b) => { // 3x4 affine: [m00 m01 m02 m10 m11 m12 m20 m21 m22 tx ty tz] row-major rotation + translation
  const r = new Array(12);
  for (let i = 0; i < 3; i++) for (let j = 0; j < 3; j++) r[i * 3 + j] = a[i * 3] * b[j] + a[i * 3 + 1] * b[3 + j] + a[i * 3 + 2] * b[6 + j];
  for (let i = 0; i < 3; i++) r[9 + i] = a[i * 3] * b[9] + a[i * 3 + 1] * b[10] + a[i * 3 + 2] * b[11] + a[9 + i];
  return r;
};
const local = o => {
  const { x, y, z } = o.rotation, a = Math.cos(x), b = Math.sin(x), c = Math.cos(y), d = Math.sin(y), e = Math.cos(z), f = Math.sin(z);
  const ae = a * e, af = a * f, be = b * e, bf = b * f; // three.js Matrix4.makeRotationFromEuler, order XYZ
  const R = [c * e, -c * f, d, af + be * d, ae - bf * d, -b * c, bf - ae * d, be + af * d, a * c];
  const s = o.scale;
  return [R[0] * s.x, R[1] * s.y, R[2] * s.z, R[3] * s.x, R[4] * s.y, R[5] * s.z, R[6] * s.x, R[7] * s.y, R[8] * s.z, o.position.x, o.position.y, o.position.z];
};
const I = [1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0];
// to Godot's Transform3D order: basis columns x, y, z, then origin
const out12 = m => [m[0], m[3], m[6], m[1], m[4], m[7], m[2], m[5], m[8], m[9], m[10], m[11]].map(v => Math.round(v * 1e5) / 1e5);
const r5 = v => typeof v === 'number' ? Math.round(v * 1e5) / 1e5 : Array.isArray(v) ? v.map(r5) : v;

function record(def) {
  // the Classic building itself, unmerged, at the size it was made and on the plain plinth it was made with (the first two
  // parts): fitting it onto the building's shape, the shape's own plinth and the yards are the battle screen's
  const m = B3.classicModel(def), g = m.g;
  const parts = [], moving = [];
  // walk from inside g
  const walk = (o, M, grpI) => {
    let mm = mul(M, local(o)), gi = grpI;
    if (o.userData && o.userData.dyn && o.userData.anim) { moving.push([o.userData.anim, out12(mm)]); gi = moving.length - 1; mm = I.slice(); }
    if (o.isMesh) {
      const u = o.userData, gm = o.geometry;
      const paint = u.p ? ['p', u.p[0], u.p[1]] : u.gl ? ['g', u.gl] : u.hz ? ['h', u.hz] : u.bn ? ['p', u.bn, 'cloth'] : null;
      if (paint) {
        let M2 = mm; if (gm.tr[0] || gm.tr[1] || gm.tr[2]) M2 = mul(mm, [1, 0, 0, 0, 1, 0, 0, 0, 1, gm.tr[0], gm.tr[1], gm.tr[2]]);
        parts.push([gm.type, r5(gm.params), paint, out12(M2), gi]);
      }
    }
    for (const c of o.children) walk(c, mm, gi);
  };
  for (const c of g.children) walk(c, I, -1);
  const s = {}; for (const [k, v] of Object.entries(m.s)) s[k] = r5(v);
  return { parts, moving, s, S: m.S };
}

const outp = {};
for (const def of DATA.BUILDINGS) outp[def.id] = record(def);
const file = process.argv[2] || path.join(root, 'godot/battle_ui/data/building_parts.json'); // another file, to compare
fs.writeFileSync(file, JSON.stringify(outp));
const n = Object.values(outp).reduce((a, b) => a + b.parts.length, 0);
console.log(`wrote ${file}: ${Object.keys(outp).length} buildings, ${n} parts`);
