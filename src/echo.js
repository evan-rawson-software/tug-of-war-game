// Tug of War demo: Echoes. An Echo is one player's side of one run battle, saved round by round. On a normal battle
// node you may fight an Echo instead of the AI: each round its base becomes the base that player really had that
// round (owner's decision, "Rebuild their real base"). The plan: https://claude.ai/artifact/YScHJLA5m6nGm1miNndvkH
// Until the Steam build there is no shared store: the web demo uses training Echoes made by test bots
// (echoes-training.js, made by tools/make-echoes.js) and your own past runs saved on this device.
// No DOM in this file. Every number marked placeholder is not a design decision.
(function (root) {
  const inNode = typeof module !== 'undefined' && module.exports;
  const D = inNode ? require('./data.js') : root.DATA;
  const Game = inNode ? require('./sim.js') : root.Game;
  const Run = inNode ? require('./run.js') : root.Run;
  const { CFG, FACTIONS, ELEMENTS, BUILDINGS } = D;
  const BASE = {}; BUILDINGS.forEach(b => { BASE[b.id] = b; });

  const ECHO_CFG = {
    // bump SIM_VERSION when sim.js or run.js change how a battle plays in a way the data tables don't show;
    // tests/echoes.js fails when the training Echoes no longer replay, as a reminder
    SIM_VERSION: 3,
    // matching steps (placeholders): floor distance, strength gap as a share of your strength
    steps: [{ floors: 0, gap: 0.15 }, { floors: 0, gap: 0.30 }, { floors: 1, gap: 0.15 }],
    maxBrought: 60,        // more copies than any inventory holds: a bound on Echoes from elsewhere
    pickFrom: 5,           // placeholder: pick at random among this many of the newest matches
    keepOwn: 60,           // placeholder: your own Echoes kept on this device
    rarity: { Bronze: 1, Silver: 2, Gold: 3 }, // placeholder strength formula, from the plan
    ownKey: 'tow-echoes-v1',
  };

  // ---- rules version: Echoes made under other rules are never served ----
  // worked out once, when this file loads, before any screen code can touch the data tables
  function fnv(str) { let h = 0x811c9dc5; for (let i = 0; i < str.length; i++) { h ^= str.charCodeAt(i); h = Math.imul(h, 16777619); } return (h >>> 0).toString(36); }
  // building names are display only: the two renamed on 2026-12-22 count under their old names here, so Echoes recorded
  // before the rename keep their version (drop this map the next time the rules change anyway)
  const OLD_NAMES = { d_light: 'Dawn Cannon', u_earth: 'Bonehurler' };
  const ruled = BUILDINGS.map(b => OLD_NAMES[b.id] ? Object.assign({}, b, { name: OLD_NAMES[b.id] }) : b);
  const RULES = 'r' + ECHO_CFG.SIM_VERSION + '-' + fnv(JSON.stringify([D.CFG, D.TYPE_TABLE, D.SUMMONS, ruled, D.START_CELLS, D.UNLOCK_ORDER, Run.RUN_CFG]));
  const rulesVersion = () => RULES;

  // ---- strength score (placeholder formula from the plan), from run state only ----
  function strength(run) {
    let s = 0;
    for (const e of run.pool) { const b = BASE[e.id]; if (b) s += ECHO_CFG.rarity[b.rarity] || 1; s += e.head || 0; } // each head start level counts as the old run upgrade did
    return s + run.relics.length + run.tower.bought + run.lives;
  }

  const tagsOf = (ids, list, key) => list.filter(t => ids.some(id => { const d = Run.defForId(id); return d && d[key] === t; }));
  const clone = x => JSON.parse(JSON.stringify(x));

  // ---- recording: begin before the battle starts, finish when it ends normally ----
  function begin(run, setup, opts) {
    opts = opts || {};
    const n = Run.node(run, run.at);
    const rec = {
      v: rulesVersion(), id: (opts.training ? 't' : 'y') + (run.seed >>> 0).toString(36) + '.' + n.id,
      name: opts.name || ownName(opts.at), training: !!opts.training, at: opts.at != null ? opts.at : Date.now(), runSeed: run.seed,
      floor: n.floor, tier: setup.enemy.tier, type: n.type, strength: strength(run),
      playerIds: setup.playerIds.slice(), factions: tagsOf(setup.playerIds, FACTIONS, 'faction'), elements: tagsOf(setup.playerIds, ELEMENTS, 'element'),
      tagBonus: clone(setup.opts.player.tagBonus || {}), rules: clone(setup.opts.player.rules || {}), tower: { hp: setup.opts.player.towerHp || 0, dmg: setup.opts.player.towerDmg || 0 },
      setup: clone({ enemy: setup.enemy, opts: setup.opts }), // what the check needs to replay this battle (the foe, AI or Echo)
      acts: [], rounds: [], result: null,
    };
    setup.opts.record = rec; // the sim fills acts and rounds as the battle is played
    return rec;
  }
  function finish(rec, won) {
    if (!rec || !rec.rounds.length) return null;
    rec.result = { won: !!won, rounds: rec.rounds.length };
    return rec;
  }
  function ownName(at) {
    const d = new Date(at != null ? at : Date.now());
    return 'Your Echo from ' + d.toLocaleDateString('en-US', { month: 'short', day: 'numeric' });
  }

  // ---- check: replay the Echo's own battle and require the same actions, bases and result ----
  function doAct(st, a) {
    const [, what, p, q, r, t] = a;
    if (what === 'place') return !!Game.place(st, 0, p, q, r, t);
    if (what === 'sell') return Game.sell(st, 0, p);
    if (what === 'upgrade') return Game.upgrade(st, 0, p, q);
    if (what === 'path') return Game.choosePath(st, 0, p, q);
    if (what === 'mine') return Game.upgradeMine(st, 0);
    if (what === 'tower') return Game.upgradeTower(st, 0);
    return false;
  }
  function check(ec) {
    const bad = why => ({ ok: false, why });
    if (!ec || ec.v !== rulesVersion()) return bad('other rules version');
    if (!ec.result || !Array.isArray(ec.rounds) || !ec.rounds.length || !Array.isArray(ec.acts)) return bad('incomplete');
    if (!Array.isArray(ec.playerIds) || !ec.playerIds.length || ec.playerIds.length > ECHO_CFG.maxBrought || new Set(ec.playerIds).size !== ec.playerIds.length) return bad('buildings brought');
    const foe = ec.setup && ec.setup.opts && ec.setup.opts.echo;
    for (const id of ec.playerIds.concat(ec.setup.enemy.pool, foe ? foe.playerIds : [])) if (!Run.defForId(id)) return bad('unknown building ' + id);
    const opts = clone(ec.setup.opts); delete opts.record;
    const st = Game.newBattle(ec.playerIds.slice(), clone(ec.setup.enemy), opts);
    let i = 0;
    for (let r = 0; r < ec.rounds.length; r++) {
      if (st.phase !== 'build') return bad('battle ended early');
      while (i < ec.acts.length && ec.acts[i][0] === st.round) { if (!doAct(st, ec.acts[i])) return bad('action refused in round ' + st.round); i++; }
      if (JSON.stringify(Game.snapshot(st.sides[0])) !== JSON.stringify(ec.rounds[r])) return bad('base differs in round ' + st.round);
      Game.startRound(st);
      let g = 0; while (st.phase === 'combat') { Game.tick(st, CFG.dt); if (++g > 1e6) return bad('stuck'); }
    }
    if (i !== ec.acts.length) return bad('actions after the last round');
    if (st.phase !== 'over') return bad('battle did not end');
    if ((st.winner === 0) !== ec.result.won) return bad('different result');
    return { ok: true, fingerprint: Game.fingerprint(st) };
  }

  // ---- the pool: training Echoes plus your own past runs ----
  function loadOwn() {
    try { const a = JSON.parse(root.localStorage.getItem(ECHO_CFG.ownKey) || '[]'); return Array.isArray(a) ? a.filter(e => e && e.v === rulesVersion()) : []; } catch (e) { return []; }
  }
  function saveOwn(rec) {
    if (!rec || !rec.result) return;
    try {
      const a = loadOwn().filter(e => e.id !== rec.id); a.push(rec);
      a.sort((x, y) => y.at - x.at);
      root.localStorage.setItem(ECHO_CFG.ownKey, JSON.stringify(a.slice(0, ECHO_CFG.keepOwn)));
    } catch (e) { /* storage full or blocked: the run still plays */ }
  }
  function pool() { return (root.ECHOES_TRAINING || []).filter(e => e.v === rulesVersion()).concat(loadOwn()); }

  // ---- matching ----
  // the parts of an Echo a battle node keeps (it is saved with the run)
  function forNode(ec) {
    return { id: ec.id, name: ec.name, training: !!ec.training, floor: ec.floor, strength: ec.strength, playerIds: ec.playerIds.slice(),
      factions: ec.factions.slice(), elements: ec.elements.slice(), tagBonus: clone(ec.tagBonus), rules: clone(ec.rules || {}), tower: clone(ec.tower), rounds: ec.rounds, result: clone(ec.result) };
  }
  function nodeRng(run, nodeId) { let a = ((run.seed >>> 0) ^ Math.imul(nodeId + 1, 0x9E3779B1)) | 0; return () => { a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
  // never an Echo from this run, never one met before in this run or already waiting on another node
  function match(run, node, list) {
    const taken = new Set(run.echoesMet || []);
    for (const row of run.map.floors) for (const n of row) if (n.echo) taken.add(n.echo.id);
    const me = Math.max(1, strength(run)), v = rulesVersion();
    const ok = list.filter(e => e && e.v === v && e.result && e.runSeed !== run.seed && !taken.has(e.id));
    for (const step of ECHO_CFG.steps) {
      const c = ok.filter(e => Math.abs(e.floor - node.floor) <= step.floors && Math.abs(e.strength - me) <= step.gap * me);
      if (!c.length) continue;
      c.sort((x, y) => (y.at - x.at) || (x.id < y.id ? -1 : x.id > y.id ? 1 : 0)); // newer first
      const top = c.slice(0, ECHO_CFG.pickFrom);
      return top[Math.floor(nodeRng(run, node.id)() * top.length)];
    }
    return null;
  }
  // called when the map shows: each normal battle node you can reach next gets an Echo if one matches, once.
  // Floor 1 is always the enemy AI (owner's decision after the tenth playtest: "AI first floor").
  // Only normal battle nodes: elites, the mid-run boss and the boss are always the AI (the mid-run boss: demo choice, 2026-12-19).
  function assign(run, list) {
    let changed = false;
    for (const id of Run.reachable(run)) {
      const n = Run.node(run, id);
      if (!n || n.type !== 'battle' || n.floor < 1 || n.echoTried) continue;
      n.echoTried = true; changed = true;
      const ec = match(run, n, list);
      if (ec) n.echo = forNode(ec);
    }
    return changed;
  }

  const Echo = { ECHO_CFG, rulesVersion, strength, begin, finish, check, loadOwn, saveOwn, pool, match, assign, forNode };
  if (inNode) module.exports = Echo; else root.Echo = Echo;
})(typeof window !== 'undefined' ? window : globalThis);
