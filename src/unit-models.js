// Tug of War battle demo: the Blender unit models in the battles (the models are made by tools/blender, see its README).
// lane3d.js loads this file on its own, after the lane is up; if it never arrives, or a model is slow or fails, or the
// device has no WebGL 2, units keep the drawn-in-code bodies of units3d.js, which stay ready the whole time.
//
// How they are drawn: every vertex of a model follows exactly one bone, so unit-models-core.js bakes the bones'
// matrices for every frame of the four actions (idle, walk, attack, die; and ability where a model has it; 24 frames
// a second) into a small float texture. One instanced mesh per unit (one draw call for a whole crowd of Grunts)
// reads, per unit, which two frames to show and how far between them, plus a second pair to blend toward (walk into
// idle, into the attack, into the death). The CPU only works out those few numbers per unit; no skinned meshes, no
// animation mixers.
// The battles load the light copies (assets/units/lod/, about 2,400 to 3,000 triangles, 512 texture) and only for the
// units in the battle at hand, kept for later battles; wide screens with small crowds load the full models too.
// The attack is placed so its hit frame (each unit's own) falls on the moment the battle deals the damage, the same
// way units3d.js times its blows; archers' arrows and the siege engines' shots fly from the model's own arrow, load or
// muzzle bone.
// Seven units also have a fifth action, 'ability' (their ability's own body move): when the battle puts an ability event
// in st.fx ({ k: 'ab', a: name, id: the acting unit }), that unit plays the clip once over whatever it was doing, and
// then goes back to it. Models without the clip, and units not drawn as models yet, simply carry on.
import * as THREE from 'three';
import { TEAMS, ECOL, FCOL, DEATH } from './units3d.js';
import './unit-models-core.js';

const C = window.UnitModelsCore;
// world units per metre of the Blender models: a human soldier (1.95 m to the top of the helmet) stands as tall as the
// drawn-in-code soldier did (about 2.35). The models keep the sizes they were made at relative to each other (the
// height guide in tools/blender/README.md); SIZE trims the few whose size would no longer fit their place in the fight
export const METRE = 1.2;
const SIZE = {
  ironhide: 0.82, // made as a 3 m brute, but in the battle a small unit (radius 0.8, like a Grunt): drawn about 2.95
};
// light: the lane's lights are about three times the model viewer's, so the lit part is scaled down to keep the
// viewer's mix of painted texture (emissive 0.62) and light
const LIT = 0.36, EMIS = 0.62;
const MARK = 'GLB_UNIT';

function clamp01(x) { return Math.max(0, Math.min(1, x)); }
const kf = (x, a, b) => clamp01((x - a) / (b - a));
const easeIn = x => { x = clamp01(x); return x * x; };
const wob = (t, f, d) => t < 0 ? 0 : Math.exp(-d * t) * Math.cos(f * t);

function unitMaterial(map, anim) {
  const m = new THREE.MeshLambertMaterial({ map });
  const U = { uAnim: { value: anim }, uLit: { value: LIT }, uEmis: { value: EMIS } };
  m.onBeforeCompile = sh => {
    Object.assign(sh.uniforms, U);
    sh.vertexShader = sh.vertexShader
      .replace('#include <common>', [
        '#include <common>',
        '// ' + MARK,
        'uniform highp sampler2D uAnim;',
        'attribute float aBone;',
        'attribute float aMat;',
        'attribute vec4 iAnim;',
        'attribute vec4 iAnim2;',
        'attribute vec3 iTeam;',
        'attribute vec3 iElem;',
        'attribute vec4 iFx;',
        'varying float vMat;',
        'varying vec3 vTeam;',
        'varying vec3 vElem;',
        'varying vec4 vFx;',
        'varying float vAOy;',
        // one bone's matrix on one baked frame: three texels, the matrix's top three rows
        'mat4 unitBone(float row) {',
        '  int bx = int(aBone + 0.5) * 3; int by = int(row + 0.5);',
        '  vec4 a = texelFetch(uAnim, ivec2(bx, by), 0);',
        '  vec4 b = texelFetch(uAnim, ivec2(bx + 1, by), 0);',
        '  vec4 c = texelFetch(uAnim, ivec2(bx + 2, by), 0);',
        '  return mat4(a.x, b.x, c.x, 0.0, a.y, b.y, c.y, 0.0, a.z, b.z, c.z, 0.0, a.w, b.w, c.w, 1.0);',
        '}',
        'mat4 unitFrame(vec3 f) {',
        '  mat4 p = unitBone(f.x);',
        '  if (f.z > 0.001) p = p * (1.0 - f.z) + unitBone(f.y) * f.z;',
        '  return p;',
        '}',
        'mat4 unitPose() {',
        '  mat4 p = unitFrame(iAnim.xyz);',
        '  if (iAnim.w > 0.001) p = p * (1.0 - iAnim.w) + unitFrame(iAnim2.xyz) * iAnim.w;',
        '  return p;',
        '}',
      ].join('\n'))
      .replace('#include <beginnormal_vertex>', '#include <beginnormal_vertex>\nmat4 uPose = unitPose();\nobjectNormal = mat3(uPose) * objectNormal;')
      .replace('#include <begin_vertex>', '#include <begin_vertex>\ntransformed = (uPose * vec4(transformed, 1.0)).xyz;')
      .replace('#include <project_vertex>', '#include <project_vertex>\nvMat = aMat; vTeam = iTeam; vElem = iElem; vFx = iFx;\nvAOy = (modelMatrix * instanceMatrix * vec4(transformed, 1.0)).y;');
    sh.fragmentShader = sh.fragmentShader
      .replace('#include <common>', '#include <common>\nuniform float uLit;\nuniform float uEmis;\nvarying float vMat;\nvarying vec3 vTeam;\nvarying vec3 vElem;\nvarying vec4 vFx;\nvarying float vAOy;')
      // cloaked: every other pixel dropped; team cloth takes the team colour
      .replace('#include <map_fragment>', '#include <map_fragment>\nif (vFx.z > 0.5 && mod(floor(gl_FragCoord.x) + floor(gl_FragCoord.y), 2.0) < 1.0) discard;\nif (vMat > 0.5 && vMat < 1.5) diffuseColor.rgb *= vTeam;\nvec3 unitBase = diffuseColor.rgb;\ndiffuseColor.rgb *= uLit;')
      // the painted texture shows through as its own light, like the model viewer
      .replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\ntotalEmissiveRadiance = unitBase * uEmis;')
      .replace('#include <opaque_fragment>', [
        'outgoingLight *= mix(0.8, 1.0, smoothstep(0.0, 0.7, vAOy));',
        // glow: unlit, in the element colour, brighter as a spell or blow lands
        'if (vMat > 1.5) outgoingLight = unitBase * vElem * (1.2 + 0.9 * vFx.w) + vec3(0.1 + 0.4 * vFx.w);',
        // frozen: an icy tint; struck: a white flash
        'outgoingLight = mix(outgoingLight, vec3(0.62, 0.86, 1.0), vFx.y * 0.55);',
        'outgoingLight = mix(outgoingLight, vec3(1.0), vFx.x * 0.8);',
        '#include <opaque_fragment>'].join('\n'));
  };
  m.customProgramCacheKey = () => 'tow-glb-unit-1';
  return m;
}

// the painted texture from the model's own bytes
function makeTexture(image) {
  return new Promise((ok, fail) => {
    if (!image) return fail(new Error('the model has no texture'));
    const blob = new Blob([image.bytes], { type: image.mime });
    const done = src => { const t = new THREE.Texture(src); t.flipY = false; t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; t.needsUpdate = true; ok(t); };
    const url = URL.createObjectURL(blob), img = new Image();
    img.onload = () => { URL.revokeObjectURL(url); done(img); };
    img.onerror = e => { URL.revokeObjectURL(url); fail(new Error('the texture did not decode')); };
    img.src = url;
  });
}

export function createUnitModels(scene, renderer) {
  const gl2 = !!(renderer && renderer.capabilities && renderer.capabilities.isWebGL2);
  let broken = !gl2 || !C;
  // a shader that fails to build on this device turns the models off: the drawn-in-code bodies take over
  if (renderer && renderer.debug) {
    const prev = renderer.debug.onShaderError;
    renderer.debug.onShaderError = (g, program, vs, fs) => {
      let mine = false; try { mine = String(g.getShaderSource(vs) || '').includes(MARK); } catch (e) { /* lost context */ }
      if (mine) { broken = true; hideAll(); console.warn('unit models: the shader did not build on this device; using the drawn-in-code units'); }
      if (prev) prev(g, program, vs, fs);
      else console.error('THREE.WebGLProgram: shader error', g.getProgramInfoLog(program), g.getShaderInfoLog(vs), g.getShaderInfoLog(fs));
    };
  }
  const KNOWN = new Set(Object.keys(C ? C.HIT : {}));
  const looks = {}; // look name -> { slug, scale, lo, hi } ; lo/hi: { state: 'loading'|'ready'|'failed', kind }
  const pools = []; // every instanced mesh made, to count and hide
  let wantHi = false;
  const colT = TEAMS.map(Tm => new THREE.Color(Tm.main)), colE = {}, colF = {}, grey = new THREE.Color('#b8b2a8');
  for (const k in ECOL) colE[k] = new THREE.Color(ECOL[k]);
  for (const k in FCOL) colF[k] = new THREE.Color(FCOL[k]);
  window.addEventListener('access-change', e => { if (e.detail && e.detail.colors) TEAMS.forEach((Tm, i) => colT[i].set(Tm.main)); });

  // ---------- loading: fetch a few at a time, build one per idle moment ----------
  const base = new URL('../assets/units/', import.meta.url);
  const fetchQ = [], buildQ = []; let fetching = 0;
  const idle = cb => (window.requestIdleCallback ? window.requestIdleCallback(cb, { timeout: 300 }) : setTimeout(cb, 30));
  function request(L, variant) {
    if (L[variant]) return;
    L[variant] = { state: 'loading', kind: null };
    fetchQ.push([L, variant]); pumpFetch();
  }
  function pumpFetch() {
    while (fetching < 3 && fetchQ.length) {
      const [L, variant] = fetchQ.shift(); fetching++;
      fetch(new URL((variant === 'lo' ? 'lod/' : '') + L.slug + '.glb', base))
        .then(r => { if (!r.ok) throw new Error('HTTP ' + r.status); return r.arrayBuffer(); })
        .then(buf => { buildQ.push([L, variant, buf]); if (buildQ.length === 1) idle(pumpBuild); })
        .catch(e => fail(L, variant, e))
        .finally(() => { fetching--; pumpFetch(); });
    }
  }
  function pumpBuild() {
    const job = buildQ.shift(); if (!job) return;
    const [L, variant, buf] = job;
    try {
      const model = C.build(buf, L.slug);
      makeTexture(model.image).then(map => { try { L[variant] = { state: 'ready', kind: makeKind(model, map) }; } catch (e) { fail(L, variant, e); } }, e => fail(L, variant, e));
    } catch (e) { fail(L, variant, e); }
    if (buildQ.length) idle(pumpBuild);
  }
  function fail(L, variant, e) { L[variant] = { state: 'failed', kind: null }; console.warn('unit model ' + L.slug + ' (' + variant + ') did not load; using the drawn-in-code unit', e); }

  // ---------- a loaded model: geometry, baked poses, material, and its pool of instances ----------
  function makeKind(model, map) {
    const anim = new THREE.DataTexture(model.frames, model.nB * 3, model.rows, THREE.RGBAFormat, THREE.FloatType);
    anim.magFilter = anim.minFilter = THREE.NearestFilter; anim.generateMipmaps = false; anim.needsUpdate = true;
    const geo = new THREE.BufferGeometry();
    geo.setAttribute('position', new THREE.BufferAttribute(model.position, 3));
    geo.setAttribute('normal', new THREE.BufferAttribute(model.normal, 3));
    geo.setAttribute('uv', new THREE.BufferAttribute(model.uv, 2));
    geo.setAttribute('aBone', new THREE.BufferAttribute(model.bone, 1));
    geo.setAttribute('aMat', new THREE.BufferAttribute(model.mat, 1));
    geo.setIndex(new THREE.BufferAttribute(model.index, 1));
    geo.computeBoundingSphere();
    const kind = { model, map, anim, geo, mat: unitMaterial(map, anim), pool: null };
    grow(kind, 16);
    return kind;
  }
  const IA = [['iAnim', 4], ['iAnim2', 4], ['iTeam', 3], ['iElem', 3], ['iFx', 4]];
  function grow(kind, cap) {
    const old = kind.pool, g = new THREE.BufferGeometry();
    for (const k of ['position', 'normal', 'uv', 'aBone', 'aMat']) g.setAttribute(k, kind.geo.attributes[k]);
    g.setIndex(kind.geo.index); g.boundingSphere = kind.geo.boundingSphere;
    const at = {};
    for (const [k, n] of IA) { const a = new THREE.InstancedBufferAttribute(new Float32Array(cap * n), n); a.setUsage(THREE.DynamicDrawUsage); if (old) a.array.set(old.at[k].array.subarray(0, Math.min(old.cap, cap) * n)); g.setAttribute(k, a); at[k] = a; }
    const mesh = new THREE.InstancedMesh(g, kind.mat, cap);
    mesh.instanceMatrix.setUsage(THREE.DynamicDrawUsage); mesh.frustumCulled = false; mesh.count = 0;
    if (old) { mesh.instanceMatrix.array.set(old.mesh.instanceMatrix.array.subarray(0, old.cap * 16)); scene.remove(old.mesh); old.mesh.dispose(); const j = pools.indexOf(old); if (j >= 0) pools.splice(j, 1); }
    scene.add(mesh);
    kind.pool = { cap, mesh, at, n: old ? old.n : 0 };
    pools.push(kind.pool);
  }
  function hideAll() { for (const p of pools) { p.n = 0; p.mesh.count = 0; } for (const s of shots) { s.n = 0; s.mesh.count = 0; } }

  function lookOf(name) {
    let L = looks[name];
    if (!L) {
      const slug = C ? C.slugOf(name) : '';
      L = looks[name] = { slug, scale: METRE * (SIZE[slug] || 1), known: KNOWN.has(slug), lo: null, hi: null };
    }
    return L;
  }
  // the model to draw a look with now (the full one on wide screens once it has loaded), or null
  function kindOf(L) {
    const lo = L.lo && L.lo.state === 'ready' ? L.lo.kind : null, hi = L.hi && L.hi.state === 'ready' ? L.hi.kind : null;
    if (wantHi && hi) return hi;
    return lo || hi;
  }
  // true once this look can be drawn as a model; asks for it the first time
  function ready(name) {
    if (broken || !name) return false;
    const L = lookOf(name); if (!L.known) return false;
    request(L, 'lo');
    if (wantHi && L.lo && L.lo.state === 'ready') request(L, 'hi');
    if (L.lo && L.lo.state === 'failed' && !L.hi) request(L, 'hi');
    return !!kindOf(L);
  }

  // ---------- shots: arrows and the siege engines' stones, for units drawn as models ----------
  const arrowGeo = (() => {
    const shaft = new THREE.CylinderGeometry(0.03, 0.03, 0.9, 5), tip = new THREE.ConeGeometry(0.07, 0.2, 5), fl = new THREE.BoxGeometry(0.12, 0.16, 0.012);
    tip.translate(0, 0.55, 0); fl.translate(0, -0.38, 0);
    const parts = [shaft, tip, fl], g = new THREE.BufferGeometry(); let n = 0; parts.forEach(p => { n += p.toNonIndexed().attributes.position.count; });
    const pos = new Float32Array(n * 3), nor = new Float32Array(n * 3), col = new Float32Array(n * 3); let o = 0;
    const cols = [new THREE.Color('#7a5534'), new THREE.Color('#c9ced3'), new THREE.Color('#e9e2d0')];
    parts.forEach((p, i) => { const q = p.toNonIndexed(); pos.set(q.attributes.position.array, o * 3); nor.set(q.attributes.normal.array, o * 3); for (let v = 0; v < q.attributes.position.count; v++) cols[i].toArray(col, (o + v) * 3); o += q.attributes.position.count; });
    g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setAttribute('normal', new THREE.BufferAttribute(nor, 3)); g.setAttribute('color', new THREE.BufferAttribute(col, 3));
    return g;
  })();
  const shots = [
    { geo: arrowGeo, mat: new THREE.MeshLambertMaterial({ vertexColors: true }) },
    { geo: new THREE.IcosahedronGeometry(1, 1), mat: new THREE.MeshLambertMaterial({ color: '#ffffff' }) },
  ];
  function shotPool(s, cap) {
    if (s.mesh) { scene.remove(s.mesh); s.mesh.dispose(); }
    s.mesh = new THREE.InstancedMesh(s.geo, s.mat, cap); s.mesh.frustumCulled = false; s.mesh.count = 0; s.cap = cap; s.n = 0;
    s.mesh.instanceColor = new THREE.InstancedBufferAttribute(new Float32Array(cap * 3), 3);
    scene.add(s.mesh);
  }
  shots.forEach(s => shotPool(s, 32));
  const BALL = { dawn_cannon: '#34343a', doomflinger: '#7fae4a', bonehurler: '#e6dcc4' };
  const _ballC = new THREE.Color(), WHITE = new THREE.Color('#ffffff');
  function putShot(s, m) { if (s.n >= s.cap) return; s.mesh.setMatrixAt(s.n, m); s.n++; }

  // ---------- per unit, per frame ----------
  const _m = new THREE.Matrix4(), _q = new THREE.Quaternion(), _e = new THREE.Euler(), _p = new THREE.Vector3(), _s = new THREE.Vector3(), _a = new THREE.Vector3(), _b = new THREE.Vector3(), _up = new THREE.Vector3(0, 1, 0);
  const P = new Float32Array(8), Q = new Float32Array(3);
  // ability moves: each ability event in st.fx is read once (prefetch, every frame before the units), and the unit it
  // names starts its 'ability' clip when it is next drawn; a request nobody drew by the next frame is dropped
  const seenAb = new WeakSet(), wantAb = new Map();
  const AB_IN = 0.06, AB_OUT = 0.12; // seconds blended in from the pose it had, and back out to it at the end
  const idleFrames = (m, t, o, out = P) => C.frameAt(m, 'idle', t, true, out, o);
  // the launch point of a shot: the launch bone on the frame before the hit, in the world
  function launchFrom(r, m, s, out) {
    if (m.launch >= 0) {
      const row = m.clips.attack.off + Math.max(0, Math.round(m.hit * C.FPS) - 1), o = (row * m.nB + m.launch) * 3;
      _p.set(m.origin[o], m.origin[o + 1], m.origin[o + 2]);
    } else _p.set(0, 1.4, 0.5);
    _p.multiplyScalar(s).applyAxisAngle(_up, r.yaw); return out.set(r.x + _p.x, _p.y, r.z + _p.z);
  }
  // writes one unit; returns false if it cannot be drawn as a model (then units3d draws it)
  function add(r, u, pop, sdt) {
    if (broken) return false;
    const L = looks[r.look], kind = L && kindOf(L);
    if (!kind) return false;
    try {
      const m = kind.model, s = L.scale * pop, dying = r.dying >= 0;
      if (kind.pool.n >= kind.pool.cap) grow(kind, Math.ceil(kind.pool.cap * 1.5 / 16) * 16);
      const pool = kind.pool, i = pool.n++;
      const g = r.g || (r.g = { walkT: (r.seed % 997) / 331, aw: 0, ca: 0, ab: -1, last: new Float32Array(3), dead: null, shot: null, from: new THREE.Vector3() });
      const frozen = u.frozenT > 0 || u.stunT > 0;
      P.fill(0);
      if (!dying) {
        // walk: the clip runs as fast as the ground goes by under the feet (within limits)
        if (!frozen) g.walkT += sdt * C.walkRate(m, r.spd / L.scale);
        const w = r.walk < 0.02 ? 0 : r.walk > 0.98 ? 1 : r.walk;
        // attack: placed on the battle's own clock (cd and the time since the last blow), see unit-models-core.js
        const ca = C.attackTime(m, u.cd, r.atkT, u.ivl, !!r.inR);
        if (ca >= 0) g.ca = ca;
        // eased in over the wind-up; a blow that comes with no wind-up (the cooldown ran out on the way in) shows at once
        if (sdt > 0) g.aw = ca >= 0 ? (ca >= m.hit - 1e-6 ? 1 : Math.min(1, g.aw + sdt / 0.08)) : Math.max(0, g.aw - sdt / 0.12);
        const base = (out, o) => w >= 0.5 ? C.frameAt(m, 'walk', g.walkT, true, out, o) : idleFrames(m, r.t, o, out);
        if (g.aw >= 0.999) { C.frameAt(m, 'attack', g.ca, false, P, 0); }
        else if (g.aw > 0.001) { base(P, 0); C.frameAt(m, 'attack', g.ca, false, P, 4); P[3] = g.aw; }
        else if (w >= 1) C.frameAt(m, 'walk', g.walkT, true, P, 0);
        else { idleFrames(m, r.t, 0); if (w > 0) { C.frameAt(m, 'walk', g.walkT, true, P, 4); P[3] = w; } }
        // the ability's move, over everything else while it plays (blended in and out quickly)
        const AC = m.clips.ability;
        if (wantAb.size && wantAb.has(r.id)) { wantAb.delete(r.id); if (AC) g.ab = 0; }
        else if (g.ab >= 0) { g.ab += sdt; if (!AC || g.ab >= AC.dur) g.ab = -1; }
        if (g.ab >= 0 && AC) {
          const wA = Math.min(1, g.ab / AB_IN, (AC.dur - g.ab) / AB_OUT);
          if (wA >= 0.999) { C.frameAt(m, 'ability', g.ab, false, P, 0); P[3] = 0; }
          else { if (P[3] > 0.5) P.copyWithin(0, 4, 7); C.frameAt(m, 'ability', g.ab, false, P, 4); P[3] = Math.max(0, wA); }
        }
        // the pose that wins, kept for the moment of death
        if (P[3] > 0.5) g.last.set(P.subarray(4, 7)); else g.last.set(P.subarray(0, 3));
      } else {
        // the death plays out and holds its last pose, finished a little before the body sinks away
        const D = DEATH[r.type] || 2.2, rate = Math.max(1, m.clips.die.dur / Math.max(0.8, D - 0.5));
        C.frameAt(m, 'die', r.dying * rate, false, P, 0);
        const k = r.dying / 0.15; if (k < 1) { P.set(g.last, 4); P[3] = 1 - k; }
      }
      pool.at.iAnim.array.set(P.subarray(0, 4), i * 4);
      const a2 = pool.at.iAnim2.array; a2[i * 4] = P[4]; a2[i * 4 + 1] = P[5]; a2[i * 4 + 2] = P[6]; a2[i * 4 + 3] = 0;
      // the root: place, facing, size; a jolt back when struck, a lean aside on a dodge; sinking away at the end of a death
      const h = !dying && r.hitT < 0.5 ? (r.hitT < 0.05 ? r.hitT / 0.05 : wob(r.hitT - 0.05, 18, 9)) : 0;
      const d = !dying && r.dodgeT < 0.45 ? Math.sin(Math.min(1, r.dodgeT / 0.45) * Math.PI) : 0;
      const fx = Math.sin(r.yaw), fz = Math.cos(r.yaw), back = 0.1 * h * s, side = 0.22 * d * s;
      let y = 0;
      if (dying) { const D = DEATH[r.type] || 2.2; y = -easeIn(kf(r.dying, D - 0.6, D)) * Math.max(0.8, 0.45 * m.top) * s; }
      _e.set(-0.16 * h, r.yaw, 0.22 * d, 'YXZ'); _q.setFromEuler(_e);
      _p.set(r.x - fx * back - fz * side, y, r.z - fz * back + fx * side); _s.set(s, s, s);
      _m.compose(_p, _q, _s); pool.mesh.setMatrixAt(i, _m);
      colT[r.side].toArray(pool.at.iTeam.array, i * 3);
      (colE[u.se] || colF[u.sf] || grey).toArray(pool.at.iElem.array, i * 3);
      const calm = window.GameAccess && window.GameAccess.calm;
      const pulse = !dying && g.aw > 0 ? Math.max(0, 1 - Math.abs(g.ca - m.hit) / 0.3) * g.aw : 0;
      const f = pool.at.iFx.array; f[i * 4] = dying || calm ? 0 : clamp01((u.hit || 0) / 0.15); f[i * 4 + 1] = u.frozenT > 0 ? 1 : 0; f[i * 4 + 2] = u.cloaked && !dying ? 1 : 0; f[i * 4 + 3] = pulse;
      // a shot in flight (archers and siege engines), from the launch bone to where the target stood
      if (!dying && (r.type === 'archer' || r.type === 'siege') && r.shot && r.shot.to) {
        if (g.shot !== r.shot) { g.shot = r.shot; launchFrom(r, m, s, g.from); }
        const arrow = r.type === 'archer', dur = arrow ? 0.22 : 0.5, k = r.shot.t / dur;
        if (k < 1) {
          const A = g.from, B = r.shot.to, dist = A.distanceTo(B), hh = arrow ? dist * 0.12 : L.slug === 'dawn_cannon' ? dist * 0.1 : Math.max(2, dist * 0.3);
          const at = (kk, out) => out.lerpVectors(A, B, kk).setY(A.y + (B.y - A.y) * kk + 4 * hh * kk * (1 - kk));
          at(k, _a);
          if (arrow) { at(Math.min(1, k + 0.03), _b); _b.sub(_a); if (_b.lengthSq() < 1e-8) _b.set(fx, 0, fz); _q.setFromUnitVectors(_up, _b.normalize()); _s.set(s * 0.85, s * 0.85, s * 0.85); _m.compose(_a, _q, _s); shots[0].mesh.setColorAt(shots[0].n, WHITE); putShot(shots[0], _m); }
          else { const rr = (L.slug === 'dawn_cannon' ? 0.2 : 0.3) * s; _q.setFromAxisAngle(_up, r.shot.t * 10); _s.set(rr, rr, rr); _m.compose(_a, _q, _s); shots[1].mesh.setColorAt(shots[1].n, _ballC.set(BALL[L.slug] || '#8a8178')); putShot(shots[1], _m); }
        }
      }
      return true;
    } catch (e) {
      broken = true; hideAll(); console.error('unit models switched off after an error; using the drawn-in-code units', e);
      return false;
    }
  }

  return {
    ready,
    // start loading the units the bases on the field send out (and the ones on the player's shelf), so the models
    // are there when the fighting starts; summons load when they first appear
    prefetch(st) {
      if (broken || !st) return;
      if (st.fx) for (const f of st.fx) if (f && f.k === 'ab' && f.id != null && !seenAb.has(f)) { seenAb.add(f); wantAb.set(f.id, f.a); }
      if (!st.sides) return;
      for (const sd of st.sides) {
        for (const b of sd.placed || []) if (b.def && b.def.unit) ready(b.def.unit.name);
        if (sd.team === 0) for (const d of sd.loadout || []) if (d && d.unit) ready(d.unit.name);
      }
    },
    setLod(l) { wantHi = l === 0; },
    begin() { for (const p of pools) p.n = 0; for (const s of shots) s.n = 0; wantAb.clear(); },
    add,
    end() {
      for (const p of pools) { p.mesh.count = broken ? 0 : p.n; p.mesh.instanceMatrix.needsUpdate = true; for (const k in p.at) p.at[k].needsUpdate = true; }
      for (const s of shots) { if (s.n >= s.cap) shotPool(s, s.cap * 2); else { s.mesh.count = s.n; s.mesh.instanceMatrix.needsUpdate = true; s.mesh.instanceColor.needsUpdate = true; } }
    },
    // the top of a unit's head in world units at its drawn size (for health bars and taps)
    top(name) { const L = looks[name], k = L && kindOf(L); return k ? k.model.top * L.scale : 0; },
    get ok() { return !broken; },
    _looks: looks, // for tests
    stats() { const o = {}; for (const n in looks) { const L = looks[n]; o[n] = { lo: L.lo && L.lo.state, hi: L.hi && L.hi.state, tris: (kindOf(L) || {}).model ? kindOf(L).model.tris : 0 }; } return { broken, wantHi, looks: o }; },
  };
}
