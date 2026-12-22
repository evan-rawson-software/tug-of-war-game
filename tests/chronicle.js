// Checks the Chronicle's record keeping (src/chronicle.js) against whole runs with real battles. Usage: node tests/chronicle.js [runs]
// Plays runs with a simple bot, feeds every start, battle and end to the Chronicle the way the browser hooks do,
// and checks that the records add up to the totals and survive a JSON round trip (localStorage, and the Godot port).
global.DATA = require('../src/data.js'); const G = require('../src/sim.js'); const Run = require('../src/run.js'); const C = require('../src/chronicle.js');
const RUNS = Math.max(7, +process.argv[2] || 20); // runs 5 to 7 are forced wins, so play at least 7
const assert = (c, m) => { if (!c) throw new Error('check failed: ' + m); };
let store = C.newStore(), clock = Date.UTC(2026, 11, 18, 6, 0, 0);
const tick = sec => (clock += sec * 1000);
const roundTrip = () => { store = C.normalise(JSON.parse(JSON.stringify(store))); };

function spot(side, def) { for (let t = 0; t < G.turns(def); t++) for (let y = 0; y < G.CFG.gridH; y++) for (let x = 0; x < G.CFG.gridW; x++) if (G.canPlace(side, def, x, y, t)) return [x, y, t]; return null; }
function bot(st, ids) {
  const side = st.sides[0];
  if (st.round >= 2 && st.round <= 4 && side.mine < st.round - 1) G.upgradeMine(st, 0);
  if (st.round === 6) G.upgradeTower(st, 0);
  for (let g = 0; g < 20; g++) {
    let done = false;
    for (const id of ids) { const d = G.DEF[id]; if (G.cost(side, d) <= side.gold) { const p = spot(side, d); if (p && G.place(st, 0, id, p[0], p[1], p[2])) { done = true; break; } } }
    if (!done) for (const b of side.placed) if (b.def.kind === 'spawner' && G.upgradeCost(side, b) <= side.gold && G.upgrade(st, 0, b.uid)) { done = true; break; }
    if (!done) break;
  }
}
let battles = 0, quits = 0, reloads = 0, abandoned = 0;
function play(seed, opts) {
  let run = Run.newRun(seed); C.startRun(store, run, tick(1));
  let a = seed; const r = () => { a = (a * 1664525 + 1013904223) >>> 0; return a / 4294967296; };
  for (let steps = 0; run.phase !== 'over'; steps++) {
    assert(steps < 400, 'run stuck');
    C.addTime(store, run.seed, 5); tick(5);
    if (opts.abandonAfter != null && run.battles.won + run.battles.lost >= opts.abandonAfter) return 'abandoned';
    const o = run.offer;
    if (run.phase === 'start-shop') { // a run opens in the starting shop: buy what fits, then begin
      if (!steps) { assert(store.active && store.active.seed === run.seed && !store.active.pool.length && store.active.floor_reached === 0, 'a run in the shop is on record'); roundTrip(); }
      const i = run.shop.items.findIndex((it, k) => !Run.buyBlock(run, k));
      if (i >= 0) { assert(Run.shopBuy(run, i), 'buy'); continue; }
      assert(Run.leave(run) && run.crowns === 0, 'begin the run'); continue;
    }
    if (run.phase === 'reward') { if (o.relics && o.relics.length) { Run.pick(run, 'relic', Math.floor(r() * o.relics.length)); continue; } if (o.buildings.length) Run.pick(run, 'building', Math.floor(r() * o.buildings.length)); else Run.skip(run); continue; }
    if (run.phase === 'map') { const n = Run.reachable(run); Run.travel(run, n[Math.floor(r() * n.length)]); continue; }
    if (run.phase === 'shop' || run.phase === 'event' || run.phase === 'upgrade' || run.phase === 'camp') { Run.leave(run); continue; }
    if (run.phase === 'loadout') {
      const node = Run.node(run, run.at), keys = run.pool.slice(0, 6).map(e => e.key), s = Run.battleSetup(run, keys);
      const how = opts.quitAt === battles ? 'quit' : opts.reloadAt === battles ? 'reload' : '';
      battles++;
      let st = null, won;
      if (how === 'reload') { run.inBattle = run.at; assert(Run.settleReload(run), 'settle reload'); C.recordBattle(store, run, node, null, false, 'reload', tick(1)); reloads++; }
      else {
        st = G.newBattle(s.playerIds, s.enemy, s.opts);
        if (how === 'quit') { bot(st, s.playerIds); G.startRound(st); for (let i = 0; i < 100; i++) G.tick(st, 0.05); st.quit = true; st.phase = 'over'; st.winner = 1; quits++; }
        else while (st.phase !== 'over' && st.round < 40) { bot(st, s.playerIds); G.startRound(st); while (st.phase === 'combat') G.tick(st, 0.05); }
        won = opts.forceWin && !st.quit ? true : st.phase === 'over' ? st.winner === 0 : st.sides[0].towerHp >= st.sides[1].towerHp;
        const b = C.recordBattle(store, run, node, st, won, st.quit ? 'quit' : '', tick(1));
        assert(Run.finishBattle(run, won), 'finish');
        assert(b.kills === st.sides[0].placed.reduce((x, p) => x + p.kills, 0), 'battle kills');
        assert(b.loadout.length === s.playerIds.length && b.loadout.every(id => G.DEF[id] && !id.includes('#')), 'loadout as base ids');
        assert(b.tower_life_left >= 0 && b.tower_life_left <= 100, 'tower life percent');
      }
      if (run.phase === 'over') C.endRun(store, run, tick(1));
      if (r() < 0.3) roundTrip(); // the page saves and loads between steps
      continue;
    }
  }
  const rec = store.runs[0];
  assert(rec.seed === run.seed && rec.result === run.result, 'closed record matches the run');
  assert(rec.battles_won === run.battles.won && rec.battles_lost === run.battles.lost, 'battle counts');
  assert(rec.lives_left === run.lives && rec.crowns_earned === run.stats.crownsEarned, 'lives and crowns');
  assert(rec.floor_reached >= 1 && rec.floor_reached <= rec.floors_total, 'floor reached');
  assert(C.endRun(store, run, tick(1)) === rec && store.runs[0] === rec, 'closing twice changes nothing');
  return run.result;
}
const results = {};
for (let i = 1; i <= RUNS; i++) {
  const opts = i === 2 ? { quitAt: battles + 1 } : i === 3 ? { reloadAt: battles + 2 } : i === 4 ? { abandonAfter: 2 } : i >= 5 && i <= 7 ? { forceWin: true } : {}; // forceWin: the bot rarely wins, so three runs count every battle as won
  const res = play(i * 7777, opts); results[res] = (results[res] || 0) + 1;
  if (res === 'abandoned') abandoned++;
}
// a new run while one is open leaves the old one unfinished; it was started above (abandonAfter) and closes here
roundTrip();
const t = store.totals, runs = store.runs, live = store.active;
assert(!live, 'no run left open');
assert(runs.length === RUNS, 'every run listed: ' + runs.length);
assert(runs.filter(x => x.result === 'abandoned').length === abandoned && t.runs_abandoned === abandoned, 'abandoned');
assert(t.runs_started === RUNS && t.runs_won + t.runs_lost + t.runs_abandoned === RUNS, 'run totals add up');
const sum = k => runs.reduce((x, r) => x + r[k], 0);
assert(t.battles_won === sum('battles_won') && t.battles_lost === sum('battles_lost'), 'battle totals add up');
assert(t.battles_won + t.battles_lost === battles, 'every battle counted');
assert(t.kills === sum('kills') && t.damage === sum('damage'), 'kills and damage add up');
assert(t.play_seconds === sum('play_seconds') && t.play_seconds > 0, 'play time adds up');
assert(t.battles_quit === quits && runs.some(r => r.battles.some(b => b.quit)), 'quit recorded');
assert(runs.some(r => r.battles.some(b => b.reloaded && b.rounds === 0)), 'reload recorded');
assert(t.runs_won >= 3 && t.flawless_wins >= 3 && t.best_win_streak >= 3, 'forced wins counted');
assert(t.runs_won === runs.filter(r => r.result === 'won').length && t.bosses_beaten === t.runs_won, 'wins');
assert(t.midbosses_won === runs.filter(r => r.midboss_won).length && t.midbosses_won >= 3 && runs.every(r => !r.midboss_won || r.midboss_fought), 'mid-run boss wins counted');
assert(Object.values(t.wins_by_faction).reduce((x, n) => x + n, 0) === t.runs_won, 'wins by faction');
const kb = Object.values(t.buildings).reduce((x, b) => x + b.kills, 0); assert(kb === t.kills, 'building kills add up to total kills');
assert(t.best_floor === Math.max(...runs.map(r => r.floor_reached)), 'best floor');
const size = JSON.stringify(store).length;
console.log(`runs ${RUNS}: ${Object.entries(results).map(e => e.join(' ')).join(', ')}; battles ${battles} (quit ${quits}, reload ${reloads}); kills ${t.kills}; stored ${(size / 1024).toFixed(1)} KB`);
// the stored copy is repaired, not thrown away, when a field is missing or the data is broken
assert(C.normalise({ format: 'tugofwar.chronicle', runs: [] }).totals.kills === 0, 'missing totals repaired');
assert(C.normalise('junk').runs.length === 0 && C.normalise(null).version === C.VERSION, 'junk replaced');
console.log('chronicle checks passed');
