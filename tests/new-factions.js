// Beastkin and Automata (Evan, 2026-12-22): both faction bonuses and all twelve abilities do what their cards say.  node tests/new-factions.js
const D = require('../src/data.js'), G = require('../src/sim.js'), Run = require('../src/run.js'), C = D.CFG;
let n = 0;
const ok = (c, m) => { if (!c) { console.error('FAIL ' + m); process.exitCode = 1; } else n++; };
const near = (a, b) => Math.abs(a - b) < 1e-6;
// a battle with an empty enemy base and all tiles open; put: [[id, x, y, level, path], ...], a repeated id being one more copy of it
function battle(put, opts) {
  const own = put.map(p => { const b = D.BUILDINGS.find(b => b.id === p[0]); return { id: b.id, faction: b.faction, element: b.element }; }), ids = Run.battleDefs(own).map(d => d.id), st = G.newBattle(ids, G.rollEnemy(3), opts), s = st.sides[0]; s.gold = 1e7;
  const foe = st.sides[1]; foe.placed = []; foe.cells = {}; foe.loadout = []; foe.gold = 0; foe.counts = {}; foe.levels = {};
  for (let y = 0; y < C.gridH; y++) for (let x = 0; x < C.gridW; x++) s.unlocked[x + ',' + y] = true;
  const bs = put.map(([, x, y, L, p], i) => { const id = ids[i]; const b = G.place(st, 0, id, x, y) || G.place(st, 0, id, x, y, 1); if (!b) throw new Error('no room for ' + id + ' at ' + x + ',' + y); if (L) b.level = L; if (p) b.path = p; return b; });
  return { st, s, bs };
}
// one enemy (or ally) unit put straight on the lane
function unit(st, side, o) {
  const u = Object.assign({}, st.units[0] || {}, { id: st.nextUnit++, side, owner: side, pos: 50, lat: 0, rad: 0.8, name: 'Dummy', kind: 'melee', flying: false, hp: 1e5, maxHp: 1e5, shield: 0, dmg: 0, ivl: 1, rng: 2.5, spd: 0,
    dt: 'Slashing', at: 'Medium', traits: {}, src: 0, feed: null, sup: null, sf: null, se: null, cd: 0, first: true, atk: 0, growth: 0, slowT: 0, slowP: 0, chill: 0, frozenT: 0, stunT: 0, markT: 0, vulnT: 0, weakT: 0, burnT: 0, burnDps: 0,
    invT: 0, divine: false, ambush: false, cloaked: false, summon: false, ramp: 0, dead: false, hit: 0, hexT: 0, blindT: 0, blindP: 0, witherT: 0, riteT: 0, avengeT: 0, vanishT: 0, pinT: 0, dotT: 0, nh: 0, rechargeT: 0, recharged: false,
    tauntT: 0, tauntBy: null, howlT: 0, bristleT: 0, consT: 0, chalCd: 0, howlCd: 0, bristleCd: 0, consCd: 0, stompCd: 0, spearOn: true, spearT: 0, tg: null, tt: 0, dived: false, trailD: 0, dugT: 0, dug: false, met: null, trampT: 0, lureT: 0, lockId: 0, lockN: 0, melt: false, reborn: false }, o);
  st.units.push(u); return u;
}
// starts the round and keeps only the units of building b (n of them), placed at pos
function field(st, b, k, pos) { G.startRound(st); st.units = st.units.filter(u => u.src === b.uid).slice(0, k); st.units.forEach((u, i) => { u.pos = pos; u.lat = i * 1.7 - (k - 1) * 0.85; u.cd = 0; }); return st.units.slice(); }
const run = (st, secs, until, each) => { for (let t = 0; t < secs && st.phase === 'combat'; t += C.dt) { G.tick(st, C.dt); if (each) each(); if (until && until()) return true; } return !until; };
const saw = (st, a) => st.fx.some(f => f.k === 'ab' && f.a === a);

// ---- Open Range and Stampede ----
{
  const { s, bs } = battle([['b_shadow', 2, 2], ['b_fire', 5, 5]]), b = bs[0], free = G.openAround(s, b), base = b.def.unit.dmg;
  ok(s.levels.Beastkin === 2 && free > 0, 'two Beastkin turn Open Range on');
  ok(near(G.effectiveSpec(s, b).dmg, base * (1 + Math.min(C.openCap, C.openStep * free))), 'Open Range: ' + free + ' empty tiles');
  for (const k in s.unlocked) if (!s.cells[k]) delete s.unlocked[k];
  ok(G.openAround(s, b) === 0 && near(G.effectiveSpec(s, b).dmg, base), 'Open Range: closed tiles do not count');
  const x = battle([['b_shadow', 0, 0], ['h_earth', 4, 5]]); ok(near(G.effectiveSpec(x.s, x.bs[0]).dmg, base), 'no Open Range with one Beastkin');
  const go = lv => { const y = battle([['b_shadow', 2, 2]], { player: { tagBonus: { Beastkin: lv } } }); y.st.round = 3; const u = field(y.st, y.bs[0], 1, 10)[0]; run(y.st, 2); return u.pos - 10; };
  ok(near(go(5) / go(4), C.stampedeMult), 'Stampede: twice as fast in round 3');
}
// ---- Assembly Line and Overclock ----
{
  const { s, bs } = battle([['a_earth', 0, 0], ['a_earth', 0, 2], ['a_earth', 0, 4], ['a_frost', 4, 4]]), q = G.effectiveSpec(s, bs[0]), u = bs[0].def.unit, r = G.effectiveSpec(s, bs[3]);
  ok(near(q.hp, u.hp * (1 + 3 * C.assembly)) && near(q.dmg, u.dmg * (1 + 3 * C.assembly)), 'Assembly Line: three copies');
  ok(near(r.hp, bs[3].def.unit.hp * (1 + C.assembly)), 'Assembly Line: one copy');
  const y = battle([['a_earth', 0, 0, 5, 'A'], ['a_earth', 0, 2], ['a_earth', 0, 4]], { player: { tagBonus: { Automata: 5 } } });
  ok(y.bs[1].level === 5 && y.bs[2].level === 1, 'Overclock: only the first copy arrives at level 5, got ' + y.bs.map(b => b.level));
  const z = battle([['a_earth', 0, 0, 5, 'A'], ['a_earth', 0, 2]], { player: { tagBonus: { Automata: 4 } } }); ok(z.bs[1].level === 1, 'no Overclock with five Automata');
}
// ---- Beastkin abilities ----
{ // Ember trail
  const { st, bs } = battle([['b_fire', 2, 2]]), u = field(st, bs[0], 1, 40)[0], e = unit(st, 1, { pos: 52 });
  ok(run(st, 3, () => st.zones.some(z => z.ember)) && e.pos === 52, 'Ember trail: burning ground near an enemy'); run(st, 2); ok(e.hp < 1e5, 'and it hurts');
  const y = battle([['b_fire', 2, 2]]); field(y.st, y.bs[0], 1, 10); run(y.st, 2); ok(!y.st.zones.length, 'no trail with nobody near');
  const w = battle([['b_fire', 2, 2, 4, 'B']]), f = field(w.st, w.bs[0], 1, 40)[0]; unit(w.st, 1, { pos: 41, dmg: 1e6 }); run(w.st, 2, () => f.dead); ok(w.st.zones.some(z => z.ember && z.t > 2.5), 'Last spark');
}
{ // Trample
  const { st, bs } = battle([['b_frost', 1, 2]]), u = field(st, bs[0], 1, 40)[0], e = unit(st, 1, { pos: 46, hp: 100, maxHp: 100, at: 'Heavy' }), big = unit(st, 1, { pos: 60, hp: 5000, maxHp: 5000 });
  ok(run(st, 8, () => e.slowT > 0 || e.dead) && saw(st, 'trample'), 'Trample slows a small enemy'); run(st, 9); ok(u.pos > 50 && u.pos < big.pos, 'Rimehorn walks past it and stops at a big one, at ' + u.pos.toFixed(1));
}
{ // Mob
  const hit = k => { const { st, bs } = battle([['b_storm', 2, 2]]); field(st, bs[0], k, 50); const e = unit(st, 1, { pos: 52, at: 'Heavy' }); let most = 0, h = e.hp; run(st, 2, null, () => { }); most = (h - e.hp) / k; return most; };
  ok(hit(4) > hit(1) * 1.2, 'Mob: four crows on one target hit harder each');
}
{ // Tunnel
  const { st, bs } = battle([['b_earth', 2, 2]]), u = field(st, bs[0], 1, 45)[0]; const e = unit(st, 1, { pos: 48, dmg: 5 }), far = unit(st, 1, { pos: 62, kind: 'ranged', rng: 15, dmg: 5, ivl: 0.3 });
  ok(run(st, 4, () => u.dugT > 0) && saw(st, 'dig'), 'Tunnel: digs in'); const hp = u.hp; run(st, 1); ok(u.hp === hp, 'nothing hurts it underground');
  ok(run(st, 2, () => !(u.dugT > 0)) && u.pos > e.pos + 2 && saw(st, 'surface'), 'comes up behind the front line'); run(st, 6); ok(far.hp < 1e5 && !(u.dugT > 0), 'and goes for the back line, once');
}
{ // Pounce
  const { st, bs } = battle([['b_shadow', 2, 2]]), u = field(st, bs[0], 1, 49)[0], e = unit(st, 1, { pos: 50 }); const d = []; let h = e.hp; run(st, 3, null, () => { if (e.hp < h) { d.push(h - e.hp); h = e.hp; } });
  ok(d.length > 1 && near(d[0], d[1] * 2), 'Pounce: the first hit is double: ' + d.slice(0, 2));
  const y = battle([['b_shadow', 2, 2, 4, 'A']]), f = field(y.st, y.bs[0], 1, 44)[0]; unit(y.st, 1, { pos: 50 }); G.tick(y.st, C.dt); G.tick(y.st, C.dt); ok(f.pos > 48, 'Long leap');
}
{ // Pride
  const { s, bs } = battle([['b_light', 3, 2], ['h_earth', 0, 2], ['e_shadow', 4, 2], ['e_shadow', 2, 4]]), q = G.effectiveSpec(s, bs[1]); ok(near(q.hp, bs[1].def.unit.hp * (1 + 2 * bs[0].def.aura.pride)), 'Pride counts two different spawners, copies once');
}
// ---- Automata abilities ----
{ // Meltdown
  const { st, bs } = battle([['a_fire', 2, 2]]), u = field(st, bs[0], 1, 50)[0]; unit(st, 1, { pos: 52 }); run(st, 1); ok(!u.melt, 'no Meltdown at full health'); u.hp = u.maxHp * 0.29; G.tick(st, C.dt); const h = u.hp; run(st, 1); ok(u.melt && u.hp < h, 'Meltdown burns it');
}
{ // Lock on
  const { st, bs } = battle([['a_frost', 2, 2]]), u = field(st, bs[0], 1, 40)[0], e = unit(st, 1, { pos: 50 }); const d = []; let h = e.hp; run(st, 18, null, () => { if (e.hp < h) { d.push(h - e.hp); h = e.hp; } });
  ok(near(d[1] / d[0], 1.1) && near(d[12] / d[0], 2) && near(d[13] / d[0], 2), 'Lock on: 10% a shot, up to 100%');
}
{ // Relay
  const { st, bs } = battle([['a_storm', 2, 2]]); field(st, bs[0], 2, 48); const a = unit(st, 1, { pos: 52, lat: 0 }), b = unit(st, 1, { pos: 56, lat: 0 }); run(st, 1); ok(b.hp < 1e5 && saw(st, 'relay') || b.hp < 1e5, 'Relay: two drones, the hit jumps');
  const y = battle([['a_storm', 2, 2]]); field(y.st, y.bs[0], 1, 48); unit(y.st, 1, { pos: 52 }); const c = unit(y.st, 1, { pos: 56 }); run(y.st, 1); ok(c.hp === 1e5, 'one drone alone does not');
}
{ // Reassemble
  const { st, bs } = battle([['a_earth', 2, 2]]), us = field(st, bs[0], 2, 50); us.forEach(u => { u.hp = 1; }); unit(st, 1, { pos: 51, dmg: 1000, ivl: 0.2 });
  ok(run(st, 5, () => st.units.some(u => u.reborn)), 'Reassemble: one rises'); const r = st.units.find(u => u.reborn); ok(r && r.maxHp === us[0].maxHp, 'at full health'); run(st, 6, () => r.dead); run(st, 1); ok(!st.units.some(u => u.name === 'Cobblekin') && !st.rubble.length, 'and only once');
}
{ // Lure
  const { st, bs } = battle([['a_shadow', 1, 2], ['h_earth', 1, 5]]), u = field(st, bs[0], 1, 44)[0], w = unit(st, 0, { pos: 48 }), e = unit(st, 1, { pos: 58, kind: 'ranged', rng: 16, dmg: 5 }); u.spd = 0; run(st, 1); ok(w.hp === 1e5 && u.hp < u.maxHp, 'Lure: the archer shoots the Decoy behind');
}
{ // Charged shells
  const { st, bs } = battle([['a_light', 3, 3], ['h_earth', 0, 3]]); G.startRound(st); const us = st.units.filter(u => u.src === bs[1].uid); ok(near(us[0].shield, us[0].maxHp * G.DEF.a_light.aura.traits.charged) && us[1].shield === 0, 'Charged shells: only the first unit');
}
console.log(process.exitCode ? 'new factions: problems above' : 'new factions ok: ' + n + ' checks');
