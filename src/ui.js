// Tug of War battle demo: screens and drawing.
(function () {
  const { CFG, BUILDINGS, FACTIONS, ELEMENTS, BONUS_INFO } = DATA;
  const FCOL = { Humans: '#3F6FB5', Dwarves: '#A8742A', Elves: '#2E8B57', Orcs: '#8A4B2A', Undead: '#6B5B95', Demons: '#A12F3B' };
  const ECOL = { Fire: '#F28A3C', Frost: '#9FD8F5', Storm: '#D9C8FF', Earth: '#C9A66B', Shadow: '#B9A4E6', Light: '#F2E3A0' };
  const TYPES = ['Slashing', 'Piercing', 'Magic', 'Siege', 'Other'];
  const TRAIT = {
    mark: 'Mark', guard: 'Taunt', reach: 'Hits flyers', cloak: 'Cloaked until it attacks', lifesteal: 'Life drain', splash: 'Splash',
    slow: 'Slow on hit', stunFirst: 'Stun on first hit', towerBonus: '+50% damage to towers', breach: 'Breach shot', heal: 'Heals allies', summonOnDeath: 'Revives once as a Skeleton',
    deathBurst: 'Explodes on death', growOnKill: 'Bloodlust', execute: 'Finisher', shred: 'Sunder', weaken: 'Rune of Weakness', pierce: 'Piercing shot',
    harpoon: 'Harpoon', backline: 'Targets the back line', regen: 'Regeneration', bristle: 'Bristle', burn: 'Burn', chain1: 'Chains to 1 extra enemy',
    towerDive: 'Tower dive', launch: 'Flings goblins', summonOnKill: 'Kills rise as Skeletons', harvest: 'Soul harvest', ramp: 'Ramping damage',
    ward: '20% less damage taken', charge: 'Thunder charge', consecrate: 'Consecrate', devoted: 'Consecrate partner', spray: 'Flame spray', ignite: 'Sets targets burning',
    quake: 'Quake', howl: 'Howl', hex: 'Hex', spears: 'Set spears', challenge: 'Challenge', feast: 'Bone feast', stomp: 'Brimstone stomp',
  };
  const $ = id => document.getElementById(id);
  const el = (tag, cls, html) => { const e = document.createElement(tag); if (cls) e.className = cls; if (html != null) e.innerHTML = html; return e; };
  const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const r1 = x => Math.round(x * 10) / 10;
  let seed = Math.floor(Math.random() * 1e9), enemy = null, picked = [], filter = 'All', filterE = 'All';
  // run mode (set by run-ui.js through window.__battle): null in the single-battle test mode
  let runCtx = null, runEnd = null;
  // co-op battle (set through window.__battle.coop): null in a solo battle. me is this player's base; the host runs the battle
  let co = null;
  const mi = () => co ? co.me : 0, mySide = () => st.sides[mi()], foeSide = () => st.sides[mi() + 1];
  const colOf = k => window.Coop ? window.Coop.hex(k) : co.cols[k]; // this device's colours (Colourblind-safe swaps them)
  const pcol = u => co && u.side === 0 && colOf(u.owner >> 1);
  let battleN = 0, st = null, rot = false, selCard = null, selUid = null, selUnit = null, fast = false, lastPhase = '', hint = '', overAt = 0, reported = false, drawn = [], tickN = 0, kTap = 1;

  const cap = s => String(s).charAt(0).toUpperCase() + String(s).slice(1);
  const coin = n => `<span class="coin" aria-hidden="true"></span>${n}`;
  const ord = n => n + (n % 100 > 10 && n % 100 < 14 ? 'th' : ['th', 'st', 'nd', 'rd'][n % 10] || 'th');
  const lv = n => `<span class="lv">Lv ${n}</span>`;
  const TT = DATA.TYPE_TABLE, ARM = ['Unarmored', 'Light', 'Medium', 'Heavy'], DMG = ['Slashing', 'Piercing', 'Magic', 'Siege'];
  const hintParts = (lead, a, b) => lead + ': ' + [a[1] && a[0] + ' ' + a[1], b[1] && b[0] + ' ' + b[1]].filter(Boolean).join(', ');
  const dmgHint = dt => hintParts(dt, ['strong vs', ARM.find(a => TT[dt][a] > 1)], ['weak vs', ARM.find(a => TT[dt][a] < 1)]) + (dt === 'Siege' ? ', +' + Math.round((CFG.structSiege - 1) * 100) + '% vs towers' : '');
  const armHint = at => hintParts(at + ' armor', ['weak to', DMG.find(d => TT[d][at] > 1)], ['resists', DMG.find(d => TT[d][at] < 1)]);
  const counterHint = u => dmgHint(u.dt) + ' · ' + armHint(u.at);
  const traitWords = t => Object.keys(t || {}).map(k => k === 'firstMult' ? 'First attack ×' + t[k] + ' damage' : TRAIT[k]).filter(Boolean);

  // ---------- loadout screen ----------
  function scout() {
    enemy = Game.rollEnemy(seed++);
    $('scout').innerHTML = `<b class="goldt cap">Scouting report</b><br>Factions: <b>${enemy.factions.join('</b>, <b>')}</b><br>Elements: ${enemy.elements.join(', ')}<br>Enemy tower: <b>${CFG.towerHp.toLocaleString('en-US')}</b> life<br><span class="mute">Brings 6 kinds of building, all hidden, and may place more than one of each. Battlefield modifier: none.</span><br>`;
    const b = el('button', 'btn', 'Reroll enemy'); b.style.marginTop = '6px'; b.onclick = scout; $('scout').appendChild(b);
  }
  function filterRow(host, names, cur, set) {
    host.innerHTML = '';
    names.forEach(name => { const b = el('button', 'btn', name); b.setAttribute('aria-pressed', String(cur === name)); b.onclick = () => { set(name); renderLoadout(); }; host.appendChild(b); });
  }
  // a building card: the compact layout from cards.js (picture, icons, short ability, partner)
  function cardBody(card, b, extra) {
    card.insertAdjacentHTML('beforeend', Cards.compact(b, { title: extra || '' }));
    return card;
  }
  let loadSel = null; // the building whose stats show on the loadout shelf
  function renderLoadout() {
    $('loadH').textContent = runCtx ? runCtx.title : 'Choose your loadout';
    $('loadSub').textContent = runCtx ? 'Pick up to 6 from your pool. Your base resets every battle; only the pool carries over.' : 'All numbers are placeholders and every building is a first draft.';
    $('btnLoadBack').hidden = !!runCtx;
    filterRow($('filters'), ['All'].concat(FACTIONS), filter, v => { filter = v; });
    filterRow($('filtersE'), ['All'].concat(ELEMENTS), filterE, v => { filterE = v; });
    const c = $('cards'); c.innerHTML = ''; c.className = 'shelfHost';
    const list = (runCtx ? runCtx.ids.map(id => Game.DEF[id]) : BUILDINGS).filter(b => (filter === 'All' || b.faction === filter) && (filterE === 'All' || b.element === filterE));
    const full = picked.length >= CFG.loadout;
    const toggle = id => { if (picked.includes(id)) picked = picked.filter(x => x !== id); else if (picked.length < CFG.loadout) picked.push(id); loadSel = id; renderLoadout(); };
    const pickBtn = (b, long) => {
      const on = picked.includes(b.id), p = el('button', 'btn pick' + (long ? ' gold' : ''), on ? (long ? 'Remove from loadout' : '✓ Added') : full ? 'Loadout full' : (long ? '+ Add to loadout' : '+ Add'));
      p.type = 'button'; p.setAttribute('aria-pressed', String(on)); p.setAttribute('aria-label', (on ? 'Remove ' : 'Add ') + b.name);
      p.disabled = !on && full; p.onclick = () => toggle(b.id); return p;
    };
    // the shop-style shelf (cards.js): tap a building for its stats; + Add on the tile or in the stats adds it
    const head = id => (runCtx && runCtx.heads && runCtx.heads[id]) || 0; // a head start: arrives that many levels higher
    const sh = Cards.shelf(list.map(b => ({ def: b, price: b.cost, cls: picked.includes(b.id) ? 'added' : full ? 'full' : '', quick: pickBtn(b), actions: () => [pickBtn(b, true)],
      badge: head(b.id) ? `<span class="chip goldt" data-tip="Arrives at level ${1 + head(b.id)} in every battle">Lv ${1 + head(b.id)}</span>` : '',
      detail: () => Cards.sheet(b, { title: head(b.id) ? ` <span class="chip goldt">Head start: arrives at level ${1 + head(b.id)}</span>` : '' }) })),
      { sel: list.findIndex(b => b.id === loadSel), label: 'Buildings', onSel: i => { loadSel = list[i].id; } });
    c.appendChild(sh); sh.settle();
    if (!list.length) c.appendChild(el('div', 'mute', 'No building matches both filters.'));
    $('picked').innerHTML = `<b>Loadout ${picked.length}/${CFG.loadout}</b>` + (full ? ' <span class="goldt">Full: remove one to swap.</span>' : '') + (picked.length ? `<span class="names">${picked.map(id => esc(Game.DEF[id].name)).join(', ')}</span>` : '<span class="names">Tap a building for its stats. + Add brings it.</span>');
    $('btnStart').disabled = picked.length === 0;
    // the war table: the scouted enemy on the map, your picks as miniatures; tapping one takes it out
    const w = runCtx ? runCtx.war : null, en = w ? w.enemy : { factions: enemy.factions, elements: enemy.elements, kinds: (enemy.pool || []).length || 6, towerHp: CFG.towerHp, startLevel: 1 };
    if (window.S3) S3.show('s3War', 'war', { key: 'war' + (w ? w.key : 'test' + enemy.seed), enemy: en, picks: picked.map(id => Game.DEF[id]) },
      i => { if (picked[i] == null) return; picked.splice(i, 1); renderLoadout(); });
  }
  // hides every screen of the page (the run screens too) except the one shown
  function show(id) { document.querySelectorAll('#app > section').forEach(s => { s.hidden = s.id !== id; }); window.scrollTo(0, 0); }

  // ---------- battle screen ----------
  function startBattle(playerIds, foe, opts) {
    battleN++; st = playerIds ? Game.newBattle(playerIds, foe, opts) : Game.newBattle(picked, enemy); selCard = (playerIds || picked)[0]; selUid = null; selUnit = null; lastPhase = ''; hint = ''; overAt = 0; reported = false;
    $('unitInfo').hidden = true;
    show('screenBattle'); renderAll();
  }
  // with your base on the battlefield (3D), the lane stays big in both phases; the flat view keeps a short lane over the grid
  const laneH = (build, mg) => build && !mg ? (window.innerHeight < 780 ? 120 : 150) : Math.max(mg ? 300 : 260, Math.min(mg ? 430 : 380, Math.round(window.innerHeight * (mg ? 0.5 : 0.48))));
  function renderAll() {
    const build = st.phase === 'build', mg = !!mergedBase();
    $('build').hidden = !build; $('startBar').hidden = !build; $('combatBar').hidden = build;
    $('screenBattle').classList.toggle('merged', mg);
    if (mg) $('laneWrap').dataset.tut = 'grid'; else delete $('laneWrap').dataset.tut;
    $('lane').dataset.h = laneH(build, mg);
    speedLabel();
    renderHud(); if (build) renderBuild();
  }
  function renderHud() {
    const p = st.sides[0], e = st.sides[1]; // the two towers (one shared tower per team in co-op)
    // the pale strip behind each fill trails it, so a hit shows how much it took
    const hy = Math.max(0, 100 * p.towerHp / p.towerMaxHp) + '%', hf = Math.max(0, 100 * e.towerHp / e.towerMaxHp) + '%';
    $('hpYou').style.width = $('hpYouC').style.width = hy;
    $('hpFoe').style.width = $('hpFoeC').style.width = hf;
    $('hpYouT').textContent = Math.max(0, Math.ceil(p.towerHp)) + ' / ' + p.towerMaxHp;
    $('hpFoeT').textContent = Math.max(0, Math.ceil(e.towerHp)) + ' / ' + e.towerMaxHp;
    // overtime shows over the battlefield, with its current bonus (Evan, 2026-12-19, after critic pass 11: "Add all three")
    const otNow = st.phase !== 'over' ? Game.overtimePush(st.round) : 0, otTag = otNow ? `<span class="otTag" title="Overtime: every unit deals more damage each round">Overtime +${Math.round(otNow * 100)}%</span>` : '';
    if (st.phase === 'build') { $('phaseT').textContent = 'Round ' + st.round; $('phaseS').innerHTML = 'Build phase' + otTag; }
    else if (st.phase === 'combat') { const left = Math.max(0, CFG.roundTime - st.t); $('phaseT').textContent = 'Round ' + st.round; $('phaseS').innerHTML = 'Combat · 0:' + String(Math.ceil(left)).padStart(2, '0') + otTag; $('timer').style.width = (100 * st.t / CFG.roundTime) + '%'; }
    else { $('phaseT').textContent = st.winner === 0 ? 'Victory' : 'Defeat'; $('phaseS').textContent = st.winner === 0 ? 'Enemy tower destroyed' : (co ? 'Your team\'s tower destroyed' : 'Your tower destroyed'); }
  }
  function renderBuild() {
    const side = mySide(), T = st.sides[side.team]; // T: the tower (shared in co-op; any player buys its next level)
    $('gold').innerHTML = coin(side.gold);
    $('inc').innerHTML = 'Income +' + Game.incomePreview(side, st.round);
    const ot = Game.overtimePush(st.round), otNext = ot ? '' : (st.round + 1 >= CFG.overtimeFrom ? ' Overtime starts next round.' : '');
    $('incomeLine').textContent = (ot ? 'Overtime: every unit on both sides deals +' + Math.round(ot * 100) + '% damage this round, more each round. ' : '') + (side.lastIncome.length ? 'Last round: ' + side.lastIncome.map(l => l[0] + ' +' + l[1]).join(', ') + '. ' : '') + 'Base income rises ' + CFG.incomeGrowth + ' each round.' + otNext;
    const mc = Game.mineCost(side), tc = Game.towerCost(T), tg = Game.towerGain(T);
    $('btnMine').innerHTML = `<b>Gold mine</b> ${lv(side.mine)}` + (mc == null ? '<span class="sub">Max level</span>' : `<span class="sub">+${CFG.mineIncome} income</span><span class="goldt">Upgrade ${coin(mc)}</span>`);
    $('btnMine').disabled = mc == null || side.gold < mc;
    $('btnTower').innerHTML = `<b>${co ? 'Team tower' : 'Tower'}</b> ${lv(T.towerLvl)}` + (tc == null ? '<span class="sub">Max level</span>' : `<span class="sub">+${tg.hp} max HP (no heal), +${tg.dmg} DMG</span><span class="goldt">Upgrade ${coin(tc)}</span>`);
    $('btnTower').disabled = tc == null || side.gold < tc;
    const m = $('menu'); m.innerHTML = '';
    side.loadout.forEach(b => {
      const pr = Game.cost(side, b), owned = side.placed.filter(p => p.def === b).length;
      const c = el('button', 'bc' + (side.gold >= pr ? '' : ' poor'), Cards.preview(b) + `<b>${esc(b.name)}</b><div class="cb">${Cards.icon.faction(b.faction)}${Cards.icon.element(b.element)}${Cards.icon.kind(b.kind)}</div>${Game.foot(b, rot && selCard === b.id).join('×')}${owned ? ' · Owned ' + owned : ''}${side.head && side.head[b.id] ? ' · <span class="goldt">Lv ' + (1 + side.head[b.id]) + '</span>' : ''}<br><span class="${side.gold >= pr ? 'goldt' : 'mute'}">${coin(pr)}</span>`);
      c.setAttribute('aria-label', b.name + ', ' + b.faction + ' ' + b.element + ', costs ' + pr + (owned ? ', owned ' + owned : ''));
      c.setAttribute('aria-pressed', String(selCard === b.id));
      c.onclick = () => { selCard = selCard === b.id ? null : b.id; rot = false; selUid = null; hint = ''; renderBuild(); };
      m.appendChild(c);
    });
    renderStrip(); renderGrid($('grid'), side, true); renderBoard3d(side); renderInfo(); renderBonus(); renderSeen();
    if (co) coopRoundButton(); else $('btnRound').textContent = 'Start round ' + st.round;
    const waiting = side.placed.filter(b => Game.needsPath(b, b.level));
    $('hint').textContent = hint || (waiting.length ? waiting.map(b => b.def.name).join(', ') + (waiting.length > 1 ? ' wait' : ' waits') + ' for a path pick: tap ' + (waiting.length > 1 ? 'one' : 'it') + '.' : '') ||
      (side.placed.some(b => b.def.kind === 'spawner') || st.units.some(u => u.side === 0 && u.owner === mi()) ? '' : 'No spawners yet. Nothing will defend your tower.') || (co ? coopReadyLine() : '');
  }
  function renderStrip() {
    const side = mySide(), s = $('strip'); s.innerHTML = '';
    const b = selUid && Game.byUid(side, selUid);
    if (b) {
      const uc = Game.upgradeCost(side, b), sv = Game.sellValue(st, b, side);
      const pending = Game.needsPath(b, b.level), atPick = !pending && Game.needsPath(b, b.level + 1);
      s.appendChild(el('span', 'grow', `<b>${esc(b.def.name)}</b> ${lv(b.level)}${b.path ? ' ' + pathChip(b) : ''}` + (pending ? ` <span class="goldt">Arrived at level ${b.level}: pick a path.</span>` : atPick ? ` <span class="goldt">Level ${b.level + 1} picks a path for this battle:</span>` : '')));
      // upgrade paths (Evan, 2026-12-19: "Pick in battle"): the 4th level, or a building that arrived that high, picks A or B
      if (pending || atPick) s.appendChild(pathButtons(b, pending ? null : uc, side));
      else { const up = el('button', 'btn gold', 'Upgrade ' + coin(uc)); up.disabled = side.gold < uc; up.onclick = () => { bact('upgrade', b.uid); hint = ''; renderBuild(); }; s.appendChild(up); }
      const se = el('button', 'btn', 'Sell +' + coin(sv) + (b.placedRound === st.round ? ' (full refund)' : ''));
      se.onclick = () => { bact('sell', b.uid); selUid = null; hint = ''; renderBuild(); };
      const x = el('button', 'btn', '✕'); x.setAttribute('aria-label', 'Deselect'); x.onclick = () => { selUid = null; hint = ''; renderBuild(); };
      s.appendChild(se); s.appendChild(x);
    } else if (selCard) {
      const d = Game.DEF[selCard];
      const fits = r => { for (let y = 0; y < CFG.gridH; y++) for (let x = 0; x < CFG.gridW; x++) if (Game.canPlace(side, d, x, y, r)) return true; return false; };
      const room = fits(rot), turnable = d.w !== d.h, [fw, fh] = Game.foot(d, rot);
      const pr = Game.cost(side, d);
      // right after a good placement, say so first, so "no room" or "costs" reads as being about the next copy (ninth playtest)
      const last = side.placed[side.placed.length - 1], just = justPlaced && last && last.uid === justPlaced && last.def === d && last.placedRound === st.round;
      const big = bigRoomLine(side, d);
      if (just) s.appendChild(el('span', 'grow', `Placed <b>${esc(d.name)}</b>. ` + (!room ? 'No room for another.' : side.gold < pr ? `Another costs ${coin(pr)}, you have ${coin(side.gold)}.` : 'Tap a highlighted tile to place another.') + big));
      else s.appendChild(el('span', 'grow', !room
        ? (turnable && fits(!rot) ? `<b>${esc(d.name)}</b> (${fw}×${fh}) doesn't fit this way. Tap Turn to fit it.` : `<b>No room for ${esc(d.name)}</b> (${fw}×${fh}). ${CFG.unlockPerRound} tiles unlock each round, or sell to make space.`)
        : side.gold < pr ? `<b>${esc(d.name)}</b> costs ${coin(pr)}, you have ${coin(side.gold)}. Upgrade, sell, or start the round to earn more.`
        : `Tap a highlighted tile to place <b>${esc(d.name)}</b> (${fw}×${fh}).` + big));
      if (turnable) { const t = el('button', 'btn', '⟳ Turn'); t.setAttribute('aria-label', `Turn ${d.name}, now ${fw} wide by ${fh} tall`); t.onclick = () => { rot = !rot; hint = ''; renderBuild(); }; s.appendChild(t); }
      const x = el('button', 'btn', '✕'); x.setAttribute('aria-label', 'Cancel placing'); x.onclick = () => { selCard = null; rot = false; hint = ''; renderBuild(); };
      s.appendChild(x);
    }
    else s.appendChild(el('span', 'mute', 'Pick a building to place, or tap one in your base to upgrade or sell it.' + bigRoomLine(side, null)));
  }
  // the two path buttons: each names its path and says in one line what it does; cost: the upgrade's price, or null for a pick alone
  const pathChip = b => b.path && b.def.paths ? `<span class="chip pathChip" title="${esc(b.def.paths[b.path].text)}">${b.path}: ${esc(b.def.paths[b.path].name)}</span>` : '';
  function pathButtons(b, cost, side) {
    const box = el('div', 'pathPick'); box.setAttribute('role', 'group'); box.setAttribute('aria-label', 'Pick a path for ' + b.def.name);
    ['A', 'B'].forEach(p => {
      const x = b.def.paths[p];
      const bt = el('button', 'btn' + (cost == null ? ' gold' : ''), `<span class="pl">${p}</span><b>${esc(x.name)}</b>${cost != null ? ' ' + coin(cost) : ''}<span class="sub">${esc(x.text)}</span>`);
      bt.setAttribute('aria-label', (cost != null ? 'Upgrade to level ' + (b.level + 1) + ' on path ' : 'Pick path ') + p + ', ' + x.name + ': ' + x.text);
      if (cost != null) bt.disabled = side.gold < cost;
      bt.onclick = () => { if (cost != null) bact('upgrade', b.uid, p); else bact('choosePath', b.uid, p); hint = ''; renderBuild(); };
      box.appendChild(bt);
    });
    return box;
  }
  // a warning to leave room for a big square building in the loadout that isn't placed yet (Evan: "The warning", after the
  // ninth playtest). Since the bases grew (2026-12-18) the Gold buildings are 3x3, so it names the biggest size still unplaced.
  function bigRoomLine(side, d) {
    const left = side.loadout.filter(b => b.w === b.h && b.w >= 2 && b !== d && !side.placed.some(p => p.def === b));
    if (!left.length) return '';
    const n = Math.max(...left.map(b => b.w)), big = left.filter(b => b.w === n), sz = n + '×' + n;
    const names = big.map(b => '<b>' + esc(b.name) + '</b>').join(' and ');
    let room = false;
    for (let y = 0; y < CFG.gridH && !room; y++) for (let x = 0; x < CFG.gridW && !room; x++) if (Game.canPlace(side, big[0], x, y, false)) room = true;
    return room ? ` Leave a ${sz} space for ${names}.` : ` No ${sz} space left for ${names}. ${CFG.unlockPerRound} tiles unlock each round, or sell to make space.`;
  }
  const shortName = n => { const w = n.split(' ')[0]; return w.length > 7 ? w.slice(0, 6) + '.' : w; };
  // rule relics mark what they affect on your base (Evan, 2026-12-18: "Markers only"). Mirrors the rules in sim.js:
  // Skyhook: melee spawners. Lone Banner: spawners with no copies. Kinship: touching same-faction pairs.
  // Lattice: an aura and a building it reaches without touching. Pennant: the whole army, so one note for the base.
  const relicName = id => (((window.Run && Run.RELICS) || []).find(r => r.id === id) || {}).name || id;
  const relicShort = id => (((window.Run && Run.RELICS) || []).find(r => r.id === id) || {}).short || '';
  function relicMarks(side) {
    const r = side.rules || {}, by = {}, add = (b, id) => { const a = by[b.uid] || (by[b.uid] = []); if (!a.includes(id)) a.push(id); };
    const bid = b => b.def.base || b.def.id;
    side.placed.forEach(b => {
      const sp = b.def.kind === 'spawner';
      if (r.skyhook && sp && b.def.unit && b.def.unit.kind === 'melee') add(b, 'r_skyhook');
      if (r.lone && sp && side.placed.filter(p => p.def === b.def).length === 1) add(b, 'r_lone');
      if (r.kinship) Game.neighbors(side, b).forEach(n => { if (n.def.faction === b.def.faction && bid(n) !== bid(b)) { add(b, 'r_kinship'); add(n, 'r_kinship'); } });
      if (r.lattice && b.def.kind === 'aura') { const ns = Game.neighbors(side, b); Game.auraTouch(side, b).forEach(n => { if (!ns.includes(n)) { add(b, 'r_lattice'); add(n, 'r_lattice'); } }); }
    });
    const order = ['r_skyhook', 'r_lone', 'r_kinship', 'r_lattice']; Object.values(by).forEach(a => a.sort((x, y) => order.indexOf(x) - order.indexOf(y)));
    const pennant = r.pennant ? { kinds: Game.pennantKinds(side), pct: Math.round(CFG.pennantStep * 100 * Game.pennantKinds(side)) } : null;
    return { by, pennant };
  }
  const relicSvg = id => window.RelicIcons && RelicIcons[id] ? '<svg class="ico" viewBox="0 0 20 20" aria-hidden="true">' + RelicIcons[id] + '</svg>' : '';
  function renderGrid(host, side, live) {
    host.innerHTML = '';
    host.style.setProperty('--gw', CFG.gridW); host.style.setProperty('--gh', CFG.gridH);
    const def = live && selCard ? Game.DEF[selCard] : null;
    const rm = live ? relicMarks(side) : { by: {} };
    for (let y = 0; y < CFG.gridH; y++) for (let x = 0; x < CFG.gridW; x++) {
      const k = x + ',' + y, uid = side.cells[k], b = uid && Game.byUid(side, uid);
      const c = el(live ? 'button' : 'div', 'cell');
      if (!side.unlocked[k]) { c.classList.add('lock'); if (live) c.setAttribute('aria-label', 'Locked tile'); }
      if (b) {
        c.style.background = FCOL[b.def.faction]; c.style.borderColor = 'transparent'; c.style.borderRadius = '0';
        const edge = (ox, oy) => side.cells[(x + ox) + ',' + (y + oy)] === uid ? '0 0 0 0 transparent' : `inset ${-ox * 3}px ${-oy * 3}px 0 0 #0E0D11`;
        c.style.boxShadow = [edge(1, 0), edge(-1, 0), edge(0, 1), edge(0, -1)].join(',');
        if (b.x === x && b.y === y) c.innerHTML = `<b>${esc(shortName(b.def.name))}</b><br><span style="border-bottom:2px solid ${ECOL[b.def.element]}">${b.def.element}</span><br>Lv ${b.level}${b.path ? ' ' + b.path : Game.needsPath(b, b.level) ? ' ?' : ''}`;
        const mk = rm.by[uid] || []; if (mk.length && b.x === x && b.y === y) { c.classList.add('rmk'); c.insertAdjacentHTML('beforeend', '<span class="rmarks">' + mk.map(relicSvg).join('') + '</span>'); }
        if (live && uid === selUid) c.classList.add('sel');
        if (live) c.setAttribute('aria-label', b.def.name + ', ' + b.def.element + ', level ' + b.level + (b.path ? ', path ' + b.path + ' ' + b.def.paths[b.path].name : Game.needsPath(b, b.level) ? ', waiting for a path pick' : '') + ((rm.by[uid] || []).length ? ', relics: ' + rm.by[uid].map(relicName).join(', ') : ''));
      } else if (def && Game.canPlace(side, def, x, y, rot) && side.gold >= Game.placeCost(side, def, x, y, rot)) c.classList.add('ok');
      if (live) { c.onclick = () => cellTap(x, y, b); c.onpointerenter = e => { if (e.pointerType !== 'touch') try { gridGhost(host, x, y); } catch (_) { } }; }
      host.appendChild(c);
    }
    if (live) { host.onpointerleave = () => { try { gridGhost(host, null); } catch (_) { } }; if (gridGhostAt) try { gridGhost(host, gridGhostAt[0], gridGhostAt[1]); } catch (_) { } }
    if (live) { const nt = $('relicNote'); if (nt) { nt.hidden = !rm.pennant; if (rm.pennant) nt.innerHTML = relicSvg('r_pennant') + ' ' + esc(relicName('r_pennant')) + ': <b class="goldt">+' + rm.pennant.pct + '%</b> damage (' + rm.pennant.kinds + (rm.pennant.kinds === 1 ? ' kind' : ' kinds') + ' of spawner)'; } }
  }
  // the build grid as a 3D board (screens3d.js); the button grid above stays for screen readers and as the fallback
  // your base on the battlefield, behind your tower (Evan: "One battlefield", 2026-12-18): the build board from screens3d.js,
  // set into the 3D lane. Null in the flat view, or while either 3D module is missing; then the board screen above the grid stays.
  let basePc = null;
  function mergedBase() {
    const L3 = lane3d(), SD = window.Screens3D;
    if (!L3 || !L3.setBase || !SD || !SD.basePiece) return null;
    if (!basePc) { try { basePc = SD.basePiece({ gw: CFG.gridW, gh: CFG.gridH }); } catch (e) { console.warn('base on the battlefield failed', e); return null; } }
    L3.setBase(basePc); return basePc;
  }
  function boardPick(p) {
    if (!st || st.phase !== 'build') return;
    if (p[0] === 'b') { const b = Game.byUid(mySide(), +p.slice(1)); if (b) cellTap(b.x, b.y, b); return; }
    const [x, y] = p.slice(1).split(',').map(Number), uid = mySide().cells[x + ',' + y];
    cellTap(x, y, uid ? Game.byUid(mySide(), uid) : null);
  }
  function renderBoard3d(side) {
    const def = selCard ? Game.DEF[selCard] : null, ok = {};
    const rm = relicMarks(side);
    if (def && side.gold >= Game.cost(side, def)) {
      const [fw, fh] = Game.foot(def, rot);
      for (let y = 0; y < CFG.gridH; y++) for (let x = 0; x < CFG.gridW; x++) if (Game.canPlace(side, def, x, y, rot) && side.gold >= Game.placeCost(side, def, x, y, rot)) for (let dy = 0; dy < fh; dy++) for (let dx = 0; dx < fw; dx++) ok[(x + dx) + ',' + (y + dy)] = 1;
    }
    const data = {
      key: 'board' + battleN, gw: CFG.gridW, gh: CFG.gridH, unlocked: side.unlocked, ok: Object.keys(ok), sel: selUid, mine: side.mine, towerLvl: side.towerLvl,
      placed: side.placed.map(b => ({ uid: b.uid, def: b.def, x: b.x, y: b.y, w: b.w, h: b.h, level: b.level, path: b.path || null, marks: rm.by[b.uid] || [] })),
      pennant: rm.pennant,
    };
    const pc = mergedBase();
    $('screenBattle').classList.toggle('merged', !!pc);
    if (pc) { try { pc.sync(data); } catch (e) { console.warn(e); } if (window.S3) S3.hide('s3Board'); ghostRefresh(); return; }
    if (window.S3) S3.show('s3Board', 'board', data, boardPick);
    ghostRefresh();
  }
  function cellTap(x, y, b) {
    const side = mySide(); hint = '';
    if (b) { if (selCard) hint = 'Tile taken: selected ' + b.def.name + '.'; selUid = b.uid; selCard = null; return renderBuild(); }
    if (!selCard) { hint = 'Pick a building to place first.'; return renderBuild(); }
    const def = Game.DEF[selCard];
    if (side.gold < Game.cost(side, def)) { hint = 'Not enough gold for ' + def.name + '.'; return renderBuild(); }
    let done = false;
    const [fw, fh] = Game.foot(def, rot);
    for (let dy = 0; dy < fh && !done; dy++) for (let dx = 0; dx < fw && !done; dx++) if (Game.canPlace(side, def, x - dx, y - dy, rot)) done = !!bact('place', selCard, x - dx, y - dy, rot);
    justPlaced = done ? side.placed[side.placed.length - 1].uid : null;
    const nb = done && side.placed[side.placed.length - 1];
    if (nb && Game.needsPath(nb, nb.level)) { selUid = nb.uid; selCard = null; rot = false; hint = def.name + ' arrived at level ' + nb.level + ' (head start): pick its path for this battle.'; return renderBuild(); }
    if (!done) hint = def.name + ' (' + fw + '×' + fh + ') doesn\'t fit there.' + (fw !== fh ? ' Tap Turn to try it the other way.' : '');
    else if (lonelyAura(side, side.placed[side.placed.length - 1])) hint = def.name + ' touches no spawner, so it does nothing yet. Place a spawner next to it.';
    renderBuild();
  }
  var justPlaced = null; // uid of the building the last tap placed
  // ---------- the placement ghost (Evan, 2026-12-19: "When placing a building have a ghost of the building like in an rts") ----------
  // While a building card is picked in the build phase, a see-through copy of its model follows the pointer over your base,
  // snapped to the tiles where a tap there would put it: green-tinted when it can go there and you can pay, red when not.
  // Purely local visuals (co-op and Echo replays never see it). Any failure in it turns it off and leaves placing as it was.
  let ghostOff = false, ghostAt = null, ghostShown = false, ghostDrag = null, ghostSkipClick = 0, ghostTimer = 0;
  // what the ghost shows for a pointer over tile x,y: the spot cellTap would try first, or a clamped spot under the pointer
  function ghostSpec(x, y) {
    if (!st || st.phase !== 'build' || !selCard) return null;
    const side = mySide(), def = Game.DEF[selCard]; if (!def) return null;
    if (x < 0 || y < 0 || x >= CFG.gridW || y >= CFG.gridH || side.cells[x + ',' + y]) return null; // a tap there picks the building instead
    const [fw, fh] = Game.foot(def, rot); let a = null;
    for (let dy = 0; dy < fh && !a; dy++) for (let dx = 0; dx < fw && !a; dx++) if (Game.canPlace(side, def, x - dx, y - dy, rot)) a = [x - dx, y - dy];
    const fits = !!a; if (!a) a = [Math.max(0, Math.min(CFG.gridW - fw, x - ((fw - 1) >> 1))), Math.max(0, Math.min(CFG.gridH - fh, y - ((fh - 1) >> 1)))];
    const cost = Game.placeCost(side, def, a[0], a[1], rot), afford = side.gold >= cost;
    return { def, x: a[0], y: a[1], w: fw, h: fh, lv: 1 + ((side.head && side.head[def.id]) || 0), fits, afford, ok: fits && afford, cost };
  }
  const cellOf = p => p && p[0] === 'c' ? p.slice(1).split(',').map(Number) : null;
  // where the ghost is drawn: the base on the battlefield, or the build board scene (flat lane with 3D screens)
  function ghostHost(el) {
    if (ghostOff || !st || $('screenBattle').hidden) return null;
    if (el === $('lane')) return basePc && view3d && want3d && !broken3d && $('screenBattle').classList.contains('merged') ? { pick: (cx, cy) => view3d.pick(cx, cy), show: o => basePc.ghost && basePc.ghost(o) } : null;
    const SD = window.Screens3D;
    return SD && SD.pickAt && el && el.classList.contains('on') && !$('screenBattle').classList.contains('merged') ? { pick: (cx, cy) => SD.pickAt(el, cx, cy), show: o => SD.ghost(o) } : null;
  }
  function ghostSet(o, H) {
    if (!o || !H) { if (!ghostShown) return; ghostShown = false; try { if (basePc && basePc.ghost) basePc.ghost(null); } catch (_) { } try { if (window.Screens3D && Screens3D.ghost) Screens3D.ghost(null); } catch (_) { } return; }
    try { H.show(o); ghostShown = true; } catch (e) { console.warn('placement ghost off', e); ghostOff = true; ghostShown = true; ghostSet(null); }
  }
  function ghostMove(el, cx, cy, kind) {
    ghostAt = { el, x: cx, y: cy, kind };
    let H = null, spec = null;
    try { H = st && st.phase === 'build' && selCard ? ghostHost(el) : null; const c = H && cellOf(H.pick(cx, cy)); spec = c ? ghostSpec(c[0], c[1]) : null; } catch (e) { console.warn('placement ghost off', e); ghostOff = true; }
    ghostSet(spec, H); return spec;
  }
  function ghostClear() { ghostAt = null; clearTimeout(ghostTimer); ghostSet(null); }
  // after a re-render (placed, turned, picked another card, gold changed): show it again under the mouse, or take it away
  function ghostRefresh() { if (ghostDrag) return; if (ghostAt) ghostMove(ghostAt.el, ghostAt.x, ghostAt.y, ghostAt.kind); else ghostSet(null); }
  function ghostHook(hostEl, laneTap) {
    // mouse and pen: the ghost follows hover; a click places, as before
    hostEl.addEventListener('pointermove', e => {
      if (e.pointerType === 'touch') { if (ghostDrag && e.pointerId === ghostDrag.id) { ghostDrag.moved += Math.abs(e.clientX - ghostDrag.x) + Math.abs(e.clientY - ghostDrag.y); ghostDrag.x = e.clientX; ghostDrag.y = e.clientY; ghostDrag.spec = ghostMove(hostEl, e.clientX, e.clientY, 'touch'); } return; }
      if (!selCard || !st || st.phase !== 'build') { if (ghostShown) ghostClear(); return; }
      ghostMove(hostEl, e.clientX, e.clientY, 'mouse');
    });
    hostEl.addEventListener('pointerleave', e => { if (e.pointerType !== 'touch') ghostClear(); });
    // touch: a finger down on a free tile shows the ghost there; on the battlefield base, dragging moves it, and letting go
    // over a good spot places it there (over a bad spot or off the base, nothing). A plain tap still places as before.
    hostEl.addEventListener('pointerdown', e => {
      if (e.pointerType !== 'touch' || !selCard || !st || st.phase !== 'build') return;
      clearTimeout(ghostTimer); ghostDrag = null;
      const spec = ghostMove(hostEl, e.clientX, e.clientY, 'touch');
      if (spec && laneTap) ghostDrag = { id: e.pointerId, x: e.clientX, y: e.clientY, moved: 0, spec };
    });
    const up = (e, ok) => {
      if (e.pointerType !== 'touch') return;
      const d = ghostDrag; if (d && e.pointerId !== d.id) return; ghostDrag = null;
      if (d && ok && d.moved >= 12) {
        ghostSkipClick = performance.now(); ghostClear(); // the drag placed (or didn't): the click that may follow is not a tap
        const s = d.spec; if (s && s.ok && selCard === s.def.id) { if (navigator.vibrate) try { navigator.vibrate(8); } catch (_) { } cellTap(s.x, s.y, null); }
        return;
      }
      // a plain tap: its click places as before; the ghost stays a moment as a preview, then goes
      clearTimeout(ghostTimer); ghostTimer = setTimeout(() => { if (!ghostDrag) ghostClear(); }, 350);
    };
    hostEl.addEventListener('pointerup', e => up(e, true));
    hostEl.addEventListener('pointercancel', e => up(e, false));
    // while dragging the ghost the finger moves it, not the page
    if (laneTap) hostEl.addEventListener('touchmove', e => { if (ghostDrag && e.cancelable) e.preventDefault(); }, { passive: false });
  }
  // the flat grid (no 3D): the footprint's tiles under the pointer turn green or red
  let gridGhostAt = null;
  function gridGhost(host, x, y) {
    host.querySelectorAll('.cell.ghok,.cell.ghno').forEach(c => c.classList.remove('ghok', 'ghno'));
    gridGhostAt = x == null ? null : [x, y];
    const s = x == null ? null : ghostSpec(x, y); if (!s) return;
    for (let dy = 0; dy < s.h; dy++) for (let dx = 0; dx < s.w; dx++) { const c = host.children[(s.y + dy) * CFG.gridW + s.x + dx]; if (c) c.classList.add(s.ok ? 'ghok' : 'ghno'); }
  }
  const lonelyAura = (side, b) => b && b.def.kind === 'aura' && !Game.auraTouch(side, b).some(n => n.def.kind === 'spawner');
  const pct = m => Math.round((m - 1) * 100) + '%';
  const supportLine = L => `Aura: touching spawners deal +${pct(Game.supportMult(L))} damage` + (L === 1 ? ` (+${Math.round(CFG.supportStep * 100)}% per level)` : '') + `. Auras on one spawner add up, to at most +${Math.round(CFG.supportCap * 100)}%.`;
  function renderInfo() {
    const side = mySide(), box = $('info'); box.innerHTML = '';
    const b = selUid && Game.byUid(side, selUid), def = b ? b.def : (selCard ? Game.DEF[selCard] : null);
    box.hidden = !def;
    if (!def) { box.innerHTML = '<span class="mute">Select a building to see its details.</span>'; return; }
    const ft = b ? [b.w, b.h] : Game.foot(def, rot);
    let h = `<b class="cap" style="font-size:16px">${esc(def.name)}</b>${b ? ' ' + lv(b.level) : ''}<div class="cb">${Cards.badges(def)}${Cards.icon.foot(ft[0], ft[1])}</div><div class="stat">${b ? 'Spent ' + coin(b.spent) : coin(Game.cost(side, def)) + ` (+${Math.round(CFG.copyStep * 100)}% per copy owned)`}</div>`;
    if (def.unit) {
      const spec = b ? Game.effectiveSpec(side, b) : def.unit;
      const again = b ? Game.retriggered(side).filter(x => x === b).length : 0;
      h += Cards.unitHtml(spec) + (again ? '<div class="goldt">×' + (again + 1) + ' per round (Moonwell)</div>' : '');
      if (b) { const tw = traitWords(spec.traits); if (tw.length) h += `<div class="stat">Abilities: ${tw.join(', ')}</div>`; }
      if (b && spec.sup && spec.sup.length) { const raw = spec.sup.reduce((a, x) => a + x[1], 0), tot = Game.supportTotal(spec.sup); h += `<div class="stat">Auras: ${spec.sup.map(([id, x]) => '+' + pct(1 + x) + ' from ' + esc(Game.byUid(side, id).def.name)).join(', ')}` + (spec.sup.length > 1 || tot < raw ? ` (+${pct(1 + tot)} damage in all${tot < raw ? ', the most auras can add' : ''})` : '') + '</div>'; }
    }
    h += `<div class="ab">${Cards.abilityHtml(def)}</div>`;
    if (b) { const mk = relicMarks(side).by[b.uid] || []; if (mk.length) h += `<div class="stat rmline">${mk.map(id => relicSvg(id) + ' ' + esc(relicName(id)) + ': ' + esc(relicShort(id))).join('<br>')}</div>`; }
    if (def.kind === 'aura') h += `<div>${supportLine(b ? b.level : 1)}</div>` + (lonelyAura(side, b) ? '<div class="mute">Touching no spawner, so it does nothing yet.</div>' : '');
    if (b) {
      const ps = Game.neighbors(side, b).filter(n => Game.partner(n, b, side) && (!(def.adj && def.adj.to === 'neighbor') || n.def.unit));
      const needSp = def.adj && def.adj.to === 'neighbor', kin = side.rules && side.rules.kinship;
      h += `<div class="pt">${Cards.partnerHtml(def, ps.length ? 'Active' : 'Inactive')}${ps.length ? ' <span class="goldt">(' + ps.map(n => esc(n.def.name)).join(', ') + ')</span>' : ''}</div>`
        + (ps.length ? '' : `<div class="mute">Needs a touching ${needSp ? 'spawner' : 'building'} of the ${esc(def.element)} element from another faction${kin ? `, or another ${needSp ? 'spawner' : 'building'} of the ${esc(def.faction)} (Kinship Rune)` : ''}.</div>`);
      if (def.unit) { const nx = Game.effectiveSpec(side, b, b.level + 1); h += `<div class="stat">Next, Lv ${b.level + 1}: HP ${Math.round(nx.hp)}, DMG ${r1(nx.dmg)}${b.path && def.paths[b.path].grow ? ', and its path grows' : ''}.</div>`; }
      else h += `<div class="stat">Next, Lv ${b.level + 1}: touching spawners deal +${pct(Game.supportMult(b.level + 1))} damage and have +${10 * b.level}% HP${b.path && def.paths[b.path].grow ? '; its path grows' : ''}.</div>`;
      h += Cards.pathsHtml(def, b.path || null);
    } else h += `<div class="pt">${Cards.partnerHtml(def)}</div>` + Cards.pathsHtml(def);
    box.innerHTML = h;
  }
  function bonusLines(side) {
    const out = [];
    Object.keys(side.counts).sort((a, b) => side.counts[b] - side.counts[a]).forEach(tag => {
      const c = side.counts[tag], lvl = side.levels[tag], i = BONUS_INFO[tag];
      const pips = '<span class="pips">' + [2, 4, 6].map(n => `<i class="${lvl >= n ? 'on' : ''}">${n}</i>`).join('') + '</span>';
      let t = `<b class="${lvl ? 'goldt' : ''}">${i[0]}</b> <span class="mute">${tag} ${c}</span>${pips}<br>`;
      if (lvl === 0) t += `<span class="mute">${cap(i[1])}.</span>`;
      else t += `${cap(i[1])} <span class="mute">(${lvl >= 4 ? 'whole army' : tag + ' only'})</span>.` + (lvl >= 6 ? ` <span class="goldt">${i[2]}.</span>` : '');
      out.push(t);
    });
    return out;
  }
  function renderBonus() { const l = bonusLines(mySide()); $('bonus').innerHTML = l.length ? l.map(t => '<div>' + t + '</div>').join('') : '<div class="mute">None yet. Place 2 different buildings of a faction or element.</div>'; }
  function renderSeen() {
    const log = foeSide().spawnLog || {}, alive = {}; // in co-op: the enemy base this player faces
    st.units.forEach(u => { if (u.side === 1 && (!co || u.owner === mi() + 1)) { (alive[u.name] = alive[u.name] || { n: 0, kind: u.kind, dt: u.dt, at: u.at }).n++; } });
    const names = [...new Set(Object.keys(log).concat(Object.keys(alive)))];
    $('seen').innerHTML = (names.length ? names.map(k => {
      const i = log[k] || alive[k];
      return `<div><b>${esc(k)}</b> · ${cap(i.kind)} · ${log[k] ? log[k].n : 0} last round · ${alive[k] ? alive[k].n : 0} on the lane<br><span class="mute">${counterHint(i)}</span></div>`;
    }).join('') : '<div class="mute">None yet.</div>') + scoutLines();
  }
  // Scouting (Spymaster's Lodge, path A): the enemy buildings it has revealed
  function scoutLines() {
    const me = mySide(), foe = foeSide(), ids = (me.scout || []);
    if (!ids.length) return '';
    const seen = ids.map(id => (foe.placed || []).find(b => b.uid === id)).filter(Boolean);
    return '<div class="scout"><b class="goldt">Scouted buildings</b>' + (seen.length ? seen.map(b => `<div>${esc(b.def.name)} ${lv(b.level)}${b.path ? ' ' + pathChip(b) : ''}</div>`).join('') : '<div class="mute">The buildings it found are gone.</div>') + '</div>';
  }
  function renderUnit() {
    const box = $('unitInfo'); if (!selUnit) { box.hidden = true; return; }
    const u = st.units.find(x => x.id === selUnit); box.hidden = false; box.innerHTML = '';
    const txt = el('div'); txt.style.flex = '1';
    if (!u) txt.innerHTML = '<span class="mute">Unit killed.</span>';
    else {
      const src = u.side === 0 && u.src && st.sides[u.owner] ? Game.byUid(st.sides[u.owner], u.src) : null, tw = traitWords(u.traits);
      const whose = co && u.side === 0 ? (u.owner === mi() ? 'Yours' : esc(co.names[u.owner >> 1] || 'Ally')) : (u.side === 0 ? 'Ally' : 'Enemy');
      txt.innerHTML = `<b>${esc(u.name)}</b> <span class="chip" style="color:${u.side === 0 ? 'var(--you)' : 'var(--foe)'}${pcol(u) ? ';border-color:' + pcol(u) : ''}">${whose}</span> <span class="chip kills" title="Enemy units this one has killed">Kills <b>${u.kills || 0}</b></span> ${cap(u.kind)} · ${u.dt} damage · ${u.at} armor<br>` +
        `HP ${Math.max(0, Math.min(Math.round(u.maxHp), Math.ceil(u.hp)))}/${Math.round(u.maxHp)}${u.shield > 0 ? ' · Shield ' + Math.ceil(u.shield) : ''} · DMG ${r1(u.dmg * (1 + u.growth))} every ${u.ivl}s · Range ${u.rng} · Speed ${r1(u.spd)}` +
        `<br><span class="mute">${counterHint(u)}</span>` +
        (tw.length ? `<br><span class="mute">Abilities: ${tw.join(', ')}</span>` : '') + (src ? `<br><span class="mute">From ${esc(src.def.name)}, Lv ${src.level}</span>` : '');
    }
    const x = el('button', 'btn x', '✕'); x.setAttribute('aria-label', 'Close'); x.onclick = () => { selUnit = null; renderUnit(); };
    box.appendChild(txt); box.appendChild(x);
  }

  // ---------- drawing ----------
  const TREES = [[0.08, 0.2], [0.2, 0.12], [0.3, 0.42], [0.1, 0.55], [0.42, 0.16], [0.62, 0.82], [0.78, 0.6], [0.92, 0.42], [0.86, 0.86], [0.5, 0.9], [0.95, 0.7], [0.36, 0.7]];
  // ---------- the 3D lane (lane3d.js): used when it loads and WebGL starts; the 2D drawing below stays as the fallback ----------
  let view3d = null, broken3d = false, want3d = true;
  try { want3d = localStorage.getItem('tow.view') !== '2d'; } catch (e) {}
  const showFps = /[?&]fps\b/.test(location.search) || !!window.LANE3D_FPS;
  function syncView() {
    const on = want3d && !broken3d && !!window.Lane3D, b = $('btnView');
    $('laneWrap').classList.toggle('is3d', on && !!view3d);
    b.hidden = !window.Lane3D || broken3d; b.textContent = on ? '2D' : '3D';
    b.setAttribute('aria-label', on ? 'Show the flat lane' : 'Show the 3D lane');
    // say so when 3D can't start (the module failed to load, no WebGL, or it broke), instead of failing silently (ninth playtest)
    $('viewNote').hidden = !(want3d && (broken3d || window.LANE3D_FAILED));
  }
  function lane3d() {
    if (!want3d || broken3d || !window.Lane3D) return null;
    if (!view3d) { try { view3d = window.Lane3D.create($('laneWrap')); } catch (e) { console.warn('3D lane failed to start', e); } if (!view3d) broken3d = true; syncView(); }
    return view3d;
  }
  const reView = () => { syncView(); if (st && !$('screenBattle').hidden) renderAll(); };
  $('btnView').onclick = () => { want3d = !want3d; try { localStorage.setItem('tow.view', want3d ? '3d' : '2d'); } catch (e) {} reView(); };
  window.addEventListener('lane3d-ready', reView);
  window.addEventListener('lane3d-failed', reView);
  function draw() {
    if (ghostShown && (!st || st.phase !== 'build' || !selCard)) ghostClear(); // the round started, or the card was put away
    const cv = $('lane'), w = cv.clientWidth, dpr = Math.min(2, window.devicePixelRatio || 1);
    const H = +cv.dataset.h || 150;
    if (cv.width !== Math.round(w * dpr) || cv.height !== Math.round(H * dpr)) { cv.width = Math.round(w * dpr); cv.height = Math.round(H * dpr); cv.style.height = H + 'px'; }
    const g = cv.getContext('2d'); g.setTransform(dpr, 0, 0, dpr, 0, 0);
    const L3 = lane3d();
    if (L3) {
      let r = null;
      try { r = L3.render(st, { ctx: g, w, h: H, sel: selUnit, fps: showFps, build: st && st.phase === 'build', me: mi(), cols: co && co.names.map((_, k) => colOf(k)) }); } catch (e) { console.warn('3D lane stopped, back to 2D', e); broken3d = true; syncView(); if (st && !$('screenBattle').hidden) renderAll(); }
      if (r) { drawn = r.drawn; kTap = r.k; return; }
    }
    g.fillStyle = '#1C211B'; g.fillRect(0, 0, w, H);
    // wider screens draw the lane, its units and the towers larger (phone size is the 1x base)
    const k = Math.max(1, Math.min(1.6, Math.hypot(w * 0.74, H * 0.64) / 370, H / 190));
    kTap = k;
    const A = [w * 0.13, Math.min(H * 0.88, H - 44 * k - 6)], B = [w * 0.87, Math.max(78 * k, H * 0.24)];
    const dx = B[0] - A[0], dy = B[1] - A[1], len = Math.hypot(dx, dy), nx = -dy / len, ny = dx / len;
    // co-op: the lane is wider (st.laneHalf); the flat view widens the road part of the way, so it still fits the screen
    const LH = (st && st.laneHalf) || CFG.laneHalf, wf = 1 + (LH / CFG.laneHalf - 1) * 0.6;
    const LW = 36 * k * wf / LH, P = (pos, lat) => [A[0] + dx * pos / 100 + nx * (lat || 0) * LW, A[1] + dy * pos / 100 + ny * (lat || 0) * LW];
    TREES.forEach(t => { const x = t[0] * w, y = t[1] * H; g.fillStyle = '#1B3524'; g.beginPath(); g.arc(x, y, 9, 0, 7); g.fill(); g.fillStyle = '#27492F'; g.beginPath(); g.arc(x - 2, y - 3, 5, 0, 7); g.fill(); });
    g.fillStyle = '#3D372B'; g.strokeStyle = '#5A5140'; g.lineWidth = 2; g.beginPath();
    const ra = 42 * k * wf, rb = 40 * k * wf;
    g.moveTo(A[0] + nx * ra, A[1] + ny * ra); g.lineTo(B[0] + nx * rb, B[1] + ny * rb); g.lineTo(B[0] - nx * rb, B[1] - ny * rb); g.lineTo(A[0] - nx * ra, A[1] - ny * ra); g.closePath(); g.fill(); g.stroke();
    const tower = (p0, col) => {
      g.save(); g.translate(p0[0], p0[1]); g.scale(k, k); const p = [0, 0];
      g.fillStyle = 'rgba(0,0,0,.4)'; g.beginPath(); g.ellipse(p[0], p[1] + 3, 22, 7, 0, 0, 7); g.fill();
      g.fillStyle = '#6A6672'; g.strokeStyle = '#2A2830'; g.lineWidth = 2; g.beginPath(); g.moveTo(p[0] - 14, p[1]); g.lineTo(p[0] - 11, p[1] - 46); g.lineTo(p[0] + 11, p[1] - 46); g.lineTo(p[0] + 14, p[1]); g.closePath(); g.fill(); g.stroke();
      g.fillStyle = '#7C7886'; g.fillRect(p[0] - 15, p[1] - 54, 30, 9); g.strokeRect(p[0] - 15, p[1] - 54, 30, 9);
      g.strokeStyle = '#CFC8B6'; g.beginPath(); g.moveTo(p[0], p[1] - 54); g.lineTo(p[0], p[1] - 72); g.stroke();
      g.fillStyle = col; g.beginPath(); g.moveTo(p[0], p[1] - 72); g.lineTo(p[0] + 13, p[1] - 67); g.lineTo(p[0], p[1] - 62); g.closePath(); g.fill();
      g.restore();
    };
    const AX = window.GameAccess, PAL = AX ? AX.palette : { you: '#4F7FE0', foe: '#D9552E', youEdge: '#9DBBF5', foeEdge: '#F5A48A', hp: ['#6FD08C', '#E8B84A'] };
    const calm = !!(AX && AX.calm), barK = AX ? AX.barScale : 1;
    tower(B, PAL.foe);
    drawn = [];
    if (!st) { tower(A, PAL.you); return; }
    const order = st.units.map(u => ({ u, p: P(u.pos, u.lat) })).sort((a, b) => a.p[1] - b.p[1]);
    const bars = st.units.length <= 140;
    for (const o of order) {
      const u = o.u, p = o.p, r = Math.max(3.8 * k, u.rad * LW), lift = (u.flying ? 16 : 0) * k;
      if (u.flying) { g.fillStyle = 'rgba(0,0,0,.35)'; g.beginPath(); g.ellipse(p[0], p[1] + 2, r, r / 2.5, 0, 0, 7); g.fill(); }
      const x = p[0], y = p[1] - lift; drawn.push({ id: u.id, x, y });
      g.globalAlpha = u.cloaked ? 0.4 : 1;
      // fill by side (yours blue, enemy red) so a faction colour can't make an enemy look like yours (ninth playtest); the faction shows as a centre dot
      const flash = u.hit > 0 && !calm; // Calm effects: no white hit flash
      g.fillStyle = flash ? '#FFFFFF' : (u.frozenT > 0 ? '#9FD8F5' : (u.side === 0 ? PAL.you : PAL.foe));
      g.strokeStyle = u.side === 0 ? PAL.youEdge : PAL.foeEdge; g.lineWidth = 2; g.beginPath();
      if (u.side === 0) g.arc(x, y, r, 0, 7); else { g.moveTo(x, y - r - 2); g.lineTo(x + r + 1, y + r); g.lineTo(x - r - 1, y + r); g.closePath(); }
      g.fill(); g.stroke();
      if (!flash) { g.fillStyle = FCOL[u.sf] || '#8E8798'; g.beginPath(); g.arc(x, y + (u.side === 0 ? 0 : r * 0.25), Math.max(1.6, r * 0.42), 0, 7); g.fill(); }
      const pc = pcol(u); if (pc) { g.strokeStyle = pc; g.lineWidth = 2.5; g.beginPath(); g.ellipse(x, y + r * 0.55, r + 3, (r + 3) * 0.5, 0, 0, 7); g.stroke(); } // co-op: the player colour ring
      if (u.shield > 0) { g.strokeStyle = '#C9C2B0'; g.lineWidth = 1; g.beginPath(); g.arc(x, y, r + 3, 0, 7); g.stroke(); }
      if (u.invT > 0) { g.strokeStyle = '#F2E3A0'; g.lineWidth = 2; g.beginPath(); g.arc(x, y, r + 4, 0, 7); g.stroke(); }
      g.globalAlpha = 1;
      if (u.id === selUnit) { g.strokeStyle = '#D9A441'; g.lineWidth = 2; g.beginPath(); g.arc(x, y, r + 7, 0, 7); g.stroke(); }
      if (u.stunT > 0 || u.tauntT > 0 || u.markT > 0 || u.weakT > 0 || u.hexT > 0 || u.burnT > 0 || u.slowT > 0 || u.vulnT > 0 || u.howlT > 0 || u.consT > 0 || u.bristleT > 0 || u.growth > 0 || u.ramp > 0) marks2d(g, u, x, y, r);
      if (bars && u.hp < u.maxHp) { const bw = 14 * barK, bh = 3 * barK, by = y - r - 4 - bh, o1 = barK > 1 ? 1 : 0; g.fillStyle = '#000'; g.fillRect(x - bw / 2 - o1, by - o1, bw + 2 * o1, bh + 2 * o1); g.fillStyle = PAL.hp[u.side ? 1 : 0]; g.fillRect(x - bw / 2, by, bw * Math.max(0, u.hp / u.maxHp), bh); }
    }
    tower(A, PAL.you);
    for (const f of st.fx) {
      g.globalAlpha = Math.min(1, f.t * 6);
      if (f.k === 'shot') { const a = P(f.a.pos, f.a.lat), b = P(f.b.pos, f.b.lat); g.strokeStyle = f.s === 0 ? '#BFD0F5' : '#F5B9A4'; g.lineWidth = 1; g.beginPath(); g.moveTo(a[0], a[1] - (f.fly ? 16 * k : 3)); g.lineTo(b[0], b[1] - 3); g.stroke(); }
      else if (f.k === 'tshot') { const a = f.s === 0 ? A : B, b = P(f.b.pos, f.b.lat); g.strokeStyle = '#F2C76B'; g.lineWidth = 2; g.beginPath(); g.moveTo(a[0], a[1] - 46 * k); g.lineTo(b[0], b[1] - (f.fly ? 16 * k : 0)); g.stroke(); }
      else if (f.k === 'zap') { const a = P(f.a.pos, f.a.lat), b = P(f.b.pos, f.b.lat); g.strokeStyle = '#BFE3FF'; g.lineWidth = 2; g.beginPath(); g.moveTo(a[0], a[1]); g.lineTo((a[0] + b[0]) / 2 + 5, (a[1] + b[1]) / 2 - 7); g.lineTo(b[0], b[1]); g.stroke(); }
      else if (f.k === 'burst') { const p = P(f.pos, f.lat); g.strokeStyle = f.c; g.lineWidth = 2; g.beginPath(); g.arc(p[0], p[1], 6 + (0.4 - f.t) * 40, 0, 7); g.stroke(); }
      else if (f.k === 'bolt') { const p = P(f.pos, f.lat); g.strokeStyle = '#BFE3FF'; g.lineWidth = 3; g.beginPath(); g.moveTo(p[0] - 8, 0); g.lineTo(p[0] + 4, p[1] / 2); g.lineTo(p[0], p[1]); g.stroke(); }
      else if (f.k === 'ab' && f.pos != null) ab2d(g, f, P, LW, k);
      g.globalAlpha = 1;
    }
    const banner = st.phase === 'over' ? (st.winner === 0 ? 'Victory' : 'Defeat') : (st.phase === 'build' && st.units.length ? 'Paused' : '');
    if (banner) { const ts = AX ? AX.textScale : 1; g.font = Math.round(12 * ts) + 'px system-ui,sans-serif'; const bw = g.measureText(banner).width + 24, bh = Math.round(22 * ts); g.fillStyle = 'rgba(20,18,26,.85)'; g.fillRect(w / 2 - bw / 2, 6, bw, bh); g.fillStyle = st.phase === 'over' ? '#D9A441' : '#A9A294'; g.textAlign = 'center'; g.fillText(banner, w / 2, 6 + bh * 0.68); }
  }
  // ---------- unit abilities in the flat view: a simple coloured ring, line or mark per event, and pips for statuses ----------
  const AB2 = { spears: ['line', '#F4EAD2', 0.35], challenge: ['ring', '#9FD8F5', 0.5], consecrate: ['zone', '#FFD76A', 3], howl: ['ring', '#E6F6FF', 0.6], bristle: ['burst', '#DFE6EE', 2, 0.35], harpoon: ['line', '#D9C49A', 0.25],
    breach: ['line', '#FFF2C4', 0.45], charge: ['line', '#D9C8FF', 0.3], lance: ['line', '#6B4FA8', 0.35], spray: ['cone', '#F28A3C', 0.3], quake: ['ring', '#C9A66B', 0.5], pierce: ['line', '#D9C8FF', 0.2],
    execute: ['x', '#FF3B30', 0.3], drain: ['line', '#8FE07A', 0.4], mend: ['line', '#C8FFD0', 0.35], grave: ['burst', '#EFE6D2', 0.6], harvest: ['rise', '#C9B6FF', 0.6], snipe: ['line', '#FF6B5A', 0.25],
    dive: ['burst', '#9FD8F5', 0.5], gdive: ['burst', '#A59C8E', 0.5], fling: ['burst', '#C9B08A', 0.5], cinder: ['ring', '#F28A3C', 0.5],
    feast: ['line', '#EFE6D2', 0.5], stomp: ['ring', '#FF5A1F', 0.5] };
  function ab2d(g, f, P, LW, k) {
    const d = AB2[f.a]; if (!d) return;
    const [kind, col, t0, only] = d; if (only && t0 - f.t > only) return; // a long event that shows only at its start
    const q = only ? Math.min(1, (t0 - f.t) / only) : Math.max(0, Math.min(1, 1 - f.t / t0)), a = P(f.pos, f.lat), b = f.b && f.b.pos != null ? P(f.b.pos, f.b.lat) : a, R = Math.max(1, f.r || 2) * LW;
    g.strokeStyle = g.fillStyle = col; g.lineWidth = 2;
    if (kind === 'line') { g.lineWidth = f.a === 'lance' || f.a === 'harpoon' || f.a === 'breach' ? 3 : 2; g.beginPath(); g.moveTo(a[0], a[1] - 4); g.lineTo(b[0], b[1] - 4); g.stroke(); g.beginPath(); g.arc(b[0], b[1] - 4, 3 + 4 * q, 0, 7); g.stroke(); }
    else if (kind === 'ring') { g.beginPath(); g.arc(a[0], a[1], 4 + R * q, 0, 7); g.stroke(); }
    else if (kind === 'zone') { g.globalAlpha = Math.min(1, f.t / 0.8); g.lineWidth = 2.5; g.beginPath(); g.arc(a[0], a[1], R, 0, 7); g.stroke(); g.globalAlpha *= 0.18; g.fill(); }
    else if (kind === 'cone') { const an = Math.atan2(b[1] - a[1], b[0] - a[0]), L = Math.max(R, Math.hypot(b[0] - a[0], b[1] - a[1])) * (0.4 + 0.6 * q); g.globalAlpha *= 0.7; g.beginPath(); g.moveTo(a[0], a[1]); g.arc(a[0], a[1], L, an - 0.35, an + 0.35); g.closePath(); g.fill(); }
    else if (kind === 'x') { const s = 5 + 4 * q; g.lineWidth = 3; g.beginPath(); g.moveTo(a[0] - s, a[1] - s - 4); g.lineTo(a[0] + s, a[1] + s - 4); g.moveTo(a[0] + s, a[1] - s - 4); g.lineTo(a[0] - s, a[1] + s - 4); g.stroke(); }
    else if (kind === 'burst') { g.beginPath(); g.arc(a[0], a[1], 3 + 12 * q * k, 0, 7); g.stroke(); }
    else if (kind === 'rise') { g.beginPath(); g.arc(a[0], a[1] - 4 - 20 * q * k, 3, 0, 7); g.fill(); }
  }
  // statuses: pips over the head (stunned, challenged, marked, weakened, hexed), rings for the rest
  function marks2d(g, u, x, y, r) {
    const t = performance.now() / 1000, ring = (col, rr, w) => { g.strokeStyle = col; g.lineWidth = w; g.beginPath(); g.arc(x, y, rr, 0, 7); g.stroke(); };
    if (u.growth > 0) ring('rgba(255,59,42,' + (0.3 + 0.4 * Math.min(1, u.growth / 1.5)).toFixed(2) + ')', r + 2, 2);
    if (u.howlT > 0) ring('#6FC0FF', r + 3, 2);
    if (u.consT > 0) ring('#FFD76A', r + 5, 1.5);
    if (u.slowT > 0 || u.vulnT > 0) ring('#BFE6FF', r + 1.5, u.vulnT > 0 ? 2.5 : 1.5);
    if (u.bristleT > 0) { g.strokeStyle = '#DFE6EE'; g.lineWidth = 1.5; g.beginPath(); for (let i = 0; i < 8; i++) { const a = i / 8 * 6.283; g.moveTo(x + Math.cos(a) * r, y + Math.sin(a) * r); g.lineTo(x + Math.cos(a) * (r + 4), y + Math.sin(a) * (r + 4)); } g.stroke(); }
    if (u.burnT > 0) { g.fillStyle = Math.sin(t * 17 + u.id) > 0 ? '#FF7A2A' : '#FFD27A'; g.beginPath(); g.arc(x + r * 0.5, y - r * 0.4, 2.2, 0, 7); g.fill(); }
    if (u.ramp > 0) { g.fillStyle = '#D9C8FF'; const n = Math.min(10, Math.floor(u.ramp)); for (let i = 0; i < n; i++) { const a = t * 3 + i / n * 6.283; g.fillRect(x + Math.cos(a) * (r + 3) - 1, y + Math.sin(a) * (r + 3) - 1, 2, 2); } }
    const pips = []; if (u.stunT > 0) pips.push('#FFE15A'); if (u.tauntT > 0) pips.push('#9FD8F5'); if (u.markT > 0) pips.push('#FF7A2A'); if (u.weakT > 0) pips.push('#B07CFF'); if (u.hexT > 0) pips.push('#D99CFF');
    pips.forEach((c, i) => { g.fillStyle = c; g.strokeStyle = '#231C26'; g.lineWidth = 1; g.beginPath(); g.arc(x + (i - (pips.length - 1) / 2) * 6, y - r - 10, 2.6, 0, 7); g.fill(); g.stroke(); });
  }
  $('lane').addEventListener('click', ev => {
    if (!st) return;
    if (performance.now() - ghostSkipClick < 600) return; // a finger that dragged the placement ghost already placed (or not)
    // build phase: a tap on your base places or picks a building
    if (st.phase === 'build' && basePc && view3d && want3d && !broken3d) { const p = view3d.pick(ev.clientX, ev.clientY); if (p) { if (navigator.vibrate) try { navigator.vibrate(8); } catch (_) { } boardPick(p); return; } }
    const r = $('lane').getBoundingClientRect(), x = ev.clientX - r.left, y = ev.clientY - r.top;
    const near = drawn.map(d => ({ id: d.id, q: (d.x - x) * (d.x - x) + (d.y - y) * (d.y - y) })).filter(d => d.q < 576 * kTap * kTap).sort((a, b) => a.q - b.q);
    // tapping the same spot again steps through the units stacked there
    const i = near.findIndex(d => d.id === selUnit);
    selUnit = near.length ? near[(i + 1) % near.length].id : null; renderUnit();
  });
  ghostHook($('lane'), true); // the battlefield base: hover, and drag to place on touch
  if ($('s3Board')) ghostHook($('s3Board'), false); // the build board scene: hover, and a short preview under a tap (a drag there turns the view)
  // controllers: your base's tiles on the battlefield join the D-pad navigation in the build phase
  if (window.Pad && Pad.addTargets) Pad.addTargets(() => {
    if (!st || st.phase !== 'build' || $('screenBattle').hidden || !basePc || !view3d || !want3d || broken3d || !$('screenBattle').classList.contains('merged')) return [];
    return view3d.targets().map(t => ({ id: 'base:' + t.pick, rect: t.rect, label: 'Tile ' + t.pick.slice(1), press: () => boardPick(t.pick) }));
  });
  // controller X (docs/controls.md): step through the units on the lane toward the enemy tower, starting where the armies meet
  if (window.Pad) Pad.on('info', () => {
    if (!st || $('screenBattle').hidden) return false;
    const alive = st.units.filter(u => !u.dead && u.hp > 0).sort((a, b) => a.pos - b.pos || a.id - b.id);
    if (!alive.length) return false;
    let i = alive.findIndex(u => u.id === selUnit);
    if (i < 0) { const mine = alive.filter(u => u.side === 0), front = mine.length ? Math.max(...mine.map(u => u.pos)) : alive[0].pos; i = alive.findIndex(u => u.pos >= front); if (i < 0) i = 0; }
    else i = (i + 1) % alive.length;
    selUnit = alive[i].id; renderUnit(); return true;
  });

  // ---------- co-op battles: the host's page runs the battle; the others send their actions and draw what it sends ----------
  const r1c = x => Math.round((x || 0) * 10) / 10, r2 = x => Math.round((x || 0) * 100) / 100;
  // a building action on this player's own base: applied here at once, and on the host's page too in co-op
  function bact(name, ...args) {
    const ok = Game[name](st, mi(), ...args);
    if (co && ok) { if (co.host) hostSend(true); else co.send({ t: 'bact', b: co.battle, a: name, args }); }
    return ok;
  }
  const readyCount = () => co.ready.filter((r, i) => r || co.away[i]).length;
  function coopRoundButton() {
    const mine = co.ready[co.p], b = $('btnRound');
    b.textContent = mine ? `Ready ${readyCount()}/${co.names.length} · tap to wait` : `Ready for round ${st.round} (${readyCount()}/${co.names.length})`;
    b.classList.toggle('gold', !mine);
  }
  function coopReadyLine() {
    const wait = co.names.filter((n, i) => !co.ready[i] && !co.away[i] && i !== co.p);
    if (!co.ready[co.p]) return 'The round starts when everyone is ready.';
    return wait.length ? 'Waiting for ' + wait.join(', ') + '.' : '';
  }
  function coopReady() {
    co.ready[co.p] = !co.ready[co.p];
    if (co.host) { checkReady(); hostSend(false); } else co.send({ t: 'bready', b: co.battle, on: co.ready[co.p] });
    if (st.phase === 'build') renderBuild();
  }
  function checkReady() {
    if (!co || !co.host || !st || st.phase !== 'build' || readyCount() < co.names.length) return;
    co.ready = co.ready.map(() => false);
    Game.startRound(st); acc = 0; hostSend(true);
  }
  function teamTable() {
    const rows = co.names.map((n, p) => {
      const s = st.sides[2 * p], dmg = s.placed.reduce((a, b) => a + b.dmgDone, 0), kills = s.placed.reduce((a, b) => a + b.kills, 0);
      return `<tr><td><span class="dot" style="background:${colOf(p)}"></span>${esc(n)}${p === co.p ? ' (you)' : ''}${co.away[p] ? ' <span class="mute">left</span>' : ''}</td><td class="n">${Math.round(dmg).toLocaleString()}</td><td class="n">${kills}</td></tr>`;
    }).join('');
    return `<b>Your team</b><table><tr><th>Player</th><th class="n">Damage</th><th class="n">Kills</th></tr>${rows}</table>`;
  }
  // host: the battle state for the others (the bases in full when asked, the units and effects every time)
  function encSide(s) {
    const o = {};
    for (const k in s) {
      if (k === 'loadout') o.loadout = s.loadout.map(d => d.id);
      else if (k === 'placed') o.placed = s.placed.map(b => Object.assign({}, b, { def: b.def.id }));
      else if (k !== 'foe' && k !== 'spawnTally') o[k] = s[k];
    }
    return o;
  }
  function hostSend(full) {
    if (!co || !co.host || !st) return;
    const fresh = [], list = [];
    for (const u of st.units) {
      if (u.dead) continue;
      if (!co.sent.has(u.id)) { co.sent.add(u.id); fresh.push({ id: u.id, side: u.side, owner: u.owner, name: u.name, kind: u.kind, flying: u.flying, rad: u.rad, rng: u.rng, ivl: u.ivl, spd: u.spd, dmg: u.dmg, dt: u.dt, at: u.at, sf: u.sf, se: u.se, traits: u.traits, src: u.src, summon: u.summon }); }
      list.push([u.id, r2(u.pos), r2(u.lat), r1c(u.hp), r1c(u.maxHp), r1c(u.shield), r2(u.cd), r2(u.hit), r2(u.frozenT), r2(u.stunT), u.cloaked ? 1 : 0, r2(u.invT), u.kills || 0, r2(u.growth), u.tg && !u.tg.dead ? u.tg.id : 0,
        // ability statuses the lane draws (unit abilities, 2026-12-19)
        [r2(u.markT), r2(u.vulnT), r2(u.weakT), r2(u.burnT), r2(u.slowT), r2(u.hexT), r2(u.tauntT), u.tauntBy && !u.tauntBy.dead ? u.tauntBy.id : 0, r2(u.howlT), r2(u.bristleT), r2(u.consT), u.ramp || 0]]);
    }
    const pt = q => q && { pos: r2(q.pos), lat: r2(q.lat) };
    const fx = st.fx.filter(f => !f._s).map(f => { f._s = 1; const o = { k: f.k, t: f.t, s: f.s, c: f.c, fly: f.fly, pos: f.pos != null ? r2(f.pos) : undefined, lat: f.lat != null ? r2(f.lat) : undefined, a: f.k === 'ab' ? f.a : pt(f.a), b: pt(f.b) };
      if (f.k === 'ab') { o.id = f.id; o.r = f.r; o.ids = f.ids; } // unit abilities: name, acting unit, radius, taunted units
      return o; });
    const m = { t: 'bstate', b: co.battle, round: st.round, phase: st.phase, st: r2(st.t), winner: st.winner, ready: co.ready.slice(), away: co.away.slice(), units: list, fresh, fx,
      towers: [st.sides[0].towerHp, st.sides[0].towerMaxHp, st.sides[1].towerHp, st.sides[1].towerMaxHp] };
    if (full) m.sides = st.sides.map(encSide);
    co.all(m);
  }
  // host: an action from another player's page
  function hostMsg(p, m) {
    if (!co || !co.host || !st || m.b !== co.battle) return;
    if (m.t === 'bact' && ['place', 'sell', 'upgrade', 'choosePath', 'upgradeMine', 'upgradeTower'].includes(m.a) && Array.isArray(m.args)) {
      Game[m.a](st, 2 * p, ...m.args); hostSend(true); if (st.phase === 'build' && !$('screenBattle').hidden) renderBuild();
    } else if (m.t === 'bready') { co.ready[p] = !!m.on; checkReady(); hostSend(false); if (st.phase === 'build') renderBuild(); }
  }
  // the others: draw what the host sends
  function clientMsg(m) {
    if (!co || co.host || !st || m.t !== 'bstate' || m.b !== co.battle) return;
    const was = st.phase;
    st.round = m.round; st.phase = m.phase; st.winner = m.winner; st.t = m.st;
    co.ready = m.ready; co.away = m.away || co.away;
    if (m.sides) m.sides.forEach((x, i) => {
      const s = st.sides[i]; if (!s) return;
      for (const k in x) {
        if (k === 'loadout') s.loadout = x.loadout.map(id => Game.DEF[id]).filter(Boolean);
        else if (k === 'placed') s.placed = x.placed.map(b => Object.assign(b, { def: Game.DEF[b.def] })).filter(b => b.def);
        else s[k] = x[k];
      }
    });
    else if (m.towers) [0, 1].forEach(i => { st.sides[i].towerHp = m.towers[2 * i]; st.sides[i].towerMaxHp = m.towers[2 * i + 1]; });
    for (const f of m.fresh || []) co.mirror.set(f.id, Object.assign({ pos: 0, lat: 0, dead: false, hp: 1, maxHp: 1 }, f));
    const out = [];
    for (const a of m.units || []) {
      const u = co.mirror.get(a[0]); if (!u) continue;
      if (u._tp == null) { u.pos = a[1]; u.lat = a[2]; }
      u._tp = a[1]; u._tl = a[2]; u.hp = a[3]; u.maxHp = a[4]; u.shield = a[5]; u.cd = a[6]; u.hit = a[7]; u.frozenT = a[8]; u.stunT = a[9];
      u.cloaked = !!a[10]; u.invT = a[11]; u.kills = a[12]; u.growth = a[13]; u._tg = a[14];
      const q = a[15]; if (q) { u.markT = q[0]; u.vulnT = q[1]; u.weakT = q[2]; u.burnT = q[3]; u.slowT = q[4]; u.hexT = q[5]; u.tauntT = q[6]; u._tb = q[7]; u.howlT = q[8]; u.bristleT = q[9]; u.consT = q[10]; u.ramp = q[11]; }
      out.push(u);
    }
    const alive = new Set(out.map(u => u.id));
    for (const id of Array.from(co.mirror.keys())) if (!alive.has(id)) co.mirror.delete(id);
    for (const u of out) { u.tg = u._tg ? co.mirror.get(u._tg) || null : null; u.tauntBy = u._tb ? co.mirror.get(u._tb) || null : null; }
    st.units = out;
    for (const f of m.fx || []) st.fx.push(f);
    if (st.phase !== 'combat') st.fx.length = 0;
    if (!$('screenBattle').hidden) { renderHud(); if (st.phase === 'build' && was === 'build') renderBuild(); }
  }
  // the others: between the host's updates units glide to where the host last saw them
  function clientFrame(dt) {
    st.t = Math.min(CFG.roundTime, st.t + dt);
    const k = Math.min(1, dt * 12);
    for (const u of st.units) if (u._tp != null) { u.pos += (u._tp - u.pos) * k; u.lat += (u._tl - u.lat) * k; }
    for (let i = st.fx.length - 1; i >= 0; i--) { st.fx[i].t -= dt; if (st.fx[i].t <= 0) st.fx.splice(i, 1); }
  }

  // ---------- loop ----------
  let last = 0, acc = 0;
  let lastFrameAt = 0, lastSend = 0;
  function frame(ts) {
    const dt = Math.min(0.1, (ts - last) / 1000 || 0); last = ts; lastFrameAt = performance.now();
    if (st && !$('screenBattle').hidden) { update(ts, dt); draw(); }
    requestAnimationFrame(frame);
  }
  function update(ts, dt) {
    if (st.phase === 'combat') {
      if (co && !co.host) clientFrame(dt);
      else {
        acc += dt * (fast && !co ? 4 : 1) * (co ? 1 : speedK()); // Battle speed setting (access.js); co-op runs at one speed for everyone
        let n = 0; while (acc >= CFG.dt && n < 40 && st.phase === 'combat') { Game.tick(st, CFG.dt); acc -= CFG.dt; n++; }
        if (n >= 40) acc = 0;
        if (co && ts - lastSend >= 100) { lastSend = ts; hostSend(false); } // about ten updates a second for the others
      }
      renderHud();
      if (selUnit && ++tickN % 12 === 0) renderUnit();
    }
    if (st.phase !== lastPhase) {
      const from = lastPhase; lastPhase = st.phase;
      if (co && co.host && from) hostSend(true);
      if (co && from === 'build') { selUid = null; selCard = null; rot = false; hint = ''; }
      if (st.phase === 'over') {
        overAt = ts; renderHud();
        if (co && co.host && !co.ended) { co.ended = true; co.onOver(st.winner === 0); }
      }
      else { if (st.phase === 'build' || (selUnit && !st.units.some(u => u.id === selUnit))) selUnit = null; renderAll(); renderUnit(); window.scrollTo(0, 0); }
    }
    if (st.phase === 'over' && !reported && ts - overAt > 1800) { reported = true; report(); }
  }
  // the host keeps the battle going for everyone even when its page is in the background (no animation frames there)
  setInterval(() => {
    if (!co || !co.host || !st || st.phase !== 'combat' || performance.now() - lastFrameAt < 400) return;
    const ts = performance.now(); update(ts, 0.1); last = ts;
  }, 100);

  // ---------- end-of-battle report ----------
  function report() {
    const p = mySide(), e = foeSide(), T0 = st.sides[0], T1 = st.sides[1], won = st.winner === 0, box = $('report'); box.innerHTML = '';
    const fmt = n => Math.round(n).toLocaleString();
    const hp = n => fmt(Math.max(0, n));
    const typeTable = (title, obj) => `<div class="panel"><b>${title}</b><table><tr><th>Type</th><th class="n">Damage</th></tr>` + TYPES.map(t => `<tr><td>${t === 'Other' ? 'Other (tower, burn, reflect)' : t}</td><td class="n">${fmt(obj[t])}</td></tr>`).join('') + '</table></div>';
    box.appendChild(el('div', 'panel result', `<h2 class="${won ? 'goldt' : ''}">${won ? 'Victory' : st.quit ? (runCtx ? 'You quit: counts as a loss' : 'You quit') : 'Defeat'}</h2><div class="mute">Round ${st.round}</div><div class="towers"><div>${co ? 'Your team\'s tower' : 'Your tower'}<br><b>${hp(T0.towerHp)} / ${T0.towerMaxHp}</b></div><div>Enemy tower<br><b>${hp(T1.towerHp)} / ${T1.towerMaxHp}</b></div></div>`));
    const credit = (side, b) => (b.path ? ' ' + pathChip(b) : '') + (b.def.kind === 'aura' ? ' <span class="mute">aura added about ' + fmt(b.supDone) + ' damage</span>' : '');
    const rows = p.placed.slice().sort((a, b) => b.dmgDone - a.dmgDone).map(b => `<tr><td>${esc(b.def.name)} ${lv(b.level)}${credit(p, b)}</td><td class="n">${fmt(b.dmgDone)}</td><td class="n">${b.kills}</td></tr>`).join('');
    box.appendChild(el('div', 'panel', `<b>${co ? 'Your buildings' : 'Damage by building'}</b><table><tr><th>Building</th><th class="n">Damage</th><th class="n">Kills</th></tr>${rows || '<tr><td colspan="3" class="mute">None placed.</td></tr>'}</table><div class="mute" style="font-size:12px">Sold buildings aren't listed.</div>`));
    box.appendChild(el('div', '', typeTable('Damage dealt by type', p.dealt)));
    box.appendChild(el('div', '', typeTable('Damage taken by type', p.taken)));
    const reveal = el('div', 'panel', `<b>${st.echo ? 'Echo base revealed: ' + esc(st.echo.name) : co ? 'The enemy base you faced' : 'Enemy base revealed'}</b><div class="mute" style="font-size:12px;margin-bottom:6px">Gold mine Lv ${e.mine} · Tower Lv ${T1.towerLvl} · Loadout: ${e.loadout.map(d => esc(d.name)).join(', ')}</div>`);
    const gridHost = el('div'); gridHost.id = 'foeGrid'; renderGrid(gridHost, e, false); reveal.appendChild(gridHost);
    const erows = e.placed.slice().sort((a, b) => b.dmgDone - a.dmgDone).map(b => `<tr><td>${esc(b.def.name)} ${lv(b.level)}${credit(e, b)}</td><td class="n">${fmt(b.dmgDone)}</td><td class="n">${b.kills}</td></tr>`).join('');
    reveal.appendChild(el('div', '', `<table style="margin-top:8px"><tr><th>Enemy building</th><th class="n">Damage</th><th class="n">Kills</th></tr>${erows}</table>`));
    const eb = bonusLines(e); reveal.appendChild(el('div', '', '<div style="margin-top:8px"><b>Enemy bonuses</b></div>' + (eb.length ? eb.map(t => '<div style="font-size:12px">' + t + '</div>').join('') : '<div class="mute">None.</div>')));
    box.appendChild(reveal);
    if (window.S3) S3.show('s3Report', 'report', { key: 'report' + battleN, ruin: won ? 1 : 0, gw: CFG.gridW, gh: CFG.gridH, foeFaction: (e.loadout[0] || {}).faction,
      placed: e.placed.map(b => ({ def: b.def, x: b.x, y: b.y, w: b.w, h: b.h, level: b.level, path: b.path || null })) });
    const act = el('div', ''); act.style.cssText = 'display:flex;gap:10px;flex-wrap:wrap';
    if (co) box.insertBefore(el('div', 'panel', teamTable()), box.children[1]);
    if (runEnd || (st.quit && runCtx)) {
      const go = el('button', 'btn gold', 'Continue'); go.id = 'btnContinue';
      go.onclick = st.quit ? () => { runEnd = null; st = null; runCtx.onLeave(); } : () => { const f = runEnd; runEnd = null; st = null; f(won); };
      act.appendChild(go); box.appendChild(act); show('screenReport'); return;
    }
    const again = el('button', 'btn gold', 'Rematch'); again.onclick = () => startBattle();
    const fresh = el('button', 'btn', 'New battle'); fresh.onclick = () => { scout(); renderLoadout(); show('screenLoadout'); };
    act.appendChild(again); act.appendChild(fresh); box.appendChild(act);
    show('screenReport');
  }

  // ---------- wiring ----------
  $('btnStart').onclick = () => runCtx ? runCtx.onPick(picked.slice()) : startBattle();
  $('btnMine').onclick = () => { bact('upgradeMine'); renderBuild(); };
  $('btnTower').onclick = () => { bact('upgradeTower'); renderAll(); };
  const speedK = () => window.GameAccess ? window.GameAccess.speed : 1;
  window.addEventListener('access-change', () => { if ($('btnFast')) speedLabel(); });
  function speedLabel() { $('btnFast').textContent = 'Speed ×' + (fast && !co ? 4 : 1) * speedK(); $('btnFast').setAttribute('aria-pressed', String(fast)); }
  $('btnFast').onclick = () => { fast = !fast; speedLabel(); };
  $('btnRound').onclick = () => {
    if (co) { coopReady(); return; }
    selUid = null; selCard = null; rot = false; hint = ''; Game.startRound(st); acc = 0;
  };
  let leaveArmed = 0;
  const leave = ev => {
    const b = ev.currentTarget, now = Date.now();
    if (now - leaveArmed < 6000) {
      leaveArmed = 0; ['btnLeave', 'btnLeave2'].forEach(i => { $(i).textContent = 'Quit'; });
      if (co) { const f = co.onQuit; co = null; st = null; f(); return; } // co-op: leave the room
      // quitting shows the battle report first, so a quit still teaches something (ninth playtest)
      if (st) { st.quit = true; st.phase = 'over'; st.winner = 1; reported = true; report(); return; }
      if (runCtx) { runEnd = null; runCtx.onLeave(); } else { renderLoadout(); show('screenLoadout'); }
    }
    else { leaveArmed = now; b.textContent = co ? (co.host ? 'Confirm: ends the room for all' : 'Confirm: leave the room') : runCtx ? 'Confirm: counts as a loss' : 'Tap to confirm'; setTimeout(() => { if (leaveArmed === now) { leaveArmed = 0; b.textContent = 'Quit'; hint = 'Quit cancelled: tap Quit again to leave.'; if (st && st.phase === 'build') renderBuild(); else { b.textContent = 'Quit cancelled'; setTimeout(() => { if (!leaveArmed && b.textContent === 'Quit cancelled') b.textContent = 'Quit'; }, 2500); } } }, 6000); }
  };
  $('btnLeave').onclick = leave; $('btnLeave2').onclick = leave;
  $('lane').dataset.h = 150;
  scout(); renderLoadout(); requestAnimationFrame(frame);
  window.__demo = { get st() { return st; } };
  // Entry points for the run screens (run-ui.js). The single-battle test mode does not use them.
  window.__battle = {
    // the single battle as before the run layer: a random enemy and all 36 buildings
    test() { runCtx = null; runEnd = null; st = null; picked = []; scout(); renderLoadout(); show('screenLoadout'); },
    // run mode loadout: ids are the pool's definition ids; onPick(ids) starts the battle (through start below);
    // onLeave() runs when the player leaves a battle; scoutHtml fills the scouting panel
    loadout(o) {
      runCtx = o; runEnd = null; st = null; filter = 'All'; filterE = 'All';
      picked = (o.preset || []).filter(id => o.ids.includes(id)).slice(0, CFG.loadout);
      $('scout').innerHTML = o.scoutHtml; renderLoadout(); show('screenLoadout');
    },
    // run mode battle: onEnd(won) fires when the player taps Continue on the report
    start(playerIds, foe, opts, onEnd) { runEnd = onEnd; startBattle(playerIds, foe, opts); },
    stop() { st = null; runCtx = null; runEnd = null; co = null; $('btnFast').hidden = false; },
    // co-op battle: o = { p, host, names, cols, away, setup, all(msg) (host), send(msg) (others), onOver(won) (host),
    // onEnd(won) after Continue on the report, onQuit() when this player leaves the room }
    coop(o) {
      for (const id in o.defs || {}) if (!Game.DEF[id]) Game.DEF[id] = o.defs[id];
      runCtx = null; runEnd = o.onEnd; fast = false; $('btnFast').hidden = true;
      co = { p: o.p, me: 2 * o.p, host: !!o.host, names: o.names, cols: o.cols, battle: o.setup.battle, ready: o.names.map(() => false), away: (o.away || []).slice(),
        all: o.all, send: o.send, onOver: o.onOver, onQuit: o.onQuit, sent: new Set(), mirror: new Map(), ended: false };
      startBattle(o.setup.playerIds, o.setup.enemy, o.setup.opts);
      if (co.host) hostSend(true); else st.units = [];
    },
    coopMsg(p, m) { if (co && co.host) hostMsg(p, m); else clientMsg(m); },
    coopAway(p) { if (!co || !st) return; co.away[p] = true; if (co.host) { checkReady(); hostSend(false); } if (st && st.phase === 'build' && !$('screenBattle').hidden) renderBuild(); },
    busy() { return !!st && (!$('screenBattle').hidden || !$('screenReport').hidden); },
    card(b, extra) { return cardBody(el('div', 'card'), b, extra); },
    FCOL, ECOL, esc,
  };
})();
