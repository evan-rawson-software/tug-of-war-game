// Co-op runs: 2 to 4 bots play whole co-op runs through coop.js, with real battles from sim.js.
// Checks the team stays together: one map stop, shared lives and tower, every player's own pool, votes and ready-ups.
const G = require('../src/sim.js'); const Run = require('../src/run.js'); const Coop = require('../src/coop.js');
function rng(a) { return () => { a = (a * 1664525 + 1013904223) >>> 0; return a / 4294967296; }; }
function botBuild(st, si, r) {
  const side = st.sides[si];
  if (st.round > 1 && r() < 0.5) G.upgradeMine(st, si);
  if (r() < 0.08) G.upgradeTower(st, si);
  const ids = side.loadout.map(d => d.id);
  for (let k = 0; k < 20; k++) {
    const def = side.loadout[Math.floor(r() * ids.length)]; if (side.gold < G.cost(side, def)) continue;
    let done = false;
    for (let t = 0; t < G.turns(def) && !done; t++) for (let y = 0; y < G.CFG.gridH && !done; y++) for (let x = 0; x < G.CFG.gridW && !done; x++) if (G.canPlace(side, def, x, y, t)) { const b = G.place(st, si, def.id, x, y, t); done = !!b; if (b && G.needsPath(b, b.level)) G.choosePath(st, si, b.uid, r() < 0.5 ? 'A' : 'B'); } // a head start can bring it in at level 4
  }
  for (const b of side.placed.slice()) if (r() < 0.3) G.upgrade(st, si, b.uid, G.bestPath(st, si, b)); // the best-fit path at level 4
}
function playerStep(coop, p, r) {
  const v = Coop.view(coop, p), run = coop.runs[p];
  if (v.coop.phase === 'prep') {
    if (run.phase === 'start-shop') { // each player's own starting shop
      if (r() < 0.15 && Coop.act(coop, p, 'shopReroll')) return true;
      const can = run.shop.items.map((x, i) => i).filter(i => !Run.buyBlock(run, i)), others = coop.runs.map(x => x.crowns);
      if (!can.length) return Coop.act(coop, p, 'leave');
      const ok = Coop.act(coop, p, 'shopBuy', [can[Math.floor(r() * can.length)]]);
      if (coop.runs.some((x, q) => (q !== p && !coop.away[q] && x.crowns !== others[q]) || (q === p && x.crowns >= others[q]))) throw new Error('each player spends their own crowns');
      return ok;
    }
    if (run.phase === 'reward') {
      const o = run.offer; if (o.relics && o.relics.length) return Coop.act(coop, p, 'pick', ['relic', Math.floor(r() * o.relics.length)]);
      if (r() < 0.1 && o.canSkip) return Coop.act(coop, p, 'skip');
      if (r() < 0.1 && Coop.act(coop, p, 'reroll', ['buildings'])) return true;
      if (o.upgrades.length && r() < 0.5) return Coop.act(coop, p, 'pick', ['upgrade', 0]); // a head start
      return Coop.act(coop, p, 'pick', ['building', Math.floor(r() * o.buildings.length)]) || Coop.act(coop, p, 'skip'); // no room for it: skip
    }
    if (run.phase === 'shop') { for (let i = 0; i < run.shop.items.length; i++) if (r() < 0.3) Coop.act(coop, p, 'shopBuy', [i]); return Coop.act(coop, p, 'leave'); }
    if (run.phase === 'event') {
      const ev = run.event;
      if (ev.kind === 'upgrade' && ev.keys.length) return Coop.act(coop, p, 'eventChoose', [{ key: ev.keys[0] }]);
      if (ev.kind === 'retag') { const e = run.pool[0]; const tag = ev.tags.find(t => t !== e.faction && t !== e.element); return Coop.act(coop, p, 'eventChoose', [{ key: e.key, tag }]); }
      return Coop.act(coop, p, 'leave');
    }
    if (run.phase === 'upgrade') { const ks = Run.upgradable(run); return ks.length ? Coop.act(coop, p, 'upgradeNode', [ks[0]]) : Coop.act(coop, p, 'leave'); }
    if (run.phase === 'camp') { // each player's own choice; a life back is the team's
      const op = Run.campOptions(run), lives = coop.lives;
      if (op.life && r() < 0.5) { const ok = Coop.act(coop, p, 'campChoose', ['life']); if (!ok || coop.lives !== lives + 1 || coop.runs.some(x => x.lives !== coop.lives)) throw new Error('camp life is shared'); camps.life++; return ok; }
      if (op.head && r() < 0.5) { camps.head++; return Coop.act(coop, p, 'campChoose', ['head', Run.upgradable(run)[0]]); }
      camps.shop++; return Coop.act(coop, p, 'campChoose', ['shop']);
    }
  }
  if ((v.coop.phase === 'prep' || v.coop.phase === 'vote') && run.phase === 'map' && v.coop.votes[p] == null) {
    const reach = Coop.reachable(coop); return Coop.act(coop, p, 'vote', [reach[Math.floor(r() * reach.length)]]);
  }
  if (v.coop.phase === 'loadout' && !v.coop.ready[p]) {
    const keys = run.pool.map(e => e.key).sort(() => r() - 0.5).slice(0, 6);
    return Coop.act(coop, p, 'ready', [keys]);
  }
  return false;
}
let total = 0, heads = 0;
const camps = { life: 0, head: 0, shop: 0 }; let midFights = 0;
const results = {};
for (const n of [2, 3, 4]) {
  results[n] = { won: 0, lost: 0, battles: 0, maxUnits: 0 };
  for (let seed = 1; seed <= 6; seed++) {
    const r = rng(seed * 7 + n), names = ['Evan', 'Sam', 'Ana', 'Lee'].slice(0, n);
    const coop = Coop.newCoop(seed * 1000 + n, names);
    if (seed === 3) Coop.setAway(coop, n - 1, true); // one player leaves at the start: the team still finishes
    let guard = 0;
    while (coop.phase !== 'over') {
      if (++guard > 20000) throw new Error('co-op run stuck in ' + coop.phase + ' ' + JSON.stringify(coop.runs.map(x => x.phase)));
      if (coop.phase === 'battle') {
        const s = Coop.battleSetup(coop); if (!s) throw new Error('no battle setup');
        if (s.opts.coop.length !== n - 1) throw new Error('one enemy base per player');
        { const nd = Run.node(coop.runs[0], coop.at); if (nd.type === 'midboss') { midFights++; if (!s.opts.enemy.rules || s.opts.coop.some(x => !x.foe.rules || !x.foe.rules[nd.enemy.rule])) throw new Error('mid-run boss rule on every base'); } }
        if (seed >= 4) { // quick outcomes, so later floors (markets, events, elites, the boss) get played too
          const lives = coop.lives, won = r() < 0.85; Coop.finishBattle(coop, won); results[n].battles++;
          if (!won && coop.phase !== 'over' && coop.lives !== Math.max(0, lives - 1)) throw new Error('shared lives');
          continue;
        }
        coop.runs.forEach((x, q) => { const h = q ? s.opts.coop[q - 1].player.head : s.opts.player.head; for (const e of x.pool) if (e.head && coop.ready[q] && coop.ready[q].includes(e.key)) { if (h[Run.defFor(e).id] !== e.head) throw new Error('co-op head start lost'); heads++; } });
        const st = G.newBattle(s.playerIds, s.enemy, s.opts);
        while (st.phase !== 'over' && st.round < 60) {
          for (let k = 0; k < n; k++) botBuild(st, 2 * k, r);
          G.startRound(st);
          while (st.phase === 'combat') { G.tick(st, 0.05); results[n].maxUnits = Math.max(results[n].maxUnits, st.units.length); }
        }
        const lives = coop.lives;
        Coop.finishBattle(coop, st.winner === 0); results[n].battles++;
        if (st.winner !== 0 && coop.phase !== 'over' && coop.lives !== Math.max(0, lives - 1)) throw new Error('shared lives'); // a lost boss ends the run without taking a life
        continue;
      }
      let moved = false;
      for (let p = 0; p < n; p++) if (!coop.away[p] && playerStep(coop, p, r)) moved = true;
      if (!moved) throw new Error('nobody can move in ' + coop.phase + ' ' + JSON.stringify(coop.runs.map(x => x.phase)));
      // invariants: everyone on the same stop, the same lives and tower; each pool is the player's own
      for (const x of coop.runs) {
        if (x.map !== coop.map || x.tower !== coop.tower || x.at !== coop.at || x.lives !== coop.lives) throw new Error('shared state split');
        if (x.pool.length < 1 && x.phase !== 'start-shop') throw new Error('empty pool');
      }
    }
    results[n][coop.result === 'won' ? 'won' : 'lost']++; total++;
    if (coop.runs.some(x => x.phase !== 'over')) throw new Error('a player not at the end');
    const v = JSON.parse(JSON.stringify(Coop.view(coop, n - 1))); if (!v.coop || v.coop.n !== n) throw new Error('view');
  }
}
for (const n in results) console.log(`${n} players: runs won ${results[n].won}, lost ${results[n].lost}; battles ${results[n].battles}; max units ${results[n].maxUnits}`);
// the vote: most votes wins, a tie goes to the host
{
  const c = Coop.newCoop(5, ['A', 'B', 'C']); c.votes = [1, 2, 2]; if (Coop.tally(c) !== 2) throw new Error('majority');
  c.votes = [1, 2, null]; if (Coop.tally(c) !== 1) throw new Error('host breaks ties');
  c.votes = [null, 2, 1]; if (Coop.tally(c) !== 1) throw new Error('lowest when the host has no vote');
}
if (!heads) throw new Error('no head start reached a co-op battle');
if (!midFights || !camps.life || !camps.head || !camps.shop) throw new Error('co-op mid-run boss or camp not reached: ' + midFights + ' ' + JSON.stringify(camps));
console.log('co-op mid-run boss fights ' + midFights + '; camp choices ' + JSON.stringify(camps));
console.log('co-op run checks held (' + total + ' runs, ' + heads + ' head starts brought into battles)');
