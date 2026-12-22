// Co-op battles: 2 to 4 random-buying bots share one lane and one tower against one enemy base each.
const D = require('../src/data.js'); const G = require('../src/sim.js');
function bot(st, si, r, ids) {
  const side = st.sides[si];
  if (st.round > 1 && r() < 0.5) G.upgradeMine(st, si);
  if (r() < 0.1) G.upgradeTower(st, si);
  for (let k = 0; k < 20; k++) {
    const id = ids[Math.floor(r() * ids.length)], def = G.DEF[id];
    if (side.gold < def.cost) continue;
    let done = false;
    for (let t = 0; t < G.turns(def) && !done; t++) for (let y = 0; y < G.CFG.gridH && !done; y++) for (let x = 0; x < G.CFG.gridW && !done; x++) if (G.canPlace(side, def, x, y, t)) { G.place(st, si, id, x, y, t); done = true; }
  }
  for (const b of side.placed.slice()) if (r() < 0.3) G.upgrade(st, si, b.uid, r() < 0.5 ? 'A' : 'B'); // a random path at level 4
}
for (const n of [2, 3, 4]) {
  let wins = [0, 0], rounds = [], maxU = 0, slow = 0;
  for (let seed = 1; seed <= 20; seed++) {
    let a = seed * 99991 + n; const r = () => { a = (a * 1664525 + 1013904223) >>> 0; return a / 4294967296; };
    const pick = () => D.BUILDINGS.map(b => b.id).sort(() => r() - 0.5).slice(0, 6);
    const ids = [pick()], coop = [];
    for (let k = 1; k < n; k++) { const x = pick(); ids.push(x); coop.push({ ids: x, enemy: G.rollEnemy(seed * 31 + k) }); }
    const st = G.newBattle(ids[0], G.rollEnemy(seed), { coop });
    if (st.sides.length !== 2 * n || st.laneHalf <= D.CFG.laneHalf) throw new Error('co-op setup');
    let guard = 0;
    while (st.phase !== 'over' && st.round < 60) {
      for (let k = 0; k < n; k++) bot(st, 2 * k, r, ids[k]);
      G.startRound(st);
      const t0 = Date.now(); let ticks = 0;
      while (st.phase === 'combat') {
        G.tick(st, 0.05); ticks++; maxU = Math.max(maxU, st.units.length); if (++guard > 2e6) throw new Error('stuck');
        for (const u of st.units) if (Math.abs(u.lat) > st.laneHalf + 1e-6 || u.owner == null || st.sides[u.owner].team !== u.side) throw new Error('unit outside lane or wrong owner');
      }
      slow = Math.max(slow, (Date.now() - t0) / ticks);
      for (const s of st.sides) if (s.idx > 1 && (s.towerLvl || s.towerHp !== D.CFG.towerHp)) throw new Error('only the leads hold towers');
    }
    if (st.phase === 'over') wins[st.winner]++;
    for (let k = 0; k < n; k++) for (const b of st.sides[2 * k].placed) if (b.level >= D.CFG.pathLevel && !b.path) throw new Error('co-op player building with no path');
    rounds.push(st.round);
    for (const s of st.sides) if (!isFinite(s.gold) || !isFinite(s.towerHp)) throw new Error('NaN side');
    for (let k = 0; k < n; k++) if (!st.sides[2 * k].placed.length || !st.sides[2 * k + 1].placed.length) throw new Error('a base never built');
  }
  console.log(`${n} players: player wins ${wins[0]} enemy wins ${wins[1]}; rounds avg ${(rounds.reduce((a, b) => a + b, 0) / rounds.length).toFixed(1)}; max units ${maxU}; worst ms per tick ${slow.toFixed(2)}`);
}
console.log('co-op battle checks held');
