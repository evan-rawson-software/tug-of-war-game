// Checks the Blender unit models the battles draw (src/unit-models-core.js reads them; src/unit-models.js draws them):
// every unit and summon has a model, full and light; each one reads, is rigidly bound, has its four actions, stands on
// the ground facing +Z, and its light copy moves exactly like the full one; and the attack clip's hit frame lands on
// the tick the battle deals the damage, for every unit at its own attack speed. The same checks run on every Warband
// model already in assets/units/v2/ (the second art set, being made; see docs/art-sets.md), with its meta json, its
// optional fifth action (ability) and its own hit frames. The seven Classic units whose abilities have a
// body move have a fifth clip, 'ability', short, with finite poses and no foot through the ground. Run: node tests/unit-models.js
const fs = require('fs'), path = require('path');
const C = require('../src/unit-models-core.js'), D = require('../src/data.js');
// TOW_UNITS_DIR: check another copy of assets/units (a scratch tree, while models are being made)
const DIR = process.env.TOW_UNITS_DIR || path.join(__dirname, '..', 'assets', 'units');
let bad = 0;
const fail = (...a) => { bad++; console.error('FAIL', ...a); };

// every unit name in the data maps to a model
const index = JSON.parse(fs.readFileSync(path.join(DIR, 'index.json'), 'utf8')).map(e => e.slug);
// units made only in Warband (the Beastkin and the Automata): v2/index.json
const onlyV2 = {};
if (fs.existsSync(path.join(DIR, 'v2', 'index.json'))) for (const e of JSON.parse(fs.readFileSync(path.join(DIR, 'v2', 'index.json'), 'utf8'))) onlyV2[e.slug] = e;
const units = {};
for (const b of D.BUILDINGS) if (b.unit) units[b.unit.name] = b.unit;
for (const k in D.SUMMONS) units[D.SUMMONS[k].name] = D.SUMMONS[k];
// the units of the six spawners that replaced the economy buildings (2026-12-19) wait for their Blender models; until a model is
// in assets/units/index.json the battle draws them with their drawn-in-code look (units3d.js LOOKS), so a missing one is a note
const PENDING = new Set(['Thunder Rider', 'Paladin', 'Firebrand', 'Earthshaker', 'Frost Wolf', 'Shade Imp']);
for (const name in units) {
  const s = C.slugOf(name);
  if (PENDING.has(name) && !index.includes(s)) { console.log('note:', name, 'has no Blender model yet (drawn in code until then)'); continue; }
  if (onlyV2[s]) { if (!fs.existsSync(path.join(DIR, 'v2', 'lod', s + '.glb'))) fail(name, 'has no Warband model, and no Classic one to fall back on'); continue; }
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
const unitOf = slug => units[Object.keys(units).find(n => C.slugOf(n) === slug)] || (onlyV2[slug] && { kind: onlyV2[slug].kind, ivl: 1 });
// one model (full or light) on its own: rigid, painted, team cloth, sane bones and poses, on the ground, a sane height,
// and (archers and siege engines) a bone for its shots to leave from
function checkOne(slug, nm, m) {
  if (m.mixed) fail(slug, nm, m.mixed + ' vertices are not bound to a single bone');
  if (!m.image || !/jpeg|png/.test(m.image.mime)) fail(slug, nm, 'no texture');
  if (!m.mat.some(v => v === 1)) fail(slug, nm, 'no team cloth');
  if (m.nB > 255) fail(slug, nm, 'too many bones');
  if (!m.frames.every(Number.isFinite)) fail(slug, nm, 'a pose is not a number');
  const u = unitOf(slug.replace(/^Warband /, '')), flyer = u && u.kind === 'flying';
  if (!flyer && Math.abs(m.box.lo[1]) > (/^Warband/.test(slug) ? 0.15 : 0.12)) fail(slug, nm, 'does not stand on the ground at rest', m.box.lo[1]);
  if (!(m.top > 0.8 && m.top < 4.6)) fail(slug, nm, 'odd height', m.top);
  if (m.bone.some(b => b >= m.nB)) fail(slug, nm, 'a vertex names a missing bone');
  if (m.index.some(i => i >= m.bone.length)) fail(slug, nm, 'an index past the vertices');
  if (u && (u.kind === 'ranged' || u.kind === 'siege') && m.launch < 0) fail(slug, nm, 'has no bone for its shots to leave from (one of arrow, load, flash, barrel, tip)');
  if (!(m.hit > 0 && m.hit <= m.clips.attack.dur)) fail(slug, nm, 'hit frame outside the attack', m.hit);
  if (!(m.abilityHit >= 0 && m.abilityHit <= m.clips[m.abilityClip].dur)) fail(slug, nm, 'ability key frame outside its clip', m.abilityHit);
}

const rows = []; let lodBytes = 0, fullBytes = 0;
for (const slug of index) {
  const full = fs.readFileSync(path.join(DIR, slug + '.glb')), lite = fs.readFileSync(path.join(DIR, 'lod', slug + '.glb'));
  fullBytes += full.length; lodBytes += lite.length;
  let F, L;
  try { F = C.build(full, slug); L = C.build(lite, slug); } catch (e) { fail(slug, 'does not read:', e.message); continue; }
  checkOne(slug, 'full', F); checkOne(slug, 'light', L);
  if (L.tris > 3200) fail(slug, 'light model has', L.tris, 'triangles');
  if (lite.length > 600 * 1024) fail(slug, 'light model is', lite.length, 'bytes');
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
  sameMoves(slug, F, L);
  timing(slug, L);
  rows.push([slug, F.tris, L.tris, Math.round(lite.length / 1024), Math.round(full.length / 1024), F.top.toFixed(2), F.stride.toFixed(2), (L.hit * C.FPS).toFixed(0) + '/' + Math.round(L.clips.attack.dur * C.FPS), L.launch >= 0 ? L.boneNames[L.launch] : '']);
}
// the light copy has the same actions and moves the same: every bone's origin on every frame within 2 cm
function sameMoves(slug, F, L) {
  for (const a of C.ACTIONS.concat(C.OPTIONAL)) {
    if (!!F.clips[a] !== !!L.clips[a]) { fail(slug, a, F.clips[a] ? 'is in the full model but not the light one' : 'is in the light model but not the full one'); continue; }
    if (F.clips[a] && F.clips[a].n !== L.clips[a].n) fail(slug, a, 'has', F.clips[a].n, 'frames in full,', L.clips[a].n, 'in light');
  }
  if (F.rows !== L.rows) return;
  let worst = 0;
  for (let b = 0; b < F.nB; b++) {
    const lb = L.boneNames.indexOf(F.boneNames[b]); if (lb < 0) { fail(slug, 'light model lacks bone', F.boneNames[b]); continue; }
    for (let r = 0; r < F.rows; r++) for (let c = 0; c < 3; c++) worst = Math.max(worst, Math.abs(F.origin[(r * F.nB + b) * 3 + c] - L.origin[(r * L.nB + lb) * 3 + c]));
  }
  if (worst > 0.02) fail(slug, 'light model moves differently from the full one by', worst.toFixed(3), 'm');
}
// timing and facing, on the model the battles draw
function timing(slug, L) {
  // faces +Z: a two-legged unit's feet point forward from the ankle (the toes are further along +Z than the bone)
  // (a flyer's head is ahead of its body instead)
  const fb = L.boneNames.indexOf('foot_L'), kindOf = unitOf(slug).kind;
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
  const u = unitOf(slug);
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
}
console.log('model               tris full  light  light KB  full KB  top m  stride m  hit/frames  ability  shot from');
for (const r of rows) console.log(r[0].padEnd(20) + String(r[1]).padStart(9) + String(r[2]).padStart(7) + String(r[3]).padStart(10) + String(r[4]).padStart(9) + r[5].padStart(7) + r[6].padStart(10) + r[7].padStart(12) + String(r[9]).padStart(9) + '  ' + r[8]);
console.log('light models', (lodBytes / 1048576).toFixed(1) + ' MB in all; full models', (fullBytes / 1048576).toFixed(1) + ' MB');

// ---------- Warband (assets/units/v2/): every model already there ----------
// The set is being made, so a unit with no Warband files yet is fine (the game draws its Classic model). What is there
// must work: a model the game would load (it has its meta json) must read and pass every check above. A model without
// its meta yet is a note (the game does not load it), and so is a missing light copy (the battles draw the full one).
const V2 = path.join(DIR, 'v2'), ls = d => fs.existsSync(d) ? fs.readdirSync(d) : [];
const v2 = [...new Set([...ls(V2), ...ls(path.join(V2, 'lod'))].filter(f => f.endsWith('.glb')).map(f => f.slice(0, -4)))].sort();
const wrows = [];
for (const slug of v2) {
  if (!index.includes(slug) && !onlyV2[slug]) { console.log('note: Warband model', slug, 'is not a unit of the Classic set (the game will not load it)'); continue; }
  const fp = path.join(V2, slug + '.glb'), lp = path.join(V2, 'lod', slug + '.glb'), mp = path.join(V2, 'meta', slug + '.json');
  if (!fs.existsSync(mp)) { console.log('note: Warband', slug, 'has no meta json yet (the game shows its Classic model until it has)'); continue; }
  let meta;
  try { meta = JSON.parse(fs.readFileSync(mp, 'utf8')); } catch (e) { fail('Warband', slug, 'meta json does not read:', e.message); continue; }
  if (meta.slug != null && meta.slug !== slug) fail('Warband', slug, 'meta json names', meta.slug);
  const got = {};
  for (const [nm, p] of [['full', fp], ['light', lp]]) {
    if (!fs.existsSync(p)) continue;
    let m; try { m = C.build(fs.readFileSync(p), slug, meta); } catch (e) { fail('Warband', slug, nm, 'does not read:', e.message); continue; }
    got[nm] = m; checkOne('Warband ' + slug, nm, m);
    // the meta's frame counts and hit frames match the model
    for (const a in meta.actions || {}) if (m.clips[a] && Math.abs(meta.actions[a] - (m.clips[a].n - 1)) > 1) fail('Warband', slug, nm, a, 'has', m.clips[a].n - 1, 'frames, the meta says', meta.actions[a]);
    if (meta.actions && meta.actions.ability != null && !m.clips.ability) fail('Warband', slug, nm, 'the meta lists an ability action the model lacks');
    if (typeof meta.hit === 'number' && Math.abs(m.hit * C.FPS - meta.hit) > 0.5) fail('Warband', slug, nm, 'hit frame', meta.hit, 'is past the attack');
    if (m.clips.ability && m.clips.ability.n < 2) fail('Warband', slug, nm, 'ability clip is empty');
  }
  if (!got.full) { console.log('note: Warband', slug, got.light ? 'has a light copy but no full model' : 'did not read'); }
  if (got.light) {
    if (got.light.tris > 3200) fail('Warband', slug, 'light model has', got.light.tris, 'triangles');
    if (fs.statSync(lp).size > 700 * 1024) fail('Warband', slug, 'light model is', fs.statSync(lp).size, 'bytes');
    if (got.full) sameMoves('Warband ' + slug, got.full, got.light);
  } else if (got.full) console.log('note: Warband', slug, 'has no light copy yet (the battles draw its full model)');
  const drawn = got.light || got.full; if (!drawn) continue;
  timing(slug, drawn);
  // about as tall as its Classic model (the battle is laid out around those heights)
  if (!onlyV2[slug]) try { const old = C.build(fs.readFileSync(path.join(DIR, 'lod', slug + '.glb')), slug); if (Math.abs(drawn.top / old.top - 1) > 0.15) console.log('note: Warband', slug, 'stands', drawn.top.toFixed(2), 'm, Classic', old.top.toFixed(2), 'm'); } catch (e) { /* the Classic check reports it */ }
  wrows.push([slug, got.full ? got.full.tris : 0, got.light ? got.light.tris : 0, drawn.top.toFixed(2), (drawn.hit * C.FPS).toFixed(0) + '/' + Math.round(drawn.clips.attack.dur * C.FPS),
    drawn.clips.ability ? (drawn.abilityHit * C.FPS).toFixed(0) + '/' + Math.round(drawn.clips.ability.dur * C.FPS) : '(attack)', drawn.nB, drawn.launch >= 0 ? drawn.boneNames[drawn.launch] : '']);
}
if (wrows.length) {
  console.log('Warband            tris full  light  top m    hit  ability  bones  shot from');
  for (const r of wrows) console.log(r[0].padEnd(20) + String(r[1]).padStart(7) + String(r[2]).padStart(7) + r[3].padStart(7) + r[4].padStart(7) + r[5].padStart(9) + String(r[6]).padStart(7) + '  ' + r[7]);
}
console.log('Warband models:', wrows.length, 'of', index.length + Object.keys(onlyV2).length, 'units ready (the rest draw their Classic model)');
if (bad) { console.error(bad + ' problem(s)'); process.exit(1); }
console.log('unit models ok:', index.length, 'models, every unit and summon has one');
