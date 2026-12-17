// Tug of War battle demo: screens and drawing.
(function () {
  const { CFG, BUILDINGS, FACTIONS, ELEMENTS, BONUS_INFO } = DATA;
  const FCOL = { Humans: '#3F6FB5', Dwarves: '#A8742A', Elves: '#2E8B57', Orcs: '#8A4B2A', Undead: '#6B5B95', Demons: '#A12F3B' };
  const ECOL = { Fire: '#F28A3C', Frost: '#9FD8F5', Storm: '#D9C8FF', Earth: '#C9A66B', Shadow: '#B9A4E6', Light: '#F2E3A0' };
  const TYPES = ['Slashing', 'Piercing', 'Magic', 'Siege', 'Other'];
  const TRAIT = {
    mark: 'Mark', guard: 'Guard', reach: 'Reach (can hit flyers)', cloak: 'Cloaked until its first attack', lifesteal: 'Life drain', splash: 'Splash damage',
    slow: 'Slows what it hits', stunFirst: 'First hit stuns', towerBonus: '+50% damage to the tower', heal: 'Heals allies', summonOnDeath: 'Rises once as a skeleton',
    deathBurst: 'Explodes on death', growOnKill: 'Bloodlust', execute: 'Finisher', shred: 'Sunder', weaken: 'Rune of Weakness', pierce: 'Piercing shot',
    antiAir: '+75% damage to flyers', backline: 'Goes for the back line', regen: 'Regenerates', thorns: 'Spiked armor', burn: 'Burn', chain1: 'Arcs to one extra enemy',
    towerDive: 'Tower dive', launch: 'Flings goblins', summonOnKill: 'Its kills rise as skeletons', harvest: 'Soul harvest', ramp: 'Each attack stronger than the last',
    ward: 'Takes 20% less damage',
  };
  const $ = id => document.getElementById(id);
  const el = (tag, cls, html) => { const e = document.createElement(tag); if (cls) e.className = cls; if (html != null) e.innerHTML = html; return e; };
  const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const r1 = x => Math.round(x * 10) / 10;
  const plural = (name, n) => n === 1 ? name : (/man$/.test(name) ? name.replace(/man$/, 'men') : name + 's');
  let seed = Math.floor(Math.random() * 1e9), enemy = null, picked = [], filter = 'All', filterE = 'All';
  // run mode (set by run-ui.js through window.__battle): null in the single-battle test mode
  let runCtx = null, runEnd = null;
  let st = null, selCard = null, selUid = null, selUnit = null, fast = false, lastPhase = '', hint = '', overAt = 0, reported = false, drawn = [], tickN = 0, kTap = 1;

  const unitLine = (u, n) => `Spawns ${n} ${esc(plural(u.name, n))}: ${u.kind}, ${u.dt} damage, ${u.at} armor`;
  const statLine = u => `Health ${Math.round(u.hp)}, damage ${r1(u.dmg)} every ${u.ivl}s, range ${u.rng}, speed ${r1(u.spd)}`;
  const kindWord = b => b.kind === 'spawner' ? 'Spawner' : b.kind === 'economy' ? 'Economy' : 'Aura';
  const meta = b => `<span class="dot" style="background:${FCOL[b.faction]}"></span>${b.faction} · ${b.element} · ${kindWord(b)} · ${b.rarity} · ${b.w}×${b.h} tiles`;
  const TT = DATA.TYPE_TABLE, ARM = ['Unarmored', 'Light', 'Medium', 'Heavy'], DMG = ['Slashing', 'Piercing', 'Magic', 'Siege'];
  const dmgHint = dt => `${dt}: strong against ${ARM.find(a => TT[dt][a] > 1)}, weak against ${ARM.find(a => TT[dt][a] < 1)}`;
  const armHint = at => `${at} armor: weak to ${DMG.find(d => TT[d][at] > 1)}, resists ${DMG.find(d => TT[d][at] < 1)}`;
  const counterHint = u => dmgHint(u.dt) + '. ' + armHint(u.at) + '.';
  const traitWords = t => Object.keys(t || {}).map(k => k === 'firstMult' ? 'First attack deals ×' + t[k] : TRAIT[k]).filter(Boolean);

  // ---------- loadout screen ----------
  function scout() {
    enemy = Game.rollEnemy(seed++);
    $('scout').innerHTML = `<b class="goldt cap">Enemy scouted</b><br>Factions: <b>${enemy.factions.join('</b> and <b>')}</b><br>Elements: ${enemy.elements.join(', ')}<br><span class="mute">Its buildings stay hidden; it brings 6. Battlefield modifier: none in this demo.</span><br>`;
    const b = el('button', 'btn', 'Scout a different enemy'); b.style.marginTop = '6px'; b.onclick = scout; $('scout').appendChild(b);
  }
  function filterRow(host, names, cur, set) {
    host.innerHTML = '';
    names.forEach(name => { const b = el('button', 'btn', name); b.setAttribute('aria-pressed', String(cur === name)); b.onclick = () => { set(name); renderLoadout(); }; host.appendChild(b); });
  }
  function cardBody(card, b, extra) {
    card.appendChild(el('div', 'stat', meta(b) + (extra || '')));
    if (b.unit) { card.appendChild(el('div', '', unitLine(b.unit, b.unit.n))); card.appendChild(el('div', 'stat', statLine(b.unit))); card.appendChild(el('div', 'stat', counterHint(b.unit))); }
    card.appendChild(el('div', '', esc(b.text)));
    if (b.kind === 'aura') card.appendChild(el('div', '', supportLine(1)));
    card.appendChild(el('div', 'stat', 'Partner effect: ' + esc(b.adjText)));
    return card;
  }
  function renderLoadout() {
    $('loadH').textContent = runCtx ? runCtx.title : 'Tug of War: battle demo';
    $('loadSub').textContent = runCtx ? 'Choose up to 6 buildings from your pool. Your base starts empty every battle; only the pool carries over.' : 'Test build of one battle. Every number is a placeholder, and the buildings are unreviewed first drafts.';
    $('btnLoadBack').hidden = !!runCtx;
    filterRow($('filters'), ['All'].concat(FACTIONS), filter, v => { filter = v; });
    filterRow($('filtersE'), ['All'].concat(ELEMENTS), filterE, v => { filterE = v; });
    const c = $('cards'); c.innerHTML = '';
    const list = (runCtx ? runCtx.ids.map(id => Game.DEF[id]) : BUILDINGS).filter(b => (filter === 'All' || b.faction === filter) && (filterE === 'All' || b.element === filterE));
    list.forEach(b => {
      const on = picked.includes(b.id);
      const card = el('div', 'card' + (on ? ' on' : ''));
      const pick = el('button', 'pick', `<span class="nm">${esc(b.name)}</span><span class="${on ? 'goldt' : 'mute'}">${on ? 'Chosen' : b.cost + ' gold'}</span>`);
      pick.setAttribute('aria-pressed', String(on));
      pick.onclick = () => { if (on) picked = picked.filter(id => id !== b.id); else if (picked.length < CFG.loadout) picked.push(b.id); renderLoadout(); };
      card.appendChild(pick);
      cardBody(card, b, on ? ' · ' + b.cost + ' gold' : '');
      c.appendChild(card);
    });
    if (!list.length) c.appendChild(el('div', 'mute', 'No building has that faction and element filter together.'));
    $('picked').innerHTML = `<b>${picked.length} of ${CFG.loadout} chosen</b>` + (picked.length ? ': ' + picked.map(id => esc(Game.DEF[id].name)).join(', ') : '');
    $('btnStart').disabled = picked.length === 0;
  }
  // hides every screen of the page (the run screens too) except the one shown
  function show(id) { document.querySelectorAll('#app > section').forEach(s => { s.hidden = s.id !== id; }); window.scrollTo(0, 0); }

  // ---------- battle screen ----------
  function startBattle(playerIds, foe, opts) {
    st = playerIds ? Game.newBattle(playerIds, foe, opts) : Game.newBattle(picked, enemy); selCard = (playerIds || picked)[0]; selUid = null; selUnit = null; lastPhase = ''; hint = ''; overAt = 0; reported = false;
    $('unitInfo').hidden = true;
    show('screenBattle'); renderAll();
  }
  const laneH = build => build ? (window.innerHeight < 780 ? 120 : 150) : Math.max(260, Math.min(380, Math.round(window.innerHeight * 0.48)));
  function renderAll() {
    const build = st.phase === 'build';
    $('build').hidden = !build; $('startBar').hidden = !build; $('combatBar').hidden = build;
    $('lane').dataset.h = laneH(build);
    $('btnFast').textContent = 'Fast-forward: ' + (fast ? 'on' : 'off'); $('btnFast').setAttribute('aria-pressed', String(fast));
    renderHud(); if (build) renderBuild();
  }
  function renderHud() {
    const p = st.sides[0], e = st.sides[1];
    $('hpYou').style.width = Math.max(0, 100 * p.towerHp / p.towerMaxHp) + '%';
    $('hpFoe').style.width = Math.max(0, 100 * e.towerHp / e.towerMaxHp) + '%';
    $('hpYouT').textContent = Math.ceil(p.towerHp) + ' / ' + p.towerMaxHp;
    $('hpFoeT').textContent = Math.ceil(e.towerHp) + ' / ' + e.towerMaxHp;
    if (st.phase === 'build') { $('phaseT').textContent = 'Round ' + st.round + ' · Build'; $('phaseS').textContent = 'Combat paused'; }
    else if (st.phase === 'combat') { const left = Math.max(0, CFG.roundTime - st.t); $('phaseT').textContent = 'Round ' + st.round + ' · Combat'; $('phaseS').textContent = left.toFixed(0) + ' seconds left'; $('timer').style.width = (100 * st.t / CFG.roundTime) + '%'; }
    else { $('phaseT').textContent = st.winner === 0 ? 'Enemy tower destroyed' : 'Your tower destroyed'; $('phaseS').textContent = 'Battle over'; }
  }
  function renderBuild() {
    const side = st.sides[0];
    $('gold').textContent = side.gold;
    $('inc').innerHTML = '+' + Game.incomePreview(side, st.round) + ' this round<br>plus economy buildings';
    const ot = Game.overtimeLoss(st.round), otNext = ot ? '' : (st.round + 1 >= CFG.overtimeFrom ? ' Overtime starts next round.' : '');
    $('incomeLine').textContent = (ot ? 'Overtime: both towers lose ' + ot + ' life when this round starts, and more each round after. ' : '') + (side.lastIncome.length ? 'Last round you earned: ' + side.lastIncome.map(l => l[0] + ' +' + l[1]).join(', ') + '. Base income grows by ' + CFG.incomeGrowth + ' every round.' : 'Base income grows by ' + CFG.incomeGrowth + ' every round.') + otNext;
    const mc = Game.mineCost(side), tc = Game.towerCost(side), tg = Game.towerGain(side);
    $('btnMine').innerHTML = `<b>Gold mine</b> L${side.mine}<br>` + (mc == null ? 'At maximum' : `+${CFG.mineIncome} gold a round<br><span class="goldt">${mc} gold</span>`);
    $('btnMine').disabled = mc == null || side.gold < mc;
    $('btnTower').innerHTML = `<b>Tower</b> L${side.towerLvl}<br>` + (tc == null ? 'At maximum' : `+${tg.hp} life, +${tg.dmg} damage<br><span class="goldt">${tc} gold</span>`);
    $('btnTower').disabled = tc == null || side.gold < tc;
    const m = $('menu'); m.innerHTML = '';
    side.loadout.forEach(b => {
      const pr = Game.cost(side, b);
      const c = el('button', 'bc', `<span class="dot" style="background:${FCOL[b.faction]}"></span><b>${esc(b.name)}</b><br>${b.element} · ${b.w}×${b.h}<br><span class="${side.gold >= pr ? 'goldt' : 'mute'}">${pr} gold</span>`);
      c.setAttribute('aria-pressed', String(selCard === b.id));
      c.onclick = () => { selCard = selCard === b.id ? null : b.id; selUid = null; hint = ''; renderBuild(); };
      m.appendChild(c);
    });
    renderStrip(); renderGrid($('grid'), side, true); renderInfo(); renderBonus(); renderSeen();
    $('btnRound').textContent = 'Start round ' + st.round;
    $('hint').textContent = hint || (side.placed.some(b => b.def.kind === 'spawner') || st.units.some(u => u.side === 0) ? '' : 'No spawner placed: nothing will defend your tower.');
  }
  function renderStrip() {
    const side = st.sides[0], s = $('strip'); s.innerHTML = '';
    const b = selUid && Game.byUid(side, selUid);
    if (b) {
      const uc = Game.upgradeCost(side, b), sv = Game.sellValue(st, b);
      s.appendChild(el('span', '', `<b>${esc(b.def.name)}</b> L${b.level}`));
      const up = el('button', 'btn', 'Upgrade: ' + uc + ' gold'); up.disabled = side.gold < uc;
      up.onclick = () => { Game.upgrade(st, 0, b.uid); hint = ''; renderBuild(); };
      const se = el('button', 'btn', 'Sell: ' + sv + ' gold (' + (b.placedRound === st.round ? 'full' : 'half') + ')');
      se.onclick = () => { Game.sell(st, 0, b.uid); selUid = null; hint = ''; renderBuild(); };
      s.appendChild(up); s.appendChild(se);
    } else if (selCard) {
      const d = Game.DEF[selCard];
      let room = false;
      for (let y = 0; y < CFG.gridH && !room; y++) for (let x = 0; x < CFG.gridW && !room; x++) room = Game.canPlace(side, d, x, y);
      const pr = Game.cost(side, d);
      s.appendChild(el('span', '', !room ? `<b>No room for ${esc(d.name)}</b>: your base has no free ${d.w}×${d.h} space. Hatched tiles open 2 per round, or sell a building to make room.`
        : side.gold < pr ? `<b>${esc(d.name)}</b> costs ${pr} gold and you have ${side.gold}. Upgrade or sell something, or start the round to earn more.`
        : `Placing <b>${esc(d.name)}</b> (${d.w}×${d.h}, ${Game.cost(side, d)} gold): tap a gold-edged tile. Each copy you own adds 25% to the price. Hatched tiles open 2 per round.`));
    }
    else s.appendChild(el('span', 'mute', 'Tap a building above to place it, or one in your base to upgrade or sell it.'));
  }
  const shortName = n => { const w = n.split(' ')[0]; return w.length > 7 ? w.slice(0, 6) + '.' : w; };
  function renderGrid(host, side, live) {
    host.innerHTML = '';
    const def = live && selCard ? Game.DEF[selCard] : null;
    for (let y = 0; y < CFG.gridH; y++) for (let x = 0; x < CFG.gridW; x++) {
      const k = x + ',' + y, uid = side.cells[k], b = uid && Game.byUid(side, uid);
      const c = el(live ? 'button' : 'div', 'cell');
      if (!side.unlocked[k]) { c.classList.add('lock'); if (live) c.setAttribute('aria-label', 'Locked tile'); }
      if (b) {
        c.style.background = FCOL[b.def.faction]; c.style.borderColor = 'transparent'; c.style.borderRadius = '0';
        const edge = (ox, oy) => side.cells[(x + ox) + ',' + (y + oy)] === uid ? '0 0 0 0 transparent' : `inset ${-ox * 3}px ${-oy * 3}px 0 0 #0E0D11`;
        c.style.boxShadow = [edge(1, 0), edge(-1, 0), edge(0, 1), edge(0, -1)].join(',');
        if (b.x === x && b.y === y) c.innerHTML = `<b>${esc(shortName(b.def.name))}</b><br><span style="border-bottom:2px solid ${ECOL[b.def.element]}">${b.def.element}</span><br>L${b.level}`;
        if (live && uid === selUid) c.classList.add('sel');
        if (live) c.setAttribute('aria-label', b.def.name + ', ' + b.def.element + ', level ' + b.level);
      } else if (def && Game.canPlace(side, def, x, y) && side.gold >= Game.cost(side, def)) c.classList.add('ok');
      if (live) c.onclick = () => cellTap(x, y, b);
      host.appendChild(c);
    }
  }
  function cellTap(x, y, b) {
    const side = st.sides[0]; hint = '';
    if (b) { if (selCard) hint = 'That tile is taken, so ' + b.def.name + ' is selected instead.'; selUid = b.uid; selCard = null; return renderBuild(); }
    if (!selCard) { hint = 'Pick a building from the build menu first.'; return renderBuild(); }
    const def = Game.DEF[selCard];
    if (side.gold < Game.cost(side, def)) { hint = 'Not enough gold for ' + def.name + '.'; return renderBuild(); }
    let done = false;
    for (let dy = 0; dy < def.h && !done; dy++) for (let dx = 0; dx < def.w && !done; dx++) if (Game.canPlace(side, def, x - dx, y - dy)) done = !!Game.place(st, 0, selCard, x - dx, y - dy);
    if (!done) hint = def.name + ' (' + def.w + '×' + def.h + ') does not fit there.';
    else if (lonelyAura(side, side.placed[side.placed.length - 1])) hint = def.name + ' touches no spawner, so its effect and support do nothing yet. Place a spawner next to it.';
    renderBuild();
  }
  const lonelyAura = (side, b) => b && b.def.kind === 'aura' && !Game.neighbors(side, b).some(n => n.def.kind === 'spawner');
  const pct = m => Math.round((m - 1) * 100) + '%';
  const supportLine = L => `Support: every spawner it touches deals ${pct(Game.supportMult(L))} more damage` + (L === 1 ? `, and ${Math.round(CFG.supportStep * 100)}% more for each level of this building.` : ` at this level.`);
  function renderInfo() {
    const side = st.sides[0], box = $('info'); box.innerHTML = '';
    const b = selUid && Game.byUid(side, selUid), def = b ? b.def : (selCard ? Game.DEF[selCard] : null);
    if (!def) { box.innerHTML = '<span class="mute">Details of the building you select appear here.</span>'; return; }
    let h = `<b class="cap" style="font-size:16px">${esc(def.name)}${b ? ' · level ' + b.level : ''}</b><div class="stat">${meta(def)} · ${b ? 'paid ' + b.spent : Game.cost(side, def)} gold</div>`;
    if (def.unit) {
      const spec = b ? Game.effectiveSpec(side, b) : def.unit;
      const again = b ? Game.retriggered(side).filter(x => x === b).length : 0;
      h += `<div>${unitLine(spec, spec.n)}${again ? ', <span class="goldt">' + (again + 1) + ' times each round (Moonwell)</span>' : ''}</div><div class="stat">${statLine(spec)}</div><div class="stat">${counterHint(spec)}</div>`;
      if (b) { const tw = traitWords(spec.traits); if (tw.length) h += `<div class="stat">Abilities now: ${tw.join(', ')}</div>`; }
      if (b && spec.sup && spec.sup.length) h += `<div class="stat">Supports: ${spec.sup.map(([id, m]) => pct(m) + ' from ' + esc(Game.byUid(side, id).def.name)).join(', ')}` + (spec.sup.length > 1 ? `, so ${pct(spec.sup.reduce((a, x) => a * x[1], 1))} more damage in all` : '') + '.</div>';
    }
    h += `<div>${esc(def.text)}</div>`;
    if (def.kind === 'aura') h += `<div>${supportLine(b ? b.level : 1)}</div>` + (lonelyAura(side, b) ? '<div class="mute">Touching no spawner, so it does nothing yet.</div>' : '');
    if (b) {
      const ps = Game.neighbors(side, b).filter(n => Game.partner(n, b) && (!(def.adj && def.adj.to === 'neighbor') || n.def.unit));
      h += `<div class="${ps.length ? 'goldt' : 'mute'}">Partner effect: ${esc(def.adjText)} ${ps.length ? '(Active: touching ' + ps.map(n => esc(n.def.name)).join(', ') + '.)' : '(No partner touching.)'}</div>`;
      if (def.unit) { const nx = Game.effectiveSpec(side, b, b.level + 1), spec0n = Game.effectiveSpec(side, b).n; h += `<div class="stat">Level ${b.level + 1}: health ${Math.round(nx.hp)}, damage ${r1(nx.dmg)} per unit${nx.n > spec0n ? ', and ' + nx.n + ' units per spawn' : ''}. Every third level adds a unit. No level cap; each level costs more.</div>`; }
      else if (def.kind === 'economy') h += `<div class="stat">Earned ${b.gold} gold so far. Level ${b.level + 1}: pays ${50 * b.level + 100}% of its base gold.</div>`;
      else h += `<div class="stat">Level ${b.level + 1}: touching spawners deal ${pct(Game.supportMult(b.level + 1))} more damage and have ${10 * b.level}% more health.</div>`;
    } else h += `<div class="mute">Partner effect: ${esc(def.adjText)}</div>`;
    box.innerHTML = h;
  }
  function bonusLines(side) {
    const out = [];
    Object.keys(side.counts).sort((a, b) => side.counts[b] - side.counts[a]).forEach(tag => {
      const c = side.counts[tag], lv = side.levels[tag], i = BONUS_INFO[tag];
      let t = `<b>${tag} ${c}</b> `;
      if (lv === 0) t += `<span class="mute">${i[0]} needs 2 different ${tag} buildings: ${i[1]}.</span>`;
      else t += `<span class="goldt">${i[0]}</span>: ${i[1]} (${lv >= 4 ? 'your whole army' : 'units and buildings of ' + tag + ' only'}).` + (lv >= 6 ? ` <span class="goldt">${i[2]}.</span>` : '');
      out.push(t);
    });
    return out;
  }
  function renderBonus() { const l = bonusLines(st.sides[0]); $('bonus').innerHTML = l.length ? l.map(t => '<div>' + t + '</div>').join('') : '<div class="mute">None yet. Bonuses count different buildings placed in your base.</div>'; }
  function renderSeen() {
    const log = st.sides[1].spawnLog || {}, alive = {};
    st.units.forEach(u => { if (u.side === 1) { (alive[u.name] = alive[u.name] || { n: 0, kind: u.kind, dt: u.dt, at: u.at }).n++; } });
    const names = [...new Set(Object.keys(log).concat(Object.keys(alive)))];
    $('seen').innerHTML = names.length ? names.map(k => {
      const i = log[k] || alive[k];
      return `<div><b>${esc(k)}</b>: ${i.kind}. ${log[k] ? log[k].n + ' arrived last round' : 'None arrived last round'}, ${alive[k] ? alive[k].n : 0} on the lane now.<br><span class="mute">${counterHint(i)}</span></div>`;
    }).join('') : '<div class="mute">Nothing yet.</div>';
  }
  function renderUnit() {
    const box = $('unitInfo'); if (!selUnit) { box.hidden = true; return; }
    const u = st.units.find(x => x.id === selUnit); box.hidden = false; box.innerHTML = '';
    const txt = el('div'); txt.style.flex = '1';
    if (!u) txt.innerHTML = '<span class="mute">That unit has died.</span>';
    else {
      const src = u.side === 0 && u.src ? Game.byUid(st.sides[0], u.src) : null, tw = traitWords(u.traits);
      txt.innerHTML = `<b>${esc(u.name)}</b> <span class="${u.side === 0 ? 'goldt' : 'mute'}">(${u.side === 0 ? 'yours' : 'enemy'})</span>: ${u.kind}, ${u.dt} damage, ${u.at} armor<br>` +
        `Health ${Math.max(0, Math.min(Math.round(u.maxHp), Math.ceil(u.hp)))} of ${Math.round(u.maxHp)}${u.shield > 0 ? ', shield ' + Math.ceil(u.shield) : ''}. Damage ${r1(u.dmg * (1 + u.growth))} every ${u.ivl}s, range ${u.rng}, speed ${r1(u.spd)}.` +
        `<br><span class="mute">${counterHint(u)}</span>` +
        (tw.length ? `<br><span class="mute">Abilities: ${tw.join(', ')}</span>` : '') + (src ? `<br><span class="mute">From ${esc(src.def.name)} (level ${src.level})</span>` : '');
    }
    const x = el('button', 'btn x', 'Close'); x.onclick = () => { selUnit = null; renderUnit(); };
    box.appendChild(txt); box.appendChild(x);
  }

  // ---------- drawing ----------
  const TREES = [[0.08, 0.2], [0.2, 0.12], [0.3, 0.42], [0.1, 0.55], [0.42, 0.16], [0.62, 0.82], [0.78, 0.6], [0.92, 0.42], [0.86, 0.86], [0.5, 0.9], [0.95, 0.7], [0.36, 0.7]];
  function draw() {
    const cv = $('lane'), w = cv.clientWidth, dpr = Math.min(2, window.devicePixelRatio || 1);
    const H = +cv.dataset.h || 150;
    if (cv.width !== Math.round(w * dpr) || cv.height !== Math.round(H * dpr)) { cv.width = Math.round(w * dpr); cv.height = Math.round(H * dpr); cv.style.height = H + 'px'; }
    const g = cv.getContext('2d'); g.setTransform(dpr, 0, 0, dpr, 0, 0);
    g.fillStyle = '#1C211B'; g.fillRect(0, 0, w, H);
    // wider screens draw the lane, its units and the towers larger (phone size is the 1x base)
    const k = Math.max(1, Math.min(1.6, Math.hypot(w * 0.74, H * 0.64) / 370, H / 190));
    kTap = k;
    const A = [w * 0.13, Math.min(H * 0.88, H - 44 * k - 6)], B = [w * 0.87, Math.max(78 * k, H * 0.24)];
    const dx = B[0] - A[0], dy = B[1] - A[1], len = Math.hypot(dx, dy), nx = -dy / len, ny = dx / len;
    const LW = 36 * k / CFG.laneHalf, P = (pos, lat) => [A[0] + dx * pos / 100 + nx * (lat || 0) * LW, A[1] + dy * pos / 100 + ny * (lat || 0) * LW];
    TREES.forEach(t => { const x = t[0] * w, y = t[1] * H; g.fillStyle = '#1B3524'; g.beginPath(); g.arc(x, y, 9, 0, 7); g.fill(); g.fillStyle = '#27492F'; g.beginPath(); g.arc(x - 2, y - 3, 5, 0, 7); g.fill(); });
    g.fillStyle = '#3D372B'; g.strokeStyle = '#5A5140'; g.lineWidth = 2; g.beginPath();
    g.moveTo(A[0] + nx * 42 * k, A[1] + ny * 42 * k); g.lineTo(B[0] + nx * 40 * k, B[1] + ny * 40 * k); g.lineTo(B[0] - nx * 40 * k, B[1] - ny * 40 * k); g.lineTo(A[0] - nx * 42 * k, A[1] - ny * 42 * k); g.closePath(); g.fill(); g.stroke();
    const tower = (p0, col) => {
      g.save(); g.translate(p0[0], p0[1]); g.scale(k, k); const p = [0, 0];
      g.fillStyle = 'rgba(0,0,0,.4)'; g.beginPath(); g.ellipse(p[0], p[1] + 3, 22, 7, 0, 0, 7); g.fill();
      g.fillStyle = '#6A6672'; g.strokeStyle = '#2A2830'; g.lineWidth = 2; g.beginPath(); g.moveTo(p[0] - 14, p[1]); g.lineTo(p[0] - 11, p[1] - 46); g.lineTo(p[0] + 11, p[1] - 46); g.lineTo(p[0] + 14, p[1]); g.closePath(); g.fill(); g.stroke();
      g.fillStyle = '#7C7886'; g.fillRect(p[0] - 15, p[1] - 54, 30, 9); g.strokeRect(p[0] - 15, p[1] - 54, 30, 9);
      g.strokeStyle = '#CFC8B6'; g.beginPath(); g.moveTo(p[0], p[1] - 54); g.lineTo(p[0], p[1] - 72); g.stroke();
      g.fillStyle = col; g.beginPath(); g.moveTo(p[0], p[1] - 72); g.lineTo(p[0] + 13, p[1] - 67); g.lineTo(p[0], p[1] - 62); g.closePath(); g.fill();
      g.restore();
    };
    tower(B, '#D9552E');
    drawn = [];
    if (!st) { tower(A, '#4F7FE0'); return; }
    const order = st.units.map(u => ({ u, p: P(u.pos, u.lat) })).sort((a, b) => a.p[1] - b.p[1]);
    const bars = st.units.length <= 140;
    for (const o of order) {
      const u = o.u, p = o.p, r = Math.max(3.8 * k, u.rad * LW), lift = (u.flying ? 16 : 0) * k;
      if (u.flying) { g.fillStyle = 'rgba(0,0,0,.35)'; g.beginPath(); g.ellipse(p[0], p[1] + 2, r, r / 2.5, 0, 0, 7); g.fill(); }
      const x = p[0], y = p[1] - lift; drawn.push({ id: u.id, x, y });
      g.globalAlpha = u.cloaked ? 0.4 : 1;
      g.fillStyle = u.hit > 0 ? '#FFFFFF' : (u.frozenT > 0 ? '#9FD8F5' : (FCOL[u.sf] || '#8E8798'));
      g.strokeStyle = u.side === 0 ? '#9DBBF5' : '#F5A48A'; g.lineWidth = 2; g.beginPath();
      if (u.side === 0) g.arc(x, y, r, 0, 7); else { g.moveTo(x, y - r - 2); g.lineTo(x + r + 1, y + r); g.lineTo(x - r - 1, y + r); g.closePath(); }
      g.fill(); g.stroke();
      if (u.shield > 0) { g.strokeStyle = '#C9C2B0'; g.lineWidth = 1; g.beginPath(); g.arc(x, y, r + 3, 0, 7); g.stroke(); }
      if (u.invT > 0) { g.strokeStyle = '#F2E3A0'; g.lineWidth = 2; g.beginPath(); g.arc(x, y, r + 4, 0, 7); g.stroke(); }
      g.globalAlpha = 1;
      if (u.id === selUnit) { g.strokeStyle = '#D9A441'; g.lineWidth = 2; g.beginPath(); g.arc(x, y, r + 7, 0, 7); g.stroke(); }
      if (bars && u.hp < u.maxHp) { g.fillStyle = '#000'; g.fillRect(x - 7, y - r - 7, 14, 3); g.fillStyle = u.side === 0 ? '#6FD08C' : '#E8B84A'; g.fillRect(x - 7, y - r - 7, 14 * Math.max(0, u.hp / u.maxHp), 3); }
    }
    tower(A, '#4F7FE0');
    for (const f of st.fx) {
      g.globalAlpha = Math.min(1, f.t * 6);
      if (f.k === 'shot') { const a = P(f.a.pos, f.a.lat), b = P(f.b.pos, f.b.lat); g.strokeStyle = f.s === 0 ? '#BFD0F5' : '#F5B9A4'; g.lineWidth = 1; g.beginPath(); g.moveTo(a[0], a[1] - (f.fly ? 16 * k : 3)); g.lineTo(b[0], b[1] - 3); g.stroke(); }
      else if (f.k === 'tshot') { const a = f.s === 0 ? A : B, b = P(f.b.pos, f.b.lat); g.strokeStyle = '#F2C76B'; g.lineWidth = 2; g.beginPath(); g.moveTo(a[0], a[1] - 46 * k); g.lineTo(b[0], b[1] - (f.fly ? 16 * k : 0)); g.stroke(); }
      else if (f.k === 'zap') { const a = P(f.a.pos, f.a.lat), b = P(f.b.pos, f.b.lat); g.strokeStyle = '#BFE3FF'; g.lineWidth = 2; g.beginPath(); g.moveTo(a[0], a[1]); g.lineTo((a[0] + b[0]) / 2 + 5, (a[1] + b[1]) / 2 - 7); g.lineTo(b[0], b[1]); g.stroke(); }
      else if (f.k === 'burst') { const p = P(f.pos, f.lat); g.strokeStyle = f.c; g.lineWidth = 2; g.beginPath(); g.arc(p[0], p[1], 6 + (0.4 - f.t) * 40, 0, 7); g.stroke(); }
      else if (f.k === 'bolt') { const p = P(f.pos, f.lat); g.strokeStyle = '#BFE3FF'; g.lineWidth = 3; g.beginPath(); g.moveTo(p[0] - 8, 0); g.lineTo(p[0] + 4, p[1] / 2); g.lineTo(p[0], p[1]); g.stroke(); }
      g.globalAlpha = 1;
    }
    const banner = st.phase === 'over' ? (st.winner === 0 ? 'Enemy tower destroyed' : 'Your tower destroyed') : (st.phase === 'build' && st.units.length ? 'Units frozen' : '');
    if (banner) { g.font = '12px system-ui,sans-serif'; const bw = g.measureText(banner).width + 24; g.fillStyle = 'rgba(20,18,26,.85)'; g.fillRect(w / 2 - bw / 2, 6, bw, 22); g.fillStyle = st.phase === 'over' ? '#D9A441' : '#A9A294'; g.textAlign = 'center'; g.fillText(banner, w / 2, 21); }
  }
  $('lane').addEventListener('click', ev => {
    if (!st) return;
    const r = $('lane').getBoundingClientRect(), x = ev.clientX - r.left, y = ev.clientY - r.top;
    const near = drawn.map(d => ({ id: d.id, q: (d.x - x) * (d.x - x) + (d.y - y) * (d.y - y) })).filter(d => d.q < 576 * kTap * kTap).sort((a, b) => a.q - b.q);
    // tapping the same spot again steps through the units stacked there
    const i = near.findIndex(d => d.id === selUnit);
    selUnit = near.length ? near[(i + 1) % near.length].id : null; renderUnit();
  });

  // ---------- loop ----------
  let last = 0, acc = 0;
  function frame(ts) {
    const dt = Math.min(0.1, (ts - last) / 1000 || 0); last = ts;
    if (st && !$('screenBattle').hidden) {
      if (st.phase === 'combat') {
        acc += dt * (fast ? 4 : 1);
        let n = 0; while (acc >= CFG.dt && n < 40 && st.phase === 'combat') { Game.tick(st, CFG.dt); acc -= CFG.dt; n++; }
        if (n >= 40) acc = 0;
        renderHud();
        if (selUnit && ++tickN % 12 === 0) renderUnit();
      }
      if (st.phase !== lastPhase) {
        lastPhase = st.phase;
        if (st.phase === 'over') { overAt = ts; renderHud(); }
        else { if (st.phase === 'build' || (selUnit && !st.units.some(u => u.id === selUnit))) selUnit = null; renderAll(); renderUnit(); window.scrollTo(0, 0); }
      }
      draw();
      if (st.phase === 'over' && !reported && ts - overAt > 1800) { reported = true; report(); }
    }
    requestAnimationFrame(frame);
  }

  // ---------- end-of-battle report ----------
  function report() {
    const p = st.sides[0], e = st.sides[1], won = st.winner === 0, box = $('report'); box.innerHTML = '';
    const fmt = n => Math.round(n).toLocaleString();
    const typeTable = (title, obj) => `<div class="panel"><b>${title}</b><table><tr><th>Type</th><th class="n">Damage</th></tr>` + TYPES.map(t => `<tr><td>${t === 'Other' ? 'Other (tower shots, burns, reflected)' : t}</td><td class="n">${fmt(obj[t])}</td></tr>`).join('') + '</table></div>';
    box.appendChild(el('div', 'panel', `<h2 class="${won ? 'goldt' : ''}" style="font-size:24px">${won ? 'Victory' : 'Defeat'}</h2><div>The battle ended in round ${st.round}. Your tower: ${fmt(p.towerHp)} of ${p.towerMaxHp}. Enemy tower: ${fmt(e.towerHp)} of ${e.towerMaxHp}.</div>`));
    box.appendChild(el('div', '', typeTable('Damage your army dealt, by type', p.dealt)));
    box.appendChild(el('div', '', typeTable('Damage your army took, by type', p.taken)));
    const credit = (side, b) => b.def.kind === 'economy' ? ' <span class="mute">earned ' + b.gold + ' gold</span>' : b.def.kind === 'aura' ? ' <span class="mute">its support added about ' + fmt(b.supDone) + ' damage to touching spawners</span>' : '';
    const rows = p.placed.slice().sort((a, b) => b.dmgDone - a.dmgDone).map(b => `<tr><td>${esc(b.def.name)} (level ${b.level})${credit(p, b)}</td><td class="n">${fmt(b.dmgDone)}</td><td class="n">${b.kills}</td></tr>`).join('');
    box.appendChild(el('div', 'panel', `<b>Your buildings</b><table><tr><th>Building</th><th class="n">Damage</th><th class="n">Kills</th></tr>${rows || '<tr><td colspan="3" class="mute">None placed.</td></tr>'}</table><div class="mute" style="font-size:12px">Buildings sold before the end are not listed.</div>`));
    const reveal = el('div', 'panel', `<b>Enemy base revealed</b><div class="mute" style="font-size:12px;margin-bottom:6px">Gold mine level ${e.mine}, tower level ${e.towerLvl}. Its pool: ${e.loadout.map(d => esc(d.name)).join(', ')}.</div>`);
    const gridHost = el('div'); gridHost.id = 'foeGrid'; renderGrid(gridHost, e, false); reveal.appendChild(gridHost);
    const erows = e.placed.slice().sort((a, b) => b.dmgDone - a.dmgDone).map(b => `<tr><td>${esc(b.def.name)} (level ${b.level})${credit(e, b)}</td><td class="n">${fmt(b.dmgDone)}</td><td class="n">${b.kills}</td></tr>`).join('');
    reveal.appendChild(el('div', '', `<table style="margin-top:8px"><tr><th>Enemy building</th><th class="n">Damage</th><th class="n">Kills</th></tr>${erows}</table>`));
    const eb = bonusLines(e); reveal.appendChild(el('div', '', '<div style="margin-top:8px"><b>Enemy bonuses</b></div>' + (eb.length ? eb.map(t => '<div style="font-size:12px">' + t + '</div>').join('') : '<div class="mute">None.</div>')));
    box.appendChild(reveal);
    const act = el('div', ''); act.style.cssText = 'display:flex;gap:10px;flex-wrap:wrap';
    if (runEnd) {
      const go = el('button', 'btn gold', 'Continue'); go.id = 'btnContinue';
      go.onclick = () => { const f = runEnd; runEnd = null; st = null; f(won); };
      act.appendChild(go); box.appendChild(act); show('screenReport'); return;
    }
    const again = el('button', 'btn gold', 'Rematch this enemy'); again.onclick = () => startBattle();
    const fresh = el('button', 'btn', 'New enemy and loadout'); fresh.onclick = () => { scout(); renderLoadout(); show('screenLoadout'); };
    act.appendChild(again); act.appendChild(fresh); box.appendChild(act);
    show('screenReport');
  }

  // ---------- wiring ----------
  $('btnStart').onclick = () => runCtx ? runCtx.onPick(picked.slice()) : startBattle();
  $('btnMine').onclick = () => { Game.upgradeMine(st, 0); renderBuild(); };
  $('btnTower').onclick = () => { Game.upgradeTower(st, 0); renderAll(); };
  $('btnFast').onclick = () => { fast = !fast; $('btnFast').textContent = 'Fast-forward: ' + (fast ? 'on' : 'off'); $('btnFast').setAttribute('aria-pressed', String(fast)); };
  $('btnRound').onclick = () => { selUid = null; selCard = null; hint = ''; Game.startRound(st); acc = 0; };
  let leaveArmed = 0;
  const leave = ev => {
    const b = ev.currentTarget, now = Date.now();
    if (now - leaveArmed < 3000) {
      leaveArmed = 0; st = null; ['btnLeave', 'btnLeave2'].forEach(i => { $(i).textContent = 'Leave'; });
      if (runCtx) { runEnd = null; runCtx.onLeave(); } else { renderLoadout(); show('screenLoadout'); }
    }
    else { leaveArmed = now; b.textContent = runCtx ? 'Tap again: counts as a loss' : 'Tap again to leave'; setTimeout(() => { if (leaveArmed === now) { leaveArmed = 0; b.textContent = 'Leave'; } }, 3000); }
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
    stop() { st = null; runCtx = null; runEnd = null; },
    card(b, extra) { return cardBody(el('div', 'card'), b, extra); },
    FCOL, ECOL, esc,
  };
})();
