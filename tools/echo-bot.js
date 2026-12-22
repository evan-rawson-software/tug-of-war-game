// A headless bot that plays whole runs with real battles and records every finished battle as an Echo.
// Used by tools/make-echoes.js (the training Echoes) and tests/echoes.js. Its battle bot is the value bot of tests/run.js.
const D = require('../src/data.js'); const G = require('../src/sim.js'); const Run = require('../src/run.js'); const Echo = require('../src/echo.js');

function spot(side, def) { for (let t = 0; t < G.turns(def); t++) for (let y = 0; y < G.CFG.gridH; y++) for (let x = 0; x < G.CFG.gridW; x++) if (G.canPlace(side, def, x, y, t)) return [x, y, t]; return null; }
const power = (def, L) => { const u = def.unit; return u.n * G.levelMult(u, L) * Math.sqrt(u.hp * u.dmg / u.ivl); };
// a simple value bot: mine early, then buy whatever spawner copy or level adds the most strength per gold
function battleBot(st, r, ids) {
  const side = st.sides[0];
  if (st.round >= 2 && st.round <= 5 && side.mine < st.round - 1) G.upgradeMine(st, 0);
  for (let g = 0; g < 30; g++) {
    const opts = [];
    for (const id of ids) {
      const d = G.DEF[id], c = G.cost(side, d), owned = side.placed.some(b => G.kin(b.def) === G.kin(d)); if (c > side.gold || G.usedUp(side, d) || !spot(side, d)) continue;
      const v = d.kind === 'spawner' ? power(d, 1) : (owned ? 0 : 60); // spawners by strength per gold, one of each aura
      opts.push([v / c * (0.9 + 0.2 * r()), () => { const p = spot(side, d); const b = G.place(st, 0, id, p[0], p[1], p[2]); if (b && G.needsPath(b, b.level)) G.choosePath(st, 0, b.uid, G.bestPath(st, 0, b)); }]); // a head start may bring it in at the path level
    }
    // upgrades; the 4th level picks the path that best fits what the enemy has shown (as the enemy AI does)
    for (const b of side.placed) if (b.def.kind === 'spawner') { const c = G.upgradeCost(side, b); if (c <= side.gold) opts.push([1.2 * (power(b.def, b.level + 1) - power(b.def, b.level)) / c, () => G.upgrade(st, 0, b.uid, G.bestPath(st, 0, b))]); }
    if (!opts.length) break; opts.sort((x, y) => y[0] - x[0]); opts[0][1]();
  }
}

// plays one run. o.pool: Echoes to meet on battle nodes (none: always the AI). o.onEcho(rec, run): each recorded battle.
// o.training / o.name / o.at go to Echo.begin. Returns { run, battles: [{ type, floor, echo, won, rounds }] }.
function playRun(seed, o) {
  o = o || {};
  let a = seed * 7919 + 1; const r = () => { a = (a * 1664525 + 1013904223) >>> 0; return a / 4294967296; };
  let run = Run.newRun(seed); const battles = [];
  for (let steps = 0; run.phase !== 'over'; steps++) {
    if (steps > 500) throw new Error('run stuck in ' + run.phase);
    run = JSON.parse(JSON.stringify(run)); // save and load every step, as the screens do
    const off = run.offer;
    if (run.phase === 'reward') {
      if (off.relics && off.relics.length) { Run.pick(run, 'relic', Math.floor(r() * off.relics.length)); continue; }
      if (off.canSkip && !off.buildings.length && !off.upgrades.length) { Run.skip(run); continue; }
      if (off.upgrades.length && r() < 0.4) { Run.pick(run, 'upgrade', Math.floor(r() * off.upgrades.length)); continue; } // a head start
      if (off.buildings.length && Run.pick(run, 'building', Math.floor(r() * off.buildings.length))) continue; // no room for it: skip
      Run.skip(run); continue;
    }
    if (run.phase === 'map') {
      if (o.pool) Echo.assign(run, o.pool);
      const opts = Run.reachable(run); Run.travel(run, opts[Math.floor(r() * opts.length)]); continue;
    }
    if (run.phase === 'start-shop') { // the starting shop: buys at random until nothing more can be bought
      const can = run.shop.items.map((it, i) => i).filter(i => !Run.buyBlock(run, i));
      if (can.length) Run.shopBuy(run, can[Math.floor(r() * can.length)]); else Run.leave(run); continue;
    }
    if (run.phase === 'shop') {
      run.shop.items.forEach((it, i) => { if (!it.sold && it.price <= run.crowns && r() < 0.5) Run.shopBuy(run, i); });
      Run.leave(run); continue;
    }
    if (run.phase === 'event') {
      const ev = run.event, key = ev.keys[Math.floor(r() * ev.keys.length)];
      if (ev.kind === 'retag') { const e = Run.entry(run, key), tags = ev.tags.filter(t => t !== e.faction && t !== e.element); Run.eventChoose(run, { key, tag: tags[Math.floor(r() * tags.length)] }); }
      else Run.eventChoose(run, { key }); // a head start
      continue;
    }
    if (run.phase === 'camp') { // the camp before the boss: a life back if one is missing, else a head start, else the market
      const op = Run.campOptions(run); if (op.life) Run.campChoose(run, 'life'); else if (op.head) Run.campChoose(run, 'head', Run.upgradable(run)[0]); else Run.campChoose(run, 'shop'); continue;
    }
    if (run.phase === 'upgrade') { const ups = Run.upgradable(run); if (ups.length) Run.upgradeNode(run, ups[Math.floor(r() * ups.length)]); else Run.leave(run); continue; } // a head start at the Tempering Anvil
    if (run.phase === 'loadout') {
      const keys = run.pool.slice().sort((x, y) => (Run.defFor(y).kind === 'spawner') - (Run.defFor(x).kind === 'spawner') || r() - 0.5).map(e => e.key);
      const setup = Run.battleSetup(run, keys), n = Run.node(run, run.at);
      const rec = Echo.begin(run, setup, { training: o.training, name: o.name && o.name(run, n), at: o.at });
      const st = G.newBattle(setup.playerIds, setup.enemy, setup.opts);
      while (st.phase !== 'over' && st.round < 60) { battleBot(st, r, setup.playerIds); G.startRound(st); while (st.phase === 'combat') G.tick(st, D.CFG.dt); }
      const won = st.phase === 'over' ? st.winner === 0 : st.sides[0].towerHp >= st.sides[1].towerHp;
      battles.push({ type: n.type, floor: n.floor, echo: n.echo ? n.echo.id : null, training: n.echo ? n.echo.training : false, won, rounds: st.round, over: st.phase === 'over', st });
      if (st.phase === 'over' && Echo.finish(rec, won) && o.onEcho) o.onEcho(rec, run);
      Run.finishBattle(run, won, st.sides[1]); continue;
    }
    throw new Error('unknown phase ' + run.phase);
  }
  return { run, battles };
}

module.exports = { battleBot, playRun };
