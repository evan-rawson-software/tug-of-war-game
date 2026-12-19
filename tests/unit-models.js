// Checks the Blender unit models the battles draw (src/unit-models-core.js reads them; src/unit-models.js draws them):
// every unit and summon has a model, full and light; each one reads, is rigidly bound, has its four actions, stands on
// the ground facing +Z, and its light copy moves exactly like the full one; and the attack clip's hit frame lands on
// the tick the battle deals the damage, for every unit at its own attack speed. The seven units whose abilities have a
// body move have a fifth clip, 'ability', short, with finite poses and no foot through the ground.
// Run: node tests/unit-models.js
const fs = require('fs'), path = require('path');
const C = require('../src/unit-models-core.js'), D = require('../src/data.js');
const DIR = path.join(__dirname, '..', 'assets', 'units');
let bad = 0;
const fail = (...a) => { bad++; console.error('FAIL', ...a); };

// every unit name in the data maps to a model
const index = JSON.parse(fs.readFileSync(path.join(DIR, 'index.json'), 'utf8')).map(e => e.slug);
const units = {};
for (const b of D.BUILDINGS) if (b.unit) units[b.unit.name] = b.unit;
for (const k in D.SUMMONS) units[D.SUMMONS[k].name] = D.SUMMONS[k];
// the units of the six spawners that replaced the economy buildings (2026-12-19) wait for their Blender models; until a model is
// in assets/units/index.json the battle draws them with their drawn-in-code look (units3d.js LOOKS), so a missing one is a note
const PENDING = new Set(['Thunder Rider', 'Paladin', 'Firebrand', 'Earthshaker', 'Frost Wolf', 'Shade Imp']);
for (const name in units) {
  const s = C.slugOf(name);
  if (PENDING.has(name) && !index.includes(s)) { console.log('note:', name, 'has no Blender model yet (drawn in code until then)'); continue; }
  if (!index.includes(s)) fail(name, 'has no model in assets/units/index.json (' + s + ')');
  if (!fs.existsSync(path.join(DIR, s + '.glb'))) fail(name, 'has no full model');
  if (!fs.existsSync(path.join(DIR, 'lod', s + '.glb'))) fail(name, 'has no light model');
  if (C.HIT[s] == null) fail(name, 'has no hit frame in unit-models-core.js');
}
for (const s of Object.keys(C.HIT)) if (!index.includes(s)) fail('hit frame for an unknown model', s);
const used = new Set(Object.keys(units).map(C.slugOf));
for (const s of index) if (!used.has(s)) console.log('note: model', s, 'is not used by any unit');

// the units with an ability move (the 'ability' clip, played when the battle signals the ability) and how long each may run
const ABILITY = { pikeman: 0.6, winterguard_knight: 0.7, paladin: 0.9, frost_wolf: 0.9, ironhide: 0.5, wyvern_rider: 0.7, dawn_cannon: 0.7 };
const rows = []; let lodBytes = 0, fullBytes = 0;
for (const slug of index) {
  const full = fs.readFileSync(path.join(DIR, slug + '.glb')), lite = fs.readFileSync(path.join(DIR, 'lod', slug + '.glb'));
  fullBytes += full.length; lodBytes += lite.length;
  let F, L;
  try { F = C.build(full, slug); L = C.build(lite, slug); } catch (e) { fail(slug, 'does not read:', e.message); continue; }
  for (const [nm, m, bytes] of [['full', F, full.length], ['light', L, lite.length]]) {
    if (m.mixed) fail(slug, nm, m.mixed + ' vertices are not bound to a single bone');
    if (!m.image || !/jpeg|png/.test(m.image.mime)) fail(slug, nm, 'no texture');
    if (!m.mat.some(v => v === 1)) fail(slug, nm, 'no team cloth');
    if (m.nB > 255) fail(slug, nm, 'too many bones');
    if (!m.frames.every(Number.isFinite)) fail(slug, nm, 'a pose is not a number');
    const flyer = units[Object.keys(units).find(n => C.slugOf(n) === slug)].kind === 'flying';
    if (!flyer && Math.abs(m.box.lo[1]) > 0.12) fail(slug, nm, 'does not stand on the ground at rest', m.box.lo[1]);
    if (!(m.top > 0.8 && m.top < 4.6)) fail(slug, nm, 'odd height', m.top);
    if (m.bone.some(b => b >= m.nB)) fail(slug, nm, 'a vertex names a missing bone');
    if (m.index.some(i => i >= m.bone.length)) fail(slug, nm, 'an index past the vertices');
  }
  if (L.tris > 3200) fail(slug, 'light model has', L.tris, 'triangles');
  if (lite.length > 600 * 1024) fail(slug, 'light model is', lite.length, 'bytes');
  // the light copy has the same actions and moves the same: every bone's origin on every frame within 2 cm
  for (const a of C.ACTIONS) if (F.clips[a].n !== L.clips[a].n) fail(slug, a, 'has', F.clips[a].n, 'frames in full,', L.clips[a].n, 'in light');
  // the ability move: there exactly for the seven, as long as asked (within 0.15 s), the same in both copies, and a
  // ground unit's lowest point on every frame no further below the ground than at rest allows
  for (const [nm, m] of [['full', F], ['light', L]]) {
    const A = m.clips.ability;
    if (!ABILITY[slug]) { if (A) fail(slug, nm, 'has an ability clip but is not one of the units with an ability move'); continue; }
    if (!A) { fail(slug, nm, 'has no ability clip'); continue; }
    if (Math.abs(A.dur - ABILITY[slug]) > 0.15) fail(slug, nm, 'ability clip runs', A.dur.toFixed(2), 's, not about', ABILITY[slug]);
    const flyer = units[Object.keys(units).find(n => C.slugOf(n) === slug)].kind === 'flying';
    let low = 1e9;
    for (let f = 0; f < A.n; f++) low = Math.min(low, m.bounds(A.off + f).lo[1]);
    if (!flyer && low < -0.12) fail(slug, nm, 'ability clip goes', (-low).toFixed(3), 'm below the ground');
    if (flyer && low < 0.3) fail(slug, nm, 'flyer comes down to', low.toFixed(2), 'm in its ability clip');
    // it starts and ends close to the idle stance, so it blends in and out without a jump: every bone within 25 cm
    for (const f of [0, A.n - 1]) {
      let d = 0;
      for (let b = 0; b < m.nB; b++) for (let c = 0; c < 3; c++) d = Math.max(d, Math.abs(m.origin[((A.off + f) * m.nB + b) * 3 + c] - m.origin[(m.clips.idle.off * m.nB + b) * 3 + c]));
      if (d > 0.25) fail(slug, nm, 'ability clip frame', f, 'is', d.toFixed(2), 'm from the idle stance');
    }
  }
  if (F.clips.ability && L.clips.ability && F.clips.ability.n !== L.clips.ability.n) fail(slug, 'ability has', F.clips.ability.n, 'frames in full,', L.clips.ability.n, 'in light');
  let worst = 0;
  for (let b = 0; b < F.nB; b++) {
    const lb = L.boneNames.indexOf(F.boneNames[b]); if (lb < 0) { fail(slug, 'light model lacks bone', F.boneNames[b]); continue; }
    for (let r = 0; r < F.rows; r++) for (let c = 0; c < 3; c++) worst = Math.max(worst, Math.abs(F.origin[(r * F.nB + b) * 3 + c] - L.origin[(r * L.nB + lb) * 3 + c]));
  }
  if (worst > 0.02) fail(slug, 'light model moves differently from the full one by', worst.toFixed(3), 'm');
  // faces +Z: a two-legged unit's feet point forward from the ankle (the toes are further along +Z than the bone)
  // (a flyer's head is ahead of its body instead)
  const fb = L.boneNames.indexOf('foot_L'), kindOf = units[Object.keys(units).find(n => C.slugOf(n) === slug)].kind;
  if (kindOf === 'flying') {
    const hd = L.boneNames.indexOf('head'), row = L.clips.idle.off;
    if (hd >= 0 && !(L.origin[(row * L.nB + hd) * 3 + 2] > L.origin[(row * L.nB) * 3 + 2])) fail(slug, 'does not face +Z (its head is behind its body)');
  } else if (fb >= 0) {
    const row = L.clips.idle.off, o = (row * L.nB + fb) * 12, M = L.frames; let z = 0, n = 0;
    for (let v = 0; v < L.bone.length; v++) if (L.bone[v] === fb) { const x = L.position[v * 3], y = L.position[v * 3 + 1], w = L.position[v * 3 + 2]; z += M[o + 8] * x + M[o + 9] * y + M[o + 10] * w + M[o + 11]; n++; }
    const ank = L.origin[(row * L.nB + fb) * 3 + 2];
    if (!(n && z / n > ank)) fail(slug, 'does not face +Z (its feet point back)');
  }
  // timing: a unit in reach attacking at its own speed, ticked like the battle (60 a second): on the tick its
  // cooldown runs out and the damage is dealt, the attack clip must be on its hit frame
  const u = units[Object.keys(units).find(n => C.slugOf(n) === slug)];
  for (const ivl of [u.ivl, u.ivl / 1.25, u.ivl * 1.5]) {
    const dt = 1 / 60; let cd = ivl * 0.7, atkT = 9, prev = -1, hits = 0, off = 0;
    for (let t = 0; t < 8; t += dt) {
      cd -= dt;
      if (cd <= 0) { cd = ivl; atkT = 0; hits++; } else atkT += dt;
      const ca = C.attackTime(L, cd, atkT, ivl, true);
      if (atkT === 0) { off = Math.max(off, Math.abs(ca - L.hit)); }
      // the clip never jumps back within one attack, and the next wind-up never starts before the last blow is done
      if (prev >= 0 && ca >= 0 && ca < prev - 1e-6 && !(prev > L.clips.attack.dur - 0.1 && ca < 0.2)) fail(slug, 'attack clip runs backwards at ivl', ivl, prev, ca);
      prev = ca;
    }
    if (off > 1e-6) fail(slug, 'hit frame is', off.toFixed(3), 's off the damage at ivl', ivl);
    const sp = Math.max(1, L.clips.attack.dur / (ivl * 0.8));
    if (L.clips.attack.dur / sp > ivl) fail(slug, 'attack clip does not fit its interval', ivl);
  }
  rows.push([slug, F.tris, L.tris, Math.round(lite.length / 1024), Math.round(full.length / 1024), F.top.toFixed(2), F.stride.toFixed(2), (L.hit * C.FPS).toFixed(0) + '/' + Math.round(L.clips.attack.dur * C.FPS), L.launch >= 0 ? L.boneNames[L.launch] : '', L.clips.ability ? L.clips.ability.n - 1 : '']);
}
console.log('model               tris full  light  light KB  full KB  top m  stride m  hit/frames  ability  shot from');
for (const r of rows) console.log(r[0].padEnd(20) + String(r[1]).padStart(9) + String(r[2]).padStart(7) + String(r[3]).padStart(10) + String(r[4]).padStart(9) + r[5].padStart(7) + r[6].padStart(10) + r[7].padStart(12) + String(r[9]).padStart(9) + '  ' + r[8]);
console.log('light models', (lodBytes / 1048576).toFixed(1) + ' MB in all; full models', (fullBytes / 1048576).toFixed(1) + ' MB');
if (bad) { console.error(bad + ' problem(s)'); process.exit(1); }
console.log('unit models ok:', index.length, 'models, every unit and summon has one');
