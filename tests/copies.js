// One placement for each copy you own, and stat rolls (Evan, 2026-12-21). Run: node tests/copies.js
const D = require('../src/data.js'), G = require('../src/sim.js'), Run = require('../src/run.js');
const assert = (c, m) => { if (!c) throw new Error(m); };
const near = (a, b) => Math.abs(a - b) < 1e-9;
const run = Run.newRun(5); run.pool = []; run.phase = 'map';
const B = id => D.BUILDINGS.find(b => b.id === id), S = 'h_fire', A = 'h_shadow';
let k = 0; const own = (id, roll, extra) => run.pool.push(Object.assign({ key: 'c' + (++k), id, head: 0, faction: B(id).faction, element: B(id).element }, roll ? { roll } : {}, extra));
own(S); own(S); own(S, [40, -40]); own(S, [40, -40], { head: 2 }); own(S, null, { faction: 'Orcs' }); own(A, [-40, -40]); own('h_earth');
// every copy is its own building in battle, and its id says everything about it
const defs = Run.battleDefs(run.pool), ids = defs.map(d => d.id);
assert(new Set(ids).size === ids.length && ids[0] === S, 'copies told apart: ' + ids);
const was = JSON.stringify(defs); for (const id of Object.keys(G.DEF)) if (id.includes('#')) delete G.DEF[id];
assert(JSON.stringify(ids.map(Run.defForId)) === was, 'ids read back the same on a fresh page');
for (const bad of ['h_fire#-#Humans#Fire#41_0', 'h_fire#-#Humans#Fire#3_0', 'h_fire#-#Humans#Fire#10', 'h_fire#-#Humans#Fire#1e1_0', 'h_shadow#-#Humans#Shadow#5', 'h_fire#-#Humans#Fire##1', 'h_fire#-#Humans#Fire##x', 'h_fire#-#Humans#Fire#NaN_0'])
  assert(!Run.defForId(bad), 'refused: ' + bad);
const u = B(S).unit, d2 = Run.defForId(ids[2]);
assert(near(d2.unit.hp, u.hp * 1.4) && near(d2.unit.dmg, u.dmg * 0.6) && d2.unit.ivl === u.ivl && d2.cost === B(S).cost && B(S).unit.hp === u.hp, 'a roll changes health and damage only');
// a battle: each copy goes down once, the price climbs over copies, and selling hands the copy back
const spot = (sd, d) => { for (let r = 0; r < G.turns(d); r++) for (let y = 0; y < G.CFG.gridH; y++) for (let x = 0; x < G.CFG.gridW; x++) if (G.canPlace(sd, d, x, y, r)) return [x, y, r]; return null; };
const st = G.newBattle(ids, G.rollEnemy(3), { player: { head: { [ids[3]]: 2 } } }), side = st.sides[0]; side.gold = 1e5;
for (let y = 0; y < G.CFG.gridH; y++) for (let x = 0; x < G.CFG.gridW; x++) side.unlocked[x + ',' + y] = true; // the whole base is open, so every shape finds room
const put = id => { const p = spot(side, G.DEF[id]); return p && G.place(st, 0, id, p[0], p[1], p[2]); };
const b0 = put(ids[0]); assert(b0 && !put(ids[0]) && G.usedUp(side, G.DEF[ids[0]]) && !G.usedUp(side, G.DEF[ids[1]]), 'one placement for each copy');
assert(G.cost(side, G.DEF[ids[1]]) === Math.round(B(S).cost * (1 + D.CFG.copyStep)), 'the second copy costs more');
put(ids[1]); const b3 = put(ids[3]);
assert(b3 && b3.level === 3, 'a head start goes to its own copy');
assert(side.counts.Humans === 1 && side.counts.Fire === 1, 'copies count once for bonuses');
// levels grow a rolled building in step: the roll stays the same share at every level
const s1 = G.effectiveSpec(side, b3, 1), s5 = G.effectiveSpec(side, b3, 5), p1 = G.effectiveSpec(side, side.placed.find(b => b.def.id === ids[1]), 1), p5 = G.effectiveSpec(side, side.placed.find(b => b.def.id === ids[1]), 5);
assert(near(s1.hp / p1.hp, 1.4) && near(s5.hp / p5.hp, 1.4) && near(s5.dmg / p5.dmg, 0.6), 'a roll holds at every level');
G.sell(st, 0, b3.uid); assert(put(ids[4]) && side.counts.Orcs === 1 && side.counts.Fire === 1 && side.counts.Humans === 1, 'a retagged copy counts for its new tag');
assert(G.sell(st, 0, b0.uid) && put(ids[0]), 'a sold copy can be placed again');
assert(near(G.supRoll(G.DEF[ids[5]]), 0.6) && G.supRoll(B(A)) === 1, 'an aura rolls the damage it adds');
// rolls are spread evenly over the whole range
const seen = {}; let n = 0; for (let s = 1; s <= 400; s++) for (const it of Run.newRun(s).shop.items) for (const x of it.roll) { seen[x] = (seen[x] || 0) + 1; n++; }
// how good a roll is: the seven ranks, and how often each turns up over every pair of rolls
const M = Run.RUN_CFG.rollMax, K = Run.RUN_CFG.rollStep, odds = [0, 0, 0, 0, 0, 0, 0]; for (let a = -M; a <= M; a += K) for (let b = -M; b <= M; b += K) odds[Run.rollRank([a, b])]++;
assert(odds.join() === '36,69,79,60,35,9,1', 'rank odds ' + odds);
assert(Run.rollRank(null) === 2 && Run.rollRank([M, M]) === 6 && Run.rollRank([-M, -M]) === 0 && Run.statRank(M) === 5 && Run.statRank(0) === 2 && Run.statRank(-M) === 0, 'ranks');
assert(Run.offerDef(S, [40, 0]).unit.hp === u.hp * 1.4 && Run.offerDef(S, [0, 0]).id === S, 'a card on offer shows its rolled numbers');
const steps = 2 * Run.RUN_CFG.rollMax / Run.RUN_CFG.rollStep + 1;
assert(Object.keys(seen).length === steps && Object.values(seen).every(c => c > n / steps * 0.7 && c < n / steps * 1.3), 'even rolls ' + JSON.stringify(seen));
console.log('copies and rolls checks held');
