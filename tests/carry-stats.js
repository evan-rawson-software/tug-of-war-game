const D = require('../src/data.js'); const G = require('../src/sim.js');
function bot(st, r, ids) {
  const side = st.sides[0];
  if (st.round > 1 && r() < 0.4) G.upgradeMine(st, 0);
  for (let k = 0; k < 20; k++) {
    const id = ids[Math.floor(r() * ids.length)], def = G.DEF[id];
    if (side.gold < G.cost(side, def)) continue;
    let done = false;
    for (let t = 0; t < G.turns(def) && !done; t++) for (let y = 0; y < G.CFG.gridH && !done; y++) for (let x = 0; x < G.CFG.gridW && !done; x++) if (G.canPlace(side, def, x, y, t)) { G.place(st, 0, id, x, y, t); done = true; }
  }
  for (const b of side.placed.slice()) if (r() < 0.3) G.upgrade(st, 0, b.uid);
}
let shares = [], hpLeft = [], byDef = {};
for (let seed = 1; seed <= 60; seed++) {
  let a = seed * 99991; const r = () => { a = (a * 1664525 + 1013904223) >>> 0; return a / 4294967296; };
  const ids = D.BUILDINGS.map(b => b.id).sort(() => r() - 0.5).slice(0, 6);
  const st = G.newBattle(ids, G.rollEnemy(seed));
  while (st.phase !== 'over' && st.round < 45) { bot(st, r, ids); G.startRound(st); while (st.phase === 'combat') G.tick(st, 0.05); }
  if (st.phase !== 'over') continue;
  const w = st.sides[st.winner];
  // group damage by building type
  const g = {}; let tot = 0; w.placed.forEach(b => { g[b.def.name] = (g[b.def.name] || 0) + b.dmgDone; tot += b.dmgDone; });
  const top = Object.entries(g).sort((x, y) => y[1] - x[1])[0];
  if (tot > 0) { shares.push(top[1] / tot); byDef[top[0]] = (byDef[top[0]] || 0) + 1; }
  hpLeft.push(w.towerHp / w.towerMaxHp);
}
const avg = x => (x.reduce((a, b) => a + b, 0) / x.length);
console.log('battles', shares.length, 'avg top building-type share', avg(shares).toFixed(2), 'share>0.7 in', shares.filter(s => s > 0.7).length);
console.log('winner tower left avg', avg(hpLeft).toFixed(2), 'untouched(>0.98) in', hpLeft.filter(h => h > 0.98).length);
console.log('top carriers', Object.entries(byDef).sort((a, b) => b[1] - a[1]).slice(0, 8).map(e => e.join(':')).join(', '));
