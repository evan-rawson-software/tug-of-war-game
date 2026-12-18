// Tug of War run demo: run screens (title, draft, map, rewards, shop, events, upgrade node, run end).
// The rules live in run.js (global Run); the battle and its loadout live in ui.js (window.__battle).
(function () {
  const $ = id => document.getElementById(id);
  const B = window.__battle, esc = B.esc, FCOL = B.FCOL, ECOL = B.ECOL;
  const { FACTIONS, ELEMENTS } = DATA;
  const SAVE = 'tugofwar.run.v1', LAST = 'tugofwar.loadout.v1', MAX_LIVES = Run.RUN_CFG.lives, NAMES = Run.NAMES || {};
  let run = null, selNode = null, logMark = 0, armed = '', armedAt = 0;
  let pick = { key: null, axis: null, tag: null }; // tag-change event choice in progress

  // ---------- saving ----------
  function save() { try { if (run) localStorage.setItem(SAVE, JSON.stringify(run)); } catch (e) { /* storage full or blocked: the run still plays */ } }
  function loadSaved() {
    try { const r = JSON.parse(localStorage.getItem(SAVE) || 'null'); return r && r.phase && r.map ? r : null; } catch (e) { return null; }
  }
  function clearSave() { try { localStorage.removeItem(SAVE); } catch (e) { /* ignore */ } }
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
  const crowns = n => `${ICON.crown}<b class="goldt">${n}</b>`;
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
  const upName = p => p.up ? ' <span class="chip goldt">Version ' + p.up + '</span>' : '';

  // ---------- icons (simple shapes; the final art style is undecided) ----------
  const svg = (inner, vb) => `<svg viewBox="${vb || '0 0 32 32'}" aria-hidden="true">${inner}</svg>`;
  const ICON = {
    battle: svg('<g stroke="currentColor" stroke-width="3" stroke-linecap="round" fill="none"><path d="M6 6 L22 22M26 6 L10 22"/><path d="M18 26 L26 18M6 18 L14 26"/></g>'),
    elite: svg('<path d="M16 4c-6.6 0-11 4.4-11 10 0 3.6 1.8 6 4 7.4V26h14v-4.6c2.2-1.4 4-3.8 4-7.4 0-5.6-4.4-10-11-10z" fill="currentColor"/><circle cx="11.5" cy="14" r="2.8" fill="#14121A"/><circle cx="20.5" cy="14" r="2.8" fill="#14121A"/><path d="M13 22v4M16 22v4M19 22v4" stroke="#14121A" stroke-width="1.6"/>'),
    boss: svg('<path d="M4 24 L6 9 L12 16 L16 6 L20 16 L26 9 L28 24Z" fill="currentColor"/><rect x="4" y="25" width="24" height="3" fill="currentColor"/>'),
    shop: svg('<path d="M12 6h8l-2 4c5 2 8 6 8 11 0 4-3 6-10 6S6 25 6 21c0-5 3-9 8-11z" fill="currentColor"/><text x="16" y="23" text-anchor="middle" font-size="9" font-weight="700" fill="#14121A" font-family="Georgia,serif">C</text>'),
    event: svg('<text x="16" y="25" text-anchor="middle" font-size="24" font-weight="700" fill="currentColor" font-family="Georgia,serif">?</text>'),
    upgrade: svg('<path d="M5 14h18c0 3-2 5-5 5h-1v3h4v4H11v-4h4v-3H9c-2 0-4-2-4-5z" fill="currentColor"/><path d="M21 4l6 6-3 3-6-6z" fill="currentColor"/><path d="M20 9l-7 7" stroke="currentColor" stroke-width="2.4"/>'),
    heart: '<svg class="ico heart" viewBox="0 0 20 20" aria-hidden="true"><path d="M10 17.5S2 12.6 2 7.3A4 4 0 0 1 10 5.4a4 4 0 0 1 8 1.9c0 5.3-8 10.2-8 10.2z" fill="#C8443A" stroke="#F3A79C" stroke-width="1"/></svg>',
    crown: '<svg class="ico" viewBox="0 0 20 20" aria-hidden="true"><circle cx="10" cy="10" r="8" fill="#D9A441" stroke="#F0CF85"/><path d="M5.5 13 L6.3 7.5 L8.5 10 L10 6.5 L11.5 10 L13.7 7.5 L14.5 13Z" fill="#6B4A12"/></svg>',
    relic: '<svg class="ico" viewBox="0 0 20 20" aria-hidden="true"><path d="M10 2 L17 8 L10 18 L3 8Z" fill="#7E5BC2" stroke="#D9C8FF"/><path d="M3 8h14M10 2 7 8l3 10 3-10z" stroke="#D9C8FF" stroke-width=".8" fill="none"/></svg>',
    pool: '<svg class="ico" viewBox="0 0 20 20" aria-hidden="true"><rect x="6" y="2" width="11" height="14" rx="2" fill="#3A3440" stroke="#A9A294"/><rect x="3" y="4.5" width="11" height="14" rx="2" fill="#26232C" stroke="#D9A441"/></svg>',
  };
  const TYPE = { battle: 'Battle', elite: 'Elite battle', boss: 'Boss', shop: NAMES.shop || 'Shop', event: 'Event', upgrade: NAMES.upgradeNode || 'Upgrade' };
  const TYPE_TEXT = {
    shop: 'Buy buildings, relics and tower upgrades with crowns. Sell a pool building here (the only way to remove one).',
    event: 'Something happens on the road: a chance to change a building\'s faction or element, or to upgrade a building.',
    upgrade: 'One free upgrade: version A or B of a pool building, locked for the run.',
  };

  // ---------- HUD ----------
  function renderHud() {
    if (!run) return;
    $('hudMenu').setAttribute('aria-label', run.phase === 'over' ? 'Back to the title screen' : 'Back to the title screen (the run is saved)'); // the run is over, nothing to save (ninth playtest)
    let h = '';
    for (let i = 0; i < MAX_LIVES; i++) h += ICON.heart.replace('ico heart', 'ico heart' + (i < run.lives ? '' : ' lost'));
    $('hudLives').innerHTML = h + '<span class="lbl">Lives</span>';
    $('hudLives').setAttribute('aria-label', 'Lives: ' + run.lives + ' of ' + MAX_LIVES);
    $('hudCrowns').innerHTML = ICON.crown + '<span>' + run.crowns + '</span><span class="lbl">Crowns</span>';
    $('hudCrowns').setAttribute('aria-label', 'Crowns: ' + run.crowns);
    $('hudRelics').innerHTML = ICON.relic + '<span>' + run.relics.length + '</span><span class="lbl">Relics</span>';
    $('hudRelics').setAttribute('aria-label', 'Relics: ' + run.relics.length + '. Tap to list them.');
    $('hudPool').innerHTML = ICON.pool + '<span>' + run.pool.length + '</span><span class="lbl">Pool</span>';
    $('hudPool').setAttribute('aria-label', 'Building pool: ' + run.pool.length + '. Tap to list it.');
  }
  function hudOn(on) { $('runHud').hidden = !on; document.body.classList.toggle('inrun', on); }
  function modal(title, nodes) {
    const box = $('runModalBox'); box.innerHTML = '';
    const top = el('div', 'secH', `<span>${title}</span>`); top.style.marginTop = '0';
    top.appendChild(btn('Close', '', () => { $('runModal').hidden = true; }, 'btnModalClose'));
    box.appendChild(top); nodes.forEach(n => box.appendChild(n));
    $('runModal').hidden = false;
  }
  function relicRows() {
    if (!run.relics.length) return [el('div', 'mute', 'No relics yet. Win them from elites or buy them in shops.')];
    return run.relics.map(id => el('div', 'row', ICON.relic + `<div class="grow">${esc(Run.describeRelic(id))}</div>`));
  }
  function poolCards() {
    const wrap = Cards.shelf(run.pool.map(p => ({ def: defOf(p), badge: poolBadge(p), detail: () => Cards.sheet(defOf(p), { title: poolTitle(p) }) })),
      { sel: -1, label: 'Your pool' });
    setTimeout(wrap.settle, 0);
    return [el('div', 'mute', 'Your pool carries over between battles. Bring up to 6 to each one. Tap a building for its stats.'), wrap];
  }
  const tagChanged = p => p && (p.faction !== Game.DEF[p.id].faction || p.element !== Game.DEF[p.id].element);
  const poolTitle = p => (p ? upName(p) : '') + (tagChanged(p) ? ' <span class="chip">Tag changed</span>' : '');
  const poolBadge = p => (p.up ? `<span class="chip">Version ${esc(p.up)}</span>` : '') + (tagChanged(p) ? '<span class="chip">Tag changed</span>' : '');
  function towerLine() {
    const t = run.tower || {};
    return (t.hp || t.dmg) ? `Tower bonus: +${t.hp || 0} HP · +${t.dmg || 0} DMG` : 'Tower bonus: none yet (buy one in a shop).';
  }

  // ---------- cards ----------
  // a card for lists that keep one card per building (upgrades): picture, name, icons, short ability, partner (cards.js)
  function buildingCard(def, p) {
    return el('div', 'card', Cards.compact(def, { title: `${p && !def.up ? upName(p) : ''}${tagChanged(p) ? ' <span class="chip">Tag changed</span>' : ''}` }));
  }
  // run.js gives every building the same stand-in versions; the real A and B are undecided (Humans have drafts only)
  function upgradeText(p, path) {
    const t = Run.describeUpgrade(p, path) || 'Not written yet.', draft = Game.DEF[p.id]['up' + path];
    return '<span class="tag ph">Placeholder</span> ' + esc(t.charAt(0).toUpperCase() + t.slice(1)) +
      (draft ? `<div class="stat">Drafted version, not in the demo yet: ${esc(draft)}</div>` : '');
  }

  // ---------- 3D scenes (screens3d.js); each screen keeps its flat version for devices without 3D ----------
  const s3 = (host, name, data, pick) => { if (window.S3) window.S3.show(host, name, data, pick); };
  const relicTag = id => ((Run.RELICS || []).find(r => r.id === id) || {}).tag;
  const relicName = id => ((Run.RELICS || []).find(r => r.id === id) || {}).name || 'Relic';
  // a tap on a model in the scene brings its card into view and gives it a short glow
  const showCard = node => { if (!node) return; node.scrollIntoView({ behavior: 'smooth', block: 'center' }); node.classList.add('on'); setTimeout(() => node.classList.remove('on'), 1200); };
  const bossFaction = () => { for (const row of run.map.floors) for (const n of row) if (n.type === 'boss' && n.enemy) return n.enemy.factions[0]; return null; };

  // ---------- routing ----------
  function go() {
    // Echoes (src/echo.js): the battle nodes you can reach next may get an Echo instead of the AI, decided once per node
    if (run.phase === 'map' && window.Echo) Echo.assign(run, Echo.pool());
    save(); renderHud();
    $('runModal').hidden = true; $('runBar').hidden = true; $('mapSheet').hidden = true;
    hudOn(true);
    const ph = run.phase;
    document.body.dataset.tutScreen = ph === 'start-pick' ? 'draft' : ph; // which run screen is up, for the Guide (tutorial.js)
    if (ph === 'map') return renderMap();
    if (ph === 'loadout') return toLoadout();
    if (ph === 'start-pick' || ph === 'reward') return renderOffer();
    if (ph === 'shop') return renderShop();
    if (ph === 'event') return renderEvent();
    if (ph === 'upgrade') return renderUpgradeNode();
    if (ph === 'over') return renderEnd();
    showScreen('screenRun'); $('runBody').innerHTML = '<div class="banner"><h2>Unknown step</h2><div class="sub">' + esc(ph) + '</div></div>';
  }
  function act(ok) { if (ok === false) { renderHud(); return; } go(); }

  // ---------- title ----------
  function toTitle() {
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
    const curFloor = run.at != null ? Run.node(run, run.at).floor : -1;
    floors.forEach(f => f.forEach(n => {
      const b = el('button', 'node ' + n.type, ICON[n.type] || ICON.battle);
      b.style.left = P[n.id].x + 'px'; b.style.top = P[n.id].y + 'px';
      const r = reach.includes(n.id), d = vis.includes(n.id);
      if (r) b.classList.add('reach'); else if (d) b.classList.add('done'); else if (n.floor <= curFloor) b.classList.add('far');
      if (n.id === run.at) b.classList.add('here');
      if (n.id === selNode) b.classList.add('sel');
      b.dataset.node = n.id;
      b.setAttribute('aria-label', `Floor ${n.floor + 1}: ${TYPE[n.type] || n.type}${r ? ', reachable' : d ? ', visited' : ''}`);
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
      `<div class="mute" style="font-size:12px">Its buildings stay hidden; it brings ${kinds} ${kinds === 1 ? 'kind' : 'kinds'} of building and may place more than one of each.${e.adv && e.adv.startLevel > 1 ? ' Its buildings arrive at level ' + e.adv.startLevel + '.' : ''}${e.adv && e.adv.peak ? ' Its strongest spawner arrives at level ' + e.adv.peak.level + '.' : ''} Battlefield modifier: ${e.modifier ? esc(e.modifier) : 'none yet (not built)'}.</div>`;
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
    const ic = el('div', 'node ' + n.type + (r ? ' reach' : ''), ICON[n.type]); ic.style.cssText = 'position:static;margin:0;animation:none;flex:0 0 auto';
    top.appendChild(ic);
    const txt = el('div', 'grow', `<div class="cap goldt" style="font-size:17px">${TYPE[n.type] || n.type} <span class="mute" style="font-size:12px">floor ${n.floor + 1} of ${run.map.floors.length}</span></div>`);
    if (n.enemy) txt.appendChild(el('div', '', scoutHtml(n)));
    else txt.appendChild(el('div', '', esc(TYPE_TEXT[n.type] || '')));
    top.appendChild(txt); box.appendChild(top);
    const acts = el('div', 'acts');
    acts.appendChild(el('span', 'mute', r ? '' : d ? 'Visited.' : 'Not reachable from where you are.'));
    acts.lastChild.style.cssText = 'flex:1;font-size:12px;align-self:center';
    acts.appendChild(btn('Close', '', () => { selNode = null; renderMap.keep = true; renderMap(); }, 'btnSheetClose'));
    if (r) acts.appendChild(btn('Travel here', 'gold', () => {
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
    run.pool.forEach(p => { const d = defOf(p); if (!keyOf[d.id]) { keyOf[d.id] = p.key; ids.push(d.id); } });
    B.loadout({
      ids, preset: presetIds(keyOf),
      title: (n.echo ? 'Echo battle' : (TYPE[n.type] || 'Battle')) + ': ' + ((n.echo && n.echo.name) || (n.enemy && n.enemy.name) || 'enemy'),
      war: { key: run.seed + '@' + n.id, enemy: n.echo
        ? { factions: n.echo.factions, elements: n.echo.elements, kinds: n.echo.playerIds.length, towerHp: DATA.CFG.towerHp + (n.echo.tower.hp || 0), startLevel: 1 }
        : { factions: (n.enemy || {}).factions || [], elements: (n.enemy || {}).elements || [], kinds: (n.enemy || {}).poolSize || ((n.enemy || {}).pool || []).length,
          towerHp: DATA.CFG.towerHp + (((n.enemy || {}).adv || {}).towerHp || 0), startLevel: (((n.enemy || {}).adv || {}).startLevel || 1) } },
      scoutHtml: `<b class="goldt cap">Enemy scouted</b><br>` + scoutHtml(n),
      onPick(picked) {
        try { localStorage.setItem(LAST, JSON.stringify({ seed: run.seed, keys: picked.map(id => keyOf[id]), pool: Object.values(keyOf) })); } catch (e) { /* ignore */ }
        const s = Run.battleSetup(run, picked.map(id => keyOf[id]));
        if (!s) return;
        const rec = window.Echo ? Echo.begin(run, s) : null; // this battle is recorded as an Echo; leaving or reloading keeps nothing
        save(); hudOn(false);
        logMark = run.log.length;
        B.start(s.playerIds, s.enemy, s.opts, won => { if (rec && Echo.finish(rec, won)) Echo.saveOwn(rec); Run.finishBattle(run, won); go(); });
      },
      onLeave() { Run.finishBattle(run, false); save(); go(); }, // owner's decision: leaving a run battle counts as a loss
    });
    $('runBar').hidden = true;
  }

  // ---------- offers: starting draft, win, elite, loss ----------
  function renderOffer() {
    showScreen('screenRun');
    const o = run.offer, body = $('runBody'); body.innerHTML = '';
    if (!o) { body.innerHTML = '<div class="banner"><h2>No offer</h2></div>'; setBar([btn('Back to the map', 'gold', () => { run.phase = 'map'; go(); })]); return; }
    const g0 = o.gained || {};
    const news = [g0.crowns ? `+${g0.crowns} crowns` : '', g0.relic ? 'Relic: ' + esc(Run.describeRelic(g0.relic)) : ''].filter(Boolean).join('<br>');
    const head = {
      start: ['Starting draft', `Pick ${o.step || 1} of ${o.steps || 4}: keep ${Run.RUN_CFG.startPicks} of the ${Run.RUN_CFG.startOffer} buildings offered.`],
      win: ['Victory', 'Take one reward: a building, or an upgrade for one you own.'],
      elite: ['Elite defeated', 'Take one of these rarer buildings.'],
      loss: ['Defeat: a life lost', `${run.lives} of ${MAX_LIVES} lives left. Take one Bronze building.`],
    }[o.kind] || ['Reward', ''];
    body.appendChild(el('div', 'banner', `<h2>${head[0]}</h2><div class="sub">${head[1]}</div>${news ? '<div class="goldt" style="font-size:13px">' + news + '</div>' : ''}`));
    const rc = o.rerollCost || {};
    const sec = (title, kind) => {
      const h = el('div', 'secH', `<span>${title}</span>`);
      if (rc[kind] != null) { // the start draft has one free reroll per run (owner's decision after the eighth playtest)
        const b = btn(o.kind === 'start' ? 'Free reroll (once)' : `Reroll: ${rc[kind]} crowns`, '', () => act(Run.reroll(run, kind)), 'btnReroll' + (kind === 'buildings' ? 'B' : 'U'));
        b.disabled = run.crowns < rc[kind]; h.appendChild(b);
      }
      body.appendChild(h);
    };
    let shelfB = null;
    if ((o.buildings || []).length) {
      sec(o.upgrades && o.upgrades.length ? 'Take a building' : 'Take one building', 'buildings');
      // the shop-style shelf (cards.js): tap a building for its stats and the Take button; a mouse hover shows the stats too
      shelfB = Cards.shelf(o.buildings.map((id, i) => ({ def: Game.DEF[id], actions: () => {
        const b = btn('Take ' + esc(Game.DEF[id].name), 'gold take', () => { logMark = run.log.length; act(Run.pick(run, 'building', i)); });
        b.dataset.tut = 'draft-take'; return [b];
      } })), { label: 'Buildings offered', tut: o.kind === 'start' ? 'draft-cards' : 'reward-cards' });
      body.appendChild(shelfB); shelfB.settle();
    }
    if ((o.upgrades || []).length) {
      sec('Or upgrade one you own', 'upgrades');
      const g = el('div', 'offer');
      o.upgrades.forEach((key, i) => {
        const p = entry(key); if (!p) return;
        g.appendChild(upgradeCard(p, path => { logMark = run.log.length; act(Run.pick(run, 'upgrade', i, path)); }));
      });
      body.appendChild(g);
    }
    const offerDefs = (o.buildings || []).map(id => Game.DEF[id]).concat((o.upgrades || []).map(k => entry(k)).filter(Boolean).map(defOf));
    s3('s3Run', 'spoils', { key: 'offer' + run.seed + '@' + run.at + o.kind + (o.step || '') + offerDefs.map(d => d.id).join(','), defs: offerDefs },
      i => { const nb = (o.buildings || []).length; if (shelfB && i < nb) shelfB.select(i); else showCard(body.querySelectorAll('.ups')[i - nb] && body.querySelectorAll('.ups')[i - nb].closest('.card')); });
    const bar = [];
    if (o.canSkip) bar.push(btn(`Skip: +${o.skipValue} crowns`, '', () => { logMark = run.log.length; act(Run.skip(run)); }, 'btnSkip'));
    setBar(bar, o.kind === 'start' ? 'Your first four buildings. More come from battles, elites and shops.' : '');
  }
  function upgradeCard(p, onPick, label) {
    const d = defOf(p), c = buildingCard(d, p);
    const ups = el('div', 'ups');
    ['A', 'B'].forEach(path => {
      const u = el('div', 'up', `<b class="goldt">Version ${path}</b><div>${upgradeText(p, path)}</div>`);
      u.appendChild(btn((label || 'Take') + ' ' + path, 'gold', () => onPick(path)));
      ups.appendChild(u);
    });
    c.appendChild(el('div', 'stat', 'Permanent for the run. In-battle levels stack on top.'));
    c.appendChild(ups);
    return c;
  }

  // ---------- shop ----------
  function renderShop() {
    showScreen('screenRun');
    const body = $('runBody'), items = (run.shop && run.shop.items) || []; body.innerHTML = '';
    body.appendChild(el('div', 'banner', `<h2>${esc(TYPE.shop)}</h2><div class="sub">You have ${crowns(run.crowns)} crowns. Selling is the only way to remove a building from your pool.</div>`));
    const buy = (it, i) => {
      const b = btn(it.sold ? 'Sold' : `Buy: ${it.price} crowns`, it.sold ? '' : 'gold', () => act(Run.shopBuy(run, i)));
      b.disabled = !!it.sold || run.crowns < it.price; b.dataset.shop = i; return b;
    };
    // the first market's deals (owner's decision after the eighth playtest): 2 cheap buildings and 1 cheap relic; taking one ends the others
    const one = Run.RUN_CFG.firstShopOneDeal;
    const dealLine = (it, full) => it.dealGone ? 'You took another deal, so this is full price now.' : `First market deal: ${it.price} crowns instead of ${full}.` + (one ? ' Take one deal; the others go back to full price.' : '');
    // the market is one shelf (cards.js): tap a ware for its stats and the Buy button; a mouse hover shows the stats too
    const full = it => it.kind === 'building' ? Run.RUN_CFG.price[Game.DEF[it.id].rarity] : Run.RUN_CFG.relicPrice;
    const order = ['building', 'relic', 'tower'].flatMap(k => items.map((it, i) => [it, i]).filter(x => x[0].kind === k));
    const wares = order.map(([it, i]) => {
      const deal = it.cheap || it.dealGone;
      const base = { price: it.sold ? null : it.price, poor: !it.sold && run.crowns < it.price, cls: it.sold ? 'sold' : '',
        badge: (it.sold ? '<span class="own">Sold</span>' : '') + (deal && !it.sold ? `<span class="stat goldt deal" data-tip="${esc(dealLine(it, full(it)))}">${it.dealGone ? 'Full price' : 'Deal'}</span>` : ''),
        actions: () => [buy(it, i)] };
      const dealHtml = deal ? `<div class="stat goldt">${dealLine(it, full(it))}</div>` : '';
      if (it.kind === 'building') return Object.assign(base, { def: Game.DEF[it.id], detail: () => Cards.sheet(Game.DEF[it.id], { extra: dealHtml }) });
      if (it.kind === 'relic') return Object.assign(base, { name: relicName(it.id), icon: ICON.relic, detail: () => `<div class="ih"><span class="pv big">${ICON.relic}</span><div class="ihT"><b class="nm">${esc(relicName(it.id))}</b><span class="chip">Relic</span></div></div><div class="ab">${esc(Run.describeRelic(it.id).replace(relicName(it.id) + ': ', '').replace(/^./, c => c.toUpperCase()))}</div>` + dealHtml });
      const nm = 'Tower ' + (it.id === 'hp' ? 'walls' : 'arrows'), ic = Cards.icon.stat(it.id === 'hp' ? 'walls' : 'arrows', '+' + it.amount, nm);
      return Object.assign(base, { name: nm, icon: `<span class="tw">${ic}</span>`, detail: () => `<div class="ih"><span class="pv big"><span class="tw">${ic}</span></span><div class="ihT"><b class="nm">${nm}</b><span class="chip">Tower upgrade</span></div></div><div class="ab">${towerItemText(it)}</div><div class="stat">${towerLine()}</div>` });
    });
    const firstBuy = order.findIndex(([it]) => !it.sold && run.crowns >= it.price);
    body.appendChild(el('div', 'secH', '<span>For sale</span>'));
    const shelfS = Cards.shelf(wares, { sel: firstBuy < 0 ? 0 : firstBuy, label: 'For sale', tut: 'shop-wares' });
    body.appendChild(shelfS); shelfS.settle();
    s3('s3Run', 'market', { key: 'shop' + run.seed + '@' + run.at, items: items.map(it => ({ kind: it.kind, id: it.id, price: it.price, sold: it.sold, def: it.kind === 'building' ? Game.DEF[it.id] : null, tag: it.kind === 'relic' ? relicTag(it.id) : null })) },
      i => { const j = order.findIndex(x => x[1] === i); if (j >= 0) shelfS.select(j); });
    body.appendChild(el('div', 'secH', '<span>Sell a building</span>'));
    run.pool.forEach(p => {
      const d = defOf(p), v = Run.sellValue(run, p.key);
      const r = el('div', 'row sellrow', Cards.preview(d) + `<div class="grow"><b>${esc(Game.DEF[p.id].name)}</b>${upName(p)}<div class="cb">${Cards.badges(d)}</div></div>`);
      const label = `Sell: +${v} crowns`;
      const b = el('button', 'btn', label); b.dataset.sell = p.key;
      twoTap(b, 'sell' + p.key, label, 'Tap again to sell', () => act(Run.shopSell(run, p.key)));
      r.appendChild(b); body.appendChild(r);
    });
    setBar([btn('Leave shop', 'gold', () => act(Run.leave(run)), 'btnLeaveNode')]);
  }
  function towerItemText(it) {
    return `<b>Tower ${it.id === 'hp' ? 'walls' : 'arrows'}</b>: +${it.amount} starting ${it.id === 'hp' ? 'life' : 'damage'} in every battle this run.`;
  }

  // ---------- events ----------
  function renderEvent() {
    showScreen('screenRun');
    const ev = run.event || {}, body = $('runBody'); body.innerHTML = '';
    body.appendChild(el('div', 'banner', `<h2>${esc(ev.title || 'Event')}</h2><div class="sub">${esc(ev.text || '')}</div>`));
    if (ev.kind === 'upgrade') {
      body.appendChild(el('div', 'secH', '<span>Choose a building and a version</span>'));
      const g = el('div', 'offer');
      eligibleForUpgrade(ev.keys).forEach(p => g.appendChild(upgradeCard(p, path => act(Run.eventChoose(run, { key: p.key, path })), 'Choose')));
      body.appendChild(g);
      s3('s3Run', 'anvil', { key: 'evup' + run.seed + '@' + run.at, defs: eligibleForUpgrade(ev.keys).map(defOf) });
      if (!g.children.length) body.appendChild(el('div', 'mute', 'Every building in your pool is already upgraded.'));
      setBar([btn('Leave', '', () => act(Run.leave(run)), 'btnLeaveNode')]);
      return;
    }
    // tag change: building, then faction or element, then the new tag
    const keys = ev.keys || run.pool.map(p => p.key);
    if (pick.key && !keys.includes(pick.key)) pick = { key: null, axis: null, tag: null };
    body.appendChild(el('div', 'secH', '<span>1. Choose a building</span>'));
    keys.map(entry).filter(Boolean).forEach(p => {
      const d = defOf(p), on = pick.key === p.key;
      const r = el('div', 'row' + (on ? ' on' : ''), `<div class="grow"><b>${esc(Game.DEF[p.id].name)}</b>${upName(p)}<div class="stat">${dot(FCOL[p.faction])}${esc(p.faction)} · ${dot(ECOL[p.element])}${esc(p.element)} · ${d.rarity}</div></div>`);
      const b = btn(on ? 'Chosen' : 'Choose', on ? 'gold' : '', () => { pick = { key: p.key, axis: pick.axis, tag: null }; renderEvent(); });
      b.setAttribute('aria-pressed', String(on)); b.dataset.retag = p.key;
      r.appendChild(b); body.appendChild(r);
    });
    const p = pick.key && entry(pick.key);
    if (p) {
      body.appendChild(el('div', 'secH', '<span>2. Change its faction or its element</span>'));
      const ax = el('div', 'picks');
      [['faction', 'Faction: ' + p.faction], ['element', 'Element: ' + p.element]].forEach(([a, l]) => {
        const b = btn(esc(l), '', () => { pick.axis = a; pick.tag = null; renderEvent(); }); b.setAttribute('aria-pressed', String(pick.axis === a)); b.dataset.axis = a; ax.appendChild(b);
      });
      body.appendChild(ax);
      if (pick.axis) {
        body.appendChild(el('div', 'secH', `<span>3. New ${pick.axis}</span>`));
        const tags = el('div', 'picks'), list = pick.axis === 'faction' ? FACTIONS : ELEMENTS, cur = p[pick.axis];
        list.filter(t => t !== cur).forEach(t => {
          const b = btn(dot((pick.axis === 'faction' ? FCOL : ECOL)[t]) + t, '', () => { pick.tag = t; renderEvent(); });
          b.setAttribute('aria-pressed', String(pick.tag === t)); b.dataset.tag = t; tags.appendChild(b);
        });
        body.appendChild(tags);
        body.appendChild(el('div', 'stat', 'Units and ability stay the same; only the tag for bonuses and partners changes.'));
      }
    }
    const shown = p || entry(keys[0]), sd = shown && defOf(shown);
    if (sd) s3('s3Run', 'event', { key: 'event' + run.seed + '@' + run.at, def: sd, axis: p ? pick.axis : null, tag: p ? pick.tag : null,
      faction: p && pick.axis === 'faction' && pick.tag ? pick.tag : shown.faction, element: p && pick.axis === 'element' && pick.tag ? pick.tag : shown.element },
      t => {
        if (!pick.key) { showCard(body.querySelector('.row')); return; }
        const cur = entry(pick.key), axis = FACTIONS.includes(t) ? 'faction' : 'element';
        if (!cur || cur[axis] === t) return; pick.axis = axis; pick.tag = t; renderEvent();
      });
    else window.S3 && S3.hide('s3Run');
    const ok = btn('Change tag', 'gold', () => { const c = { key: pick.key, tag: pick.tag }; pick = { key: null, axis: null, tag: null }; act(Run.eventChoose(run, c)); }, 'btnEventOk');
    ok.disabled = !(pick.key && pick.tag);
    setBar([btn('Leave', '', () => { pick = { key: null, axis: null, tag: null }; act(Run.leave(run)); }, 'btnLeaveNode'), ok],
      p && pick.tag ? `${esc(defOf(p).name)}: ${esc(p[pick.axis])} becomes ${esc(pick.tag)}.` : '');
  }
  const eligibleForUpgrade = keys => (keys ? keys.map(entry).filter(Boolean) : run.pool.filter(p => !p.up));

  // ---------- upgrade node ----------
  function renderUpgradeNode() {
    showScreen('screenRun');
    const body = $('runBody'); body.innerHTML = '';
    body.appendChild(el('div', 'banner', `<h2>${esc(TYPE.upgrade)}</h2><div class="sub">${TYPE_TEXT.upgrade}</div>`));
    const g = el('div', 'offer');
    eligibleForUpgrade(Run.upgradable(run)).forEach(p => g.appendChild(upgradeCard(p, path => act(Run.upgradeNode(run, p.key, path)), 'Choose')));
    body.appendChild(g);
    s3('s3Run', 'anvil', { key: 'forge' + run.seed + '@' + run.at, defs: eligibleForUpgrade(Run.upgradable(run)).map(defOf) });
    if (!g.children.length) body.appendChild(el('div', 'mute', 'Every building in your pool is already upgraded.'));
    setBar([btn('Leave without upgrading', '', () => act(Run.leave(run)), 'btnLeaveNode')]);
  }

  // ---------- run end ----------
  function renderEnd() {
    showScreen('screenRun'); clearSave();
    const body = $('runBody'), won = run.result === 'won', bt = run.battles || { won: 0, lost: 0 }; body.innerHTML = '';
    body.appendChild(el('div', 'banner', `<h2>${won ? 'Run won' : 'Run lost'}</h2><div class="sub">${won ? 'The boss has fallen.' : run.lives > 0 ? 'The boss held.' : 'No lives left.'} Account experience and unlocks are not built yet.</div>`));
    s3('s3Run', 'end', { key: 'end' + run.seed + (won ? 'w' : 'l'), won, foeFaction: bossFaction() });
    const s = el('div', 'stone', '');
    s.style.padding = '12px';
    s.innerHTML = `<div style="display:grid;grid-template-columns:1fr 1fr;gap:8px">
      <div><span class="mute">Battles won</span><br><b class="cap" style="font-size:22px">${bt.won}</b></div>
      <div><span class="mute">Battles lost</span><br><b class="cap" style="font-size:22px">${bt.lost}</b></div>
      <div><span class="mute">Lives left</span><br><b class="cap" style="font-size:22px">${run.lives} of ${MAX_LIVES}</b></div>
      <div><span class="mute">Crowns left</span><br><b class="cap goldt" style="font-size:22px">${run.crowns}</b></div></div>
      <div class="stat" style="margin-top:8px">Crowns earned in the run: ${(run.stats || {}).crownsEarned || 0}. Floors climbed: ${(run.visited || []).length} of ${run.map.floors.length}.</div>
      <div class="stat" style="margin-top:8px">${towerLine()}</div>`;
    body.appendChild(s);
    body.appendChild(el('div', 'secH', `<span>Final pool (${run.pool.length})</span>`));
    run.pool.forEach(p => { const d = defOf(p); body.appendChild(el('div', 'row', `<div class="grow"><b>${esc(Game.DEF[p.id].name)}</b>${upName(p)}<div class="stat">${dot(FCOL[p.faction])}${esc(p.faction)} · ${esc(p.element)} · ${d.rarity}</div></div>`)); });
    body.appendChild(el('div', 'secH', `<span>Relics (${run.relics.length})</span>`));
    relicRows().forEach(r => body.appendChild(r));
    if (run.log.length) {
      body.appendChild(el('div', 'secH', '<span>The road</span>'));
      body.appendChild(el('div', 'stone', run.log.map(l => '<div>' + esc(l) + '</div>').join(''))).style.cssText = 'padding:10px;font-size:13px;color:var(--mute)';
    }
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
  $('btnLoadBack').onclick = toTitle;
  $('hudMenu').onclick = () => { save(); run = null; toTitle(); };
  $('hudRelics').onclick = () => modal('Relics', relicRows().concat([el('div', 'stat', towerLine())]));
  $('hudPool').onclick = () => modal('Your pool', poolCards());
  $('runModal').onclick = ev => { if (ev.target === $('runModal')) $('runModal').hidden = true; };
  window.addEventListener('resize', () => { if (run && run.phase === 'map' && !$('screenMap').hidden) { renderMap.keep = true; renderMap(); } });
  toTitle();
  Object.defineProperty(window, '__run', { get: () => run, configurable: true });
  window.__runUi = { go, toTitle, save };
})();
