// Tug of War: Run history, a list of past runs and lifetime stats opened from the title screen.
// (Its first name was the Chronicle, so the file, ids and storage key keep that word; players only see "Run history".)
// Every run played in run mode is recorded to localStorage under 'tugofwar.chronicle.v1'. The format is plain
// snake_case JSON so the Godot port can read it; docs/chronicle.md describes every field.
// It only watches the game: it wraps Run.newRun, Run.finishBattle, Run.settleReload and window.__battle.start,
// so the run rules (run.js) and the run and battle screens (run-ui.js, ui.js) need no changes. Load it after run-ui.js.
// The record-keeping core has no DOM and also runs in node (tests/chronicle.js).
(function (root) {
  const inNode = typeof module !== 'undefined' && module.exports;
  const KEY = 'tugofwar.chronicle.v1', VERSION = 1, KEEP_RUNS = 100, COMEBACK = 10; // comeback: won with your tower at 10% life or less

  // ---------- the store ----------
  const blankTotals = () => ({
    runs_started: 0, runs_won: 0, runs_lost: 0, runs_abandoned: 0,
    battles_won: 0, battles_lost: 0, battles_quit: 0, elites_won: 0, midbosses_won: 0, bosses_beaten: 0,
    kills: 0, damage: 0, crowns_earned: 0, relics_found: 0, tower_upgrades: 0, play_seconds: 0,
    best_floor: 0, fastest_win_seconds: 0, win_streak: 0, best_win_streak: 0,
    flawless_wins: 0, overtime_wins: 0, comeback_wins: 0, max_building_level: 0,
    wins_by_faction: {}, wins_by_element: {}, buildings: {},
  });
  const newStore = () => ({ format: 'tugofwar.chronicle', version: VERSION, runs: [], active: null, totals: blankTotals() });
  // a stored copy from an older or broken save is repaired field by field rather than thrown away
  function normalise(s) {
    if (!s || typeof s !== 'object' || s.format !== 'tugofwar.chronicle') return newStore();
    const t = Object.assign(blankTotals(), s.totals || {});
    return { format: 'tugofwar.chronicle', version: VERSION, runs: Array.isArray(s.runs) ? s.runs : [], active: s.active || null, totals: t };
  }

  // ---------- reading a run (run.js object) and a battle (sim.js state) ----------
  const baseOf = def => (def && (def.base || def.id)) || '';
  const iso = ms => new Date(ms).toISOString();
  function floorOf(run, id) { for (const row of run.map.floors) for (const n of row) if (n.id === id) return n.floor; return -1; }
  // "the build": the faction and the element with the most buildings in the pool (ties go to the earlier one in the pool)
  function mostOf(pool, field) {
    const c = {}; let best = '', n = 0;
    for (const p of pool) { c[p[field]] = (c[p[field]] || 0) + 1; if (c[p[field]] > n) { n = c[p[field]]; best = p[field]; } }
    return best;
  }
  function newRecord(run, now, partial) {
    return {
      id: 'run-' + run.seed + '-' + now, seed: run.seed, mode: 'solo', players: 1, partial: !!partial,
      started_at: iso(now), ended_at: '', play_seconds: 0, result: 'in_progress', end_reason: '',
      floor_reached: 0, floors_total: run.map.floors.length,
      battles_won: 0, battles_lost: 0, elites_won: 0, elites_fought: 0, midboss_fought: false, midboss_won: false, boss_fought: false,
      lives_left: run.lives, crowns_earned: 0, relics: [], kills: 0, damage: 0, tower_upgrades: 0, overtime_battles: 0,
      build: { faction: '', element: '' }, pool: [], buildings: {}, battles: [],
    };
  }
  // copy what the run object knows right now into the record
  function snapshot(rec, run) {
    rec.lives_left = run.lives;
    rec.crowns_earned = (run.stats && run.stats.crownsEarned) || 0;
    rec.relics = (run.relics || []).slice();
    rec.pool = (run.pool || []).map(p => ({ building: p.id, head_start: p.head || 0, faction: p.faction, element: p.element })); // head_start: levels it arrives higher (the run upgrades A and B are gone)
    rec.build = { faction: mostOf(run.pool || [], 'faction'), element: mostOf(run.pool || [], 'element') };
    let f = -1; for (const id of run.visited || []) f = Math.max(f, floorOf(run, id));
    rec.floor_reached = f + 1;
  }
  // one battle, from the sim state captured when it started (null when there is none, e.g. a reload mid-battle)
  function battleSummary(st, node, won, how) {
    const b = { floor: node.floor + 1, type: node.type, enemy: (node.echo && node.echo.name) || (node.enemy && node.enemy.name) || '', won: !!won,
      quit: how === 'quit', reloaded: how === 'reload', rounds: 0, kills: 0, damage: 0, tower_life_left: 0, tower_upgrades: 0,
      overtime: false, loadout: [], best_building: '', per_building: {} };
    if (!st) return b;
    const p = st.sides[0], OT = (root.DATA && root.DATA.CFG && root.DATA.CFG.overtimeFrom) || 10;
    b.rounds = st.round; b.overtime = st.round >= OT;
    b.tower_life_left = Math.round(100 * Math.max(0, p.towerHp) / (p.towerMaxHp || 1));
    b.tower_upgrades = p.towerLvl || 0;
    b.damage = Math.round(Object.values(p.dealt || {}).reduce((a, x) => a + x, 0));
    b.loadout = (p.loadout || []).map(baseOf);
    let top = null;
    for (const pl of p.placed) {
      const id = baseOf(pl.def), r = b.per_building[id] || (b.per_building[id] = { kills: 0, damage: 0, best_level: 0 });
      r.kills += pl.kills || 0; r.damage += Math.round(pl.dmgDone || 0); r.best_level = Math.max(r.best_level, pl.level || 1);
      b.kills += pl.kills || 0;
      if (!top || r.damage > top[1]) top = [id, r.damage];
    }
    b.best_building = top && top[1] > 0 ? top[0] : '';
    return b;
  }

  // ---------- recording ----------
  function startRun(store, run, now) {
    if (store.active && store.active.seed !== run.seed) abandon(store, now);
    if (store.active && store.active.seed === run.seed) return store.active;
    store.active = newRecord(run, now, false); store.totals.runs_started++;
    return store.active;
  }
  // the record for this run, made on the spot when it is missing (a run started before Run history existed)
  function activeFor(store, run, now) {
    if (store.active && store.active.seed === run.seed) return store.active;
    if (store.active) abandon(store, now);
    store.active = newRecord(run, now, true); store.totals.runs_started++;
    return store.active;
  }
  function addBuildingTotals(t, id, f) {
    const r = t.buildings[id] || (t.buildings[id] = { brought: 0, wins_with: 0, kills: 0, damage: 0, runs: 0 });
    for (const k in f) r[k] = (r[k] || 0) + f[k];
  }
  function recordBattle(store, run, node, st, won, how, now) {
    const rec = activeFor(store, run, now), t = store.totals, b = battleSummary(st, node, won, how);
    rec.battles.push(b);
    if (won) rec.battles_won++; else rec.battles_lost++;
    if (node.type === 'elite') { rec.elites_fought++; if (won) { rec.elites_won++; t.elites_won++; } }
    if (node.type === 'midboss') { rec.midboss_fought = true; if (won) { rec.midboss_won = true; t.midbosses_won = (t.midbosses_won || 0) + 1; } } // the mid-run boss (two acts, 2026-12-19)
    if (node.type === 'boss') rec.boss_fought = true;
    rec.kills += b.kills; rec.damage += b.damage; rec.tower_upgrades += b.tower_upgrades; if (b.overtime) rec.overtime_battles++;
    if (won) t.battles_won++; else t.battles_lost++;
    if (b.quit) t.battles_quit++;
    t.kills += b.kills; t.damage += b.damage; t.tower_upgrades += b.tower_upgrades;
    if (won && b.overtime) t.overtime_wins++;
    if (won && st && b.tower_life_left <= COMEBACK) t.comeback_wins++;
    const firstUse = {};
    for (const id of b.loadout) {
      const rb = rec.buildings[id] || (rec.buildings[id] = { brought: 0, kills: 0, damage: 0, best_level: 0 });
      if (!rb.brought) firstUse[id] = 1;
      rb.brought++;
      addBuildingTotals(t, id, { brought: 1, wins_with: won ? 1 : 0, runs: firstUse[id] ? 1 : 0 });
    }
    for (const id in b.per_building) {
      const x = b.per_building[id], rb = rec.buildings[id] || (rec.buildings[id] = { brought: 0, kills: 0, damage: 0, best_level: 0 });
      rb.kills += x.kills; rb.damage += x.damage; rb.best_level = Math.max(rb.best_level, x.best_level);
      addBuildingTotals(t, id, { kills: x.kills, damage: x.damage });
      t.max_building_level = Math.max(t.max_building_level, x.best_level);
    }
    snapshot(rec, run);
    return b;
  }
  // close the active record and move it into the list
  function close(store, rec, result, reason, now) {
    const t = store.totals;
    rec.result = result; rec.end_reason = reason; rec.ended_at = iso(now);
    t.crowns_earned += rec.crowns_earned; t.relics_found += rec.relics.length; t.play_seconds += rec.play_seconds;
    t.best_floor = Math.max(t.best_floor, rec.floor_reached);
    if (result === 'won') {
      t.runs_won++; t.win_streak++; t.best_win_streak = Math.max(t.best_win_streak, t.win_streak); t.bosses_beaten++;
      if (rec.lives_left >= 3) t.flawless_wins++;
      if (rec.play_seconds > 0 && (!t.fastest_win_seconds || rec.play_seconds < t.fastest_win_seconds)) t.fastest_win_seconds = rec.play_seconds;
      if (rec.build.faction) t.wins_by_faction[rec.build.faction] = (t.wins_by_faction[rec.build.faction] || 0) + 1;
      if (rec.build.element) t.wins_by_element[rec.build.element] = (t.wins_by_element[rec.build.element] || 0) + 1;
    } else {
      t.win_streak = 0;
      if (result === 'lost') t.runs_lost++; else t.runs_abandoned++;
    }
    store.runs.unshift(rec); if (store.runs.length > KEEP_RUNS) store.runs.length = KEEP_RUNS;
    if (store.active === rec) store.active = null;
  }
  function abandon(store, now) { if (store.active) close(store, store.active, 'abandoned', 'new_run', now); }
  function endRun(store, run, now) {
    if (store.runs[0] && store.runs[0].seed === run.seed && !store.active) return store.runs[0]; // already closed
    const rec = activeFor(store, run, now); snapshot(rec, run);
    const reason = rec.boss_fought ? (run.result === 'won' ? 'boss_won' : 'boss_lost') : 'no_lives';
    close(store, rec, run.result === 'won' ? 'won' : 'lost', reason, now);
    return rec;
  }
  function addTime(store, seed, sec) { if (store.active && store.active.seed === seed) store.active.play_seconds += sec; }

  const core = { KEY, VERSION, newStore, normalise, battleSummary, startRun, recordBattle, endRun, addTime, abandon };
  if (inNode) { module.exports = core; return; }

  // ================= browser: storage, hooks and the tab =================
  const doc = root.document, $ = id => doc.getElementById(id);
  let store = load(), dirty = false;
  function load() { try { return normalise(JSON.parse(root.localStorage.getItem(KEY) || 'null')); } catch (e) { return newStore(); } }
  function save() { dirty = false; try { root.localStorage.setItem(KEY, JSON.stringify(store)); } catch (e) { /* storage full or blocked: the game still plays */ } }
  const now = () => Date.now();

  // ---------- hooks (watching only; each one returns exactly what the wrapped function returns) ----------
  const Run = root.Run, B = root.__battle;
  let lastSt = null; // the sim state of the battle in progress, taken when it starts
  if (B && B.start) {
    const start = B.start;
    B.start = function () { const r = start.apply(this, arguments); lastSt = root.__demo ? root.__demo.st : null; return r; };
  }
  function watchEnd(name, how) {
    const orig = Run[name];
    Run[name] = function (run) {
      const ok0 = run && run.phase === 'loadout' && run.at != null, node = ok0 ? Run.node(run, run.at) : null, st = lastSt;
      const res = orig.apply(this, arguments);
      if (res && node && node.enemy) {
        try {
          // lastSt is always this node's battle: a new battle replaces it, and it is cleared once recorded
          const won = name === 'finishBattle' && !!arguments[1], live = how === 'reload' ? null : st;
          recordBattle(store, run, node, live, won, how === 'reload' ? 'reload' : live && live.quit ? 'quit' : '', now());
          lastSt = null;
          if (run.phase === 'over') endRun(store, run, now());
          save();
        } catch (e) { /* a recording problem must never stop the run */ }
      }
      return res;
    };
  }
  if (Run) {
    const newRun = Run.newRun;
    Run.newRun = function () { const run = newRun.apply(this, arguments); try { startRun(store, run, now()); save(); } catch (e) { /* ignore */ } return run; };
    watchEnd('finishBattle', ''); watchEnd('settleReload', 'reload');
  }
  // play time: counted in 5-second steps while a run is open and the page is in view
  setInterval(() => {
    const run = root.__run; if (!run || run.phase === 'over' || doc.visibilityState !== 'visible') return;
    addTime(store, run.seed, 5); dirty = true;
  }, 5000);
  setInterval(() => { if (dirty) save(); }, 30000);
  doc.addEventListener('visibilitychange', () => { if (dirty) save(); });
  root.addEventListener('pagehide', () => { if (dirty) save(); });

  // ---------- the tab ----------
  const esc = (B && B.esc) || (s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c])));
  const FCOL = (B && B.FCOL) || {}, ECOL = (B && B.ECOL) || {};
  const DEF = (root.Game && root.Game.DEF) || {};
  const nameOf = id => (DEF[id] && DEF[id].name) || id;
  const unitOf = id => (DEF[id] && DEF[id].unit && DEF[id].unit.name) || '';
  const dot = c => `<span class="dot" style="background:${c || '#888'}"></span>`;
  const num = n => Math.round(n || 0).toLocaleString('en-US');
  function dur(sec) {
    if (!sec) return '–';
    const m = Math.round(sec / 60); if (m < 1) return 'under 1 min';
    return m < 60 ? m + ' min' : Math.floor(m / 60) + ' h ' + (m % 60) + ' min';
  }
  const day = s => { try { return new Date(s).toLocaleDateString(undefined, { month: 'short', day: 'numeric' }); } catch (e) { return ''; } };
  const RES = { won: ['Run won', 'won'], lost: ['Run lost', 'lost'], abandoned: ['Left unfinished', 'left'], in_progress: ['In progress', 'live'] };
  const TYPE = { battle: 'Battle', elite: 'Elite', boss: 'Boss' };
  let tab = 'runs', clearArmed = 0;

  const CSS = `
#screenChronicle{padding-bottom:110px;position:relative;z-index:0}
#screenChronicle::before{content:"";position:fixed;inset:0;z-index:-1;background:radial-gradient(ellipse at 50% 0%,#2B2533,#14121A 55%,#0A090D)}
#chBody{max-width:960px;margin:0 auto}
#chTabs{display:flex;justify-content:center;gap:8px;margin:0 0 12px}
#chTabs .btn{min-width:120px}
.chGrid{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;padding:12px}
.chGrid>div{min-width:0}
.chGrid .v{font-family:Cinzel,Georgia,serif;font-size:22px;font-weight:700;color:#f8dc93;line-height:1.1}
.chGrid .k{font-size:12px;color:var(--mute)}
@media (max-width:380px){.chGrid{grid-template-columns:1fr 1fr}}
.chList{display:grid;grid-template-columns:1fr 1fr;gap:4px 12px;padding:10px 12px;font-size:14px}
.chList>div{display:flex;justify-content:space-between;gap:8px;border-bottom:1px solid #ffffff14;padding:3px 0}
.chList b{color:#f8dc93;font-variant-numeric:tabular-nums}
@media (max-width:560px){.chList{grid-template-columns:1fr}}
details.row.chRun{display:block;padding:0;margin-bottom:8px}
.chRun>summary{list-style:none;cursor:pointer;display:flex;gap:10px;align-items:center;padding:10px;min-height:56px}
.chRun>summary::-webkit-details-marker{display:none}
.chRun>summary .grow{flex:1;min-width:0}
.chRun>summary .meta{font-size:12px;color:var(--mute)}
.chRun>summary::after{content:"▸";font-size:14px;color:var(--mute)}
.chRun[open]>summary::after{content:"▾"}
.chRes{flex:0 0 auto;min-width:72px;text-align:center;padding:3px 6px;border-radius:6px;font-family:Cinzel,Georgia,serif;font-size:12px;font-weight:700;border:2px solid #6b4a24}
.chRes.won{background:#e8b84f;color:#2a1806}.chRes.lost{background:#6b2a24;color:#f8e4d8}.chRes.left{background:#00000022;color:#6a5640}.chRes.live{background:#2e5d8a;color:#eef4ff}
.chMore{padding:0 10px 10px;font-size:13px}
.chMore table{width:100%;border-collapse:collapse;margin-top:4px}
.chMore td,.chMore th{padding:3px 4px;border-bottom:1px solid #6b4a2440;text-align:left}
.chMore .n{text-align:right;font-variant-numeric:tabular-nums}
.chTop{padding:4px 12px 10px}
.chTop .r{display:flex;gap:8px;align-items:baseline;padding:4px 0;border-bottom:1px solid #ffffff14}
.chTop .r .grow{flex:1;min-width:0}
.chTop .r b{color:#f8dc93;font-variant-numeric:tabular-nums}
.chEmpty{text-align:center;padding:18px 12px}
`;

  function statGrid(items) { return '<div class="chGrid">' + items.map(([k, v]) => `<div><div class="v">${v}</div><div class="k">${k}</div></div>`).join('') + '</div>'; }
  function runRow(r) {
    const [label, cls] = RES[r.result] || RES.lost;
    const build = r.build && r.build.faction ? `${dot(FCOL[r.build.faction])}${esc(r.build.faction)} · ${dot(ECOL[r.build.element])}${esc(r.build.element)}` : 'No buildings yet';
    const top = Object.entries(r.buildings || {}).sort((a, b) => b[1].brought - a[1].brought || b[1].damage - a[1].damage).slice(0, 3).map(([id]) => esc(nameOf(id)));
    const battles = (r.battles || []).map(b => `<tr><td>${b.floor}</td><td>${TYPE[b.type] || esc(b.type)}: ${esc(b.enemy)}</td><td>${b.won ? 'Won' : b.quit ? 'Quit' : b.reloaded ? 'Reloaded' : 'Lost'}</td><td class="n">${b.rounds || '–'}</td><td class="n">${num(b.kills)}</td></tr>`).join('');
    return `<details class="row chRun"><summary><span class="chRes ${cls}">${label}</span><div class="grow"><div><b>Floor ${r.floor_reached} of ${r.floors_total}</b> · ${build}</div>` +
      `<div class="meta">${day(r.started_at)} · ${dur(r.play_seconds)} · ${r.battles_won} won, ${r.battles_lost} lost · seed ${r.seed}</div></div></summary>` +
      `<div class="chMore"><div><b>Most brought:</b> ${top.length ? top.join(', ') : 'none brought yet'}${r.pool && r.pool.length ? ` <span class="mute">(${r.pool.length} in the pool)</span>` : ''}</div>` +
      `<div class="mute">Kills ${num(r.kills)} · damage ${num(r.damage)} · crowns earned ${num(r.crowns_earned)} · relics ${(r.relics || []).length} · lives left ${r.lives_left}</div>` +
      (battles ? `<table><tr><th>Floor</th><th>Enemy</th><th>Result</th><th class="n">Rounds</th><th class="n">Kills</th></tr>${battles}</table>` : '<div class="mute">No battles fought.</div>') +
      (r.partial ? '<div class="mute small">Started before Run history was added, so the start of this run is missing.</div>' : '') + '</div></details>';
  }
  function renderRuns(body) {
    const list = (store.active ? [store.active] : []).concat(store.runs);
    if (!list.length) { body.insertAdjacentHTML('beforeend', '<div class="stone chEmpty"><b>No runs yet.</b><div class="mute">Start a run and it shows up here, battle by battle.</div></div>'); return; }
    body.insertAdjacentHTML('beforeend', `<div class="mute small" style="margin:0 0 6px">${list.length === 1 ? 'Your run so far. Tap it to see its battles.' : 'Your last ' + list.length + ' runs, newest first. Tap a run to see its battles.'}</div>` + list.map(runRow).join(''));
  }
  function topList(title, rows, empty) {
    return `<div class="secH"><span>${title}</span></div><div class="stone chTop">` + (rows.length ? rows.join('') : `<div class="mute">${empty}</div>`) + '</div>';
  }
  function renderTotals(body) {
    const t = store.totals, done = t.runs_won + t.runs_lost, rate = done ? Math.round(100 * t.runs_won / done) + '%' : '–';
    // Totals are banked when a run ends; show the run in progress too, so the numbers match the Runs tab.
    const a = store.active || {}, live = a.play_seconds || 0;
    body.insertAdjacentHTML('beforeend', '<div class="stone">' + statGrid([
      ['Runs', num(t.runs_started)], ['Runs won', num(t.runs_won)], ['Win rate', rate],
      ['Kills', num(t.kills)], ['Best floor', Math.max(t.best_floor, a.floor_reached || 0) || '–'], ['Time played', dur(t.play_seconds + live)],
    ]) + '</div>');
    const L = [
      ['Battles won', t.battles_won], ['Battles lost', t.battles_lost], ['Elites beaten', t.elites_won], ['Mid-run bosses beaten', t.midbosses_won || 0], ['Bosses beaten', t.bosses_beaten],
      ['Wins with no life lost', t.flawless_wins], ['Best win streak', t.best_win_streak], ['Fastest win', dur(t.fastest_win_seconds)],
      ['Wins in overtime', t.overtime_wins], ['Comeback wins', t.comeback_wins], ['Damage dealt', num(t.damage)],
      ['Crowns earned', num(t.crowns_earned + (a.crowns_earned || 0))], ['Relics found', t.relics_found + (a.relics || []).length], ['Tower upgrades bought', t.tower_upgrades],
      ['Highest building level', t.max_building_level || '–'], ['Runs left unfinished', t.runs_abandoned],
    ];
    body.insertAdjacentHTML('beforeend', '<div class="secH"><span>Lifetime</span></div><div class="stone chList">' +
      L.map(([k, v]) => `<div><span>${k}</span><b>${typeof v === 'number' ? num(v) : v}</b></div>`).join('') + '</div>');
    const B5 = Object.entries(t.buildings || {});
    const fav = B5.filter(e => e[1].brought).sort((a, b) => b[1].brought - a[1].brought || b[1].wins_with - a[1].wins_with).slice(0, 5)
      .map(([id, r]) => `<div class="r"><div class="grow">${dot(FCOL[(DEF[id] || {}).faction])}${esc(nameOf(id))}<div class="mute small">${num(r.wins_with)} ${r.wins_with === 1 ? 'win' : 'wins'} in ${num(r.brought)} ${r.brought === 1 ? 'battle' : 'battles'}</div></div><b>${num(r.brought)}</b></div>`);
    body.insertAdjacentHTML('beforeend', topList('Favourite buildings', fav, 'Bring buildings to battles and your favourites show up here.'));
    const dead = B5.filter(e => e[1].kills).sort((a, b) => b[1].kills - a[1].kills).slice(0, 5)
      .map(([id, r]) => `<div class="r"><div class="grow">${esc(unitOf(id) ? unitOf(id) + 's' : nameOf(id))}<div class="mute small">from ${esc(nameOf(id))} · ${num(r.damage)} damage</div></div><b>${num(r.kills)}</b></div>`);
    body.insertAdjacentHTML('beforeend', topList('Deadliest units (kills)', dead, 'No kills yet.'));
    const wins = Object.entries(t.wins_by_faction || {}).sort((a, b) => b[1] - a[1]);
    body.insertAdjacentHTML('beforeend', topList('Runs won by faction', wins.map(([f, n]) => `<div class="r"><div class="grow">${dot(FCOL[f])}${esc(f)}</div><b>${num(n)}</b></div>`), 'Win a run and the faction your pool leaned on shows up here.'));
    const wrap = doc.createElement('div'); wrap.style.cssText = 'margin-top:16px;text-align:center';
    const clr = doc.createElement('button'); clr.className = 'btn'; clr.id = 'btnChClear'; clr.textContent = 'Clear run history';
    clr.onclick = () => {
      const n = now();
      if (n - clearArmed < 6000) { clearArmed = 0; store = newStore(); if (root.__run && root.__run.phase !== 'over') startRun(store, root.__run, n); save(); render(); return; }
      clearArmed = n; clr.textContent = 'Tap again: deletes every record on this device';
      setTimeout(() => { if (clearArmed === n) { clearArmed = 0; clr.textContent = 'Clear run history'; } }, 6000);
    };
    wrap.appendChild(clr); body.appendChild(wrap);
  }
  function render() {
    const body = $('chBody'); body.innerHTML = '';
    body.insertAdjacentHTML('beforeend', '<div class="banner"><h2>Run history</h2><div class="sub">Every run you play, and your lifetime totals. Kept on this device.</div></div>');
    const tabs = doc.createElement('div'); tabs.id = 'chTabs'; tabs.className = 'picks'; tabs.setAttribute('role', 'tablist');
    [['runs', 'Runs'], ['totals', 'Totals']].forEach(([k, label]) => {
      const b = doc.createElement('button'); b.className = 'btn'; b.id = 'chTab-' + k; b.textContent = label;
      b.setAttribute('role', 'tab'); b.setAttribute('aria-selected', String(tab === k)); b.setAttribute('aria-pressed', String(tab === k));
      b.onclick = () => { tab = k; render(); }; tabs.appendChild(b);
    });
    body.appendChild(tabs);
    if (tab === 'runs') renderRuns(body); else renderTotals(body);
  }
  function open() {
    if (dirty) save();
    store = load(); tab = 'runs';
    doc.querySelectorAll('#app > section').forEach(s => { s.hidden = s.id !== 'screenChronicle'; });
    if (root.S3) root.S3.hide('s3Title');
    $('runBar').hidden = true; $('runHud').hidden = true; root.scrollTo(0, 0);
    render(); $('chBar').hidden = false;
  }
  function close2() { $('chBar').hidden = true; if (root.__runUi) root.__runUi.toTitle(); }

  // build the screen and its title-screen button
  const style = doc.createElement('style'); style.id = 'chCss'; style.textContent = CSS; doc.head.appendChild(style);
  const sec = doc.createElement('section'); sec.id = 'screenChronicle'; sec.hidden = true; sec.innerHTML = '<div id="chBody"></div>';
  $('app').appendChild(sec);
  const bar = doc.createElement('div'); bar.id = 'chBar'; bar.className = 'dock'; bar.hidden = true;
  bar.innerHTML = '<div class="in" style="justify-content:flex-end"><button class="btn gold" id="btnChBack">Back to the title</button></div>';
  doc.body.appendChild(bar); $('btnChBack').onclick = close2;
  const menu = doc.querySelector('#screenTitle .menu');
  if (menu) {
    const b = doc.createElement('button'); b.className = 'btn'; b.id = 'btnChronicle'; b.textContent = 'Run history';
    b.onclick = open;
    const test = $('btnTest'); if (test && test.parentNode === menu) menu.insertBefore(b, test.nextSibling); else menu.appendChild(b);
  }
  // every other screen change goes through run-ui.js and hides our section; take the dock bar away with it
  new MutationObserver(() => { if (sec.hidden) bar.hidden = true; }).observe(sec, { attributes: true, attributeFilter: ['hidden'] });

  root.Chronicle = Object.assign({ open, get store() { return store; }, save }, core);
})(typeof window !== 'undefined' ? window : globalThis);
