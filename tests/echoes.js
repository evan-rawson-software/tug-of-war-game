// Echoes: battles play out the same every time, recorded Echoes replay, the Echo side rebuilds its recorded base each
// round, and bot runs meet Echoes on normal battle nodes. Usage: node tests/echoes.js [runs]
const D = require('../src/data.js'); const G = require('../src/sim.js'); const Run = require('../src/run.js'); const Echo = require('../src/echo.js');
const TRAINING = require('../src/echoes-training.js'); const { battleBot, playRun } = require('../tools/echo-bot.js');
const RUNS = +process.argv[2] || 40;
const assert = (c, m) => { if (!c) throw new Error(m); };
const clone = x => JSON.parse(JSON.stringify(x));
const rng = s => { let a = s; return () => { a = (a * 1664525 + 1013904223) >>> 0; return a / 4294967296; }; };

// ---- 1. the same battle twice gives the same end state ----
function fight(seed, opts) {
  const r = rng(seed), ids = D.BUILDINGS.filter((b, i) => i % 5 === seed % 5).slice(0, 6).map(b => b.id), st = G.newBattle(ids, G.rollEnemy(seed), opts && clone(opts));
  while (st.phase !== 'over' && st.round < 60) { battleBot(st, r, ids); G.startRound(st); while (st.phase === 'combat') G.tick(st, D.CFG.dt); }
  return G.fingerprint(st);
}
for (let s = 1; s <= 12; s++) assert(fight(s) === fight(s), 'battle ' + s + ' differs between two runs');
assert(new Set([1, 2, 3, 4].map(s => fight(s))).size > 1, 'different battles should differ');
console.log('same battle, same result: 12 of 12');

// ---- 2. the training Echoes are current and replay ----
assert(TRAINING.length >= 40, 'training Echoes: ' + TRAINING.length);
assert(TRAINING.every(e => e.v === Echo.rulesVersion()), 'training Echoes are from other rules: run node tools/make-echoes.js');
const bad = TRAINING.map(e => [e.id, Echo.check(e)]).filter(x => !x[1].ok);
assert(!bad.length, 'training Echoes that do not replay (run node tools/make-echoes.js): ' + bad.slice(0, 5).map(x => x[0] + ' ' + x[1].why).join(', '));
assert(new Set(TRAINING.map(e => e.id)).size === TRAINING.length, 'training ids unique');
console.log(`training Echoes: ${TRAINING.length}, all replay; floors ${[...new Set(TRAINING.map(e => e.floor))].join(' ')}`);

// ---- 3. a changed Echo fails the check ----
const base = TRAINING.find(e => e.rounds.length >= 4 && e.rounds[2].b.length >= 2);
const tamper = [
  ['higher level', e => { e.rounds[2].b[0][4] += 3; }],
  ['extra building', e => { e.rounds[1].b.push(e.rounds[1].b[0].slice()); }],
  ['other result', e => { e.result.won = !e.result.won; }],
  ['unpaid upgrade', e => { e.acts.push([e.rounds.length, 'upgrade', 1]); }],
  ['unknown building', e => { e.playerIds[0] = 'nope'; }],
  ['old rules', e => { e.v = 'r0-old'; }],
];
for (const [what, f] of tamper) { const e = clone(base); f(e); assert(!Echo.check(e).ok, 'check missed: ' + what); }
console.log('changed Echoes refused:', tamper.map(t => t[0]).join(', '));

// ---- 4. the Echo side rebuilds its recorded base every round and has no AI ----
{
  const ec = Echo.forNode(TRAINING.find(e => e.rounds.length >= 6));
  const ids = D.BUILDINGS.slice(0, 6).map(b => b.id); ec.playerIds.forEach(id => Run.defForId(id));
  const st = G.newBattle(ids, { name: ec.name, pool: ec.playerIds.slice(), opening: [], seed: 77 }, { echo: ec, enemy: { tagBonus: ec.tagBonus, towerHp: ec.tower.hp, towerDmg: ec.tower.dmg } });
  assert(st.sides[1].placed.length === 0 && st.sides[1].gold === 0, 'Echo side starts empty, no gold');
  const r = rng(5); let checked = 0;
  while (st.phase !== 'over' && st.round < 40) {
    battleBot(st, r, ids); G.startRound(st);
    const want = ec.rounds[Math.min(st.round, ec.rounds.length) - 1], got = G.snapshot(st.sides[1]);
    assert(JSON.stringify(got.b) === JSON.stringify(want.b) && got.towerLvl === want.towerLvl, 'Echo base differs in round ' + st.round);
    checked++;
    while (st.phase === 'combat') G.tick(st, D.CFG.dt);
    if (st.phase === 'build') assert(st.sides[1].gold === 0, 'Echo has no gold');
  }
  assert(checked >= 3, 'rounds checked');
  console.log(`Echo side matched its record in ${checked} rounds (its own battle had ${ec.rounds.length})`);
}

// ---- 5. bot runs meet Echoes; their own battles are recorded and replay ----
const t0 = Date.now(), seen = { normal: 0, echo: 0, training: 0 }, won = { echo: 0, ai: 0 }, fought = { echo: 0, ai: 0 }, byFloor = {};
let recorded = 0, recordedVsEcho = 0, runsWon = 0;
const own = [];
for (let s = 1; s <= RUNS; s++) {
  const pool = TRAINING.concat(own), recs = [];
  const { run, battles } = playRun(900000 + s, { pool, onEcho: rec => recs.push(rec) });
  if (run.result === 'won') runsWon++;
  const met = battles.filter(b => b.echo).map(b => b.echo);
  assert(new Set(met).size === met.length, 'same Echo twice in one run');
  assert(met.every(id => !id.startsWith('y' + (run.seed >>> 0).toString(36) + '.')), 'met an Echo of this same run');
  assert(JSON.stringify(run.echoesMet || []) === JSON.stringify(met), 'echoesMet lists the Echoes fought');
  for (const b of battles) {
    if (b.type !== 'battle') { assert(!b.echo, 'Echo on an elite or boss node'); continue; }
    seen.normal++; if (b.echo) { seen.echo++; if (b.training) seen.training++; }
    const k = b.echo ? 'echo' : 'ai'; fought[k]++; if (b.won) won[k]++;
    const f = byFloor[b.floor] || (byFloor[b.floor] = { echo: 0, n: 0 }); f.n++; if (b.echo) f.echo++;
  }
  for (const rec of recs) {
    recorded++; if (rec.setup.opts.echo) recordedVsEcho++;
    const c = Echo.check(clone(rec)); assert(c.ok, 'recorded Echo does not replay: ' + rec.id + ' ' + c.why);
    own.push(Object.assign(clone(rec), { training: false, at: s }));
  }
}
const pct = (a, b) => (100 * a / Math.max(1, b)).toFixed(0) + '%';
assert(seen.echo > 0 && own.length > 0, 'no Echo battles');
assert(recordedVsEcho > 0, 'no Echo recorded from a battle against an Echo');
console.log(`bot runs ${RUNS} in ${((Date.now() - t0) / 1000).toFixed(1)}s, ${runsWon} won; normal battles ${seen.normal}, against an Echo ${seen.echo} (${pct(seen.echo, seen.normal)}), of them training ${seen.training}`);
console.log(`Echo battles by floor: ${Object.keys(byFloor).map(f => `${f}:${byFloor[f].echo}/${byFloor[f].n}`).join(' ')}`);
console.log(`bot win rate on normal nodes: against Echoes ${pct(won.echo, fought.echo)} of ${fought.echo}, against the AI ${pct(won.ai, fought.ai)} of ${fought.ai}`);
console.log(`recorded ${recorded} Echoes, ${recordedVsEcho} of them against an Echo; all replay`);
console.log('all Echo checks held');
