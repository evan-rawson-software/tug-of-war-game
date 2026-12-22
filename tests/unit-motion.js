// Units never teleport: in every tick a unit moves no farther than its own speed allows, except by the displacements the
// rules intend (Set spears' knockback, Shadow step's blink forward, bodies pushing each other apart), and a dive that
// has begun is never undone (Evan, 2026-12-21: "I notice sometimes my units teleport backwards").
// godot/tests/unit_motion_test.gd checks the Godot port and its drawing the same way. Usage: node tests/unit-motion.js [battles]
const D = require('../src/data.js'); const G = require('../src/sim.js'); const { scenario, bot } = require('./parity/scenario.js');
const N = +process.argv[2] || 72, dt = D.CFG.dt, SPAWNERS = D.BUILDINGS.filter(b => b.kind === 'spawner');
// bodies almost without width don't push each other, so what is left is each unit's own move and what the rules did to it
for (const k in D.SUMMONS) D.SUMMONS[k].rad = 1e-9;
const DIVERS = ['e_frost', 'de_earth'];
const seen = { units: new Set(), dives: 0, back: 0, blinks: 0, knocks: 0, digs: 0, ticks: 0 }, bad = {};
function fail(what, u, seed, st, by) { const b = bad[what + ', ' + u.name] = bad[what + ', ' + u.name] || { n: 0, max: 0, first: '' }; if (!b.n++) b.first = `battle ${seed}, round ${st.round}, ${st.t.toFixed(2)} s`; b.max = Math.max(b.max, by); }
for (let seed = 1; seed <= N; seed++) {
  // every spawner takes its turn beside a Frostwing Aerie or a Gargoyle Perch; the enemy rolls its own six
  const S = scenario(D, G, seed), pool = [...new Set([DIVERS[seed % 2], SPAWNERS[seed % SPAWNERS.length].id].concat(S.pool))].slice(0, 6);
  const st = G.newBattle(pool, G.rollEnemy(seed), S.opts), dived = new Set();
  while (st.phase !== 'over' && st.round < 14) {
    bot(G, st, S.r, pool); G.startRound(st);
    while (st.phase === 'combat') {
      const was = new Map(); for (const u of st.units) { u.rad = 1e-9; was.set(u, [u.pos, u.lat, !!u.stepped, u.holding, u.dugT > 0]); }
      const old = new Set(st.fx); G.tick(st, dt); seen.ticks++;
      const news = st.fx.filter(f => f.k === 'ab' && !old.has(f)), spears = news.filter(f => f.a === 'spears');
      for (const f of news) if (f.a === 'dive' || f.a === 'gdive') { seen.dives++; const u = st.units.find(q => q.id === f.id); if (dived.has(f.id) && u) fail('dives a second time', u, seed, st, 0); dived.add(f.id); }
      for (const u of st.units) {
        const w = was.get(u); if (!w) continue; // summoned this tick
        seen.units.add(u.name);
        const own = u.spd * D.CFG.swiftness * dt + 1e-6, dp = (u.pos - w[0]) * (u.side === 0 ? 1 : -1), dl = u.lat - w[1];
        if (w[3] && dp < -1e-6) seen.back++;
        if (u.holding && dived.has(u.id)) fail('waits again after its dive began', u, seed, st, 0);
        if (Math.sqrt(dp * dp + dl * dl) <= own) continue;
        if (w[4] && dp > 0) { seen.digs++; continue; } // Tunnel: carried forward under the ground, unseen
        if (u.stepped && !w[2] && dp > 0) { seen.blinks++; continue; }
        const hits = spears.filter(f => f.s !== u.side && Math.abs(f.b.pos - u.pos) <= own + D.CFG.spearsKnock).length;
        if (hits && dp < 0 && Math.sqrt(dp * dp + dl * dl) <= own + hits * D.CFG.spearsKnock) { seen.knocks++; continue; }
        fail(dp < 0 ? 'jumps back' : 'jumps forward', u, seed, st, Math.sqrt(dp * dp + dl * dl));
      }
    }
  }
}
for (const k in bad) console.error(`${k}: ${bad[k].n} times, up to ${bad[k].max.toFixed(1)} m in one tick (first: ${bad[k].first})`);
if (Object.keys(bad).length) process.exit(1);
const missed = SPAWNERS.filter(b => !seen.units.has(b.unit.name)).map(b => b.unit.name);
if (missed.length) throw new Error('units never seen: ' + missed.join(', '));
for (const k of ['dives', 'back', 'blinks', 'knocks']) if (!seen[k]) throw new Error('the battles never showed: ' + k);
console.log(`unit motion: ${N} battles, ${seen.ticks} ticks, ${seen.units.size} kinds of unit, no teleports; ${seen.dives} dives, none undone; ` +
  `${seen.back} ticks of a waiting flyer falling back at its own speed, ${seen.knocks} knockbacks, ${seen.blinks} blinks`);
