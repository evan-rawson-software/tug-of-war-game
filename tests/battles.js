const D = require('../src/data.js'); const G = require('../src/sim.js');
function bot(st, r, ids) {
  const side = st.sides[0];
  if (st.round > 1 && r() < 0.5) G.upgradeMine(st, 0);
  for (let k = 0; k < 20; k++) {
    const id = ids[Math.floor(r() * ids.length)], def = G.DEF[id];
    if (side.gold < def.cost) continue;
    let done = false;
    for (let y = 0; y < G.CFG.gridH && !done; y++) for (let x = 0; x < G.CFG.gridW && !done; x++) if (G.canPlace(side, def, x, y)) { G.place(st, 0, id, x, y); done = true; }
  }
  for (const b of side.placed.slice()) if (r() < 0.3) G.upgrade(st, 0, b.uid);
}
let wins = [0, 0], rounds = [], maxU = 0, slow = 0;
for (let seed = 1; seed <= 40; seed++) {
  let a = seed * 99991; const r = () => { a = (a * 1664525 + 1013904223) >>> 0; return a / 4294967296; };
  const enemy = G.rollEnemy(seed);
  const ids = D.BUILDINGS.map(b => b.id).sort(() => r() - 0.5).slice(0, 6);
  const st = G.newBattle(ids, enemy);
  let guard = 0;
  while (st.phase !== 'over' && st.round < 60) {
    bot(st, r, ids); G.startRound(st);
    const t0 = Date.now(); let n = 0;
    while (st.phase === 'combat') { G.tick(st, 0.05); n++; maxU = Math.max(maxU, st.units.length); if (++guard > 2e6) throw new Error('stuck'); }
    slow = Math.max(slow, (Date.now() - t0) / n);
  }
  if (st.phase === 'over') wins[st.winner]++;
  rounds.push(st.round);
  for (const u of st.units) if (!isFinite(u.hp) || !isFinite(u.pos)) throw new Error('NaN unit');
  for (const s of st.sides) if (!isFinite(s.gold) || !isFinite(s.towerHp)) throw new Error('NaN side');
}
console.log('player wins', wins[0], 'enemy wins', wins[1], 'unfinished', 40 - wins[0] - wins[1]);
console.log('rounds min/avg/max', Math.min(...rounds), (rounds.reduce((a, b) => a + b) / rounds.length).toFixed(1), Math.max(...rounds));
console.log('rounds sorted', rounds.slice().sort((a,b)=>a-b).join(' '));
console.log('max units', maxU, 'worst ms per tick', slow.toFixed(3));
