// Parity scenarios shared by tests/parity/trace.js (browser demo rules) and godot/tests/parity_trace.gd (Godot port).
// Both must make the same choices from the same numbers, so this file only uses an integer LCG and simple loops.
// If you change it, change godot/tests/parity_trace.gd the same way.
function lcg(seed) { let a = (seed * 99991) >>> 0; return () => { a = (a * 1664525 + 1013904223) >>> 0; return a / 4294967296; }; }
const Run = require('../../src/run.js');
const RULES = ['lattice', 'stakes', 'pennant', 'skyhook', 'lone'];
function scenario(D, G, seed) {
  const r = lcg(seed);
  const ids = D.BUILDINGS.map(b => b.id);
  for (let i = ids.length - 1; i > 0; i--) { const j = Math.floor(r() * (i + 1)); const t = ids[i]; ids[i] = ids[j]; ids[j] = t; }
  const pool = ids.slice(0, 6);
  // rolled copies too: three of the six again, each with its own stat roll
  for (let k = 0; k < 3; k++) { const b = D.BUILDINGS.find(x => x.id === pool[k]), one = () => (Math.floor(r() * 17) - 8) * 5, roll = b.unit ? [one(), one()] : [one()]; pool.push(Run.defFor({ id: b.id, faction: b.faction, element: b.element, roll }, 2).id); }
  const tags = D.FACTIONS.concat(D.ELEMENTS);
  const player = { head: {}, rules: {}, tagBonus: {} };
  player.head[pool[Math.floor(r() * 9)]] = Math.floor(r() * 4);
  player.head[pool[Math.floor(r() * 9)]] = Math.floor(r() * 5);
  for (const k of RULES) if (r() < 0.3) player.rules[k] = 1;
  player.tagBonus[tags[Math.floor(r() * tags.length)]] = Math.floor(r() * 5);
  const enemyOpts = { startLevel: 1 + Math.floor(r() * 3), rules: {}, tagBonus: {} };
  if (r() < 0.2) enemyOpts.rules.swarm = 1; else if (r() < 0.25) enemyOpts.rules.laststand = 1;
  enemyOpts.tagBonus[tags[Math.floor(r() * tags.length)]] = Math.floor(r() * 5);
  const ai = { delay: 1 + Math.floor(r() * 3), mistake: Math.floor(r() * 30) / 100 };
  return { r, pool, opts: { player, enemy: enemyOpts, ai } };
}
// the player's bot: called once per build phase
function bot(G, st, r, pool) {
  const side = st.sides[0];
  if (st.round > 1 && r() < 0.5) G.upgradeMine(st, 0);
  if (r() < 0.15) G.upgradeTower(st, 0);
  for (let k = 0; k < 20; k++) {
    const id = pool[Math.floor(r() * pool.length)], def = G.DEF[id];
    if (side.gold < def.cost) continue;
    const q = r(), rot = q < 0.3 ? 1 + Math.floor(q * 10) : 0; // one to three turns
    let done = false;
    for (let y = 0; y < G.CFG.gridH && !done; y++) for (let x = 0; x < G.CFG.gridW && !done; x++) if (G.canPlace(side, def, x, y, rot)) { G.place(st, 0, id, x, y, rot); done = true; }
  }
  for (const b of side.placed.slice()) {
    if (G.needsPath(b, b.level)) G.choosePath(st, 0, b.uid, r() < 0.5 ? 'A' : 'B');
    if (r() < 0.3) G.upgrade(st, 0, b.uid, r() < 0.5 ? 'A' : 'B');
  }
  if (st.round > 3 && side.placed.length > 3 && r() < 0.1) G.sell(st, 0, side.placed[Math.floor(r() * side.placed.length)].uid);
}
module.exports = { lcg, scenario, bot };
