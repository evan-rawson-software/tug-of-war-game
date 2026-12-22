// The tower outranges every unit (Evan, first playtest): no building, path, level, neighbour or relic lets a unit hit a
// tower from outside its fire, and a path that says how far it grows says so truthfully.  node tests/range.js
const D = require('../src/data.js'), G = require('../src/sim.js'), CFG = D.CFG, MAX = CFG.towerRng - CFG.rangeGap;
let bad = 0, checked = 0; const fail = m => { bad++; console.error('FAIL ' + m); };
if (!(MAX < CFG.towerRng)) fail('the cap is not short of the tower');
for (const k in D.SUMMONS) if (D.SUMMONS[k].rng > MAX) fail(k + ' reaches ' + D.SUMMONS[k].rng);
const auras = D.BUILDINGS.filter(b => b.kind === 'aura');
for (const def of D.BUILDINGS.filter(b => b.kind === 'spawner')) for (const path of ['A', 'B']) {
  const at = L => {
    const st = G.newBattle([def.id].concat(auras.map(a => a.id)).slice(0, 6), G.rollEnemy(1), {}), side = st.sides[0];
    side.gold = 1e9; side.rules = { skyhook: true, pennant: true };
    const b = { uid: 1, def: G.DEF[def.id], level: L, path: L >= CFG.pathLevel ? path : null, x: 0, y: 0, rot: 0, placedRound: 1 };
    side.placed.push(b); checked++;
    return G.effectiveSpec(side, b).rng;
  };
  for (let L = 1; L <= 30; L++) if (at(L) > MAX) fail(`${def.name} ${path} at level ${L} reaches ${at(L)}, the tower ${CFG.towerRng}`);
  const p = def.paths[path];
  if (at(CFG.pathLevel) > at(CFG.pathLevel - 1)) { // a path that raises range: growTo is the level where it stops growing
    let top = CFG.pathLevel; while (at(top + 1) > at(top)) top++;
    if (p.growTo !== top) fail(`${def.name}, ${p.name}: its range stops growing at level ${top}, the card says ${p.growTo}`);
  } else if (p.growTo) fail(`${def.name}, ${p.name}: growTo without a range to cap`);
}
// in a battle: level 12 archers on the lane are capped too, for both sides
const st = G.newBattle(['e_storm'], G.rollEnemy(3), {}); st.sides[0].gold = 1e9;
const x = G.DEF.e_storm; let put = null;
for (let y = 0; y < CFG.gridH && !put; y++) for (let c = 0; c < CFG.gridW && !put; c++) if (G.canPlace(st.sides[0], x, c, y, 0)) put = G.place(st, 0, 'e_storm', c, y, 0) || st.sides[0].placed[0];
const b = st.sides[0].placed[0]; b.level = 12; b.path = 'B'; G.startRound(st);
const mine = st.units.filter(u => u.side === 0); if (!mine.length) fail('no archers on the lane');
if (st.units.some(u => u.rng > MAX)) fail('a unit on the lane reaches past the cap');
if (bad) process.exit(1);
console.log(`range: ${checked} specs, none reaches past ${MAX} (tower ${CFG.towerRng})`);
