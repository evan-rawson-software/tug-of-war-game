// Tug of War demo: the co-op run (2 to 4 players). No DOM and no networking in this file: the host's page keeps
// one co-op state and applies every player's actions to it (net.js carries them); each player sees a view of it.
// Owner's decisions (docs/design-decisions.md, "Co-op"): the whole run together, one shared map and shared lives,
// each player shops for their own buildings, one shared tower that any player strengthens, a team vote for
// the next map stop (the host breaks ties), and one enemy base per player in every battle.
// Each player's own part is an ordinary single-player run (run.js), so shops, rewards and events work
// exactly as in a solo run; this file links their map, lives and tower to the shared ones and moves everyone together.
(function (root) {
  const inNode = typeof module !== 'undefined' && module.exports;
  const Run = inNode ? require('./run.js') : root.Run;
  const MAX = 4;
  // player colours for the colour ring under each player's units (names Claude made up, listed in docs/run-layer.md)
  const COLOURS = [
    { name: 'Gold', hex: '#F2C744', safeName: 'Yellow', safe: '#F0E442' }, { name: 'Teal', hex: '#3FD6C6', safeName: 'Green', safe: '#009E73' },
    { name: 'Violet', hex: '#C08CFF', safeName: 'Pink', safe: '#CC79A7' }, { name: 'Rose', hex: '#FF8FC0', safeName: 'White', safe: '#FFFFFF' },
  ];
  // the Colourblind-safe team colours (access.js) swap in Okabe-Ito colours that stay apart from the blue and orange teams;
  // each device uses its own setting
  const safe = () => !inNode && root.GameAccess && root.GameAccess.settings && root.GameAccess.settings.colors === 'safe';
  const hex = i => COLOURS[i] ? (safe() ? COLOURS[i].safe : COLOURS[i].hex) : null;
  const colourName = i => COLOURS[i] ? (safe() ? COLOURS[i].safeName : COLOURS[i].name) : '';
  // actions a player may take on their own part of the run
  // (the camp before the boss is one of them: each player makes their own choice there, like at a shop or the Tempering Anvil)
  const OWN = ['pick', 'skip', 'reroll', 'shopBuy', 'shopSell', 'shopReroll', 'eventChoose', 'upgradeNode', 'campChoose', 'leave'];

  function link(coop) {
    coop.runs.forEach(r => { r.map = coop.map; r.tower = coop.tower; r.lives = coop.lives; r.at = coop.at; r.visited = coop.visited; });
  }
  const log = (coop, s) => { coop.log.push(s); if (coop.log.length > 60) coop.log.shift(); };
  const isFight = n => Run.isFight(n); // the mid-run boss is a battle like any other: one enemy base per player

  function newCoop(seed, names) {
    seed = (seed == null ? Math.floor(Math.random() * 1e9) : seed) >>> 0;
    const n = Math.max(1, Math.min(MAX, names.length));
    // the shared map comes from a run made only for it; its enemies get one more base for every extra player
    const holder = Run.newRun(seed);
    for (const row of holder.map.floors) for (const node of row) if (node.enemy) {
      node.extra = [];
      for (let k = 1; k < n; k++) node.extra.push(Run.makeEnemy(holder, node));
    }
    const coop = {
      v: 1, coop: true, seed, n, names: names.slice(0, n).map((s, i) => String(s || '').trim().slice(0, 16) || 'Player ' + (i + 1)),
      map: holder.map, at: null, visited: [], lives: Run.RUN_CFG.lives, tower: { hp: 0, dmg: 0, bought: 0 },
      phase: 'prep', votes: new Array(n).fill(null), ready: new Array(n).fill(null), away: new Array(n).fill(false),
      battle: 0, battles: { won: 0, lost: 0 }, result: null, log: [],
      runs: [],
    };
    for (let p = 0; p < n; p++) coop.runs.push(Run.newRun((seed + 7919 * (p + 1)) >>> 0));
    link(coop);
    return coop;
  }

  // ---- the vote for the next map stop ----
  function reachable(coop) {
    if (coop.phase === 'over') return [];
    if (coop.at == null) return coop.map.floors[0].map(n => n.id);
    const n = Run.node(coop.runs[0], coop.at); return n ? n.next.slice() : [];
  }
  // the most votes wins; a tie goes to the host's choice when it is one of the tied, else to the lowest node
  function tally(coop) {
    const count = {};
    coop.votes.forEach(v => { if (v != null) count[v] = (count[v] || 0) + 1; });
    const ids = Object.keys(count).map(Number); if (!ids.length) return null;
    const top = Math.max.apply(null, ids.map(id => count[id])), tied = ids.filter(id => count[id] === top);
    return tied.includes(coop.votes[0]) ? coop.votes[0] : Math.min.apply(null, tied);
  }
  function travel(coop, id) {
    const node = Run.node(coop.runs[0], id); if (!node) return false;
    // each player gets their own shop or event at that stop
    coop.runs.forEach(r => { r.visited = coop.visited.slice(); r.phase = 'map'; Run.travel(r, id); });
    coop.at = id; coop.visited = coop.runs[0].visited.slice(); link(coop);
    coop.votes = coop.votes.map(() => null);
    log(coop, 'The team went to floor ' + (node.floor + 1) + '.');
    if (isFight(node)) { coop.phase = 'loadout'; coop.ready = coop.ready.map(() => null); } else coop.phase = 'prep';
    return true;
  }

  // ---- battles ----
  function validKeys(r, keys) {
    return Array.isArray(keys) && keys.length && new Set(keys).size === keys.length && keys.every(k => Run.entry(r, k));
  }
  // the setup the host passes to the battle: player 1 against the node's enemy, each other player against an extra enemy
  function battleSetup(coop) {
    if (coop.phase !== 'battle') return null;
    const node = Run.node(coop.runs[0], coop.at); if (!isFight(node)) return null;
    const sets = coop.runs.map((r, p) => { r.phase = 'loadout'; return Run.battleSetup(r, coop.ready[p]); });
    if (sets.some(s => !s)) return null;
    const enemyOf = en => ({ name: en.name, factions: en.factions.slice(), elements: en.elements.slice(), pool: en.pool.slice(), opening: en.opening.slice(), seed: en.seed, tier: en.tier });
    const s0 = sets[0];
    s0.opts.coop = sets.slice(1).map((s, k) => {
      const en = node.extra[k] || node.enemy;
      return { ids: s.playerIds, enemy: enemyOf(en), player: s.opts.player, foe: Object.assign({}, en.adv, node.enemy.rule ? { rules: { [node.enemy.rule]: true } } : {}) }; // the boss rule is the run's one rule, for every base
    });
    s0.battle = coop.battle;
    return s0;
  }
  // after the battle: shared lives, then each player's own reward (or the end of the run)
  function finishBattle(coop, won, st) { // st: the battle, for each player's loss reward (player k's enemy base is 2k+1)
    if (coop.phase !== 'battle') return false;
    won = !!won;
    coop.runs.forEach((r, k) => { r.lives = coop.lives; r.phase = 'loadout'; Run.finishBattle(r, won, st && st.sides[2 * k + 1]); });
    coop.lives = coop.runs[0].lives;
    if (won) coop.battles.won++; else coop.battles.lost++;
    coop.ready = coop.ready.map(() => null);
    const over = coop.runs[0].phase === 'over';
    if (over) {
      coop.phase = 'over'; coop.result = coop.runs[0].result;
      coop.runs.forEach(r => { r.phase = 'over'; r.result = coop.result; r.offer = null; });
      log(coop, coop.result === 'won' ? 'The team won the run.' : 'The team ran out of lives.');
    } else {
      coop.phase = 'prep';
      log(coop, won ? 'The team won a battle.' : 'The team lost a battle and a life (' + coop.lives + ' left).');
    }
    link(coop);
    return true;
  }

  // ---- a player who left keeps the team moving: the simplest choice at every step ----
  function autoStep(coop, p) {
    const r = coop.runs[p];
    if (coop.phase === 'prep') {
      if (r.phase === 'reward') { if (r.offer && r.offer.relics && r.offer.relics.length) { Run.pick(r, 'relic', 0); return true; } if (!Run.pick(r, 'building', 0)) { if (!Run.skip(r)) { r.offer = null; r.phase = 'map'; } } return true; }
      if (r.phase === 'start-shop') { for (let i = 0; i < r.shop.items.length; i++) if (Run.shopBuy(r, i)) return true; Run.leave(r); return true; } // buys what it can, then begins
      if (r.phase === 'shop' || r.phase === 'event' || r.phase === 'upgrade' || r.phase === 'camp') { Run.leave(r); return true; }
    }
    if ((coop.phase === 'prep' || coop.phase === 'vote') && r.phase === 'map' && coop.votes[p] == null) {
      const reach = reachable(coop); coop.votes[p] = coop.votes[0] != null && reach.includes(coop.votes[0]) ? coop.votes[0] : reach[0]; return true;
    }
    if (coop.phase === 'loadout' && !coop.ready[p]) { coop.ready[p] = r.pool.map(e => e.key); return true; }
    return false;
  }

  // moves the team on once everyone is done with the current step
  function sync(coop) {
    for (let guard = 0; guard < 50 && coop.phase !== 'over'; guard++) {
      let moved = false;
      coop.away.forEach((a, p) => { if (a && p !== 0) while (autoStep(coop, p)) moved = true; });
      if (coop.phase === 'prep' && coop.runs.every(r => r.phase === 'map')) { coop.phase = 'vote'; moved = true; }
      if (coop.phase === 'vote' && coop.votes.every(v => v != null)) { const id = tally(coop); if (id != null && travel(coop, id)) moved = true; }
      if (coop.phase === 'loadout' && coop.ready.every(Boolean)) { coop.phase = 'battle'; coop.battle++; moved = true; }
      if (!moved) break;
    }
    return coop;
  }

  // one player's action; returns true when it changed something
  function act(coop, p, name, args) {
    const r = coop.runs[p]; args = Array.isArray(args) ? args : [];
    if (!r || coop.phase === 'over') return false;
    let ok = false;
    if (OWN.includes(name)) {
      if (coop.phase !== 'prep' && !(name === 'shopSell' && coop.phase === 'vote')) return false; // selling stays open on the map
      link(coop);
      ok = !!Run[name].apply(null, [r].concat(args));
      // lives are shared: a life taken back at the camp is the team's (placeholder default: each player may take one, up to the max)
      if (ok && name === 'campChoose' && r.lives !== coop.lives) { coop.lives = Math.min(Run.RUN_CFG.lives, r.lives); link(coop); log(coop, coop.names[p] + ' won back a life for the team (' + coop.lives + ' left).'); }
      if (ok && name === 'shopBuy') { // the tower is shared: every open shop asks the new price
        const price = Run.towerPrice(r);
        coop.runs.forEach(o => { if (o.shop) for (const x of o.shop.items) if (x.kind === 'tower' && !x.sold) x.price = price; });
      }
    } else if (name === 'arrange') { // moving things about in your own inventory: any time outside a battle
      if (coop.phase === 'battle') return false;
      ok = Run.arrange(r, args[0]);
    } else if (name === 'vote') {
      const id = args[0];
      if ((coop.phase !== 'prep' && coop.phase !== 'vote') || r.phase !== 'map' || !reachable(coop).includes(id)) return false;
      coop.votes[p] = id; ok = true;
    } else if (name === 'unvote') {
      if (coop.phase !== 'prep' && coop.phase !== 'vote') return false;
      coop.votes[p] = null; ok = true;
    } else if (name === 'ready') {
      if (coop.phase !== 'loadout' || !validKeys(r, args[0])) return false;
      coop.ready[p] = args[0].slice(); ok = true;
    } else if (name === 'unready') {
      if (coop.phase !== 'loadout') return false;
      coop.ready[p] = null; ok = true;
    } else return false;
    if (ok) sync(coop);
    return ok;
  }
  function setAway(coop, p, away) { if (coop.away[p] === !!away) return false; coop.away[p] = !!away; if (away) log(coop, coop.names[p] + ' left. Their part plays on its own.'); sync(coop); return true; }

  // what player p sees: their own run, with the shared map, lives and tower, and the team's state under .coop
  function view(coop, p) {
    const r = coop.runs[p], node = coop.at != null ? Run.node(r, coop.at) : null;
    const done = q => coop.phase === 'prep' ? coop.runs[q].phase === 'map' : coop.phase === 'vote' ? coop.votes[q] != null : coop.phase === 'loadout' ? !!coop.ready[q] : true;
    return Object.assign({}, r, {
      map: coop.map, tower: coop.tower, lives: coop.lives, at: coop.at, visited: coop.visited,
      result: coop.phase === 'over' ? coop.result : r.result,
      coop: {
        me: p, n: coop.n, names: coop.names.slice(), colours: COLOURS.slice(0, coop.n).map(c => c.hex), colourNames: COLOURS.slice(0, coop.n).map(c => c.name),
        phase: coop.phase, votes: coop.votes.slice(), ready: coop.ready.map(Boolean), away: coop.away.slice(), done: coop.names.map((x, q) => done(q)),
        battle: coop.battle, battles: Object.assign({}, coop.battles), result: coop.result, log: coop.log.slice(-8),
        extra: node && node.extra ? node.extra.map(e => e.name) : [],
      },
    });
  }

  const Coop = { MAX, COLOURS, hex, colourName, newCoop, act, sync, view, reachable, tally, battleSetup, finishBattle, setAway, link };
  if (inNode) module.exports = Coop; else root.Coop = Coop;
})(typeof window !== 'undefined' ? window : globalThis);
