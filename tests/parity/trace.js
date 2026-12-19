// Prints a fingerprint of every round of N scripted battles under the browser demo's rules (src/sim.js).
// godot/tests/parity_trace.gd prints the same under the Godot port; tests/parity/compare.sh diffs the two.
// Usage: node tests/parity/trace.js [first seed] [count] [--dump seed round]
const D = require('../../src/data.js'), G = require('../../src/sim.js'), S = require('./scenario.js');
const hexOf = v => { const b = Buffer.alloc(8); b.writeDoubleLE(+v); return b.toString('hex'); };
function fp(st) {
  let h = 0x811c9dc5 >>> 0;
  const add = s => { s = String(s); for (let i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 16777619) >>> 0; } h ^= 124; h = Math.imul(h, 16777619) >>> 0; };
  add(st.round); add(st.phase); add(st.winner == null ? '-' : st.winner);
  for (const s of st.sides) { add(hexOf(s.towerHp)); add(hexOf(s.towerMaxHp)); add(hexOf(s.gold)); add(s.placed.length); for (const b of s.placed) { add(b.def.id); add(b.level); add(b.path || '-'); } }
  for (const u of st.units) { add(u.id); add(hexOf(u.pos)); add(hexOf(u.lat)); add(hexOf(u.hp)); add(hexOf(u.shield)); }
  return h.toString(16);
}
const args = process.argv.slice(2), first = +(args[0] || 1), count = +(args[1] || 20);
const dump = args.indexOf('--dump') >= 0 ? [+args[args.indexOf('--dump') + 1], +args[args.indexOf('--dump') + 2]] : null;
for (let seed = first; seed < first + count; seed++) {
  const sc = S.scenario(D, G, seed);
  const st = G.newBattle(sc.pool, G.rollEnemy(seed), sc.opts);
  const lines = [];
  while (st.phase !== 'over' && st.round < 40) {
    S.bot(G, st, sc.r, sc.pool);
    lines.push(seed + ' ' + st.round + ' b ' + fp(st));
    if (dump && dump[0] === seed && dump[1] === st.round) {
      for (const s of st.sides) console.log('side', s.idx, hexOf(s.gold), s.placed.map(b => b.def.id + '@' + b.x + ',' + b.y + ' L' + b.level + (b.path || '')).join(' '));
    }
    G.startRound(st);
    let n = 0;
    while (st.phase === 'combat') {
      G.tick(st, D.CFG.dt); n++;
      if (dump && dump[0] === seed && dump[1] === st.round && n < 400) console.log('t' + n, st.units.length, st.units.map(u => u.id + ':' + hexOf(u.pos) + ':' + hexOf(u.lat) + ':' + hexOf(u.hp) + ':' + hexOf(u.cd)).join(' '));
    }
    lines.push(seed + ' ' + (st.round - (st.phase === 'over' ? 0 : 1)) + ' c ' + fp(st));
  }
  lines.push(seed + ' end ' + st.round + ' ' + st.winner);
  if (!dump) console.log(lines.join('\n'));
}
