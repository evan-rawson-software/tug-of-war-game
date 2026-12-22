// The inventory on screen in the browser demo (rules: bag.js): the grid with every building you own in its real shape. The
// Godot version is godot/ui/core/bag_view.gd; both follow the same rules, written up in docs/inventory.md.
//   Mouse:                  drag a piece; the right button, the wheel or R turns it. A click chooses it.
//   Touch:                  drag; a second finger's tap, or the Turn button, turns it.
//   Controller, keyboard:   arrows move over the tiles, A or Enter lifts a piece and puts it down, Y or R turns it, B puts it back.
// Dropping a piece on others sets those aside, on a tray under the grid that only shows while it is needed. Nothing is saved
// until every piece has a place; then the whole layout goes to the rules at once (o.onArrange). A building being taken (hold)
// waits on the tray the same way, and is only taken with the screen's own Buy or Take button, once everything fits.
(function (root) {
  const Bag = root.Bag, Cards = root.Cards, NEW = Bag.NEW, W = Bag.CFG.w, H = Bag.CFG.h, D = root.document;
  const TRAY = 2.2, STALL = 1.9; // in tiles: the tray's height and the stall's width
  let loose = null;              // { layout, new, roll }: pieces still being moved about; a redraw of the same screen finds them again
  let live = null;               // the view on the page: the keys and the pointer go to it
  let cur = [0, 0];              // the controller's tile; y = H: on the tray, x = its place there
  let uid = 0;
  const el = (tag, cls, html) => { const e = D.createElement(tag); if (cls) e.className = cls; if (html != null) e.innerHTML = html; return e; };
  const shade = (hex, k) => '#' + [1, 3, 5].map(i => { const v = parseInt(hex.slice(i, i + 2), 16); return Math.round(k > 0 ? v + (255 - v) * k : v * (1 + k)).toString(16).padStart(2, '0'); }).join('');

  // ---------- one piece ----------
  // the outline of a set of tiles as an SVG path: side s, drawn `inset` inside its edge, corners rounded by r. Holes come out as
  // their own loop (fill with the evenodd rule). The same as godot/ui/core/bag_piece.gd outline().
  function outline(cells, s, inset, r) {
    const has = new Set(cells.map(c => c.join())), next = new Map(), add = (a, b) => { const k = a.join(); if (!next.has(k)) next.set(k, []); next.get(k).push(b); };
    for (const [x, y] of cells) {
      if (!has.has([x, y - 1].join())) add([x, y], [x + 1, y]);
      if (!has.has([x + 1, y].join())) add([x + 1, y], [x + 1, y + 1]);
      if (!has.has([x, y + 1].join())) add([x + 1, y + 1], [x, y + 1]);
      if (!has.has([x - 1, y].join())) add([x, y + 1], [x, y]);
    }
    let d = '';
    while (next.size) {
      const start = [...next.keys()][0].split(',').map(Number), loop = [start]; let at = start, dir = [0, 0];
      for (;;) {
        const k = at.join(), outs = next.get(k);
        // two tiles that only meet at a corner: turn right, so each keeps its own outline
        let i = outs.findIndex(o => o[0] - at[0] === -dir[1] && o[1] - at[1] === dir[0]); if (i < 0) i = 0;
        const to = outs.splice(i, 1)[0]; if (!outs.length) next.delete(k);
        dir = [to[0] - at[0], to[1] - at[1]]; at = to;
        if (at[0] === start[0] && at[1] === start[1]) break;
        loop.push(at);
      }
      const pts = [];
      loop.forEach((b, i) => {
        const a = loop[(i + loop.length - 1) % loop.length], c = loop[(i + 1) % loop.length], p = [b[0] - a[0], b[1] - a[1]], q = [c[0] - b[0], c[1] - b[1]];
        if (p[0] === q[0] && p[1] === q[1]) return;
        const v = [b[0] * s + inset * (-p[1] - q[1]), b[1] * s + inset * (p[0] + q[0])];
        pts.push([[v[0] - p[0] * r, v[1] - p[1] * r], v, [v[0] + q[0] * r, v[1] + q[1] * r]]);
      });
      pts.forEach((p, i) => { d += (i ? 'L' : 'M') + p.map(v => v.map(n => n.toFixed(2)).join(' ')).map((t, j) => (j === 1 ? 'Q' : '') + t).join(' ').replace(/ Q/, 'Q'); });
      d += 'Z';
    }
    return d;
  }
  const span = tiles => [Math.max(...tiles.map(t => t[0])) + 1, Math.max(...tiles.map(t => t[1])) + 1];
  // where the building stands, in tiles: the middle of the fullest 2 by 2 of the shape, nearest its middle
  function stand(tiles) {
    const has = new Set(tiles.map(t => t.join())), sp = span(tiles), mid = [0, 1].map(i => tiles.reduce((n, t) => n + t[i] + 0.5, 0) / tiles.length);
    let best = [0, 0], bv = -1e9;
    for (let y = 0; y < sp[1]; y++) for (let x = 0; x < sp[0]; x++) {
      const on = [[0, 0], [1, 0], [0, 1], [1, 1]].map(o => [x + o[0], y + o[1]]).filter(t => has.has(t.join())); if (!on.length) continue;
      const at = [0, 1].map(i => on.reduce((n, t) => n + t[i] + 0.5, 0) / on.length), v = on.length * 10 - Math.hypot(at[0] - mid[0], at[1] - mid[1]);
      if (v > bv) { bv = v; best = at; }
    }
    return best;
  }
  // a building's tiles in its faction's colour, rimmed in its rarity's metal, with the building standing on them
  function pieceHtml(def, tiles, lv, tag) {
    const f = Cards.FCOL[def.faction] || '#888888', m = Cards.RCOL[def.rarity] || '#e8b84f', sp = span(tiles), has = new Set(tiles.map(t => t.join())), gid = 'bg' + (++uid);
    const p = (inset, r, fill, more) => `<path fill-rule="evenodd" d="${outline(tiles, 40, inset, r)}" fill="${fill}"${more || ''}/>`;
    let s = `<svg viewBox="0 0 ${sp[0] * 40} ${sp[1] * 40}" aria-hidden="true"><defs><linearGradient id="${gid}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="${shade(f, 0.16)}"/><stop offset="1" stop-color="${shade(f, -0.2)}"/></linearGradient></defs>` +
      p(1, 6, '#160d07', ' class="hit"') + p(2.2, 5, m) + p(3.6, 4, shade(m, -0.55)) + p(4.6, 3.4, `url(#${gid})`);
    for (const [x, y] of tiles) {
      const X = x * 40, Y = y * 40;
      s += `<path d="M${X + 7} ${Y + 7}h26" stroke="#fff6d8" stroke-opacity=".2" stroke-width="1.6" stroke-linecap="round"/><path d="M${X + 7} ${Y + 34}h26" stroke="#000" stroke-opacity=".14" stroke-width="2" stroke-linecap="round"/>`;
      if (has.has([x + 1, y].join())) s += `<path d="M${X + 40} ${Y + 6}v28" stroke="#000" stroke-opacity=".42" stroke-width="1.6"/>`;
      if (has.has([x, y + 1].join())) s += `<path d="M${X + 6} ${Y + 40}h28" stroke="#000" stroke-opacity=".42" stroke-width="1.6"/>`;
    }
    s += `<path class="glow" fill="none" d="${outline(tiles, 40, 0, 4)}"/></svg>`;
    const at = stand(tiles), w = tiles.length === 1 ? 1 : tiles.length <= 3 ? 1.35 : 1.75, h = w * 5 / 6, u = n => `calc(var(--u) * ${n.toFixed(3)})`;
    const low = tiles.filter(t => t[1] === sp[1] - 1).map(t => t[0]), top = tiles.filter(t => t[1] === 0).map(t => t[0]);
    s += `<span class="bpPic" style="left:${u(at[0] - w / 2)};top:${u(at[1] - h * 0.62)};width:${u(w)}">${Cards.preview(def)}</span>`;
    s += `<span class="bpEl" style="left:${u(Math.min(...low) + 0.08)};top:${u(sp[1] - 0.36)}">${Cards.icon.element(def.element)}</span>`;
    if (tag) s += `<span class="bpTag" style="right:${u(sp[0] - Math.max(...low) - 1 + 0.07)};bottom:${u(0.05)}">${tag}<i class="coin crown"></i></span>`;
    // how good its stat roll is (the shared mark on every building card)
    if (def.roll && Cards.rollMark) s += `<span class="bpRoll" style="left:${u(Math.min(...top) + 0.07)};top:${u(0.07)}">${Cards.rollMark(def)}</span>`;
    if (lv > 1) s += `<span class="bpLv" style="right:${u(sp[0] - Math.max(...top) - 1 + 0.1)};top:${u(0.06)}">Lv ${lv}</span>`;
    return s;
  }
  // the grid's own tiles: stone where it is open, boarded up where it is not
  function floorHtml(open) {
    let s = '';
    for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
      const X = x * 40, Y = y * 40;
      s += open.has(Bag.id(x, y))
        ? `<rect x="${X + 1.2}" y="${Y + 1.2}" width="37.6" height="37.6" rx="4" fill="#8d7a5f"/><rect x="${X + 3}" y="${Y + 3}" width="34" height="34" rx="3" fill="#a08c6e"/><path d="M${X + 5} ${Y + 4.4}h30" stroke="#fff3d2" stroke-opacity=".25" stroke-width="1.4"/>`
        : `<rect x="${X + 1.2}" y="${Y + 1.2}" width="37.6" height="37.6" rx="4" fill="#120c08"/>` + [12, 28].map((c, i) =>
          `<g transform="rotate(${i ? 5 : -5} ${X + 20} ${Y + c})"><rect x="${X + 2}" y="${Y + c - 5}" width="36" height="10" rx="1.5" fill="#4a3322" stroke="#241509"/><circle cx="${X + 5.5}" cy="${Y + c}" r="1" fill="#a89a84"/><circle cx="${X + 34.5}" cy="${Y + c}" r="1" fill="#a89a84"/></g>`).join('');
    }
    return s;
  }

  // ---------- the view ----------
  // o: { run(): the run as it is now, defOf(entry), title(entry), sell: selling is possible on this screen, onSell(key), onArrange(layout),
  //   twoTap(button, id, label, again, fn), extras(view): more buttons for the row under the grid, onChoose(key), id }
  function view(o) {
    const box = el('div', 'bag'); box.id = o.id || 'bagView'; box.tabIndex = 0; box.setAttribute('role', 'group'); box.setAttribute('aria-label', 'Inventory');
    const frame = el('div', 'bagBox'), inn = el('div', 'bagIn'), tray = el('div', 'bagTray'), stall = el('div', 'bagStall'), acts = el('div', 'bagActs'), info = el('div', 'bagInfo');
    const floor = el('div', 'bagFloor'), over = el('div', 'bagOver'), curs = el('div', 'bagCur');
    inn.append(floor, over, curs); frame.appendChild(inn); tray.appendChild(stall); box.append(frame, tray);
    const wrap = el('div', 'bagWrap'); wrap.append(box, acts, info); info.setAttribute('aria-live', 'polite');
    let layout = {}, aside = [], pieces = {}, sel = '', newId = '', newRoll = null, open = new Set(), held = null, press = null, at = [0, 0];

    const run = () => o.run(), entry = k => run().pool.find(e => e.key === k), selling = () => !!o.sell && root.Run.canSell(run());
    const def = k => k === NEW ? root.Run.defFor({ id: newId, faction: base(NEW).faction, element: base(NEW).element, roll: newRoll }) : o.defOf(entry(k));
    const base = k => k === NEW ? root.Game.DEF[newId] : root.Game.DEF[entry(k).id]; // its shape: a changed faction or element keeps it
    const cells = (k, r) => Bag.turned(Bag.shape(base(k)), r);
    const waits = () => aside.filter(k => !held || held.key !== k);
    const allPlaced = () => !aside.length && !held;

    // ----- reading the run -----
    function refresh() {
      open = Bag.openTiles(run());
      const now = Bag.layoutOf(run()), keep = loose && loose.layout;
      if (loose) { newId = loose.new; newRoll = loose.roll || null; }
      layout = {}; for (const k in now) layout[k] = keep && k in keep ? keep[k] : now[k];
      if (newId) layout[NEW] = (keep && keep[NEW]) || null;
      if (keep && !apart()) { loose = null; newId = ''; layout = now; } // the run changed under it: start from what the rules have
      held = null; aside = aside.filter(k => k in layout && !layout[k]); for (const k in layout) if (!layout[k] && !aside.includes(k)) aside.push(k);
      for (const k in pieces) if (!(k in layout)) { pieces[k].el.remove(); delete pieces[k]; }
      floor.innerHTML = `<svg viewBox="0 0 ${W * 40} ${H * 40}" aria-hidden="true">${floorHtml(open)}</svg>`;
      for (const k in layout) { if (pieces[k]) pieces[k].sig = ''; else { const e = el('div', 'bp'); e.dataset.key = k; inn.insertBefore(e, over); pieces[k] = { el: e, turn: layout[k] ? layout[k][2] : 0, sig: '' }; } }
      if (sel && !(sel in layout)) sel = '';
      settle(false);
    }
    // no two placed pieces on one tile, and all of them on open ones
    function apart() {
      const used = new Set();
      for (const k in layout) if (layout[k]) for (const t of tilesOf(k)) { const i = Bag.id(t[0], t[1]); if (used.has(i) || !open.has(i)) return false; used.add(i); }
      return true;
    }
    const tilesOf = (k, l) => { const p = l || layout[k]; return cells(k, p[2]).map(c => [c[0] + p[0], c[1] + p[1]]); };
    function keyOn(x, y) { for (const k in layout) if (layout[k] && tilesOf(k).some(t => t[0] === x && t[1] === y)) return k; return ''; }

    // ----- drawing -----
    function draw(k, turn) { // a piece is only drawn again when it turned or its price or level changed
      const p = pieces[k], e = entry(k), lv = e ? 1 + (e.head || 0) : 1, tag = e && canStall(k) ? root.Run.sellValue(run(), k) : 0;
      const t = cells(k, turn), sp = span(t), d = def(k), sig = [d.id, turn, lv, tag].join();
      p.turn = turn; p.tiles = t; p.span = sp;
      if (p.sig !== sig) { p.sig = sig; p.el.innerHTML = pieceHtml(d, t, lv, tag); p.el.setAttribute('role', 'img'); p.el.setAttribute('aria-label', d.name + (lv > 1 ? ', level ' + lv : '')); }
    }
    function put(p, x, y, s, z, off) {
      const st = p.el.style; st.setProperty('--u', `calc(var(--c) * ${s})`);
      st.left = `calc(var(--c) * ${x})`; st.top = `calc(var(--c) * ${y} + ${off || 0}px)`; st.width = `calc(var(--u) * ${p.span[0]})`; st.height = `calc(var(--u) * ${p.span[1]})`; st.zIndex = z;
    }
    const canStall = k => !!k && k !== NEW && !!entry(k) && selling() && root.Run.canSell(run(), k); // your last unit building is not for sale
    function settle(save) {
      for (const k in layout) { const l = layout[k]; if (!l || (held && held.key === k)) continue; draw(k, l[2]); put(pieces[k], l[0], l[1], 1, 1 + l[1] + pieces[k].span[1]); }
      layTray();
      for (const k in pieces) pieces[k].el.classList.toggle('on', k === sel);
      const ok = allPlaced();
      if (ok && save && !newId) { const l = {}; for (const k in layout) l[k] = layout[k].slice(); o.onArrange(l); }
      if (!held) loose = ok && !newId ? null : { layout: Object.assign({}, layout), new: newId, roll: newRoll };
      drawOver(); buttons();
    }
    // pieces set aside, side by side and small enough to fit
    function layTray() {
      const ks = waits(), stallOn = (held && !held.keys && canStall(held.key)) || (newId && selling());
      tray.hidden = !(ks.length || stallOn || (held && !held.keys));
      stall.hidden = !stallOn;
      const k = held ? held.key : sel;
      stall.innerHTML = canStall(k) ? `Sell<br>+${root.Run.sellValue(run(), k)}<i class="coin crown"></i>` : 'Sell<i class="coin crown"></i>'; stall.classList.toggle('dim', !canStall(k));
      const wide = W - (stallOn ? STALL : 0) - 0.2, high = TRAY - 0.4; let s = 1, spots = [];
      for (let n = 0; n < 14; n++, s *= 0.86) {
        let x = 0, y = 0, row = 0, fit = true; spots = [];
        for (const key of ks) {
          const l = pieces[key]; draw(key, l.turn); const w = l.span[0] * s, h = l.span[1] * s;
          if (x && x + w > wide) { x = 0; y += row + 0.12; row = 0; }
          if (x + w > wide || y + h > high) fit = false;
          spots.push([x, y]); x += w + 0.16; row = Math.max(row, h);
        }
        if (fit) break;
      }
      ks.forEach((key, i) => { const p = pieces[key]; p.shelf = { x: spots[i][0] + 0.1, y: spots[i][1] + 0.2, s }; put(p, p.shelf.x, H + p.shelf.y, s, 1, 20); });
    }
    function drawOver() {
      const l = landing(); let s = '';
      if (l) {
        const col = l.ok && !l.bump.length ? '#8fe06a' : l.ok ? '#f2c14e' : '#e2483a';
        for (const [x, y] of l.tiles) if (x >= 0 && y >= 0 && x < W && y < H) { const c = l.ok || !open.has(Bag.id(x, y)) ? col : '#f2c14e'; s += `<rect x="${x * 40 + 2}" y="${y * 40 + 2}" width="36" height="36" rx="3" fill="${c}" fill-opacity=".42" stroke="${c}" stroke-width="2"/>`; }
      }
      over.innerHTML = s ? `<svg viewBox="0 0 ${W * 40} ${H * 40}" aria-hidden="true">${s}</svg>` : '';
      const onTray = cur[1] >= H, k = onTray ? cursorKey() : '', p = k && pieces[k] && pieces[k].shelf && !held ? pieces[k] : null;
      if (p) { curs.style.cssText = p.el.style.cssText; curs.style.zIndex = 70; }
      else curs.style.cssText = `left:calc(var(--c) * ${onTray ? 0 : cur[0]});top:calc(var(--c) * ${onTray ? H + 0.2 : cur[1]} + ${onTray ? 20 : 0}px);width:var(--c);height:var(--c);z-index:70`;
    }
    let actSig = '';
    function buttons() {
      const now = [sel, newId, allPlaced(), canStall(sel) && root.Run.sellValue(run(), sel)].join(); // the same buttons stay as they are: one may be asking "Sell?"
      if (now === actSig) return; actSig = now;
      acts.innerHTML = '';
      const add = (label, cls, fn) => { const b = el('button', 'btn' + (cls ? ' ' + cls : ''), label); b.type = 'button'; b.onclick = fn; acts.appendChild(b); return b; };
      if (sel && Bag.turns(Bag.shape(base(sel))).length > 1) { const b = add('Turn', '', () => turn(sel)); b.id = box.id + 'Turn'; if (o.modal) b.dataset.pad = 'alt'; }
      if (canStall(sel) && o.onSell) { const k = sel, label = '+' + root.Run.sellValue(run(), k) + ' crowns'; const b = add('Sell: ' + label, '', null); b.dataset.sell = k; b.id = box.id + 'Sell'; o.twoTap(b, 'sell' + k, 'Sell: ' + label, 'Sell?', () => sell(k)); }
      if (o.extras) o.extras(api).forEach(b => acts.appendChild(b));
      acts.hidden = !acts.children.length;
      const sig = sel ? sel + def(sel).id : ''; if (info.dataset.sig === sig) return;
      info.dataset.sig = sig; info.innerHTML = '';
      if (sel) { const e = entry(sel), b = el('div', 'insp'); b.innerHTML = Cards.sheet(def(sel), { title: e && o.title ? o.title(e) : '' }); info.appendChild(b); }
    }

    // ----- choosing, lifting, turning, dropping -----
    function choose(k) { if (layout[k]) cur = tilesOf(k)[0]; mark(k); } // the controller's tile goes along
    function mark(k) { sel = k in layout ? k : ''; settle(false); if (o.onChoose) o.onChoose(k); }
    function sell(k) { if (!canStall(k)) { return; } held = null; press = null; aside = aside.filter(x => x !== k); if (loose) delete loose.layout[k]; if (sel === k) sel = ''; o.onSell(k); }
    function lift(k, grip, keys) {
      held = { key: k, grip, was: layout[k], keys, turn: pieces[k].turn }; layout[k] = null; if (!aside.includes(k)) aside.push(k);
      const other = sel !== k; sel = k; settle(false); if (other && o.onChoose) o.onChoose(k);
      pieces[k].el.classList.add('held'); follow();
    }
    const geo = () => { const r = inn.getBoundingClientRect(); return { x: r.left, y: r.top, c: r.width / W || 1 }; };
    // the held piece follows the pointer (or the controller's tile), and the grid shows where it would land
    function follow() {
      if (!held) return;
      const p = pieces[held.key], g = geo(); draw(held.key, p.turn);
      let x, y;
      if (held.keys) { x = cur[1] >= H ? 0.5 : cur[0] + 0.5; y = cur[1] >= H ? H + 1 : cur[1] + 0.5; } else { x = (at[0] - g.x) / g.c; y = (at[1] - g.y) / g.c; }
      put(p, (x - held.grip[0] - 0.5).toFixed(3), (y - held.grip[1] - 0.5).toFixed(3), 1, 60, held.keys ? -5 : -4);
      if (!stall.hidden) stall.classList.toggle('hot', overEl(stall));
      drawOver();
    }
    const overEl = e => { if (e.hidden) return false; const r = e.getBoundingClientRect(); return at[0] >= r.left && at[0] <= r.right && at[1] >= r.top && at[1] <= r.bottom; };
    // where the held piece would go: { at, tiles, ok, bump: the keys it would set aside }, or null off the grid
    function landing() {
      if (!held || (held.keys && cur[1] >= H)) return null;
      const g = geo(), h = held.keys ? cur : [Math.floor((at[0] - g.x) / g.c), Math.floor((at[1] - g.y) / g.c)], p = pieces[held.key];
      const x = h[0] - held.grip[0], y = h[1] - held.grip[1], tiles = p.tiles.map(t => [t[0] + x, t[1] + y]);
      if (!tiles.some(t => t[0] >= 0 && t[1] >= 0 && t[0] < W && t[1] < H)) return null;
      return { at: [x, y, p.turn], tiles, ok: tiles.every(t => open.has(Bag.id(t[0], t[1]))), bump: [...new Set(tiles.map(t => keyOn(t[0], t[1])).filter(Boolean))] };
    }
    function turn(k, by) {
      if (!k || !pieces[k]) return; by = by || 1;
      const shp = Bag.shape(base(k)), p = pieces[k]; if (Bag.turns(shp).length < 2) return;
      if (held && held.key === k) { // it turns about the tile it is held by
        for (let i = 0; i < ((by % 4) + 4) % 4; i++) {
          const lx = Math.min(...p.tiles.map(t => -t[1])), ly = Math.min(...p.tiles.map(t => t[0]));
          held.grip = [-held.grip[1] - lx, held.grip[0] - ly]; draw(k, (p.turn + 1) % 4);
        }
        follow(); return;
      }
      const r = (((p.turn + by) % 4) + 4) % 4;
      if (!layout[k]) { p.turn = r; settle(false); return; }
      // in place: about its middle, or a tile or two aside
      const l = layout[k], used = new Set(); for (const x in layout) if (x !== k && layout[x]) tilesOf(x).forEach(t => used.add(Bag.id(t[0], t[1])));
      const sh = Bag.turned(shp, r), mid = [l[0] + Math.floor((p.span[0] - p.span[1]) / 2), l[1] + Math.floor((p.span[1] - p.span[0]) / 2)], near = [];
      for (let y = -2; y <= 2; y++) for (let x = -2; x <= 2; x++) near.push([x, y]);
      near.sort((a, b) => a[0] * a[0] + a[1] * a[1] - b[0] * b[0] - b[1] * b[1]);
      for (const n of near) { const q = [mid[0] + n[0], mid[1] + n[1]]; if (Bag.fits(open, used, sh.map(t => [t[0] + q[0], t[1] + q[1]]))) { layout[k] = [q[0], q[1], r]; settle(true); return; } }
      deny(k);
    }
    function deny(k) { const e = pieces[k].el; if (e.animate && !(root.GameAccess && root.GameAccess.calm)) e.animate([{ transform: 'none' }, { transform: 'translateX(5px)' }, { transform: 'translateX(-4px)' }, { transform: 'none' }], { duration: 160 }); }
    function letDown() { pieces[held.key].el.classList.remove('held'); held = null; }
    function drop() {
      if (!held) return; const k = held.key;
      if (!held.keys && overEl(stall) && canStall(k)) { letDown(); sell(k); return; }
      const l = landing();
      if (l && l.ok) {
        for (const b of l.bump) { layout[b] = null; if (!aside.includes(b)) aside.push(b); }
        layout[k] = l.at; aside = aside.filter(x => x !== k); letDown(); settle(true);
      } else if (!l && (held.keys || overEl(tray))) { letDown(); settle(true); } // set down on the tray
      else if (held.keys) deny(k);
      else putBack();
    }
    function putBack() {
      if (!held) return; const { key: k, was, turn: t } = held; letDown(); pieces[k].turn = t;
      if (was) { layout[k] = was; aside = aside.filter(x => x !== k); }
      settle(false);
    }
    // a building waits on the tray until it has a place ('' lets it go); roll: its stat roll
    function hold(id, roll) {
      if (id === newId) return;
      if (newId) { if (sel === NEW) sel = ''; delete layout[NEW]; aside = aside.filter(x => x !== NEW); newId = ''; loose = aside.length ? { layout: Object.assign({}, layout), new: '' } : null; refresh(); }
      if (!id) return;
      newId = id; loose = { layout: Object.assign({}, layout, { [NEW]: aside.length ? null : Bag.spot(run(), id) }), new: id, roll: roll || null }; refresh();
    }

    // ----- pointer -----
    function keyAt(x, y) {
      const g = geo(), ux = (x - g.x) / g.c, uy = (y - g.y) / g.c, k = keyOn(Math.floor(ux), Math.floor(uy)); if (k) return { key: k, grip: [Math.floor(ux) - layout[k][0], Math.floor(uy) - layout[k][1]] };
      for (const a of waits()) { const p = pieces[a], s = p.shelf, t = [Math.floor((ux - s.x) / s.s), Math.floor((uy - 20 / g.c - H - s.y) / s.s)]; if (p.tiles.some(c => c[0] === t[0] && c[1] === t[1])) return { key: a, grip: t }; }
      return null;
    }
    box.addEventListener('pointerdown', e => {
      live = api; if (e.button !== 0 || held) return;
      at = [e.clientX, e.clientY]; const hit = keyAt(at[0], at[1]);
      if (hit) { press = { key: hit.key, grip: hit.grip, x: at[0], y: at[1], id: e.pointerId }; }
      else if (overEl(stall) && canStall(sel)) { const b = acts.querySelector('[data-sell]'); if (b) b.click(); }
    });
    box.addEventListener('contextmenu', e => { e.preventDefault(); if (held) return; const hit = keyAt(e.clientX, e.clientY); if (hit && e.button === 2) { if (sel !== hit.key) choose(hit.key); turn(hit.key); } });
    function move(e) {
      if (held && held.keys) return;
      if (press && !held && e.pointerId === press.id && Math.hypot(e.clientX - press.x, e.clientY - press.y) > 6) { const p = press; held = null; lift(p.key, p.grip, false); }
      if (held && press && e.pointerId === press.id) { at = [e.clientX, e.clientY]; follow(); }
    }
    function up(e, cancel) {
      if (!press || e.pointerId !== press.id) return; const p = press; press = null;
      if (held) { if (cancel) putBack(); else { at = [e.clientX, e.clientY]; drop(); } } else if (!cancel) choose(p.key);
    }

    // ----- controller and keyboard: true when the action was used here -----
    function cursorKey() { if (cur[1] < H) return keyOn(cur[0], cur[1]); const ks = waits(); return ks[Math.min(cur[0], ks.length - 1)] || ''; }
    const STEP = { left: [-1, 0], right: [1, 0], up: [0, -1], down: [0, 1] };
    function step(d) {
      if (cur[1] >= H) { // along the tray each step is the next piece
        if (d[0]) { if (held) return true; const i = cur[0] + d[0]; if (i < 0 || i >= waits().length) return false; cur = [i, H]; }
        else if (d[1] < 0) cur = [Math.min(cur[0], W - 1), H - 1]; else return !!held;
      } else {
        const x = cur[0] + d[0], y = cur[1] + d[1];
        if (x < 0 || y < 0 || x >= W) return !!held;
        if (y >= H) { if (!held && !waits().length) return false; cur = [0, H]; } else cur = [x, y];
      }
      if (held) follow(); else { const k = cursorKey(); if (k !== sel) mark(k); else drawOver(); }
      return true;
    }
    function pad(action) {
      if (STEP[action]) return step(STEP[action]);
      if (action === 'press') {
        if (held) drop(); else { const k = cursorKey(); if (k) lift(k, layout[k] ? [cur[0] - layout[k][0], cur[1] - layout[k][1]] : pieces[k].tiles[0].slice(), true); }
        return true;
      }
      if (action === 'alt') { const k = held ? held.key : cursorKey() || sel; if (!k) return false; turn(k); return true; }
      if (action === 'back' && held) { putBack(); return true; }
      return false;
    }
    box.addEventListener('focus', () => { live = api; drawOver(); });
    box.addEventListener('blur', () => { if (held && held.keys) putBack(); });
    box.addEventListener('keydown', e => { if ((e.key === 'Enter' || e.key === ' ') && e.target === box) { e.preventDefault(); live = api; pad('press'); } });

    const api = { el: wrap, box, refresh, hold, choose, allPlaced, turn, pad, move, up, putBack,
      layout: () => { const l = {}; for (const k in layout) l[k] = layout[k] && layout[k].slice(); return l; },
      get waiting() { return newId; }, get sel() { return sel; }, get held() { return held; }, aside: () => aside.slice() };
    live = api; refresh();
    return api;
  }

  // ---------- the page's events go to the view that is up ----------
  const up = () => live && live.box.isConnected ? live : null;
  if (D && root.addEventListener) {
    root.addEventListener('pointermove', e => { const v = up(); if (v) v.move(e); });
    root.addEventListener('pointerup', e => { const v = up(); if (v) v.up(e); });
    root.addEventListener('pointercancel', e => { const v = up(); if (v) v.up(e, true); });
    const carried = () => { const v = up(); return v && v.held && !v.held.keys ? v : null; };
    // a second finger anywhere turns the piece the first one carries; so does the right button while the left one holds it
    root.addEventListener('pointerdown', e => { const v = carried(); if (v && e.pointerType === 'touch' && !e.isPrimary) { v.turn(v.held.key); e.preventDefault(); } }, true);
    root.addEventListener('mousedown', e => { const v = carried(); if (v && e.button === 2) { v.turn(v.held.key); e.preventDefault(); } }, true);
    root.addEventListener('contextmenu', e => { if (carried()) e.preventDefault(); }, true);
    root.addEventListener('wheel', e => { const v = carried(); if (v && e.deltaY) { v.turn(v.held.key, e.deltaY > 0 ? 1 : 3); e.preventDefault(); } }, { passive: false });
    root.addEventListener('keydown', e => {
      if ((e.key !== 'r' && e.key !== 'R') || e.repeat || e.ctrlKey || e.metaKey || e.altKey) return;
      if (e.target && e.target.matches && e.target.matches('input, textarea, select')) return;
      const v = up(); if (!v || !v.box.offsetParent) return;
      if (v.held) v.turn(v.held.key); else if (D.activeElement === v.box) v.pad('alt'); else if (v.sel) v.turn(v.sel);
    });
    if (root.Pad && root.Pad.on) for (const a of ['up', 'down', 'left', 'right', 'press', 'alt', 'back']) root.Pad.on(a, () => { const v = up(); return !!v && D.activeElement === v.box && v.pad(a); });
  }

  // forgets pieces that were still being moved about: everything is back where the rules have it
  const reset = () => { loose = null; cur = [0, 0]; };
  root.BagUI = { view, reset, waiting: () => (loose && loose.new) || '', outline };
})(typeof window !== 'undefined' ? window : globalThis);
