const D = require('../src/data.js'); const G = require('../src/sim.js');
function bot(st, r, ids) {
  const side = st.sides[0];
  if (st.round > 1 && r() < 0.5) G.upgradeMine(st, 0);
  for (let k = 0; k < 20; k++) {
    const id = ids[Math.floor(r() * ids.length)], def = G.DEF[id];
    if (side.gold < def.cost) continue;
    let done = false;
    for (let t = 0; t < G.turns(def) && !done; t++) for (let y = 0; y < G.CFG.gridH && !done; y++) for (let x = 0; x < G.CFG.gridW && !done; x++) if (G.canPlace(side, def, x, y, t)) { G.place(st, 0, id, x, y, t); done = true; }
  }
  for (const b of side.placed.slice()) if (r() < 0.3) G.upgrade(st, 0, b.uid, r() < 0.5 ? 'A' : 'B'); // a random path at level 4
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

// ---- upgrade paths (Evan, 2026-12-19): every path changes its units, levels after the pick grow it, the pick is an action ----
{
  const assert = (c, m) => { if (!c) throw new Error(m); };
  const C = D.CFG, ids = D.BUILDINGS.map(b => b.id);
  const sp = id => G.DEF[id].kind === 'spawner';
  // a battle with one building of id at level L (on path p, or none), plus a touching spawner for an aura
  function setup(id, L, p, extra) {
    const touchId = sp(id) ? null : (id === 'd_storm' ? 'h_earth' : 'h_fire');
    const loadout = [id].concat(touchId ? [touchId] : [], extra || [], ['h_earth']);
    const head = {}; head[id] = L - 1;
    const st = G.newBattle(loadout, G.rollEnemy(3), { player: { head } }); const s = st.sides[0]; s.gold = 1e6;
    for (let y = 0; y < C.gridH; y++) for (let x = 0; x < C.gridW; x++) s.unlocked[x + ',' + y] = true;
    const b = G.place(st, 0, id, 2, 2); assert(b && b.level === L, id + ' arrives at level ' + L + ' (head start)');
    if (p) assert(G.choosePath(st, 0, b.uid, p), id + ' choosePath ' + p);
    let o = null; // the first spot, turned if need be, where it touches b
    if (touchId) for (let t = 0; t < G.turns(G.DEF[touchId]) && !o; t++) for (let y = 2; y < C.gridH && !o; y++) for (let x = 2; x < C.gridW && !o; x++)
      if (G.canPlace(s, G.DEF[touchId], x, y, t) && G.neighbors(s, { uid: -1, def: G.DEF[touchId], x, y, rot: t }).includes(b)) o = G.place(st, 0, touchId, x, y, t);
    if (touchId) assert(o, 'a spawner touches ' + id);
    return { st, s, b, o };
  }
  const specOf = x => { const sp2 = G.effectiveSpec(x.s, x.o || x.b); return sp2 && JSON.stringify([sp2.hp, sp2.dmg, sp2.ivl, sp2.rng, sp2.spd, sp2.traits]); };
  let changed = 0;
  for (const id of ids) for (const p of ['A', 'B']) {
    const key = id + p, x0 = setup(id, 4, null), x1 = setup(id, 4, p);
    assert(G.needsPath(x0.b, 4) && !G.needsPath(x1.b, 4) && x1.b.path === p, key + ': pending until picked');
    if (key === 'h_shadowA') { G.startRound(x1.st); while (x1.st.phase === 'combat') G.tick(x1.st, C.dt); if (x1.st.phase === 'build') assert(x1.s.scout.length >= Math.min(1, x1.st.sides[1].placed.length), 'Scouting reveals an enemy building'); continue; }
    if (key === 'h_shadowB') { const st = x1.st, d = G.place(st, 0, 'h_earth', 3, 1); assert(d && G.effectiveSpec(x1.s, d).traits.cloak && !G.neighbors(x1.s, d).includes(x1.b), 'Wider net reaches a diagonal spawner');
      const y = setup(id, 4, 'A'), e = G.place(y.st, 0, 'h_earth', 3, 1); assert(e && !G.effectiveSpec(y.s, e).traits.cloak, 'no diagonal without Wider net'); continue; }
    if (key === 'e_lightA') { assert(G.retriggered(x1.s).length >= 1, 'Moonwell fires'); continue; }
    if (key === 'e_lightB') { const st = x1.st, d = G.place(st, 0, 'h_earth', 1, 2, 1); assert(d && G.retriggered(x1.s).length === 2, 'Twin wells fires two spawners'); continue; }
    assert(specOf(x0) !== specOf(x1), key + ': the path changes nothing on its units');
    changed++;
    const pd = G.DEF[id].paths[p];
    if (pd.grow) { const x5 = setup(id, 5, p); assert(Math.abs(G.pathVal(x5.b) - pd.v * (1 + C.pathGrow)) < 1e-9 && specOf(x5) !== specOf(x1), key + ': the path grows with level 5'); }
  }
  // upgrading to the path level needs a path, and the pick is logged for Echoes and co-op
  {
    const rec = {}, st = G.newBattle(['h_fire'], G.rollEnemy(4), { record: rec }), s = st.sides[0]; s.gold = 1e6;
    const b = G.place(st, 0, 'h_fire', 3, 2); G.upgrade(st, 0, b.uid); G.upgrade(st, 0, b.uid);
    assert(b.level === 3 && !G.upgrade(st, 0, b.uid) && b.level === 3, 'level 4 needs a path');
    assert(G.upgrade(st, 0, b.uid, 'B') && b.level === 4 && b.path === 'B', 'level 4 with path B');
    assert(G.upgrade(st, 0, b.uid, 'A') && b.path === 'B', 'the pick stays for the battle');
    assert(!G.choosePath(st, 0, b.uid, 'A'), 'no second pick');
    assert(JSON.stringify(rec.acts.map(a => a.slice(1))) === JSON.stringify([['place', 'h_fire', 3, 2, 0], ['upgrade', b.uid], ['upgrade', b.uid], ['upgrade', b.uid, 'B'], ['upgrade', b.uid]]), 'actions logged: ' + JSON.stringify(rec.acts));
    assert(JSON.stringify(G.snapshot(s).b[0]) === JSON.stringify(['h_fire', 3, 2, 0, 5, 0, 'B']), 'snapshot keeps the path');
  }
  // the enemy picks the best fit the moment its buildings arrive at the path level, judged by what it has seen
  {
    const st = G.newBattle(['h_fire'], G.rollEnemy(5), { enemy: { startLevel: 4 } });
    assert(st.sides[1].placed.length && st.sides[1].placed.every(b => b.path), 'enemy buildings that arrive at level 4 have their paths');
    const b = { def: G.DEF.h_earth, level: 4, path: null };
    st.history[1] = { n: 10, fly: 8, dmg: { Slashing: 0, Piercing: 0, Magic: 0, Siege: 0, Other: 0 }, armor: {}, kind: { flying: 8, melee: 2 } };
    st.round = 3; st.ai.delay = 1; assert(G.bestPath(st, 1, b) === 'B', 'against flyers the Pikeyard takes Skyguard');
    st.history[1] = { n: 10, fly: 0, dmg: { Slashing: 0, Piercing: 0, Magic: 0, Siege: 0, Other: 0 }, armor: {}, kind: { melee: 10 } };
    assert(G.bestPath(st, 1, b) === 'A', 'against melee the Pikeyard takes Bristling line');
  }
  console.log('upgrade paths: all ' + 2 * ids.length + ' do something (' + changed + ' change their units directly), growth, pick rules, logging and the enemy\'s best fit checked');
}
