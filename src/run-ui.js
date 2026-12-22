// Tug of War run demo: run screens (title, starting shop, map, rewards, shop, events, upgrade node, run end).
// The rules live in run.js (global Run); the battle and its loadout live in ui.js (window.__battle).
(function () {
  const $ = id => document.getElementById(id);
  const B = window.__battle, esc = B.esc, FCOL = B.FCOL, ECOL = B.ECOL;
  const { FACTIONS, ELEMENTS } = DATA;
  const SAVE = 'tugofwar.run.v1', LAST = 'tugofwar.loadout.v1', MAX_LIVES = Run.RUN_CFG.lives, NAMES = Run.NAMES || {};
  let run = null, selNode = null, logMark = 0, armed = '', armedAt = 0;
  let pick = { key: null, axis: null, tag: null }; // tag-change event choice in progress

  // ---------- saving ----------
  function save() { if (room) return; try { if (run) localStorage.setItem(SAVE, JSON.stringify(run)); } catch (e) { /* storage full or blocked: the run still plays */ } }
  function loadSaved() {
    try {
      // Pathfinder's Chalk was replaced by Skyhook Charm, and Ferryman's Coin by Mixed Ranks Pennant, so a saved run that held or was offered one gets its replacement
      const r = JSON.parse((localStorage.getItem(SAVE) || 'null').replace(/"r_chalk"/g, '"r_skyhook"').replace(/"r_ferryman"/g, '"r_pennant"'));
      if (r && Array.isArray(r.relics)) r.relics = r.relics.filter((id, i, a) => a.indexOf(id) === i);
      if (!r || !r.phase || !r.map) return null;
      Run.upgradeSave(r); // a run saved during the old starting draft opens the starting shop
      return r;
    } catch (e) { return null; }
  }
  function clearSave() { if (room) return; try { localStorage.removeItem(SAVE); } catch (e) { /* ignore */ } }
  // The remembered loadout stores pool keys, which survive an upgrade or a retag (definition ids change).
  // It also stores the pool it was picked from, so buildings that joined the pool since then can fill free slots.
  const lastLoadout = () => { try { return JSON.parse(localStorage.getItem(LAST) || 'null'); } catch (e) { return null; } };
  function presetIds(keyOf) {
    const idOfKey = {}; for (const id in keyOf) idOfKey[keyOf[id]] = id;
    const saved = lastLoadout(), same = saved && !Array.isArray(saved) && saved.seed === run.seed;
    const out = same ? (saved.keys || []).map(k => idOfKey[k]).filter(Boolean) : [];
    const known = same ? saved.pool || [] : [];
    for (const k in idOfKey) if (out.length < 6 && !known.includes(k) && !out.includes(idOfKey[k])) out.push(idOfKey[k]);
    return out;
  }

  // ---------- small helpers ----------
  const el = (tag, cls, html) => { const e = document.createElement(tag); if (cls) e.className = cls; if (html != null) e.innerHTML = html; return e; };
  const btn = (label, cls, fn, id) => { const b = el('button', 'btn' + (cls ? ' ' + cls : ''), label); if (id) b.id = id; b.onclick = fn; return b; };
  const dot = c => `<span class="dot" style="background:${c}"></span>`;
  const tagList = (list, col) => (list || []).map(t => dot(col[t] || '#888') + esc(t)).join(', ');
  // a button that needs a second tap within 3 seconds (selling, starting over)
  function twoTap(b, id, label, again, fn) {
    b.onclick = () => {
      const now = Date.now();
      if (armed === id && now - armedAt < 6000) { armed = ''; fn(); return; }
      armed = id; armedAt = now; b.textContent = again;
      setTimeout(() => { if (armed === id && armedAt === now) { armed = ''; b.textContent = label; } }, 6000);
    };
    return b;
  }
  function showScreen(id) { document.querySelectorAll('#app > section').forEach(s => { s.hidden = s.id !== id; }); window.scrollTo(0, 0); }
  function setBar(items, note) {
    const bar = $('runBarIn'); bar.innerHTML = '';
    if (note) bar.appendChild(el('div', 'note', note));
    items.forEach(b => bar.appendChild(b));
    $('runBar').hidden = !items.length && !note;
  }
  const entry = key => run.pool.find(p => p.key === key);
  const defOf = p => Run.defFor(p);
  // a head start (Evan, 2026-12-19, "Head start"): the building arrives this many levels higher in every battle
  const upName = p => p && p.head ? ' <span class="chip goldt">Head start +' + p.head + '</span>' : '';

  // ---------- icons (simple shapes; the final art style is undecided) ----------
  const svg = (inner, vb) => `<svg viewBox="${vb || '0 0 32 32'}" aria-hidden="true">${inner}</svg>`;
  const ICON = {
    battle: svg('<g stroke="currentColor" stroke-width="3" stroke-linecap="round" fill="none"><path d="M6 6 L22 22M26 6 L10 22"/><path d="M18 26 L26 18M6 18 L14 26"/></g>'),
    elite: svg('<path d="M16 4c-6.6 0-11 4.4-11 10 0 3.6 1.8 6 4 7.4V26h14v-4.6c2.2-1.4 4-3.8 4-7.4 0-5.6-4.4-10-11-10z" fill="currentColor"/><circle cx="11.5" cy="14" r="2.8" fill="#14121A"/><circle cx="20.5" cy="14" r="2.8" fill="#14121A"/><path d="M13 22v4M16 22v4M19 22v4" stroke="#14121A" stroke-width="1.6"/>'),
    boss: svg('<path d="M4 24 L6 9 L12 16 L16 6 L20 16 L26 9 L28 24Z" fill="currentColor"/><rect x="4" y="25" width="24" height="3" fill="currentColor"/>'),
    // the mid-run boss's keep and the camp before the boss (Evan, 2026-12-19: "Both")
    midboss: svg('<path d="M6 27V10h3.4v3.2h3.2V10h6.8v3.2h3.2V10H26v17z" fill="currentColor"/><path d="M13.6 27v-6.4a2.4 2.4 0 0 1 4.8 0V27z" fill="#14121A"/>'),
    camp: svg('<path d="M2.5 26 L13 7 L23.5 26Z" fill="currentColor"/><path d="M13 26 L13 15.5 L18 26Z" fill="#14121A"/><path d="M26.2 26.5c-2.3 0-3.6-1.4-3.6-3.2 0-2.2 2.2-3 2.6-5.4 2 1.3 4.3 3.2 4.3 5.4 0 1.8-1.3 3.2-3.3 3.2z" fill="#F28A3C"/>'),
    shop: svg('<path d="M12 6h8l-2 4c5 2 8 6 8 11 0 4-3 6-10 6S6 25 6 21c0-5 3-9 8-11z" fill="currentColor"/><text x="16" y="23" text-anchor="middle" font-size="9" font-weight="700" fill="#14121A" font-family="Georgia,serif">C</text>'),
    echo: svg('<g fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round"><circle cx="16" cy="16" r="3" fill="currentColor" stroke="none"/><path d="M10.5 10.5a7.8 7.8 0 0 0 0 11M21.5 10.5a7.8 7.8 0 0 1 0 11"/><path d="M6.3 6.3a13.7 13.7 0 0 0 0 19.4M25.7 6.3a13.7 13.7 0 0 1 0 19.4" opacity=".55"/></g>'),
    event: svg('<text x="16" y="25" text-anchor="middle" font-size="24" font-weight="700" fill="currentColor" font-family="Georgia,serif">?</text>'),
    upgrade: svg('<path d="M5 14h18c0 3-2 5-5 5h-1v3h4v4H11v-4h4v-3H9c-2 0-4-2-4-5z" fill="currentColor"/><path d="M21 4l6 6-3 3-6-6z" fill="currentColor"/><path d="M20 9l-7 7" stroke="currentColor" stroke-width="2.4"/>'),
    heart: '<svg class="ico heart" viewBox="0 0 20 20" aria-hidden="true"><path d="M10 17.5S2 12.6 2 7.3A4 4 0 0 1 10 5.4a4 4 0 0 1 8 1.9c0 5.3-8 10.2-8 10.2z" fill="#C8443A" stroke="#F3A79C" stroke-width="1"/></svg>',
    crown: '<svg class="ico" viewBox="0 0 20 20" aria-hidden="true"><circle cx="10" cy="10" r="8" fill="#D9A441" stroke="#F0CF85"/><path d="M5.5 13 L6.3 7.5 L8.5 10 L10 6.5 L11.5 10 L13.7 7.5 L14.5 13Z" fill="#6B4A12"/></svg>',
    relic: '<svg class="ico" viewBox="0 0 20 20" aria-hidden="true"><path d="M10 2 L17 8 L10 18 L3 8Z" fill="#7E5BC2" stroke="#D9C8FF"/><path d="M3 8h14M10 2 7 8l3 10 3-10z" stroke="#D9C8FF" stroke-width=".8" fill="none"/></svg>',
    pool: '<svg class="ico" viewBox="0 0 20 20" aria-hidden="true"><rect x="6" y="2" width="11" height="14" rx="2" fill="#3A3440" stroke="#A9A294"/><rect x="3" y="4.5" width="11" height="14" rx="2" fill="#26232C" stroke="#D9A441"/></svg>',
  };
  // rule relics (owner's decision after the ninth playtest): each has its own mark, so it reads apart from the tag relics' gem
  const RULE_ICON = {
    r_lattice: '<path d="M10 2 18 10 10 18 2 10Z" fill="#2F5E7A" stroke="#BFE3F5"/><path d="M10 4v12M4 10h12M6 6l8 8M14 6l-8 8" stroke="#BFE3F5" stroke-width=".9"/>',
    r_kinship: '<circle cx="7" cy="10" r="5" fill="none" stroke="#E0B85A" stroke-width="2"/><circle cx="13" cy="10" r="5" fill="none" stroke="#F3D98E" stroke-width="2"/>',
    r_pennant: '<path d="M4 2v16" stroke="#C9B58A" stroke-width="1.8"/><path d="M5 3l12 3.5L5 10z" fill="#3E6FB0" stroke="#F0E3C0" stroke-width=".8"/><path d="M5 5.3l7.6 1.2L5 7.7z" fill="#C8463A"/><path d="M5 6.5l3.8 0 -3.8 1.2z" fill="#E8C14A"/>',
    r_skyhook: '<path d="M10 2v7" stroke="#C9D3DC" stroke-width="1.8"/><path d="M10 9c-4 0-5 3-5 5a4 4 0 0 0 8 0" fill="none" stroke="#E8EEF3" stroke-width="2"/><path d="M13 14l2-2.5M13 14l-2.5-1" stroke="#E8EEF3" stroke-width="1.6"/><path d="M3 4l3 1.5L3 7M17 4l-3 1.5L17 7" fill="none" stroke="#8FB8D6" stroke-width="1.3"/>',
    r_lone: '<path d="M6 2v16" stroke="#C9B58A" stroke-width="1.8"/><path d="M7 3h10l-3 3.5 3 3.5H7z" fill="#B23A2E" stroke="#F3A79C" stroke-width=".8"/>',
  };
  window.RelicIcons = RULE_ICON; // the battle screen marks your base with these (Evan: "Markers only", 2026-12-18)
  const relicIcon = id => RULE_ICON[id] ? '<svg class="ico" viewBox="0 0 20 20" aria-hidden="true">' + RULE_ICON[id] + '</svg>' : ICON.relic;
  const relicDef = id => (Run.RELICS || []).find(r => r.id === id) || {};
  const TYPE = { battle: 'Battle', elite: 'Elite battle', midboss: 'Mid-run boss', boss: 'Boss', shop: NAMES.shop || 'Shop', event: 'Event', upgrade: NAMES.upgradeNode || 'Upgrade', camp: NAMES.camp || 'Camp' };
  const TYPE_TEXT = {
    camp: 'The last stop before the boss. Choose one: a life back, a free head start, or a market.',
    shop: 'Buy buildings, relics and tower upgrades with crowns. Sell a building here (the only way to remove one).',
    event: 'Something happens on the road: a chance to change a building\'s faction or element, or to give a building a head start.',
    upgrade: 'One free head start: a building in your deck arrives one level higher in every battle for the rest of the run.',
  };

  // run.js still says "pool" in a few lines it writes into the run (saved runs hold them too); players read "deck" (Evan, 2026-12-22)
  const deckText = t => String(t).replace(/\b([Yy]our) pool\b/g, '$1 deck');

  // ---------- HUD ----------
  function renderHud() {
    if (!run) return;
    let h = '';
    for (let i = 0; i < MAX_LIVES; i++) h += ICON.heart.replace('ico heart', 'ico heart' + (i < run.lives ? '' : ' lost'));
    $('hudLives').innerHTML = h;
    $('hudLives').setAttribute('aria-label', 'Lives: ' + run.lives + ' of ' + MAX_LIVES);
    $('hudCrowns').innerHTML = ICON.crown + '<span>' + run.crowns + '</span>';
    $('hudCrowns').setAttribute('aria-label', 'Crowns: ' + run.crowns);
    $('hudPool').innerHTML = ICON.pool + '<span>' + run.pool.length + '</span><span class="lbl">Deck</span>';
    $('hudPool').setAttribute('aria-label', 'Your deck: ' + run.pool.length + (run.pool.length === 1 ? ' building' : ' buildings') + '. Tap to list it.');
    renderRelicRow();
  }
  // the relics you hold, one icon each under the bar's left end; the name and effect show on hover, focus and tap (cards.js tooltips)
  let relicSig = '';
  function renderRelicRow() {
    const row = $('relicRow'), ids = run ? run.relics : [], sig = ids.join();
    if (sig !== relicSig) {
      relicSig = sig; row.innerHTML = '';
      ids.forEach(id => {
        const t = Run.describeRelic(id), b = el('button', 'relicI', relicIcon(id));
        b.type = 'button'; b.dataset.relic = id; b.dataset.tip = t; b.dataset.tipName = ''; b.setAttribute('aria-label', t); row.appendChild(b);
      });
    }
    const s = $('coopStrip'), st = document.body.style; // in co-op the row sits under the team strip, whose height changes
    if (!s.hidden && s.offsetHeight) st.setProperty('--hudH', 64 + s.offsetHeight + 'px'); else st.removeProperty('--hudH');
    row.hidden = !ids.length || $('runHud').hidden;
    st.setProperty('--relicH', row.hidden ? '0px' : row.offsetHeight + 4 + 'px');
  }
  function hudOn(on) { $('runHud').hidden = !on; document.body.classList.toggle('inrun', on); document.body.classList.toggle('incoop', on && !!room); renderTeam(); renderRelicRow(); }
  function modal(title, nodes) {
    const box = $('runModalBox'); box.innerHTML = '';
    const top = el('div', 'secH', `<span>${title}</span>`); top.style.marginTop = '0';
    top.appendChild(btn('Close', '', () => { $('runModal').hidden = true; }, 'btnModalClose'));
    box.appendChild(top); nodes.forEach(n => box.appendChild(n));
    $('runModal').hidden = false;
  }
  function relicRows() {
    if (!run.relics.length) return [el('div', 'mute', 'No relics yet. Win them from elites and the mid-run boss, or buy them in shops.')];
    return run.relics.map(id => el('div', 'row', relicIcon(id) + `<div class="grow">${esc(Run.describeRelic(id))}</div>`));
  }
  function poolCards() {
    const wrap = Cards.shelf(run.pool.map(p => ({ def: defOf(p), badge: poolBadge(p), detail: () => Cards.sheet(defOf(p), { title: poolTitle(p) }) })),
      { sel: -1, label: 'Your deck' });
    setTimeout(wrap.settle, 0);
    const t = run.tower || {};
    return [el('div', 'mute', 'Your deck carries over between battles. Bring up to 6 to each one. Tap a building for its stats.'), wrap].concat(t.hp || t.dmg ? [el('div', 'stat', towerLine())] : []);
  }
  const tagChanged = p => p && (p.faction !== Game.DEF[p.id].faction || p.element !== Game.DEF[p.id].element);
  const poolTitle = p => (p ? upName(p) : '') + (tagChanged(p) ? ' <span class="chip">Tag changed</span>' : '');
  const poolBadge = p => (p.head ? `<span class="chip">Head start +${p.head}</span>` : '') + (tagChanged(p) ? '<span class="chip">Tag changed</span>' : '');
  function towerLine() {
    const t = run.tower || {};
    return (t.hp || t.dmg) ? `Tower bonus: +${t.hp || 0} HP · +${t.dmg || 0} DMG` : 'Tower bonus: none yet (buy one in a shop).';
  }

  // ---------- cards ----------
  // a card for lists that keep one card per building (upgrades): picture, name, icons, unit and short ability (cards.js)
  function buildingCard(def, p) {
    return el('div', 'card', Cards.compact(def, { title: `${upName(p)}${tagChanged(p) ? ' <span class="chip">Tag changed</span>' : ''}` }));
  }

  // ---------- 3D scenes (screens3d.js); each screen keeps its flat version for devices without 3D ----------
  const s3 = (host, name, data, pick) => { if (window.S3) window.S3.show(host, name, data, pick); };
  const relicTag = id => ((Run.RELICS || []).find(r => r.id === id) || {}).tag;
  const relicName = id => ((Run.RELICS || []).find(r => r.id === id) || {}).name || 'Relic';
  // a tap on a model in the scene brings its card into view and gives it a short glow
  const showCard = node => { if (!node) return; node.scrollIntoView({ behavior: 'smooth', block: 'center' }); node.classList.add('on'); setTimeout(() => node.classList.remove('on'), 1200); };
  const bossFaction = () => { for (const row of run.map.floors) for (const n of row) if (n.type === 'boss' && n.enemy) return n.enemy.factions[0]; return null; };


  // ---------- co-op (coop.js keeps the shared run on the host's page; net.js carries it to the others) ----------
  // room: null in a solo run. The host applies every action to the co-op state and sends each player their view;
  // the others send their actions and draw the views they get. `run` is always this player's own view.
  const NAME = 'tugofwar.name';
  let room = null;
  const myName = () => { const v = (($('coopName') || {}).value || '').trim().slice(0, 16); try { if (v) localStorage.setItem(NAME, v); } catch (e) { /* ignore */ } return v || 'Player'; };
  const savedName = () => { try { return localStorage.getItem(NAME) || ''; } catch (e) { return ''; } };
  const nameList = a => a.length <= 1 ? a.join('') : a.slice(0, -1).join(', ') + ' and ' + a[a.length - 1];
  // every run action goes through here: solo runs call run.js, co-op runs go to the host
  function call(name, ...args) {
    if (!room) return Run[name].apply(null, [run].concat(args));
    if (room.host) { if (Coop.act(room.coop, 0, name, args)) hostChanged(); return false; }
    if (room.pend && Date.now() - room.pend < 2500) return false; // one action at a time, so a double tap can't take two rewards
    room.pend = Date.now(); room.net.send({ t: 'act', name, args, pv: room.pv }); return false;
  }

  // ----- the room screen: host or join, then the player list -----
  function coopScreen(error) {
    hudOn(false); $('runBar').hidden = true; $('runModal').hidden = true;
    showScreen('screenCoop');
    const box = $('coopBox'); box.innerHTML = '';
    box.appendChild(el('h2', '', 'Online Co-op'));
    const players = () => {
      const w = el('div', 'coopPls');
      room.names.forEach((n, i) => w.appendChild(el('div', 'coopPl', `<span class="ring" style="color:${Coop.hex(i)}"></span><b>${esc(n)}</b>${i === room.me ? ' <span class="mute">(you)</span>' : ''}${i === 0 ? ' <span class="mute">host</span>' : ''}<span class="grow"></span><span class="mute">${Coop.colourName(i)}</span>`)));
      for (let i = room.names.length; i < Coop.MAX; i++) w.appendChild(el('div', 'coopPl empty', '<span class="ring"></span><span class="mute">Open seat</span>'));
      return w;
    };
    if (!room) {
      box.appendChild(el('div', 'mute', 'One run together, 2 to 4 players, each on their own device. Everyone builds on their own grid and fights in one wider lane, with a shared map, lives and tower.'));
      box.appendChild(el('label', 'lbl', 'Your name'));
      const nm = el('input'); nm.id = 'coopName'; nm.maxLength = 16; nm.value = savedName(); nm.placeholder = 'Player'; nm.autocomplete = 'nickname'; box.appendChild(nm);
      box.appendChild(btn('Host a room', 'gold', hostRoom, 'btnHost'));
      box.appendChild(el('div', 'or', 'or join a friend\'s room'));
      const cd = el('input'); cd.id = 'coopCode'; cd.maxLength = 4; cd.placeholder = 'Room code'; cd.autocapitalize = 'characters'; cd.autocomplete = 'off'; cd.spellcheck = false;
      cd.oninput = () => { cd.value = CoopNet.cleanCode(cd.value); $('btnJoin').disabled = cd.value.length !== 4; };
      box.appendChild(cd);
      const jb = btn('Join room', '', joinRoom, 'btnJoin'); jb.disabled = true; box.appendChild(jb);
      if (error) box.appendChild(el('div', 'err', esc(error)));
      box.appendChild(padBack(btn('Back', '', toTitle, 'btnCoopBack')));
      return;
    }
    if (room.host) {
      box.appendChild(el('div', 'mute', room.code ? 'Share this room code. Your friends tap Online Co-op, then Join room.' : 'Opening a room…'));
      box.appendChild(el('div', 'code', room.code ? esc(room.code) : '····')).id = 'coopCodeShow';
      box.appendChild(players());
      const go2 = btn(room.names.length < 2 ? 'Waiting for players to join' : `Start the run (${room.names.length} players)`, 'gold', startRoom, 'btnCoopStart');
      go2.disabled = room.names.length < 2; box.appendChild(go2);
      box.appendChild(el('div', 'mute small', 'Keep this page open while you play: your device runs the game for everyone.'));
      box.appendChild(padBack(btn('Close the room', '', () => leaveRoom(), 'btnCoopBack')));
    } else {
      box.appendChild(el('div', 'mute', room.names.length ? `You're in room <b class="goldt">${esc(room.code)}</b>. The host starts the run.` : `Joining room <b class="goldt">${esc(room.code)}</b>…`));
      if (room.names.length) box.appendChild(players());
      box.appendChild(padBack(btn('Leave', '', () => leaveRoom(), 'btnCoopBack')));
    }
  }
  function hostRoom() {
    const name = myName(), r = { host: true, me: 0, names: [name], code: null, coop: null, pv: [], key: '', battleOn: false };
    room = r;
    r.net = CoopNet.host(name, {
      lobby(names, code) { if (room !== r || r.coop) return; r.names = names; r.code = code; coopScreen(); },
      message(p, m) { if (room === r) hostMsg(p, m); },
      gone(p) { if (room !== r || !r.coop) return; Coop.setAway(r.coop, p, true); B.coopAway(p); hostChanged(); },
      error(text) { if (room !== r) return; if (!r.coop) { room = null; try { r.net && r.net.close(); } catch (e) { /* ignore */ } coopScreen(text); } },
    });
    if (room === r) coopScreen();
  }
  function joinRoom() {
    const code = CoopNet.cleanCode($('coopCode').value), name = myName(), r = { host: false, me: null, names: [], code, pv: 0, pend: 0 };
    room = r;
    r.net = CoopNet.join(code, name, {
      lobby(names) { if (room !== r) return; r.names = names; if (!run) coopScreen(); },
      me(p) { if (room === r) r.me = p; },
      message(m) { if (room === r) clientMsg(m); },
      closed(text) { if (room === r) leaveRoom(text); },
      error(text) { if (room !== r) return; if (!run) { room = null; coopScreen(text); } else leaveRoom(text); },
    });
    if (room === r) coopScreen();
  }
  function startRoom() {
    if (!room || !room.host || room.coop || room.names.length < 2) return;
    const names = room.net.start();
    room.coop = Coop.newCoop(Math.floor(Math.random() * 1e9), names); room.names = names;
    room.pv = names.map(() => 0); selNode = null; logMark = 0;
    hostChanged();
  }
  // leaving: the host's leaving closes the room for everyone; anyone else's part plays on by itself
  function leaveRoom(note) {
    const r = room; if (!r) return;
    room = null; run = null;
    try { if (r.net) r.net.close(); } catch (e) { /* ignore */ }
    toTitle();
    if (note) $('titleNote').textContent = note;
  }
  function leaveNodes() {
    const b = btn(room.host ? 'Close the room for everyone' : 'Leave the room', 'gold', () => leaveRoom(), 'btnCoopLeave');
    return [el('div', '', room.host ? 'You\'re the host: the run lives on your device, so leaving ends it for everyone.' : 'The team goes on without you; your part plays on its own. You can\'t rejoin this run.'), b];
  }
  function confirmLeave() { modal('Leave the co-op run?', leaveNodes()); }
  // the bar's menu: Settings, and the way out of the run (a solo run is saved; a co-op run asks first)
  function openMenu() {
    const list = el('div'); list.id = 'menuList';
    if (window.GameAudio && GameAudio.openSettings) list.appendChild(btn('Settings', '', () => { $('runModal').hidden = true; $('hudMenu').focus({ preventScroll: true }); GameAudio.openSettings(); }, 'btnMenuSettings'));
    if (room) leaveNodes().forEach(n => list.appendChild(n));
    else list.appendChild(btn(run.phase === 'over' ? 'Quit to title' : 'Save and quit to title', '', () => { save(); run = null; toTitle(); }, 'btnMenuTitle'));
    modal('Menu', [list]);
    const f = list.querySelector('.btn'); if (f) f.focus({ preventScroll: true });
  }

  // ----- the host: applies actions, keeps everyone's view current, starts each battle -----
  function hostChanged() {
    const c = room.coop, key = c.phase + '/' + c.at + '/' + c.battle;
    if (key !== room.key) { room.key = key; room.pv = room.pv.map(v => v + 1); } // a new step: old taps from the last one no longer count
    if (c.phase === 'battle' && !room.battleOn) startCoopBattle();
    for (let p = 1; p < c.n; p++) if (!c.away[p]) room.net.to(p, { t: 'view', v: Coop.view(c, p), pv: room.pv[p] });
    onView(Coop.view(c, 0));
  }
  function hostMsg(p, m) {
    const c = room.coop; if (!c || !m) return;
    if (m.t === 'act') {
      if (m.pv === room.pv[p] && Coop.act(c, p, String(m.name), m.args)) { room.pv[p]++; hostChanged(); }
      else room.net.to(p, { t: 'view', v: Coop.view(c, p), pv: room.pv[p] }); // refused or out of date: send the current view back
    } else if (m.t === 'bact' || m.t === 'bready') B.coopMsg(p, m);
  }
  function startCoopBattle() {
    const c = room.coop, s = Coop.battleSetup(c); if (!s) return;
    room.battleOn = true;
    // upgraded or retagged buildings have their own definitions: send them, so every page builds the same battle
    const defs = {}, add = id => { if (Game.DEF[id] && !defs[id]) defs[id] = Game.DEF[id]; };
    s.playerIds.forEach(add); (s.opts.coop || []).forEach(x => x.ids.forEach(add));
    const cols = c.names.map((n, i) => Coop.COLOURS[i].hex);
    room.net.all({ t: 'bstart', setup: s, defs, names: c.names, cols, away: c.away });
    $('runModal').hidden = true; $('runBar').hidden = true; hudOn(false);
    const r = room;
    B.coop({ p: 0, host: true, names: c.names, cols, away: c.away, setup: s, defs,
      all: m => { if (room === r) r.net.all(m); },
      onOver(won) { if (room !== r) return; Coop.finishBattle(r.coop, won); r.battleOn = false; hostChanged(); },
      onEnd() { if (room === r) go(); },
      onQuit() { leaveRoom(); } });
  }

  // ----- everyone else: actions go to the host, views and battles come back -----
  function clientMsg(m) {
    if (m.t === 'view') { room.pv = m.pv; room.pend = 0; onView(m.v); return; }
    if (m.t === 'bstart') {
      $('runModal').hidden = true; $('runBar').hidden = true; hudOn(false);
      const r = room;
      B.coop({ p: room.me, host: false, names: m.names, cols: m.cols, away: m.away, setup: m.setup, defs: m.defs,
        send: x => { if (room === r) r.net.send(x); }, onEnd() { if (room === r) go(); }, onQuit() { leaveRoom(); } });
      return;
    }
    if (m.t === 'bstate') B.coopMsg(0, m);
  }
  // a new view: redraw only when this player's own part changed, or on the map and waiting screens, which show the team
  function onView(v) {
    const first = !run, old = room.sig, c = v.coop;
    run = v;
    room.sig = JSON.stringify(Object.assign({}, v, { coop: [c.phase, c.ready[c.me], c.votes[c.me]] }));
    renderTeam();
    if (B.busy()) return; // a battle or its report is up: the next screen comes after Continue
    const onMap = !$('screenMap').hidden && run.phase === 'map';
    if (first || old !== room.sig || room.screen === 'wait' || onMap) { if (onMap && !first) renderMap.keep = true; go(); }
    else renderHud();
  }
  // the team strip under the HUD: each player's colour, name and where they are
  const padBack = b => { b.dataset.pad = 'back'; return b; }; // a controller's B button (gamepad.js)
  window.addEventListener('access-change', () => { if (room && run && run.coop) renderTeam(); }); // Team colours setting
  function renderTeam() {
    const s = $('coopStrip');
    if (!room || !run || !run.coop) { s.hidden = true; return; }
    const c = run.coop, me = c.me;
    const state = i => {
      if (c.away[i]) return 'left';
      if (c.phase === 'prep' || c.phase === 'vote') return c.votes[i] != null ? 'voted' : c.done[i] ? 'on the map' : 'at their stop';
      if (c.phase === 'loadout') return c.ready[i] ? 'ready' : 'picking';
      return c.phase === 'battle' ? 'in battle' : '';
    };
    let line = '';
    if (c.phase === 'prep' || c.phase === 'vote') line = run.phase === 'map' ? (c.votes[me] == null ? 'Vote for the next stop. The team moves when everyone has voted.' : 'Waiting for the others. Most votes wins; a tie goes to ' + esc(c.names[0]) + '\'s vote.') : 'Finish this stop. The team moves on together.';
    else if (c.phase === 'loadout') line = c.ready[me] ? 'Waiting for the others to pick.' : 'Pick your loadout. The battle starts when everyone is ready.';
    s.innerHTML = c.names.map((n, i) => `<span class="p${c.done[i] && !c.away[i] ? ' done' : ''}"><span class="ring" style="color:${Coop.hex(i)}"></span>${esc(n)}${i === me ? ' (you)' : ''} <span class="mute">${state(i)}</span></span>`).join('') + (line ? `<div class="msg">${line}</div>` : '');
    s.hidden = $('runHud').hidden;
  }
  // after locking in a loadout, and while the battle opens
  function renderWait() {
    room.screen = 'wait';
    showScreen('screenRun'); if (window.S3) S3.hide('s3Run');
    const c = run.coop, body = $('runBody'); body.innerHTML = '';
    const waiting = c.names.filter((n, i) => !c.ready[i] && !c.away[i]);
    const head = c.phase === 'battle' ? 'The battle is starting' : 'Loadout locked in';
    body.appendChild(el('div', 'banner', `<h2>${head}</h2><div class="sub">${c.phase === 'battle' || !waiting.length ? 'Everyone is ready.' : 'Waiting for ' + esc(nameList(waiting)) + ' to pick their loadout.'}</div>`));
    const n = Run.node(run, run.at);
    if (n && n.enemy) body.appendChild(el('div', 'stone', `<div style="padding:10px">${scoutHtml(n)}${c.extra.length ? `<div class="stat" style="margin-top:6px">With ${c.n} players the enemy brings ${c.n} bases: ${esc(nameList([n.enemy.name].concat(c.extra)))}.</div>` : ''}</div>`));
    setBar(c.phase === 'loadout' ? [btn('Change my loadout', '', () => act(call('unready')), 'btnUnready')] : []);
  }

  // ---------- routing ----------
  // a reroll, a purchase or a pick redraws the same stop: the page keeps its scroll place and the pressed button's focus,
  // so only what changed moves (Evan, 2026-12-22: the screen must not go dark or jump)
  const placeKey = () => !run ? '' : [run.phase, run.at, !!(run.offer && run.offer.relics && run.offer.relics.length)].join('/');
  let lastPlace = '';
  function go() {
    const same = lastPlace && lastPlace === placeKey(), y = window.scrollY || 0, f = document.activeElement && document.activeElement.id;
    lastPlace = placeKey();
    draw();
    if (!same || $('screenRun').hidden) return;
    window.scrollTo(0, y);
    const b = f && $(f); if (b && b !== document.activeElement && !b.disabled) b.focus({ preventScroll: true });
  }
  function draw() {
    // Echoes (src/echo.js): the battle nodes you can reach next may get an Echo instead of the AI, decided once per node
    // (not in co-op for now: placeholder default, Echoes are one player's recorded base)
    if (!room && run.phase === 'map' && window.Echo) Echo.assign(run, Echo.pool());
    save(); renderHud();
    $('runModal').hidden = true; $('runBar').hidden = true; $('mapSheet').hidden = true;
    hudOn(true); if (room) room.screen = '';
    const ph = run.phase;
    document.body.dataset.tutScreen = ph; // which run screen is up, for the Guide (tutorial.js)
    if (room && run.coop.phase === 'loadout') return run.coop.ready[run.coop.me] ? renderWait() : toLoadout();
    if (room && run.coop.phase === 'battle') return renderWait();
    if (ph === 'map') return renderMap();
    if (ph === 'loadout') return toLoadout();
    if (ph === 'start-shop') return renderStartShop();
    if (ph === 'reward') return renderOffer();
    if (ph === 'shop') return renderShop();
    if (ph === 'event') return renderEvent();
    if (ph === 'upgrade') return renderUpgradeNode();
    if (ph === 'camp') return renderCamp();
    if (ph === 'over') return renderEnd();
    showScreen('screenRun'); $('runBody').innerHTML = '<div class="banner"><h2>Unknown step</h2><div class="sub">' + esc(ph) + '</div></div>';
  }
  function act(ok) { if (ok === false) { renderHud(); return; } go(); }

  // ---------- title ----------
  function toTitle() {
    if (room) { const r = room; room = null; run = null; try { if (r.net) r.net.close(); } catch (e) { /* ignore */ } }
    if (B.stop) B.stop();
    hudOn(false); $('runBar').hidden = true; $('runModal').hidden = true;
    const saved = loadSaved(), live = saved && saved.phase !== 'over';
    $('btnContinueRun').hidden = !live;
    $('btnNewRun').classList.toggle('gold', !live);
    $('btnNewRun').textContent = 'New run';
    $('titleNote').textContent = live ? `Saved run: ${saved.lives}/${MAX_LIVES} lives · ${(saved.battles || {}).won || 0} wins. A new run replaces it.` : '';
    showScreen('screenTitle');
    s3('s3Title', 'title', { key: 'title' });
  }
  function newRun() {
    run = Run.newRun(Math.floor(Math.random() * 1e9)); selNode = null; logMark = run.log.length; go();
  }

  // ---------- map ----------
  function renderMap() {
    showScreen('screenMap');
    const field = $('mapField'), floors = run.map.floors, F = floors.length;
    // bottom leaves room for the start camp and for the scouting sheet, so the lowest floor can scroll above it
    const W = field.clientWidth || 390, rowH = 96, top = 64, bottom = 250;
    const jit = (id, k) => { let h = 0; String(id).split('').forEach(c => { h = (h * 31 + c.charCodeAt(0)) | 0; }); return ((Math.abs(h >> k) % 100) / 100 - 0.5); };
    const P = {};
    floors.forEach((f, fi) => f.forEach(n => {
      const x = W * (n.col + 0.5) / f.length + (f.length > 1 ? jit(n.id, 3) * Math.min(24, W / f.length / 3) : 0);
      P[n.id] = { x, y: top + (F - 1 - (n.floor != null ? n.floor : fi)) * rowH + jit(n.id, 7) * 14 };
    }));
    field.style.height = (top + (F - 1) * rowH + bottom) + 'px';
    const reach = Run.reachable(run), vis = run.visited || [];
    const walked = {}; for (let i = 1; i < vis.length; i++) walked[vis[i - 1] + '>' + vis[i]] = true;
    let lines = '';
    floors.forEach(f => f.forEach(n => (n.next || []).forEach(m => {
      if (!P[m]) return;
      const a = P[n.id], b = P[m], w = walked[n.id + '>' + m], r = n.id === run.at && reach.includes(m);
      const st = w ? 'stroke="#D9A441" stroke-width="5"' : r ? 'stroke="#F0CF85" stroke-width="3" stroke-dasharray="7 6"' : 'stroke="#4A4350" stroke-width="2.5" stroke-dasharray="3 7"';
      lines += `<line x1="${a.x}" y1="${a.y}" x2="${b.x}" y2="${b.y}" ${st} stroke-linecap="round"/>`;
    })));
    // the start camp below the first floor
    const camp = { x: W / 2, y: top + (F - 1) * rowH + 104 };
    floors[0].forEach(n => {
      const walked0 = vis[0] === n.id, r0 = run.at == null;
      lines += `<line x1="${camp.x}" y1="${camp.y}" x2="${P[n.id].x}" y2="${P[n.id].y}" ${walked0 ? 'stroke="#D9A441" stroke-width="5"' : r0 ? 'stroke="#F0CF85" stroke-width="3" stroke-dasharray="7 6"' : 'stroke="#4A4350" stroke-width="2.5" stroke-dasharray="3 7"'} stroke-linecap="round"/>`;
    });
    lines += `<g transform="translate(${camp.x} ${camp.y})"><circle r="22" fill="#221F28" stroke="${run.at == null ? '#D9A441' : '#5B5360'}" stroke-width="2"/>` +
      '<path d="M-9 8 L0 -12 L9 8Z" fill="#6A6672"/><path d="M0 -12 L0 -20 L8 -17 L0 -14" fill="#4F7FE0"/><path d="M-5 9 Q0 0 5 9" fill="#F28A3C"/></g>' +
      `<text x="${camp.x}" y="${camp.y + 40}" text-anchor="middle" font-size="12" fill="#A9A294" font-family="Georgia,serif">Your camp</text>`;
    field.innerHTML = `<svg aria-hidden="true">${lines}</svg>`;
    // the run's boss rule, shown from the start of the run (owner's decision after the ninth playtest: "A few rules")
    const bossN = floors[F - 1].find(n => n.type === 'boss'), br = bossN && bossN.enemy && Run.bossRule && Run.bossRule(bossN.enemy.rule);
    const curFloor = run.at != null ? Run.node(run, run.at).floor : -1;
    // the mid-run boss's rule is shown from the start too, until you are past it (demo choice); its full text is in its scout
    const midN = floors.flat().find(n => n.type === 'midboss'), mr = midN && midN.enemy && Run.bossRule && Run.bossRule(midN.enemy.rule), midAhead = mr && curFloor < midN.floor;
    const mb = $('mapBoss'); if (mb) { mb.hidden = !br || selNode != null;
      mb.innerHTML = !br ? '' : midAhead ? `${ICON.midboss}<span>Mid-run boss rule (floor ${midN.floor + 1}): <b>${esc(mr.name)}</b>. Boss rule: <b>${esc(br.name)}</b>. Tap either one to scout it.</span>`
        : `${ICON.boss}<span>Boss rule: <b>${esc(br.name)}</b>. ${esc(br.text().replace(/^./, c => c.toUpperCase()))}</span>`; }
    floors.forEach(f => f.forEach(n => {
      // an Echo battle is marked on the map (owner's decision after the tenth playtest: "AI first floor"), so taking one is your choice
      const b = el('button', 'node ' + n.type + (n.echo ? ' echo' : ''), n.echo ? ICON.echo : ICON[n.type] || ICON.battle);
      b.style.left = P[n.id].x + 'px'; b.style.top = P[n.id].y + 'px';
      const r = reach.includes(n.id), d = vis.includes(n.id);
      if (r) b.classList.add('reach'); else if (d) b.classList.add('done'); else if (n.floor <= curFloor) b.classList.add('far');
      if (n.id === run.at) b.classList.add('here');
      if (n.id === selNode) b.classList.add('sel');
      b.dataset.node = n.id;
      b.setAttribute('aria-label', `Floor ${n.floor + 1}: ${n.echo ? 'Echo battle' : TYPE[n.type] || n.type}${r ? ', reachable' : d ? ', visited' : ''}`);
      b.onclick = () => { selNode = n.id; renderMap(); };
      field.appendChild(b);
    }));
    renderSheet();
    s3('s3Map', 'map', { key: 'map' + run.seed + '@' + run.at + '/' + vis.length, floors, at: run.at, reach, visited: vis, sel: selNode },
      id => { selNode = id; renderMap.keep = true; renderMap(); });
    // keep the next step in view: the reachable nodes, or the start at the bottom
    const sc = $('mapScroll'), ys = reach.map(id => P[id] && P[id].y).filter(y => y != null);
    const focus = selNode && P[selNode] ? P[selNode].y : (ys.length ? Math.min.apply(null, ys) : field.offsetHeight);
    if (!renderMap.keep) sc.scrollTop = Math.max(0, focus - (sc.clientHeight || 700) * 0.55);
    renderMap.keep = false;
  }
  function scoutHtml(n) {
    if (n.echo) return echoScout(n);
    const e = n.enemy || {}, kinds = e.poolSize || (e.pool || []).length;
    return `<div><b>${esc(e.name || TYPE[n.type])}</b> <span class="mute">${TYPE[n.type]}${e.tier != null ? ' · threat: ' + esc(e.tier) : ''}</span></div>` +
      `<div>Factions: ${tagList(e.factions, FCOL)}</div><div>Elements: ${tagList(e.elements, ECOL)}</div>` +
      // the real numbers (owner's decision after the eighth playtest, "Real numbers"): the enemy tower's life, and kinds of building, not a count
      `<div>Enemy tower: <b>${(DATA.CFG.towerHp + ((e.adv && e.adv.towerHp) || 0)).toLocaleString('en-US')}</b> life</div>` +
      (Run.bossRule && Run.bossRule(e.rule) ? `<div>Boss rule: <b class="goldt">${esc(Run.bossRule(e.rule).name)}</b>: ${esc(Run.bossRule(e.rule).text())}</div>` : '') +
      (n.type === 'midboss' ? `<div>Prize: <b class="goldt">${Run.RUN_CFG.winCrowns + Run.RUN_CFG.midboss.crowns} crowns, a relic and a Gold building</b> (pick 1 of ${Run.RUN_CFG.eliteRelicChoices} relics, then 1 of ${Run.RUN_CFG.midboss.goldChoices} Gold buildings you don't own). Losing costs a life, like any battle before the boss.</div>` : '') +
      `<div class="mute" style="font-size:12px">Its buildings stay hidden; it brings ${kinds} ${kinds === 1 ? 'kind' : 'kinds'} of building and may place more than one of each.${e.adv && e.adv.startLevel > 1 ? ' Its buildings arrive at level ' + e.adv.startLevel + '.' : ''}${e.adv && e.adv.peak ? ' Its strongest spawner arrives at level ' + e.adv.peak.level + '.' : ''}${e.modifier ? ' Battlefield modifier: ' + esc(e.modifier) + '.' : ''}</div>`;
  }
  // an Echo is another player's recorded battle (for now: a test bot's, or your own from an earlier run)
  function echoScout(n) {
    const e = n.echo, kinds = e.playerIds.length, whose = e.training ? 'a training Echo, recorded by a test bot' : 'your own battle from an earlier run';
    return `<div><b>${esc(e.name)}</b> <span class="mute">Echo${n.enemy && n.enemy.tier ? ' · threat: ' + esc(n.enemy.tier) : ''}</span></div>` +
      `<div>Factions: ${tagList(e.factions, FCOL)}</div><div>Elements: ${tagList(e.elements, ECOL)}</div>` +
      `<div>Enemy tower: <b>${(DATA.CFG.towerHp + (e.tower.hp || 0)).toLocaleString('en-US')}</b> life</div>` +
      `<div class="mute" style="font-size:12px">This is ${whose}, from floor ${e.floor + 1}. Each round its base becomes the base it really had in that round; it has no gold and does not react to you. It brings ${kinds} ${kinds === 1 ? 'kind' : 'kinds'} of building and gets none of the AI's floor bonuses.</div>`;
  }
  function renderSheet() {
    const sh = $('mapSheet'), box = $('mapSheetBox');
    if (selNode == null) { sh.hidden = true; return; }
    const n = Run.node(run, selNode), r = Run.reachable(run).includes(n.id), d = (run.visited || []).includes(n.id);
    box.innerHTML = '';
    const top = el('div', 'top');
    const ic = el('div', 'node ' + n.type + (n.echo ? ' echo' : '') + (r ? ' reach' : ''), n.echo ? ICON.echo : ICON[n.type]); ic.style.cssText = 'position:static;margin:0;animation:none;flex:0 0 auto';
    top.appendChild(ic);
    const txt = el('div', 'grow', `<div class="cap goldt" style="font-size:17px">${n.echo ? 'Echo battle' : TYPE[n.type] || n.type} <span class="mute" style="font-size:12px">floor ${n.floor + 1}</span></div>`);
    if (n.enemy) txt.appendChild(el('div', '', scoutHtml(n)));
    else txt.appendChild(el('div', '', esc(TYPE_TEXT[n.type] || '')));
    if (room) { const c = run.coop, who = c.names.filter((x, i) => c.votes[i] === n.id); if (who.length) txt.appendChild(el('div', 'goldt', 'Votes: ' + esc(nameList(who)))); }
    top.appendChild(txt); box.appendChild(top);
    const acts = el('div', 'acts');
    acts.appendChild(el('span', 'mute', r ? '' : d ? 'Visited.' : 'Not reachable from where you are.'));
    acts.lastChild.style.cssText = 'flex:1;font-size:12px;align-self:center';
    acts.appendChild(btn('Close', '', () => { selNode = null; renderMap.keep = true; renderMap(); }, 'btnSheetClose'));
    if (r && room) { // co-op: a vote, not a move (owner's decision: "Team vote")
      const mine = run.coop.votes[run.coop.me] === n.id;
      acts.appendChild(btn(mine ? 'Your vote ✓ · tap to take back' : 'Vote to go here', mine ? '' : 'gold', () => act(call(mine ? 'unvote' : 'vote', n.id)), 'btnTravel'));
    } else if (r) acts.appendChild(btn('Travel here', 'gold', () => {
      // on the 3D map your warband walks the road first; the flat map (or no 3D) goes straight on
      const id = selNode; let went = false; const go2 = () => { if (went) return; went = true; selNode = null; act(Run.travel(run, id)); };
      if (window.Screens3D && window.Screens3D.travel && window.Screens3D.travel(id, go2)) { const t = $('btnTravel'); if (t) t.disabled = true; setTimeout(go2, 3500); } else go2();
    }, 'btnTravel'));
    box.appendChild(acts);
    sh.hidden = false;
  }

  // ---------- loadout and battle (ui.js) ----------
  function toLoadout() {
    const n = Run.node(run, run.at), ids = [], keyOf = {};
    const heads = {};
    run.pool.forEach(p => { const d = defOf(p); if (!keyOf[d.id]) { keyOf[d.id] = p.key; ids.push(d.id); if (p.head) heads[d.id] = p.head; } });
    const opts = {
      ids, heads, preset: presetIds(keyOf),
      title: (n.echo ? 'Echo battle' : (TYPE[n.type] || 'Battle')) + ': ' + ((n.echo && n.echo.name) || (n.enemy && n.enemy.name) || 'enemy'),
      war: { key: run.seed + '@' + n.id, enemy: n.echo
        ? { factions: n.echo.factions, elements: n.echo.elements, kinds: n.echo.playerIds.length, towerHp: DATA.CFG.towerHp + (n.echo.tower.hp || 0), startLevel: 1 }
        : { factions: (n.enemy || {}).factions || [], elements: (n.enemy || {}).elements || [], kinds: (n.enemy || {}).poolSize || ((n.enemy || {}).pool || []).length,
          towerHp: DATA.CFG.towerHp + (((n.enemy || {}).adv || {}).towerHp || 0), startLevel: (((n.enemy || {}).adv || {}).startLevel || 1) } },
      scoutHtml: `<b class="goldt cap">Enemy scouted</b><br>` + scoutHtml(n),
      onPick(picked) {
        if (room) { act(call('ready', picked.map(id => keyOf[id]))); return; } // co-op: lock in, the host starts the battle when everyone is ready
        try { localStorage.setItem(LAST, JSON.stringify({ seed: run.seed, keys: picked.map(id => keyOf[id]), pool: Object.values(keyOf) })); } catch (e) { /* ignore */ }
        const s = Run.battleSetup(run, picked.map(id => keyOf[id]));
        if (!s) return;
        const rec = window.Echo ? Echo.begin(run, s) : null; // this battle is recorded as an Echo; leaving or reloading keeps nothing
        save(); hudOn(false);
        logMark = run.log.length;
        B.start(s.playerIds, s.enemy, s.opts, won => { if (rec && Echo.finish(rec, won)) Echo.saveOwn(rec); Run.finishBattle(run, won); go(); });
      },
      onLeave() { if (room) return confirmLeave(); Run.finishBattle(run, false); save(); go(); }, // owner's decision: leaving a run battle counts as a loss
    };
    // the loadout screen is skipped while the whole pool fits (Evan, 2026-12-19, after critic pass 11: "Skip it while it fits"):
    // every building comes along, and the screen appears once there are more than the loadout's 6 to choose from
    if (ids.length <= Run.RUN_CFG.loadout) return opts.onPick(ids.slice());
    B.loadout(opts);
    $('runBar').hidden = true;
  }

  // a building's gold cost in battle, for shop and reward cards (Evan, 2026-12-19, after critic pass 11: "Add all three")
  const goldCost = d => d ? `<span class="wgold" title="Gold to place it in battle"><span class="coin" aria-hidden="true"></span>${d.cost}<span class="sr"> gold in battle</span></span>` : '';
  // ---------- offers: win, elite, loss ----------
  function renderOffer() {
    showScreen('screenRun');
    const o = run.offer, body = $('runBody'); body.innerHTML = '';
    if (!o) { body.innerHTML = '<div class="banner"><h2>No offer</h2></div>'; setBar([btn('Back to the map', 'gold', () => { run.phase = 'map'; go(); })]); return; }
    const g0 = o.gained || {};
    const news = [g0.crowns ? `+${g0.crowns} crowns` : '', g0.relic ? 'Relic: ' + esc(Run.describeRelic(g0.relic)) : ''].filter(Boolean).join('<br>');
    const head = {
      win: ['Victory', 'Take one reward: a building, or an upgrade for one you own.'],
      elite: ['Elite defeated', o.relics && o.relics.length ? 'Take one of these relics first, then one of the rarer buildings.' : 'Take one of these rarer buildings.'],
      midboss: ['Mid-run boss defeated', o.relics && o.relics.length ? 'Your prize: take one of these relics first, then one Gold building.' : (o.buildings || []).length ? 'Your prize: take one Gold building.' : 'You own every Gold building, so there is none left to take. Skip for crowns.'],
      loss: ['Defeat: a life lost', `${run.lives} of ${MAX_LIVES} lives left. Take one Bronze building.` + (o.counterId && Game.DEF[o.counterId] ? ` ${esc(Game.DEF[o.counterId].name)} deals ${esc(Game.DEF[o.counterId].unit.dt)} damage, which works best against the ${esc(o.counterArmor)} armour that beat you.` : '')],
    }[o.kind] || ['Reward', ''];
    body.appendChild(el('div', 'banner', `<h2>${head[0]}</h2><div class="sub">${head[1]}</div>${news ? '<div class="goldt" style="font-size:13px">' + news + '</div>' : ''}`));
    // an elite win: pick 1 of the relics first (owner's decision after the tenth playtest, "Pick of three"); the buildings follow
    if (o.relics && o.relics.length) {
      body.appendChild(el('div', 'secH', '<span>Take one relic</span>'));
      const g = el('div', 'relicPick');
      o.relics.forEach((id, i) => {
        const d = relicDef(id), c = el('div', 'insp relicOpt', `<div class="ih"><span class="pv big">${relicIcon(id)}</span><div class="ihT"><b class="nm">${esc(relicName(id))}</b><span class="chip">${d.rule ? 'Rule relic: ' + esc(d.short) : 'Relic'}</span></div></div>` +
          `<div class="ab">${esc(Run.describeRelic(id).replace(relicName(id) + ': ', '').replace(/^./, ch => ch.toUpperCase()))}</div>`);
        const b = btn('Take ' + esc(relicName(id)), 'gold take', () => { logMark = run.log.length; act(call('pick', 'relic', i)); });
        c.appendChild(b); g.appendChild(c);
      });
      body.appendChild(g);
      s3('s3Run', 'spoils', { key: 'relics' + run.seed + '@' + run.at, defs: [] });
      setBar([], o.kind === 'midboss' ? 'Then pick one Gold building.' : 'Then pick one of the rarer buildings.');
      return;
    }
    const rc = o.rerollCost || {};
    const sec = (title, kind) => {
      const h = el('div', 'secH', `<span>${title}</span>`);
      if (rc[kind] != null) {
        const b = btn(`Reroll: ${rc[kind]} crowns`, '', () => act(call('reroll', kind)), 'btnReroll' + (kind === 'buildings' ? 'B' : 'U'));
        b.disabled = run.crowns < rc[kind]; h.appendChild(b);
      }
      body.appendChild(h);
    };
    let shelfB = null;
    if ((o.buildings || []).length) {
      sec(o.upgrades && o.upgrades.length ? 'Take a building' : 'Take one building', 'buildings');
      // the shop-style shelf (cards.js): tap a building for its stats and the Take button; a mouse hover shows the stats too
      shelfB = Cards.shelf(o.buildings.map((id, i) => ({ def: Game.DEF[id], badge: goldCost(Game.DEF[id]), actions: () => [btn('Take ' + esc(Game.DEF[id].name), 'gold take', () => { logMark = run.log.length; act(call('pick', 'building', i)); })] })),
        { label: 'Buildings offered', tut: 'reward-cards' });
      body.appendChild(shelfB); shelfB.settle();
    }
    if (o.kind === 'midboss' && !(o.buildings || []).length) body.appendChild(el('div', 'mute', 'No Gold building is left that you don\'t own.'));
    if ((o.upgrades || []).length) {
      sec('Or give one you own a head start', 'upgrades');
      const g = el('div', 'offer');
      o.upgrades.forEach((key, i) => {
        const p = entry(key); if (!p) return;
        g.appendChild(upgradeCard(p, () => { logMark = run.log.length; act(call('pick', 'upgrade', i)); }));
      });
      body.appendChild(g);
    }
    const offerDefs = (o.buildings || []).map(id => Game.DEF[id]).concat((o.upgrades || []).map(k => entry(k)).filter(Boolean).map(defOf));
    s3('s3Run', 'spoils', { key: 'offer' + run.seed + '@' + run.at + o.kind + offerDefs.map(d => d.id).join(','), defs: offerDefs },
      i => { const nb = (o.buildings || []).length; if (shelfB && i < nb) shelfB.select(i); else showCard(body.querySelectorAll('.ups')[i - nb] && body.querySelectorAll('.ups')[i - nb].closest('.card')); });
    const bar = [];
    if (o.canSkip) bar.push(btn(`Skip: +${o.skipValue} crowns`, '', () => { logMark = run.log.length; act(call('skip')); }, 'btnSkip'));
    setBar(bar);
  }
  // a head start card (replaced the run's versions A and B, Evan 2026-12-19): the building, its level now and after, one button.
  // At level 4 and up it asks for its path when you place it in battle; the paths are on the card.
  function upgradeCard(p, onPick, label) {
    const d = defOf(p), c = buildingCard(d, p);
    const ups = el('div', 'ups');
    const u = el('div', 'up', `<b class="goldt">Head start${p.head ? ' +' + (p.head + 1) : ''}</b><div>${esc(Run.describeHeadStart(p, 1))}</div>` + (p.head ? `<div class="stat">Now: ${esc(Run.describeHeadStart(p))}</div>` : ''));
    u.appendChild(btn((label || 'Take') + ' head start', 'gold', () => onPick()));
    ups.appendChild(u);
    c.appendChild(el('div', 'stat', 'For the rest of the run, like enemy buildings that arrive upgraded. In-battle levels go on top.'));
    c.appendChild(ups);
    c.insertAdjacentHTML('beforeend', Cards.pathsHtml(d));
    return c;
  }

  // ---------- shops: the starting shop and the markets on the road share these ----------
  function buyBtn(it, i) {
    const why = Run.buyBlock(run, i);
    const b = btn(why === 'sold' ? 'Sold' : why === 'spawner' ? 'Buy units first' : `Buy: ${it.price} crowns`, why === 'sold' ? '' : 'gold', () => act(call('shopBuy', i)));
    b.disabled = !!why; b.dataset.shop = i; return b;
  }
  // a shelf tile's price, Sold mark and Buy button; badge: anything else to show on it while it's for sale
  const wareTile = (it, i, badge) => ({ price: it.sold ? null : it.price, poor: !it.sold && run.crowns < it.price, cls: it.sold ? 'sold' : '',
    badge: it.sold ? '<span class="own">Sold</span>' : badge || '', actions: () => [buyBtn(it, i)] });
  const marketScene = (key, items, onPick) => s3('s3Run', 'market', { key, items: items.map(it => ({ kind: it.kind, id: it.id, price: it.price, sold: it.sold, def: it.kind === 'building' ? Game.DEF[it.id] : null, tag: it.kind === 'relic' ? relicTag(it.id) : null })) }, onPick);

  // ---------- the starting shop (Evan, 2026-12-21: "I don't like the idea of a starting draft, lets do a starting shop instead") ----------
  // Buying and rerolling redraw the screen in place: the same ware stays chosen and the page stays where it was scrolled.
  let startSel = null; // { seed, i }: the ware last looked at in this run's starting shop
  function renderStartShop() {
    const keep = startSel && startSel.seed === run.seed && !$('screenRun').hidden, y = window.scrollY || 0;
    showScreen('screenRun');
    const body = $('runBody'), shop = run.shop, items = shop.items; body.innerHTML = '';
    if (!keep) startSel = { seed: run.seed, i: Math.max(0, items.findIndex((it, i) => !Run.buyBlock(run, i))) };
    body.appendChild(el('div', 'banner', `<h2>${esc(NAMES.startShop)}</h2><div class="sub">Spend it or lose it</div>`));
    const h = el('div', 'secH startH', '<span>For sale</span>');
    if (shop.rerolls > 0 && items.some(it => !it.sold)) {
      const b = btn('Free reroll', '', () => act(call('shopReroll')), 'btnRerollB'); b.dataset.pad = 'alt'; h.appendChild(b);
    }
    body.appendChild(h);
    const shelfS = Cards.shelf(items.map((it, i) => Object.assign(wareTile(it, i, goldCost(Game.DEF[it.id])), { def: Game.DEF[it.id] })),
      { sel: startSel.i, label: 'For sale', tut: 'start-wares', hostCls: 'startWares', onSel: i => { startSel.i = i; } });
    body.appendChild(shelfS); shelfS.settle();
    if (run.pool.length) {
      const defs = run.pool.map(defOf);
      body.appendChild(el('div', 'secH', '<span>Your deck</span>'));
      body.appendChild(themeCounts(defs));
      const deck = Cards.shelf(defs.map(def => ({ def })), { sel: -1, label: 'Your deck', hostCls: 'deckShelf' });
      body.appendChild(deck); deck.settle();
    }
    // one key for the whole visit: the 3D stall swaps its wares instead of being built again
    marketScene('start' + run.seed, items, i => shelfS.select(i));
    const can = Run.canStart(run), go2 = btn(can ? 'Begin run' : 'Buy units first', 'gold', () => act(call('leave')), 'btnBeginRun');
    go2.disabled = !can;
    if (armed === 'begin') armed = ''; // a purchase or a reroll since the first tap: ask again
    if (can && items.some((it, i) => !Run.buyBlock(run, i))) twoTap(go2, 'begin', 'Begin run', `Lose ${run.crowns} crowns?`, () => act(call('leave')));
    setBar([go2]);
    if (keep) window.scrollTo(0, y);
  }
  // how many of each faction and element (Evan: "And a count of the themes you've drafted"), with the 2, 4 and 6 marks where a
  // bonus switches on (Evan, 2026-12-19, after critic pass 11: "Add all three")
  function themeCounts(defs) {
    const marks = c => '<span class="pips" aria-hidden="true">' + [2, 4, 6].map(m => `<i class="${c >= m ? 'on' : ''}">${m}</i>`).join('') + '</span>';
    const group = (field, icon) => {
      const n = {}; defs.forEach(d => { n[d[field]] = (n[d[field]] || 0) + 1; });
      return Object.keys(n).sort((a, b) => n[b] - n[a]).map(k => `<span class="themeN" aria-label="${esc(k)}: ${n[k]}">${icon(k)}<b>${n[k]}</b>${marks(n[k])}</span>`).join('');
    };
    return el('div', 'themes', group('faction', Cards.icon.faction) + '<span class="themeGap"></span>' + group('element', Cards.icon.element));
  }

  // ---------- shop ----------
  let shopSel = {}; // the ware last opened, and at which stop
  function renderShop() {
    showScreen('screenRun');
    const body = $('runBody'), items = (run.shop && run.shop.items) || []; body.innerHTML = '';
    body.appendChild(el('div', 'banner', `<h2>${esc(TYPE.shop)}</h2><div class="sub">Selling is the only way to remove a building from your deck.</div>`));
    // the first market's deals (owner's decision after the eighth playtest): 2 cheap buildings and 1 cheap relic; taking one ends the others
    const one = Run.RUN_CFG.firstShopOneDeal;
    const dealLine = (it, full) => it.dealGone ? 'You took another deal, so this is full price now.' : `First market deal: ${it.price} crowns instead of ${full}.` + (one ? ' Take one deal; the others go back to full price.' : '');
    // the market is one shelf (cards.js): tap a ware for its stats and the Buy button; a mouse hover shows the stats too
    const full = it => it.kind === 'building' ? Run.RUN_CFG.price[Game.DEF[it.id].rarity] : Run.RUN_CFG.relicPrice;
    const order = ['building', 'relic', 'tower'].flatMap(k => items.map((it, i) => [it, i]).filter(x => x[0].kind === k));
    const wares = order.map(([it, i]) => {
      const deal = it.cheap || it.dealGone;
      const base = wareTile(it, i, deal ? `<span class="stat goldt deal" data-tip="${esc(dealLine(it, full(it)))}">${it.dealGone ? 'Full price' : 'Deal'}</span>` : '');
      const dealHtml = deal ? `<div class="stat goldt">${dealLine(it, full(it))}</div>` : '';
      if (it.kind === 'building') return Object.assign(base, { def: Game.DEF[it.id], detail: () => Cards.sheet(Game.DEF[it.id], { extra: dealHtml }) });
      if (it.kind === 'relic') return Object.assign(base, { name: relicName(it.id), icon: relicIcon(it.id), detail: () => `<div class="ih"><span class="pv big">${relicIcon(it.id)}</span><div class="ihT"><b class="nm">${esc(relicName(it.id))}</b><span class="chip">${relicDef(it.id).rule ? 'Rule relic: ' + esc(relicDef(it.id).short) : 'Relic'}</span></div></div><div class="ab">${esc(Run.describeRelic(it.id).replace(relicName(it.id) + ': ', '').replace(/^./, c => c.toUpperCase()))}</div>` + dealHtml });
      const nm = 'Tower ' + (it.id === 'hp' ? 'walls' : 'arrows'), ic = Cards.icon.stat(it.id === 'hp' ? 'walls' : 'arrows', '+' + it.amount, nm);
      return Object.assign(base, { name: nm, icon: `<span class="tw">${ic}</span>`, detail: () => `<div class="ih"><span class="pv big"><span class="tw">${ic}</span></span><div class="ihT"><b class="nm">${nm}</b><span class="chip">Tower upgrade</span></div></div><div class="ab">${towerItemText(it)}</div><div class="stat">${towerLine()}</div>` });
    });
    const firstBuy = order.findIndex(([it]) => !it.sold && run.crowns >= it.price);
    body.appendChild(el('div', 'secH', '<span>For sale</span>'));
    // after a purchase the ware you bought stays the one that's open, so nothing jumps
    const here = run.seed + '@' + run.at, keep = shopSel.here === here && wares[shopSel.i] ? shopSel.i : firstBuy < 0 ? 0 : firstBuy; shopSel = { here, i: keep };
    const shelfS = Cards.shelf(wares, { sel: keep, onSel: i => { shopSel = { here, i }; }, label: 'For sale', tut: 'shop-wares' });
    body.appendChild(shelfS); shelfS.settle();
    marketScene('shop' + run.seed + '@' + run.at, items, i => { const j = order.findIndex(x => x[1] === i); if (j >= 0) shelfS.select(j); });
    body.appendChild(el('div', 'secH', '<span>Sell a building</span>'));
    run.pool.forEach(p => {
      const d = defOf(p), v = Run.sellValue(run, p.key);
      const r = el('div', 'row sellrow', Cards.preview(d) + `<div class="grow"><b>${esc(Game.DEF[p.id].name)}</b>${upName(p)}<div class="cb">${Cards.badges(d)}</div></div>`);
      const label = `Sell: +${v} crowns`;
      const b = el('button', 'btn', label); b.dataset.sell = p.key;
      twoTap(b, 'sell' + p.key, label, 'Tap again to sell', () => act(call('shopSell', p.key)));
      r.appendChild(b); body.appendChild(r);
    });
    setBar([btn('Leave shop', 'gold', () => act(call('leave')), 'btnLeaveNode')]);
  }
  function towerItemText(it) {
    return `<b>Tower ${it.id === 'hp' ? 'walls' : 'arrows'}</b>: +${it.amount} starting ${it.id === 'hp' ? 'life' : 'damage'} in every battle this run.`;
  }

  // ---------- events ----------
  // a choice made in the event redraws it in place
  function again() { const y = window.scrollY || 0; renderEvent(); window.scrollTo(0, y); }
  function renderEvent() {
    showScreen('screenRun');
    const ev = run.event || {}, body = $('runBody'); body.innerHTML = '';
    body.appendChild(el('div', 'banner', `<h2>${esc(ev.title || 'Event')}</h2><div class="sub">${esc(deckText(ev.text || ''))}</div>`));
    if (ev.kind === 'upgrade') {
      body.appendChild(el('div', 'secH', '<span>Choose a building for the head start</span>'));
      const g = el('div', 'offer');
      eligibleForUpgrade(ev.keys).forEach(p => g.appendChild(upgradeCard(p, () => act(call('eventChoose', { key: p.key })), 'Choose')));
      body.appendChild(g);
      s3('s3Run', 'anvil', { key: 'evup' + run.seed + '@' + run.at, defs: eligibleForUpgrade(ev.keys).map(defOf) });
      if (!g.children.length) body.appendChild(el('div', 'mute', 'No building in your deck can take a head start.'));
      setBar([btn('Leave', '', () => act(call('leave')), 'btnLeaveNode')]);
      return;
    }
    // tag change: building, then faction or element, then the new tag
    const keys = ev.keys || run.pool.map(p => p.key);
    if (pick.key && !keys.includes(pick.key)) pick = { key: null, axis: null, tag: null };
    body.appendChild(el('div', 'secH', '<span>1. Choose a building</span>'));
    keys.map(entry).filter(Boolean).forEach(p => {
      const d = defOf(p), on = pick.key === p.key;
      const r = el('div', 'row' + (on ? ' on' : ''), `<div class="grow"><b>${esc(Game.DEF[p.id].name)}</b>${upName(p)}<div class="stat">${dot(FCOL[p.faction])}${esc(p.faction)} · ${dot(ECOL[p.element])}${esc(p.element)} · ${d.rarity}</div></div>`);
      const b = btn(on ? 'Chosen' : 'Choose', on ? 'gold' : '', () => { pick = { key: p.key, axis: pick.axis, tag: null }; again(); });
      b.setAttribute('aria-pressed', String(on)); b.dataset.retag = p.key;
      r.appendChild(b); body.appendChild(r);
    });
    const p = pick.key && entry(pick.key);
    if (p) {
      body.appendChild(el('div', 'secH', '<span>2. Change its faction or its element</span>'));
      const ax = el('div', 'picks');
      [['faction', 'Faction: ' + p.faction], ['element', 'Element: ' + p.element]].forEach(([a, l]) => {
        const b = btn(esc(l), '', () => { pick.axis = a; pick.tag = null; again(); }); b.setAttribute('aria-pressed', String(pick.axis === a)); b.dataset.axis = a; ax.appendChild(b);
      });
      body.appendChild(ax);
      if (pick.axis) {
        body.appendChild(el('div', 'secH', `<span>3. New ${pick.axis}</span>`));
        const tags = el('div', 'picks'), list = pick.axis === 'faction' ? FACTIONS : ELEMENTS, cur = p[pick.axis];
        list.filter(t => t !== cur).forEach(t => {
          const b = btn(dot((pick.axis === 'faction' ? FCOL : ECOL)[t]) + t, '', () => { pick.tag = t; again(); });
          b.setAttribute('aria-pressed', String(pick.tag === t)); b.dataset.tag = t; tags.appendChild(b);
        });
        body.appendChild(tags);
        body.appendChild(el('div', 'stat', 'Its units and ability stay the same; only the bonus it counts for changes.'));
      }
    }
    const shown = p || entry(keys[0]), sd = shown && defOf(shown);
    if (sd) s3('s3Run', 'event', { key: 'event' + run.seed + '@' + run.at, def: sd, axis: p ? pick.axis : null, tag: p ? pick.tag : null,
      faction: p && pick.axis === 'faction' && pick.tag ? pick.tag : shown.faction, element: p && pick.axis === 'element' && pick.tag ? pick.tag : shown.element },
      t => {
        if (!pick.key) { showCard(body.querySelector('.row')); return; }
        const cur = entry(pick.key), axis = FACTIONS.includes(t) ? 'faction' : 'element';
        if (!cur || cur[axis] === t) return; pick.axis = axis; pick.tag = t; again();
      });
    else window.S3 && S3.hide('s3Run');
    const ok = btn('Change tag', 'gold', () => { const c = { key: pick.key, tag: pick.tag }; pick = { key: null, axis: null, tag: null }; act(call('eventChoose', c)); }, 'btnEventOk');
    ok.disabled = !(pick.key && pick.tag);
    setBar([btn('Leave', '', () => { pick = { key: null, axis: null, tag: null }; act(call('leave')); }, 'btnLeaveNode'), ok],
      p && pick.tag ? `${esc(defOf(p).name)}: ${esc(p[pick.axis])} becomes ${esc(pick.tag)}.` : '');
  }
  const eligibleForUpgrade = keys => (keys || Run.upgradable(run)).map(entry).filter(Boolean);

  // ---------- upgrade node ----------
  function renderUpgradeNode() {
    showScreen('screenRun');
    const body = $('runBody'); body.innerHTML = '';
    body.appendChild(el('div', 'banner', `<h2>${esc(TYPE.upgrade)}</h2><div class="sub">${TYPE_TEXT.upgrade}</div>`));
    const g = el('div', 'offer');
    eligibleForUpgrade(Run.upgradable(run)).forEach(p => g.appendChild(upgradeCard(p, () => act(call('upgradeNode', p.key)), 'Choose')));
    body.appendChild(g);
    s3('s3Run', 'anvil', { key: 'forge' + run.seed + '@' + run.at, defs: eligibleForUpgrade(Run.upgradable(run)).map(defOf) });
    if (!g.children.length) body.appendChild(el('div', 'mute', 'No building in your deck can take a head start.'));
    setBar([btn('Leave without a head start', '', () => act(call('leave')), 'btnLeaveNode')]);
  }

  // ---------- the camp before the boss (Evan, 2026-12-19: "Both"): one of a life back, a head start, or a market ----------
  function renderCamp() {
    showScreen('screenRun');
    const body = $('runBody'), op = Run.campOptions(run), C = Run.RUN_CFG; body.innerHTML = '';
    body.appendChild(el('div', 'banner', `<h2>${esc(TYPE.camp)}</h2><div class="sub">${TYPE_TEXT.camp} The boss waits on the next floor.</div>`));
    const opts = el('div', 'offer');
    const card = (title, text, label, ok, why, fn, id) => {
      const c = el('div', 'card campOpt', `<b class="goldt cap">${title}</b><div>${text}</div>` + (ok ? '' : `<div class="stat">${why}</div>`));
      const b = btn(label, ok ? 'gold take' : 'take', fn, id); b.disabled = !ok; c.appendChild(b); opts.appendChild(c); return c;
    };
    card(ICON.heart + ' Rest', `Get a life back (${run.lives} of ${MAX_LIVES} now).`, 'Take a life back', op.life, `Your lives are full (${MAX_LIVES} of ${MAX_LIVES}).`,
      () => { logMark = run.log.length; act(call('campChoose', 'life')); }, 'btnCampLife');
    card('Temper', 'One free head start, as at the ' + esc(NAMES.upgradeNode || 'Tempering Anvil') + ': pick a building below.', 'Show the buildings', op.head, `Every building already has the most head start (${C.headMax} levels).`,
      () => { const g = $('campHeads'); if (g) g.scrollIntoView({ behavior: 'smooth', block: 'start' }); }, 'btnCampHead');
    card('Trade', 'Open a market: buy buildings, relics and tower upgrades, or sell a building.', 'Open the market', op.shop, '',
      () => { logMark = run.log.length; act(call('campChoose', 'shop')); }, 'btnCampShop');
    body.appendChild(opts);
    if (op.head) {
      body.appendChild(el('div', 'secH', '<span>Or give one building a head start</span>')); body.lastChild.id = 'campHeads';
      const g = el('div', 'offer');
      eligibleForUpgrade(Run.upgradable(run)).forEach(p => g.appendChild(upgradeCard(p, () => { logMark = run.log.length; act(call('campChoose', 'head', p.key)); }, 'Choose')));
      body.appendChild(g);
    }
    s3('s3Run', 'camp', { key: 'camp' + run.seed + '@' + run.at, lives: run.lives });
    setBar([btn('Leave without choosing', '', () => act(call('leave')), 'btnLeaveNode')]);
  }

  // ---------- run end ----------
  // a saved run's log keeps the words it was written with: show the two buildings renamed on 2026-12-22 by their new names
  const logText = l => deckText(l).replace(/\bBonehurler\b/g, 'Boneyard').replace(/\bDawn Cannon\b/g, 'Dawnfire Battery');
  function renderEnd() {
    showScreen('screenRun'); clearSave();
    const body = $('runBody'), won = run.result === 'won', bt = run.battles || { won: 0, lost: 0 }; body.innerHTML = '';
    body.appendChild(el('div', 'banner', `<h2>${won ? 'Run won' : 'Run lost'}</h2><div class="sub">${won ? 'The boss has fallen.' : run.lives > 0 ? 'The boss held.' : 'No lives left.'}</div>`));
    s3('s3Run', 'end', { key: 'end' + run.seed + (won ? 'w' : 'l'), won, foeFaction: bossFaction() });
    const s = el('div', 'stone', '');
    s.style.padding = '12px';
    s.innerHTML = `<div style="display:grid;grid-template-columns:1fr 1fr;gap:8px">
      <div><span class="mute">Battles won</span><br><b class="cap" style="font-size:22px">${bt.won}</b></div>
      <div><span class="mute">Battles lost</span><br><b class="cap" style="font-size:22px">${bt.lost}</b></div>
      <div><span class="mute">Lives left</span><br><b class="cap" style="font-size:22px">${run.lives} of ${MAX_LIVES}</b></div>
      <div><span class="mute">Crowns left</span><br><b class="cap goldt" style="font-size:22px">${run.crowns}</b></div></div>
      <div class="stat" style="margin-top:8px">Crowns earned in the run: ${(run.stats || {}).crownsEarned || 0}. Floors climbed: ${(run.visited || []).length}.${(run.visited || []).some(id => (Run.node(run, id) || {}).type === 'midboss') ? ' Mid-run boss: ' + ((run.stats || {}).midbossWon ? 'beaten.' : 'not beaten.') : ''}</div>
      <div class="stat" style="margin-top:8px">${towerLine()}</div>`;
    body.appendChild(s);
    body.appendChild(el('div', 'secH', `<span>Final deck (${run.pool.length})</span>`));
    run.pool.forEach(p => { const d = defOf(p); body.appendChild(el('div', 'row', `<div class="grow"><b>${esc(Game.DEF[p.id].name)}</b>${upName(p)}<div class="stat">${dot(FCOL[p.faction])}${esc(p.faction)} · ${esc(p.element)} · ${d.rarity}</div></div>`)); });
    body.appendChild(el('div', 'secH', `<span>Relics (${run.relics.length})</span>`));
    relicRows().forEach(r => body.appendChild(r));
    if (run.log.length) {
      body.appendChild(el('div', 'secH', '<span>The road</span>'));
      body.appendChild(el('div', 'stone', run.log.map(l => '<div>' + esc(logText(l)) + '</div>').join(''))).style.cssText = 'padding:10px;font-size:13px;color:var(--mute)';
    }
    if (room) { const c = run.coop; body.insertBefore(el('div', 'stat', 'The team: ' + c.names.map((x, i) => `<span class="dot" style="background:${Coop.hex(i)}"></span>${esc(x)}`).join(', ')), body.children[1]); setBar([btn('Leave the room', 'gold', () => leaveRoom(), 'btnEndTitle')]); return; }
    setBar([btn('Title', '', toTitle, 'btnEndTitle'), btn('New run', 'gold', newRun, 'btnEndNew')]);
  }

  // ---------- wiring ----------
  $('btnContinueRun').onclick = () => { const r = loadSaved(); if (!r) return toTitle(); run = r; selNode = null; logMark = run.log.length; if (Run.settleReload(run)) save(); go(); };
  $('btnNewRun').onclick = () => {
    const saved = loadSaved();
    if (!saved || saved.phase === 'over') return newRun();
    const now = Date.now();
    if (armed === 'new' && now - armedAt < 6000) { armed = ''; return newRun(); }
    armed = 'new'; armedAt = now; $('btnNewRun').textContent = 'Tap again: replaces the saved run';
    setTimeout(() => { if (armed === 'new' && armedAt === now) { armed = ''; $('btnNewRun').textContent = 'New run'; } }, 6000);
  };
  $('btnTest').onclick = () => { run = null; hudOn(false); $('runBar').hidden = true; B.test(); };
  $('btnLoadBack').onclick = () => room ? confirmLeave() : toTitle();
  $('hudMenu').onclick = openMenu;
  $('btnCoop').onclick = () => { if (!room) coopScreen(); };
  $('hudPool').onclick = () => modal('Your deck', poolCards());
  window.addEventListener('resize', () => { if (run) renderRelicRow(); }); // the row may wrap differently
  $('runModal').onclick = ev => { if (ev.target === $('runModal')) $('runModal').hidden = true; };
  window.addEventListener('resize', () => { if (run && run.phase === 'map' && !$('screenMap').hidden) { renderMap.keep = true; renderMap(); } });
  toTitle();
  Object.defineProperty(window, '__run', { get: () => run, configurable: true });
  window.__runUi = { go, toTitle, save };
})();
